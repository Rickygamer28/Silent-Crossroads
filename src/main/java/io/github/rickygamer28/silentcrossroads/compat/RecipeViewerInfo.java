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

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Info pages that JEI and EMI both show (compat/jei, compat/emi): the set bonus on every Crossroads alloy and every
 * hard mod metal or gem that has one, how hard every material is to get (its balance difficulty, from
 * material_difficulty.json, which tools/difficulty_info.py writes), and how the Gear Forge works. Only uses vanilla and Silent Gear classes, so it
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

    /** One page per material and alloy: how hard it is to get, and where it comes from. */
    public static List<Page> difficultyPages() {
        JsonObject all;
        try (InputStream in = RecipeViewerInfo.class.getResourceAsStream(
                "/assets/" + SilentCrossroads.MOD_ID + "/material_difficulty.json")) {
            if (in == null) return List.of();
            all = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (Exception ex) {
            SilentCrossroads.LOGGER.warn("Silent Crossroads: couldn't read material_difficulty.json", ex);
            return List.of();
        }
        List<Page> out = new ArrayList<>();
        for (String id : new java.util.TreeSet<>(all.keySet())) {
            List<ItemStack> items = itemsOf(id);
            if (items.isEmpty()) continue;
            JsonObject x = all.getAsJsonObject(id);
            String src = x.get("src").getAsString();
            String key = "jei.silentcrossroads.difficulty.";
            List<Component> lines = new ArrayList<>();
            lines.add(Component.translatable("jei.silentcrossroads.difficulty",
                    Component.literal(trim(x.get("d").getAsDouble())).withStyle(ChatFormatting.BOLD),
                    Component.translatable(key + "band." + x.get("band").getAsInt())));
            Component dim = x.has("dim") ? Component.translatable(key + "dim." + x.get("dim").getAsString()) : null;
            lines.add(switch (src) {
                case "ore" -> Component.translatable(key + "source.ore",
                        Component.translatable(key + "rarity." + x.get("rarity").getAsString()), dim);
                case "mob", "chest" -> Component.translatable(key + "source." + src, dim);
                case "boss" -> Component.translatable(key + "source.boss", x.get("boss").getAsString());
                case "alloy" -> Component.translatable(key + "source.alloy", names(x, "parents"));
                default -> Component.translatable(key + "source." + src);
            });
            if (x.has("from")) lines.add(Component.translatable(key + "made_from", names(x, "from")));
            if (x.has("after")) lines.add(Component.translatable(key + "after", names(x, "after")));
            if (x.has("danger")) lines.add(Component.translatable(key + "danger").withStyle(ChatFormatting.DARK_RED));
            if (x.has("time")) lines.add(Component.translatable(key + "time").withStyle(ChatFormatting.DARK_AQUA));
            lines.add(Component.translatable(key + "more").withStyle(ChatFormatting.DARK_GRAY));
            out.add(new Page("difficulty/" + id, items, lines));
        }
        return out;
    }

    private static String trim(double d) {
        return d == Math.rint(d) ? String.valueOf((int) d) : String.valueOf(d);
    }

    /** "A, B and C" from a list of material name keys. */
    private static Component names(JsonObject x, String field) {
        List<Component> parts = new ArrayList<>();
        for (JsonElement e : x.getAsJsonArray(field)) parts.add(Component.translatable(e.getAsString()));
        var out = Component.empty();
        for (int i = 0; i < parts.size(); i++) {
            if (i > 0) out.append(i == parts.size() - 1 ? " & " : ", ");
            out.append(parts.get(i));
        }
        return out;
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
