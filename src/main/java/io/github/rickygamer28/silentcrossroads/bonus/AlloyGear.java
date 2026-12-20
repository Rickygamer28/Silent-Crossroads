package io.github.rickygamer28.silentcrossroads.bonus;

import io.github.rickygamer28.silentcrossroads.AlloyData;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.item.gear.GearArmorItem;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;

import javax.annotation.Nullable;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/** Which Crossroads alloy a piece of Silent Gear armor is made of. */
public final class AlloyGear {
    private static final Map<String, AlloyData.Entry> BY_ID =
            AlloyData.ALLOYS.stream().collect(Collectors.toMap(AlloyData.Entry::id, e -> e, (a, b) -> a, HashMap::new));

    private AlloyGear() {}

    @Nullable
    public static AlloyData.Entry entry(String alloyId) {
        return BY_ID.get(alloyId);
    }

    /** The alloy the armor's main part (its plates) is made of, for set bonuses; null if it isn't a Crossroads alloy. */
    @Nullable
    public static String mainAlloy(ItemStack stack) {
        if (stack.isEmpty() || !(stack.getItem() instanceof GearArmorItem)) return null;
        return alloyOf(part(stack, PartTypes.MAIN.get()));
    }

    /**
     * The material whose set bonus the armor counts toward (BonusData.SETS): a Crossroads alloy, or one of the hard
     * mod metals and gems that have a set of their own; null otherwise.
     */
    @Nullable
    public static String setMaterial(ItemStack stack) {
        if (stack.isEmpty() || !(stack.getItem() instanceof GearArmorItem)) return null;
        PartInstance main = part(stack, PartTypes.MAIN.get());
        if (main == null) return null;
        try {
            MaterialInstance material = main.getPrimaryMaterial();
            ResourceLocation id = material == null ? null : material.getId();
            if (id == null || !SilentCrossroads.MOD_ID.equals(id.getNamespace())) return null;
            return BonusData.SETS.containsKey(id.getPath()) ? id.getPath() : null;
        } catch (RuntimeException e) {
            return null;
        }
    }

    /**
     * The alloy that shows on the outside of the armor: the coating's if it has one, otherwise the main part's (the
     * same part Silent Gear colours worn armor by).
     */
    @Nullable
    public static String outerAlloy(ItemStack stack) {
        if (stack.isEmpty() || !(stack.getItem() instanceof GearArmorItem)) return null;
        try {
            PartInstance coating = part(stack, PartTypes.COATING.get());
            return alloyOf(coating != null ? coating : part(stack, PartTypes.MAIN.get()));
        } catch (RuntimeException e) {
            return null;
        }
    }

    /**
     * The Silent Crossroads material the armor's coating is made of (for the coating sets of Malum spirits and
     * Thaumaturge crystals); null if it has no coating or the coating isn't one of ours.
     */
    @Nullable
    public static String coatingMaterial(ItemStack stack) {
        if (stack.isEmpty() || !(stack.getItem() instanceof GearArmorItem)) return null;
        PartInstance coating = part(stack, PartTypes.COATING.get());
        if (coating == null) return null;
        try {
            MaterialInstance material = coating.getPrimaryMaterial();
            ResourceLocation id = material == null ? null : material.getId();
            return id != null && SilentCrossroads.MOD_ID.equals(id.getNamespace()) ? id.getPath() : null;
        } catch (RuntimeException e) {
            return null;
        }
    }

    /** The colours an alloy's look flows through, one per metal, as 0xRRGGBB. */
    public static List<Integer> colors(String alloyId) {
        AlloyData.Entry entry = BY_ID.get(alloyId);
        return entry == null ? List.of() : entry.colors();
    }

    @Nullable
    private static PartInstance part(ItemStack stack, PartType type) {
        try {
            return GearData.getPartOfType(stack, type);
        } catch (RuntimeException e) {
            return null;
        }
    }

    @Nullable
    private static String alloyOf(@Nullable PartInstance part) {
        if (part == null) return null;
        MaterialInstance material = part.getPrimaryMaterial();
        if (material == null) return null;
        ResourceLocation id = material.getId();
        if (id == null || !SilentCrossroads.MOD_ID.equals(id.getNamespace())) return null;
        return BY_ID.containsKey(id.getPath()) ? id.getPath() : null;
    }
}
