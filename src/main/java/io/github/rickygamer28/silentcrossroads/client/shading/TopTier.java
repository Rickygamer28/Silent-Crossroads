package io.github.rickygamer28.silentcrossroads.client.shading;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.resources.ResourceLocation;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * The very top tier of materials (difficulty above 4.75, the last of the five stages players see), from the difficulty
 * data in the jar (material_difficulty.json, tools/difficulty_info.py): gear made from them shimmers.
 */
public final class TopTier {
    private TopTier() {}

    public static final double FROM = 4.75;
    private static Set<String> top;

    private static Set<String> top() {
        if (top != null) return top;
        Set<String> out = new HashSet<>();
        try (InputStream in = TopTier.class.getResourceAsStream("/assets/" + SilentCrossroads.MOD_ID + "/material_difficulty.json")) {
            if (in != null) {
                JsonObject all = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                for (Map.Entry<String, JsonElement> e : all.entrySet()) {
                    JsonElement d = e.getValue().getAsJsonObject().get("d");
                    if (d != null && d.getAsDouble() > FROM) out.add(e.getKey());
                }
            }
        } catch (Exception e) {
            SilentCrossroads.LOGGER.warn("Silent Crossroads: couldn't read the difficulty data, so no gear shimmers", e);
        }
        top = out;
        return top;
    }

    /** Whether any material of this part is a Crossroads material of the very top tier. */
    public static boolean has(PartInstance part) {
        if (part == null) return false;
        for (MaterialInstance m : part.getMaterials()) {
            ResourceLocation id = m.getId();
            if (id.getNamespace().equals(SilentCrossroads.MOD_ID) && top().contains(id.getPath())) return true;
        }
        return false;
    }

    public static int count() {
        return top().size();
    }
}
