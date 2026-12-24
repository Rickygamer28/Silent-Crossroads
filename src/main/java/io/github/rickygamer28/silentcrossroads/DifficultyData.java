package io.github.rickygamer28.silentcrossroads;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.fml.loading.FMLPaths;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.property.HarvestTier;
import net.silentchaos512.gear.api.util.PropertyKey;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.gear.GearProperties;
import net.silentchaos512.gear.setup.gear.GearTypes;
import net.silentchaos512.gear.setup.gear.PartTypes;

import javax.annotation.Nullable;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * How hard each material is to get, for the JEI/EMI difficulty pages (compat/RecipeViewerInfo) and the material
 * export. Three sources, first match wins:
 * <ol>
 * <li>the modpack's file, config/silentcrossroads/difficulty.json: facts about other mods' materials (where they come
 * from, which dimension, a boss, what they're made from...), scored with the same rules as ours
 * (difficulty_rules.json, which tools/difficulty_info.py writes from tools/metal_difficulty.py), or a score set
 * outright. It can also add dimensions, and re-score one of ours;</li>
 * <li>Silent Crossroads' own scores (material_difficulty.json, from the same tools);</li>
 * <li>for any other metal or gem, an estimate from its mining tier (the file can turn this off).</li>
 * </ol>
 * Only the scores are shown: balancing a material's stats by its score happens when the mod is built, so it only
 * applies to Silent Crossroads' own materials. The file is read again when it changes.
 */
public final class DifficultyData {
    private DifficultyData() {}

    public enum Origin { CROSSROADS, PACK, ESTIMATE }

    /**
     * One material's score and where it comes from. Names in parents/from/after are translation keys; dimKey is a
     * translation key for a known dimension, dimName the pack file's own name for one it adds.
     */
    public record Info(double d, int band, String src, @Nullable String dimKey, @Nullable String dimName,
                       @Nullable String rarity, @Nullable String boss, List<String> parents, List<String> from,
                       List<String> after, boolean danger, boolean time, Origin origin, @Nullable String tier) {}

    private static final String ASSETS = "/assets/" + SilentCrossroads.MOD_ID + "/";

    private static JsonObject rules;
    private static Map<ResourceLocation, Info> builtIn;
    private static JsonObject pack = new JsonObject();
    private static long packStamp = Long.MIN_VALUE;
    private static final Map<ResourceLocation, Info> packScores = new HashMap<>();
    private static final Set<ResourceLocation> failed = new HashSet<>();
    private static final List<String> problems = new ArrayList<>();

    public static Path file() {
        return FMLPaths.CONFIGDIR.get().resolve(SilentCrossroads.MOD_ID).resolve("difficulty.json");
    }

    // ------------------------------------------------------------------------------------------ lookups

    /** A material's score, or null when it has none (no entry, and no mining tier to estimate from). */
    @Nullable
    public static synchronized Info get(ResourceLocation id, @Nullable Material material) {
        refresh();
        Info info = packScores.get(id);
        if (info == null && materials().containsKey(id.toString())) info = score(id, new HashSet<>());
        if (info != null) return info;
        if (SilentCrossroads.MOD_ID.equals(id.getNamespace())) return builtIn().get(id);
        return material == null || !estimating() ? null : estimate(material);
    }

    /** Problems with the pack file (unknown dimensions, sources, rarities...), for the log and the self-test. */
    public static synchronized List<String> problems() {
        refresh();
        for (String id : materials().keySet()) {
            ResourceLocation rl = ResourceLocation.tryParse(id);
            if (rl != null && !packScores.containsKey(rl)) score(rl, new HashSet<>());
        }
        return List.copyOf(problems);
    }

    /** How many materials the pack file scores. */
    public static synchronized int packEntries() {
        refresh();
        return materials().size();
    }

    // ------------------------------------------------------------------------------------------ the pack file

    private static Map<String, JsonElement> materials() {
        return pack.has("materials") && pack.get("materials").isJsonObject() ? pack.getAsJsonObject("materials").asMap() : Map.of();
    }

    private static boolean estimating() {
        return !pack.has("estimate_from_mining_tier") || pack.get("estimate_from_mining_tier").getAsBoolean();
    }

    /** Reads the pack file again if it changed (or writes the example the first time). */
    private static void refresh() {
        Path path = file();
        long stamp;
        try {
            if (!Files.exists(path)) writeExample(path);
            stamp = Files.exists(path) ? Files.getLastModifiedTime(path).toMillis() : -1;
        } catch (Exception e) {
            stamp = -1;
        }
        if (stamp == packStamp) return;
        packStamp = stamp;
        packScores.clear();
        failed.clear();
        problems.clear();
        pack = new JsonObject();
        if (stamp < 0) return;
        try (Reader r = Files.newBufferedReader(path, StandardCharsets.UTF_8)) {
            JsonElement e = JsonParser.parseReader(r);
            if (e.isJsonObject()) pack = e.getAsJsonObject();
            else problems.add(path.getFileName() + " isn't a JSON object");
        } catch (Exception e) {
            problems.add("couldn't read " + path.getFileName() + ": " + e.getMessage());
        }
        if (pack.has("materials") && !pack.get("materials").isJsonObject()) problems.add("\"materials\" isn't an object");
        if (pack.has("dimensions") && !pack.get("dimensions").isJsonObject()) problems.add("\"dimensions\" isn't an object");
        int n = materials().size();
        if (n > 0) SilentCrossroads.LOGGER.info("Silent Crossroads: {} scores {} materials", path.getFileName(), n);
    }

    private static void writeExample(Path path) throws Exception {
        JsonObject root = new JsonObject();
        JsonArray help = new JsonArray();
        for (String line : new String[]{
                "Difficulty scores for other mods' Silent Gear materials, shown on their JEI/EMI difficulty pages and in",
                "/silentcrossroads export materials. Keys starting with _ are ignored; rename \"_materials\" and \"_dimensions\"",
                "to \"materials\" and \"dimensions\" to use the examples. Each material is scored with Silent Crossroads' own rules:",
                "source: ore (rarity common/uncommon/rare, dimension), mob or chest (dimension), boss (boss, boss_tier 1-4),",
                "fishing, or crafted/farmed/machine (from: the materials it's made from; base when it has none).",
                "Optional: steps (how many recipe steps, a quarter point each past the first, at most 1), gate (a lock in",
                "points), danger and time (true for a quarter point, or a number), after (materials it comes after in its",
                "mod: a quarter point past the hardest). Or set \"difficulty\" outright. Dimensions Silent Crossroads knows:",
                "overworld, nether, end, bumblezone, undergarden, antarchy, twilight, aether, mining, otherside, pastel;",
                "add others under dimensions (entry: what getting in costs, danger: monsters there, name: shown in JEI).",
                "Metals and gems without a score are estimated from their mining tier unless estimate_from_mining_tier is false.",
                "Only the score is shown: stats are balanced for Silent Crossroads' own materials when the mod is built."}) {
            help.add(line);
        }
        root.add("_help", help);
        root.addProperty("estimate_from_mining_tier", true);
        JsonObject dims = new JsonObject();
        JsonObject sky = new JsonObject();
        sky.addProperty("name", "the Sky Realm");
        sky.addProperty("entry", 1.0);
        sky.addProperty("danger", 0.25);
        dims.add("examplemod:sky_realm", sky);
        root.add("_dimensions", dims);
        JsonObject mats = new JsonObject();
        mats.add("examplemod:mythril", obj("source", "ore", "rarity", "rare", "dimension", "nether"));
        mats.add("examplemod:skysteel", obj("source", "ore", "rarity", "uncommon", "dimension", "examplemod:sky_realm"));
        JsonObject wyvern = obj("source", "boss", "boss", "the Wyvern");
        wyvern.addProperty("boss_tier", 2);
        mats.add("examplemod:wyvern_scale", wyvern);
        JsonObject alloy = obj("source", "crafted");
        JsonArray from = new JsonArray();
        from.add("examplemod:mythril");
        from.add("examplemod:skysteel");
        alloy.add("from", from);
        alloy.addProperty("steps", 2);
        mats.add("examplemod:mythril_skysteel", alloy);
        JsonObject set = new JsonObject();
        set.addProperty("difficulty", 3.5);
        mats.add("examplemod:odd_gem", set);
        root.add("_materials", mats);
        root.add("materials", new JsonObject());
        Files.createDirectories(path.getParent());
        Files.writeString(path, new GsonBuilder().setPrettyPrinting().create().toJson(root) + "\n", StandardCharsets.UTF_8);
    }

    private static JsonObject obj(String... kv) {
        JsonObject o = new JsonObject();
        for (int i = 0; i + 1 < kv.length; i += 2) o.addProperty(kv[i], kv[i + 1]);
        return o;
    }

    // ------------------------------------------------------------------------------------------ scoring

    private static JsonObject rules() {
        if (rules == null) rules = read("difficulty_rules.json");
        return rules;
    }

    private static Map<ResourceLocation, Info> builtIn() {
        if (builtIn != null) return builtIn;
        Map<ResourceLocation, Info> map = new HashMap<>();
        for (Map.Entry<String, JsonElement> e : read("material_difficulty.json").entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            JsonObject x = e.getValue().getAsJsonObject();
            String dim = str(x, "dim");
            map.put(SilentCrossroads.id(e.getKey()), new Info(x.get("d").getAsDouble(), x.get("band").getAsInt(),
                    str(x, "src"), dim == null ? null : "jei.silentcrossroads.difficulty.dim." + dim, null,
                    str(x, "rarity"), str(x, "boss"), strings(x, "parents"), strings(x, "from"), strings(x, "after"),
                    x.has("danger"), x.has("time"), Origin.CROSSROADS, null));
        }
        builtIn = map;
        return map;
    }

    /** Scores one of the pack file's materials (and caches it); seen stops loops through from/after. */
    @Nullable
    private static Info score(ResourceLocation id, Set<ResourceLocation> seen) {
        Info cached = packScores.get(id);
        if (cached != null || failed.contains(id)) return cached;
        if (seen.contains(id)) {
            problems.add(id + ": its from/after lists loop back to it");
            return null;
        }
        seen.add(id);
        Info info = scoreNew(id, seen);
        seen.remove(id);
        if (info == null) failed.add(id);
        else packScores.put(id, info);
        return info;
    }

    @Nullable
    private static Info scoreNew(ResourceLocation id, Set<ResourceLocation> seen) {
        JsonElement el = materials().get(id.toString());
        if (el == null || !el.isJsonObject()) {
            if (el != null) problems.add(id + ": not a JSON object");
            return null;
        }
        JsonObject x = el.getAsJsonObject();
        JsonObject r = rules();
        String src = str(x, "source");
        String dimKey = null, dimName = null, rarity = null, boss = null;
        double base, dimDanger = 0;
        List<String> fromKeys = new ArrayList<>(), afterKeys = new ArrayList<>();
        if (x.has("difficulty")) {
            base = num(x, "difficulty", 1.0);
            if (src == null) src = "custom";
        } else if (src == null) {
            problems.add(id + ": needs a \"source\" or a \"difficulty\"");
            return null;
        } else {
            src = src.toLowerCase(Locale.ROOT);
            switch (src) {
                case "ore", "mob", "chest" -> {
                    String dim = str(x, "dimension");
                    if (dim == null) dim = "overworld";
                    double[] cost = new double[2];
                    String[] names = dimension(id, dim, cost);
                    dimKey = names[0];
                    dimName = names[1];
                    dimDanger = cost[1];
                    if (src.equals("ore")) {
                        rarity = str(x, "rarity") == null ? "common" : str(x, "rarity").toLowerCase(Locale.ROOT);
                        if (!r.getAsJsonObject("ore").has(rarity)) {
                            problems.add(id + ": rarity \"" + rarity + "\" isn't common, uncommon or rare");
                            rarity = "common";
                        }
                        base = r.getAsJsonObject("ore").get(rarity).getAsDouble();
                    } else {
                        base = r.get(src).getAsDouble();
                    }
                    base += cost[0] + cost[1];
                }
                case "boss" -> {
                    int tier = (int) num(x, "boss_tier", 1);
                    JsonObject bosses = r.getAsJsonObject("boss");
                    if (!bosses.has(String.valueOf(tier))) {
                        problems.add(id + ": boss_tier " + tier + " isn't 1 to 4");
                        tier = Math.max(1, Math.min(4, tier));
                    }
                    base = bosses.get(String.valueOf(tier)).getAsDouble();
                    boss = str(x, "boss") == null ? "?" : str(x, "boss");
                }
                case "fishing" -> base = r.get("fishing").getAsDouble();
                case "crafted", "farmed", "machine" -> base = num(x, "base", 1.0);
                default -> {
                    problems.add(id + ": source \"" + src + "\" isn't ore, mob, chest, boss, fishing, crafted, farmed or machine");
                    return null;
                }
            }
            // never easier than what it is made from
            for (String f : strings(x, "from")) {
                fromKeys.add(nameKey(f));
                Double d = other(id, f, seen);
                if (d != null) base = Math.max(base, d);
            }
            int steps = (int) num(x, "steps", 1);
            base += Math.min(r.get("steps_max").getAsDouble(), r.get("step").getAsDouble() * Math.max(0, steps - 1));
            base += num(x, "gate", 0);
        }
        boolean danger = flag(x, "danger"), time = flag(x, "time");
        double total = base + amount(x, "danger", r.get("danger").getAsDouble()) + amount(x, "time", r.get("time").getAsDouble());
        for (String a : strings(x, "after")) {
            afterKeys.add(nameKey(a));
            Double d = other(id, a, seen);
            if (d != null) total = Math.max(total, d + r.get("after").getAsDouble());
        }
        total = Math.max(1.0, Math.min(5.0, Math.round(total * 100) / 100.0));
        if (x.has("difficulty") && (base < 1 || base > 5)) problems.add(id + ": difficulty " + base + " is outside 1 to 5");
        return new Info(total, band(total), src, dimKey, dimName, rarity, boss, List.of(), fromKeys, afterKeys,
                danger || dimDanger > 0, time, Origin.PACK, null);
    }

    /** Another material's score, for from/after: the pack's, ours, or none (a missing one is a problem). */
    @Nullable
    private static Double other(ResourceLocation id, String ref, Set<ResourceLocation> seen) {
        ResourceLocation rl = ResourceLocation.tryParse(ref.contains(":") ? ref : SilentCrossroads.MOD_ID + ":" + ref);
        if (rl == null) {
            problems.add(id + ": \"" + ref + "\" isn't a material id");
            return null;
        }
        if (materials().containsKey(rl.toString())) {
            Info i = score(rl, seen);
            return i == null ? null : i.d();
        }
        Info ours = SilentCrossroads.MOD_ID.equals(rl.getNamespace()) ? builtIn().get(rl) : null;
        if (ours != null) return ours.d();
        problems.add(id + ": \"" + ref + "\" has no score (add it to materials too)");
        return null;
    }

    /** The dimension's entry cost and danger into cost[0..1]; returns {translation key, own name}. */
    private static String[] dimension(ResourceLocation id, String dim, double[] cost) {
        JsonObject mine = pack.has("dimensions") && pack.get("dimensions").isJsonObject() ? pack.getAsJsonObject("dimensions") : new JsonObject();
        if (mine.has(dim) && mine.get(dim).isJsonObject()) {
            JsonObject d = mine.getAsJsonObject(dim);
            cost[0] = num(d, "entry", 1.0);
            cost[1] = num(d, "danger", 0.0);
            String name = str(d, "name");
            return new String[]{null, name == null ? dim : name};
        }
        JsonObject known = rules().getAsJsonObject("dimensions");
        if (known.has(dim)) {
            JsonObject d = known.getAsJsonObject(dim);
            cost[0] = d.get("entry").getAsDouble();
            cost[1] = d.get("danger").getAsDouble();
            return new String[]{d.get("lang").getAsString(), null};
        }
        problems.add(id + ": dimension \"" + dim + "\" is unknown; add it under \"dimensions\" (counted as a mod's dimension, +1, for now)");
        JsonObject mod = known.getAsJsonObject("mod");
        cost[0] = mod.get("entry").getAsDouble();
        cost[1] = 0;
        return new String[]{null, dim};
    }

    /**
     * An estimate from the material's mining tier, for metals and gems only (wood, stone, bone and the like would put a
     * difficulty page on every plank and cobblestone), or null.
     */
    @Nullable
    private static Info estimate(Material material) {
        HarvestTier tier;
        try {
            boolean metalOrGem = material.getCategories().stream()
                    .anyMatch(c -> c.getName().equals("metal") || c.getName().equals("gem"));
            if (!metalOrGem) return null;
            tier = material.getProperty(MaterialInstance.of(material), PartTypes.MAIN.get(),
                    PropertyKey.of(GearProperties.HARVEST_TIER, GearTypes.ALL));
        } catch (RuntimeException e) {
            return null;
        }
        if (tier == null || tier.name() == null || tier.name().isEmpty()) return null;
        JsonObject r = rules();
        String name = tier.name().toLowerCase(Locale.ROOT);
        double d;
        if (r.getAsJsonObject("tiers").has(name)) {
            d = r.getAsJsonObject("tiers").get(name).getAsDouble();
        } else {
            int level;
            try {
                level = Integer.parseInt(tier.levelHint().orElse("2").trim());
            } catch (NumberFormatException e) {
                level = 2;
            }
            JsonObject hints = r.getAsJsonObject("level_hints");
            d = hints.get(String.valueOf(Math.max(0, Math.min(5, level)))).getAsDouble();
        }
        return new Info(d, band(d), "estimate", null, null, null, null, List.of(), List.of(), List.of(), false, false,
                Origin.ESTIMATE, tier.name());
    }

    private static int band(double d) {
        JsonArray bands = rules().getAsJsonArray("bands");
        for (int i = 0; i < bands.size(); i++) if (d <= bands.get(i).getAsDouble() + 1e-9) return i + 1;
        return bands.size();
    }

    // ------------------------------------------------------------------------------------------ helpers

    /** The usual Silent Gear name key for a material id ("mod:steel" -> material.mod.steel). */
    private static String nameKey(String ref) {
        ResourceLocation rl = ResourceLocation.tryParse(ref.contains(":") ? ref : SilentCrossroads.MOD_ID + ":" + ref);
        return rl == null ? ref : "material." + rl.getNamespace() + "." + rl.getPath();
    }

    private static boolean flag(JsonObject x, String key) {
        if (!x.has(key) || !x.get(key).isJsonPrimitive()) return false;
        var p = x.getAsJsonPrimitive(key);
        return p.isBoolean() ? p.getAsBoolean() : p.isNumber() && p.getAsDouble() > 0;
    }

    private static double amount(JsonObject x, String key, double ifTrue) {
        if (!x.has(key) || !x.get(key).isJsonPrimitive()) return 0;
        var p = x.getAsJsonPrimitive(key);
        if (p.isBoolean()) return p.getAsBoolean() ? ifTrue : 0;
        return p.isNumber() ? p.getAsDouble() : 0;
    }

    private static double num(JsonObject x, String key, double def) {
        try {
            return x.has(key) ? x.get(key).getAsDouble() : def;
        } catch (RuntimeException e) {
            problems.add("\"" + key + "\" isn't a number: " + x.get(key) + " in " + x);
            return def;
        }
    }

    @Nullable
    private static String str(JsonObject x, String key) {
        return x.has(key) && x.get(key).isJsonPrimitive() ? x.get(key).getAsString() : null;
    }

    private static List<String> strings(JsonObject x, String key) {
        if (!x.has(key)) return List.of();
        List<String> out = new ArrayList<>();
        if (x.get(key).isJsonArray()) {
            for (JsonElement e : x.getAsJsonArray(key)) if (e.isJsonPrimitive()) out.add(e.getAsString());
        } else if (x.get(key).isJsonPrimitive()) {
            out.add(x.get(key).getAsString());
        }
        return out;
    }

    private static JsonObject read(String name) {
        try (InputStream in = DifficultyData.class.getResourceAsStream(ASSETS + name)) {
            if (in == null) return new JsonObject();
            JsonElement e = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8));
            return e.isJsonObject() ? e.getAsJsonObject() : new JsonObject();
        } catch (Exception e) {
            SilentCrossroads.LOGGER.warn("Silent Crossroads: couldn't read {}", name, e);
            return new JsonObject();
        }
    }
}
