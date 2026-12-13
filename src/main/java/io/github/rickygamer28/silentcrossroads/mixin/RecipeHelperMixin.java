package io.github.rickygamer28.silentcrossroads.mixin;

import cy.jdkdigital.productivemetalworks.common.datamap.FuelMap;
import cy.jdkdigital.productivemetalworks.recipe.ItemMeltingRecipe;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.compat.metalworks.AlloyMelting;
import io.github.rickygamer28.silentcrossroads.compat.metalworks.GearMelting;
import io.github.rickygamer28.silentcrossroads.compat.metalworks.MeltingGuard;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Productive Metalworks' melting recipes turn an item into a fixed fluid, but an alloy ingot's mix lives
 * on the item. Answer the lookup for Silent Gear alloy ingots with molten alloy of their mix.
 */
@Mixin(targets = "cy.jdkdigital.productivemetalworks.util.RecipeHelper", remap = false)
public abstract class RecipeHelperMixin {
    @Inject(method = "getItemMeltingRecipe", at = @At("HEAD"), cancellable = true, remap = false)
    private static void silentcrossroads$meltAlloyIngots(Level level, ItemStack item, FuelMap fuelData,
                                                     CallbackInfoReturnable<RecipeHolder<ItemMeltingRecipe>> cir) {
        if (!SilentCrossroads.metalworksLoaded || fuelData == null) return;
        try {
            if (AlloyMelting.isAlloyIngot(item)) {
                cir.setReturnValue(AlloyMelting.recipeFor(level, item, fuelData));
            } else if (GearMelting.isGear(item)) {
                // old Silent Gear gear melts back into its metals
                var recipe = GearMelting.recipeFor(level, item, fuelData);
                if (recipe != null) cir.setReturnValue(recipe);
            }
        } catch (Exception e) {
            SilentCrossroads.LOGGER.warn("Could not work out how {} melts", item, e);
        }
    }

    /** No recipe, from any mod, melts one of our metals below the temperature our recipe asks for. */
    @Inject(method = "getItemMeltingRecipe", at = @At("RETURN"), cancellable = true, remap = false)
    private static void silentcrossroads$checkTemperature(Level level, ItemStack item, FuelMap fuelData,
                                                       CallbackInfoReturnable<RecipeHolder<ItemMeltingRecipe>> cir) {
        RecipeHolder<ItemMeltingRecipe> recipe = cir.getReturnValue();
        if (!SilentCrossroads.metalworksLoaded || recipe == null) return;
        try {
            if (MeltingGuard.tooCold(level, item, recipe, fuelData)) cir.setReturnValue(null);
        } catch (Exception e) {
            SilentCrossroads.LOGGER.warn("Could not check the melting temperature of {}", item, e);
        }
    }
}
