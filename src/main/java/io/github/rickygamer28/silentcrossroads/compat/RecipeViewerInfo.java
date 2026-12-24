package io.github.rickygamer28.silentcrossroads.compat;

import io.github.rickygamer28.silentcrossroads.DifficultyData;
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
 * hard mod metal or gem that has one, how hard every material is to get (DifficultyData: our balance difficulty from
 * material_difficulty.json, which tools/difficulty_info.py writes, the modpack's difficulty file, or an estimate), and
 * how the Gear Forge works. Only uses vanilla and Silent Gear classes, so it
 * loads with either viewer.
 */
public final class RecipeViewerInfo {
    private RecipeViewerInfo() {}

    /** Items and the lines about them. */
    public record Page(String id, List<ItemStack> items, List<Component> lines) {}

    /** The items that make a material, or an empty list if it didn't load or its mod isn't installed. */
    private static List<ItemStack> itemsOf(String materialId) {
        Material material;
        try {
            material = SgRegistries.MATERIAL.get(SilentCrossroads.id(materialId));
        } catch (RuntimeException ex) {
            return List.of();
        }
        return itemsOf(material);
    }

    private static List<ItemStack> itemsOf(Material material) {
        if (material == null) return List.of();
        try {
            // an empty tag (the material's mod isn't installed) shows as a barrier: leave those out
            return Arrays.stream(material.getIngredient().getItems())
                    .filter(s -> !s.isEmpty() && !s.is(Items.BARRIER))
                    .map(s -> s.copyWithCount(1)).toList();
        } catch (RuntimeException ex) {
            return List.of();
        }
    }

    /**
     * One page per material and alloy: how hard it is to get, and where it comes from (DifficultyData: Silent
     * Crossroads' own scores, the modpack's difficulty file, or an estimate from the mining tier for the rest).
     */
    public static List<Page> difficultyPages() {
        List<Page> out = new ArrayList<>();
        Map<ResourceLocation, Material> sorted = new TreeMap<>();
        try {
            for (Map.Entry<ResourceLocation, Material> e : SgRegistries.MATERIAL.entrySet()) {
                if (e.getKey() != null && e.getValue() != null) sorted.put(e.getKey(), e.getValue());
            }
        } catch (RuntimeException ex) {
            SilentCrossroads.LOGGER.warn("Silent Crossroads: couldn't list the materials for the difficulty pages", ex);
            return List.of();
        }
        for (Map.Entry<ResourceLocation, Material> e : sorted.entrySet()) {
            DifficultyData.Info x;
            try {
                x = DifficultyData.get(e.getKey(), e.getValue());
            } catch (RuntimeException ex) {
                continue;
            }
            if (x == null) continue;
            List<ItemStack> items = itemsOf(e.getValue());
            if (items.isEmpty()) continue;
            String key = "jei.silentcrossroads.difficulty.";
            List<Component> lines = new ArrayList<>();
            lines.add(Component.translatable("jei.silentcrossroads.difficulty",
                    Component.literal(trim(x.d())).withStyle(ChatFormatting.BOLD),
                    Component.translatable(key + "band." + x.band())));
            Component dim = x.dimKey() != null ? Component.translatable(x.dimKey())
                    : x.dimName() != null ? Component.literal(x.dimName()) : null;
            Component source = switch (x.src()) {
                case "ore" -> Component.translatable(key + "source.ore",
                        Component.translatable(key + "rarity." + x.rarity()), dim);
                case "mob", "chest" -> Component.translatable(key + "source." + x.src(), dim);
                case "boss" -> Component.translatable(key + "source.boss", x.boss());
                case "alloy" -> Component.translatable(key + "source.alloy", names(x.parents()));
                case "estimate" -> Component.translatable(key + "estimate", x.tier());
                case "fishing", "crafted", "farmed", "machine", "custom" -> Component.translatable(key + "source." + x.src());
                default -> null;
            };
            if (source != null) lines.add(source);
            if (!x.from().isEmpty()) lines.add(Component.translatable(key + "made_from", names(x.from())));
            if (!x.after().isEmpty()) lines.add(Component.translatable(key + "after", names(x.after())));
            if (x.danger()) lines.add(Component.translatable(key + "danger").withStyle(ChatFormatting.DARK_RED));
            if (x.time()) lines.add(Component.translatable(key + "time").withStyle(ChatFormatting.DARK_AQUA));
            if (x.origin() == DifficultyData.Origin.PACK) {
                lines.add(Component.translatable(key + "pack").withStyle(ChatFormatting.DARK_GREEN));
            }
            boolean ours = SilentCrossroads.MOD_ID.equals(e.getKey().getNamespace());
            lines.add(Component.translatable(key + (ours ? "more" : "more.other")).withStyle(ChatFormatting.DARK_GRAY));
            String page = ours ? e.getKey().getPath() : e.getKey().getNamespace() + "/" + e.getKey().getPath();
            out.add(new Page("difficulty/" + page, items, lines));
        }
        return out;
    }

    private static String trim(double d) {
        return d == Math.rint(d) ? String.valueOf((int) d) : String.valueOf(d);
    }

    /** "A, B and C" from a list of material name keys (a key with no translation shows as the id in words). */
    private static Component names(List<String> keys) {
        List<Component> parts = new ArrayList<>();
        for (String k : keys) parts.add(Component.translatableWithFallback(k, words(k.substring(k.lastIndexOf('.') + 1))));
        var out = Component.empty();
        for (int i = 0; i < parts.size(); i++) {
            if (i > 0) out.append(i == parts.size() - 1 ? " & " : ", ");
            out.append(parts.get(i));
        }
        return out;
    }

    private static String words(String id) {
        StringBuilder b = new StringBuilder();
        for (String w : id.split("_")) {
            if (w.isEmpty()) continue;
            if (b.length() > 0) b.append(' ');
            b.append(Character.toUpperCase(w.charAt(0))).append(w.substring(1));
        }
        return b.toString();
    }

    /** One page per material with a set bonus, on the items that make it (only materials that loaded). */
    public static List<Page> setBonusPages() {
        List<Page> out = new ArrayList<>();
        Map<String, BonusData.SetBonus> sorted = new TreeMap<>(BonusData.SETS);
        for (Map.Entry<String, BonusData.SetBonus> e : sorted.entrySet()) {
            List<ItemStack> items = itemsOf(e.getKey());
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
