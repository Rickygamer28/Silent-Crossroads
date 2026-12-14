package io.github.rickygamer28.silentcrossroads.compat.dynlights;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.advancements.critereon.ItemSubPredicate;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.silentchaos512.gear.api.traits.TraitInstance;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.item.CompoundPartItem;
import net.silentchaos512.gear.util.GearData;
import net.silentchaos512.gear.util.GearHelper;
import net.silentchaos512.gear.util.TraitHelper;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * How brightly a piece of Silent Gear gear or a part glows, from its materials and traits (DynamicLightData), and an
 * item predicate that matches one light level. LambDynamicLights reads light sources as item predicates, so
 * GearDynamicLights registers one per level and kind. Plain Minecraft code: registered whether or not
 * LambDynamicLights is installed, and harmless without it.
 */
public final class GearLight {
    public static final int FIRE = 0;
    public static final int GLOW = 1;

    private static final DeferredRegister<ItemSubPredicate.Type<?>> TYPES =
            DeferredRegister.create(Registries.ITEM_SUB_PREDICATE_TYPE, SilentCrossroads.MOD_ID);
    public static final DeferredHolder<ItemSubPredicate.Type<?>, ItemSubPredicate.Type<Level>> LEVEL =
            TYPES.register("gear_light", () -> new ItemSubPredicate.Type<>(Level.CODEC));

    /** Fire, then glow, per gear construction (gear never changes its parts without a new construction record). */
    private static final Map<Object, int[]> CACHE = new ConcurrentHashMap<>();

    private GearLight() {}

    public static void register(IEventBus modBus) {
        TYPES.register(modBus);
    }

    public static void clearCache() {
        CACHE.clear();
    }

    /** Matches gear whose fire (kind 0) or glow (kind 1) light is exactly this level. */
    public record Level(int kind, int level) implements ItemSubPredicate {
        public static final Codec<Level> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.INT.fieldOf("kind").forGetter(Level::kind),
                Codec.INT.fieldOf("level").forGetter(Level::level)).apply(i, Level::new));

        @Override
        public boolean matches(ItemStack stack) {
            return levels(stack)[kind] == level;
        }
    }

    /** {fire, glow} light levels, 0 to 15. */
    public static int[] levels(ItemStack stack) {
        try {
            if (stack.getItem() instanceof CompoundPartItem) {
                int[] out = new int[2];
                add(out, CompoundPartItem.getPrimaryMaterial(stack));
                return out;
            }
            if (stack.isEmpty() || !GearHelper.isGear(stack)) return new int[2];
            Object key = GearData.getConstruction(stack);
            if (CACHE.size() > 512) CACHE.clear();
            return CACHE.computeIfAbsent(key, k -> {
                int[] out = new int[2];
                for (PartInstance part : GearData.getConstruction(stack).parts()) {
                    if (part != null) add(out, part.getPrimaryMaterial());
                }
                for (TraitInstance trait : TraitHelper.getTraits(stack)) {
                    if (!trait.isValid()) continue;
                    String id = trait.getTraitId().toString();
                    out[FIRE] = Math.max(out[FIRE], DynamicLightData.FIRE_TRAITS.getOrDefault(id, 0));
                    out[GLOW] = Math.max(out[GLOW], DynamicLightData.GLOW_TRAITS.getOrDefault(id, 0));
                }
                return out;
            });
        } catch (RuntimeException e) {
            return new int[2];
        }
    }

    private static void add(int[] out, MaterialInstance material) {
        if (material == null || material.getId() == null) return;
        String id = material.getId().toString();
        out[FIRE] = Math.max(out[FIRE], DynamicLightData.FIRE_MATERIALS.getOrDefault(id, 0));
        out[GLOW] = Math.max(out[GLOW], DynamicLightData.GLOW_MATERIALS.getOrDefault(id, 0));
    }
}
