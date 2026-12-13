package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import cy.jdkdigital.productivemetalworks.event.CastingRecipeEvent;
import cy.jdkdigital.productivemetalworks.recipe.ItemCastingRecipe;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.neoforge.fluids.crafting.FluidIngredient;
import net.neoforged.neoforge.fluids.crafting.SizedFluidIngredient;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.util.GearData;

/**
 * Repairing by pouring: put damaged Silent Gear gear on a casting table and pour the molten metal its main part
 * (head, blade, plates) is made of over it (molten alloy of the right mix for alloys). It comes out fully repaired,
 * for the share of that metal its wear stands for: a pickaxe head of three iron ingots at half durability takes one
 * and a half ingots' worth (140 mB, rounded up to whole nuggets). Only gear whose main part is all one material
 * repairs this way (mixed heads use Silent Gear's own repair), so pouring a cheap metal can't buy back an expensive
 * one through melting.
 */
public final class GearRepairCasting {
    private static final int NUGGET = 10;

    private GearRepairCasting() {}

    /** The repaired gear and the fluid it takes, or null if this fluid doesn't repair this gear. */
    public record Repair(ItemStack result, int amount) {}

    public static Repair repairFor(net.minecraft.world.level.Level level, ItemStack gear, net.neoforged.neoforge.fluids.FluidStack fluid) {
        if (!GearMelting.isGear(gear) || !gear.isDamageableItem() || gear.getDamageValue() <= 0 || fluid.isEmpty()) return null;
        ResourceLocation material;
        int unit;
        if (MoltenAlloy.is(fluid)) {
            MaterialInstance alloy = MoltenAlloy.material(fluid);
            if (alloy == null) return null;
            material = alloy.getId();
            unit = MoltenAlloy.INGOT;
        } else {
            MetalMaterialMap.Entry entry = MetalMaterialMap.get(level, fluid);
            if (entry == null) return null;
            material = entry.materialId();
            unit = entry.unitAmount();
        }
        if (material == null) return null;
        PartInstance main = GearData.getConstruction(gear).getPrimaryPart();
        if (main == null) return null;
        int count = main.getMaterials().size();
        if (count <= 0) return null;
        for (MaterialInstance m : main.getMaterials()) {
            if (!material.equals(m.getId())) return null;   // all of the main part is this metal
        }
        double worn = (double) gear.getDamageValue() / Math.max(1, gear.getMaxDamage());
        int amount = Math.max(NUGGET, (int) Math.ceil(worn * count * unit / NUGGET) * NUGGET);
        ItemStack repaired = gear.copyWithCount(1);
        repaired.setDamageValue(0);
        return new Repair(repaired, amount);
    }

    public static void onCastingRecipe(CastingRecipeEvent event) {
        if (!event.isTable || event.hasRecipe() || event.cast.isEmpty()) return;
        Repair repair = repairFor(event.level, event.cast, event.fluid);
        if (repair == null) return;
        event.setRecipe(new ItemCastingRecipe(Ingredient.of(event.cast.getItem()),
                new SizedFluidIngredient(FluidIngredient.of(event.fluid.getFluid()), repair.amount()),
                repair.result(), true));
    }
}
