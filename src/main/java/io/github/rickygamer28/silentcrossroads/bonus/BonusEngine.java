package io.github.rickygamer28.silentcrossroads.bonus;

import io.github.rickygamer28.silentcrossroads.Config;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.silentchaos512.gear.api.traits.TraitInstance;
import net.silentchaos512.gear.item.gear.GearArmorItem;
import net.silentchaos512.gear.util.GearHelper;
import net.silentchaos512.gear.util.TraitHelper;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/**
 * Runs alloy set bonuses, coating sets and trait combos (BonusData). Neither is a Silent Gear trait: they are worked out from the
 * gear a player wears and holds whenever they matter, so they never take a trait slot.
 */
public final class BonusEngine {
    private static final EquipmentSlot[] ARMOR = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS,
            EquipmentSlot.FEET};
    private static final String SOAK_KEY = "silentcrossroads_bonus_soak";
    private static final String LIGHTNING_KEY = "silentcrossroads_bonus_lightning";
    private static final List<String> RANDOM_EFFECTS = List.of("minecraft:slowness", "minecraft:weakness",
            "minecraft:poison", "minecraft:wither", "minecraft:blindness", "minecraft:nausea",
            "minecraft:levitation", "minecraft:mining_fatigue");
    private static final Map<String, Optional<Holder<MobEffect>>> EFFECTS = new HashMap<>();

    /** A bonus that is on: scale is 1 for a full set or a held combo, a quarter per piece for an armor combo. */
    private record Active(Bonus bonus, float scale, List<ItemStack> gear, String combo) {
        Active(Bonus bonus, float scale, List<ItemStack> gear) {
            this(bonus, scale, gear, null);
        }
    }

    private BonusEngine() {}

    // ------------------------------------------------------------------ what's on

    private static List<Active> active(LivingEntity entity) {
        // every hit on every mob comes here: most wear and hold no Silent Gear gear at all, so stop at once
        if (!wearsOrHoldsGear(entity)) return List.of();
        List<Active> out = new ArrayList<>();
        if (Config.get(Config.SET_BONUSES)) {
            String alloy = null;
            List<ItemStack> pieces = new ArrayList<>(4);
            for (EquipmentSlot slot : ARMOR) {
                ItemStack stack = entity.getItemBySlot(slot);
                String a = AlloyGear.setMaterial(stack);
                if (a == null || (alloy != null && !alloy.equals(a))) {
                    alloy = null;
                    break;
                }
                alloy = a;
                pieces.add(stack);
            }
            BonusData.SetBonus set = alloy == null ? null : BonusData.SETS.get(alloy);
            if (set != null) {
                for (Bonus b : set.bonuses()) out.add(new Active(b, 1f, pieces));
            }
            // four coatings of the same spirit or primal crystal, whatever the plates are made of
            String coat = null;
            List<ItemStack> coated = new ArrayList<>(4);
            for (EquipmentSlot slot : ARMOR) {
                ItemStack stack = entity.getItemBySlot(slot);
                String c = AlloyGear.coatingMaterial(stack);
                if (c == null || !BonusData.COAT_SETS.containsKey(c) || (coat != null && !coat.equals(c))) {
                    coat = null;
                    break;
                }
                coat = c;
                coated.add(stack);
            }
            if (coat != null) {
                for (Bonus b : BonusData.COAT_SETS.get(coat)) out.add(new Active(b, 1f, coated));
            }
        }
        if (Config.get(Config.TRAIT_COMBOS)) {
            ItemStack held = entity.getMainHandItem();
            Set<ResourceLocation> heldTraits = traitIds(held);
            List<ItemStack> armor = new ArrayList<>(4);
            List<Set<ResourceLocation>> armorTraits = new ArrayList<>(4);
            for (EquipmentSlot slot : ARMOR) {
                ItemStack stack = entity.getItemBySlot(slot);
                Set<ResourceLocation> ids = traitIds(stack);
                if (!ids.isEmpty()) {
                    armor.add(stack);
                    armorTraits.add(ids);
                }
            }
            for (BonusData.Combo combo : BonusData.COMBOS) {
                if (!combo.worn()) {
                    if (heldTraits.contains(combo.traitA()) && heldTraits.contains(combo.traitB())) {
                        for (Bonus b : combo.bonuses()) out.add(new Active(b, 1f, List.of(held), combo.id()));
                    }
                    continue;
                }
                List<ItemStack> pieces = new ArrayList<>(4);
                for (int i = 0; i < armor.size(); i++) {
                    if (armorTraits.get(i).contains(combo.traitA()) && armorTraits.get(i).contains(combo.traitB())) {
                        pieces.add(armor.get(i));
                    }
                }
                if (!pieces.isEmpty()) {
                    for (Bonus b : combo.bonuses()) out.add(new Active(b, pieces.size() / 4f, pieces, combo.id()));
                }
            }
        }
        return out;
    }

    /** Any Silent Gear armor worn, or Silent Gear gear in the main hand (set bonuses and trait combos need one). */
    private static boolean wearsOrHoldsGear(LivingEntity entity) {
        for (EquipmentSlot slot : ARMOR) {
            ItemStack stack = entity.getItemBySlot(slot);
            if (!stack.isEmpty() && GearHelper.isGear(stack)) return true;
        }
        ItemStack held = entity.getMainHandItem();
        return !held.isEmpty() && GearHelper.isGear(held);
    }

    /**
     * The first time a combo is on, its advancement (silentcrossroads:combos/&lt;id&gt;, hidden until then) is awarded:
     * a toast, and the Trait Combos tab fills in.
     */
    public static void foundCombo(net.minecraft.server.level.ServerPlayer player, String id) {
        var holder = player.server.getAdvancements().get(io.github.rickygamer28.silentcrossroads.SilentCrossroads.id("combos/" + id));
        if (holder == null) return;
        var advancements = player.getAdvancements();
        if (!advancements.getOrStartProgress(holder).isDone()) advancements.award(holder, "found");
    }

    private static final java.util.Set<String> ALLOY_IDS = io.github.rickygamer28.silentcrossroads.AlloyData.ALLOYS.stream()
            .map(io.github.rickygamer28.silentcrossroads.AlloyData.Entry::id).collect(java.util.stream.Collectors.toSet());

    /**
     * The material of a full set of armor (all four plates the same) that has a set bonus, or null. Set bonuses
     * switched off in the config still count: the advancement is about the armor.
     */
    public static String fullSet(LivingEntity entity) {
        String set = null;
        for (EquipmentSlot slot : ARMOR) {
            String a = AlloyGear.setMaterial(entity.getItemBySlot(slot));
            if (a == null || (set != null && !set.equals(a))) return null;
            set = a;
        }
        return set != null && BonusData.SETS.containsKey(set) ? set : null;
    }

    /** Progression advancements (tools/guide.py, progress_advancements): a full alloy set, a full metal or gem set. */
    public static void awardFullSet(net.minecraft.server.level.ServerPlayer player) {
        String set = fullSet(player);
        if (set == null) return;
        award(player, fullSetAdvancement(set), "worn");
    }

    /** Which full-set advancement a set's material earns: an alloy's, or a hard metal's or gem's. */
    public static String fullSetAdvancement(String set) {
        return ALLOY_IDS.contains(set) ? "progress/full_alloy_set" : "progress/full_metal_set";
    }

    static void award(net.minecraft.server.level.ServerPlayer player, String path, String criterion) {
        var holder = player.server.getAdvancements().get(io.github.rickygamer28.silentcrossroads.SilentCrossroads.id(path));
        if (holder == null) return;
        var advancements = player.getAdvancements();
        if (!advancements.getOrStartProgress(holder).isDone()) advancements.award(holder, criterion);
    }

    /** How many bonus effects are on for this entity (the server self-test, BonusCheck). */
    static int activeCount(LivingEntity entity) {
        return active(entity).size();
    }

    /** How many set and coating bonus effects are on (trait combos left out), for the server self-test. */
    static int activeSetCount(LivingEntity entity) {
        return (int) active(entity).stream().filter(a -> a.combo() == null).count();
    }

    private static Set<ResourceLocation> traitIds(ItemStack stack) {
        if (stack.isEmpty() || !GearHelper.isGear(stack)) return Set.of();
        List<TraitInstance> traits = TraitHelper.getTraits(stack);
        if (traits.isEmpty()) return Set.of();
        Set<ResourceLocation> ids = new HashSet<>();
        for (TraitInstance t : traits) {
            if (t.isValid()) ids.add(t.getTraitId());
        }
        return ids;
    }

    // ------------------------------------------------------------------ hits

    @SubscribeEvent(priority = EventPriority.LOW)
    public static void onIncomingDamage(LivingIncomingDamageEvent event) {
        LivingEntity victim = event.getEntity();
        Level level = victim.level();
        if (level.isClientSide) return;
        DamageSource source = event.getSource();
        boolean thorns = source.is(DamageTypes.THORNS);
        LivingEntity attacker = source.getEntity() instanceof LivingEntity l && l != victim ? l : null;

        // the attacker's bonuses: more damage, effects on the target, life steal
        if (attacker != null && !thorns) {
            boolean melee = source.getDirectEntity() == attacker;
            float multiplier = 1f;
            float steal = 0f;
            for (Active a : active(attacker)) {
                Bonus b = a.bonus();
                switch (b.kind()) {
                    case DAMAGE -> {
                        if (targetMatches(b.filter(), victim, level)) {
                            multiplier += b.value() * a.scale() * (float) Config.get(Config.DAMAGE_BONUS);
                        }
                    }
                    case CRIT -> {
                        if (roll(attacker, b.chance() * a.scale())) multiplier += b.value();
                    }
                    case TARGET_EFFECT -> {
                        if (melee && roll(attacker, chance(b, a))) give(victim, b.effect(), b.seconds(), b.amp());
                    }
                    case LIFESTEAL -> {
                        if (melee) steal += b.value() * a.scale();
                    }
                    default -> {}
                }
            }
            if (multiplier != 1f) event.setAmount(event.getAmount() * multiplier);
            if (steal > 0f) attacker.heal(event.getAmount() * Math.min(0.5f, steal));
        }

        // the victim's bonuses: dodges, less damage, and what happens to the attacker
        List<Active> defense = active(victim);
        if (defense.isEmpty()) return;
        float reductionScale = (float) Config.get(Config.DAMAGE_REDUCTION);
        float reduce = 0f;
        for (Active a : defense) {
            Bonus b = a.bonus();
            if (b.kind() == Bonus.Kind.DODGE && sourceMatches(b.filter(), source)
                    && roll(victim, Math.min(0.6f, b.chance() * a.scale() * reductionScale))) {
                event.setCanceled(true);
                return;
            }
            if (b.kind() == Bonus.Kind.REDUCE && sourceMatches(b.filter(), source)) {
                reduce += b.value() * a.scale() * reductionScale;
            }
        }
        float amount = event.getAmount() * (1f - Math.min(0.8f, reduce));
        long now = level.getGameTime();
        for (Active a : defense) {
            Bonus b = a.bonus();
            if (b.kind() == Bonus.Kind.SOAK && now >= victim.getPersistentData().getLong(SOAK_KEY)) {
                amount *= 1f - Math.min(0.9f, b.value() * a.scale());
                victim.getPersistentData().putLong(SOAK_KEY, now + b.seconds() * 20L);
            }
        }
        event.setAmount(amount);
        if (attacker == null || thorns || !attacker.isAlive()) return;
        for (Active a : defense) {
            Bonus b = a.bonus();
            switch (b.kind()) {
                case REFLECT -> {
                    float back = amount * b.value() * a.scale();
                    if (back > 0f) attacker.hurt(victim.damageSources().thorns(victim), back);
                }
                case IGNITE_ATTACKER -> attacker.igniteForSeconds(Math.max(1f, b.seconds() * a.scale()));
                case ATTACKER_EFFECT -> {
                    if (roll(victim, chance(b, a))) give(attacker, b.effect(), b.seconds(), b.amp());
                }
                case RANDOM_ATTACKER_EFFECT -> {
                    if (roll(victim, b.chance() * a.scale())) {
                        give(attacker, RANDOM_EFFECTS.get(victim.getRandom().nextInt(RANDOM_EFFECTS.size())), b.seconds(), 0);
                    }
                }
                case LIGHTNING -> {
                    if (now >= victim.getPersistentData().getLong(LIGHTNING_KEY) && roll(victim, b.chance() * a.scale())
                            && level instanceof ServerLevel server) {
                        LightningBolt bolt = EntityType.LIGHTNING_BOLT.create(server);
                        if (bolt != null) {
                            bolt.moveTo(attacker.position());
                            server.addFreshEntity(bolt);
                            victim.getPersistentData().putLong(LIGHTNING_KEY, now + b.seconds() * 20L);
                        }
                    }
                }
                default -> {}
            }
        }
    }

    /** Effect kinds: 0 means always; armor combos scale their chance with the pieces that have them. */
    private static float chance(Bonus b, Active a) {
        return (b.chance() <= 0f ? 1f : b.chance()) * a.scale();
    }

    private static boolean roll(LivingEntity entity, float chance) {
        return chance > 0f && (chance >= 1f || entity.getRandom().nextFloat() < chance);
    }

    private static boolean sourceMatches(String filter, DamageSource source) {
        return switch (filter) {
            case "" -> true;
            case "magic" -> source.is(DamageTypeTags.WITCH_RESISTANT_TO);
            case "fire" -> source.is(DamageTypeTags.IS_FIRE);
            case "explosion" -> source.is(DamageTypeTags.IS_EXPLOSION);
            case "fall" -> source.is(DamageTypeTags.IS_FALL);
            case "projectile" -> source.is(DamageTypeTags.IS_PROJECTILE);
            default -> false;
        };
    }

    private static boolean targetMatches(String filter, LivingEntity target, Level level) {
        return switch (filter) {
            case "" -> true;
            case "undead" -> target.getType().is(EntityTypeTags.UNDEAD);
            case "burning" -> target.isOnFire();
            case "night" -> !level.isDay();
            case "full_health" -> target.getHealth() >= target.getMaxHealth();
            default -> false;
        };
    }

    private static boolean whenOn(String filter, Player player) {
        return switch (filter) {
            case "" -> true;
            case "low_health" -> player.getHealth() < player.getMaxHealth() / 2f;
            case "night" -> !player.level().isDay();
            case "in_water" -> player.isInWater();
            default -> false;
        };
    }

    private static Optional<Holder<MobEffect>> effect(String id) {
        return EFFECTS.computeIfAbsent(id, k -> {
            ResourceLocation rl = ResourceLocation.tryParse(k);
            return rl == null ? Optional.empty() : BuiltInRegistries.MOB_EFFECT.getHolder(rl).map(h -> (Holder<MobEffect>) h);
        });
    }

    private static void give(LivingEntity entity, String id, int seconds, int amp) {
        effect(id).ifPresent(e -> entity.addEffect(new MobEffectInstance(e, Math.max(1, seconds) * 20, amp)));
    }

    // ------------------------------------------------------------------ every second: potion effects and repair

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        Player player = event.getEntity();
        if (player.level().isClientSide || player.tickCount % 20 != 0) return;
        if (player instanceof net.minecraft.server.level.ServerPlayer sp) awardFullSet(sp);
        List<Active> active = active(player);
        if (active.isEmpty()) return;
        if (player instanceof net.minecraft.server.level.ServerPlayer sp) {
            for (Active a : active) {
                if (a.combo() != null) foundCombo(sp, a.combo());
            }
        }
        long second = player.tickCount / 20;
        double repairSpeed = Config.get(Config.REPAIR_SPEED);
        for (Active a : active) {
            Bonus b = a.bonus();
            switch (b.kind()) {
                case POTION -> {
                    // an armor combo needs two pieces for a potion effect
                    if (a.scale() >= 0.5f && whenOn(b.filter(), player)) {
                        // night vision under 10 s flickers, so it is topped up well before that
                        int ticks = "minecraft:night_vision".equals(b.effect()) ? 300 : 60;
                        effect(b.effect()).ifPresent(e ->
                                player.addEffect(new MobEffectInstance(e, ticks, b.amp(), true, false, true)));
                    }
                }
                case REPAIR -> {
                    long every = Math.max(1, Math.round(b.seconds() / repairSpeed));
                    if (second % every == 0) {
                        for (ItemStack gear : a.gear()) {
                            if (gear.isDamaged()) gear.setDamageValue(Math.max(0, gear.getDamageValue() - (int) b.value()));
                        }
                    }
                }
                default -> {}
            }
        }
    }

    // ------------------------------------------------------------------ tooltips

    @SubscribeEvent
    public static void onTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (stack.isEmpty() || !GearHelper.isGear(stack)) return;
        List<Component> tip = event.getToolTip();
        if (Config.get(Config.SET_BONUSES) && stack.getItem() instanceof GearArmorItem) {
            String alloy = AlloyGear.setMaterial(stack);
            BonusData.SetBonus set = alloy == null ? null : BonusData.SETS.get(alloy);
            if (set != null) {
                int worn = 0;
                Player player = event.getEntity();
                if (player != null) {
                    for (EquipmentSlot slot : ARMOR) {
                        if (alloy.equals(AlloyGear.setMaterial(player.getItemBySlot(slot)))) worn++;
                    }
                }
                tip.add(Component.translatable("set.silentcrossroads.title",
                        Component.translatable("material.silentcrossroads." + alloy), worn).withStyle(ChatFormatting.GOLD));
                ChatFormatting style = worn == 4 ? ChatFormatting.YELLOW : ChatFormatting.GRAY;
                for (BonusData.Half half : set.halves()) {
                    tip.add(Component.literal("  ").append(Component.translatable("set.silentcrossroads.half",
                            Component.translatable("set.silentcrossroads.half." + half.id()),
                            Component.translatable("enchantment.level." + half.level()),
                            Component.translatable("set.silentcrossroads.half." + half.id() + "." + half.level())))
                            .withStyle(style));
                }
            }
        }
        if (Config.get(Config.SET_BONUSES) && stack.getItem() instanceof GearArmorItem) {
            String coat = AlloyGear.coatingMaterial(stack);
            if (coat != null && BonusData.COAT_SETS.containsKey(coat)) {
                int worn = 0;
                Player player = event.getEntity();
                if (player != null) {
                    for (EquipmentSlot slot : ARMOR) {
                        if (coat.equals(AlloyGear.coatingMaterial(player.getItemBySlot(slot)))) worn++;
                    }
                }
                tip.add(Component.translatable("coat.silentcrossroads.title",
                        Component.translatable("material.silentcrossroads." + coat), worn).withStyle(ChatFormatting.LIGHT_PURPLE));
                tip.add(Component.literal("  ").append(Component.translatable("coat.silentcrossroads." + coat))
                        .withStyle(worn == 4 ? ChatFormatting.YELLOW : ChatFormatting.GRAY));
            }
        }
        if (Config.get(Config.TRAIT_COMBOS)) {
            Set<ResourceLocation> ids = traitIds(stack);
            boolean armor = stack.getItem() instanceof GearArmorItem;
            for (BonusData.Combo combo : BonusData.COMBOS) {
                if (!ids.contains(combo.traitA()) || !ids.contains(combo.traitB())) continue;
                if (combo.worn() != armor) continue;  // held combos on held gear, worn ones on armor
                tip.add(Component.translatable("combo.silentcrossroads.line",
                        Component.translatable("combo.silentcrossroads." + combo.id())).withStyle(ChatFormatting.AQUA));
                tip.add(Component.literal("  ").append(Component.translatable("combo.silentcrossroads.desc",
                        Component.translatable("combo.silentcrossroads." + combo.id() + ".desc"),
                        traitName(combo.traitA()), traitName(combo.traitB()))).withStyle(ChatFormatting.DARK_AQUA));
            }
        }
    }

    private static Component traitName(ResourceLocation id) {
        return Component.translatable("trait." + id.getNamespace() + "." + id.getPath());
    }
}
