package io.github.rickygamer28.silentcrossroads.client;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.drill.DrillSetup;
import com.mojang.blaze3d.vertex.PoseStack;
import io.github.rickygamer28.silentcrossroads.drill.DrillBatteryRecipe;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.silentchaos512.gear.client.util.GearColorUtils;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.util.GearData;

/**
 * Client only: the drill's looks. Its bit spins while it's mining, and upgrades show on it (Wide Plate: a bigger bit;
 * Magnetic: a magnet on top; Red Card: a card in the side; Road Maker: hazard stripes; Binding: a cord on the grip).
 * Its bit spins while it's mining. The item property silentcrossroads:spin steps through four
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
        modBus.addListener(DrillClient::onClientExtensions);
        modBus.addListener(DrillHud::onRegisterLayers);
        NeoForge.EVENT_BUS.addListener(DrillClient::onTooltip);
    }

    /**
     * First person: the drill is held steady instead of swinging like a pickaxe on every hit, so the spinning bit
     * stays in view; while it's mining it shakes a little. (Other players still see the arm swing.)
     */
    private static void onClientExtensions(RegisterClientExtensionsEvent event) {
        event.registerItem(new IClientItemExtensions() {
            @Override
            public boolean applyForgeHandTransform(PoseStack poseStack, LocalPlayer player, HumanoidArm arm, ItemStack itemInHand,
                                                   float partialTick, float equipProcess, float swingProcess) {
                int side = arm == HumanoidArm.RIGHT ? 1 : -1;
                poseStack.translate(side * 0.56F, -0.52F + equipProcess * -0.6F, -0.72F);   // vanilla's resting place
                if (mining(player)) {
                    double t = System.nanoTime() / 1.0e6;
                    poseStack.translate(0.006 * Math.sin(t * 0.11), 0.006 * Math.sin(t * 0.17), -0.015);
                }
                return true;
            }
        }, DrillSetup.DRILL.gearItem());
    }

    /** Items that can power a drill say so, and say how much they hold (a Draconic capacitor holds nothing until it has Energy modules). */
    private static void onTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (stack.isEmpty() || !stack.is(DrillBatteryRecipe.BATTERIES)) return;
        int capacity = DrillBatteryRecipe.capacityOf(stack);
        if (capacity > 0) {
            event.getToolTip().add(Component.translatable("tooltip.silentcrossroads.battery.capacity",
                    String.format("%,d", capacity)).withStyle(ChatFormatting.GRAY));
        } else {
            event.getToolTip().add(Component.translatable("tooltip.silentcrossroads.battery.empty").withStyle(ChatFormatting.RED));
            if ("draconicevolution".equals(BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace())) {
                event.getToolTip().add(Component.translatable("tooltip.silentcrossroads.battery.draconic").withStyle(ChatFormatting.GRAY));
            }
        }
    }

    /**
     * The drill's colours (this mod loads after Silent Gear, so these replace Silent Gear's for the drill): 0 the body,
     * 1 the back two thirds of the bit (the coating, or the head), 3 the front third (the tip upgrade, or the head).
     */
    private static void onItemColors(net.neoforged.neoforge.client.event.RegisterColorHandlersEvent.Item event) {
        net.minecraft.client.color.item.ItemColor flat = (stack, tint) -> 0xFF000000 | switch (tint) {
            case 0 -> GearColorUtils.getBlendedColorForPartInGear(stack, PartTypes.ROD.get());
            case 1 -> GearColorUtils.getBlendedColorForPartInGear(stack,
                    GearData.hasPartOfType(stack, PartTypes.COATING.get()) ? PartTypes.COATING.get() : PartTypes.MAIN.get());
            case 3 -> GearColorUtils.getBlendedColorForPartInGear(stack,
                    GearData.hasPartOfType(stack, PartTypes.TIP.get()) ? PartTypes.TIP.get() : PartTypes.MAIN.get());
            // 4: the grip's rubber pads take a Grip part's colour; 5: the cord round the grip, a Binding's
            case 4 -> GearData.hasPartOfType(stack, PartTypes.GRIP.get())
                    ? GearColorUtils.getBlendedColorForPartInGear(stack, PartTypes.GRIP.get()) : 0x34343A;   // plain dark rubber
            case 5 -> GearData.hasPartOfType(stack, PartTypes.BINDING.get())
                    ? GearColorUtils.getBlendedColorForPartInGear(stack, PartTypes.BINDING.get()) : 0xFFFFFF;
            default -> 0xFFFFFF;
        };
        // with gear shading the drill's parts are shaded band by band (BandedItemModels); flat colours otherwise
        event.register((stack, tint) -> io.github.rickygamer28.silentcrossroads.client.shading.BandedItemModels.colour(stack, tint, flat),
                DrillSetup.DRILL.gearItem());
    }

    private static void onClientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> ItemProperties.register(DrillSetup.DRILL.gearItem(), SPIN, (stack, level, entity, seed) -> {
            if (!(entity instanceof LivingEntity living) || living.getMainHandItem() != stack) return 0f;
            if (!mining(living)) return 0f;
            long frame = (System.currentTimeMillis() / FRAME_MS) % FRAMES;
            return frame / (float) FRAMES;
        }));
        // upgrades that show on the drill: the model has a look for every combination (tools/art/drill_art.py)
        event.enqueueWork(() -> {
            upgrade("wide", "wide_plate_upgrade");
            upgrade("magnetic", "magnetic_upgrade");
            upgrade("red_card", "red_card_upgrade");
            upgrade("road_maker", "road_maker_upgrade");
            ItemProperties.register(DrillSetup.DRILL.gearItem(), SilentCrossroads.id("binding"),
                    (stack, level, entity, seed) -> GearData.hasPartOfType(stack, PartTypes.BINDING.get()) ? 1f : 0f);
        });
    }

    /** Item property {@code silentcrossroads:<property>}: 1 when the drill has that Silent Gear upgrade part. */
    private static void upgrade(String property, String part) {
        ResourceLocation id = ResourceLocation.fromNamespaceAndPath("silentgear", part);
        ItemProperties.register(DrillSetup.DRILL.gearItem(), SilentCrossroads.id(property), (stack, level, entity, seed) ->
                GearData.hasPart(stack, PartTypes.MISC_UPGRADE.get(), p -> id.equals(p.getId())) ? 1f : 0f);
    }

    private static boolean mining(LivingEntity living) {
        Minecraft mc = Minecraft.getInstance();
        if (living == mc.player) {
            return mc.gameMode != null && mc.gameMode.isDestroying() || living.swinging;
        }
        return living.swinging;
    }
}
