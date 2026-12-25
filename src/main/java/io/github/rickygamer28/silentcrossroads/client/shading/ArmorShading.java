package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.platform.NativeImage;
import io.github.rickygamer28.silentcrossroads.ClientConfig;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.item.GearItem;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.util.GearData;

import javax.annotation.Nullable;
import java.io.InputStream;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

/**
 * Worn Silent Gear armor with Crossroads gear shading: Silent Gear tints a grey armor texture with one colour; here a
 * copy of it is made with each pixel's brightness (against the texture's average) mapped onto the middle of the shade
 * ramp of the armor's materials (coating first, then main part), so its soft detail stays soft, their colours flowing head to toe ({@link #regionT}) when there are several. Made the first time a look
 * is needed, from whatever texture is loaded (a resource pack's too), and dropped on resource reload. An animated
 * material gets one texture per frame, picked as the frames come round, so worn armor animates too. A material marked
 * soft in the shading overrides (Dragon Heart) is worn on the narrower, gentler ramp, as its tools are. The material's
 * outline colour isn't used here: an armor texture's see-through edges are seams of the model, not the armor's outline.
 */
public final class ArmorShading {
    private ArmorShading() {}

    private static final Map<String, Optional<ResourceLocation>> CACHE = new HashMap<>();

    /** Whether this armor is drawn shaded (then Silent Gear's tint must be white). */
    public static boolean applies(ItemStack stack) {
        if (!ClientConfig.wornOn() || !(stack.getItem() instanceof GearItem)) return false;
        PartInstance part = GearData.getConstruction(stack).getCoatingOrMainPart();
        return part != null && !part.getMaterials().isEmpty();
    }

    /** The shaded copy of this Silent Gear armor texture for this armor, or null to keep Silent Gear's. */
    @Nullable
    public static ResourceLocation get(ResourceLocation base, ItemStack stack) {
        if (!applies(stack)) return null;
        try {
            PartInstance part = GearData.getConstruction(stack).getCoatingOrMainPart();
            GearItem item = (GearItem) stack.getItem();
            MaterialPalettes.Sample s = CrossroadsGearRenderer.sample(part, item.getGearType(), part.getType());
            int[] bases = s.now();
            String key = base + "|" + Arrays.toString(bases) + (s.soft() ? "|soft" : "");
            Optional<ResourceLocation> cached = CACHE.get(key);
            if (cached != null) return cached.orElse(null);
            ResourceLocation made = make(base, bases, false, s.soft());
            CACHE.put(key, Optional.ofNullable(made));
            return made;
        } catch (Throwable t) {
            SilentCrossroads.LOGGER.debug("Silent Crossroads: couldn't shade armor texture {}: {}", base, t.toString());
            return null;
        }
    }

    /** Silent Gear's elytra texture (grey, tinted with the wings' material). */
    public static final ResourceLocation ELYTRA = ResourceLocation.fromNamespaceAndPath("silentgear", "textures/entity/elytra.png");

    /** The shaded wings for this Silent Gear elytra (colours flowing from the shoulders to the tips), or null. */
    @Nullable
    public static ResourceLocation elytra(ItemStack stack) {
        if (!applies(stack)) return null;
        try {
            PartInstance part = GearData.getConstruction(stack).getCoatingOrMainPart();
            GearItem item = (GearItem) stack.getItem();
            MaterialPalettes.Sample s = CrossroadsGearRenderer.sample(part, item.getGearType(), part.getType());
            int[] bases = s.now();
            String key = "elytra|" + Arrays.toString(bases) + (s.soft() ? "|soft" : "");
            Optional<ResourceLocation> cached = CACHE.get(key);
            if (cached != null) return cached.orElse(null);
            ResourceLocation made = make(ELYTRA, bases, true, s.soft());
            CACHE.put(key, Optional.ofNullable(made));
            return made;
        } catch (Throwable t) {
            return null;
        }
    }

    public static void clear() {
        var textures = Minecraft.getInstance().getTextureManager();
        for (Optional<ResourceLocation> made : CACHE.values()) made.ifPresent(textures::release);
        CACHE.clear();
    }

    /**
     * Where a texel of the standard armor texture layout (64 x 32: head at the top, legs bottom left, body in the
     * middle, arms right of it) sits on the body: 0 the top of the head, 1 the feet. Several colours then flow head to
     * toe on whatever is worn.
     */
    static double regionT(double u, double v) {
        double frac = Math.max(0, Math.min(1, (v - 20) / 12));
        if (v < 16) return 0.05 + 0.10 * Math.max(0, Math.min(1, (v - 8) / 8));
        if (u < 16) return 0.6 + 0.4 * frac;
        return 0.2 + 0.4 * frac;
    }

    @Nullable
    private static ResourceLocation make(ResourceLocation base, int[] bases, boolean elytra, boolean soft) {
        Optional<Resource> resource = Minecraft.getInstance().getResourceManager().getResource(base);
        if (resource.isEmpty()) return null;
        NativeImage image;
        try (InputStream in = resource.get().open()) {
            image = NativeImage.read(NativeImage.Format.RGBA, in);      // grey-and-alpha PNGs too
        } catch (Exception e) {
            return null;
        }
        int w = image.getWidth(), h = image.getHeight();
        // armor textures are soft: light greys whose small differences are the detail. Each pixel keeps its own
        // brightness against the texture's average (a little darker stays a little darker), around the material's
        // own colour, instead of being spread over the whole ramp by rank (which made the detail harsh, dark spots)
        double sum = 0;
        int count = 0;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = image.getPixelRGBA(x, y);
                if ((p >>> 24) == 0) continue;
                sum += GearShading.toLab(GearBandSource.fromAbgr(p) & 0xFFFFFF)[0];
                count++;
            }
        }
        if (count == 0) return null;
        double mean = sum / count;
        Map<Long, Integer> done = new HashMap<>();
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = image.getPixelRGBA(x, y);
                int a = p >>> 24;
                if (a == 0) continue;
                double L = GearShading.toLab(GearBandSource.fromAbgr(p) & 0xFFFFFF)[0];
                double q = Math.max(0.35, Math.min(0.92, 0.62 + 1.5 * (L - mean)));
                double t = elytra ? Math.min(1, y * 32.0 / h / 21.0) : regionT(x * 64.0 / w, y * 32.0 / h);
                // the flow only needs a few steps across the body: reuse colours per shade and step
                long k = (long) (q * 1000) << 8 | (bases.length > 1 ? (int) (t * 32) : 0);
                int c = done.computeIfAbsent(k, kk -> GearShading.colourAt(bases, q, t, soft));
                image.setPixelRGBA(x, y, a << 24 | (c & 0xFF) << 16 | (c >> 8 & 0xFF) << 8 | (c >> 16 & 0xFF));
            }
        }
        ResourceLocation id = SilentCrossroads.id("dynamic/shaded_armor/" + Integer.toHexString((base + Arrays.toString(bases) + soft).hashCode())
                + "/" + base.getPath().replace(".png", "").replace('/', '_'));
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(image));
        return id;
    }
}
