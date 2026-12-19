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
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;

import javax.annotation.Nullable;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Gear shading for Silent Gear's 3D gear models drawn with one texture tinted per part by vertex colour: arrows in
 * flight (rod, tip, fletching) and the trident held or thrown (shaft, grip, prongs, tips). A shaded copy of the texture
 * is made with each part's area shaded in its own colours, and the model is drawn with it untinted (GearArrowRendererMixin,
 * GearTridentRendererMixin, GearTridentProjectileRendererMixin). A held trident gets its materials' colours; arrows and
 * thrown tridents only carry their parts' colours on the client, so they're shaded from those. Made the first time
 * a look is needed, from whatever texture is loaded, and dropped on resource reload.
 */
public final class ProjectileShading {
    private ProjectileShading() {}

    public static final ResourceLocation ARROW = ResourceLocation.fromNamespaceAndPath("silentgear", "textures/entity/arrow.png");
    public static final ResourceLocation TRIDENT = ResourceLocation.fromNamespaceAndPath("silentgear", "textures/item/trident/model.png");

    /** An area of a 32 x 32 texture (x0, y0, x1, y1) and the colours it's shaded with. */
    private record Area(int x0, int y0, int x1, int y1, int[] bases, boolean soft) {}

    private static final Map<String, Optional<ResourceLocation>> CACHE = new HashMap<>();

    public static void clear() {
        var textures = Minecraft.getInstance().getTextureManager();
        for (Optional<ResourceLocation> made : CACHE.values()) made.ifPresent(textures::release);
        CACHE.clear();
    }

    private static int[] one(int argb) {
        return new int[]{argb & 0xFFFFFF};
    }

    /** A flying arrow from its parts' colours (Silent Gear's arrow texture layout), or null to keep Silent Gear's look. */
    @Nullable
    public static ResourceLocation arrow(int rod, int tip, int fletching) {
        if (!ClientConfig.projectilesOn()) return null;
        int[] r = one(rod), t = one(tip), f = one(fletching);
        return get(ARROW, List.of(new Area(0, 0, 13, 5, r, true), new Area(5, 5, 6, 6, r, true), new Area(13, 0, 16, 5, t, false),
                new Area(16, 0, 20, 5, f, true), new Area(0, 5, 5, 10, f, true)));
    }

    /** A trident from its parts' colours (thrown), or null. Unset grip and tip colours fall back as Silent Gear's do. */
    @Nullable
    public static ResourceLocation trident(int rod, int grip, int spikes, int tip) {
        if (!ClientConfig.projectilesOn()) return null;
        int[] r = one(rod), g = grip == -1 ? r : one(grip), s = one(spikes), t = tip == -1 ? s : one(tip);
        return trident(r, g, s, t);
    }

    /** A held trident from its materials' colours, or null. */
    @Nullable
    public static ResourceLocation trident(ItemStack stack) {
        if (!ClientConfig.projectilesOn() || !(stack.getItem() instanceof GearItem gear)) return null;
        try {
            var construction = GearData.getConstruction(stack);
            int[] rod = colours(construction.getPartOfType(PartTypes.ROD.get()), gear, PartTypes.ROD.get());
            int[] grip = colours(construction.getPartOfType(PartTypes.GRIP.get()), gear, PartTypes.GRIP.get());
            int[] spikes = colours(construction.getCoatingOrMainPart(), gear, PartTypes.MAIN.get());
            int[] tip = colours(construction.getPartOfType(PartTypes.TIP.get()), gear, PartTypes.TIP.get());
            if (rod == null || spikes == null) return null;
            return trident(rod, grip != null ? grip : rod, spikes, tip != null ? tip : spikes);
        } catch (Throwable t) {
            return null;
        }
    }

    @Nullable
    private static int[] colours(@Nullable PartInstance part, GearItem gear, PartType pt) {
        return part == null ? null : CrossroadsGearRenderer.sample(part, gear.getGearType(), pt).now();
    }

    @Nullable
    private static ResourceLocation trident(int[] rod, int[] grip, int[] spikes, int[] tip) {
        return get(TRIDENT, List.of(new Area(0, 0, 4, 12, rod, true), new Area(0, 29, 4, 32, rod, true),
                new Area(0, 12, 4, 29, grip, true), new Area(4, 0, 8, 9, spikes, false), new Area(4, 9, 8, 11, tip, false)));
    }

    @Nullable
    private static ResourceLocation get(ResourceLocation base, List<Area> areas) {
        StringBuilder key = new StringBuilder(base.toString());
        for (Area a : areas) key.append('|').append(Arrays.toString(a.bases));
        String k = key.toString();
        Optional<ResourceLocation> cached = CACHE.get(k);
        if (cached != null) return cached.orElse(null);
        ResourceLocation made = null;
        try {
            made = make(base, areas, k);
        } catch (Throwable t) {
            SilentCrossroads.LOGGER.debug("Silent Crossroads: couldn't shade {}: {}", base, t.toString());
        }
        CACHE.put(k, Optional.ofNullable(made));
        return made;
    }

    @Nullable
    private static ResourceLocation make(ResourceLocation base, List<Area> areas, String key) {
        Optional<Resource> resource = Minecraft.getInstance().getResourceManager().getResource(base);
        if (resource.isEmpty()) return null;
        NativeImage image;
        try (InputStream in = resource.get().open()) {
            image = NativeImage.read(NativeImage.Format.RGBA, in);      // grey-and-alpha PNGs too
        } catch (Exception e) {
            return null;
        }
        int w = image.getWidth(), h = image.getHeight();
        double sx = w / 32.0, sy = h / 32.0;
        for (Area a : areas) {
            int x0 = (int) (a.x0 * sx), y0 = (int) (a.y0 * sy), x1 = (int) (a.x1 * sx), y1 = (int) (a.y1 * sy);
            // the area's own grey levels, ranked; the shading as deep as its contrast (as GearShading.split does)
            List<Integer> levels = new ArrayList<>();
            for (int y = y0; y < y1; y++) {
                for (int x = x0; x < x1; x++) {
                    int p = image.getPixelRGBA(x, y);
                    if ((p >>> 24) < 128) continue;
                    int lum = GearShading.luminance(GearBandSource.fromAbgr(p));
                    if (!levels.contains(lum)) levels.add(lum);
                }
            }
            if (levels.isEmpty()) continue;
            levels.sort(Integer::compare);
            double depth = Math.max(0.3, Math.min(1.0, (levels.get(levels.size() - 1) - levels.get(0)) / 150.0));
            for (int y = y0; y < y1; y++) {
                for (int x = x0; x < x1; x++) {
                    int p = image.getPixelRGBA(x, y);
                    int alpha = p >>> 24;
                    if (alpha < 128) continue;
                    int i = levels.indexOf(GearShading.luminance(GearBandSource.fromAbgr(p)));
                    double rank = levels.size() > 1 ? (double) i / (levels.size() - 1) : 0.7;
                    double q = GearShading.centred(rank, depth);
                    double t = y1 - y0 > 1 ? (double) (y - y0) / (y1 - y0 - 1) : 0.5;
                    int c = GearShading.colourAt(a.bases, q, t, a.soft);
                    image.setPixelRGBA(x, y, alpha << 24 | (c & 0xFF) << 16 | (c >> 8 & 0xFF) << 8 | (c >> 16 & 0xFF));
                }
            }
        }
        ResourceLocation id = SilentCrossroads.id("dynamic/shaded_" + base.getPath().replace(".png", "").replace('/', '_')
                + "/" + Integer.toHexString(key.hashCode()));
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(image));
        return id;
    }
}
