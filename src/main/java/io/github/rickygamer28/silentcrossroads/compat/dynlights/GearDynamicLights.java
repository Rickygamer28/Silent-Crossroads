package io.github.rickygamer28.silentcrossroads.compat.dynlights;

import dev.lambdaurora.lambdynlights.api.DynamicLightsContext;
import dev.lambdaurora.lambdynlights.api.DynamicLightsInitializer;
import dev.lambdaurora.lambdynlights.api.item.ItemLightSource;
import dev.lambdaurora.lambdynlights.api.item.ItemLightSourceManager;
import dev.lambdaurora.lambdynlights.api.item.ItemLuminance;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.advancements.critereon.ItemPredicate;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;
import net.silentchaos512.gear.api.traits.TraitInstance;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.item.CompoundPartItem;
import net.silentchaos512.gear.util.GearData;
import net.silentchaos512.gear.util.GearHelper;
import net.silentchaos512.gear.util.TraitHelper;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * LambDynamicLights support: Silent Gear gear and parts made of glowing materials (glowstone, lumisene, star and
 * spirit crystals...) or with fire traits light up the area while held, worn or dropped. LambDynamicLights loads this
 * class itself through the {@code lambdynlights:initializer} entrypoint in our mods.toml, so it only runs when that
 * mod is installed. Light levels: DynamicLightData (tools/dynlights.py).
 */
public final class GearDynamicLights implements DynamicLightsInitializer {
    /** Fire, then glow, per gear construction (gear never changes its parts without a new construction record). */
    private static final Map<Object, int[]> CACHE = new ConcurrentHashMap<>();

    @Override
    public void onInitializeDynamicLights(DynamicLightsContext context) {
        context.itemLightSourceManager().onRegisterEvent().register(ctx -> {
            List<ItemLike> items = new ArrayList<>();
            for (Item item : BuiltInRegistries.ITEM) {
                ResourceLocation id = BuiltInRegistries.ITEM.getKey(item);
                if (!"silentgear".equals(id.getNamespace())) continue;
                if (item instanceof CompoundPartItem || GearHelper.isGear(new ItemStack(item))) items.add(item);
            }
            if (items.isEmpty()) return;
            ItemPredicate predicate = ItemPredicate.Builder.item().of(items.toArray(ItemLike[]::new)).build();
            ctx.register(new ItemLightSource(predicate, new Luminance(0), true));
            ctx.register(new ItemLightSource(predicate, new Luminance(1), false));
            CACHE.clear();
            SilentCrossroads.LOGGER.info("[dynamic lights] {} Silent Gear items can give off light", items.size());
        });
    }

    @Override
    public void onInitializeDynamicLights(ItemLightSourceManager manager) {
        // the older entrypoint; the context one above does the work
    }

    /** kind 0: fire (goes out under water); kind 1: glow. */
    private record Luminance(int kind) implements ItemLuminance {
        @Override
        public Type type() {
            return Type.VALUE;
        }

        @Override
        public int getLuminance(ItemStack stack) {
            try {
                return levels(stack)[kind];
            } catch (RuntimeException e) {
                return 0;
            }
        }
    }

    private static int[] levels(ItemStack stack) {
        if (stack.getItem() instanceof CompoundPartItem) {
            MaterialInstance material = CompoundPartItem.getPrimaryMaterial(stack);
            int[] out = new int[2];
            add(out, material);
            return out;
        }
        if (!GearHelper.isGear(stack)) return new int[2];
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
                out[0] = Math.max(out[0], DynamicLightData.FIRE_TRAITS.getOrDefault(id, 0));
                out[1] = Math.max(out[1], DynamicLightData.GLOW_TRAITS.getOrDefault(id, 0));
            }
            return out;
        });
    }

    private static void add(int[] out, MaterialInstance material) {
        if (material == null || material.getId() == null) return;
        String id = material.getId().toString();
        out[0] = Math.max(out[0], DynamicLightData.FIRE_MATERIALS.getOrDefault(id, 0));
        out[1] = Math.max(out[1], DynamicLightData.GLOW_MATERIALS.getOrDefault(id, 0));
    }
}
