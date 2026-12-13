package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import cy.jdkdigital.productivemetalworks.common.datamap.FuelMap;
import cy.jdkdigital.productivemetalworks.util.FluidHelper;
import cy.jdkdigital.productivemetalworks.util.RecipeHelper;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.fluids.FluidStack;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.util.DataResource;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.util.Const;

import javax.annotation.Nullable;
import java.util.HashMap;
import java.util.Map;

/**
 * Works out which Silent Gear metal each Foundry fluid stands for, using Productive Metalworks'
 * own melting recipes: if an iron ingot melts into 90 mB of molten iron, then 90 mB of molten iron
 * is one "unit" of the Silent Gear iron material.
 */
public final class MetalMaterialMap {
    private static final TagKey<Item> INGOTS = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("c", "ingots"));
    private static final TagKey<Item> GEMS = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("c", "gems"));

    /**
     * A Foundry fluid that can be used in the Gear Forge. Holds the material's ID, not the Material object:
     * Silent Gear swaps its material objects when it syncs or reloads (in single player the client and
     * server share them), and a stale object no longer has an ID.
     */
    public record Entry(ResourceLocation materialId, ItemStack exampleItem, int unitAmount) {
        public MaterialInstance instance() {
            return MaterialInstance.of(DataResource.material(materialId));
        }
    }

    @Nullable
    private static Map<Fluid, Entry> cache;
    /** The same table the other way round: material ID -> its fluid (rebuilt with the cache). */
    @Nullable
    private static Map<ResourceLocation, Fluid> byMaterial;
    /** Material ID -> lowest Foundry temperature its metal melts at. */
    private static Map<ResourceLocation, Integer> meltTemps = new HashMap<>();

    private MetalMaterialMap() {}

    public static void invalidate() {
        cache = null;
        byMaterial = null;
    }

    /** The Foundry fluid this Silent Gear material melts into (one unit is its Entry's unitAmount), or null. */
    @Nullable
    public static Fluid fluidOf(Level level, ResourceLocation materialId) {
        Map<ResourceLocation, Fluid> map = byMaterial;
        if (map == null) {
            map = new HashMap<>();
            for (Map.Entry<Fluid, Entry> e : getAll(level).entrySet()) map.putIfAbsent(e.getValue().materialId(), e.getKey());
            byMaterial = map;
        }
        return map.get(materialId);
    }

    /** True if this Silent Gear material is a metal that melts into a Foundry fluid. */
    public static boolean isMeltableMetal(Level level, ResourceLocation materialId) {
        getAll(level);
        return meltTemps.containsKey(materialId);
    }

    /** The Foundry temperature this metal melts at (only valid if {@link #isMeltableMetal}). */
    public static int meltTemperature(Level level, ResourceLocation materialId) {
        getAll(level);
        return meltTemps.getOrDefault(materialId, 0);
    }

    @Nullable
    public static Entry get(Level level, FluidStack fluid) {
        if (fluid.isEmpty()) return null;
        return getAll(level).get(fluid.getFluid());
    }

    public static Map<Fluid, Entry> getAll(Level level) {
        if (cache == null) {
            cache = build(level);
        }
        return cache;
    }

    private static Map<Fluid, Entry> build(Level level) {
        Map<Fluid, Entry> map = new HashMap<>();
        Map<ResourceLocation, Integer> temps = new HashMap<>();
        int count = 0;

        for (Map.Entry<ResourceLocation, Material> mapEntry : SgRegistries.MATERIAL.entrySet()) {
            ResourceLocation id = mapEntry.getKey();
            Material material = mapEntry.getValue();
            try {
                if (!material.isSimple()) continue;

                // Only metals and gems (what the Metal Alloyer or the Recrystallizer would accept)
                MaterialInstance instance = MaterialInstance.of(DataResource.material(id));
                if (!Const.METAL_ALLOY_MAKER_INFO.acceptsMaterial(instance)
                        && !Const.GEM_ALLOY_MAKER_INFO.acceptsMaterial(instance)) continue;

                for (ItemStack stack : material.getIngredient().getItems()) {
                    if (stack.isEmpty()) continue;

                    FluidStack molten = FluidHelper.itemToFluid(level, stack);
                    if (molten == null || molten.isEmpty() || molten.getAmount() <= 0) continue;

                    var melting = RecipeHelper.getItemMeltingRecipe(level, stack, new FuelMap(100000, 1f, 1f));
                    int temp = melting != null ? melting.value().minTemperature : 0;
                    temps.merge(id, temp, Math::min);

                    Entry existing = map.get(molten.getFluid());
                    boolean isIngot = stack.is(INGOTS) || stack.is(GEMS);
                    // Prefer ingots and gems as the reference item, so one unit = one ingot or one gem
                    if (existing == null || (isIngot && !existing.exampleItem().is(INGOTS) && !existing.exampleItem().is(GEMS))) {
                        map.put(molten.getFluid(), new Entry(id, stack.copyWithCount(1), molten.getAmount()));
                        if (existing == null) count++;
                    }
                }
            } catch (Exception e) {
                SilentCrossroads.LOGGER.debug("Skipping material {} for the Gear Forge", id, e);
            }
        }

        SilentCrossroads.LOGGER.info("Gear Forge: mapped {} Foundry fluids to Silent Gear metals", count);
        meltTemps = temps;
        return map;
    }
}
