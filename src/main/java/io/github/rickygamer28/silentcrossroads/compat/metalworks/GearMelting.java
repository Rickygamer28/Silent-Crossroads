package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import cy.jdkdigital.productivemetalworks.common.datamap.FuelMap;
import cy.jdkdigital.productivemetalworks.recipe.ItemMeltingRecipe;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.drill.DrillItem;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.fluids.FluidStack;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.util.GearData;
import net.silentchaos512.gear.util.GearHelper;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Old Silent Gear tools, weapons and armor melt in the Foundry back into the metal of their main part (the head,
 * blade or plates): each of its materials that melts on its own gives its fluid, three quarters of what went in,
 * less the more worn the gear is (a brand-new pickaxe with a head of three iron ingots gives two ingots' worth).
 * Rounded down to whole nuggets (10 mB). The rod, tip, coating and other parts are lost, and so are materials that
 * don't melt. A drill with a battery in it doesn't melt (take the battery out first). Hooked into Productive
 * Metalworks' melting lookup by RecipeHelperMixin.
 *
 * Melting never gives back as much as repairing by pouring costs (GearRepairCasting), so the two can't be looped.
 */
public final class GearMelting {
    private static final ResourceLocation RECIPE_ID = SilentCrossroads.id("gear_melting");
    /** Productive Metalworks' probe fuel for item -> fluid mapping (see AlloyMelting): melted gear isn't an answer to that. */
    private static final int PROBE_TEMPERATURE = 100000;
    public static final float YIELD = 0.75f;
    private static final int NUGGET = 10;

    private GearMelting() {}

    public static boolean isGear(ItemStack stack) {
        return !stack.isEmpty() && GearHelper.isGear(stack);
    }

    /** What this gear melts into (one fluid per metal), and the Foundry temperature it needs. */
    public record Result(List<FluidStack> fluids, int temperature) {}

    public static Result moltenFor(Level level, ItemStack gear) {
        if (!isGear(gear)) return new Result(List.of(), 0);
        if (gear.getItem() instanceof DrillItem && DrillItem.hasBattery(gear)) return new Result(List.of(), 0);
        Map<Fluid, Integer> amounts = new LinkedHashMap<>();
        int temperature = 0;
        PartInstance main = GearData.getConstruction(gear).getPrimaryPart();
        if (main == null) return new Result(List.of(), 0);
        for (MaterialInstance material : main.getMaterials()) {
            ResourceLocation id = material.getId();
            if (id == null) continue;
            Fluid fluid = MetalMaterialMap.fluidOf(level, id);
            if (fluid == null) continue;
            MetalMaterialMap.Entry entry = MetalMaterialMap.get(level, new FluidStack(fluid, 1));
            if (entry == null) continue;
            amounts.merge(fluid, entry.unitAmount(), Integer::sum);
            temperature = Math.max(temperature, MetalMaterialMap.meltTemperature(level, id));
        }
        float left = 1f;
        if (gear.isDamageableItem() && gear.getMaxDamage() > 0) left = 1f - (float) gear.getDamageValue() / gear.getMaxDamage();
        List<FluidStack> out = new ArrayList<>();
        for (Map.Entry<Fluid, Integer> e : amounts.entrySet()) {
            int amount = (int) (e.getValue() * YIELD * left) / NUGGET * NUGGET;
            if (amount > 0) out.add(new FluidStack(e.getKey(), amount));
        }
        return new Result(out, temperature);
    }

    /** Called from the mixin for gear. Null means "no melting recipe". */
    @Nullable
    public static RecipeHolder<ItemMeltingRecipe> recipeFor(Level level, ItemStack stack, FuelMap fuel) {
        if (fuel.temperature() >= PROBE_TEMPERATURE) return null;
        Result result = moltenFor(level, stack);
        if (result.fluids().isEmpty() || fuel.temperature() < result.temperature()) return null;
        return new RecipeHolder<>(RECIPE_ID, new ItemMeltingRecipe(Ingredient.of(stack.getItem()), result.fluids(), result.temperature(), 0));
    }
}
