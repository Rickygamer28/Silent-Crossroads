package io.github.rickygamer28.silentcrossroads.client.shading;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;

import java.io.Reader;
import java.util.HashMap;
import java.util.Map;

/**
 * Gear shading set by hand for materials whose item doesn't give good colours: assets/silentcrossroads/gear_shading/
 * overrides.json, one entry per material id. Resource packs can add or replace entries (a higher pack wins per
 * material). Each entry may set:
 * <ul>
 * <li>"colors": ["#RRGGBB", ...]: the colours, in order along the part (the item isn't read)</li>
 * <li>"outline": "#RRGGBB", or "none": the outline colour (by default the item's own rim colour, when it has one)</li>
 * <li>"item": "mod:item": read this item instead of the one the material is made from</li>
 * <li>"picker": "colourful" (the most colourful bit of each section wins, as before 0.38) or "main" (the biggest
 * colour group wins)</li>
 * <li>"soft": true: gentler shading (as rods get), so a strongly coloured material keeps its colour in the highlights
 * instead of fading toward white</li>
 * </ul>
 * Cleared on resource reload.
 */
public final class ShadingOverrides {
    private ShadingOverrides() {}

    /** One material's entry. outline: null to read it from the item, -1 for none. picker: null for the default. */
    public record Entry(int[] colours, Integer outline, ResourceLocation item, String picker, boolean soft) {}

    private static final ResourceLocation FILE = SilentCrossroads.id("gear_shading/overrides.json");
    private static volatile Map<String, Entry> entries;

    public static void clear() {
        entries = null;
    }

    public static Entry get(ResourceLocation material) {
        Map<String, Entry> e = entries;
        if (e == null) entries = e = load();
        return e.get(material.toString());
    }

    private static Map<String, Entry> load() {
        Map<String, Entry> out = new HashMap<>();
        try {
            // lowest pack first, so a higher pack's entry replaces it
            for (Resource res : Minecraft.getInstance().getResourceManager().getResourceStack(FILE)) {
                try (Reader reader = res.openAsReader()) {
                    JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
                    for (Map.Entry<String, JsonElement> e : root.entrySet()) {
                        if (e.getKey().startsWith("_") || !e.getValue().isJsonObject()) continue;   // "_comment" keys
                        Entry parsed = parse(e.getValue().getAsJsonObject());
                        if (parsed != null) out.put(e.getKey(), parsed);
                    }
                } catch (Exception ex) {
                    SilentCrossroads.LOGGER.warn("Silent Crossroads: couldn't read {} from {}: {}", FILE, res.sourcePackId(), ex.toString());
                }
            }
        } catch (Exception ex) {
            SilentCrossroads.LOGGER.warn("Silent Crossroads: couldn't read the gear shading overrides: {}", ex.toString());
        }
        return out;
    }

    private static Entry parse(JsonObject o) {
        int[] colours = null;
        if (o.has("colors") && o.get("colors").isJsonArray()) {
            var arr = o.getAsJsonArray("colors");
            int[] c = new int[arr.size()];
            int n = 0;
            for (JsonElement el : arr) {
                Integer v = hex(el.getAsString());
                if (v != null) c[n++] = v;
            }
            if (n > 0) colours = java.util.Arrays.copyOf(c, n);
        }
        Integer outline = null;
        if (o.has("outline")) {
            String s = o.get("outline").getAsString();
            outline = s.equalsIgnoreCase("none") ? Integer.valueOf(-1) : hex(s);
        }
        ResourceLocation item = o.has("item") ? ResourceLocation.tryParse(o.get("item").getAsString()) : null;
        String picker = o.has("picker") ? o.get("picker").getAsString() : null;
        boolean soft = o.has("soft") && o.get("soft").getAsBoolean();
        if (colours == null && outline == null && item == null && picker == null && !soft) return null;
        return new Entry(colours, outline, item, picker, soft);
    }

    private static Integer hex(String s) {
        String t = s.trim();
        if (t.startsWith("#")) t = t.substring(1);
        if (t.length() == 8) t = t.substring(2);
        try {
            return t.length() == 6 ? Integer.parseInt(t, 16) : null;
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
