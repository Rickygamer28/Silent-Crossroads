package io.github.rickygamer28.silentcrossroads.trait;

import io.github.rickygamer28.silentcrossroads.Config;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.silentchaos512.gear.api.traits.TraitActionContext;
import net.silentchaos512.gear.api.traits.TraitEffect;
import net.silentchaos512.gear.api.traits.TraitEffectType;

import java.util.Collection;
import java.util.List;
import java.util.Locale;

/**
 * Something extra when you hit: heal by a share of the damage (life_steal), pull the target toward you (pull),
 * or pull every mob near the target (gravity_well; like the other area effects it leaves players, pets, villagers and
 * armor stands alone). value is the amount per level.
 */
public class OnHitEffect extends TraitEffect {
    public static final MapCodec<OnHitEffect> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Kind.CODEC.fieldOf("kind").forGetter(e -> e.kind),
            Codec.FLOAT.fieldOf("value_per_level").forGetter(e -> e.value),
            Condition.CODEC.optionalFieldOf("condition", Condition.ALWAYS).forGetter(e -> e.condition)
    ).apply(i, OnHitEffect::new));
    public static final StreamCodec<RegistryFriendlyByteBuf, OnHitEffect> STREAM_CODEC =
            ByteBufCodecs.fromCodecWithRegistries(CODEC.codec());

    private final Kind kind;
    private final float value;
    private final Condition condition;

    public OnHitEffect(Kind kind, float value, Condition condition) {
        this.kind = kind;
        this.value = value;
        this.condition = condition;
    }

    @Override
    public TraitEffectType<?> type() {
        return SilentCrossroadsTraits.ON_HIT.get();
    }

    @Override
    public float onAttackEntity(TraitActionContext context, LivingEntity target, float baseValue) {
        Player player = context.player();
        if (player == null || player.level().isClientSide || condition.strength(player) <= 0f || Config.disabled(this)) {
            return baseValue;
        }
        float amount = value * context.traitLevel();
        switch (kind) {
            case LIFE_STEAL -> player.heal(baseValue * amount);
            case PULL -> pull(target, player.position(), amount);
            case GRAVITY_WELL -> {
                for (LivingEntity near : target.level().getEntitiesOfClass(LivingEntity.class,
                        target.getBoundingBox().inflate(3), e -> e != player && e.isAlive()
                                && (e == target || ModHookEffect.spareable(e, player)))) {
                    pull(near, player.position(), amount);
                }
            }
        }
        return baseValue;
    }

    private static void pull(LivingEntity entity, Vec3 toward, float strength) {
        Vec3 dir = toward.subtract(entity.position()).normalize().scale(strength);
        entity.push(dir.x, 0.1, dir.z);
        entity.hurtMarked = true;
    }

    @Override
    public Collection<String> getExtraWikiLines() {
        return List.of("  - " + kind.getSerializedName() + ": " + value + " per level");
    }

    public enum Kind implements StringRepresentable {
        LIFE_STEAL, PULL, GRAVITY_WELL;

        public static final Codec<Kind> CODEC = StringRepresentable.fromEnum(Kind::values);

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }
}
