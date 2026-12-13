package io.github.rickygamer28.silentcrossroads.client;

import io.github.rickygamer28.silentcrossroads.Config;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.drill.DrillItem;
import io.github.rickygamer28.silentcrossroads.drill.DrillModule;
import io.github.rickygamer28.silentcrossroads.trait.GearEnergy;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;

/**
 * Client only: while you hold a drill, a small readout beside the hotbar: the area mode, where drops go, the modules
 * that change what it mines, and an energy bar with the charge. Off with drill_hud = false in the config.
 */
public final class DrillHud {
    private DrillHud() {}

    public static void onRegisterLayers(RegisterGuiLayersEvent event) {
        event.registerAbove(VanillaGuiLayers.HOTBAR, SilentCrossroads.id("drill_hud"), DrillHud::render);
    }

    private static void render(GuiGraphics g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        Player player = mc.player;
        if (player == null || mc.options.hideGui || player.isSpectator() || !Config.get(Config.DRILL_HUD)) return;
        ItemStack stack = player.getMainHandItem();
        if (!(stack.getItem() instanceof DrillItem)) return;

        Font font = mc.font;
        int x = g.guiWidth() / 2 + 91 + 8;
        // a left-handed player's offhand slot sits right of the hotbar
        if (player.getMainArm() == HumanoidArm.LEFT && !player.getOffhandItem().isEmpty()) x += 29;
        int y = g.guiHeight() - 22;

        int size = DrillItem.radius(stack) * 2 + 1;
        Component where = Component.translatable(DrillItem.collects(stack)
                ? "hud.silentcrossroads.drill.inventory" : "hud.silentcrossroads.drill.ground");
        StringBuilder extras = new StringBuilder();
        if (DrillModule.SILK_TOUCH.level(stack) > 0) extras.append(" · ").append(Component.translatable("hud.silentcrossroads.drill.silk").getString());
        int fortune = DrillModule.FORTUNE.level(stack);
        if (fortune > 0) extras.append(" · ").append(Component.translatable("hud.silentcrossroads.drill.fortune", fortune).getString());
        if (DrillModule.AUTO_SMELT.level(stack) > 0) extras.append(" · ").append(Component.translatable("hud.silentcrossroads.drill.smelt").getString());
        if (DrillModule.VOID.level(stack) > 0) extras.append(" · ").append(Component.translatable("hud.silentcrossroads.drill.void").getString());
        g.drawString(font, size + "x" + size + " · " + where.getString() + extras, x, y + 2, 0xFFFFFF, true);

        if (!DrillItem.hasBattery(stack)) {
            g.drawString(font, Component.translatable("hud.silentcrossroads.drill.no_battery"), x, y + 13, 0xFF5555, true);
            return;
        }
        int stored = GearEnergy.stored(stack), capacity = GearEnergy.capacity(stack);
        float fraction = capacity <= 0 ? 0f : Math.min(1f, stored / (float) capacity);
        int barWidth = 50;
        g.fill(x, y + 14, x + barWidth + 2, y + 20, 0xC0000000);
        int color = fraction > 0.5f ? 0xFF55DD55 : fraction > 0.2f ? 0xFFFFCC33 : 0xFFFF4444;
        g.fill(x + 1, y + 15, x + 1 + Math.round(barWidth * fraction), y + 19, color);
        g.drawString(font, compact(stored) + "/" + compact(capacity) + " FE", x + barWidth + 6, y + 13, 0xDDDDDD, true);
    }

    private static String compact(long fe) {
        if (fe >= 1_000_000_000L) return String.format("%.1fG", fe / 1e9);
        if (fe >= 1_000_000L) return String.format("%.1fM", fe / 1e6);
        if (fe >= 1_000L) return String.format("%.1fk", fe / 1e3);
        return Long.toString(fe);
    }
}
