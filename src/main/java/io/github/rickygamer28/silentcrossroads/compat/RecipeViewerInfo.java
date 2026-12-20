package io.github.rickygamer28.silentcrossroads.compat;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.bonus.BonusData;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.setup.SgRegistries;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Info pages that JEI and EMI both show (compat/jei, compat/emi): the set bonus on every Crossroads alloy and every
 * hard mod metal or gem that has one, and how the Gear Forge works. Only uses vanilla and Silent Gear classes, so it
 * loads with either viewer.
 */
public final class RecipeViewerInfo {
    private RecipeViewerInfo() {}

    /** Items and the lines about them. */
    public record Page(String id, List<ItemStack> items, List<Component> lines) {}

    /** One page per material with a set bonus, on the items that make it (only materials that loaded). */
    public static List<Page> setBonusPages() {
        List<Page> out = new ArrayList<>();
        Map<String, BonusData.SetBonus> sorted = new TreeMap<>(BonusData.SETS);
        for (Map.Entry<String, BonusData.SetBonus> e : sorted.entrySet()) {
            Material material;
            try {
                material = SgRegistries.MATERIAL.get(SilentCrossroads.id(e.getKey()));
            } catch (RuntimeException ex) {
                material = null;
            }
            if (material == null) continue;
            List<ItemStack> items;
            try {
                // an empty tag (the material's mod isn't installed) shows as a barrier: leave those out
                items = Arrays.stream(material.getIngredient().getItems())
                        .filter(s -> !s.isEmpty() && !s.is(Items.BARRIER))
                        .map(s -> s.copyWithCount(1)).toList();
            } catch (RuntimeException ex) {
                continue;
            }
            if (items.isEmpty()) continue;
            List<Component> lines = new ArrayList<>();
            lines.add(Component.translatable("jei.silentcrossroads.set_info",
                    Component.translatable("material.silentcrossroads." + e.getKey())));
            for (BonusData.Half half : e.getValue().halves()) {
                lines.add(Component.translatable("set.silentcrossroads.half",
                        Component.translatable("set.silentcrossroads.half." + half.id()),
                        Component.translatable("enchantment.level." + half.level()),
                        Component.translatable("set.silentcrossroads.half." + half.id() + "." + half.level()))
                        .withStyle(ChatFormatting.DARK_PURPLE));
            }
            lines.add(Component.translatable("jei.silentcrossroads.set_info.more").withStyle(ChatFormatting.DARK_GRAY));
            out.add(new Page("set/" + e.getKey(), items, lines));
        }
        return out;
    }

    /** The Gear Forge controller's page (only with Productive Metalworks, which the Gear Forge needs). */
    public static List<Page> gearForgePages() {
        var item = BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID,
                "gear_forge_controller"));
        if (item == Items.AIR) return List.of();
        return List.of(new Page("gear_forge", List.of(new ItemStack(item)),
                List.of(Component.translatable("jei.silentcrossroads.gear_forge_info"))));
    }
}
