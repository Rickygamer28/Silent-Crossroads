package io.github.rickygamer28.silentcrossroads.drill;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.Const;

import java.util.ArrayList;
import java.util.List;

/**
 * Checks at server start, when the JVM runs with -Dsilentcrossroads.selftest=true (the CI server test does), that the
 * drill really works: its recipes loaded, an iron Drill Head and a wooden Drill Body are valid Silent Gear parts, they
 * build a drill that mines stone and dirt, the build recipe refuses to work without a battery, and modules install
 * level by level up to their maximum. Anything wrong is logged as an error, which fails the CI run.
 */
public final class DrillCheck {
    private DrillCheck() {}

    public static void onServerStarted(ServerStartedEvent event) {
        if (!Boolean.getBoolean("silentcrossroads.selftest")) return;
        List<String> problems = new ArrayList<>();
        try {
            run(event.getServer(), problems);
        } catch (Throwable t) {
            problems.add("crashed: " + t);
        }
        if (problems.isEmpty()) {
            SilentCrossroads.LOGGER.info("[drill check] passed");
        } else {
            for (String p : problems) SilentCrossroads.LOGGER.error("[drill check] FAILED: {}", p);
        }
    }

    /** Checks that the recipe with this id takes these items (shapeless, in a 3x3 grid) and makes this item. */
    @SuppressWarnings("unchecked")
    private static void crafts(MinecraftServer server, List<String> problems, String id, List<ItemStack> items, Item result, String what) {
        var holder = server.getRecipeManager().byKey(SilentCrossroads.id(id)).orElse(null);
        if (holder == null || !(holder.value() instanceof CraftingRecipe recipe)) {
            problems.add(what + ": recipe " + id + " is missing");
            return;
        }
        List<ItemStack> grid = new ArrayList<>(items);
        while (grid.size() < 9) grid.add(ItemStack.EMPTY);
        CraftingInput input = CraftingInput.of(3, 3, grid);
        if (!recipe.matches(input, server.overworld())) {
            problems.add(what + ": " + id + " doesn't take it");
            return;
        }
        ItemStack out = recipe.assemble(input, server.registryAccess());
        if (!out.is(result)) problems.add(what + ": " + id + " makes " + out + " instead");
        else SilentCrossroads.LOGGER.info("[drill check] {} works ({})", what, out.getHoverName().getString());
    }

    /**
     * The stand-ins that switch off other add-ons' copies of our materials (resources/compat/) must decode, or Silent
     * Gear logs an error for each when those add-ons are installed. The add-ons aren't on the test server, so decode
     * two of them here with Silent Gear's own material codec.
     */
    private static void checkStandIns(MinecraftServer server, List<String> problems) {
        for (String path : List.of("/compat/dragons_sgear_compat/data/silentgear/silentgear_materials/dragon_bone.json",
                "/compat/thealestsilentaddons/data/thealestsilentaddons/silentgear_materials/frozen_bone.json")) {
            try (var in = DrillCheck.class.getResourceAsStream(path)) {
                if (in == null) {
                    problems.add("stand-in " + path + " is missing");
                    continue;
                }
                var json = com.google.gson.JsonParser.parseReader(new java.io.InputStreamReader(in, java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();
                var serializer = net.silentchaos512.gear.setup.SgRegistries.MATERIAL_SERIALIZER.get(
                        net.minecraft.resources.ResourceLocation.parse(json.get("type").getAsString()));
                if (serializer == null) {
                    problems.add("stand-in " + path + " has an unknown type");
                    continue;
                }
                var ops = server.registryAccess().createSerializationContext(com.mojang.serialization.JsonOps.INSTANCE);
                var result = serializer.codec().codec().parse(ops, json);
                result.error().ifPresent(e -> problems.add("stand-in " + path + " doesn't decode: " + e.message()));
            } catch (Exception e) {
                problems.add("stand-in " + path + ": " + e);
            }
        }
    }

    private static void run(MinecraftServer server, List<String> problems) {
        checkStandIns(server, problems);
        for (String id : List.of("drill/drill_head", "drill/drill_body", "drill/drill_assembly", "drill/drill_battery",
                "drill/drill_module", "drill/drill_blueprint", "drill/drill_template", "drill/drill_body_blueprint",
                "drill/drill_body_template", "drill/drill_body_rods", "drill/drill_module_speed", "drill/drill_module_efficiency",
                "drill/drill_module_area", "drill/drill_module_capacity", "drill/drill_module_silk_touch", "drill/drill_module_fortune",
                "drill/drill_module_auto_smelt", "drill/drill_module_void", "drill/drill_module_torch")) {
            if (server.getRecipeManager().byKey(SilentCrossroads.id(id)).isEmpty()) problems.add("recipe " + id + " didn't load");
        }

        ItemStack head = DrillSetup.DRILL.mainPart().create(MaterialInstance.of(Const.Materials.IRON));
        ItemStack body = DrillSetup.BODY.get().create(MaterialInstance.of(Const.Materials.WOOD));
        PartInstance headPart = PartInstance.from(head);
        PartInstance bodyPart = PartInstance.from(body);
        if (headPart == null || !headPart.isValid() || headPart.getType() != PartTypes.MAIN.get()) {
            problems.add("an iron Drill Head isn't a valid main part");
        }
        if (bodyPart == null || !bodyPart.isValid() || bodyPart.getType() != PartTypes.ROD.get()) {
            problems.add("a wooden Drill Body isn't a valid rod part");
        }

        ItemStack drill = DrillAssemblyRecipe.build(head, body);
        if (drill.isEmpty() || !(drill.getItem() instanceof DrillItem)) {
            problems.add("a head and body don't build a drill");
            return;
        }
        if (!drill.isCorrectToolForDrops(Blocks.STONE.defaultBlockState())) problems.add("the drill doesn't mine stone");
        if (!drill.isCorrectToolForDrops(Blocks.DIRT.defaultBlockState())) problems.add("the drill doesn't dig dirt");
        if (drill.getMaxDamage() <= 0) problems.add("the drill has no durability");

        DrillAssemblyRecipe assembly = new DrillAssemblyRecipe(CraftingBookCategory.EQUIPMENT);
        if (assembly.matches(CraftingInput.of(2, 1, List.of(head, body)), server.overworld())) {
            problems.add("a drill can be built without a battery");
        }

        // crafting the parts the way a player does: Silent Gear's recipes with iron, ours with blaze rods
        ItemStack bodyBp = new ItemStack(DrillSetup.BODY_BLUEPRINT.get());
        ItemStack headBp = new ItemStack(DrillSetup.DRILL.blueprint());
        ItemStack iron = new ItemStack(Items.IRON_INGOT);
        crafts(server, problems, "drill/drill_body", List.of(bodyBp, iron, iron), DrillSetup.BODY.get(), "a Drill Body from 2 iron ingots");
        crafts(server, problems, "drill/drill_body_rods", List.of(bodyBp, new ItemStack(Items.BLAZE_ROD), new ItemStack(Items.BLAZE_ROD)),
                DrillSetup.BODY.get(), "a Drill Body from 2 blaze rods");
        crafts(server, problems, "drill/drill_body_rods", List.of(bodyBp, new ItemStack(Items.BLAZE_ROD), iron),
                DrillSetup.BODY.get(), "a Drill Body from a blaze rod and an iron ingot");
        crafts(server, problems, "drill/drill_head", List.of(headBp, iron, iron, iron, iron), DrillSetup.DRILL.mainPart(), "a Drill Head from 4 iron ingots");

        DrillModuleRecipe moduleRecipe = new DrillModuleRecipe(CraftingBookCategory.EQUIPMENT);
        for (DrillModule m : DrillModule.values()) {
            ItemStack upgraded = drill;
            for (int lvl = 1; lvl <= m.maxLevel; lvl++) {
                CraftingInput in = CraftingInput.of(2, 1, List.of(upgraded, new ItemStack(DrillSetup.MODULES.get(m).get())));
                if (!moduleRecipe.matches(in, server.overworld())) {
                    problems.add(m.id + " module doesn't install at level " + lvl);
                    break;
                }
                upgraded = moduleRecipe.assemble(in, server.registryAccess());
                if (m.level(upgraded) != lvl) problems.add(m.id + " module is level " + m.level(upgraded) + ", not " + lvl);
            }
            CraftingInput over = CraftingInput.of(2, 1, List.of(upgraded, new ItemStack(DrillSetup.MODULES.get(m).get())));
            if (moduleRecipe.matches(over, server.overworld())) problems.add(m.id + " module goes past its maximum");
        }
        // Silk Touch and Fortune don't go together
        ItemStack silky = DrillModule.SILK_TOUCH.install(drill.copy());
        if (silky.isEmpty() || !DrillModule.FORTUNE.install(silky).isEmpty()) problems.add("a Silk Touch drill takes a Fortune module");
        ItemStack lucky = DrillModule.FORTUNE.install(drill.copy());
        if (lucky.isEmpty() || !DrillModule.SILK_TOUCH.install(lucky).isEmpty()) problems.add("a Fortune drill takes a Silk Touch module");
        // Auto-smelt turns raw iron into iron ingots; Void deletes cobblestone but keeps raw iron
        ItemStack smelted = DrillEvents.smelted(server.overworld(), new ItemStack(Items.RAW_IRON, 3));
        if (!smelted.is(Items.IRON_INGOT) || smelted.getCount() != 3) problems.add("auto-smelt makes " + smelted + " of 3 raw iron");
        if (!new ItemStack(Items.COBBLESTONE).is(DrillEvents.VOID_ITEMS) || new ItemStack(Items.RAW_IRON).is(DrillEvents.VOID_ITEMS)) {
            problems.add("the drill_void tag is wrong");
        }
    }
}
