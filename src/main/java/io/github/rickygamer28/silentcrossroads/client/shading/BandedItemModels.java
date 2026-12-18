package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.vertex.PoseStack;
import io.github.rickygamer28.silentcrossroads.ClientConfig;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.Minecraft;
import net.minecraft.client.color.item.ItemColor;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;
import net.neoforged.neoforge.client.model.BakedModelWrapper;
import net.neoforged.neoforge.client.model.data.ModelData;
import net.silentchaos512.gear.api.item.GearItem;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.item.CompoundPartItem;
import io.github.rickygamer28.silentcrossroads.drill.DrillItem;
import net.silentchaos512.gear.item.gear.GearShieldItem;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * Gear shading for gear drawn by an ordinary item model instead of Silent Gear's renderers: Silent Gear's shield and
 * part items (tool heads, rods, bindings...), this mod's drill, Reverie Gear's flat weapons and armor icons, and the
 * Shuriken add-on's shuriken (held and thrown: it's drawn from its item model) and blades. A part item's own tint 0
 * is the part itself. Their models tint whole faces with one colour per part (tint 0 the rod,
 * 1 the main part or coating, 3 the tip, 4 the grip; Silent Gear's colour handler). When models are baked, each such
 * model is wrapped: every tinted face is split into one face per band of its texture ({@link GearBandSource}) that has
 * pixels under it, drawn with that band's white mask and an encoded tint ({@link #tint}), and a colour handler
 * registered after Silent Gear's gives each band its shaded colour from the part's materials. Plain tints go on to
 * Silent Gear's handler; with gear shading off every band gets the part's own flat colour, so it looks as before.
 * Models drawn by a renderer of their own (Silent Gear's tools, Reverie's 3D weapons) aren't touched.
 */
public final class BandedItemModels {
    private BandedItemModels() {}

    /** Encoded tints: a flag, the band set's id, the original tint, the band. */
    private static final int FLAG = 0x40000000;

    public static void register(IEventBus modBus) {
        modBus.addListener(BandedItemModels::onModifyBakingResult);
        modBus.addListener(EventPriority.LOWEST, BandedItemModels::onItemColors);
    }

    static int tint(int setId, int original, int band) {
        return FLAG | setId << 12 | original << 7 | band;
    }

    // ------------------------------------------------------------------------------------------ the models

    private static void onModifyBakingResult(ModelEvent.ModifyBakingResult event) {
        int n = 0;
        for (Map.Entry<ModelResourceLocation, BakedModel> e : event.getModels().entrySet()) {
            ModelResourceLocation mrl = e.getKey();
            if (!ModelResourceLocation.INVENTORY_VARIANT.equals(mrl.variant())) continue;
            Item item = BuiltInRegistries.ITEM.get(mrl.id());
            if (mrl.id().getNamespace().equals(SilentCrossroads.MOD_ID) && !(item instanceof DrillItem)) continue;
            if (!(item instanceof GearItem || item instanceof CompoundPartItem) || e.getValue().isCustomRenderer()) continue;
            // the shuriken tints its four blades 0..3, and Reverie's items use their own tints (a spellbook's lining is 2);
            // Silent Gear's tint 2 is otherwise "untinted"
            String ns = mrl.id().getNamespace();
            e.setValue(new Banded(e.getValue(), ns.equals(GearBandSource.SHURIKEN) || ns.equals(ReverieShading.REVERIE)));
            n++;
        }
        if (n > 0) SilentCrossroads.LOGGER.info("Silent Crossroads: gear shading wraps {} gear item models", n);
    }

    /** A model whose tinted faces are drawn band by band (split the first time they're asked for). */
    private static final class Banded extends BakedModelWrapper<BakedModel> {
        private final Map<Direction, List<BakedQuad>> sides = new EnumMap<>(Direction.class);
        private List<BakedQuad> unsided;
        private final ItemOverrides overrides;
        private final boolean allTints;

        Banded(BakedModel original, boolean allTints) {
            super(original);
            this.allTints = allTints;
            ItemOverrides inner = original.getOverrides();
            this.overrides = inner == ItemOverrides.EMPTY ? inner : new ItemOverrides() {
                @Nullable
                @Override
                public BakedModel resolve(BakedModel model, ItemStack stack, @Nullable ClientLevel level, @Nullable LivingEntity entity, int seed) {
                    BakedModel r = inner.resolve(originalModel, stack, level, entity, seed);
                    return r == null || r == originalModel ? Banded.this : wrap(r, allTints);
                }
            };
        }

        static BakedModel wrap(BakedModel m, boolean allTints) {
            return m instanceof Banded || m.isCustomRenderer() ? m : new Banded(m, allTints);
        }

        @Override
        public List<BakedQuad> getQuads(@Nullable BlockState state, @Nullable Direction side, RandomSource rand) {
            return split(side, super.getQuads(state, side, rand));
        }

        @Override
        public List<BakedQuad> getQuads(@Nullable BlockState state, @Nullable Direction side, RandomSource rand, ModelData data,
                                        @Nullable net.minecraft.client.renderer.RenderType renderType) {
            return split(side, super.getQuads(state, side, rand, data, renderType));
        }

        @Override
        public ItemOverrides getOverrides() {
            return overrides;
        }

        @Override
        public BakedModel applyTransform(ItemDisplayContext ctx, PoseStack pose, boolean leftHand) {
            BakedModel r = super.applyTransform(ctx, pose, leftHand);
            return r == originalModel ? this : wrap(r, allTints);
        }

        @Override
        public List<BakedModel> getRenderPasses(ItemStack stack, boolean fabulous) {
            List<BakedModel> passes = super.getRenderPasses(stack, fabulous);
            List<BakedModel> out = new ArrayList<>(passes.size());
            for (BakedModel m : passes) out.add(m == originalModel ? this : wrap(m, allTints));
            return out;
        }

        private synchronized List<BakedQuad> split(@Nullable Direction side, List<BakedQuad> quads) {
            List<BakedQuad> cached = side == null ? unsided : sides.get(side);
            if (cached != null) return cached;
            List<BakedQuad> out;
            try {
                out = splitAll(quads, allTints);
            } catch (Throwable t) {
                SilentCrossroads.LOGGER.debug("Silent Crossroads: couldn't band a gear model: {}", t.toString());
                out = quads;
            }
            if (side == null) unsided = out;
            else sides.put(side, out);
            return out;
        }
    }

    private static List<BakedQuad> splitAll(List<BakedQuad> quads, boolean allTints) {
        if (GearBandSource.index().isEmpty()) return quads;
        var atlas = Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS);
        List<BakedQuad> out = new ArrayList<>(quads.size() * 2);
        for (BakedQuad q : quads) {
            int tint = q.getTintIndex();
            GearBandSource.BandSet set = tint >= 0 && tint < 32 && (allTints || tint != 2) ? GearBandSource.index().get(q.getSprite().contents().name()) : null;
            if (set == null || set.bands().size() >= 128) {
                out.add(q);
                continue;
            }
            TextureAtlasSprite from = q.getSprite();
            int[] v = q.getVertices();
            int stride = v.length / 4;
            // the texture pixels under this face
            float uMin = Float.MAX_VALUE, uMax = -Float.MAX_VALUE, vMin = Float.MAX_VALUE, vMax = -Float.MAX_VALUE;
            for (int i = 0; i < 4; i++) {
                float u = Float.intBitsToFloat(v[i * stride + 4]), vv = Float.intBitsToFloat(v[i * stride + 5]);
                uMin = Math.min(uMin, u);
                uMax = Math.max(uMax, u);
                vMin = Math.min(vMin, vv);
                vMax = Math.max(vMax, vv);
            }
            int w = set.width();
            float du = from.getU1() - from.getU0(), dv = from.getV1() - from.getV0();
            int x0 = (int) Math.floor((uMin - from.getU0()) / du * w + 1e-3), x1 = (int) Math.ceil((uMax - from.getU0()) / du * w - 1e-3);
            int y0 = (int) Math.floor((vMin - from.getV0()) / dv * w + 1e-3), y1 = (int) Math.ceil((vMax - from.getV0()) / dv * w - 1e-3);
            if (x1 <= x0) x1 = x0 + 1;
            if (y1 <= y0) y1 = y0 + 1;
            List<GearBandSource.BandRef> bands = set.bands();
            for (int b = 0; b < bands.size(); b++) {
                if (!set.bandIn(b, x0, y0, x1, y1)) continue;
                TextureAtlasSprite to = atlas.apply(bands.get(b).sprite());
                int[] nv = v.clone();
                for (int i = 0; i < 4; i++) {
                    float u = Float.intBitsToFloat(v[i * stride + 4]), vv = Float.intBitsToFloat(v[i * stride + 5]);
                    nv[i * stride + 4] = Float.floatToRawIntBits(to.getU0() + (u - from.getU0()) / du * (to.getU1() - to.getU0()));
                    nv[i * stride + 5] = Float.floatToRawIntBits(to.getV0() + (vv - from.getV0()) / dv * (to.getV1() - to.getV0()));
                }
                out.add(new BakedQuad(nv, tint(set.id(), tint, b), q.getDirection(), to, q.isShade()));
            }
        }
        return out;
    }

    // ------------------------------------------------------------------------------------------ the colours

    private static void onItemColors(RegisterColorHandlersEvent.Item event) {
        for (Item item : BuiltInRegistries.ITEM) {
            if (BuiltInRegistries.ITEM.getKey(item).getNamespace().equals(SilentCrossroads.MOD_ID)) continue;
            ItemColor original;
            if (item instanceof GearItem gear) original = gear.getItemColors();
            else if (item instanceof CompoundPartItem part) original = part::getColor;
            else continue;
            event.register((stack, tintIndex) -> colour(stack, tintIndex, original), item);
        }
    }

    /** The colour of a tint on a banded model; plain tints (and anything it can't shade) go to the original handler. */
    public static int colour(ItemStack stack, int tintIndex, ItemColor original) {
        if ((tintIndex & FLAG) == 0) return original.getColor(stack, tintIndex);
        int setId = tintIndex >> 12 & 0x3FFFF, orig = tintIndex >> 7 & 31, band = tintIndex & 127;
        try {
            if (ClientConfig.modelsOn() && stack.getItem() instanceof CompoundPartItem partItem && orig == 0) {
                // a part item: its own materials (or paint)
                GearBandSource.BandSet set = GearBandSource.byId(setId);
                PartInstance part = PartInstance.from(stack);
                if (set != null && part != null && band < set.bands().size()) {
                    PartType pt = partItem.getPartType();
                    int[] bases = CrossroadsGearRenderer.sample(part, partItem.getGearType(), pt).now();
                    boolean soft = pt == PartTypes.ROD.get() || pt == PartTypes.GRIP.get() || pt == PartTypes.BINDING.get()
                            || pt == PartTypes.CORD.get() || pt == PartTypes.FLETCHING.get();
                    return 0xFF000000 | CrossroadsGearRenderer.colours(bases, null, set, soft, Integer.MAX_VALUE)[band];
                }
            }
            if (ClientConfig.modelsOn() && stack.getItem() instanceof GearItem gear) {
                GearBandSource.BandSet set = GearBandSource.byId(setId);
                if (BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace().equals(GearBandSource.SHURIKEN)) {
                    // the shuriken: blade i is the i-th main part (the add-on's own ShurikenColors)
                    List<PartInstance> blades = GearData.getConstruction(stack).parts().getPartsOfType(PartTypes.MAIN.get());
                    if (set != null && orig < blades.size() && band < set.bands().size()) {
                        PartInstance blade = blades.get(orig);
                        int[] bases = CrossroadsGearRenderer.sample(blade, gear.getGearType(), blade.getType()).now();
                        return 0xFF000000 | CrossroadsGearRenderer.colours(bases, null, set, false, Integer.MAX_VALUE)[band];
                    }
                    return original.getColor(stack, orig);
                }
                PartType pt = BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace().equals(ReverieShading.REVERIE)
                        ? reveriePart(stack, orig, original) : partFor(stack, orig);
                PartInstance part = pt != null ? GearData.getConstruction(stack).getPartOfType(pt) : null;
                if (pt == PartTypes.MAIN.get()) {
                    PartInstance coating = GearData.getConstruction(stack).getPartOfType(PartTypes.COATING.get());
                    if (coating != null) part = coating;
                }
                if (set != null && part != null && band < set.bands().size()) {
                    GearType type = gear.getGearType();
                    int[] bases = CrossroadsGearRenderer.sample(part, type, part.getType()).now();
                    boolean soft = pt == PartTypes.ROD.get() || pt == PartTypes.GRIP.get();
                    return 0xFF000000 | CrossroadsGearRenderer.colours(bases, null, set, soft, Integer.MAX_VALUE)[band];
                }
            }
        } catch (Throwable t) {
            // fall through to the part's own colour
        }
        return original.getColor(stack, orig);
    }

    /** Reverie Gear items' tints, learned per item: its weapons don't all use Silent Gear's order (a whip: 0 main, 1 rod). */
    private static final Map<Item, Map<Integer, PartType>> REVERIE_TINTS = new java.util.concurrent.ConcurrentHashMap<>();
    private static final PartType NONE = null;

    /**
     * The part a Reverie Gear item's tint stands for, found by asking its own colour handler and matching the colour
     * against each part's (Silent Gear's blended part colour, which Reverie's handlers return). Learned once the
     * match is unambiguous; until then a tie keeps Silent Gear's order where it fits.
     */
    @Nullable
    private static PartType reveriePart(ItemStack stack, int tint, ItemColor original) {
        Map<Integer, PartType> learned = REVERIE_TINTS.computeIfAbsent(stack.getItem(), i -> new java.util.concurrent.ConcurrentHashMap<>());
        PartType known = learned.get(tint);
        if (known != null) return known;
        int colour = original.getColor(stack, tint) & 0xFFFFFF;
        List<PartType> matches = new ArrayList<>();
        for (PartType pt : List.of(PartTypes.MAIN.get(), PartTypes.ROD.get(), PartTypes.TIP.get(), PartTypes.GRIP.get(),
                PartTypes.BINDING.get(), PartTypes.CORD.get(), PartTypes.FLETCHING.get())) {
            if (pt != PartTypes.MAIN.get() && !GearData.hasPartOfType(stack, pt)) continue;
            if ((net.silentchaos512.gear.client.util.GearColorUtils.getBlendedColorForPartInGear(stack, pt) & 0xFFFFFF) == colour) {
                matches.add(pt);
            }
        }
        if (matches.size() == 1) {
            learned.put(tint, matches.get(0));
            return matches.get(0);
        }
        PartType usual = partFor(stack, tint);
        return matches.isEmpty() ? NONE : matches.contains(usual) ? usual : matches.get(0);
    }

    /** The part a tint stands for: Silent Gear's colour handler's (the shield's: 0 rod, 1 main). */
    @Nullable
    private static PartType partFor(ItemStack stack, int tint) {
        if (stack.getItem() instanceof DrillItem) {
            // the drill (DrillClient): 0 the body, 1 the back of the bit, 3 its front (a tip, or the head), 4 the grip
            // pads, 5 the cord (a binding); pads and cord without those parts keep their own fixed colours
            return switch (tint) {
                case 0 -> PartTypes.ROD.get();
                case 1 -> PartTypes.MAIN.get();
                case 3 -> GearData.hasPartOfType(stack, PartTypes.TIP.get()) ? PartTypes.TIP.get() : PartTypes.MAIN.get();
                case 4 -> GearData.hasPartOfType(stack, PartTypes.GRIP.get()) ? PartTypes.GRIP.get() : null;
                case 5 -> GearData.hasPartOfType(stack, PartTypes.BINDING.get()) ? PartTypes.BINDING.get() : null;
                default -> null;
            };
        }
        if (stack.getItem() instanceof GearShieldItem) {
            return tint == 0 ? PartTypes.ROD.get() : tint == 1 ? PartTypes.MAIN.get() : null;
        }
        return switch (tint) {
            case 0 -> PartTypes.ROD.get();
            case 1 -> PartTypes.MAIN.get();
            case 3 -> PartTypes.TIP.get();
            case 4 -> PartTypes.GRIP.get();
            default -> null;
        };
    }
}
