package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import cy.jdkdigital.productivemetalworks.event.CastingRecipeEvent;
import cy.jdkdigital.productivemetalworks.recipe.ItemCastingRecipe;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.fluids.crafting.FluidIngredient;
import net.neoforged.neoforge.fluids.crafting.SizedFluidIngredient;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.item.CompoundPartItem;
import net.silentchaos512.gear.item.blueprint.IBlueprint;

import javax.annotation.Nullable;
import java.util.List;

/**
 * Casting molten alloy on a Productive Metalworks casting table:
 * <ul>
 *     <li>ingot cast: one Silent Gear alloy ingot (90 mB)</li>
 *     <li>a Silent Gear Metalworks part cast, or a Silent Gear blueprint/template: that part, made of the alloy</li>
 * </ul>
 */
public final class AlloyCasting {
    private static final ResourceLocation INGOT_CAST = ResourceLocation.fromNamespaceAndPath(MetalworksCompat.METALWORKS_ID, "ingot_cast");
    private static final ResourceLocation SGM_CASTING_TYPE = ResourceLocation.fromNamespaceAndPath("sgearmetalworks", "sg_gear_casting");

    private AlloyCasting() {}

    public static void onCastingRecipe(CastingRecipeEvent event) {
        // Runs last and decides alone for molten alloy: other casting handlers don't know its mix
        if (!event.isTable || !MoltenAlloy.is(event.fluid)) return;
        if (MoltenAlloy.materialIds(event.fluid).isEmpty()) return;

        ItemStack cast = event.cast;
        if (cast.isEmpty()) return;

        // Ingot cast -> alloy ingot
        Item ingotCast = BuiltInRegistries.ITEM.get(INGOT_CAST);
        if (ingotCast != Items.AIR && cast.is(ingotCast)) {
            ItemStack ingot = MoltenAlloy.alloyIngot(event.fluid, 1);
            if (!ingot.isEmpty()) {
                event.setRecipe(recipe(cast, MoltenAlloy.INGOT, ingot, false));
            }
            return;
        }

        // Part cast or blueprint -> part
        BlueprintParts.PartInfo info = partFor(event.level, cast);
        if (info == null) return;

        MaterialInstance material = MoltenAlloy.material(event.fluid);
        if (material == null) return;
        var partType = info.partItem().getPartType();
        if (!material.allowedInPart(partType) || !material.isCraftingAllowed(partType, info.partItem().getGearType())) return;

        ItemStack part = info.partItem().create(material, info.materialCount());
        // Templates are single use, blueprints and casts are kept
        boolean consume = cast.getItem() instanceof IBlueprint && !cast.hasCraftingRemainingItem();
        event.setRecipe(recipe(cast, info.materialCount() * MoltenAlloy.INGOT, part, consume));
    }

    private static ItemCastingRecipe recipe(ItemStack cast, int amount, ItemStack result, boolean consumeCast) {
        return new ItemCastingRecipe(
                Ingredient.of(cast.getItem()),
                new SizedFluidIngredient(FluidIngredient.of(MetalworksCompat.MOLTEN_ALLOY.get()), amount),
                result,
                consumeCast);
    }

    @Nullable
    static BlueprintParts.PartInfo partFor(Level level, ItemStack cast) {
        if (cast.getItem() instanceof IBlueprint) {
            return BlueprintParts.find(level, cast);
        }
        CompoundPartItem part = sgmCastPart(level, cast);
        if (part == null) return null;
        int count = BlueprintParts.materialCountFor(level, part);
        return count > 0 ? new BlueprintParts.PartInfo(part, count, 1) : null;
    }

    /** Which part a Silent Gear Metalworks cast makes, read from its own casting recipes. */
    @Nullable
    @SuppressWarnings({"unchecked", "rawtypes"})
    private static CompoundPartItem sgmCastPart(Level level, ItemStack cast) {
        RecipeType<?> type = BuiltInRegistries.RECIPE_TYPE.get(SGM_CASTING_TYPE);
        if (type == null) return null;
        List<RecipeHolder<?>> recipes = (List) level.getRecipeManager().getAllRecipesFor((RecipeType) type);
        for (RecipeHolder<?> holder : recipes) {
            Recipe<?> value = holder.value();
            if (value instanceof ItemCastingRecipe castingRecipe
                    && castingRecipe.cast.test(cast)
                    && castingRecipe.result.getItem() instanceof CompoundPartItem part) {
                return part;
            }
        }
        return null;
    }
}
