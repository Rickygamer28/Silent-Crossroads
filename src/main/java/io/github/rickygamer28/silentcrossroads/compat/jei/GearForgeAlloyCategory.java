package io.github.rickygamer28.silentcrossroads.compat.jei;

import io.github.rickygamer28.silentcrossroads.AlloyItems;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.gui.ingredient.IRecipeSlotsView;
import mezz.jei.api.helpers.IGuiHelper;
import mezz.jei.api.neoforge.NeoForgeTypes;
import mezz.jei.api.recipe.IFocusGroup;
import mezz.jei.api.recipe.RecipeIngredientRole;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.recipe.category.IRecipeCategory;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.fluids.FluidStack;

/**
 * Two molten metals (2 ingots each) mixed in the Gear Forge become 2 ingots of molten alloy, cast into alloy ingots.
 */
public class GearForgeAlloyCategory implements IRecipeCategory<AlloyItems.Recipe> {
    public static final RecipeType<AlloyItems.Recipe> TYPE =
            RecipeType.create(SilentCrossroads.MOD_ID, "gear_forge_alloys", AlloyItems.Recipe.class);
    private static final int AMOUNT = 180;
    private static final int WIDTH = 166;
    private static final int HEIGHT = 58;

    private final IDrawable icon;
    private final IDrawable slot;
    private final IDrawable background;

    public GearForgeAlloyCategory(IGuiHelper gui, ItemStack iconStack) {
        this.icon = gui.createDrawableItemStack(iconStack);
        this.slot = gui.getSlotDrawable();
        this.background = gui.createBlankDrawable(WIDTH, HEIGHT);
    }

    @Override
    public RecipeType<AlloyItems.Recipe> getRecipeType() {
        return TYPE;
    }

    @Override
    public Component getTitle() {
        return Component.translatable("jei.silentcrossroads.gear_forge_alloys");
    }

    @Override
    public IDrawable getIcon() {
        return icon;
    }

    // No @Override: JEI moved from getBackground to getWidth/getHeight during 1.21, so this works with either
    public int getWidth() {
        return WIDTH;
    }

    public int getHeight() {
        return HEIGHT;
    }

    @SuppressWarnings({"unused", "removal"})
    public IDrawable getBackground() {
        return background;
    }

    @Override
    public void setRecipe(IRecipeLayoutBuilder builder, AlloyItems.Recipe recipe, IFocusGroup focuses) {
        // two to four metals in a row, then the molten alloy, then the ingots it casts into
        int n = recipe.inputs().size();
        for (int i = 0; i < n; i++) tagSlot(builder, inputX(i), recipe, recipe.inputs().get(i));
        int outX = outputX(n);
        recipe.fluid(recipe.output()).ifPresent(fluid -> builder.addSlot(RecipeIngredientRole.OUTPUT, outX, 4)
                .setFluidRenderer(AMOUNT * n, false, 16, 40)
                .addIngredient(NeoForgeTypes.FLUID_STACK, new FluidStack(fluid, AMOUNT * n / 2)));
        builder.addSlot(RecipeIngredientRole.OUTPUT, outX + 38, 21)
                .setBackground(slot, -1, -1)
                .addItemStack(new ItemStack(BuiltInRegistries.ITEM.get(recipe.ingot()), n));
    }

    private static int inputX(int i) {
        return 4 + i * 22;
    }

    private static int outputX(int n) {
        return inputX(n - 1) + 36;
    }

    private void tagSlot(IRecipeLayoutBuilder builder, int x, AlloyItems.Recipe recipe,
                         net.minecraft.tags.TagKey<net.minecraft.world.level.material.Fluid> tag) {
        builder.addSlot(RecipeIngredientRole.INPUT, x, 4)
                .setFluidRenderer(AMOUNT, false, 16, 40)
                .addIngredients(NeoForgeTypes.FLUID_STACK,
                        recipe.fluids(tag).stream().map(f -> new FluidStack(f, AMOUNT)).toList());
    }

    @Override
    public void draw(AlloyItems.Recipe recipe, IRecipeSlotsView slots, GuiGraphics g, double mouseX, double mouseY) {
        Font font = Minecraft.getInstance().font;
        int n = recipe.inputs().size();
        for (int i = 0; i + 1 < n; i++) g.drawString(font, "+", inputX(i) + 18, 20, 0xFF404040, false);
        int outX = outputX(n);
        g.drawString(font, "→", outX - 13, 20, 0xFF404040, false);
        g.drawString(font, "→", outX + 22, 20, 0xFF404040, false);
        String ratio = String.join(" : ", java.util.Collections.nCopies(n, "1"));
        g.drawString(font, Component.literal(ratio).withStyle(ChatFormatting.DARK_GRAY), 4, 47, 0xFF404040, false);
    }
}
