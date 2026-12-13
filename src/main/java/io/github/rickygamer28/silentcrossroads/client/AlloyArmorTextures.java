package io.github.rickygamer28.silentcrossroads.client;

import com.mojang.blaze3d.platform.NativeImage;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.bonus.AlloyGear;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;

import javax.annotation.Nullable;
import java.io.InputStream;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Client only: worn-armor textures for Crossroads alloys. Silent Gear's armor texture for the material's look is
 * grey and gets tinted with one colour; here it is copied while the game runs and each pixel is tinted with the
 * colour of the alloy at that spot instead, flowing corner to corner through every one of its metals, like its ingot
 * and block. Nothing of Silent Gear's is stored in this mod: the copies are made from whatever texture the game has
 * loaded (a resource pack's too), and dropped when resources reload.
 */
public final class AlloyArmorTextures {
    private static final Map<String, Optional<ResourceLocation>> CACHE = new HashMap<>();

    private AlloyArmorTextures() {}

    /** The recoloured texture for this alloy and Silent Gear armor texture, made the first time it's asked for. */
    @Nullable
    public static ResourceLocation get(ResourceLocation base, String alloy) {
        String key = alloy + "|" + base;
        Optional<ResourceLocation> cached = CACHE.get(key);
        if (cached != null) return cached.orElse(null);
        ResourceLocation made = make(base, alloy);
        CACHE.put(key, Optional.ofNullable(made));
        return made;
    }

    /** After a resource reload: the base textures may have changed (another resource pack), so make them again. */
    public static void clear() {
        var textures = Minecraft.getInstance().getTextureManager();
        for (Optional<ResourceLocation> made : CACHE.values()) made.ifPresent(textures::release);
        CACHE.clear();
    }

    @Nullable
    private static ResourceLocation make(ResourceLocation base, String alloy) {
        List<Integer> colors = AlloyGear.colors(alloy);
        if (colors.isEmpty()) return null;
        Optional<Resource> resource = Minecraft.getInstance().getResourceManager().getResource(base);
        if (resource.isEmpty()) return null;
        NativeImage image;
        try (InputStream in = resource.get().open()) {
            image = NativeImage.read(in);
        } catch (Exception e) {
            SilentCrossroads.LOGGER.warn("Could not read armor texture {} for alloy {}", base, alloy, e);
            return null;
        }
        int w = image.getWidth(), h = image.getHeight();
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int abgr = image.getPixelRGBA(x, y);
                int a = abgr >>> 24;
                if (a == 0) continue;
                int r = abgr & 0xFF, g = (abgr >> 8) & 0xFF, b = (abgr >> 16) & 0xFF;
                int c = flow(colors, (x / (float) w + y / (float) h) / 2f);
                int cr = (c >> 16) & 0xFF, cg = (c >> 8) & 0xFF, cb = c & 0xFF;
                // the same as Silent Gear's tint (multiply), only with the colour of this spot
                int nr = r * cr / 255, ng = g * cg / 255, nb = b * cb / 255;
                image.setPixelRGBA(x, y, (a << 24) | (nb << 16) | (ng << 8) | nr);
            }
        }
        String path = base.getNamespace() + "/" + base.getPath().replace(".png", "").replace('/', '_');
        ResourceLocation id = SilentCrossroads.id("dynamic/alloy_armor/" + alloy + "/" + path);
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(image));
        return id;
    }

    /** The colour at t (0..1) along the alloy: each metal in turn, smoothly blended where two meet. */
    private static int flow(List<Integer> colors, float t) {
        int n = colors.size();
        if (n == 1) return colors.getFirst();
        float pos = Math.max(0f, Math.min(1f, t)) * (n - 1);
        int k = Math.min((int) pos, n - 2);
        float f = pos - k;
        f = f * f * (3 - 2 * f);
        int c1 = colors.get(k), c2 = colors.get(k + 1);
        int r = Math.round(((c1 >> 16) & 0xFF) * (1 - f) + ((c2 >> 16) & 0xFF) * f);
        int g = Math.round(((c1 >> 8) & 0xFF) * (1 - f) + ((c2 >> 8) & 0xFF) * f);
        int b = Math.round((c1 & 0xFF) * (1 - f) + (c2 & 0xFF) * f);
        return (r << 16) | (g << 8) | b;
    }
}
