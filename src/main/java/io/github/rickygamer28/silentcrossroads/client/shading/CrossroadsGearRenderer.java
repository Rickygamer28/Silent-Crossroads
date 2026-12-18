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
import net.silentchaos512.gear.client.util.GearColorUtils;
import net.silentchaos512.gear.core.component.GearConstructionData;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.GearTypes;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Draws Silent Gear gear with Crossroads gear shading, in place of Silent Gear's own GearItemRenderer drawing (tools,
 * armor icons, curios; called from GearItemRendererMixin). Each part layer Silent Gear would draw as one grey texture
 * tinted with one colour is drawn instead as its bands ({@link GearBandSource}), each tinted with the colour from
 * {@link GearShading} for that band's shade and place along the part, from the colours of the part's materials
 * ({@link MaterialPalettes}). A sword, pickaxe, axe, shovel or hoe takes vanilla's shape (when the option is on): its
 * main part is vanilla's head, its rod vanilla's handle; a tip colours the far end of the head, a grip the lower half of
 * the handle and a binding the upper half. Anything it can't draw is left to Silent Gear: everything is worked out
 * before anything is drawn, so a failure falls back cleanly.
 */
public final class CrossroadsGearRenderer {
    private CrossroadsGearRenderer() {}

    /** Head sections from this one up take the tip's colours (on vanilla-style tools with a tip). */
    private static final int TIP_FROM = GearShading.SEGMENTS - 2;
    private static final Map<TextureAtlasSprite, List<BakedQuad>> QUADS = new HashMap<>();
    private static final Map<Key, int[]> COLOURS = new HashMap<>();
    private static boolean failed;

    private record Key(int[] bases, int[] alt, Object bands, boolean soft, int altFrom) {}

    /** One sprite to draw with one colour; expand: grow the pose a hair after it, as Silent Gear does per layer. */
    private record Op(TextureAtlasSprite sprite, int colour, boolean expand) {}

    public static void clear() {
        QUADS.clear();
        COLOURS.clear();
        failed = false;
    }

    /** Draws the gear and returns true, or returns false (nothing drawn) to leave it to Silent Gear. */
    public static boolean render(GearItemRenderer sg, ItemStack stack, ItemDisplayContext ctx, PoseStack pose,
                                 MultiBufferSource buffer, int light, int overlay) {
        if (failed || !ClientConfig.shadingOn() || GearBandSource.index().isEmpty()) return false;
        if (!(stack.getItem() instanceof GearItem item)) return false;
        List<Op> ops;
        try {
            ops = plan(sg, stack, item.getGearType());
        } catch (Throwable t) {
            failed = true;
            SilentCrossroads.LOGGER.error("Silent Crossroads: gear shading failed, falling back to Silent Gear's drawing until the next resource reload", t);
            return false;
        }
        if (ops == null) return false;
        pose.pushPose();
        VertexConsumer vc = buffer.getBuffer(RenderType.cutout());
        for (Op op : ops) {
            draw(op.sprite, op.colour, vc, pose, light, overlay);
            if (op.expand) sg.expandIfNotGui(ctx, pose);
        }
        if (item.getGearType().matches(GearTypes.FISHING_ROD.get())) {
            sg.rodLineRendering(GearData.getConstruction(stack), vc, stack, Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS),
                    pose, ctx, light, overlay);
        }
        pose.popPose();
        return true;
    }

    // ------------------------------------------------------------------------------------------ planning

    private static List<Op> plan(GearItemRenderer sg, ItemStack stack, GearType type) {
        Function<ResourceLocation, TextureAtlasSprite> atlas = Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS);
        Map<ResourceLocation, GearBandSource.BandSet> index = GearBandSource.index();
        GearConstructionData construction = GearData.getConstruction(stack);
        // example gear (JEI, creative tab) has no main part or rod: Silent Gear draws plain ones; so do we
        if (!GearData.hasPartOfType(stack, PartTypes.MAIN.get())) return null;
        if (!type.isArmor() && !type.matches(GearTypes.CURIO.get()) && !GearData.hasPartOfType(stack, PartTypes.ROD.get())) return null;
        if (type == GearTypes.ARROW.get() && !GearData.hasPartOfType(stack, PartTypes.FLETCHING.get())) return null;
        if (type.matches(GearTypes.CURIO.get()) && !GearData.hasPartOfType(stack, PartTypes.SETTING.get())) return null;

        String vanilla = ClientConfig.vanillaShapes() ? vanillaTool(type) : null;
        PartInstance tip = vanilla != null ? construction.getPartOfType(PartTypes.TIP.get()) : null;
        PartInstance grip = vanilla != null ? construction.getPartOfType(PartTypes.GRIP.get()) : null;
        PartInstance binding = vanilla != null ? construction.getPartOfType(PartTypes.BINDING.get()) : null;
        PartInstance coating = construction.getPartOfType(PartTypes.COATING.get());

        List<Op> ops = new ArrayList<>();
        for (PartInstance part : construction.parts()) {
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
                        addBands(ops, atlas, set, base, tipS, TIP_FROM, false);
                    } else {
                        // lower handle half: the grip; upper: the binding
                        addHandle(ops, atlas, set, base, grip != null ? sample(grip, type, PartTypes.GRIP.get()) : null,
                                binding != null ? sample(binding, type, PartTypes.BINDING.get()) : null);
                    }
                    continue;
                }
            }

            for (ResourceLocation loc : sg.getPartTextureLocations(type, part, construction)) {
                String name = loc.getPath().substring(loc.getPath().lastIndexOf('/') + 1);
                if (name.endsWith("highlight")) continue;         // the shading has its own highlights
                GearBandSource.BandSet set = index.get(loc);
                if (set == null) {                                   // a texture without bands: Silent Gear's way
                    int colour = pt == PartTypes.MAIN.get() && coating != null
                            ? GearColorUtils.getBlendedColorForPartInGear(stack, PartTypes.COATING.get())
                            : GearColorUtils.getBlendedColorForPartInGear(stack, pt);
                    ops.add(new Op(atlas.apply(loc), colour, true));
                    continue;
                }
                addBands(ops, atlas, set, sample(colourFrom, type, pt), null, Integer.MAX_VALUE, soft);
            }
        }
        return ops;
    }

    private static String vanillaTool(GearType type) {
        ResourceLocation id = SgRegistries.GEAR_TYPE.getKey(type);
        if (id == null || !id.getNamespace().equals("silentgear")) return null;
        return GearBandSource.VANILLA_TOOLS.contains(id.getPath()) ? id.getPath() : null;
    }

    /** The colours of a part's materials, in order (one material's colours, or several materials one after another). */
    private static MaterialPalettes.Sample sample(PartInstance part, GearType type, PartType pt) {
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

    private static void addBands(List<Op> ops, Function<ResourceLocation, TextureAtlasSprite> atlas, GearBandSource.BandSet set, MaterialPalettes.Sample s,
                                 MaterialPalettes.Sample alt, int altFrom, boolean soft) {
        int[] now = colours(s.now(), alt != null ? alt.now() : null, set, soft, altFrom);
        int[] next = s.f() > 0 || (alt != null && alt.f() > 0)
                ? colours(s.next(), alt != null ? alt.next() : null, set, soft, altFrom) : now;
        float f = Math.max(s.f(), alt != null ? alt.f() : 0f);
        List<GearBandSource.BandRef> bands = set.bands();
        for (int i = 0; i < bands.size(); i++) {
            int c = f > 0 ? lerp(now[i], next[i], f) : now[i];
            ops.add(new Op(atlas.apply(bands.get(i).sprite()), 0xFF000000 | c, i == bands.size() - 1));
        }
    }

    private static void addHandle(List<Op> ops, Function<ResourceLocation, TextureAtlasSprite> atlas, GearBandSource.BandSet set, MaterialPalettes.Sample rod,
                                  MaterialPalettes.Sample grip, MaterialPalettes.Sample binding) {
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
    private static int[] colours(int[] bases, int[] alt, GearBandSource.BandSet set, boolean soft, int altFrom) {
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
