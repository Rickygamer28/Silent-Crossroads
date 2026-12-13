package io.github.rickygamer28.silentcrossroads.client;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.drill.DrillSetup;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;

/**
 * Client only: the drill's bit spins while it's mining. The item property silentcrossroads:spin steps through four
 * frames (0, 0.25, 0.5, 0.75) while the holder is breaking a block (for you) or swinging (for other players), and
 * stays at 0 otherwise; the drill's model swaps to a copy with the bit turned 22.5 degrees further for each frame
 * (tools/art/drill_art.py writes them), so it turns a quarter of the way round every four steps.
 */
public final class DrillClient {
    public static final ResourceLocation SPIN = SilentCrossroads.id("spin");
    public static final int FRAMES = 4;
    private static final long FRAME_MS = 45;

    private DrillClient() {}

    public static void register(IEventBus modBus) {
        modBus.addListener(DrillClient::onClientSetup);
    }

    private static void onClientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> ItemProperties.register(DrillSetup.DRILL.gearItem(), SPIN, (stack, level, entity, seed) -> {
            if (!(entity instanceof LivingEntity living) || living.getMainHandItem() != stack) return 0f;
            if (!mining(living)) return 0f;
            long frame = (System.currentTimeMillis() / FRAME_MS) % FRAMES;
            return frame / (float) FRAMES;
        }));
    }

    private static boolean mining(LivingEntity living) {
        Minecraft mc = Minecraft.getInstance();
        if (living == mc.player) {
            return mc.gameMode != null && mc.gameMode.isDestroying() || living.swinging;
        }
        return living.swinging;
    }
}
