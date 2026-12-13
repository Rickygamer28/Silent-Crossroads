package io.github.rickygamer28.silentcrossroads.trait;

import com.google.common.collect.MapMaker;
import java.util.EnumMap;
import java.util.Map;
import java.util.concurrent.ConcurrentMap;
import io.github.rickygamer28.silentcrossroads.Config;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.traits.TraitEffect;
import net.silentchaos512.gear.api.traits.TraitInstance;
import net.silentchaos512.gear.util.GearHelper;
import net.silentchaos512.gear.util.TraitHelper;

import java.util.ArrayList;
import java.util.List;

/** Finds our {@link ModHookEffect}s on gear, for the traits that work through game events. */
public final class TraitScan {
    public record Found(ModHookEffect effect, int level, ItemStack gear) {
        public float value() {
            return effect.value() * level;
        }
    }

    private static final EquipmentSlot[] ARMOR = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS,
            EquipmentSlot.FEET};

    private TraitScan() {}

    /**
     * Our hooks on a gear's traits, by hook, cached per trait list. Silent Gear keeps a gear's traits as one list in
     * its properties component and replaces the list (never changes it) when the gear changes, so the list object
     * identifies them: the weak identity map drops an entry once no stack holds that list any more. Energy, mining
     * speed and capability checks ask this many times a tick, and each answer used to walk every trait and effect.
     */
    private record Entry(ModHookEffect effect, int level) {}
    private record Index(Object config, Map<ModHookEffect.Hook, List<Entry>> byHook) {}
    private static final ConcurrentMap<Object, Index> CACHE = new MapMaker().weakKeys().makeMap();

    /** Forget every cached trait index: after a data reload, trait effects are new objects. */
    public static void clearCache() {
        CACHE.clear();
    }

    public static List<Found> find(ItemStack stack, ModHookEffect.Hook hook) {
        if (stack.isEmpty() || !GearHelper.isGear(stack)) return List.of();
        List<TraitInstance> traits = TraitHelper.getTraits(stack);
        if (traits.isEmpty()) return List.of();
        Object config = Config.disabledKey();
        Index index = CACHE.get(traits);
        if (index == null || index.config() != config) {
            index = index(traits, config);
            CACHE.put(traits, index);
        }
        List<Entry> entries = index.byHook().get(hook);
        if (entries == null) return List.of();
        List<Found> out = new ArrayList<>(entries.size());
        for (Entry e : entries) out.add(new Found(e.effect(), e.level(), stack));
        return out;
    }

    private static Index index(List<TraitInstance> traits, Object config) {
        Map<ModHookEffect.Hook, List<Entry>> byHook = new EnumMap<>(ModHookEffect.Hook.class);
        for (TraitInstance instance : traits) {
            if (!instance.isValid()) continue;
            for (TraitEffect effect : instance.getTrait().getEffects()) {
                if (effect instanceof ModHookEffect hookEffect && !Config.disabled(effect)) {
                    byHook.computeIfAbsent(hookEffect.hook(), h -> new ArrayList<>()).add(new Entry(hookEffect, instance.getLevel()));
                }
            }
        }
        return new Index(config, byHook);
    }

    /** Main hand only: weapons and tools. */
    public static List<Found> held(LivingEntity entity, ModHookEffect.Hook hook) {
        return find(entity.getMainHandItem(), hook);
    }

    /** Both hands and armor. */
    public static List<Found> equipped(LivingEntity entity, ModHookEffect.Hook hook) {
        List<Found> out = new ArrayList<>(find(entity.getMainHandItem(), hook));
        out.addAll(find(entity.getOffhandItem(), hook));
        for (EquipmentSlot slot : ARMOR) {
            out.addAll(find(entity.getItemBySlot(slot), hook));
        }
        return out;
    }

    /**
     * Whether the gear is in a hand or an armor slot. Silent Gear's own isEquipped flag depends on the slot number
     * the game passes when ticking the inventory, so this also checks the slots directly.
     */
    public static boolean equipped(LivingEntity entity, ItemStack gear, boolean isEquipped) {
        if (isEquipped) return true;
        if (entity.getMainHandItem() == gear || entity.getOffhandItem() == gear) return true;
        for (EquipmentSlot slot : ARMOR) {
            if (entity.getItemBySlot(slot) == gear) return true;
        }
        return false;
    }

    public static float total(List<Found> found) {
        float sum = 0f;
        for (Found f : found) sum += f.value();
        return sum;
    }
}
