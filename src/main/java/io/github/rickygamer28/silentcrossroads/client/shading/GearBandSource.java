package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.serialization.MapCodec;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.renderer.texture.SpriteContents;
import net.minecraft.client.renderer.texture.atlas.SpriteSource;
import net.minecraft.client.renderer.texture.atlas.SpriteSourceType;
import net.minecraft.client.resources.metadata.animation.FrameSize;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.ResourceMetadata;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/**
 * Builds the band sprites Crossroads gear shading draws with, when the block atlas is built: every Silent Gear part
 * texture the gear renderer uses (silentgear:item/&lt;gear type&gt;/main_generic_hc and so on) is cut into bands
 * ({@link GearShading#split}), and each band becomes a white mask sprite that is tinted with its own colour when the
 * gear is drawn. Vanilla's sword, pickaxe, axe, shovel and hoe are read from the game's own textures (whatever resource
 * pack is on) and split into head and handle the same way, for the vanilla-style shapes; Silent Gear's rods also get a
 * stick-style version ({@link GearShading#stickStyle}) for its other tools. A bow's pull-state textures are cut too. Nothing is shipped: the
 * sprites are made from the textures that are loaded. Broken gear's textures (item/&lt;gear type&gt;/broken/...) are cut too. Item-model gear is cut too: Reverie Gear's flat weapons, this
 * mod's drill, Silent Gear's shield, and the Shuriken add-on's blades (in sections out from the centre). The bands are
 * listed in {@link #index()} for the renderer.
 */
public final class GearBandSource implements SpriteSource {
    public static final GearBandSource INSTANCE = new GearBandSource();
    public static final SpriteSourceType TYPE = new SpriteSourceType(MapCodec.unit(INSTANCE));

    /** Silent Gear part textures that get bands, and how many sections along the part each is cut into. */
    private static final Map<String, Integer> PARTS = Map.ofEntries(
            Map.entry("main_generic_hc", GearShading.SEGMENTS), Map.entry("main_generic_lc", GearShading.SEGMENTS),
            Map.entry("rod_generic_hc", 1), Map.entry("rod_generic_lc", 1),
            Map.entry("tip_sharp", 1), Map.entry("tip_smooth", 1), Map.entry("grip_wool", 1),
            Map.entry("binding_generic", 1), Map.entry("fletching_generic", 1), Map.entry("adornment_generic", 1),
            Map.entry("bowstring_string", 1),
            // the sword's guard (Silent Gear's shapes), splotchy heads, the spear's iron tip, the fishing rod's
            // bobber and the turtle helmet's shell: grey layers like the rest
            Map.entry("guard_generic_hc", 1), Map.entry("guard_generic_lc", 1),
            Map.entry("main_splotches", GearShading.SEGMENTS), Map.entry("tip_iron", 1),
            Map.entry("bobber_hc", 1), Map.entry("bobber_lc", 1), Map.entry("turtle", 1));
    /** Vanilla tools drawn with vanilla's shapes, and the Silent Gear gear type each stands for. */
    public static final List<String> VANILLA_TOOLS = List.of("sword", "pickaxe", "axe", "shovel", "hoe");
    /** Sections along a vanilla handle: the lower one takes a grip's colours, the upper one a binding's. */
    public static final int HANDLE_SEGMENTS = 2;
    /** The Silent Gear: Shuriken add-on's namespace. */
    public static final String SHURIKEN = "sg_addon_shuriken";

    /** A band sprite: its shade (0 darkest .. 1 brightest), section and place along the part, and atlas name. */
    /** One band of a part: its shade, section along the part, whether it is on the part's outline, and its sprite. */
    public record BandRef(double q, int segment, double t, ResourceLocation sprite, boolean edge) {}

    /** All the bands of one texture (compared by identity: the renderer caches colours per band set). */
    public static final class BandSet {
        private final int id, segments, width;
        private final List<BandRef> bands;
        private final int[][] pixels;

        BandSet(int id, int segments, int width, List<BandRef> bands, int[][] pixels) {
            this.id = id;
            this.segments = segments;
            this.width = width;
            this.bands = bands;
            this.pixels = pixels;
        }

        /** A small number for this texture, unique until the next resource reload (banded item models encode it). */
        public int id() {
            return id;
        }

        public int segments() {
            return segments;
        }

        public int width() {
            return width;
        }

        /** Each band's pixels (indexes into the texture, row by row). */
        public int[][] pixels() {
            return pixels;
        }

        public List<BandRef> bands() {
            return bands;
        }

        /** Whether band i has a pixel inside the texture rectangle [x0, x1) x [y0, y1). */
        public boolean bandIn(int i, int x0, int y0, int x1, int y1) {
            for (int p : pixels[i]) {
                int x = p % width, y = p / width;
                if (x >= x0 && x < x1 && y >= y0 && y < y1) return true;
            }
            return false;
        }
    }

    private static volatile Map<ResourceLocation, BandSet> index = Map.of();
    private static volatile List<BandSet> byId = List.of();

    /**
     * Bands by the texture they were cut from: Silent Gear's textures by their own sprite name
     * (silentgear:item/sword/main_generic_hc), vanilla-style ones as silentcrossroads:vanilla/&lt;tool&gt;/head or /handle.
     */
    public static Map<ResourceLocation, BandSet> index() {
        return index;
    }

    /** The band set with this {@link BandSet#id()}, or null. */
    public static BandSet byId(int id) {
        List<BandSet> l = byId;
        return id >= 0 && id < l.size() ? l.get(id) : null;
    }

    /** The stick-style version of a Silent Gear rod texture. */
    public static ResourceLocation stickKey(ResourceLocation rod) {
        return SilentCrossroads.id("stick/" + rod.getNamespace() + "/" + rod.getPath());
    }

    public static ResourceLocation vanillaKey(String tool, boolean head) {
        return SilentCrossroads.id("vanilla/" + tool + (head ? "/head" : "/handle"));
    }

    private GearBandSource() {}

    @Override
    public SpriteSourceType type() {
        return TYPE;
    }

    @Override
    public void run(ResourceManager manager, Output output) {
        Map<ResourceLocation, BandSet> made = new java.util.LinkedHashMap<>();
        int sprites = 0;
        // Silent Gear's part textures
        Map<ResourceLocation, Resource> found = manager.listResources("textures/item",
                loc -> loc.getNamespace().equals("silentgear") && loc.getPath().endsWith(".png"));
        // each gear type's whole shape (head and handle, per pull state and broken look), so only the gear's own edge is
        // cut as outline, not where one part meets another
        Map<String, boolean[]> shapes = new HashMap<>();
        for (Map.Entry<ResourceLocation, Resource> e : found.entrySet()) {
            String[] path = SpriteSource.TEXTURE_ID_CONVERTER.fileToId(e.getKey()).getPath().split("/");
            boolean broken = path.length == 4 && path[2].equals("broken");
            if (broken) path = new String[]{path[0], path[1], path[3]};
            if (path.length != 3) continue;
            String part = path[2].replaceFirst("_\\d$", "");
            if (!part.equals("main_generic_lc") && !part.equals("rod_generic_lc")) continue;
            int[][] img = read(e.getValue());
            if (img == null) continue;
            String key = shapeKey(path[1], broken, path[2]);
            boolean[] shape = shapes.get(key);
            if (shape != null && shape.length != img[0].length) continue;     // a different size: left out
            if (shape == null) shapes.put(key, shape = new boolean[img[0].length]);
            for (int i = 0; i < img[0].length; i++) if ((img[0][i] >>> 24) >= 128) shape[i] = true;
        }
        for (Map.Entry<ResourceLocation, Resource> e : found.entrySet()) {
            ResourceLocation id = SpriteSource.TEXTURE_ID_CONVERTER.fileToId(e.getKey());   // silentgear:item/sword/main_generic_hc
            String[] path = id.getPath().split("/");
            // item/<gear type>/<part>, or item/<gear type>/broken/<part> for broken gear
            boolean broken = path.length == 4 && path[2].equals("broken");
            if (broken) path = new String[]{path[0], path[1], path[3]};
            if (path.length != 3) continue;
            String part = path[2].replaceFirst("_\\d$", "");      // a bow's pull states: main_generic_hc_1 ...
            Integer segments = PARTS.get(part);
            if (path[1].equals("part")) {                            // part items' own textures (item/part/rod ...)
                boolean skip = part.contains("highlight") || part.contains("jar") || part.contains("shine")
                        || part.contains("dummy") || part.equals("tip_base");
                segments = skip ? null : 1;
            }
            if (segments == null) continue;
            int[][] img = read(e.getValue());
            if (img == null) continue;
            int w = img[1][0];
            boolean[] shape = path[1].equals("part") ? null : shapes.get(shapeKey(path[1], broken, path[2]));
            if (shape != null && shape.length != img[0].length) shape = null;
            sprites += add(output, made, id, img[0], w, segments, "sg/" + path[1] + "/" + (broken ? "broken_" : "") + path[2],
                    false, shape);
            if (part.startsWith("rod_generic") && !broken) {                    // the stick-style handle (with vanilla shapes on)
                sprites += add(output, made, stickKey(id), GearShading.stickStyle(img[0], w), w, 1, "stick/" + path[1] + "/" + path[2]);
            }
        }
        // item-model gear (banded by BandedItemModels): Reverie Gear's weapons and armor icons, Silent Gear's shield
        Map<ResourceLocation, Resource> reverie = manager.listResources("textures/item",
                loc -> loc.getNamespace().equals("reveriegear") && loc.getPath().endsWith(".png"));
        for (Map.Entry<ResourceLocation, Resource> e : reverie.entrySet()) {
            ResourceLocation id = SpriteSource.TEXTURE_ID_CONVERTER.fileToId(e.getKey());
            String[] path = id.getPath().split("/");
            if (path.length != 3 || path[2].startsWith("_") || path[2].startsWith("glow")) continue;
            String name = path[2].replace("_gui", "");
            boolean handle = name.startsWith("rod") || name.startsWith("grip") || name.startsWith("string") || name.startsWith("cord");
            int[][] img = read(e.getValue());
            if (img == null) continue;
            sprites += add(output, made, id, img[0], img[1][0], handle ? 1 : GearShading.SEGMENTS, "rg/" + path[1] + "/" + path[2]);
        }
        for (String part : List.of("body", "body_dark", "bit", "bit_tip", "rubber", "grip")) {       // this mod's drill
            int[][] img = read(manager, SilentCrossroads.MOD_ID, "item/drill/" + part);
            if (img != null) sprites += add(output, made, SilentCrossroads.id("item/drill/" + part), img[0], img[1][0], 1, "drill/" + part);
        }
        for (int blade = 1; blade <= 4; blade++) {                   // the Shuriken add-on's four blades
            String path = "item/shuriken/shuriken_blade_" + blade;
            int[][] img = read(manager, SHURIKEN, path);
            if (img != null) {
                sprites += add(output, made, ResourceLocation.fromNamespaceAndPath(SHURIKEN, path), img[0], img[1][0],
                        GearShading.SEGMENTS, "shuriken/blade_" + blade, true);
            }
        }
        int[][] shield = read(manager, "silentgear", "item/shield_base");
        if (shield != null) {
            sprites += add(output, made, ResourceLocation.fromNamespaceAndPath("silentgear", "item/shield_base"), shield[0], shield[1][0], 1, "sg/shield_base");
        }
        // vanilla tools, for the vanilla-style shapes
        for (String tool : VANILLA_TOOLS) {
            int[][] iron = read(manager, "minecraft", "item/iron_" + tool);
            int[][] gold = read(manager, "minecraft", "item/golden_" + tool);
            int[][] diamond = read(manager, "minecraft", "item/diamond_" + tool);
            if (iron == null || gold == null || diamond == null) continue;
            int w = iron[1][0];
            if (gold[1][0] != w || diamond[1][0] != w) continue;
            int[][] parts = GearShading.vanillaParts(iron[0], gold[0], diamond[0]);
            if (parts == null) continue;
            boolean[] whole = new boolean[iron[0].length];                  // the whole tool: the head's edge is its own
            for (int i = 0; i < whole.length; i++) whole[i] = (iron[0][i] >>> 24) >= 128;
            sprites += add(output, made, vanillaKey(tool, true), parts[0], w, GearShading.SEGMENTS, "vanilla/" + tool + "/head",
                    false, whole);
            sprites += add(output, made, vanillaKey(tool, false), parts[1], w, HANDLE_SEGMENTS, "vanilla/" + tool + "/handle");
        }
        index = Map.copyOf(made);
        List<BandSet> ids = new ArrayList<>(made.values());
        ids.sort((a, b) -> Integer.compare(a.id(), b.id()));
        byId = List.copyOf(ids);
        SilentCrossroads.LOGGER.info("Silent Crossroads: gear shading cut {} textures into {} band sprites", made.size(), sprites);
    }

    private static int add(Output output, Map<ResourceLocation, BandSet> made, ResourceLocation key, int[] argb, int w,
                           int segments, String name) {
        return add(output, made, key, argb, w, segments, name, false);
    }

    private static int add(Output output, Map<ResourceLocation, BandSet> made, ResourceLocation key, int[] argb, int w,
                           int segments, String name, boolean radial) {
        return add(output, made, key, argb, w, segments, name, radial, null);
    }

    /** A gear type's shape key: its folder, broken or not, and the pull state (a bow's _1, _2, _3). */
    private static String shapeKey(String type, boolean broken, String texture) {
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("_(\\d)$").matcher(texture);
        return type + (broken ? "/broken" : "") + (m.find() ? "_" + m.group(1) : "");
    }

    private static int add(Output output, Map<ResourceLocation, BandSet> made, ResourceLocation key, int[] argb, int w,
                           int segments, String name, boolean radial, boolean[] shape) {
        List<GearShading.Band> bands = GearShading.split(argb, w, w, segments, radial, shape);
        if (bands.isEmpty()) return 0;
        List<BandRef> refs = new ArrayList<>();
        int[][] pixels = new int[bands.size()][];
        for (int i = 0; i < bands.size(); i++) {
            GearShading.Band band = bands.get(i);
            ResourceLocation sprite = SilentCrossroads.id("gearband/" + name + "/" + band.level() + "_" + band.segment()
                    + (band.edge() ? "_e" : ""));
            int[] px = band.pixels();
            pixels[i] = px;
            output.add(sprite, loader -> {
                NativeImage image = new NativeImage(w, w, true);      // zeroed: transparent
                for (int p : px) image.setPixelRGBA(p % w, p / w, 0xFFFFFFFF);
                return new SpriteContents(sprite, new FrameSize(w, w), image, ResourceMetadata.EMPTY);
            });
            refs.add(new BandRef(band.q(), band.segment(), band.t(segments), sprite, band.edge()));
        }
        made.put(key, new BandSet(made.size(), segments, w, List.copyOf(refs), pixels));
        return refs.size();
    }

    private static int[][] read(ResourceManager manager, String ns, String path) {
        ResourceLocation file = SpriteSource.TEXTURE_ID_CONVERTER.idToFile(ResourceLocation.fromNamespaceAndPath(ns, path));
        Optional<Resource> res = manager.getResource(file);
        return res.map(GearBandSource::read).orElse(null);
    }

    /** The texture's first frame as ARGB, and its size: {pixels, {width}}; null if it can't be read. */
    private static int[][] read(Resource res) {
        try (InputStream in = res.open(); NativeImage image = NativeImage.read(in)) {
            int w = image.getWidth();
            if (w <= 0 || image.getHeight() < w || w > 256) return null;
            int[] px = new int[w * w];
            for (int y = 0; y < w; y++) {
                for (int x = 0; x < w; x++) px[y * w + x] = fromAbgr(image.getPixelRGBA(x, y));
            }
            return new int[][]{px, {w}};
        } catch (Exception e) {
            return null;
        }
    }

    static int fromAbgr(int abgr) {
        return (abgr & 0xFF00FF00) | (abgr & 0xFF) << 16 | (abgr >> 16 & 0xFF);
    }

    /** Silent Gear part textures whose bands this source makes (for the renderer: which layers it can draw). */
    public static Set<String> partNames() {
        return PARTS.keySet();
    }
}
