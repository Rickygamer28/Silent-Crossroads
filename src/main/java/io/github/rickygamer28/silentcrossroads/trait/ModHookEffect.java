package io.github.rickygamer28.silentcrossroads.trait;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.github.rickygamer28.silentcrossroads.Config;
import io.github.rickygamer28.silentcrossroads.compat.ModApis;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.silentchaos512.gear.api.traits.TraitActionContext;
import net.silentchaos512.gear.api.traits.TraitEffect;
import net.silentchaos512.gear.api.traits.TraitEffectType;
import net.silentchaos512.gear.api.traits.TraitInstance;
import net.silentchaos512.gear.gear.trait.Trait;
import net.silentchaos512.gear.util.TraitHelper;

import java.util.Collection;
import java.util.List;
import java.util.Locale;
import java.util.Optional;

/**
 * Traits that hook into another mod or into game events. {@link #hook} picks the behaviour; the other fields are
 * its numbers. Hooks that need a game event (kills, block drops, jumps...) are handled in {@link TraitEvents}; the
 * rest happen here. Anything that calls another mod goes through {@link ModApis}, which does nothing when that mod
 * isn't installed.
 */
public class ModHookEffect extends TraitEffect {
    public static final MapCodec<ModHookEffect> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Hook.CODEC.fieldOf("hook").forGetter(ModHookEffect::hook),
            Codec.FLOAT.optionalFieldOf("value_per_level", 0f).forGetter(ModHookEffect::value),
            Codec.FLOAT.optionalFieldOf("amount", 0f).forGetter(ModHookEffect::amount),
            Codec.INT.optionalFieldOf("cost", 0).forGetter(ModHookEffect::cost),
            Codec.INT.optionalFieldOf("interval_seconds", 0).forGetter(ModHookEffect::interval),
            BuiltInRegistries.MOB_EFFECT.holderByNameCodec().optionalFieldOf("effect").forGetter(e -> e.effect),
            Codec.STRING.listOf().optionalFieldOf("ids", List.of()).forGetter(ModHookEffect::ids)
    ).apply(i, ModHookEffect::new));
    public static final StreamCodec<RegistryFriendlyByteBuf, ModHookEffect> STREAM_CODEC =
            ByteBufCodecs.fromCodecWithRegistries(CODEC.codec());

    private static final String OVERCHARGE_KEY = "silentcrossroads_overcharge";
    private static final String SPELL_KEY = "silentcrossroads_spellbound";
    private static final String STRIKE_KEY = "silentcrossroads_dragon_strike";
    private static final String INFLICT_TYPE = "silentcrossroads_inflictor_type";
    public static final String GRIEVOUS_KEY = "silentcrossroads_grievous_until";
    /** Feeding Frenzy: hits on this target so far, and the game time the streak lapses. */
    public static final String FRENZY_STACKS = "silentcrossroads_frenzy_stacks";
    /** Static Discharge: hits since the last shock. */
    private static final String DISCHARGE_HITS = "silentcrossroads_discharge_hits";
    private static final int DISCHARGE_EVERY = 8;
    private static final String BLAST_HITS = "silentcrossroads_blast_hits";
    /** Life Tithe: the game tick it was last paid in (one price per swing, however many mobs a sweep hits). */
    private static final String TITHE_PAID = "silentcrossroads_tithe_paid";

    /** Whether an area effect may hit this mob: never players, anyone's pets, villagers and other NPCs, or armor stands. */
    /** Whether an area effect may touch this entity: never players, armor stands, villagers and other NPCs, or pets. */
    public static boolean spareable(LivingEntity near, Player player) {
        if (near instanceof Player || near instanceof net.minecraft.world.entity.decoration.ArmorStand) return false;
        if (near instanceof net.minecraft.world.entity.npc.Npc) return false;
        return !(near instanceof net.minecraft.world.entity.OwnableEntity pet && pet.getOwnerUUID() != null);
    }
    public static final String FRENZY_UNTIL = "silentcrossroads_frenzy_until";
    private static final int FRENZY_MAX = 5;
    private static final int FRENZY_WINDOW_TICKS = 60;
    private static final String INFLICT_TIME = "silentcrossroads_inflictor_time";
    public static final String BOND_KEY = "silentcrossroads_bond";
    /** Uses per bond step, and the bonus each step gives. */
    public static final int BOND_USES = 200;
    public static final float BOND_STEP = 0.02f;

    /** 0 for new gear, 1 for gear about to break. */
    public static float wornFraction(ItemStack gear) {
        int max = gear.getMaxDamage();
        return max <= 0 ? 0f : Math.min(1f, gear.getDamageValue() / (float) max);
    }

    /** Bond steps this gear has earned, capped at 5 per trait level. */
    public static int bondSteps(ItemStack gear, int level) {
        net.minecraft.world.item.component.CustomData data = gear.get(net.minecraft.core.component.DataComponents.CUSTOM_DATA);
        int uses = data == null ? 0 : data.copyTag().getInt(BOND_KEY);
        return Math.min(5 * Math.max(1, level), uses / BOND_USES);
    }

    private final Hook hook;
    private final float value;
    private final float amount;
    private final int cost;
    private final int interval;
    private final Optional<Holder<MobEffect>> effect;
    private final List<String> ids;

    public ModHookEffect(Hook hook, float value, float amount, int cost, int interval,
                         Optional<Holder<MobEffect>> effect, List<String> ids) {
        this.hook = hook;
        this.value = value;
        this.amount = amount;
        this.cost = cost;
        this.interval = interval;
        this.effect = effect;
        this.ids = ids;
    }

    public Hook hook() { return hook; }
    public float value() { return value; }
    public float amount() { return amount; }
    public int cost() { return cost; }
    public int interval() { return interval; }
    public Optional<Holder<MobEffect>> effect() { return effect; }
    public List<String> ids() { return ids; }

    @Override
    public TraitEffectType<?> type() {
        return SilentCrossroadsTraits.MOD_HOOK.get();
    }

    // ------------------------------------------------------------------ every tick while in the inventory

    @Override
    public void onUpdate(TraitActionContext context, boolean isEquipped) {
        Player player = context.player();
        ItemStack gear = context.gear();
        if (player == null || player.level().isClientSide || Config.disabled(this)) return;
        Level level = player.level();
        int lvl = Math.max(1, context.traitLevel());
        boolean second = player.tickCount % 20 == 0;
        final boolean equipped = TraitScan.equipped(player, gear, isEquipped);
        switch (hook) {
            case ENERGY_STORAGE -> {
                if (second && amount > 0) {
                    GearEnergy.receive(gear, (int) Math.round(amount * lvl * Config.get(Config.ENERGY_RECHARGE)));
                }
            }
            case SOLAR_CHARGE -> {
                // recharges only under open sky in daylight and dry weather
                if (second && amount > 0 && level.isDay() && !level.isRaining()
                        && level.canSeeSky(player.blockPosition().above())) {
                    GearEnergy.receive(gear, (int) Math.round(amount * lvl * Config.get(Config.ENERGY_RECHARGE)));
                }
            }
            case ENERGY_EFFECT -> {
                if (second && equipped && effect.isPresent() && GearEnergy.spend(gear, energyCost(cost))) {
                    // always level I: the trait level buys more stored energy, not Speed or Jump Boost IV
                    player.addEffect(new MobEffectInstance(effect.get(), 60, 0, true, false, true));
                }
            }
            case AURA_REPAIR -> {
                if (!gear.isDamaged() || player.tickCount % every(lvl) != 0) return;
                BlockPos pos = player.blockPosition();
                if (ModApis.Thaumaturge.drainVis(level, pos, cost) >= cost * 0.99f) {
                    repair(gear, Math.max(1, Math.round(value)));
                    if (amount > 0) ModApis.Thaumaturge.addFlux(level, pos, amount);
                }
            }
            case NATURES_AURA -> {
                // Nature's Aura: repairs by drawing aura from the area (one cost's worth per repair)
                if (!gear.isDamaged() || player.tickCount % every(lvl) != 0) return;
                int want = Math.max(1, Math.round(cost));
                if (ModApis.NaturesAura.drainAura(level, player.blockPosition(), want) >= want) {
                    repair(gear, Math.max(1, Math.round(value)));
                }
            }
            case EMC_REPAIR -> {
                if (!gear.isDamaged() || player.tickCount % every(1) != 0) return;
                if (ModApis.ProjectE.drainKleinStars(player, (long) cost * lvl) >= (long) cost * lvl) {
                    repair(gear, lvl);
                }
            }
            case AUREAL_REGEN -> {
                if (equipped && player.tickCount % every(lvl) == 0) ModApis.ForbiddenArcanus.addAureal(player, 1);
            }
            case CONSTELLATION -> {
                if (!second || !equipped) return;
                ModApis.AstralSorcery.attunedEffect(player).ifPresent(holder ->
                        player.addEffect(new MobEffectInstance(holder, 60, lvl - 1, true, false, true)));
            }
            case MIMIC -> forEachMimicked(context, (other, ctx) -> other.onUpdate(ctx, equipped));
            case WARD_SHELL -> {
                if (!second || !equipped) return;
                int quiet = player.tickCount - player.getLastHurtByMobTimestamp();
                float cap = value * lvl;
                if (quiet > interval * 20 && player.getAbsorptionAmount() < cap) {
                    player.setAbsorptionAmount(Math.min(cap, player.getAbsorptionAmount() + 1f));
                }
            }
            case XP_MEND -> {
                if (!gear.isDamaged() || player.tickCount % (Math.max(1, interval) * 20) != 0) return;
                if (player.totalExperience <= 0 && player.experienceLevel <= 0) return;
                player.giveExperiencePoints(-1);
                repair(gear, Math.min(gear.getDamageValue(), Math.max(1, Math.round(amount * lvl))));
            }
            case MANA_MEND -> {
                if (!gear.isDamaged() || player.tickCount % (Math.max(1, interval) * 20) != 0) return;
                int points = Math.min(gear.getDamageValue(), Math.max(1, Math.round(value * lvl)));
                if (ModApis.Botania.requestMana(gear, player, cost * points)) repair(gear, points);
            }
        }
    }

    private int every(int level) {
        return Math.max(20, (int) (interval * 20 / Math.max(1, level) / Config.get(Config.REPAIR_SPEED)));
    }

    static int energyCost(int base) {
        return (int) Math.round(base * Config.get(Config.ENERGY_COST));
    }

    static float damageBonus() {
        return (float) Config.get(Config.DAMAGE_BONUS);
    }

    private static void repair(ItemStack gear, int points) {
        gear.setDamageValue(Math.max(0, gear.getDamageValue() - points));
    }

    // ------------------------------------------------------------------ hitting

    @Override
    public float onAttackEntity(TraitActionContext context, LivingEntity target, float baseValue) {
        Player player = context.player();
        if (player == null || player.level().isClientSide || Config.disabled(this)) return baseValue;
        int lvl = Math.max(1, context.traitLevel());
        ItemStack gear = context.gear();
        return switch (hook) {
            case ENERGY_STRIKE -> {
                if (!GearEnergy.spend(gear, energyCost(cost))) yield baseValue;
                if (amount > 0) target.igniteForSeconds(amount * lvl);
                yield baseValue * (1f + value * lvl * damageBonus());
            }
            case AUREAL_STRIKE -> ModApis.ForbiddenArcanus.spendAureal(player, cost)
                    ? baseValue * (1f + value * lvl * damageBonus()) : baseValue;
            case OVERCHARGE -> {
                // every Nth swing hits harder; the other mobs a sweep hits share that swing's charge
                CompoundTag data = player.getPersistentData();
                boolean charged;
                if (firstHitOfSwing(player, OVERCHARGE_KEY)) {
                    int hits = data.getInt(OVERCHARGE_KEY) + 1;
                    int every = Math.max(2, Math.round(amount));
                    data.putInt(OVERCHARGE_KEY, hits % every);
                    charged = hits >= every;
                    data.putBoolean(OVERCHARGE_KEY + "_charged", charged);
                } else {
                    charged = data.getBoolean(OVERCHARGE_KEY + "_charged");
                }
                yield charged ? baseValue * (1f + value * lvl * damageBonus()) : baseValue;
            }
            case SPELLBOUND -> {
                CompoundTag data = player.getPersistentData();
                long now = player.level().getGameTime();
                long cooldown = Math.max(10, interval * 20L - (lvl - 1) * 10L);
                if (now - data.getLong(SPELL_KEY) >= cooldown
                        && ModApis.ArsNouveau.castOffhandSpell(player, target)) {
                    data.putLong(SPELL_KEY, now);
                }
                yield baseValue;
            }
            case DRAGON_STRIKE -> {
                CompoundTag data = player.getPersistentData();
                long now = player.level().getGameTime();
                if (now - data.getLong(STRIKE_KEY) < Math.max(20, interval * 20L)) yield baseValue;
                data.putLong(STRIKE_KEY, now);
                String element = ids.isEmpty() ? "fire" : ids.get(0);
                switch (element) {
                    case "ice" -> {
                        target.setTicksFrozen(target.getTicksRequiredToFreeze() + 60 * lvl);
                        Holder<MobEffect> frozen = BuiltInRegistries.MOB_EFFECT
                                .getHolder(ResourceLocation.parse("iceandfire:frozen")).map(h -> (Holder<MobEffect>) h)
                                .orElse(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN);
                        target.addEffect(new MobEffectInstance(frozen, 40 * lvl, 2), player);
                    }
                    case "lightning" -> {
                        if (player.level() instanceof ServerLevel level) {
                            net.minecraft.world.entity.LightningBolt bolt =
                                    net.minecraft.world.entity.EntityType.LIGHTNING_BOLT.create(level);
                            if (bolt != null) {
                                bolt.moveTo(target.position());
                                bolt.setVisualOnly(true);
                                level.addFreshEntity(bolt);
                            }
                        }
                    }
                    default -> target.igniteForSeconds(4f * lvl);
                }
                if (cost > 0) gear.hurtAndBreak(cost, player, net.minecraft.world.entity.EquipmentSlot.MAINHAND);
                yield baseValue * (1f + value * lvl * damageBonus());
            }
            case BONDED -> baseValue * (1f + BOND_STEP * bondSteps(gear, lvl) * damageBonus());
            case ZANITE -> baseValue * (1f + value * lvl * wornFraction(gear) * damageBonus());
            case SKYJADE -> baseValue * (1f + value * lvl * (1f - wornFraction(gear)) * damageBonus());
            case LIFE_TITHE -> {
                // Neo Vitae: pay a little life for the hit, only while above half health. A sweep hits several mobs in
                // the same tick: the price is paid once and every mob it hits gets the bonus
                CompoundTag data = player.getPersistentData();
                long now = player.level().getGameTime();
                if (!data.contains(TITHE_PAID) || data.getLong(TITHE_PAID) != now) {  // game time can be 0
                    if (player.getHealth() - amount < player.getMaxHealth() / 2f || player.isCreative()) yield baseValue;
                    player.setHealth(player.getHealth() - amount);
                    data.putLong(TITHE_PAID, now);
                }
                yield baseValue * (1f + value * lvl * damageBonus());
            }
            case DEEP_FREEZE -> {
                target.setTicksFrozen(Math.max(target.getTicksFrozen(), target.getTicksRequiredToFreeze() + 40 * lvl));
                yield baseValue;
            }
            case LUCKY_STRIKE -> player.getRandom().nextFloat() < value * lvl
                    ? baseValue * (1f + amount * (float) Config.get(Config.DAMAGE_BONUS)) : baseValue;
            case GRIEVOUS -> {
                target.getPersistentData().putLong(GRIEVOUS_KEY, player.level().getGameTime() + interval * 20L * lvl);
                yield baseValue;
            }
            case STATIC_DISCHARGE -> {
                // every 8th swing with the gear shocks the enemies around the target (never players or your pets); the
                // other mobs a sweep hits don't count as swings
                if (!firstHitOfSwing(player, DISCHARGE_HITS)) yield baseValue;
                CompoundTag data = player.getPersistentData();
                int hits = data.getInt(DISCHARGE_HITS) + 1;
                if (hits >= DISCHARGE_EVERY) {
                    hits = 0;
                    for (LivingEntity near : player.level().getEntitiesOfClass(LivingEntity.class, target.getBoundingBox().inflate(3))) {
                        if (near == target || near == player || !spareable(near, player)) continue;
                        near.hurt(player.level().damageSources().lightningBolt(), value * lvl * damageBonus());
                    }
                }
                data.putInt(DISCHARGE_HITS, hits);
                yield baseValue;
            }
            case CANNON_BLAST -> {
                // Create Big Cannons: every Nth swing with the gear bursts like a shell round the target (enemies only,
                // no block damage); the other mobs a sweep hits don't count as swings
                if (!firstHitOfSwing(player, BLAST_HITS)) yield baseValue;
                CompoundTag data = player.getPersistentData();
                int hits = data.getInt(BLAST_HITS) + 1;
                int every = Math.max(2, Math.round(amount));
                if (hits >= every) {
                    hits = 0;
                    if (player.level() instanceof net.minecraft.server.level.ServerLevel server) {
                        server.sendParticles(net.minecraft.core.particles.ParticleTypes.EXPLOSION, target.getX(),
                                target.getY(0.5), target.getZ(), 1, 0, 0, 0, 0);
                        server.playSound(null, target.blockPosition(), net.minecraft.sounds.SoundEvents.GENERIC_EXPLODE.value(),
                                net.minecraft.sounds.SoundSource.PLAYERS, 0.6f, 1.2f);
                    }
                    for (LivingEntity near : player.level().getEntitiesOfClass(LivingEntity.class, target.getBoundingBox().inflate(3))) {
                        if (near == target || near == player || !spareable(near, player)) continue;
                        near.hurt(player.level().damageSources().explosion(null, null), value * lvl * damageBonus());  // no attacker: no hit traits again
                        double dx = near.getX() - target.getX(), dz = near.getZ() - target.getZ();
                        double len = Math.max(0.1, Math.sqrt(dx * dx + dz * dz));
                        near.push(dx / len * 0.6, 0.25, dz / len * 0.6);
                        near.hurtMarked = true;
                    }
                }
                data.putInt(BLAST_HITS, hits);
                yield baseValue;
            }
            case CHAMPION_BANE -> isChampion(target) ? baseValue * (1f + value * lvl * damageBonus()) : baseValue;
            case ZERO_G -> {
                // Ad Astra's ostrum: the target floats up off the ground for a moment (Levitation)
                int ticks = Math.max(1, Math.round(value * lvl * 20));
                target.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                        net.minecraft.world.effect.MobEffects.LEVITATION, ticks, 0), player);
                yield baseValue;
            }
            case KINDLING -> {
                // a burning target spreads its fire to the mobs around it
                if (target.isOnFire()) {
                    for (LivingEntity near : player.level().getEntitiesOfClass(LivingEntity.class, target.getBoundingBox().inflate(2.5))) {
                        if (near == target || near == player || !spareable(near, player)) continue;
                        near.igniteForSeconds(3f * lvl);
                    }
                }
                yield baseValue;
            }
            case DISPEL -> {
                if (player.getRandom().nextFloat() < value * lvl) {
                    List<MobEffectInstance> good = target.getActiveEffects().stream()
                            .filter(e -> e.getEffect().value().isBeneficial()).toList();
                    if (!good.isEmpty()) target.removeEffect(good.get(player.getRandom().nextInt(good.size())).getEffect());
                }
                yield baseValue;
            }
            case ANTLER_CHARGE -> {
                // a sprinting hit throws the target back, like a charging deer
                if (player.isSprinting()) {
                    float yaw = player.getYRot() * ((float) Math.PI / 180F);
                    target.knockback(value * lvl, net.minecraft.util.Mth.sin(yaw), -net.minecraft.util.Mth.cos(yaw));
                }
                yield baseValue;
            }
            case FEEDING_FRENZY -> {
                // each hit on the same target within 3 seconds of the last adds a step, up to 5; the first hit adds none
                CompoundTag data = target.getPersistentData();
                long now = player.level().getGameTime();
                int stacks = data.getLong(FRENZY_UNTIL) >= now ? Math.min(FRENZY_MAX, data.getInt(FRENZY_STACKS) + 1) : 1;
                data.putInt(FRENZY_STACKS, stacks);
                data.putLong(FRENZY_UNTIL, now + FRENZY_WINDOW_TICKS);
                yield baseValue * (1f + value * lvl * (stacks - 1) * damageBonus());
            }
            case BLOOD_PRICE -> {
                if (player.getFoodData().getFoodLevel() <= 6) yield baseValue;
                player.causeFoodExhaustion(amount);
                yield baseValue * (1f + value * lvl * damageBonus());
            }
            case PRIMAL_ASPECTS -> {
                if (!ids.isEmpty()) {
                    String id = ids.get(player.getRandom().nextInt(ids.size()));
                    BuiltInRegistries.MOB_EFFECT.getHolder(ResourceLocation.parse(id)).ifPresent(h ->
                            target.addEffect(new MobEffectInstance(h, 60 * lvl, 0), player));
                }
                yield baseValue;
            }
            case MIMIC -> {
                float[] value = {baseValue};
                forEachMimicked(context, (other, ctx) -> value[0] = other.onAttackEntity(ctx, target, value[0]));
                yield value[0];
            }
            default -> baseValue;
        };
    }

    // ------------------------------------------------------------------ durability

    @Override
    public int onDurabilityDamage(TraitActionContext context, int damageTaken) {
        if (Config.disabled(this)) return damageTaken;
        if (hook == Hook.UNBREAKABLE) return 0;
        if (hook == Hook.BONDED && damageTaken > 0) {
            ItemStack gear = context.gear();
            net.minecraft.world.item.component.CustomData.update(net.minecraft.core.component.DataComponents.CUSTOM_DATA,
                    gear, tag -> tag.putInt(BOND_KEY, tag.getInt(BOND_KEY) + 1));
            int steps = bondSteps(gear, context.traitLevel());
            if (steps > 0 && Math.random() < steps * BOND_STEP) return 0;
        }
        if (hook == Hook.ENERGY_STORAGE && cost > 0 && damageTaken > 0
                && GearEnergy.spend(context.gear(), energyCost(cost) * damageTaken)) {
            return 0;
        }
        if (hook == Hook.MIMIC) {
            int[] value = {damageTaken};
            forEachMimicked(context, (other, ctx) -> value[0] = other.onDurabilityDamage(ctx, value[0]));
            return value[0];
        }
        return damageTaken;
    }

    // ------------------------------------------------------------------ armor

    @Override
    public float onEntityIncomingDamage(ItemStack armor, int traitLevel, LivingEntity target, DamageSource source,
                                        float amountIn, float originalAmount) {
        if (target.level().isClientSide || Config.disabled(this)) return amountIn;
        if (hook == Hook.INFLICTOR) {
            CompoundTag data = target.getPersistentData();
            String type = source.typeHolder().unwrapKey().map(k -> k.location().toString()).orElse("");
            long now = target.level().getGameTime();
            float result = amountIn;
            if (type.equals(data.getString(INFLICT_TYPE)) && now - data.getLong(INFLICT_TIME) < interval * 20L) {
                result = amountIn * (1f - Math.min(0.6f, value * traitLevel * (float) Config.get(Config.DAMAGE_REDUCTION)));
            }
            data.putString(INFLICT_TYPE, type);
            data.putLong(INFLICT_TIME, now);
            return result;
        }
        if (hook == Hook.ENERGY_SHIELD) {
            float share = (float) (value * traitLevel * Config.get(Config.DAMAGE_REDUCTION));
            float absorbed = amountIn * Math.min(0.8f, share);
            int energy = Math.round(absorbed * energyCost(cost));
            if (absorbed > 0 && GearEnergy.spend(armor, energy)) return amountIn - absorbed;
        }
        if (hook == Hook.MIMIC) {
            Trait mimic = findMimicTrait(armor);
            float result = amountIn;
            for (TraitInstance other : mimicked(armor, mimic)) {
                int lvl = Math.min(other.getLevel(), traitLevel);
                for (TraitEffect e : other.getTrait().getEffects()) {
                    result = e.onEntityIncomingDamage(armor, lvl, target, source, result, originalAmount);
                }
            }
            return result;
        }
        return amountIn;
    }

    @Override
    public void onGetAttributeModifiers(TraitActionContext context, ItemAttributeModifiers.Builder builder) {
        if (hook == Hook.MIMIC && !Config.disabled(this)) {
            forEachMimicked(context, (other, ctx) -> other.onGetAttributeModifiers(ctx, builder));
        }
    }

    // ------------------------------------------------------------------ right-clicking a block

    @Override
    public InteractionResult onItemUse(UseOnContext context, int traitLevel) {
        Player player = context.getPlayer();
        Level level = context.getLevel();
        if (player == null || !player.isShiftKeyDown() || Config.disabled(this)) return InteractionResult.PASS;
        BlockPos pos = context.getClickedPos();
        ItemStack gear = context.getItemInHand();
        switch (hook) {
            case LINKED_STORAGE -> {
                if (!Config.get(Config.LINKED_STORAGE)) return InteractionResult.PASS;
                if (level.isClientSide) return InteractionResult.SUCCESS;
                if (level.getCapability(Capabilities.ItemHandler.BLOCK, pos, context.getClickedFace()) == null) {
                    player.displayClientMessage(Component.translatable("message.silentcrossroads.link_no_storage"), true);
                    return InteractionResult.FAIL;
                }
                gear.set(ModComponents.STORAGE_LINK.get(), GlobalPos.of(level.dimension(), pos));
                player.displayClientMessage(Component.translatable("message.silentcrossroads.link_set",
                        level.getBlockState(pos).getBlock().getName(), pos.toShortString()), true);
                return InteractionResult.SUCCESS;
            }
            case WRENCH -> {
                BlockState state = level.getBlockState(pos);
                if (state.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.DOUBLE_BLOCK_HALF)
                        || state.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.BED_PART)
                        || state.getDestroySpeed(level, pos) < 0) {
                    return InteractionResult.PASS;
                }
                BlockState rotated = state.rotate(level, pos, net.minecraft.world.level.block.Rotation.CLOCKWISE_90);
                if (rotated == state) return InteractionResult.PASS;
                if (!level.isClientSide) level.setBlock(pos, rotated, 3);
                return InteractionResult.sidedSuccess(level.isClientSide);
            }
            case TIME_WARP -> {
                if (!Config.get(Config.TIME_WARP) || player.getCooldowns().isOnCooldown(gear.getItem())) {
                    return InteractionResult.PASS;
                }
                if (!(level instanceof ServerLevel server)) return InteractionResult.SUCCESS;
                int ticks = (int) Math.round(amount * Math.max(1, traitLevel) * Config.get(Config.TIME_WARP_TICKS));
                accelerate(server, pos, ticks);
                gear.hurtAndBreak(Math.max(1, cost), player, LivingEntity.getSlotForHand(context.getHand()));
                player.getCooldowns().addCooldown(gear.getItem(), Math.max(10, interval * 20));
                return InteractionResult.SUCCESS;
            }
            default -> {
                return InteractionResult.PASS;
            }
        }
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void accelerate(ServerLevel level, BlockPos pos, int ticks) {
        BlockState state = level.getBlockState(pos);
        BlockEntity be = level.getBlockEntity(pos);
        BlockEntityTicker ticker = be == null ? null : state.getTicker(level, (BlockEntityType) be.getType());
        for (int t = 0; t < ticks; t++) {
            state = level.getBlockState(pos);
            if (ticker != null && !be.isRemoved()) ticker.tick(level, pos, state, be);
            // Random ticks happen about once every 68 game ticks, so one in 68 here too.
            if (state.isRandomlyTicking() && level.random.nextInt(68) == 0) state.randomTick(level, pos, level.random);
        }
    }

    // ------------------------------------------------------------------ Mimic: repeats the strongest other trait

    private interface MimicAction {
        void run(TraitEffect other, TraitActionContext context);
    }

    private void forEachMimicked(TraitActionContext context, MimicAction action) {
        ItemStack gear = context.gear();
        for (TraitInstance other : mimicked(gear, context.trait())) {
            int lvl = Math.min(other.getLevel(), Math.max(1, context.traitLevel()));
            TraitActionContext ctx = new TraitActionContext(context.player(), other.getTrait(), lvl, gear);
            for (TraitEffect e : other.getTrait().getEffects()) action.run(e, ctx);
        }
    }

    /** The one other trait Mimic copies: the highest level trait on the gear that is not a Mimic itself. */
    private static List<TraitInstance> mimicked(ItemStack gear, Trait mimic) {
        TraitInstance best = null;
        for (TraitInstance t : TraitHelper.getTraits(gear)) {
            if (!t.isValid() || t.getTrait() == mimic || isMimic(t.getTrait())) continue;
            if (best == null || t.getLevel() > best.getLevel()) best = t;
        }
        return best == null ? List.of() : List.of(best);
    }

    private static boolean isMimic(Trait trait) {
        for (TraitEffect e : trait.getEffects()) {
            if (e instanceof ModHookEffect m && m.hook == Hook.MIMIC) return true;
        }
        return false;
    }

    private static Trait findMimicTrait(ItemStack gear) {
        for (TraitInstance t : TraitHelper.getTraits(gear)) {
            if (t.isValid() && isMimic(t.getTrait())) return t.getTrait();
        }
        return null;
    }

    @Override
    public Collection<String> getExtraWikiLines() {
        return List.of("  - " + hook.getSerializedName() + ": value " + value + " per level, amount " + amount
                + ", cost " + cost + ", every " + interval + "s");
    }

    /**
     * A sweep hits several mobs in the same tick. True for the first of them (one swing, per counter), false for the
     * rest, so a hit counter counts swings and not mobs. The key's "_swing" entry holds the tick last counted.
     */
    static boolean firstHitOfSwing(Player player, String key) {
        CompoundTag data = player.getPersistentData();
        String swing = key + SWING;
        long now = player.level().getGameTime();
        if (data.contains(swing) && data.getLong(swing) == now) return false;
        data.putLong(swing, now);
        return true;
    }

    /** The suffix of the entries {@link #firstHitOfSwing} keeps (TraitCheck clears them to start a new swing). */
    public static final String SWING = "_swing";

    /**
     * Apotheosis marks its invader bosses with "apoth.boss" and its elites with "apoth.miniboss" in their persistent
     * data; any mob in the c:bosses tag counts too.
     */
    public static boolean isChampion(LivingEntity target) {
        CompoundTag data = target.getPersistentData();
        return data.contains("apoth.boss") || data.contains("apoth.miniboss")
                || target.getType().is(net.neoforged.neoforge.common.Tags.EntityTypes.BOSSES);
    }

    public enum Hook implements StringRepresentable {
        // energy (Forge Energy stored on the gear, see GearEnergy)
        ENERGY_STORAGE, ENERGY_STRIKE, ENERGY_EFFECT, ENERGY_SHIELD, SOLAR_CHARGE,
        // kills (TraitEvents)
        KILL_EFFECT, AUREAL_KILL, SOUL_VIAL, SOUL_JAR, SOUL_SHARD, BLOOD_FILL, EMC_KILL, XP_BONUS,
        // mining (TraitEvents)
        MINE_STREAK, AREA_MINE, ESSENCE_HARVEST, LINKED_STORAGE, DROPS_TO_INVENTORY,
        // moving (TraitEvents)
        TRAVEL_LINK, BLINK,
        // other mods' resources, handled here
        AURA_REPAIR, EMC_REPAIR, AUREAL_REGEN, AUREAL_STRIKE, CONSTELLATION, FAMILIAR_BOOST,
        // one-offs
        TIME_WARP, PRIMAL_ASPECTS, OVERCHARGE, MIMIC,
        // never loses durability, like the source mod's own tools
        UNBREAKABLE,
        // kept on death (TraitEvents), crops replanted (TraitEvents), Mekanism radiation (GearEnergy), rotate blocks,
        // cast the offhand Ars Nouveau spell on hit
        SOULBOUND, REPLANT, RADIATION_SHIELD, WRENCH, SPELLBOUND,
        // breath-style elemental strike (ids: fire, ice or lightning) on a cooldown, costs durability
        DRAGON_STRIKE,
        // grows stronger with use: damage and a chance to save durability (stored on the item)
        BONDED,
        // bosses may drop one extra of their drops (TraitEvents)
        TROPHY_HUNTER,
        // more damage (here) and mining speed (TraitEvents) the more worn the gear is, like Aether zanite
        ZANITE,
        // repairs from Botania mana items in the inventory
        MANA_MEND,
        // armor: less damage from the kind of damage that last hit you, for a while (Embers' inflictor gem)
        INFLICTOR,
        // generic versions of mod traits: freeze, absorption shell, XP repair, crits, no-heal, pets, hunger for damage,
        // extra crop drops, teleport home
        DEEP_FREEZE, WARD_SHELL, XP_MEND, LUCKY_STRIKE, GRIEVOUS, BEASTMASTER, BLOOD_PRICE, BOUNTIFUL, RECALL,
        // signature mechanics of mods that had none (trait rework step 4): Aquaculture kills in water can drop a
        // fishing catch, Tide fishing can land one more, Hybrid Aquatic hits on one target build up damage,
        // Bumblezone bees leave you alone (TraitEvents, except FEEDING_FRENZY here)
        CATCH, REEL, FEEDING_FRENZY, HIVE_FRIEND,
        // second batch: Farmer's Delight food restores more, Twilight Delight antlers knock back on a sprint,
        // Epic Knights shield blocks set up a stronger hit, Spawn snail shells give Resistance when you're low,
        // Starcatcher fishing can land a treasure (TraitEvents, except ANTLER_CHARGE here)
        HEARTY, ANTLER_CHARGE, RIPOSTE, SHELL_RETREAT, LUCKY_CATCH,
        // third batch: Apothic Enchanting more XP, Critters and Companions pets regenerate, Dragons of Berk fire
        // repairs, Immersive Mechanical every 8th hit shocks, Industrial Foregoing extra drops, Knight Quest escape
        // when low, Miner's Delight arrows mark, Supplementaries fire spreads, Thaumaturgic Wonders strips buffs
        // (TraitEvents, except STATIC_DISCHARGE, KINDLING and DISPEL here)
        WISDOM, KINDRED, HEAT_SINK, STATIC_DISCHARGE, MEAT_GRINDER, TAIL_DROP, ECHO_MARK, KINDLING, DISPEL,
        ARROW_EFFECT, ARROW_DAMAGE,
        // 0.38's new mods: Deep Aether skyjade (stronger the newer it is), Nature's Aura repair from aura, Neo Vitae
        // health for damage
        SKYJADE, NATURES_AURA, LIFE_TITHE,
        // Create Big Cannons: every Nth swing bursts round the target
        CANNON_BLAST,
        // Apotheosis: more damage to its bosses and elites (and any boss), kills can drop the mob's spawn egg
        // (TraitEvents)
        CHAMPION_BANE, CAPTURING,
        // bow traits, read off the bow that fired the arrow (TraitEvents): Deadeye (more damage the farther the
        // target), Point Blank (more damage up close), Steady Aim (more damage while sneaking), Fletcher (arrows that
        // hit can come back)
        DEADEYE, POINT_BLANK, STEADY_AIM, FLETCHER,
        // Ad Astra's ostrum: hits lift the target off the ground
        ZERO_G;

        public static final Codec<Hook> CODEC = StringRepresentable.fromEnum(Hook::values);

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }
}
