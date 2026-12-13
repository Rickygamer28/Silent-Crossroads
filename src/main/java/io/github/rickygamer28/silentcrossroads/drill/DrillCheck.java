package io.github.rickygamer28.silentcrossroads.drill;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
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

    private static void run(MinecraftServer server, List<String> problems) {
        for (String id : List.of("drill/drill_head", "drill/drill_body", "drill/drill_assembly", "drill/drill_battery",
                "drill/drill_module", "drill/drill_blueprint", "drill/drill_template", "drill/drill_body_blueprint",
                "drill/drill_body_template", "drill/drill_module_speed", "drill/drill_module_efficiency",
                "drill/drill_module_area", "drill/drill_module_capacity")) {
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
    }
}
