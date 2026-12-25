package io.github.rickygamer28.silentcrossroads.client.shading;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The colour maths behind Crossroads gear shading, with no Minecraft classes in it (so it can be tested on its own).
 * <ul>
 * <li>{@link #shade}: a material colour at a shade from deepest shadow (0) to brightest highlight (1), worked out in
 * OKLab: shadows darker and hue-shifted (warm colours towards amber, cool ones towards violet), highlights lighter,
 * softer and a touch warmer.</li>
 * <li>{@link #pickBases}: the main colours of a material's item texture, section by section along it, so an item with
 * several colours (Infinity's rainbow, a two-tone ingot) keeps them in the order they sit on it; {@link #pickOutline}:
 * its rim colour, when it has one of its own.</li>
 * <li>{@link #split}: a grey part texture cut into bands by shade level and by place along the part; each band is drawn
 * as a white mask tinted with its own colour.</li>
 * </ul>
 * Colours are 0xRRGGBB ints; textures are ARGB int arrays, row by row.
 */
public final class GearShading {
    private GearShading() {}

    /** Sections along a part that can each get their own colour (for items and alloys with several). */
    public static final int SEGMENTS = 6;

    // ------------------------------------------------------------------------------------------ OKLab

    private static double s2l(int c) {
        double v = c / 255.0;
        return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    }

    private static int l2s(double c) {
        c = Math.max(0, Math.min(1, c));
        c = c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055;
        return (int) Math.round(c * 255);
    }

    public static double[] toLab(int rgb) {
        double r = s2l(rgb >> 16 & 255), g = s2l(rgb >> 8 & 255), b = s2l(rgb & 255);
        double l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
        double m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
        double s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
        return new double[]{
                0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s};
    }

    public static int fromLab(double L, double a, double b) {
        double l = Math.pow(L + 0.3963377774 * a + 0.2158037573 * b, 3);
        double m = Math.pow(L - 0.1055613458 * a - 0.0638541728 * b, 3);
        double s = Math.pow(L - 0.0894841775 * a - 1.2914855480 * b, 3);
        int r = l2s(4.0767416621 * l - 3.3077118913 * m + 0.2309699292 * s);
        int g = l2s(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s);
        int bb = l2s(-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s);
        return r << 16 | g << 8 | bb;
    }

    private static double toward(double h, double target, double amount) {
        double d = ((target - h + 540) % 360) - 180;
        return h + d * amount;
    }

    // ------------------------------------------------------------------------------------------ the shade ramp

    /**
     * The colour at shade q (0 = deepest shadow, 1 = brightest highlight); the colour itself sits at q = 0.6 (0.78
     * for dark colours, so most of a dark part stays near its own colour). soft: a narrower ramp with less hue shift,
     * for handles.
     */
    public static int shade(int rgb, double q, boolean soft) {
        double[] lab = toLab(rgb);
        double L0 = lab[0], c0 = Math.hypot(lab[1], lab[2]);
        double h0 = (Math.toDegrees(Math.atan2(lab[2], lab[1])) + 360) % 360;
        boolean neutral = c0 < 0.012;
        if (neutral) {          // greys and whites get a faint cool cast so their shadows aren't flat
            c0 = 0.010;
            h0 = 260.0;
        }
        boolean warm = h0 >= 25 && h0 < 160;
        double mid = L0 > 0.68 ? 0.6 : 0.78;
        double span = soft ? 0.6 : 1.0;
        double L, c, h;
        if (q < mid) {
            double t = (mid - q) / mid * span;
            L = L0 + (Math.max(0.12, L0 * 0.32) - L0) * t;
            c = neutral ? c0 * (1 + 1.2 * t) : c0 * (1 + 0.20 * t);
            h = toward(h0, warm ? 40 : 290, (warm ? 0.30 : 0.18) * t * (soft ? 0.5 : 1));
            if (warm && h0 > 85) c *= 1 - 0.1 * t;      // yellows: golden-brown shadows, not olive
        } else {
            double t = (q - mid) / (1 - mid) * span;
            double top = Math.min(0.97, L0 + (1 - L0) * (L0 > 0.7 ? 0.75 : 0.5));
            L = L0 + (top - L0) * t;
            c = c0 * (1 - 0.5 * t);
            h = toward(h0, 95, 0.12 * t);
        }
        L = Math.max(0, Math.min(1, L));
        c = Math.max(0, c);
        double hr = Math.toRadians(h);
        return fromLab(L, c * Math.cos(hr), c * Math.sin(hr));
    }

    public static int mixLab(int x, int y, double f) {
        double[] a = toLab(x), b = toLab(y);
        return fromLab(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f);
    }

    /** How strong the shading is (the shading_strength option): 0 flat, 1 normal, 2 deeper. */
    private static volatile double strength = 1.0;

    public static void setStrength(double s) {
        strength = Math.max(0, Math.min(2, s));
    }

    /** The colour of a pixel at shade q and place t (0 = handle end, 1 = far end) on a part with these colours. */
    public static int colourAt(int[] bases, double q, double t, boolean soft) {
        q = Math.max(0, Math.min(1, 0.62 + (q - 0.62) * strength));
        if (bases.length == 1) return shade(bases[0], q, soft);
        double s = Math.max(0, Math.min(1, t)) * (bases.length - 1);
        int i = Math.min((int) s, bases.length - 2);
        double f = s - i;
        f = f * f * (3 - 2 * f);
        return mixLab(shade(bases[i], q, soft), shade(bases[i + 1], q, soft), f);
    }

    // ------------------------------------------------------------------------------------------ picking colours

    /** How much more a pixel's colourfulness counts than its area when a section of an item picks its colour. */
    private static final double COLOURFUL_WEIGHT = 10.0;

    /**
     * The main colours of one frame of an item texture. The item is cut into 12 sections along it (left to right
     * along the bar, as an ingot lies); in each, its brighter pixels are grouped by hue and the group with the most
     * weight wins, a pixel weighing 1 plus 10 times its colourfulness: a big patch of the material's own colour beats
     * a few bright specks, and a real colourful patch still beats grey. The item's outline is left out (it goes to
     * {@link #pickOutline}). Neighbouring sections with near the same colour merge; very dark colours are lifted a
     * little so the shading stays readable.
     */
    public static int[] pickBases(int[] argb, int w, int h) {
        return pickBases(argb, w, h, COLOURFUL_WEIGHT);
    }

    /** As {@link #pickBases(int[], int, int)} with another weight for colourfulness (2: the biggest group wins). */
    public static int[] pickBases(int[] argb, int w, int h, double colourful) {
        argb = solidified(argb);
        boolean[] inner = innerPixels(argb, w, h);
        int opaque = 0, kept = 0;
        for (int i = 0; i < argb.length; i++) {
            if ((argb[i] >>> 24) > 200) {
                opaque++;
                if (inner[i]) kept++;
            }
        }
        boolean useInner = kept >= opaque * 0.3;
        List<double[]> labs = new ArrayList<>();
        List<Double> axis = new ArrayList<>();
        double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int i = y * w + x;
                if ((argb[i] >>> 24) <= 200 || (useInner && !inner[i])) continue;
                labs.add(toLab(argb[i] & 0xFFFFFF));
                double v = x - 0.35 * y;
                axis.add(v);
                lo = Math.min(lo, v);
                hi = Math.max(hi, v);
            }
        }
        if (labs.isEmpty()) return new int[0];
        double[] along = new double[labs.size()];
        for (int i = 0; i < along.length; i++) along[i] = hi > lo ? (axis.get(i) - lo) / (hi - lo) : 0.5;
        double[] Ls = labs.stream().mapToDouble(l -> l[0]).sorted().toArray();
        double loL = Ls[(int) (Ls.length * 0.45)], hiL = Ls[Math.max(0, (int) (Ls.length * 0.97) - 1)];
        int slices = 12;
        List<double[]> bases = new ArrayList<>();
        for (int k = 0; k < slices; k++) {
            List<double[]> sel = new ArrayList<>(), all = new ArrayList<>();
            for (int i = 0; i < labs.size(); i++) {
                if (along[i] < (double) k / slices || along[i] > (double) (k + 1) / slices + 1e-9) continue;
                all.add(labs.get(i));
                if (labs.get(i)[0] >= loL && labs.get(i)[0] <= hiL) sel.add(labs.get(i));
            }
            if (sel.isEmpty()) sel = all;
            if (sel.isEmpty()) continue;
            Map<Integer, List<double[]>> bins = new HashMap<>();
            for (double[] l : sel) bins.computeIfAbsent(hueBin(l, 0.04), kk -> new ArrayList<>()).add(l);
            List<double[]> best = null;
            double bestW = -1;
            for (List<double[]> v : bins.values()) {
                double wsum = 0;
                for (double[] l : v) wsum += 1 + colourful * Math.hypot(l[1], l[2]);
                if (wsum > bestW) {
                    bestW = wsum;
                    best = v;
                }
            }
            double[] m = mean(best);
            bases.add(new double[]{Math.max(m[0], 0.45), m[1], m[2]});
        }
        if (bases.isEmpty()) return new int[0];
        double maxd = 0;
        for (double[] p : bases) for (double[] q : bases) maxd = Math.max(maxd, dist(p, q));
        List<double[]> out = new ArrayList<>();
        if (maxd < 0.05) {
            out.add(mean(bases));
        } else {
            out.add(bases.get(0));
            for (double[] b : bases.subList(1, bases.size())) if (dist(b, out.get(out.size() - 1)) >= 0.03) out.add(b);
        }
        int[] res = new int[out.size()];
        for (int i = 0; i < res.length; i++) res[i] = fromLab(out.get(i)[0], out.get(i)[1], out.get(i)[2]);
        return res;
    }

    /**
     * The item's own outline colour, for the gear's outline, or -1: the most common colour of its rim when that rim
     * has a hue of its own (Overcharged gold's teal edge), not just a darker shade of the body, and isn't a glow round
     * a darker body (an orb's halo would draw an empty frame). The exact pixel colour, as the item shows it.
     */
    public static int pickOutline(int[] argb, int w, int h) {
        argb = solidified(argb);
        boolean[] inner = innerPixels(argb, w, h);
        List<double[]> body = new ArrayList<>(), rim = new ArrayList<>();
        List<Integer> rimRgb = new ArrayList<>();
        for (int i = 0; i < argb.length; i++) {
            if ((argb[i] >>> 24) <= 200) continue;
            double[] l = toLab(argb[i] & 0xFFFFFF);
            if (inner[i]) {
                body.add(l);
            } else {
                rim.add(l);
                rimRgb.add(argb[i] & 0xFFFFFF);
            }
        }
        if (body.size() < 4 || rim.isEmpty()) return -1;
        // the body: its biggest colour group (by hue and lightness)
        Map<Integer, List<double[]>> groups = new HashMap<>();
        for (double[] l : body) {
            int key = Math.hypot(l[1], l[2]) < 0.04 ? 1000 + (int) (l[0] * 4) : hueBin(l, 0) * 10 + (int) (l[0] * 3);
            groups.computeIfAbsent(key, k -> new ArrayList<>()).add(l);
        }
        double[] b = mean(groups.values().stream().max((x, y) -> Integer.compare(x.size(), y.size())).orElseThrow());
        Map<Integer, List<double[]>> rims = new HashMap<>();
        for (double[] l : rim) rims.computeIfAbsent(hueBin(l, 0.05), k -> new ArrayList<>()).add(l);
        double[] m = mean(rims.values().stream().max((x, y) -> Integer.compare(x.size(), y.size())).orElseThrow());
        if (Math.hypot(m[1] - b[1], m[2] - b[2]) < 0.06 || m[0] < 0.25 || m[0] > b[0] + 0.2) return -1;
        Map<Integer, Integer> count = new HashMap<>();
        for (int i = 0; i < rim.size(); i++) if (dist(rim.get(i), m) < 0.12) count.merge(rimRgb.get(i), 1, Integer::sum);
        return count.entrySet().stream().max(Map.Entry.comparingByValue()).map(Map.Entry::getKey).orElse(-1);
    }

    /**
     * A see-through item (glass, aerogel, a ghostly crystal) has almost no fully solid pixels: its faint ones count as
     * solid then, so its colours can still be read. Other items come back unchanged.
     */
    private static int[] solidified(int[] argb) {
        int solid = 0, faint = 0;
        for (int p : argb) {
            int a = p >>> 24;
            if (a > 200) solid++;
            else if (a > 40) faint++;
        }
        if (solid >= 6 || faint < 6) return argb;
        int[] out = argb.clone();
        for (int i = 0; i < out.length; i++) if ((out[i] >>> 24) > 40) out[i] |= 0xFF000000;
        return out;
    }

    /** Opaque pixels with an opaque pixel on all four sides (not the outline). */
    private static boolean[] innerPixels(int[] argb, int w, int h) {
        boolean[] out = new boolean[argb.length];
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int i = y * w + x;
                if ((argb[i] >>> 24) <= 200) continue;
                out[i] = solid(argb, w, h, x - 1, y) && solid(argb, w, h, x + 1, y)
                        && solid(argb, w, h, x, y - 1) && solid(argb, w, h, x, y + 1);
            }
        }
        return out;
    }

    private static boolean solid(int[] argb, int w, int h, int x, int y) {
        return x >= 0 && y >= 0 && x < w && y < h && (argb[y * w + x] >>> 24) > 200;
    }

    /** A colour's hue in 30-degree steps, or -1 for greys (chroma under greyBelow). */
    private static int hueBin(double[] l, double greyBelow) {
        if (Math.hypot(l[1], l[2]) < greyBelow) return -1;
        return (int) (((Math.toDegrees(Math.atan2(l[2], l[1])) + 360) % 360) / 30);
    }

    private static double[] mean(List<double[]> labs) {
        double L = 0, A = 0, B = 0;
        for (double[] l : labs) {
            L += l[0];
            A += l[1];
            B += l[2];
        }
        int n = Math.max(1, labs.size());
        return new double[]{L / n, A / n, B / n};
    }

    /**
     * The picker before 0.38 ("colourful" in the shading overrides): the most colourful group of each section wins
     * however small. The main colours of one frame of an item texture: the item is cut into 8 sections along it (left to right along
     * the bar, as an ingot lies), and each section gives the average of its dominant colour group among its brighter
     * pixels. Sections all close to each other merge into one colour; neighbouring repeats are dropped. Very dark
     * colours are lifted so the shading stays readable.
     */
    public static int[] pickBasesColourful(int[] argb, int w, int h) {
        List<double[]> labs = new ArrayList<>();
        List<Double> along = new ArrayList<>();
        double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
        List<Double> axis = new ArrayList<>();
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = argb[y * w + x];
                if ((p >>> 24) <= 200) continue;
                labs.add(toLab(p & 0xFFFFFF));
                double v = x - 0.35 * y;
                axis.add(v);
                lo = Math.min(lo, v);
                hi = Math.max(hi, v);
            }
        }
        if (labs.isEmpty()) return new int[0];
        for (double v : axis) along.add(hi > lo ? (v - lo) / (hi - lo) : 0.5);
        double[] Ls = labs.stream().mapToDouble(l -> l[0]).sorted().toArray();
        double loL = Ls[(int) (Ls.length * 0.45)], hiL = Ls[Math.max(0, (int) (Ls.length * 0.97) - 1)];
        int slices = 8;
        List<double[]> bases = new ArrayList<>();
        for (int k = 0; k < slices; k++) {
            List<double[]> sel = new ArrayList<>(), all = new ArrayList<>();
            for (int i = 0; i < labs.size(); i++) {
                double t = along.get(i);
                if (t < (double) k / slices || t > (double) (k + 1) / slices + 1e-9) continue;
                all.add(labs.get(i));
                if (labs.get(i)[0] >= loL && labs.get(i)[0] <= hiL) sel.add(labs.get(i));
            }
            if (sel.isEmpty()) sel = all;
            if (sel.isEmpty()) sel = List.of(labs.get(0));
            Map<Integer, List<double[]>> bins = new HashMap<>();
            for (double[] l : sel) {
                double ch = Math.hypot(l[1], l[2]);
                int key = ch < 0.04 ? -1 : (int) (((Math.toDegrees(Math.atan2(l[2], l[1])) + 360) % 360) / 30);
                bins.computeIfAbsent(key, kk -> new ArrayList<>()).add(l);
            }
            List<double[]> best = null;
            double bestW = -1;
            for (List<double[]> v : bins.values()) {
                double wsum = 0;
                for (double[] l : v) wsum += 0.02 + Math.hypot(l[1], l[2]);
                if (wsum > bestW) {
                    bestW = wsum;
                    best = v;
                }
            }
            double L = 0, A = 0, B = 0;
            for (double[] l : best) {
                L += l[0];
                A += l[1];
                B += l[2];
            }
            bases.add(new double[]{Math.max(L / best.size(), 0.55), A / best.size(), B / best.size()});
        }
        double merge = 0.07, maxd = 0;
        for (double[] p : bases) for (double[] q : bases) maxd = Math.max(maxd, dist(p, q));
        List<double[]> out = new ArrayList<>();
        if (maxd < merge) {
            double L = 0, A = 0, B = 0;
            for (double[] b : bases) {
                L += b[0];
                A += b[1];
                B += b[2];
            }
            out.add(new double[]{L / bases.size(), A / bases.size(), B / bases.size()});
        } else {
            out.add(bases.get(0));
            for (double[] b : bases.subList(1, bases.size())) if (dist(b, out.get(out.size() - 1)) >= merge * 0.6) out.add(b);
        }
        int[] res = new int[out.size()];
        for (int i = 0; i < res.length; i++) res[i] = fromLab(out.get(i)[0], out.get(i)[1], out.get(i)[2]);
        return res;
    }

    private static double dist(double[] p, double[] q) {
        return Math.sqrt((p[0] - q[0]) * (p[0] - q[0]) + (p[1] - q[1]) * (p[1] - q[1]) + (p[2] - q[2]) * (p[2] - q[2]));
    }

    /** Chroma of a colour in OKLab (0 for greys). */
    public static double chroma(int rgb) {
        double[] l = toLab(rgb);
        return Math.hypot(l[1], l[2]);
    }

    // ------------------------------------------------------------------------------------------ bands

    /**
     * A shade from a level's rank, only as deep as the texture's contrast: full depth gives the rank itself, less
     * depth keeps the shades closer to the material's own colour (which sits at 0.62 on the ramp).
     */
    public static double centred(double rank, double depth) {
        return 0.62 + (rank - 0.62) * depth;
    }

    /** One band of a part texture: its shade level (0..levels-1), its section along the part, and its pixels. */
    public record Band(int level, int levels, int segment, int[] pixels, double depth, boolean edge) {
        /**
         * The band's shade, 0 = darkest .. 1 = brightest: its level's rank, with the shading only as deep as the
         * texture's own contrast (a nearly flat texture, such as a binding's light greys, gets gentle shading around
         * the material's own colour).
         */
        public double q() {
            double rank = levels > 1 ? (double) level / (levels - 1) : 0.7;
            return centred(rank, depth);
        }

        /** The middle of the band's section along the part, 0..1. */
        public double t(int segments) {
            return segments > 1 ? (segment + 0.5) / segments : 0.5;
        }
    }

    /**
     * Cuts a grey texture (opaque pixels; their brightness is the shade) into bands: one per distinct brightness level
     * and section along the part (x - y, handle end to far end). Pixels are indices into the texture (y * w + x).
     */
    public static List<Band> split(int[] argb, int w, int h, int segments) {
        return split(argb, w, h, segments, false);
    }

    /**
     * As {@link #split(int[], int, int, int)}; radial: the sections run out from the texture's centre instead of
     * along the diagonal (a shuriken's blades point every way).
     */
    public static List<Band> split(int[] argb, int w, int h, int segments, boolean radial) {
        return split(argb, w, h, segments, radial, null);
    }

    /**
     * As {@link #split(int[], int, int, int, boolean)}; around: the gear's whole shape (its head and handle together,
     * true where opaque), or null. With it, only a pixel at the edge of the whole gear counts as outline, so a head's
     * pixels against its handle (and a binding's on top of the head) stay body colours, as on a real item.
     */
    public static List<Band> split(int[] argb, int w, int h, int segments, boolean radial, boolean[] around) {
        java.util.function.IntToDoubleFunction along = radial
                ? i -> Math.hypot((i % w) + 0.5 - w / 2.0, (i / w) + 0.5 - h / 2.0)
                : i -> (i % w) - (i / w);
        Map<Integer, Integer> levelOf = new HashMap<>();
        List<Integer> lv = new ArrayList<>();
        double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
        for (int i = 0; i < argb.length; i++) {
            if ((argb[i] >>> 24) < 128) continue;
            int lum = luminance(argb[i]);
            if (!levelOf.containsKey(lum)) {
                levelOf.put(lum, 0);
                lv.add(lum);
            }
            double a = along.applyAsDouble(i);
            lo = Math.min(lo, a);
            hi = Math.max(hi, a);
        }
        lv.sort(Integer::compare);
        for (int k = 0; k < lv.size(); k++) levelOf.put(lv.get(k), k);
        Map<Long, List<Integer>> groups = new HashMap<>();
        for (int i = 0; i < argb.length; i++) {
            if ((argb[i] >>> 24) < 128) continue;
            int level = levelOf.get(luminance(argb[i]));
            double t = hi > lo ? (along.applyAsDouble(i) - lo) / (hi - lo) : 0.5;
            int seg = Math.min((int) (t * segments), segments - 1);
            // the outline (a pixel beside a see-through one) gets bands of its own, for the material's outline colour
            int x = i % w, y = i / w;
            boolean edge = !(solid(argb, around, w, x - 1, y) && solid(argb, around, w, x + 1, y)
                    && solid(argb, around, w, x, y - 1) && solid(argb, around, w, x, y + 1));
            groups.computeIfAbsent(((long) level << 17) | ((edge ? 1L : 0L) << 16) | seg, k -> new ArrayList<>()).add(i);
        }
        // how much contrast the texture has: full depth from 150 levels of brightness between its darkest and lightest
        double depth = lv.isEmpty() ? 1 : Math.max(0.3, Math.min(1.0, (lv.get(lv.size() - 1) - lv.get(0)) / 150.0));
        List<Band> out = new ArrayList<>();
        groups.forEach((key, px) -> out.add(new Band((int) (key >> 17), lv.size(), (int) (key & 0xFFFF),
                px.stream().mapToInt(Integer::intValue).toArray(), depth, ((key >> 16) & 1) == 1)));
        out.sort((x, y) -> x.level != y.level ? Integer.compare(x.level, y.level)
                : x.segment != y.segment ? Integer.compare(x.segment, y.segment) : Boolean.compare(x.edge, y.edge));
        return out;
    }

    /** Opaque in this texture, or inside the gear's whole shape when there is one. */
    private static boolean solid(int[] argb, boolean[] around, int w, int x, int y) {
        if (opaque(argb, w, x, y)) return true;
        int h = argb.length / w;
        return around != null && x >= 0 && y >= 0 && x < w && y < h && around[y * w + x];
    }

    /** Perceived brightness of an ARGB pixel, 0..255 (levels of a grey texture keep their order). */
    public static int luminance(int argb) {
        return (int) Math.round(toLab(argb & 0xFFFFFF)[0] * 255);
    }

    /**
     * A handle drawn like a vanilla stick from a rod texture's outline: the shadow edge (no rod pixel to the right or
     * below) darkest, the lit edge (none to the left or above) mid-dark, and the middle alternating light and mid
     * brown row by row, as vanilla's handles are. Returns a grey texture with those four levels.
     */
    public static int[] stickStyle(int[] argb, int w) {
        int[] out = new int[argb.length];
        int[] grey = {0x28, 0x58, 0x98, 0xD8};
        for (int i = 0; i < argb.length; i++) {
            if ((argb[i] >>> 24) < 128) continue;
            int x = i % w, y = i / w;
            boolean dark = !opaque(argb, w, x + 1, y) || !opaque(argb, w, x, y + 1);
            boolean lit = !opaque(argb, w, x - 1, y) || !opaque(argb, w, x, y - 1);
            int level = dark && !lit ? 0 : lit && !dark ? 1 : (y % 2 == 0 ? 3 : 2);
            if (dark && lit) level = y % 2 == 0 ? 2 : 3;
            int v = grey[level];
            out[i] = 0xFF000000 | v << 16 | v << 8 | v;
        }
        return out;
    }

    private static boolean opaque(int[] argb, int w, int x, int y) {
        int h = argb.length / w;
        return x >= 0 && y >= 0 && x < w && y < h && (argb[y * w + x] >>> 24) >= 128;
    }

    /**
     * Splits a vanilla tool into its head and its handle, using three of its versions: the handle is what the gold
     * and diamond versions have in common, the head is the rest, with its shading from the iron version (vanilla's iron
     * tools are plain greys). Returns {head, handle} as ARGB textures of the same size; null if the sizes differ.
     */
    public static int[][] vanillaParts(int[] iron, int[] gold, int[] diamond) {
        if (iron.length != gold.length || iron.length != diamond.length) return null;
        int[] head = new int[iron.length], handle = new int[iron.length];
        for (int i = 0; i < iron.length; i++) {
            if ((iron[i] >>> 24) < 128) continue;
            if (gold[i] == diamond[i]) handle[i] = diamond[i];
            else head[i] = iron[i];
        }
        return new int[][]{head, handle};
    }
}
