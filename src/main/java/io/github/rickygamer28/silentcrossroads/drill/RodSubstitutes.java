package io.github.rickygamer28.silentcrossroads.drill;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.util.DataResource;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.PartTypes;

import javax.annotation.Nullable;
import java.util.Map;

/**
 * Silent Gear materials whose rod is a ready-made item instead of something crafted: a blaze rod is the Blaze Rod
 * material's rod, a stick the Wood material's, and so on ("part substitutes"). Their materials have no crafting
 * ingredient, so Silent Gear's own part recipes never accept them; the Drill Body takes them through these helpers.
 */
public final class RodSubstitutes {
    private RodSubstitutes() {}

    /** The material whose rod this item is, or null. */
    @Nullable
    public static MaterialInstance materialFor(ItemStack stack) {
        if (stack.isEmpty()) return null;
        for (Map.Entry<ResourceLocation, Material> e : SgRegistries.MATERIAL.entrySet()) {
            try {
                if (!e.getValue().hasPartSubstitutes()) continue;
                var sub = e.getValue().getPartSubstitute(PartTypes.ROD.get());
                if (sub.isPresent() && !sub.get().isEmpty() && sub.get().test(stack)) {
                    return MaterialInstance.of(DataResource.material(e.getKey()));
                }
            } catch (Exception ignored) {
                // a broken material from another pack shouldn't stop the others
            }
        }
        return null;
    }

    /** True if this material may be part of a Drill Body. */
    public static boolean fitsBody(MaterialInstance material) {
        return material != null && material.allowedInPart(PartTypes.ROD.get())
                && material.isCraftingAllowed(PartTypes.ROD.get(), DrillSetup.DRILL_TYPE.get());
    }
}
