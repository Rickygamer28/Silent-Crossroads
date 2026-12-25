package io.github.rickygamer28.silentcrossroads;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.builder.ArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.commands.arguments.ResourceLocationArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.silentchaos512.gear.api.item.GearItem;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.part.PartList;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.material.MaterialCategories;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Optional;

/**
 * /silentcrossroads gear: gives Silent Gear gear with random materials (operators, level 2). Materials are only ones
 * Silent Gear would let you craft that part of that gear from, and only from installed mods.
 * <pre>
 * /silentcrossroads gear &lt;type&gt; [count] [players]                     random materials
 * /silentcrossroads gear &lt;type&gt; material &lt;material&gt; [count] [players] the head from that material
 * /silentcrossroads gear &lt;type&gt; mixed [count] [players]               a head of three materials, tip, grip, binding
 * </pre>
 * type: a gear type (sword, katana, helmet, ring...), random, or armor_set (helmet, chestplate, leggings and boots of
 * one material).
 */
public final class GearCommand {
    private GearCommand() {}

    private static final String RANDOM = "random", ARMOR_SET = "armor_set";
    private static final List<String> ARMOR = List.of("helmet", "chestplate", "leggings", "boots");
    /** Optional parts random gear may get (each about one time in three), all of them on mixed gear. */
    private static final List<java.util.function.Supplier<PartType>> EXTRAS = List.of(PartTypes.TIP, PartTypes.GRIP, PartTypes.BINDING);

    private enum Mode { RANDOM, MATERIAL, MIXED }

    public static void register(RegisterCommandsEvent event) {
        CommandDispatcher<CommandSourceStack> dispatcher = event.getDispatcher();
        SuggestionProvider<CommandSourceStack> types = (ctx, b) -> {
            List<String> names = new ArrayList<>(List.of(RANDOM, ARMOR_SET));
            for (GearType t : gearTypes()) names.add(shortName(t));
            return SharedSuggestionProvider.suggest(names, b);
        };
        SuggestionProvider<CommandSourceStack> materials = (ctx, b) ->
                SharedSuggestionProvider.suggestResource(usable().stream().map(m -> SgRegistries.MATERIAL.getKey(m)), b);
        dispatcher.register(Commands.literal(SilentCrossroads.MOD_ID)
                .then(Commands.literal("gear").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("type", ResourceLocationArgument.id()).suggests(types)
                                .executes(ctx -> give(ctx, Mode.RANDOM, null, 1, false))
                                .then(counted(Mode.RANDOM, false))
                                .then(Commands.literal("mixed")
                                        .executes(ctx -> give(ctx, Mode.MIXED, null, 1, false))
                                        .then(counted(Mode.MIXED, false)))
                                .then(Commands.literal("material")
                                        .then(Commands.argument("material", ResourceLocationArgument.id()).suggests(materials)
                                                .executes(ctx -> give(ctx, Mode.MATERIAL, ResourceLocationArgument.getId(ctx, "material"), 1, false))
                                                .then(counted(Mode.MATERIAL, true)))))));
    }

    private static ArgumentBuilder<CommandSourceStack, ?> counted(Mode mode, boolean withMaterial) {
        return Commands.argument("count", IntegerArgumentType.integer(1, 64))
                .executes(ctx -> give(ctx, mode, withMaterial ? ResourceLocationArgument.getId(ctx, "material") : null,
                        IntegerArgumentType.getInteger(ctx, "count"), false))
                .then(Commands.argument("targets", EntityArgument.players())
                        .executes(ctx -> give(ctx, mode, withMaterial ? ResourceLocationArgument.getId(ctx, "material") : null,
                                IntegerArgumentType.getInteger(ctx, "count"), true)));
    }

    private static int give(CommandContext<CommandSourceStack> ctx, Mode mode, ResourceLocation materialId, int count,
                            boolean targeted) throws CommandSyntaxException {
        CommandSourceStack source = ctx.getSource();
        Collection<ServerPlayer> players = targeted ? EntityArgument.getPlayers(ctx, "targets") : List.of(source.getPlayerOrException());
        String type = ResourceLocationArgument.getId(ctx, "type").getPath();
        ResourceLocation typeId = ResourceLocationArgument.getId(ctx, "type");
        Material material = null;
        if (materialId != null) {
            material = SgRegistries.MATERIAL.get(materialId);
            if (material == null) {
                source.sendFailure(Component.literal("No Silent Gear material " + materialId));
                return 0;
            }
        }
        RandomSource random = source.getLevel().getRandom();
        int given = 0;
        List<String> failed = new ArrayList<>();
        for (ServerPlayer player : players) {
            for (int n = 0; n < count; n++) {
                List<GearType> pick = new ArrayList<>();
                if (type.equals(ARMOR_SET) && typeId.getNamespace().equals("minecraft")) {
                    for (String a : ARMOR) find(ResourceLocation.withDefaultNamespace(a)).ifPresent(pick::add);
                } else if (type.equals(RANDOM) && typeId.getNamespace().equals("minecraft")) {
                    List<GearType> all = gearTypes();
                    if (!all.isEmpty()) pick.add(all.get(random.nextInt(all.size())));
                } else {
                    Optional<GearType> t = find(typeId);
                    if (t.isEmpty()) {
                        source.sendFailure(Component.literal("No Silent Gear gear type " + typeId.getPath()
                                + " (try a name the command suggests, random or armor_set)"));
                        return 0;
                    }
                    pick.add(t.get());
                }
                // an armor set shares one head material
                Material shared = material;
                if (shared == null && pick.size() > 1 && mode == Mode.RANDOM) {
                    shared = randomFor(pick.get(0), PartTypes.MAIN.get(), random, List.of()).orElse(null);
                }
                for (GearType t : pick) {
                    ItemStack stack = ItemStack.EMPTY;
                    // a random mix can hit a combination Silent Gear or a trait can't build: try other materials
                    for (int attempt = 0; attempt < 4 && stack.isEmpty(); attempt++) {
                        try {
                            stack = generate(t, mode, shared, random);
                        } catch (RuntimeException e) {
                            io.github.rickygamer28.silentcrossroads.SilentCrossroads.LOGGER.warn(
                                    "Silent Crossroads: gear command couldn't build {} (attempt {})", shortName(t), attempt + 1, e);
                            stack = ItemStack.EMPTY;
                            if (shared != null) break;  // the same head would fail again
                        }
                    }
                    if (stack.isEmpty()) {
                        failed.add(shortName(t) + (shared != null ? " from " + SgRegistries.MATERIAL.getKey(shared) : ""));
                        continue;
                    }
                    if (!player.getInventory().add(stack)) player.drop(stack, false);
                    given++;
                }
            }
        }
        int total = given;
        if (total > 0) source.sendSuccess(() -> Component.literal("Gave " + total + " Silent Gear item" + (total == 1 ? "" : "s")), true);
        if (!failed.isEmpty()) {
            source.sendFailure(Component.literal("Couldn't make: " + String.join(", ", failed.stream().distinct().toList())
                    + " (no material allowed for one of its parts)"));
        }
        return total;
    }

    // ------------------------------------------------------------------------------------------ the gear

    /** Gear of this type; empty if a required part has no allowed material (or the given one isn't allowed). */
    static ItemStack generate(GearType type, Mode mode, Material head, RandomSource random) {
        GearItem item = GearType.getItem(type);
        if (item == null) return ItemStack.EMPTY;
        ItemStack stack = new ItemStack(item);
        PartList parts = PartList.of();
        for (PartType pt : item.getRequiredParts()) {
            Optional<PartInstance> part;
            if (pt == PartTypes.MAIN.get() && head != null) {
                MaterialInstance mi = instance(head);
                if (!mi.isCraftingAllowed(pt, type)) return ItemStack.EMPTY;
                part = make(type, pt, List.of(mi));
            } else if (pt == PartTypes.MAIN.get() && mode == Mode.MIXED) {
                List<Material> used = new ArrayList<>();
                List<MaterialInstance> mats = new ArrayList<>();
                for (int i = 0; i < 3; i++) {
                    Optional<Material> m = randomFor(type, pt, random, used);
                    if (m.isEmpty()) break;
                    used.add(m.get());
                    mats.add(instance(m.get()));
                }
                part = mats.isEmpty() ? Optional.empty() : make(type, pt, mats);
            } else {
                part = randomFor(type, pt, random, List.of()).flatMap(m -> make(type, pt, List.of(instance(m))));
            }
            if (part.isEmpty()) return ItemStack.EMPTY;
            parts.add(part.get());
        }
        for (var extra : EXTRAS) {
            PartType pt = extra.get();
            if (item.getRequiredParts().contains(pt)) continue;
            if (mode != Mode.MIXED && random.nextFloat() >= 0.3f) continue;
            randomFor(type, pt, random, List.of()).flatMap(m -> make(type, pt, List.of(instance(m))))
                    .filter(p -> item.supportsPart(stack, p))
                    .ifPresent(parts::add);
        }
        GearData.writeConstructionParts(stack, parts);
        GearData.recalculateGearData(stack, null);
        parts.forEach(p -> p.onAddToGear(stack));
        return stack;
    }

    private static Optional<PartInstance> make(GearType type, PartType pt, List<MaterialInstance> mats) {
        // a material without an id can't be saved (see instance()): no part rather than gear that crashes a save
        if (mats.stream().anyMatch(mi -> mi.getId() == null)) return Optional.empty();
        return pt.getCompoundPartItem(type).map(item -> PartInstance.from(item.create(mats))).filter(p -> p != null && p.isValid());
    }

    /**
     * The material with the first item it's made from (so the part looks like that item). Made from the material's id,
     * not the object: Silent Gear looks the id up when the instance is made, and in single player the client's material
     * sync can swap the registry's objects at that moment, which left gear whose material had no id and crashed the
     * game when the inventory was saved.
     */
    static MaterialInstance instance(Material m) {
        ResourceLocation id = SgRegistries.MATERIAL.getKey(m);
        var res = id != null ? net.silentchaos512.gear.api.util.DataResource.material(id) : null;
        ItemStack[] items = m.getIngredient().getItems();
        if (res == null) return items.length > 0 ? MaterialInstance.of(m, items[0].copyWithCount(1)) : MaterialInstance.of(m);
        return items.length > 0 ? MaterialInstance.of(res, items[0].copyWithCount(1)) : MaterialInstance.of(res);
    }

    private static Optional<Material> randomFor(GearType type, PartType pt, RandomSource random, List<Material> not) {
        List<Material> ok = new ArrayList<>();
        for (Material m : usable()) {
            if (not.contains(m)) continue;
            if (instance(m).isCraftingAllowed(pt, type)) ok.add(m);
        }
        return ok.isEmpty() ? Optional.empty() : Optional.of(ok.get(random.nextInt(ok.size())));
    }

    /** Materials you could actually craft with here: simple ones, with items from installed mods, not intangible. */
    static List<Material> usable() {
        List<Material> out = new ArrayList<>();
        for (Material m : SgRegistries.MATERIAL.getValues(false)) {
            if (!m.isSimple() || m.isInCategory(MaterialCategories.INTANGIBLE)) continue;
            if (SgRegistries.MATERIAL.getKey(m) == null) continue;   // not (or no longer) in the registry
            if (m.getIngredient().isEmpty() || m.getIngredient().getItems().length == 0) continue;
            ItemStack first = m.getIngredient().getItems()[0];
            // an empty tag (the material's mod isn't installed) shows as a barrier
            if (first.isEmpty() || first.is(net.minecraft.world.item.Items.BARRIER)) continue;
            out.add(m);
        }
        return out;
    }

    // ------------------------------------------------------------------------------------------ gear types

    private static List<GearType> gearTypes() {
        List<GearType> out = new ArrayList<>();
        for (GearType t : SgRegistries.GEAR_TYPE) if (GearType.getItem(t) != null) out.add(t);
        return out;
    }

    /** sword for Silent Gear's own types, the full id for other mods'. */
    private static String shortName(GearType t) {
        ResourceLocation id = SgRegistries.GEAR_TYPE.getKey(t);
        if (id == null) return "?";
        return id.getNamespace().equals("silentgear") ? id.getPath() : id.toString();
    }

    static Optional<GearType> find(ResourceLocation id) {
        List<GearType> all = gearTypes();
        for (GearType t : all) if (id.equals(SgRegistries.GEAR_TYPE.getKey(t))) return Optional.of(t);
        // typed without a namespace (minecraft: by default): Silent Gear's, else any mod's of that name
        if (id.getNamespace().equals("minecraft")) {
            for (GearType t : all) {
                ResourceLocation k = SgRegistries.GEAR_TYPE.getKey(t);
                if (k != null && k.getNamespace().equals("silentgear") && k.getPath().equals(id.getPath())) return Optional.of(t);
            }
            for (GearType t : all) {
                ResourceLocation k = SgRegistries.GEAR_TYPE.getKey(t);
                if (k != null && k.getPath().equals(id.getPath())) return Optional.of(t);
            }
        }
        return Optional.empty();
    }

    /**
     * Gear for showing a material (the guide's gear preview): its main part from that material, a rod of wood where it
     * needs one, and the first allowed material (by id) for any other part it needs, so the same material always
     * looks the same. Empty if the material can't make that gear.
     */
    public static ItemStack preview(GearType type, Material head) {
        GearItem item = GearType.getItem(type);
        if (item == null) return ItemStack.EMPTY;
        ItemStack stack = new ItemStack(item);
        PartList parts = PartList.of();
        Material wood = SgRegistries.MATERIAL.get(ResourceLocation.fromNamespaceAndPath("silentgear", "wood"));
        List<Material> byId = new ArrayList<>(usable());
        byId.sort((a, b) -> String.valueOf(SgRegistries.MATERIAL.getKey(a)).compareTo(String.valueOf(SgRegistries.MATERIAL.getKey(b))));
        for (PartType pt : item.getRequiredParts()) {
            Material m = pt == PartTypes.MAIN.get() ? head : null;
            if (m == null && pt == PartTypes.ROD.get() && wood != null && instance(wood).isCraftingAllowed(pt, type)) m = wood;
            if (m == null) {
                for (Material c : byId) {
                    if (instance(c).isCraftingAllowed(pt, type)) {
                        m = c;
                        break;
                    }
                }
            }
            if (m == null) return ItemStack.EMPTY;
            MaterialInstance mi = instance(m);
            if (pt == PartTypes.MAIN.get() && !mi.isCraftingAllowed(pt, type)) return ItemStack.EMPTY;
            Optional<PartInstance> part = make(type, pt, List.of(mi));
            if (part.isEmpty()) return ItemStack.EMPTY;
            parts.add(part.get());
        }
        GearData.writeConstructionParts(stack, parts);
        return stack;
    }

    /** For the server self-test: makes one of every gear type with random materials; returns the ones that failed. */
    public static List<String> selfTest(RandomSource random) {
        List<String> failed = new ArrayList<>();
        for (GearType t : gearTypes()) {
            try {
                if (generate(t, Mode.MIXED, null, random).isEmpty()) failed.add(shortName(t));
            } catch (Throwable e) {
                failed.add(shortName(t) + " (" + e + ")");
            }
        }
        return failed;
    }

    public static int gearTypeCount() {
        return gearTypes().size();
    }
}
