package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.platform.NativeImage;
import io.github.rickygamer28.silentcrossroads.AlloyData;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.renderer.texture.atlas.SpriteSource;
import net.minecraft.client.resources.metadata.animation.AnimationMetadataSection;
import net.minecraft.client.resources.metadata.animation.FrameSize;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.material.MaterialInstance;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/**
 * The colours each material gives Crossroads gear shading, picked from the item the material was made from
 * ({@link GearShading#pickBases}), one set per animation frame when the item is animated. Alloys of this mod use their
 * metals' colours. When the item can't be read (or reads as plain grey while the material itself is coloured, as with
 * tinted grey textures that couldn't be tinted), the material's own display colour is used. Cleared on resource reload.
 */
public final class MaterialPalettes {
    private MaterialPalettes() {}

    /** One material's colours: a set per frame, the frame order and times (ticks), and whether frames blend. */
    public static final class Palette {
        final int[][] frames;
        final int[] order;
        final int[] times;
        final int total;
        final boolean interpolate;

        Palette(int[][] frames, int[] order, int[] times, boolean interpolate) {
            this.frames = frames;
            this.order = order;
            this.times = times;
            int t = 0;
            for (int x : times) t += Math.max(1, x);
            this.total = Math.max(1, t);
            this.interpolate = interpolate;
        }

        static Palette still(int[] bases) {
            return new Palette(new int[][]{bases}, new int[]{0}, new int[]{1}, false);
        }

        public boolean animated() {
            return order.length > 1;
        }

        /** The colours now: {current frame's, next frame's} and how far towards the next (0 when not blending). */
        public Sample sample() {
            if (order.length == 1) return new Sample(frames[0], frames[0], 0f);
            long tick = (Util.getMillis() / 50) % total;
            int i = 0;
            while (tick >= Math.max(1, times[i])) {
                tick -= Math.max(1, times[i]);
                i = (i + 1) % order.length;
            }
            int[] now = frames[order[i]], next = frames[order[(i + 1) % order.length]];
            float f = interpolate ? (float) tick / Math.max(1, times[i]) : 0f;
            return new Sample(now, next, f);
        }
    }

    public record Sample(int[] now, int[] next, float f) {}

    private static final Map<String, Palette> CACHE = new ConcurrentHashMap<>();
    private static volatile Map<String, int[]> alloyColours;

    public static void clear() {
        CACHE.clear();
    }

    /** The palette for one material in a part (its item, or its alloy colours, or its display colour). */
    public static Palette of(MaterialInstance mat, GearType gearType, PartType partType) {
        ItemStack item = mat.getItem();
        if (item.isEmpty()) {
            ItemStack[] stacks = mat.getIngredient().getItems();
            item = stacks.length > 0 ? stacks[0] : ItemStack.EMPTY;
        }
        String key = mat.getId() + "|" + BuiltInRegistries.ITEM.getKey(item.getItem());
        Palette cached = CACHE.get(key);
        if (cached != null) return cached;
        int display = 0xFFFFFF;
        Palette made;
        try {
            display = mat.getColor(gearType, partType) & 0xFFFFFF;
            made = build(mat.getId(), item, display);
        } catch (Throwable t) {
            SilentCrossroads.LOGGER.debug("Silent Crossroads: gear shading couldn't read {}: {}", key, t.toString());
            made = Palette.still(new int[]{display});
        }
        CACHE.put(key, made);
        return made;
    }

    private static Palette build(ResourceLocation materialId, ItemStack item, int display) {
        int[] alloy = alloys().get(materialId.toString());
        if (alloy != null) return Palette.still(alloy);
        if (item.isEmpty()) return Palette.still(new int[]{display});
        Palette fromItem = fromItem(item);
        if (fromItem == null) return Palette.still(new int[]{display});
        // a grey reading of a coloured material: the item was probably a tinted grey texture
        double maxChroma = 0;
        for (int[] f : fromItem.frames) for (int c : f) maxChroma = Math.max(maxChroma, GearShading.chroma(c));
        if (maxChroma < 0.03 && GearShading.chroma(display) > 0.08) return Palette.still(new int[]{display});
        return fromItem;
    }

    private static Map<String, int[]> alloys() {
        Map<String, int[]> a = alloyColours;
        if (a == null) {
            a = new HashMap<>();
            for (AlloyData.Entry e : AlloyData.ALLOYS) {
                if (e.colors().isEmpty()) continue;
                a.put(SilentCrossroads.id(e.id()).toString(), e.colors().stream().mapToInt(Integer::intValue).toArray());
            }
            alloyColours = a;
        }
        return a;
    }

    /** The item's texture layers as drawn (tints applied), one colour set per frame of its first animated layer. */
    private static Palette fromItem(ItemStack stack) {
        Minecraft mc = Minecraft.getInstance();
        var model = mc.getItemRenderer().getModel(stack, null, null, 0);
        List<BakedQuad> quads = new ArrayList<>(model.getQuads(null, null, RandomSource.create(42L)));
        if (quads.isEmpty()) {
            for (Direction d : Direction.values()) quads.addAll(model.getQuads(null, d, RandomSource.create(42L)));
        }
        Map<TextureAtlasSprite, Integer> layers = new LinkedHashMap<>();
        for (BakedQuad q : quads) layers.putIfAbsent(q.getSprite(), q.getTintIndex());
        if (layers.isEmpty()) layers.put(model.getParticleIcon(), -1);

        List<Frames> read = new ArrayList<>();
        for (Map.Entry<TextureAtlasSprite, Integer> e : layers.entrySet()) {
            Frames f = Frames.read(e.getKey().contents().name());
            if (f == null) continue;
            int tint = e.getValue() >= 0 ? mc.getItemColors().getColor(stack, e.getValue()) : -1;
            if (tint != -1) f.tint(tint & 0xFFFFFF);
            read.add(f);
        }
        if (read.isEmpty()) return null;
        Frames base = read.get(0);
        for (Frames f : read) if (f.order.length > base.order.length) base = f;
        int size = base.size;
        int[][] colours = new int[base.images.length][];
        for (int i = 0; i < base.images.length; i++) {
            int[] composed = new int[size * size];
            for (Frames f : read) f.over(composed, size, f == base ? i : 0);
            colours[i] = GearShading.pickBases(composed, size, size);
            if (colours[i].length == 0) return null;
        }
        return new Palette(colours, base.order, base.times, base.interpolate);
    }

    /** A texture's frames (ARGB), as its animation metadata cuts and orders them. */
    private static final class Frames {
        final int size;
        final int[][] images;
        final int[] order, times;
        final boolean interpolate;

        Frames(int size, int[][] images, int[] order, int[] times, boolean interpolate) {
            this.size = size;
            this.images = images;
            this.order = order;
            this.times = times;
            this.interpolate = interpolate;
        }

        static Frames read(ResourceLocation sprite) {
            ResourceLocation file = SpriteSource.TEXTURE_ID_CONVERTER.idToFile(sprite);
            Optional<Resource> res = Minecraft.getInstance().getResourceManager().getResource(file);
            if (res.isEmpty()) return null;
            try (InputStream in = res.get().open(); NativeImage image = NativeImage.read(in)) {
                AnimationMetadataSection meta = res.get().metadata().getSection(AnimationMetadataSection.SERIALIZER)
                        .orElse(AnimationMetadataSection.EMPTY);
                FrameSize fs = meta.calculateFrameSize(image.getWidth(), image.getHeight());
                int fw = fs.width(), fh = fs.height();
                if (fw <= 0 || fh <= 0 || fw > 256) return null;
                int size = Math.min(fw, fh);
                int cols = image.getWidth() / fw, count = cols * (image.getHeight() / fh);
                if (count <= 0) return null;
                int[][] images = new int[Math.min(count, 64)][];
                for (int n = 0; n < images.length; n++) {
                    int ox = (n % cols) * fw, oy = (n / cols) * fh;
                    int[] px = new int[size * size];
                    for (int y = 0; y < size; y++) {
                        for (int x = 0; x < size; x++) px[y * size + x] = GearBandSource.fromAbgr(image.getPixelRGBA(ox + x, oy + y));
                    }
                    images[n] = px;
                }
                List<int[]> frames = new ArrayList<>();
                meta.forEachFrame((index, time) -> {
                    if (index >= 0 && index < images.length) frames.add(new int[]{index, time});
                });
                if (frames.isEmpty()) {
                    for (int n = 0; n < images.length; n++) frames.add(new int[]{n, meta.getDefaultFrameTime()});
                }
                if (images.length == 1) frames.subList(1, frames.size()).clear();
                int[] order = frames.stream().mapToInt(f -> f[0]).toArray();
                int[] times = frames.stream().mapToInt(f -> f[1]).toArray();
                return new Frames(size, images, order, times, meta.isInterpolatedFrames());
            } catch (Exception e) {
                return null;
            }
        }

        void tint(int rgb) {
            int tr = rgb >> 16 & 255, tg = rgb >> 8 & 255, tb = rgb & 255;
            for (int[] img : images) {
                for (int i = 0; i < img.length; i++) {
                    int p = img[i];
                    img[i] = (p & 0xFF000000) | ((p >> 16 & 255) * tr / 255) << 16 | ((p >> 8 & 255) * tg / 255) << 8 | (p & 255) * tb / 255;
                }
            }
        }

        /** Lays this texture's frame over the picture (opaque pixels win; sizes are matched by sampling). */
        void over(int[] into, int intoSize, int frame) {
            int[] img = images[Math.min(frame, images.length - 1)];
            for (int y = 0; y < intoSize; y++) {
                for (int x = 0; x < intoSize; x++) {
                    int p = img[(y * size / intoSize) * size + (x * size / intoSize)];
                    if ((p >>> 24) > 128) into[y * intoSize + x] = p;
                }
            }
        }
    }
}
