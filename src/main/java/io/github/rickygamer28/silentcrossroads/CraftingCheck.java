package io.github.rickygamer28.silentcrossroads;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeType;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.SgRegistries;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * Checks at server start, when the JVM runs with -Dsilentcrossroads.selftest=true (the CI server test does), that
 * this mod's materials don't break Silent Gear's own crafting. Silent Gear reads every item in a gear recipe as a
 * material before it looks for parts, so a material of ours that claims an item another material uses as a part
 * substitute (the vanilla stick is wood's rod) turns that item into a head material and the recipe fails. So: no item
 * that is any material's part substitute may count as one of our materials, and a pickaxe made the quick way (blueprint,
 * three iron ingots, a vanilla stick) must really craft. Anything wrong is logged as an error, which fails the CI run.
 */
public final class CraftingCheck {
    private CraftingCheck() {}

    public static void onServerStarted(ServerStartedEvent event) {
        if (!Boolean.getBoolean("silentcrossroads.selftest")) return;
        List<String> problems = new ArrayList<>();
        try {
            run(event.getServer(), problems);
        } catch (Throwable t) {
            problems.add("crashed: " + t);
        }
        if (problems.isEmpty()) {
            SilentCrossroads.LOGGER.info("[crafting check] passed");
        } else {
            for (String p : problems) SilentCrossroads.LOGGER.error("[crafting check] FAILED: {}", p);
        }
    }

    private static void run(MinecraftServer server, List<String> problems) {
        int checked = 0;
        for (Material material : SgRegistries.MATERIAL.getValues(true)) {
            if (!material.hasPartSubstitutes()) continue;
            for (PartType partType : SgRegistries.PART_TYPE) {
                Optional<Ingredient> sub = material.getPartSubstitute(partType);
                if (sub.isEmpty()) continue;
                for (ItemStack stack : sub.get().getItems()) {
                    checked++;
                    MaterialInstance mat = MaterialInstance.from(stack);
                    if (mat != null && SilentCrossroads.MOD_ID.equals(mat.getId().getNamespace())) {
                        problems.add(BuiltInRegistries.ITEM.getKey(stack.getItem()) + " is " + SgRegistries.MATERIAL.getKey(material)
                                + "'s " + SgRegistries.PART_TYPE.getKey(partType) + " substitute but counts as material " + mat.getId());
                    }
                }
            }
        }
        if (checked == 0) problems.add("found no part substitutes at all (wood's stick rod should be one)");

        ItemStack blueprint = new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath("silentgear", "pickaxe_blueprint")));
        if (blueprint.isEmpty()) {
            problems.add("no silentgear:pickaxe_blueprint item");
            return;
        }
        CraftingInput input = CraftingInput.of(3, 2, List.of(
                blueprint, new ItemStack(Items.IRON_INGOT), new ItemStack(Items.IRON_INGOT),
                new ItemStack(Items.IRON_INGOT), new ItemStack(Items.STICK), ItemStack.EMPTY));
        ResourceLocation pickaxe = ResourceLocation.fromNamespaceAndPath("silentgear", "pickaxe");
        boolean crafted = server.getRecipeManager().getRecipesFor(RecipeType.CRAFTING, input, server.overworld()).stream()
                .map(h -> h.value().assemble(input, server.registryAccess()))
                .anyMatch(out -> !out.isEmpty() && pickaxe.equals(BuiltInRegistries.ITEM.getKey(out.getItem())));
        if (!crafted) problems.add("iron pickaxe (blueprint + 3 iron ingots + vanilla stick) does not craft");
    }
}
