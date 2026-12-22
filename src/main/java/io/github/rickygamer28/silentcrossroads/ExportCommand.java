package io.github.rickygamer28.silentcrossroads;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.material.IMaterialCategory;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.api.property.HarvestTier;
import net.silentchaos512.gear.api.property.NumberProperty;
import net.silentchaos512.gear.api.property.TraitListPropertyValue;
import net.silentchaos512.gear.api.traits.TraitInstance;
import net.silentchaos512.gear.api.util.PropertyKey;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.GearProperties;
import net.silentchaos512.gear.setup.gear.GearTypes;
import net.silentchaos512.gear.setup.gear.PartTypes;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.Function;
import java.util.function.Supplier;

/**
 * /silentcrossroads export materials [usable|crossroads|alloys|all]: writes the materials' head stats, traits and
 * stage to a spreadsheet (CSV) in the game folder, for pack makers who rebalance with datapacks. Operators only.
 * <ul>
 * <li>usable (default): every Silent Gear material that can be made in this pack</li>
 * <li>crossroads: Silent Crossroads' own, usable ones</li>
 * <li>alloys: all 108 Crossroads alloys with their stats; ones not in this game (mods missing, or left out by the
 * startup config) say "no" under "in game"</li>
 * <li>all: every material that loaded, usable or not</li>
 * </ul>
 */
public final class ExportCommand {
    private ExportCommand() {}

    private static final List<String> SCOPES = List.of("usable", "crossroads", "alloys", "all");
    private static final String[] STAGES = {"", "early game", "mid game", "late game", "endgame", "the very top"};

    public static void register(RegisterCommandsEvent event) {
        var materials = Commands.literal("materials").executes(ctx -> export(ctx, "usable"));
        for (String scope : SCOPES) materials.then(Commands.literal(scope).executes(ctx -> export(ctx, scope)));
        event.getDispatcher().register(Commands.literal(SilentCrossroads.MOD_ID)
                .then(Commands.literal("export").requires(s -> s.hasPermission(2)).then(materials)));
    }

    // ------------------------------------------------------------------------------------------ columns

    private record Column(String name, Function<Row, String> value) {}

    private record Row(ResourceLocation id, Material material, MaterialInstance instance, PartType main, boolean usable) {}

    private static Column number(String name, Supplier<NumberProperty> property) {
        return new Column(name, r -> {
            try {
                Float v = r.material().getProperty(r.instance(), r.main(), PropertyKey.of(property, GearTypes.ALL));
                return v == null ? "" : format(v);
            } catch (RuntimeException e) {
                return "";
            }
        });
    }

    private static final List<Column> COLUMNS = List.of(
            new Column("id", r -> r.id().toString()),
            new Column("name", r -> r.material() != null ? name(r.material())
                    : ourName("material." + r.id().getNamespace() + "." + r.id().getPath(), r.id().getPath())),
            new Column("mod", r -> r.id().getNamespace()),
            new Column("in game", r -> r.usable() ? "yes" : "no"),
            new Column("categories", r -> String.join(" ", r.material().getCategories().stream().map(IMaterialCategory::getName).sorted().toList())),
            new Column("stage", r -> {
                JsonObject d = difficulty(r.id());
                int band = d == null || !d.has("band") ? 0 : d.get("band").getAsInt();
                return band > 0 && band < STAGES.length ? STAGES[band] : "";
            }),
            new Column("difficulty", r -> {
                JsonObject d = difficulty(r.id());
                return d == null || !d.has("d") ? "" : format(d.get("d").getAsFloat());
            }),
            new Column("alloy of", r -> {
                AlloyData.Entry a = alloy(r.id());
                return a == null ? "" : String.join(" + ", a.inputs().stream().map(t -> t.replace("c:molten_", "")).toList());
            }),
            new Column("alloy mods", r -> {
                AlloyData.Entry a = alloy(r.id());
                return a == null ? "" : String.join(" + ", a.mods());
            }),
            new Column("harvest tier", r -> {
                try {
                    HarvestTier t = r.material().getProperty(r.instance(), r.main(), PropertyKey.of(GearProperties.HARVEST_TIER, GearTypes.ALL));
                    return t == null ? "" : t.name();
                } catch (RuntimeException e) {
                    return "";
                }
            }),
            number("durability", GearProperties.DURABILITY),
            number("armor durability", GearProperties.ARMOR_DURABILITY),
            number("harvest speed", GearProperties.HARVEST_SPEED),
            number("attack damage", GearProperties.ATTACK_DAMAGE),
            number("attack speed", GearProperties.ATTACK_SPEED),
            number("magic damage", GearProperties.MAGIC_DAMAGE),
            number("ranged damage", GearProperties.RANGED_DAMAGE),
            number("draw speed", GearProperties.DRAW_SPEED),
            number("armor", GearProperties.ARMOR),
            number("armor toughness", GearProperties.ARMOR_TOUGHNESS),
            number("knockback resistance", GearProperties.KNOCKBACK_RESISTANCE),
            number("magic armor", GearProperties.MAGIC_ARMOR),
            number("enchantment value", GearProperties.ENCHANTMENT_VALUE),
            number("charging value", GearProperties.CHARGING_VALUE),
            number("rarity", GearProperties.RARITY),
            new Column("traits", ExportCommand::traits),
            new Column("parts", r -> String.join(" ", r.material().getPartTypes(r.instance()).stream()
                    .map(p -> {
                        ResourceLocation k = SgRegistries.PART_TYPE.getKey(p);
                        return k == null ? "?" : (k.getNamespace().equals("silentgear") ? k.getPath() : k.toString());
                    }).sorted().toList())));

    /** The head's traits: "id level", with the gear they're for when not all gear, separated by "; ". */
    @SuppressWarnings("unchecked")
    private static String traits(Row r) {
        List<String> out = new ArrayList<>();
        try {
            for (PropertyKey<?, ?> key : r.material().getPropertyKeys(r.instance(), r.main())) {
                if (key.property() != GearProperties.TRAITS.get()) continue;
                var k = (PropertyKey<List<TraitInstance>, TraitListPropertyValue>) key;
                List<TraitInstance> list = r.material().getProperty(r.instance(), r.main(), k);
                if (list == null) continue;
                GearType gear = key.gearType();
                ResourceLocation gearId = SgRegistries.GEAR_TYPE.getKey(gear);
                String forGear = gear == GearTypes.ALL.get() || gearId == null ? "" : " (" + gearId.getPath() + ")";
                for (TraitInstance t : list) {
                    ResourceLocation id = t.getTraitId();
                    String name = id.getNamespace().equals("silentgear") ? id.getPath() : id.toString();
                    out.add(name + " " + t.getLevel() + forGear);
                }
            }
        } catch (RuntimeException e) {
            return "";
        }
        return String.join("; ", out);
    }

    // ------------------------------------------------------------------------------------------ export

    private static int export(CommandContext<CommandSourceStack> ctx, String scope) {
        CommandSourceStack source = ctx.getSource();
        java.util.Set<Material> usable = java.util.Collections.newSetFromMap(new java.util.IdentityHashMap<>());
        usable.addAll(GearCommand.usable());
        List<Row> rows = new ArrayList<>();
        PartType main = PartTypes.MAIN.get();
        // every material that loaded: getValues() would leave out child materials and ones Silent Gear marks invalid
        // (no item to make them from), which "all" and "alloys" are meant to show
        for (Map.Entry<ResourceLocation, Material> entry : SgRegistries.MATERIAL.entrySet()) {
            ResourceLocation id = entry.getKey();
            Material m = entry.getValue();
            if (id == null || m == null) continue;
            boolean keep = switch (scope) {
                case "crossroads" -> id.getNamespace().equals(SilentCrossroads.MOD_ID) && usable.contains(m);
                case "alloys" -> alloy(id) != null;
                case "all" -> true;
                default -> usable.contains(m);
            };
            if (keep) rows.add(new Row(id, m, MaterialInstance.of(m), main, usable.contains(m)));
        }
        if (scope.equals("alloys")) {
            // every Crossroads alloy gets a row, so the ids for disabled_alloys are all listed (normally each one's
            // material loaded above; this only fills in if one didn't)
            java.util.Set<ResourceLocation> have = new java.util.HashSet<>();
            for (Row r : rows) have.add(r.id());
            for (AlloyData.Entry a : AlloyData.ALLOYS) {
                ResourceLocation id = SilentCrossroads.id(a.id());
                if (!have.contains(id)) rows.add(new Row(id, null, null, main, false));
            }
        }
        rows.sort(Comparator.comparing((Row r) -> r.id().getNamespace()).thenComparing(r -> r.id().getPath()));
        if (rows.isEmpty()) {
            source.sendFailure(Component.literal("No materials to export for \"" + scope + "\""));
            return 0;
        }

        Path dir = FMLPaths.GAMEDIR.get().resolve(SilentCrossroads.MOD_ID).resolve("export");
        Path file = dir.resolve("materials-" + scope + ".csv");
        try {
            Files.createDirectories(dir);
            try (Writer w = Files.newBufferedWriter(file, StandardCharsets.UTF_8)) {
                w.write('\uFEFF'); // so Excel reads the names as UTF-8
                w.write(String.join(",", COLUMNS.stream().map(c -> csv(c.name())).toList()));
                w.write("\r\n");
                for (Row r : rows) {
                    List<String> cells = new ArrayList<>();
                    for (Column c : COLUMNS) {
                        String v;
                        try {
                            v = c.value().apply(r);
                        } catch (RuntimeException e) {
                            v = "";
                        }
                        cells.add(csv(v));
                    }
                    w.write(String.join(",", cells));
                    w.write("\r\n");
                }
            }
        } catch (Exception e) {
            SilentCrossroads.LOGGER.error("Could not write {}", file, e);
            source.sendFailure(Component.literal("Could not write " + file + ": " + e.getMessage()));
            return 0;
        }
        String shown = FMLPaths.GAMEDIR.get().relativize(file).toString();
        int n = rows.size();
        // in single player the path opens the file; on a server it's on the server's disk, so it's just text
        boolean local = !source.getServer().isDedicatedServer();
        source.sendSuccess(() -> Component.literal("Exported " + n + " materials to ").append(
                Component.literal(shown).withStyle(s -> local ? s.withUnderlined(true)
                        .withClickEvent(new ClickEvent(ClickEvent.Action.OPEN_FILE, file.toAbsolutePath().toString()))
                        .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.literal("Open the file"))) : s)), true);
        return n;
    }

    private static String csv(String v) {
        if (v == null) return "";
        if (v.indexOf(',') < 0 && v.indexOf('"') < 0 && v.indexOf('\n') < 0) return v;
        return '"' + v.replace("\"", "\"\"") + '"';
    }

    private static String format(float v) {
        if (v == Math.rint(v) && Math.abs(v) < 1e7) return Integer.toString((int) v);
        return String.format(Locale.ROOT, "%.3f", v).replaceAll("0+$", "").replaceAll("\\.$", "");
    }

    // ------------------------------------------------------------------------------------------ lookups

    private static Map<String, AlloyData.Entry> alloys;
    private static Map<String, JsonObject> difficulties;
    private static Map<String, String> ourNames;

    private static AlloyData.Entry alloy(ResourceLocation id) {
        if (!id.getNamespace().equals(SilentCrossroads.MOD_ID)) return null;
        if (alloys == null) {
            Map<String, AlloyData.Entry> map = new HashMap<>();
            for (AlloyData.Entry a : AlloyData.ALLOYS) map.put(a.id(), a);
            alloys = map;
        }
        return alloys.get(id.getPath());
    }

    /** How hard a Crossroads material is to get (material_difficulty.json): band 1-5 and difficulty d. */
    private static JsonObject difficulty(ResourceLocation id) {
        if (!id.getNamespace().equals(SilentCrossroads.MOD_ID)) return null;
        if (difficulties == null) {
            Map<String, JsonObject> map = new HashMap<>();
            for (Map.Entry<String, JsonElement> e : json("/assets/" + SilentCrossroads.MOD_ID + "/material_difficulty.json").entrySet()) {
                if (e.getValue().isJsonObject()) map.put(e.getKey(), e.getValue().getAsJsonObject());
            }
            difficulties = map;
        }
        return difficulties.get(id.getPath());
    }

    /**
     * The material's name. A dedicated server has no mod language files, so ours come from the en_us file in the jar
     * and other mods' fall back to the id written out as words.
     */
    private static String name(Material m) {
        Component c = m.getDisplayName(MaterialInstance.of(m), PartTypes.MAIN.get());
        if (c.getContents() instanceof net.minecraft.network.chat.contents.TranslatableContents t) {
            String key = t.getKey();
            if (Language.getInstance().has(key)) return c.getString();
            return ourName(key, key.substring(key.lastIndexOf('.') + 1));
        }
        return c.getString();
    }

    /** A name from our en_us file, or the id written out as words ("kinetic_brass" -> "Kinetic Brass"). */
    private static String ourName(String key, String id) {
        if (ourNames == null) {
            Map<String, String> map = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : json("/assets/" + SilentCrossroads.MOD_ID + "/lang/en_us.json").entrySet()) {
                if (e.getValue().isJsonPrimitive()) map.put(e.getKey(), e.getValue().getAsString());
            }
            ourNames = map;
        }
        String ours = ourNames.get(key);
        if (ours != null) return ours;
        StringBuilder b = new StringBuilder();
        for (String word : id.split("_")) {
            if (word.isEmpty()) continue;
            if (b.length() > 0) b.append(' ');
            b.append(Character.toUpperCase(word.charAt(0))).append(word.substring(1));
        }
        return b.toString();
    }

    private static JsonObject json(String path) {
        try (InputStream in = ExportCommand.class.getResourceAsStream(path)) {
            if (in == null) return new JsonObject();
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (Exception e) {
            SilentCrossroads.LOGGER.warn("Could not read {}", path, e);
            return new JsonObject();
        }
    }
}
