package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Transformation;
import io.github.rickygamer28.silentcrossroads.ClientConfig;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.model.SimpleModelState;
import net.neoforged.neoforge.client.model.geometry.UnbakedGeometryHelper;
import net.silentchaos512.gear.api.item.GearItem;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.client.renderer.GearItemRenderer;
import net.silentchaos512.gear.client.renderer.GearRangedItemRenderer;
import net.silentchaos512.gear.client.util.GearColorUtils;
import net.silentchaos512.gear.core.component.GearConstructionData;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.GearTypes;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;
import net.silentchaos512.gear.util.GearHelper;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Draws Silent Gear gear with Crossroads gear shading, in place of Silent Gear's own drawing: GearItemRenderer (tools,
 * armor icons, curios, arrows, fishing rods) and GearRangedItemRenderer (bows, crossbows, slingshots), called from their
 * mixins. Each part layer Silent Gear would draw as one grey texture tinted with one colour is drawn instead as its
 * bands ({@link GearBandSource}), each tinted with the colour {@link GearShading} gives that band's shade and place along
 * the part, from the part's materials ({@link MaterialPalettes}).
 * <p>
 * With vanilla shapes on, a sword, pickaxe, axe, shovel or hoe takes vanilla's head and handle (a tip colours the far
 * end of the head, a grip the lower handle, a binding the upper handle), and the other tools' rods are drawn
 * stick-style. Example gear (creative tab, JEI), which has no parts, is drawn with steel and oak.
 * <p>
 * Everything is worked out before anything is drawn, so whatever it can't do falls back to Silent Gear cleanly.
 */
public final class CrossroadsGearRenderer {
    private CrossroadsGearRenderer() {}

    /** Head sections from this one up take the tip's colours (on vanilla-style tools with a tip). */
    private static final int TIP_FROM = GearShading.SEGMENTS - 2;
    /** Colours for example gear (no parts): a steel head, an oak handle, a white string, a teal gem. */
    private static final int[] EX_HEAD = {0xD0D2D8}, EX_ROD = {0x896727}, EX_STRING = {0xEEEEEE}, EX_GEM = {0x3FD8C8};
    private static final Map<TextureAtlasSprite, List<BakedQuad>> QUADS = new HashMap<>();
    private static final Map<Key, int[]> COLOURS = new HashMap<>();
    /** One array per paint colour (the colour cache keys on the array). */
    private static final Map<Integer, int[]> PAINT = new java.util.concurrent.ConcurrentHashMap<>();
    private static boolean failed;
    /**
     * What to draw, by the gear's construction data: Silent Gear keeps the same data object frame after frame while
     * the stack's parts don't change, so the plan is made once (the type, draw pull, broken look and ranged drawing
     * must match too: example gear of every type shares one empty construction).
     */
    private static final Map<GearConstructionData, Plan> PLANS = new java.util.IdentityHashMap<>();
    /** The gallery run's timing turns this off to compare. */
    public static boolean cachePlans = true;

    private record Plan(GearType type, int pull, boolean broken, boolean ranged, @javax.annotation.Nullable List<Op> ops) {}

    private record Key(int[] bases, int[] alt, Object bands, boolean soft, int altFrom) {}

    /** One sprite to draw with one colour; expand: grow the pose a hair after it, as Silent Gear does per layer. */
    /** A sprite to draw in a colour; glint: the band's place along a top-tier head (0 to 1) for the shimmer, else -1. */
    private record Op(TextureAtlasSprite sprite, int colour, boolean expand, float glint) {
        Op(TextureAtlasSprite sprite, int colour, boolean expand) {
            this(sprite, colour, expand, -1f);
        }
    }

    // the shimmer of top-tier gear (TopTier): every PERIOD milliseconds a glint runs along the head in SWEEP
    // milliseconds, brightening the bands near it; each item starts at its own time
    private static final long PERIOD = 3200, SWEEP = 900;
    private static final float GLINT_WIDTH = 0.2f, GLINT_STRENGTH = 0.55f;

    /** The parts of Silent Gear's drawing this needs, from either of its renderers. */
    private interface Sg {
        List<ResourceLocation> locations(GearType type, PartInstance part, GearConstructionData construction);

        void expand(ItemDisplayContext ctx, PoseStack pose);

        void after(GearConstructionData construction, VertexConsumer vc, ItemStack stack, Function<ResourceLocation, TextureAtlasSprite> atlas,
                   PoseStack pose, ItemDisplayContext ctx, int light, int overlay);

        boolean ranged();
    }

    public static void clear() {
        QUADS.clear();
        COLOURS.clear();
        PLANS.clear();
        failed = false;
    }

    // ------------------------------------------------------------------------------------------ entry points

    /** Tools, armor icons, curios: draws the gear and returns true, or returns false (nothing drawn) for Silent Gear. */
    public static boolean render(GearItemRenderer sg, ItemStack stack, ItemDisplayContext ctx, PoseStack pose,
                                 MultiBufferSource buffer, int light, int overlay) {
        return render(new Sg() {
            @Override
            public List<ResourceLocation> locations(GearType type, PartInstance part, GearConstructionData construction) {
                return sg.getPartTextureLocations(type, part, construction);
            }

            @Override
            public void expand(ItemDisplayContext c, PoseStack p) {
                sg.expandIfNotGui(c, p);
            }

            @Override
            public void after(GearConstructionData construction, VertexConsumer vc, ItemStack s, Function<ResourceLocation, TextureAtlasSprite> atlas,
                              PoseStack p, ItemDisplayContext c, int l, int o) {
                if (s.getItem() instanceof GearItem g && g.getGearType().matches(GearTypes.FISHING_ROD.get())) {
                    sg.rodLineRendering(construction, vc, s, atlas, p, c, l, o);
                }
            }

            @Override
            public boolean ranged() {
                return false;
            }
        }, stack, ctx, pose, buffer, light, overlay);
    }

    /** Bows, crossbows, slingshots. */
    public static boolean renderRanged(GearRangedItemRenderer sg, ItemStack stack, ItemDisplayContext ctx, PoseStack pose,
                                       MultiBufferSource buffer, int light, int overlay) {
        return render(new Sg() {
            @Override
            public List<ResourceLocation> locations(GearType type, PartInstance part, GearConstructionData construction) {
                return sg.getPartTextureLocations(type, part, construction);
            }

            @Override
            public void expand(ItemDisplayContext c, PoseStack p) {
                sg.expandIfNotGui(c, p);
            }

            @Override
            public void after(GearConstructionData construction, VertexConsumer vc, ItemStack s, Function<ResourceLocation, TextureAtlasSprite> atlas,
                              PoseStack p, ItemDisplayContext c, int l, int o) {
                sg.crossbowProjectileRendering(vc, s, atlas, p, c, l, o);
            }

            @Override
            public boolean ranged() {
                return true;
            }
        }, stack, ctx, pose, buffer, light, overlay, sg.getPullState(stack));
    }

    private static boolean render(Sg sg, ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffer,
                                  int light, int overlay) {
        return render(sg, stack, ctx, pose, buffer, light, overlay, -1);
    }

    private static boolean render(Sg sg, ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffer,
                                  int light, int overlay, int pull) {
        if (failed || !ClientConfig.itemsOn() || GearBandSource.index().isEmpty()) return false;
        if (!(stack.getItem() instanceof GearItem item)) return false;
        List<Op> ops;
        try {
            GearType type = item.getGearType();
            GearConstructionData construction = GearData.getConstruction(stack);
            boolean broken = GearHelper.isBroken(stack);
            Plan cached = cachePlans ? PLANS.get(construction) : null;
            if (cached != null && cached.type() == type && cached.pull() == pull && cached.broken() == broken
                    && cached.ranged() == sg.ranged()) {
                ops = cached.ops();
            } else {
                ops = plan(sg, stack, type, pull);
                if (cachePlans) {
                    if (PLANS.size() > 4096) PLANS.clear();
                    PLANS.put(construction, new Plan(type, pull, broken, sg.ranged(), ops));
                }
            }
        } catch (Throwable t) {
            failed = true;
            SilentCrossroads.LOGGER.error("Silent Crossroads: gear shading failed, falling back to Silent Gear's drawing until the next resource reload", t);
            return false;
        }
        if (ops == null) return false;
        Function<ResourceLocation, TextureAtlasSprite> atlas = Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS);
        pose.pushPose();
        VertexConsumer vc = buffer.getBuffer(RenderType.cutout());
        float glint = glintAt(stack);
        for (Op op : ops) {
            int colour = op.colour;
            if (op.glint >= 0 && !Float.isNaN(glint)) {
                float k = Math.max(0f, 1f - Math.abs(op.glint - glint) / GLINT_WIDTH) * GLINT_STRENGTH;
                if (k > 0) colour = brighten(colour, k);
            }
            draw(op.sprite, colour, vc, pose, light, overlay);
            if (op.expand) sg.expand(ctx, pose);
        }
        sg.after(GearData.getConstruction(stack), vc, stack, atlas, pose, ctx, light, overlay);
        pose.popPose();
        return true;
    }

    // ------------------------------------------------------------------------------------------ planning

    private static List<Op> plan(Sg sg, ItemStack stack, GearType type, int pull) {
        Function<ResourceLocation, TextureAtlasSprite> atlas = Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS);
        Map<ResourceLocation, GearBandSource.BandSet> index = GearBandSource.index();
        GearConstructionData construction = GearData.getConstruction(stack);
        String typeName = GearHelper.gearTypeName(type);
        String suffix = pull >= 0 ? "_" + pull : "";
        boolean vanillaShapes = ClientConfig.vanillaShapes();
        // broken gear keeps Silent Gear's broken shapes (cracked head), shaded, so it still looks broken
        String vanilla = vanillaShapes && !sg.ranged() && !GearHelper.isBroken(stack) ? vanillaTool(type) : null;

        List<Op> ops = new ArrayList<>();
        // example gear (creative tab, JEI) has no parts: draw the missing ones in example colours, as Silent Gear does
        boolean needsRod = !type.isArmor() && !type.matches(GearTypes.CURIO.get());
        if (!GearData.hasPartOfType(stack, PartTypes.MAIN.get())) {
            if (vanilla != null) {
                GearBandSource.BandSet head = index.get(GearBandSource.vanillaKey(vanilla, true));
                if (head == null) return null;
                addBands(ops, atlas, head, still(EX_HEAD), null, Integer.MAX_VALUE, false);
            } else if (!addExample(ops, atlas, index, sgTexture(typeName, "main_generic_lc" + suffix), EX_HEAD, false)) {
                return null;
            }
        }
        if (needsRod && !GearData.hasPartOfType(stack, PartTypes.ROD.get())) {
            if (vanilla != null) {
                GearBandSource.BandSet handle = index.get(GearBandSource.vanillaKey(vanilla, false));
                if (handle == null) return null;
                addHandle(ops, atlas, handle, still(EX_ROD), null, null);
            } else {
                ResourceLocation rod = sgTexture(typeName, "rod_generic_lc" + suffix);
                if (vanillaShapes && !sg.ranged() && index.containsKey(GearBandSource.stickKey(rod))) rod = GearBandSource.stickKey(rod);
                if (!addExample(ops, atlas, index, rod, EX_ROD, true)) return null;
            }
        }
        if (sg.ranged() && needsRod && !GearData.hasPartOfType(stack, PartTypes.CORD.get())
                && !addExample(ops, atlas, index, sgTexture(typeName, "bowstring_string" + suffix), EX_STRING, true)) return null;
        if (type == GearTypes.ARROW.get() && !GearData.hasPartOfType(stack, PartTypes.FLETCHING.get())
                && !addExample(ops, atlas, index, sgTexture("arrow", "fletching_generic"), EX_STRING, true)) return null;
        if (type.matches(GearTypes.CURIO.get()) && !GearData.hasPartOfType(stack, PartTypes.SETTING.get())
                && !addExample(ops, atlas, index, sgTexture(typeName, "adornment_generic"), EX_GEM, false)) return null;

        PartInstance tip = vanilla != null ? construction.getPartOfType(PartTypes.TIP.get()) : null;
        PartInstance grip = vanilla != null ? construction.getPartOfType(PartTypes.GRIP.get()) : null;
        PartInstance binding = vanilla != null ? construction.getPartOfType(PartTypes.BINDING.get()) : null;
        PartInstance coating = construction.getPartOfType(PartTypes.COATING.get());

        // Silent Gear draws a bow's string last (crossbows need it on top)
        List<PartInstance> parts = new ArrayList<>();
        for (PartInstance p : construction.parts()) {
            if (sg.ranged() && p.getType() == PartTypes.CORD.get()) parts.add(p);
            else parts.addFirst(p);
        }
        if (!sg.ranged()) parts = new ArrayList<>(construction.parts());

        for (PartInstance part : parts) {
            PartType pt = part.getType();
            boolean soft = pt == PartTypes.ROD.get() || pt == PartTypes.GRIP.get() || pt == PartTypes.BINDING.get()
                    || pt == PartTypes.CORD.get() || pt == PartTypes.FLETCHING.get();
            PartInstance colourFrom = pt == PartTypes.MAIN.get() && coating != null ? coating : part;

            if (vanilla != null) {
                if (pt == PartTypes.TIP.get() || pt == PartTypes.GRIP.get() || pt == PartTypes.BINDING.get()) continue;
                if (pt == PartTypes.MAIN.get() || pt == PartTypes.ROD.get()) {
                    boolean head = pt == PartTypes.MAIN.get();
                    GearBandSource.BandSet set = index.get(GearBandSource.vanillaKey(vanilla, head));
                    if (set == null) return null;
                    MaterialPalettes.Sample base = sample(colourFrom, type, pt);
                    if (head) {
                        MaterialPalettes.Sample tipS = tip != null ? sample(tip, type, PartTypes.TIP.get()) : null;
                        addBands(ops, atlas, set, base, tipS, TIP_FROM, false, TopTier.has(part));
                    } else {
                        // lower handle half: the grip; upper: the binding
                        addHandle(ops, atlas, set, base, grip != null ? sample(grip, type, PartTypes.GRIP.get()) : null,
                                binding != null ? sample(binding, type, PartTypes.BINDING.get()) : null);
                    }
                    continue;
                }
            }

            for (ResourceLocation loc : sg.locations(type, part, construction)) {
                String name = loc.getPath().substring(loc.getPath().lastIndexOf('/') + 1);
                if (name.endsWith("highlight")) continue;         // the shading has its own highlights
                if (sg.ranged() && name.endsWith("arrow")) {       // the nocked arrow: Silent Gear draws it uncoloured
                    ops.add(new Op(atlas.apply(loc.withSuffix(suffix)), 0xFFFFFFFF, true));
                    continue;
                }
                ResourceLocation full = loc.withSuffix(suffix);
                GearBandSource.BandSet set = null;
                if (pt == PartTypes.ROD.get() && vanillaShapes && !sg.ranged()) set = index.get(GearBandSource.stickKey(full));
                if (set == null) set = index.get(full);
                if (set == null) {                                   // a texture without bands: Silent Gear's way
                    int colour = pt == PartTypes.MAIN.get() && coating != null
                            ? GearColorUtils.getBlendedColorForPartInGear(stack, PartTypes.COATING.get())
                            : GearColorUtils.getBlendedColorForPartInGear(stack, pt);
                    ops.add(new Op(atlas.apply(full), colour, true));
                    continue;
                }
                addBands(ops, atlas, set, sample(colourFrom, type, pt), null, Integer.MAX_VALUE, soft,
                        pt == PartTypes.MAIN.get() && TopTier.has(part));
            }
        }
        return ops;
    }

    private static ResourceLocation sgTexture(String typeName, String part) {
        return ResourceLocation.fromNamespaceAndPath("silentgear", "item/" + typeName + "/" + part);
    }

    private static boolean addExample(List<Op> ops, Function<ResourceLocation, TextureAtlasSprite> atlas,
                                      Map<ResourceLocation, GearBandSource.BandSet> index, ResourceLocation texture, int[] bases, boolean soft) {
        GearBandSource.BandSet set = index.get(texture);
        if (set == null) return false;
        addBands(ops, atlas, set, still(bases), null, Integer.MAX_VALUE, soft);
        return true;
    }

    private static MaterialPalettes.Sample still(int[] bases) {
        return new MaterialPalettes.Sample(bases, bases, 0f);
    }

    private static String vanillaTool(GearType type) {
        ResourceLocation id = SgRegistries.GEAR_TYPE.getKey(type);
        if (id == null || !id.getNamespace().equals("silentgear")) return null;
        return GearBandSource.VANILLA_TOOLS.contains(id.getPath()) ? id.getPath() : null;
    }

    /** The colours of a part's materials, in order (one material's colours, or several materials one after another). */
    static MaterialPalettes.Sample sample(PartInstance part, GearType type, PartType pt) {
        // a part painted in the paint mixer: shaded in its paint colour
        var paint = net.silentchaos512.gear.block.paintmixer.PaintUtils.getPaintColor(part.getItem());
        if (paint.isPresent()) {
            int c = paint.getAsInt() & 0xFFFFFF;
            int[] one = PAINT.computeIfAbsent(c, k -> new int[]{k});
            return new MaterialPalettes.Sample(one, one, 0f);
        }
        List<MaterialInstance> mats = part.getMaterials();
        if (mats.isEmpty()) {
            int c = part.getColor(type, 0, 0) & 0xFFFFFF;
            return new MaterialPalettes.Sample(new int[]{c}, new int[]{c}, 0f);
        }
        List<MaterialPalettes.Palette> distinct = new ArrayList<>();
        List<ResourceLocation> seen = new ArrayList<>();
        for (MaterialInstance m : mats) {
            if (seen.contains(m.getId())) continue;
            seen.add(m.getId());
            distinct.add(MaterialPalettes.of(m, type, pt));
        }
        if (distinct.size() == 1) return distinct.get(0).sample();
        return Combined.of(distinct);
    }

    private static void addBands(List<Op> ops, Function<ResourceLocation, TextureAtlasSprite> atlas, GearBandSource.BandSet set,
                                 MaterialPalettes.Sample s, MaterialPalettes.Sample alt, int altFrom, boolean soft) {
        addBands(ops, atlas, set, s, alt, altFrom, soft, false);
    }

    private static void addBands(List<Op> ops, Function<ResourceLocation, TextureAtlasSprite> atlas, GearBandSource.BandSet set,
                                 MaterialPalettes.Sample s, MaterialPalettes.Sample alt, int altFrom, boolean soft, boolean glint) {
        int[] now = colours(s.now(), alt != null ? alt.now() : null, set, soft, altFrom);
        int[] next = s.f() > 0 || (alt != null && alt.f() > 0)
                ? colours(s.next(), alt != null ? alt.next() : null, set, soft, altFrom) : now;
        float f = Math.max(s.f(), alt != null ? alt.f() : 0f);
        List<GearBandSource.BandRef> bands = set.bands();
        for (int i = 0; i < bands.size(); i++) {
            int c = f > 0 ? lerp(now[i], next[i], f) : now[i];
            ops.add(new Op(atlas.apply(bands.get(i).sprite()), 0xFF000000 | c, i == bands.size() - 1,
                    glint ? (float) bands.get(i).t() : -1f));
        }
    }

    private static void addHandle(List<Op> ops, Function<ResourceLocation, TextureAtlasSprite> atlas, GearBandSource.BandSet set,
                                  MaterialPalettes.Sample rod, MaterialPalettes.Sample grip, MaterialPalettes.Sample binding) {
        int[] rodC = colours(rod.now(), null, set, true, Integer.MAX_VALUE);
        int[] gripC = grip != null ? colours(grip.now(), null, set, true, Integer.MAX_VALUE) : null;
        int[] bindC = binding != null ? colours(binding.now(), null, set, true, Integer.MAX_VALUE) : null;
        List<GearBandSource.BandRef> bands = set.bands();
        for (int i = 0; i < bands.size(); i++) {
            int seg = bands.get(i).segment();
            int c = seg == 0 && gripC != null ? gripC[i] : seg == 1 && bindC != null ? bindC[i] : rodC[i];
            ops.add(new Op(atlas.apply(bands.get(i).sprite()), 0xFF000000 | c, i == bands.size() - 1));
        }
    }

    /** Each band's colour for these colours (cached per colour set and texture). Bands from altFrom on use alt. */
    static int[] colours(int[] bases, int[] alt, GearBandSource.BandSet set, boolean soft, int altFrom) {
        Key key = new Key(bases, alt, set, soft, altFrom);
        int[] c = COLOURS.get(key);
        if (c != null) return c;
        List<GearBandSource.BandRef> bands = set.bands();
        c = new int[bands.size()];
        int altSegs = Math.max(1, set.segments() - altFrom);
        for (int i = 0; i < c.length; i++) {
            GearBandSource.BandRef b = bands.get(i);
            if (alt != null && b.segment() >= altFrom) {
                double t = (b.segment() - altFrom + 0.5) / altSegs;
                c[i] = GearShading.colourAt(alt, b.q(), t, soft);
            } else {
                c[i] = GearShading.colourAt(bases, b.q(), b.t(), soft);
            }
        }
        if (COLOURS.size() > 20000) COLOURS.clear();
        COLOURS.put(key, c);
        return c;
    }

    /** Where the shimmer's glint is along this item's head now (0 to 1, a little past either end), or NaN between glints. */
    private static float glintAt(ItemStack stack) {
        if (!ClientConfig.shimmerOn()) return Float.NaN;
        // each item its own start, so a full inventory doesn't flash all at once
        long phase = Math.floorMod(net.minecraft.Util.getMillis() + (System.identityHashCode(GearData.getConstruction(stack)) & 0xFFFF) * 37L, PERIOD);
        if (phase >= SWEEP) return Float.NaN;
        return -0.25f + 1.5f * phase / SWEEP;
    }

    /** k of the way toward white, keeping a little of the colour. */
    private static int brighten(int argb, float k) {
        int r = argb >> 16 & 255, g = argb >> 8 & 255, b = argb & 255;
        r += (int) ((250 - r) * k);
        g += (int) ((250 - g) * k);
        b += (int) ((246 - b) * k);
        return argb & 0xFF000000 | Math.max(0, r) << 16 | Math.max(0, g) << 8 | Math.max(0, b);
    }

    private static int lerp(int a, int b, float f) {
        int r = (int) ((a >> 16 & 255) + ((b >> 16 & 255) - (a >> 16 & 255)) * f);
        int g = (int) ((a >> 8 & 255) + ((b >> 8 & 255) - (a >> 8 & 255)) * f);
        int bl = (int) ((a & 255) + ((b & 255) - (a & 255)) * f);
        return r << 16 | g << 8 | bl;
    }

    // ------------------------------------------------------------------------------------------ drawing

    private static void draw(TextureAtlasSprite sprite, int argb, VertexConsumer vc, PoseStack pose, int light, int overlay) {
        List<BakedQuad> quads = QUADS.get(sprite);
        if (quads == null) {
            var unbaked = UnbakedGeometryHelper.createUnbakedItemElements(0, sprite, null);
            quads = UnbakedGeometryHelper.bakeElements(unbaked, material -> sprite, new SimpleModelState(Transformation.identity()));
            if (QUADS.size() > 20000) QUADS.clear();
            QUADS.put(sprite, quads);
        }
        float r = (argb >> 16 & 255) / 255f, g = (argb >> 8 & 255) / 255f, b = (argb & 255) / 255f;
        for (BakedQuad quad : quads) vc.putBulkData(pose.last(), quad, r, g, b, 1.0f, light, overlay);
    }

    // ------------------------------------------------------------------------------------------ several materials

    /** A part made of several materials: their colours one after another along the part (kept per combination). */
    private static final class Combined {
        private static final Map<List<int[]>, int[]> JOINED = new HashMap<>();

        static MaterialPalettes.Sample of(List<MaterialPalettes.Palette> palettes) {
            List<int[]> now = new ArrayList<>(), next = new ArrayList<>();
            float f = 0;
            for (MaterialPalettes.Palette p : palettes) {
                MaterialPalettes.Sample s = p.sample();
                now.add(s.now());
                next.add(s.next());
                f = Math.max(f, s.f());
            }
            return new MaterialPalettes.Sample(join(now), f > 0 ? join(next) : join(now), f);
        }

        private static int[] join(List<int[]> parts) {
            int[] got = JOINED.get(parts);
            if (got != null) return got;
            int n = 0;
            for (int[] p : parts) n += p.length;
            int[] out = new int[n];
            int k = 0;
            for (int[] p : parts) {
                System.arraycopy(p, 0, out, k, p.length);
                k += p.length;
            }
            if (JOINED.size() > 4000) JOINED.clear();
            JOINED.put(List.copyOf(parts), out);
            return out;
        }
    }
}
