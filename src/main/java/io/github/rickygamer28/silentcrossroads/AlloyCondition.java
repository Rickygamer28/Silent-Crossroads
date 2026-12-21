package io.github.rickygamer28.silentcrossroads;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.conditions.ICondition;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * Data condition {"type": "silentcrossroads:alloy", "alloy": "kinetic_brass"}: true when that alloy is in the game (all
 * its mods are installed and the startup config doesn't leave it out). Every recipe, loot table and advancement made
 * for one alloy carries it (tools/alloy_switch.py), so a left-out alloy leaves nothing behind that names its items.
 */
public record AlloyCondition(String alloy) implements ICondition {
    public static final MapCodec<AlloyCondition> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("alloy").forGetter(AlloyCondition::alloy)).apply(i, AlloyCondition::new));

    private static final DeferredRegister<MapCodec<? extends ICondition>> CONDITIONS =
            DeferredRegister.create(NeoForgeRegistries.Keys.CONDITION_CODECS, SilentCrossroads.MOD_ID);

    public static void register(IEventBus modBus) {
        CONDITIONS.register("alloy", () -> CODEC);
        CONDITIONS.register(modBus);
    }

    @Override
    public boolean test(IContext context) {
        return AlloyItems.on(alloy);
    }

    @Override
    public MapCodec<? extends ICondition> codec() {
        return CODEC;
    }
}
