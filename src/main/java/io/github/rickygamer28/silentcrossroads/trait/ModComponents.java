package io.github.rickygamer28.silentcrossroads.trait;

import com.mojang.serialization.Codec;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.network.codec.ByteBufCodecs;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Data stored on Silent Gear items by our traits. */
public final class ModComponents {
    private static final DeferredRegister.DataComponents COMPONENTS =
            DeferredRegister.createDataComponents(net.minecraft.core.registries.Registries.DATA_COMPONENT_TYPE, SilentCrossroads.MOD_ID);

    /** Forge Energy held by gear with an energy trait. */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Integer>> ENERGY =
            COMPONENTS.registerComponentType("energy",
                    b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));
    /** Area mining radius picked with sneak + right-click (0 = one block). */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Integer>> MINE_RADIUS =
            COMPONENTS.registerComponentType("mine_radius",
                    b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));
    /** The storage block (ME interface, RS interface, chest...) mined drops are sent to. */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<GlobalPos>> STORAGE_LINK =
            COMPONENTS.registerComponentType("storage_link",
                    b -> b.persistent(GlobalPos.CODEC).networkSynchronized(GlobalPos.STREAM_CODEC));

    /** The battery installed in a drill (any Forge Energy item or block from the drill_batteries tag). */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<net.minecraft.world.item.ItemStack>> DRILL_BATTERY =
            COMPONENTS.registerComponentType("drill_battery",
                    b -> b.persistent(net.minecraft.world.item.ItemStack.CODEC)
                            .networkSynchronized(net.minecraft.world.item.ItemStack.STREAM_CODEC));
    /** How much Forge Energy the installed battery holds, so the drill holds as much. */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Integer>> DRILL_CAPACITY =
            COMPONENTS.registerComponentType("drill_capacity",
                    b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));

    /** Upgrade modules put in a drill, by module name (speed, efficiency, area, capacity) to level. */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<java.util.Map<String, Integer>>> DRILL_MODULES =
            COMPONENTS.registerComponentType("drill_modules",
                    b -> b.persistent(Codec.unboundedMap(Codec.STRING, Codec.INT))
                            .networkSynchronized(ByteBufCodecs.<io.netty.buffer.ByteBuf, String, Integer, java.util.Map<String, Integer>>map(
                                    java.util.HashMap::new, ByteBufCodecs.STRING_UTF8, ByteBufCodecs.VAR_INT)));
    /** Whether a drill puts what it mines straight into its user's inventory. */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Boolean>> DRILL_COLLECT =
            COMPONENTS.registerComponentType("drill_collect",
                    b -> b.persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL));

    private ModComponents() {}

    public static void register(IEventBus modBus) {
        COMPONENTS.register(modBus);
    }
}
