package io.github.rickygamer28.silentcrossroads.drill;

import net.minecraft.core.HolderLookup;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;
import net.silentchaos512.gear.gear.material.MaterialInstance;

import java.util.ArrayList;
import java.util.List;

/**
 * A Drill Body from ready-made rods: the drill body blueprint (or template) and two items, shapeless, where at least
 * one is a rod item like a blaze rod (see {@link RodSubstitutes}); the other may be one too or any normal rod material.
 * Two normal materials are left to Silent Gear's own compound part recipe (drill/drill_body).
 */
public class DrillBodyRecipe extends CustomRecipe {
    public DrillBodyRecipe(CraftingBookCategory category) {
        super(category);
    }

    private static ItemStack result(CraftingInput input) {
        boolean blueprint = false, substitute = false;
        List<MaterialInstance> materials = new ArrayList<>();
        for (int i = 0; i < input.size(); i++) {
            ItemStack s = input.getItem(i);
            if (s.isEmpty()) continue;
            if (s.getItem() instanceof DrillBodyBlueprintItem) {
                if (blueprint) return ItemStack.EMPTY;
                blueprint = true;
                continue;
            }
            MaterialInstance m = RodSubstitutes.materialFor(s);
            if (m != null) {
                substitute = true;
            } else {
                m = MaterialInstance.from(s);
            }
            if (!RodSubstitutes.fitsBody(m)) return ItemStack.EMPTY;
            materials.add(m);
        }
        if (!blueprint || !substitute || materials.size() != 2) return ItemStack.EMPTY;
        return DrillSetup.BODY.get().create(materials);
    }

    @Override
    public boolean matches(CraftingInput input, Level level) {
        return !result(input).isEmpty();
    }

    @Override
    public ItemStack assemble(CraftingInput input, HolderLookup.Provider registries) {
        return result(input);
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return width * height >= 3;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return DrillSetup.BODY_RECIPE.get();
    }
}
