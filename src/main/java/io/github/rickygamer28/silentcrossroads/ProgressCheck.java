package io.github.rickygamer28.silentcrossroads;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import io.github.rickygamer28.silentcrossroads.bonus.BonusData;
import io.github.rickygamer28.silentcrossroads.bonus.BonusEngine;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeManager;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.util.DataResource;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.item.GearItemSet;
import net.silentchaos512.gear.item.gear.GearArmorItem;
import net.silentchaos512.gear.setup.GearItemSets;
import net.silentchaos512.gear.setup.SgRegistries;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Checks at server start, when the JVM runs with -Dsilentcrossroads.selftest=true (the CI server test does):
 * <ul>
 * <li>the difficulty data (material_difficulty.json, tools/difficulty_info.py) has an entry for every Silent
 * Crossroads material that loaded and none for one that didn't, with a score from 1 to 5 in the right band;</li>
 * <li>the modpack's difficulty file (config/silentcrossroads/difficulty.json, DifficultyData) reads without problems;</li>
 * <li>every progression advancement loaded (tools/guide.py, progress_advancements);</li>
 * <li>a full set of one hard metal's armor and one of an alloy's are told apart, so the right one of the two full-set
 * advancements is awarded (BonusEngine.awardFullSet), and three pieces give none;</li>
 * <li>every block of ours that needs the right tool to drop is in a mineable tag;</li>
 * <li>a Gear Forge alloy a datapack adds (recipe type silentcrossroads:gear_forge_alloy) is read, and the Gear Forge's
 * list of alloys includes it: the CI run ships one in the world's datapacks (pack "file/sc_test").</li>
 * </ul>
 * Anything wrong is logged as an error, which fails the CI run.
 */
public final class ProgressCheck {
    private static final String[] PROGRESS = {"band_1", "band_2", "band_3", "band_4", "band_5", "alloy_early",
            "alloy_mid", "alloy_late", "alloy_endgame", "every_road", "full_metal_set", "full_alloy_set"};
    /** An alloy with a set bonus whose metals need no other mod (BonusCheck uses it too). */
    private static final String ALLOY = "arcane_conduit";
    /** The datapack recipe the CI run adds. */
    private static final ResourceLocation TEST_RECIPE = ResourceLocation.fromNamespaceAndPath("sc_test", "test_alloy");

    private ProgressCheck() {}

    public static void onServerStarted(ServerStartedEvent event) {
        if (!Boolean.getBoolean("silentcrossroads.selftest")) return;
        List<String> problems = new ArrayList<>();
        try {
            run(event.getServer(), problems);
        } catch (Throwable t) {
            problems.add("crashed: " + t);
        }
        // every block of ours that only drops with the right tool is mineable by some tool: otherwise breaking it is
        // slow with anything and drops nothing (the Gear Forge's bricks once were)
        try {
            int blocks = 0;
            for (var entry : net.minecraft.core.registries.BuiltInRegistries.BLOCK.entrySet()) {
                if (!SilentCrossroads.MOD_ID.equals(entry.getKey().location().getNamespace())) continue;
                var state = entry.getValue().defaultBlockState();
                blocks++;
                if (!state.requiresCorrectToolForDrops()) continue;
                boolean tool = state.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_PICKAXE) || state.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_AXE)
                        || state.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_SHOVEL) || state.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_HOE);
                if (!tool) problems.add(entry.getKey().location() + " needs the right tool to drop but no tool can mine it (no mineable tag)");
            }
            SilentCrossroads.LOGGER.info("[progress check] {} blocks: each that needs a tool has one", blocks);
        } catch (Throwable t) {
            problems.add("block tool check crashed: " + t);
        }
        // the showcase command's armor stands, for every alloy (ShowcaseCommand)
        try {
            SilentCrossroads.LOGGER.info("[progress check] showcase: {}", ShowcaseCommand.selfTest(event.getServer().overworld(), problems));
        } catch (Throwable t) {
            problems.add("showcase crashed: " + t);
        }
        if (problems.isEmpty()) {
            SilentCrossroads.LOGGER.info("[progress check] passed");
        } else {
            for (String p : problems) SilentCrossroads.LOGGER.error("[progress check] FAILED: {}", p);
        }
    }

    private static void run(MinecraftServer server, List<String> problems) throws Exception {
        // ---- difficulty data against the materials that loaded
        JsonObject data;
        try (InputStream in = ProgressCheck.class.getResourceAsStream(
                "/assets/" + SilentCrossroads.MOD_ID + "/material_difficulty.json")) {
            if (in == null) {
                problems.add("material_difficulty.json isn't in the jar");
                return;
            }
            data = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        }
        Set<String> loaded = new HashSet<>();
        for (Map.Entry<ResourceLocation, Material> e : SgRegistries.MATERIAL.entrySet()) {
            if (SilentCrossroads.MOD_ID.equals(e.getKey().getNamespace())) loaded.add(e.getKey().getPath());
        }
        int checked = 0;
        for (String id : data.keySet()) {
            JsonObject x = data.getAsJsonObject(id);
            double d = x.get("d").getAsDouble();
            int band = x.get("band").getAsInt();
            int expected = d <= 1.75 ? 1 : d <= 2.75 ? 2 : d <= 3.75 ? 3 : d <= 4.75 ? 4 : 5;
            if (d < 1 || d > 5) problems.add(id + ": difficulty " + d + " is outside 1 to 5");
            if (band != expected) problems.add(id + ": difficulty " + d + " is in band " + band + ", not " + expected);
            if (!loaded.contains(id)) problems.add(id + " has difficulty data but no Silent Gear material loaded");
            checked++;
        }
        for (String id : loaded) {
            if (!data.has(id)) problems.add(id + " loaded but has no difficulty data");
        }
        SilentCrossroads.LOGGER.info("[progress check] difficulty data for {} materials matches the {} that loaded",
                checked, loaded.size());

        // ---- the modpack's difficulty file (DifficultyData): no problems, and every other material with a mining
        // tier gets an estimate (the CI's Silent Gear-only run ships a file that scores five of Silent Gear's own)
        for (String p : DifficultyData.problems()) problems.add("difficulty.json: " + p);
        int fromPack = 0, estimated = 0, none = 0;
        for (Map.Entry<ResourceLocation, Material> e : SgRegistries.MATERIAL.entrySet()) {
            if (SilentCrossroads.MOD_ID.equals(e.getKey().getNamespace())) continue;
            DifficultyData.Info info = DifficultyData.get(e.getKey(), e.getValue());
            if (info == null) none++;
            else if (info.origin() == DifficultyData.Origin.PACK) fromPack++;
            else estimated++;
            if (info != null && (info.d() < 1 || info.d() > 5)) problems.add(e.getKey() + ": difficulty " + info.d() + " is outside 1 to 5");
        }
        SilentCrossroads.LOGGER.info("[progress check] other mods' materials: {} scored by difficulty.json ({} entries), {} metals and gems estimated from their mining tier, {} without a score",
                fromPack, DifficultyData.packEntries(), estimated, none);

        // ---- progression advancements
        for (String p : PROGRESS) {
            if (server.getAdvancements().get(SilentCrossroads.id("progress/" + p)) == null) {
                problems.add("no advancement progress/" + p);
            }
        }

        // ---- full sets: an alloy's and a hard metal's are told apart
        String metal = null;
        Set<String> alloys = new HashSet<>();
        for (AlloyData.Entry a : AlloyData.ALLOYS) alloys.add(a.id());
        for (String set : BonusData.SETS.keySet()) {
            if (!alloys.contains(set) && loaded.contains(set)) {
                metal = set;
                break;
            }
        }
        if (metal == null) {
            problems.add("no metal set material loaded");
        } else {
            checkSet(server, metal, "progress/full_metal_set", problems);
        }
        if (loaded.contains(ALLOY)) checkSet(server, ALLOY, "progress/full_alloy_set", problems);

        // ---- datapack Gear Forge alloys
        RecipeManager recipes = server.getRecipeManager();
        int fromPacks = recipes.getAllRecipesFor(GearForgeAlloyRecipe.TYPE.get()).size();
        boolean testPack = server.getPackRepository().getSelectedIds().contains("file/sc_test");
        if (testPack) {
            var holder = recipes.byKey(TEST_RECIPE);
            if (holder.isEmpty() || !(holder.get().value() instanceof GearForgeAlloyRecipe recipe)) {
                problems.add("the test datapack's Gear Forge alloy " + TEST_RECIPE + " didn't load");
            } else {
                if (recipe.inputs().size() != 2) problems.add(TEST_RECIPE + " read " + recipe.inputs().size() + " inputs, not 2");
                String id = "datapack/sc_test/test_alloy";
                boolean listed = AlloyItems.recipes(recipes).stream().anyMatch(r -> r.id().equals(id));
                if (!listed) problems.add("the Gear Forge's alloy list doesn't include " + TEST_RECIPE);
                if (AlloyItems.recipes(recipes).size() != AlloyItems.recipes().size() + fromPacks) {
                    problems.add("the Gear Forge's alloy list isn't the built-in alloys plus the datapack ones");
                }
            }
        }
        SilentCrossroads.LOGGER.info("[progress check] {} Gear Forge alloys from datapacks{}", fromPacks,
                testPack ? " (test pack on)" : "");
    }

    /** Four pieces of one material's armor on a zombie: BonusEngine sees the set, and picks the right advancement. */
    private static void checkSet(MinecraftServer server, String materialId, String advancement, List<String> problems) {
        List<GearItemSet<GearArmorItem>> sets = List.of(GearItemSets.HELMET, GearItemSets.CHESTPLATE,
                GearItemSets.LEGGINGS, GearItemSets.BOOTS);
        EquipmentSlot[] slots = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
        Zombie zombie = EntityType.ZOMBIE.create(server.overworld());
        if (zombie == null) {
            problems.add("couldn't make a zombie to wear the armor");
            return;
        }
        MaterialInstance material = MaterialInstance.of(DataResource.material(SilentCrossroads.id(materialId)));
        for (int i = 0; i < 4; i++) {
            PartInstance plates = PartInstance.from(sets.get(i).mainPart().create(material, 1));
            if (plates == null) {
                problems.add(materialId + " plates aren't a valid " + sets.get(i).name() + " part");
                return;
            }
            zombie.setItemSlot(slots[i], sets.get(i).gearItem().construct(List.of(plates)));
        }
        String set = BonusEngine.fullSet(zombie);
        if (!materialId.equals(set)) {
            problems.add("a full set of " + materialId + " armor is seen as " + set);
        } else if (!advancement.equals(BonusEngine.fullSetAdvancement(set))) {
            problems.add("a full set of " + materialId + " would award " + BonusEngine.fullSetAdvancement(set)
                    + ", not " + advancement);
        } else {
            SilentCrossroads.LOGGER.info("[progress check] a full set of {} armor awards {}", materialId, advancement);
        }
        zombie.setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY);
        if (BonusEngine.fullSet(zombie) != null) problems.add("three pieces of " + materialId + " count as a full set");
    }
}
