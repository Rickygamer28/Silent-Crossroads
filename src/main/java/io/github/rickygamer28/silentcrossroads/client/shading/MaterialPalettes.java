package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.platform.NativeImage;
import io.github.rickygamer28.silentcrossroads.AlloyData;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.MissingTextureAtlasSprite;
import net.minecraft.client.renderer.texture.SpriteContents;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.renderer.texture.atlas.SpriteSource;
import net.minecraft.client.resources.metadata.animation.AnimationMetadataSection;
import net.minecraft.client.resources.metadata.animation.FrameSize;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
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
 * metals' colours. Textures are read from the loaded atlases; items drawn by code are drawn off-screen once
 * ({@link ItemSnapshots}). When the item still can't be read (or reads as plain grey while the material itself is
 * coloured, as with tinted grey textures that couldn't be tinted), the material's own display colour is used; with no
 * item yet (a tag not yet sent) that is only for now. /crossroads_shading report lists where each material's colours
 * came from ({@link ShadingReport}). Cleared on resource reload, and the palettes when tags change.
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
        /** The item's own outline colour (GearShading.pickOutline), or -1. */
        int outline = -1;
        /** Gentler shading for this material (an override's "soft"). */
        boolean soft;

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
            if (order.length == 1) return new Sample(frames[0], frames[0], 0f, outline, soft);
            long tick = (Util.getMillis() / 50) % total;
            int i = 0;
            while (tick >= Math.max(1, times[i])) {
                tick -= Math.max(1, times[i]);
                i = (i + 1) % order.length;
            }
            int[] now = frames[order[i]], next = frames[order[(i + 1) % order.length]];
            float f = interpolate ? (float) tick / Math.max(1, times[i]) : 0f;
            return new Sample(now, next, f, outline, soft);
        }
    }

    /** Colours to draw with now; outline: the material's own outline colour for the part's edge, or -1 for none. */
    public record Sample(int[] now, int[] next, float f, int outline, boolean soft) {
        public Sample(int[] now, int[] next, float f) {
            this(now, next, f, -1, false);
        }
    }

    private static final Map<String, Palette> CACHE = new ConcurrentHashMap<>();
    /** Where each cached palette came from, for /crossroads_shading report. */
    private static final Map<String, String> SOURCE = new ConcurrentHashMap<>();
    /** The item picked for each material (and the item a part was made from): the renderer asks every frame. */
    private static final Map<String, ItemStack> CHOSEN = new ConcurrentHashMap<>();
    private static volatile Map<String, int[]> alloyColours;

    /** Everything: palettes and the off-screen drawings of items (on resource reload). */
    public static void clear() {
        forgetPalettes();
        ItemSnapshots.clear();
        ShadingOverrides.clear();
    }

    /** Only the palettes (when tags change, a material's item can change). */
    public static void forgetPalettes() {
        CACHE.clear();
        SOURCE.clear();
        CHOSEN.clear();
    }

    /** The shaded gear renderers keep what they made from the palettes: drop that so new palettes show. */
    public static void refreshRenderers() {
        CrossroadsGearRenderer.clear();
        ArmorShading.clear();
        ProjectileShading.clear();
        ReverieShading.clear();
    }

    /** A palette and where it came from. keep: false for a stopgap (no item yet, item still to be drawn). */
    public record Result(Palette palette, String source, boolean keep) {
        public boolean fellBack() {
            return source.startsWith("display colour");
        }
    }

    /** The palette for one material in a part (its item, or its alloy colours, or its display colour). */
    public static Palette of(MaterialInstance mat, GearType gearType, PartType partType) {
        ItemStack item = pickItem(mat);
        String key = key(mat, item);
        Palette cached = CACHE.get(key);
        if (cached != null) return cached;
        Result r = resolve(mat, item, gearType, partType, false);
        if (r.keep()) {
            CACHE.put(key, r.palette());
            SOURCE.put(key, r.source());
        }
        return r.palette();
    }

    /** For the report: the palette worked out now (an item drawn by code is drawn straight away), and its source. */
    public static Result explain(MaterialInstance mat, GearType gearType, PartType partType) {
        ItemStack item = pickItem(mat);
        Result r = resolve(mat, item, gearType, partType, true);
        if (r.keep()) {
            CACHE.put(key(mat, item), r.palette());
            SOURCE.put(key(mat, item), r.source());
        }
        return r;
    }

    private static String key(MaterialInstance mat, ItemStack item) {
        return mat.getId() + "|" + BuiltInRegistries.ITEM.getKey(item.getItem());
    }

    /**
     * The item to take a material's colours from: the one the part was made from, else the best of the material's
     * ingredient items. An item beats a block, an item with the material's name in it beats one without, and the barrier
     * a tag shows before the server has sent it never counts. Otherwise the ingredient's own order.
     */
    public static ItemStack pickItem(MaterialInstance mat) {
        String key = mat.getId() + "|" + BuiltInRegistries.ITEM.getKey(mat.getItem().getItem());
        ItemStack chosen = CHOSEN.get(key);
        if (chosen != null) return chosen;
        ItemStack picked = choose(mat);
        // nothing yet (a tag the server hasn't sent): not kept, so it is looked for again
        if (!picked.isEmpty()) CHOSEN.put(key, picked);
        return picked;
    }

    private static ItemStack choose(MaterialInstance mat) {
        ShadingOverrides.Entry ov = ShadingOverrides.get(mat.getId());
        if (ov != null && ov.item() != null) {
            var forced = BuiltInRegistries.ITEM.getOptional(ov.item());
            if (forced.isPresent()) return new ItemStack(forced.get());
        }
        ItemStack own = mat.getItem();
        if (!own.isEmpty() && !own.is(Items.BARRIER)) return own;
        ItemStack[] stacks;
        try {
            stacks = mat.getIngredient().getItems();
            // a material that is only a rod (blaze rod, end rod) has no ingredient of its own, only its rod substitute
            if (stacks.length == 0 && mat.get() != null && mat.get().hasPartSubstitutes()) {
                stacks = mat.get().getPartSubstitute(net.silentchaos512.gear.setup.gear.PartTypes.ROD.get())
                        .map(net.minecraft.world.item.crafting.Ingredient::getItems).orElse(stacks);
            }
        } catch (Throwable t) {
            return ItemStack.EMPTY;
        }
        String name = mat.getId().getPath();
        ItemStack best = ItemStack.EMPTY;
        int bestScore = Integer.MIN_VALUE;
        for (ItemStack s : stacks) {
            if (s.isEmpty() || s.is(Items.BARRIER)) continue;
            String path = BuiltInRegistries.ITEM.getKey(s.getItem()).getPath();
            // only the material's whole name counts: a shared word ("vines") would pick an odd item over the first
            int score = (s.getItem() instanceof BlockItem ? 0 : 4) + (path.contains(name) ? 3 : 0);
            if (score > bestScore) {
                bestScore = score;
                best = s;
            }
        }
        return best;
    }

    private static Result resolve(MaterialInstance mat, ItemStack item, GearType gearType, PartType partType, boolean drawNow) {
        int display = 0xFFFFFF;
        try {
            display = mat.getColor(gearType, partType) & 0xFFFFFF;
            return build(mat.getId(), item, display, drawNow);
        } catch (Throwable t) {
            SilentCrossroads.LOGGER.debug("Silent Crossroads: gear shading couldn't read {}: {}", key(mat, item), t.toString());
            return new Result(Palette.still(new int[]{display}), "display colour: error reading the item (" + t + ")", true);
        }
    }

    private static Result build(ResourceLocation materialId, ItemStack item, int display, boolean drawNow) {
        ShadingOverrides.Entry ov = ShadingOverrides.get(materialId);
        if (ov != null && ov.colours() != null) {
            Palette p = Palette.still(ov.colours());
            p.outline = ov.outline() != null ? ov.outline() : -1;
            p.soft = ov.soft();
            return new Result(p, "override colours", true);
        }
        int[] alloy = alloys().get(materialId.toString());
        if (alloy != null) {
            Palette p = Palette.still(alloy);
            if (ov != null && ov.outline() != null) p.outline = ov.outline();
            if (ov != null) p.soft = ov.soft();
            return new Result(p, "alloy colours", true);
        }
        Palette flat = Palette.still(new int[]{display});
        // no item yet (the material's tag hasn't arrived): the display colour for now, and tried again later
        if (item.isEmpty()) return new Result(flat, "display colour: no item to read (the material's tag is empty)", false);
        Read read = fromItem(item, drawNow, ov != null ? ov.picker() : null);
        if (read.waiting()) {
            return new Result(flat, "display colour for now: the item is drawn by code and waits to be drawn off-screen", false);
        }
        if (read.palette() == null) return new Result(flat, "display colour: " + read.why(), true);
        // a grey reading of a coloured material: the item was probably a tinted grey texture
        double maxChroma = 0;
        for (int[] f : read.palette().frames) for (int c : f) maxChroma = Math.max(maxChroma, GearShading.chroma(c));
        if (maxChroma < 0.03 && GearShading.chroma(display) > 0.08) {
            return new Result(flat, "display colour: the item reads as plain grey but the material is coloured", true);
        }
        if (ov != null && ov.outline() != null) read.palette().outline = ov.outline();
        if (ov != null) read.palette().soft = ov.soft();
        return new Result(read.palette(), read.how() + (ov != null ? " (with an override)" : ""), true);
    }

    /** What reading an item gave: its palette and how it was read, or why it couldn't be, or that it waits to be drawn. */
    private record Read(Palette palette, String how, String why, boolean waiting) {
        static Read ok(Palette p, String how) {
            return new Read(p, how, null, false);
        }

        static Read failed(String why) {
            return new Read(null, null, why, false);
        }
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

    /**
     * The item's texture layers as drawn (tints applied), one colour set per frame of its first animated layer. The
     * textures are read from the loaded atlases, so ones a mod builds while the game loads work too (their files, when
     * that can't be done). An item drawn by code (no flat texture) is drawn off-screen and read from that.
     */
    private static Read fromItem(ItemStack stack, boolean drawNow, String picker) {
        Minecraft mc = Minecraft.getInstance();
        BakedModel model = mc.getItemRenderer().getModel(stack, null, null, 0);
        if (model.isCustomRenderer()) return snapshot(stack, drawNow, "drawn off-screen (the item is drawn by code)");
        List<BakedQuad> quads = new ArrayList<>(model.getQuads(null, null, RandomSource.create(42L)));
        if (quads.isEmpty()) {
            for (Direction d : Direction.values()) quads.addAll(model.getQuads(null, d, RandomSource.create(42L)));
        }
        Map<TextureAtlasSprite, Integer> layers = new LinkedHashMap<>();
        for (BakedQuad q : quads) layers.putIfAbsent(q.getSprite(), q.getTintIndex());
        if (layers.isEmpty()) layers.put(model.getParticleIcon(), -1);

        List<Frames> read = new ArrayList<>();
        boolean fromFile = false;
        int missing = 0;
        for (Map.Entry<TextureAtlasSprite, Integer> e : layers.entrySet()) {
            TextureAtlasSprite sprite = e.getKey();
            if (sprite.contents().name().equals(MissingTextureAtlasSprite.getLocation())) {
                missing++;
                continue;
            }
            Frames f = Frames.fromSprite(sprite);
            if (f == null) {
                f = Frames.read(sprite.contents().name());
                if (f != null) fromFile = true;
            }
            if (f == null) continue;
            int tint = e.getValue() >= 0 ? mc.getItemColors().getColor(stack, e.getValue()) : -1;
            if (tint != -1) f.tint(tint & 0xFFFFFF);
            read.add(f);
        }
        // no texture at all (the game shows the purple and black pattern): drawing it would only pick up that pattern
        if (read.isEmpty() && missing == layers.size()) return Read.failed("the item has no texture (the game shows the missing-texture pattern)");
        if (read.isEmpty()) return snapshot(stack, drawNow, "drawn off-screen (no texture of the item could be read)");
        Frames base = read.get(0);
        for (Frames f : read) if (f.order.length > base.order.length) base = f;
        int size = base.size;
        int[][] colours = new int[base.images.length][];
        int outline = -1;
        for (int i = 0; i < base.images.length; i++) {
            int[] composed = new int[size * size];
            for (Frames f : read) f.over(composed, size, f == base ? i : 0);
            colours[i] = pick(composed, size, picker);
            if (colours[i].length == 0) return Read.failed("the item's texture is empty");
            if (i == 0) outline = GearShading.pickOutline(composed, size, size);
        }
        Palette palette = new Palette(colours, base.order, base.times, base.interpolate);
        palette.outline = outline;
        return Read.ok(palette, fromFile ? "item texture (read from its file)" : "item texture");
    }

    /** The colours of one frame, by the default picker or the one an override names. */
    private static int[] pick(int[] argb, int size, String picker) {
        if ("colourful".equals(picker)) return GearShading.pickBasesColourful(argb, size, size);
        if ("main".equals(picker)) return GearShading.pickBases(argb, size, size, 2.0);
        return GearShading.pickBases(argb, size, size);
    }

    private static Read snapshot(ItemStack stack, boolean drawNow, String how) {
        int[] bases = ItemSnapshots.get(stack, drawNow);
        if (bases == null) return new Read(null, null, null, true);
        if (bases.length == 0) return Read.failed("the item is drawn by code, and drawing it off-screen showed nothing");
        return Read.ok(Palette.still(bases), how);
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

        /** The sprite's pixels and animation as loaded into the atlas; null if they can't be read. */
        static Frames fromSprite(TextureAtlasSprite sprite) {
            try {
                SpriteContents c = sprite.contents();
                NativeImage image = c.originalImage;
                if (image == null) return null;
                int fw = c.width(), fh = c.height();
                if (fw <= 0 || fh <= 0) return null;
                int cols = image.getWidth() / fw, count = cols * (image.getHeight() / fh);
                if (count <= 0) return null;
                // big textures are sampled down to 64 pixels across: plenty for picking colours
                int full = Math.min(fw, fh), size = Math.min(full, 64);
                int[][] images = new int[Math.min(count, 64)][];
                for (int n = 0; n < images.length; n++) {
                    int ox = (n % cols) * fw, oy = (n / cols) * fh;
                    int[] px = new int[size * size];
                    for (int y = 0; y < size; y++) {
                        for (int x = 0; x < size; x++) {
                            px[y * size + x] = GearBandSource.fromAbgr(image.getPixelRGBA(ox + x * full / size, oy + y * full / size));
                        }
                    }
                    images[n] = px;
                }
                List<int[]> frames = new ArrayList<>();
                boolean interpolate = false;
                SpriteContents.AnimatedTexture anim = c.animatedTexture;
                if (anim != null) {
                    for (SpriteContents.FrameInfo f : anim.frames) {
                        if (f.index >= 0 && f.index < images.length) frames.add(new int[]{f.index, f.time});
                    }
                    interpolate = anim.interpolateFrames;
                }
                if (frames.isEmpty()) frames.add(new int[]{0, 1});
                int[] order = frames.stream().mapToInt(f -> f[0]).toArray();
                int[] times = frames.stream().mapToInt(f -> f[1]).toArray();
                return new Frames(size, images, order, times, interpolate);
            } catch (Throwable t) {
                // the image already freed, or the fields not opened up: the file is read instead
                return null;
            }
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
