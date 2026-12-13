package io.github.rickygamer28.silentcrossroads.drill;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.util.DataResource;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.PartTypes;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.world.item.Item;

/**
 * Silent Gear materials whose rod is a ready-made item instead of something crafted: a blaze rod is the Blaze Rod
 * material's rod, a stick the Wood material's, and so on ("part substitutes"). Their materials have no crafting
 * ingredient, so Silent Gear's own part recipes never accept them; the Drill Body takes them through these helpers.
 */
public final class RodSubstitutes {
    private RodSubstitutes() {}

    /** Item -> the materials whose rod ingredient lists it; built once per data reload (a crafting grid asks a lot). */
    @Nullable
    private static volatile Map<Item, List<ResourceLocation>> byItem;

    /** Forget the index: materials and tags change on a data reload. */
    public static void clearCache() {
        byItem = null;
    }

    private static Map<Item, List<ResourceLocation>> index() {
        Map<Item, List<ResourceLocation>> map = byItem;
        if (map != null) return map;
        map = new HashMap<>();
        int seen = 0;
        for (Map.Entry<ResourceLocation, Material> e : SgRegistries.MATERIAL.entrySet()) {
            seen++;
            try {
                if (!e.getValue().hasPartSubstitutes()) continue;
                var sub = e.getValue().getPartSubstitute(PartTypes.ROD.get());
                if (sub.isEmpty() || sub.get().isEmpty()) continue;
                for (ItemStack item : sub.get().getItems()) {
                    List<ResourceLocation> ids = map.computeIfAbsent(item.getItem(), i -> new ArrayList<>(1));
                    if (!ids.contains(e.getKey())) ids.add(e.getKey());
                }
            } catch (Exception ignored) {
                // a broken material from another pack shouldn't stop the others
            }
        }
        if (seen > 0) byItem = map;   // materials not loaded yet: don't keep an empty index
        return map;
    }

    /** The material whose rod this item is, or null. */
    @Nullable
    public static MaterialInstance materialFor(ItemStack stack) {
        if (stack.isEmpty()) return null;
        List<ResourceLocation> candidates = index().get(stack.getItem());
        if (candidates == null) return null;
        for (ResourceLocation id : candidates) {
            Material material = SgRegistries.MATERIAL.get(id);
            if (material == null) continue;
            var sub = material.getPartSubstitute(PartTypes.ROD.get());
            // the full test too, for ingredients that look at more than the item
            if (sub.isPresent() && sub.get().test(stack)) return MaterialInstance.of(DataResource.material(id));
        }
        return null;
    }

    /** True if this material may be part of a Drill Body. */
    public static boolean fitsBody(MaterialInstance material) {
        return material != null && material.allowedInPart(PartTypes.ROD.get())
                && material.isCraftingAllowed(PartTypes.ROD.get(), DrillSetup.DRILL_TYPE.get());
    }
}
