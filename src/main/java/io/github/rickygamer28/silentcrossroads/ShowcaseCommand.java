package io.github.rickygamer28.silentcrossroads;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.TreeSet;

/**
 * /silentcrossroads showcase: armor stands in rows in front of you, one per material, each wearing a full armor set of
 * that material and holding a sword and a pickaxe of it, with the material's name above (operators, level 2). For
 * looking over gear shading and textures; flip gear shading in the mod's settings to compare.
 * <pre>
 * /silentcrossroads showcase new          the 10 alloys new in 0.37.1
 * /silentcrossroads showcase alloys       every Crossroads alloy you have the mods for
 * /silentcrossroads showcase silentgear   Silent Gear's own materials
 * /silentcrossroads showcase mod &lt;mod&gt;    the materials made from one mod's items
 * /silentcrossroads showcase clear        removes the stands (within 128 blocks)
 * </pre>
 */
public final class ShowcaseCommand {
    private ShowcaseCommand() {}

    public static final String TAG = "silentcrossroads_showcase";
    public static final List<String> NEW_ALLOYS = List.of("kinetic_brass", "arcanists_steel", "certus_electrum", "sylvan_zanite",
            "luminous_fluix", "skyleaf_steel", "runic_elementium", "terran_bulwark", "bastion_knightmetal", "radiant_nitro");
    private static final int MAX = 240, PER_ROW = 12;
    private static final List<EquipmentSlot> ARMOR_SLOTS = List.of(EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET);
    private static final List<String> ARMOR_TYPES = List.of("helmet", "chestplate", "leggings", "boots");

    public static void register(RegisterCommandsEvent event) {
        SuggestionProvider<CommandSourceStack> mods = (ctx, b) -> SharedSuggestionProvider.suggest(modsWithMaterials(), b);
        event.getDispatcher().register(Commands.literal(SilentCrossroads.MOD_ID)
                .then(Commands.literal("showcase").requires(s -> s.hasPermission(2))
                        .then(Commands.literal("new").executes(ctx -> show(ctx.getSource(), "the new alloys", alloys(NEW_ALLOYS))))
                        .then(Commands.literal("alloys").executes(ctx -> show(ctx.getSource(), "the Crossroads alloys",
                                alloys(AlloyData.ALLOYS.stream().map(AlloyData.Entry::id).toList()))))
                        .then(Commands.literal("silentgear").executes(ctx -> show(ctx.getSource(), "Silent Gear's own materials",
                                byNamespace("silentgear"))))
                        .then(Commands.literal("mod").then(Commands.argument("mod", StringArgumentType.word()).suggests(mods)
                                .executes(ctx -> {
                                    String mod = StringArgumentType.getString(ctx, "mod");
                                    return show(ctx.getSource(), "the materials from " + mod, fromMod(mod));
                                })))
                        .then(Commands.literal("clear").executes(ctx -> clear(ctx.getSource())))));
    }

    // ------------------------------------------------------------------------------------------ which materials

    public static List<Material> alloys(List<String> ids) {
        List<Material> usable = GearCommand.usable();
        List<Material> out = new ArrayList<>();
        for (String id : ids) {
            Material m = SgRegistries.MATERIAL.get(SilentCrossroads.id(id));
            if (m != null && usable.contains(m)) out.add(m);
        }
        return out;
    }

    public static List<Material> byNamespace(String namespace) {
        List<Material> out = new ArrayList<>();
        for (Material m : GearCommand.usable()) {
            ResourceLocation key = SgRegistries.MATERIAL.getKey(m);
            if (key != null && key.getNamespace().equals(namespace)) out.add(m);
        }
        out.sort((a, b) -> String.valueOf(SgRegistries.MATERIAL.getKey(a)).compareTo(String.valueOf(SgRegistries.MATERIAL.getKey(b))));
        return out;
    }

    /** The materials that make a chestplate (so a stand shows a full armor set of them). */
    public static List<Material> withArmor(List<Material> materials) {
        Optional<GearType> chest = GearCommand.find(ResourceLocation.withDefaultNamespace("chestplate"));
        List<Material> out = new ArrayList<>();
        for (Material m : materials) if (!make(chest, m).isEmpty()) out.add(m);
        return out;
    }

    /** The mod a material's item comes from. */
    private static String modOf(Material m) {
        return BuiltInRegistries.ITEM.getKey(m.getIngredient().getItems()[0].getItem()).getNamespace();
    }

    private static List<Material> fromMod(String mod) {
        List<Material> out = new ArrayList<>();
        for (Material m : GearCommand.usable()) if (modOf(m).equals(mod)) out.add(m);
        out.sort((a, b) -> String.valueOf(SgRegistries.MATERIAL.getKey(a)).compareTo(String.valueOf(SgRegistries.MATERIAL.getKey(b))));
        return out;
    }

    private static List<String> modsWithMaterials() {
        TreeSet<String> out = new TreeSet<>();
        for (Material m : GearCommand.usable()) out.add(modOf(m));
        return new ArrayList<>(out);
    }

    // ------------------------------------------------------------------------------------------ the stands

    private static int show(CommandSourceStack source, String what, List<Material> materials) throws CommandSyntaxException {
        ServerPlayer player = source.getPlayerOrException();
        int[] r = place(source.getLevel(), player.blockPosition(), player.getDirection(), materials);
        int total = r[0], none = r[1], left = Math.max(0, materials.size() - r[0] - r[1]);
        if (total == 0) {
            source.sendFailure(Component.literal("Nothing to show for " + what + " (no installed material makes a sword or armor)"));
            return 0;
        }
        source.sendSuccess(() -> Component.literal("Set up " + total + " armor stands with " + what
                + (none > 0 ? " (" + none + " make no sword or armor)" : "")
                + (left > 0 ? " (" + left + " more not shown: " + MAX + " at most)" : "")
                + ". Flip gear shading in the mod's settings to compare; /silentcrossroads showcase clear removes them."), true);
        return total;
    }

    /**
     * Puts the stands in rows of 12, starting 3 blocks in front of {@code from} and facing back toward it. Returns how
     * many stands went up and how many materials were skipped for making no sword, pickaxe or armor.
     */
    static int[] place(ServerLevel level, BlockPos from, Direction facing, List<Material> materials) {
        return place(level, from, facing, materials, PER_ROW, 2.0);
    }

    /** As above, with this many stands to a row, this far apart (rows stay 3 blocks apart). */
    public static int[] place(ServerLevel level, BlockPos from, Direction facing, List<Material> materials, int perRow, double spacing) {
        Optional<GearType> sword = GearCommand.find(ResourceLocation.withDefaultNamespace("sword"));
        Optional<GearType> pickaxe = GearCommand.find(ResourceLocation.withDefaultNamespace("pickaxe"));
        List<Optional<GearType>> armor = ARMOR_TYPES.stream().map(t -> GearCommand.find(ResourceLocation.withDefaultNamespace(t))).toList();
        Direction right = facing.getClockWise();
        BlockPos origin = from.relative(facing, 3);
        float yaw = facing.getOpposite().toYRot();
        int placed = 0, skipped = 0;
        for (Material m : materials) {
            if (placed >= MAX) break;
            ItemStack main = make(sword, m), off = make(pickaxe, m);
            List<ItemStack> worn = armor.stream().map(t -> make(t, m)).toList();
            if (main.isEmpty() && off.isEmpty() && worn.stream().allMatch(ItemStack::isEmpty)) {
                skipped++;
                continue;
            }
            int row = placed / perRow, col = placed % perRow;
            double side = (col - (perRow - 1) / 2.0) * spacing;   // across the row, centred on from
            BlockPos column = origin.relative(facing, row * 3).relative(right, (int) Math.floor(side + 0.5));
            BlockPos at = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, column);
            double x = origin.getX() + 0.5 + right.getStepX() * side + facing.getStepX() * row * 3;
            double z = origin.getZ() + 0.5 + right.getStepZ() * side + facing.getStepZ() * row * 3;
            ArmorStand stand = EntityType.ARMOR_STAND.create(level);
            if (stand == null) break;
            CompoundTag flags = new CompoundTag();
            flags.putBoolean("ShowArms", true);
            flags.putBoolean("NoBasePlate", true);
            stand.load(flags);
            stand.moveTo(x, at.getY(), z, yaw, 0f);
            stand.setYHeadRot(yaw);
            stand.setYBodyRot(yaw);
            stand.setNoGravity(true);
            stand.setCustomName(GearCommand.instance(m).getDisplayName(PartTypes.MAIN.get(), ItemStack.EMPTY));
            stand.setCustomNameVisible(true);
            stand.addTag(TAG);
            stand.setItemSlot(EquipmentSlot.MAINHAND, main);
            stand.setItemSlot(EquipmentSlot.OFFHAND, off);
            for (int i = 0; i < ARMOR_SLOTS.size(); i++) stand.setItemSlot(ARMOR_SLOTS.get(i), worn.get(i));
            level.addFreshEntity(stand);
            placed++;
        }
        return new int[]{placed, skipped};
    }

    /** For the server self-test: the showcase of every alloy at world spawn, then cleared. Returns a line for the log. */
    public static String selfTest(ServerLevel level, List<String> problems) {
        List<Material> all = alloys(AlloyData.ALLOYS.stream().map(AlloyData.Entry::id).toList());
        BlockPos spawn = level.getSharedSpawnPos();
        int[] r = place(level, spawn, Direction.NORTH, all);
        List<ArmorStand> stands = level.getEntitiesOfClass(ArmorStand.class, new net.minecraft.world.phys.AABB(spawn).inflate(128),
                s -> s.getTags().contains(TAG));
        long dressed = stands.stream().filter(s -> !s.getItemBySlot(EquipmentSlot.MAINHAND).isEmpty()
                || !s.getItemBySlot(EquipmentSlot.CHEST).isEmpty()).count();
        stands.forEach(ArmorStand::discard);
        if (r[0] + r[1] != Math.min(all.size(), MAX)) problems.add("showcase put up " + r[0] + " stands and skipped " + r[1] + " for " + all.size() + " alloys");
        if (dressed != r[0]) problems.add("showcase: only " + dressed + " of " + r[0] + " stands wear or hold gear");
        return r[0] + " stands for " + all.size() + " alloys (" + r[1] + " skipped), " + dressed + " wearing or holding gear";
    }

    /** Gear of this type from the material, with its stats worked out, or empty. */
    private static ItemStack make(Optional<GearType> type, Material m) {
        if (type.isEmpty()) return ItemStack.EMPTY;
        try {
            ItemStack stack = GearCommand.preview(type.get(), m);
            if (!stack.isEmpty()) GearData.recalculateGearData(stack, null);
            return stack;
        } catch (RuntimeException e) {
            SilentCrossroads.LOGGER.warn("Silent Crossroads: showcase couldn't build {} from {}", type.get(), SgRegistries.MATERIAL.getKey(m), e);
            return ItemStack.EMPTY;
        }
    }

    private static int clear(CommandSourceStack source) throws CommandSyntaxException {
        ServerPlayer player = source.getPlayerOrException();
        List<ArmorStand> stands = source.getLevel().getEntitiesOfClass(ArmorStand.class, player.getBoundingBox().inflate(128),
                s -> s.getTags().contains(TAG));
        stands.forEach(ArmorStand::discard);
        int n = stands.size();
        source.sendSuccess(() -> Component.literal("Removed " + n + " showcase armor stands"), true);
        return n;
    }
}
