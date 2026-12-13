package io.github.rickygamer28.silentcrossroads.client;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.drill.DrillSetup;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.silentchaos512.gear.client.util.GearColorUtils;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;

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
        modBus.addListener(DrillClient::onItemColors);
    }

    /**
     * The drill's colours (this mod loads after Silent Gear, so these replace Silent Gear's for the drill): 0 the body,
     * 1 the back two thirds of the bit (the coating, or the head), 3 the front third (the tip upgrade, or the head).
     */
    private static void onItemColors(net.neoforged.neoforge.client.event.RegisterColorHandlersEvent.Item event) {
        event.register((stack, tint) -> 0xFF000000 | switch (tint) {
            case 0 -> GearColorUtils.getBlendedColorForPartInGear(stack, PartTypes.ROD.get());
            case 1 -> GearColorUtils.getBlendedColorForPartInGear(stack,
                    GearData.hasPartOfType(stack, PartTypes.COATING.get()) ? PartTypes.COATING.get() : PartTypes.MAIN.get());
            case 3 -> GearColorUtils.getBlendedColorForPartInGear(stack,
                    GearData.hasPartOfType(stack, PartTypes.TIP.get()) ? PartTypes.TIP.get() : PartTypes.MAIN.get());
            default -> 0xFFFFFF;
        }, DrillSetup.DRILL.gearItem());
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
