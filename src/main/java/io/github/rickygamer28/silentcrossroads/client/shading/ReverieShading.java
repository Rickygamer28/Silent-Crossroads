package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.platform.NativeImage;
import io.github.rickygamer28.silentcrossroads.ClientConfig;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.item.GearItem;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;
import net.silentchaos512.gear.util.GearHelper;

import javax.annotation.Nullable;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Gear shading for Reverie Gear's gear that isn't drawn from an item model:
 * <ul>
 * <li>its 3D weapons (Cataclysm's and Nether Expansion's models: Brontes, Tidal Claws, the Incinerator...), drawn
 * layer by layer, each a grey texture sheet (main, rod, tip, grip, string) tinted with one part's colour
 * (ReverieWeaponRendererMixin);</li>
 * <li>its GeckoLib armor sets (Monk, Ranger, Summoner, Traveler), one grey texture tinted with the armor's colour
 * (ReverieGeoArmorMixin);</li>
 * <li>its other worn armor, drawn by the game's armor layer (HumanoidArmorLayerMixin).</li>
 * </ul>
 * A shaded copy of the texture is made in the part's own colours and drawn untinted, each grey keeping its brightness
 * (Reverie's sheets are dark by design) on the material's shade ramp. On a 3D model's texture sheet
 * nothing runs "along the part", so several colours follow brightness instead: shadows in one, highlights in the
 * next, the same on every face. Made the first time a look is needed, from whatever texture is loaded, and dropped
 * on resource reload or when the client settings change.
 */
public final class ReverieShading {
    private ReverieShading() {}

    public static final String REVERIE = "reveriegear";
    private static final Map<String, Optional<ResourceLocation>> CACHE = new HashMap<>();

    public static void clear() {
        var textures = Minecraft.getInstance().getTextureManager();
        for (Optional<ResourceLocation> made : CACHE.values()) made.ifPresent(textures::release);
        CACHE.clear();
    }

    // ------------------------------------------------------------------------------------------ 3D weapons

    /** The part a Reverie 3D weapon layer (reveriegear:textures/item/&lt;weapon&gt;/main.png, rod_2.png...) is tinted with. */
    @Nullable
    static PartType layerPart(ResourceLocation texture) {
        if (!texture.getNamespace().equals(REVERIE)) return null;
        String path = texture.getPath();
        if (!path.startsWith("textures/item/") || !path.endsWith(".png")) return null;
        String name = path.substring(path.lastIndexOf('/') + 1, path.length() - 4).replaceFirst("_\\d+$", "");
        return switch (name) {
            case "main" -> PartTypes.MAIN.get();
            case "rod" -> PartTypes.ROD.get();
            case "tip" -> PartTypes.TIP.get();
            case "grip" -> PartTypes.GRIP.get();
            case "string" -> PartTypes.CORD.get();
            default -> null;
        };
    }

    @Nullable
    private static PartInstance part(ItemStack stack, PartType type) {
        var construction = GearData.getConstruction(stack);
        if (type == PartTypes.MAIN.get() || type == PartTypes.COATING.get()) return construction.getCoatingOrMainPart();
        return construction.getPartOfType(type);
    }

    /**
     * Whether a 3D weapon's layer for this part is drawn shaded: then the renderer's tint for it must be white. The
     * renderer asks for every part's colour first, then draws the layers, so both use this.
     */
    public static boolean shades(ItemStack stack, PartType type) {
        return shades(stack, type, ClientConfig.modelsOn());
    }

    private static boolean shades(ItemStack stack, PartType type, boolean on) {
        try {
            if (!on || !(stack.getItem() instanceof GearItem) || GearHelper.isBroken(stack)) return false;
            PartInstance part = part(stack, type);
            return part != null && !part.getMaterials().isEmpty();
        } catch (Throwable t) {
            return false;
        }
    }

    /** The shaded copy of a Reverie 3D weapon layer for this weapon, or the layer itself. */
    public static ResourceLocation weaponLayer(ResourceLocation texture, ItemStack stack) {
        return weaponLayer(texture, stack, ClientConfig.modelsOn());
    }

    // ------------------------------------------------------------------------------------------ thrown weapons

    public static final ResourceLocation BRONTES = ResourceLocation.fromNamespaceAndPath(REVERIE, "textures/item/brontes/");

    /**
     * Whether a thrown Reverie weapon (Cataclysm's own entity, which Cataclysm draws with its own texture) is drawn
     * with Reverie's layers instead, as in hand: in its parts' colours, shaded (BrontesRendererMixin).
     */
    public static boolean drawsThrown(ItemStack stack) {
        try {
            return ClientConfig.projectilesOn() && !stack.isEmpty() && stack.getItem() instanceof GearItem
                    && BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace().equals(REVERIE) && !GearHelper.isBroken(stack)
                    && hasPart(stack, PartTypes.MAIN.get());          // the client knows what it's made of
        } catch (Throwable t) {
            return false;
        }
    }

    /** A thrown weapon's layer texture: shaded (with thrown weapons' shading on), or Reverie's grey one. */
    public static ResourceLocation thrownLayer(ResourceLocation texture, ItemStack stack) {
        return weaponLayer(texture, stack, ClientConfig.projectilesOn());
    }

    /** The tint for a thrown weapon's layer: white when its texture is shaded, else the part's colour (as in hand). */
    public static int thrownTint(ItemStack stack, ResourceLocation layer, ResourceLocation drawn) {
        if (!drawn.equals(layer)) return 0xFFFFFFFF;
        PartType type = layerPart(layer);
        if (type == null) return 0xFFFFFFFF;
        PartInstance part = part(stack, type);
        return net.silentchaos512.gear.client.util.GearColorUtils.getBlendedColorForPartInGear(stack,
                part != null ? part.getType() : type) | 0xFF000000;
    }

    /** Whether the gear has this part (a Brontes' tip layer is only drawn with a tip). */
    public static boolean hasPart(ItemStack stack, PartType type) {
        try {
            return part(stack, type) != null;
        } catch (Throwable t) {
            return false;
        }
    }

    private static ResourceLocation weaponLayer(ResourceLocation texture, ItemStack stack, boolean on) {
        PartType type = layerPart(texture);
        if (type == null || !shades(stack, type, on)) return texture;
        try {
            PartInstance part = part(stack, type);
            int[] bases = CrossroadsGearRenderer.sample(part, ((GearItem) stack.getItem()).getGearType(), part.getType()).now();
            // never "soft" here: soft shading keeps a rod near its own colour, which lit up the sheets' dark frames
            ResourceLocation made = sheet(texture, bases, MODE_WEAPON, 0);
            return made != null ? made : texture;
        } catch (Throwable t) {
            return texture;
        }
    }

    // ------------------------------------------------------------------------------------------ armor

    private static final Map<Item, Boolean> GEO = new ConcurrentHashMap<>();

    /** Whether this is one of Reverie's GeckoLib armor pieces (drawn by its own renderer, not the armor layer). */
    public static boolean isGeoArmor(Item item) {
        return GEO.computeIfAbsent(item, i -> {
            for (Class<?> c = i.getClass(); c != null; c = c.getSuperclass()) {
                if (c.getName().equals("com.drowningfish233.reveriegear.item.gear.RFGearSetArmorItem")) return true;
            }
            return false;
        });
    }

    /** Whether worn Reverie armor is drawn shaded (then its tint must be white). */
    public static boolean armorShades(ItemStack stack) {
        try {
            return !stack.isEmpty() && BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace().equals(REVERIE)
                    && !GearHelper.isBroken(stack) && ArmorShading.applies(stack);
        } catch (Throwable t) {
            return false;
        }
    }

    /**
     * Reverie armor drawn by the game's armor layer. Its own grey textures (the standard layout): Silent Gear armor's
     * shading. Another mod's coloured texture (Malum's Soul Hunter and Malignant Stronghold): each grey keeps its
     * brightness on the material's ramp, and the strongly coloured accents (their glowing trims) keep Reverie's tint.
     */
    public static ResourceLocation layerArmor(ResourceLocation texture, ItemStack stack) {
        if (!armorShades(stack) || texture.getPath().endsWith("empty.png")) return texture;
        if (texture.getNamespace().equals(REVERIE)) {
            ResourceLocation made = ArmorShading.get(texture, stack);
            return made != null ? made : texture;
        }
        try {
            PartInstance part = GearData.getConstruction(stack).getCoatingOrMainPart();
            int[] bases = CrossroadsGearRenderer.sample(part, ((GearItem) stack.getItem()).getGearType(), part.getType()).now();
            int flat = net.silentchaos512.gear.client.util.GearColorUtils.getBlendedColorForPartInGear(stack, part.getType());
            ResourceLocation made = sheet(texture, bases, MODE_COLOURED, flat & 0xFFFFFF);
            return made != null ? made : texture;
        } catch (Throwable t) {
            return texture;
        }
    }

    /** A GeckoLib armor texture shaded for this armor, or the texture itself. */
    public static ResourceLocation geoArmor(ResourceLocation texture, ItemStack stack) {
        if (!armorShades(stack)) return texture;
        try {
            PartInstance part = GearData.getConstruction(stack).getCoatingOrMainPart();
            int[] bases = CrossroadsGearRenderer.sample(part, ((GearItem) stack.getItem()).getGearType(), part.getType()).now();
            ResourceLocation made = sheet(texture, bases, MODE_GEO, 0);
            return made != null ? made : texture;
        } catch (Throwable t) {
            return texture;
        }
    }

    // ------------------------------------------------------------------------------------------ the textures

    /** How a sheet is shaded: a 3D weapon layer, a GeckoLib armor texture, another mod's coloured armor texture. */
    private static final int MODE_WEAPON = 0, MODE_GEO = 1, MODE_COLOURED = 2;

    @Nullable
    private static ResourceLocation sheet(ResourceLocation base, int[] bases, int mode, int flat) {
        String key = base + "|" + mode + "|" + Integer.toHexString(flat) + "|" + Arrays.toString(bases);
        Optional<ResourceLocation> cached = CACHE.get(key);
        if (cached != null) return cached.orElse(null);
        ResourceLocation made = null;
        try {
            made = make(base, bases, mode, flat, key);
        } catch (Throwable t) {
            SilentCrossroads.LOGGER.debug("Silent Crossroads: couldn't shade {}: {}", base, t.toString());
        }
        CACHE.put(key, Optional.ofNullable(made));
        return made;
    }

    private static int chroma(int argb) {
        int r = argb >> 16 & 0xFF, g = argb >> 8 & 0xFF, b = argb & 0xFF;
        return Math.max(r, Math.max(g, b)) - Math.min(r, Math.min(g, b));
    }

    @Nullable
    private static ResourceLocation make(ResourceLocation base, int[] bases, int mode, int flat, String key) {
        boolean armor = mode == MODE_GEO;
        Optional<Resource> resource = Minecraft.getInstance().getResourceManager().getResource(base);
        if (resource.isEmpty()) return null;
        NativeImage image;
        try (InputStream in = resource.get().open()) {
            image = NativeImage.read(NativeImage.Format.RGBA, in);      // grey-and-alpha PNGs too
        } catch (Exception e) {
            return null;
        }
        int w = image.getWidth(), h = image.getHeight();
        // the texture's grey levels
        List<Integer> levels = new ArrayList<>();
        double sum = 0;
        int count = 0;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = image.getPixelRGBA(x, y);
                if ((p >>> 24) == 0) continue;
                int lum = GearShading.luminance(GearBandSource.fromAbgr(p));
                if (!levels.contains(lum)) levels.add(lum);
                sum += lum;
                count++;
            }
        }
        if (levels.isEmpty()) {
            image.close();
            return null;
        }
        levels.sort(Integer::compare);
        double mean = sum / count / 255.0;
        int lo = levels.get(0), hi = levels.get(levels.size() - 1);
        // one colour per grey level
        Map<Integer, Integer> colour = new HashMap<>();
        for (int i = 0; i < levels.size(); i++) {
            int lum = levels.get(i);
            double q = armor
                    // soft armor detail: brightness against the texture's average (as worn Silent Gear armor)
                    ? Math.max(0.35, Math.min(0.92, 0.62 + 1.5 * (lum / 255.0 - mean)))
                    // the weapons: their sheets are drawn dark on purpose (Reverie multiplies them by the part's colour),
                    // so each level keeps its own brightness on the material's ramp, dark staying dark
                    : Math.max(0.03, Math.min(0.95, 0.03 + 0.78 * lum / 255.0));
            double t = hi > lo ? (double) (lum - lo) / (hi - lo) : 0.5;
            colour.put(lum, GearShading.colourAt(bases, q, t, false));
        }
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = image.getPixelRGBA(x, y);
                int a = p >>> 24;
                if (a == 0) continue;
                int argb = GearBandSource.fromAbgr(p);
                int c;
                if (mode == MODE_COLOURED && chroma(argb) > 60) {
                    // a coloured accent: Reverie's tint, multiplied as before
                    c = (argb >> 16 & 0xFF) * (flat >> 16 & 0xFF) / 255 << 16 | (argb >> 8 & 0xFF) * (flat >> 8 & 0xFF) / 255 << 8
                            | (argb & 0xFF) * (flat & 0xFF) / 255;
                } else {
                    c = colour.get(GearShading.luminance(argb));
                }
                image.setPixelRGBA(x, y, a << 24 | (c & 0xFF) << 16 | (c >> 8 & 0xFF) << 8 | (c >> 16 & 0xFF));
            }
        }
        ResourceLocation id = SilentCrossroads.id("dynamic/shaded_reverie/" + Integer.toHexString(key.hashCode()) + "/"
                + base.getPath().replace(".png", "").replace('/', '_'));
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(image));
        return id;
    }
}
