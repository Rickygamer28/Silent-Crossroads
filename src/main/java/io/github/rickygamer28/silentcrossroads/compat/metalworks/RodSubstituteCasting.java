package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import cy.jdkdigital.productivemetalworks.event.CastingRecipeEvent;
import cy.jdkdigital.productivemetalworks.recipe.ItemCastingRecipe;
import cy.jdkdigital.productivemetalworks.util.FluidHelper;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.crafting.FluidIngredient;
import net.neoforged.neoforge.fluids.crafting.SizedFluidIngredient;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.util.DataResource;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.item.blueprint.IBlueprint;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.PartTypes;

import javax.annotation.Nullable;
import java.util.HashMap;
import java.util.Map;

/**
 * Casting rods made of materials whose rod is a ready-made item, like blaze rods: their materials have no ingredient,
 * so nothing maps their fluid to them. If a Foundry melts the rod item (a blaze rod is 400 mB of molten blaze), that
 * much fluid per material fills a rod-part cast: the Drill Body cast takes 800 mB of molten blaze for a blaze rod body.
 */
public final class RodSubstituteCasting {
    private record Entry(ResourceLocation materialId, int amount) {}

    @Nullable
    private static Map<Fluid, Entry> cache;

    private RodSubstituteCasting() {}

    public static void invalidate() {
        cache = null;
    }

    public static void onCastingRecipe(CastingRecipeEvent event) {
        if (!event.isTable || event.hasRecipe() || event.cast.isEmpty() || event.fluid.isEmpty()) return;
        Entry entry = map(event.level).get(event.fluid.getFluid());
        if (entry == null) return;

        BlueprintParts.PartInfo info = AlloyCasting.partFor(event.level, event.cast);
        if (info == null || info.partItem().getPartType() != PartTypes.ROD.get()) return;

        MaterialInstance material = MaterialInstance.of(DataResource.material(entry.materialId()));
        if (!material.allowedInPart(PartTypes.ROD.get())
                || !material.isCraftingAllowed(PartTypes.ROD.get(), info.partItem().getGearType())) return;

        ItemStack part = info.partItem().create(material, info.materialCount());
        boolean consume = event.cast.getItem() instanceof IBlueprint && !event.cast.hasCraftingRemainingItem();
        event.setRecipe(new ItemCastingRecipe(Ingredient.of(event.cast.getItem()),
                new SizedFluidIngredient(FluidIngredient.of(event.fluid.getFluid()), entry.amount() * info.materialCount()),
                part, consume));
    }

    private static Map<Fluid, Entry> map(Level level) {
        if (cache != null) return cache;
        Map<Fluid, Entry> map = new HashMap<>();
        for (Map.Entry<ResourceLocation, Material> e : SgRegistries.MATERIAL.entrySet()) {
            try {
                if (!e.getValue().hasPartSubstitutes()) continue;
                var sub = e.getValue().getPartSubstitute(PartTypes.ROD.get());
                if (sub.isEmpty()) continue;
                for (ItemStack stack : sub.get().getItems()) {
                    FluidStack molten = FluidHelper.itemToFluid(level, stack.copyWithCount(1));
                    if (molten == null || molten.isEmpty() || molten.getAmount() <= 0) continue;
                    // a fluid already made by a normal metal (molten iron, say) stays that metal's
                    if (MetalMaterialMap.getAll(level).containsKey(molten.getFluid())) continue;
                    map.putIfAbsent(molten.getFluid(), new Entry(e.getKey(), molten.getAmount()));
                }
            } catch (Exception ex) {
                SilentCrossroads.LOGGER.debug("Skipping rod material {} for casting", e.getKey(), ex);
            }
        }
        SilentCrossroads.LOGGER.info("Casting: {} Foundry fluids cast into ready-made-rod materials", map.size());
        cache = map;
        return map;
    }
}
