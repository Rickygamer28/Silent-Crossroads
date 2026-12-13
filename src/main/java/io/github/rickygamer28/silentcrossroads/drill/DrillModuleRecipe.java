package io.github.rickygamer28.silentcrossroads.drill;

import net.minecraft.core.HolderLookup;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;

/** Installs an upgrade module: a drill and one module item, shapeless. Each craft adds one level, up to the maximum. */
public class DrillModuleRecipe extends CustomRecipe {
    public DrillModuleRecipe(CraftingBookCategory category) {
        super(category);
    }

    private static ItemStack result(CraftingInput input) {
        ItemStack drill = ItemStack.EMPTY;
        DrillModule module = null;
        for (int i = 0; i < input.size(); i++) {
            ItemStack s = input.getItem(i);
            if (s.isEmpty()) continue;
            if (s.getItem() instanceof DrillItem) {
                if (!drill.isEmpty()) return ItemStack.EMPTY;
                drill = s;
            } else if (s.getItem() instanceof DrillModuleItem m) {
                if (module != null) return ItemStack.EMPTY;
                module = m.module();
            } else {
                return ItemStack.EMPTY;
            }
        }
        if (drill.isEmpty() || module == null) return ItemStack.EMPTY;
        return module.install(drill);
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
        return width * height >= 2;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return DrillSetup.MODULE_RECIPE.get();
    }
}
