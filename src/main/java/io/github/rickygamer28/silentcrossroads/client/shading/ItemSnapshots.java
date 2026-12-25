package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.VertexSorting;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;
import org.joml.Matrix4f;
import org.joml.Matrix4fStack;

import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Colours of items that are drawn by code (GeckoLib items, 3D and custom-rendered models), which have no flat texture
 * to read: the item is drawn once into a small off-screen picture, as it shows in an inventory, and its colours are
 * picked from that ({@link GearShading#pickBases}). Drawing happens between frames (a few items a tick), never while
 * gear is being drawn; until then the material shows its display colour. Cleared on resource reload.
 */
public final class ItemSnapshots {
    private ItemSnapshots() {}

    private static final int SIZE = 32;
    private static final int PER_TICK = 4;
    private static final int[] NOTHING = new int[0];

    private static final Map<String, int[]> DONE = new ConcurrentHashMap<>();
    private static final Map<String, ItemStack> QUEUE = new LinkedHashMap<>();

    public static void register() {
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tick());
    }

    public static void clear() {
        DONE.clear();
        synchronized (QUEUE) {
            QUEUE.clear();
        }
    }

    /**
     * The item's colours: null while it waits to be drawn (now: draw it straight away instead, for the report, which
     * runs between frames), an empty array if drawing it showed nothing.
     */
    static int[] get(ItemStack stack, boolean now) {
        String key = BuiltInRegistries.ITEM.getKey(stack.getItem()).toString();
        int[] done = DONE.get(key);
        if (done != null) return done;
        if (now && RenderSystem.isOnRenderThread()) {
            int[] drawn = safeDraw(stack);
            DONE.put(key, drawn);
            return drawn;
        }
        synchronized (QUEUE) {
            QUEUE.putIfAbsent(key, stack.copyWithCount(1));
        }
        return null;
    }

    private static void tick() {
        boolean any = false;
        for (int n = 0; n < PER_TICK; n++) {
            String key;
            ItemStack stack;
            synchronized (QUEUE) {
                Iterator<Map.Entry<String, ItemStack>> it = QUEUE.entrySet().iterator();
                if (!it.hasNext()) break;
                Map.Entry<String, ItemStack> next = it.next();
                key = next.getKey();
                stack = next.getValue();
                it.remove();
            }
            DONE.put(key, safeDraw(stack));
            any = true;
        }
        // the materials waiting on these items weren't kept: the renderers make their gear again with the new colours
        if (any) MaterialPalettes.refreshRenderers();
    }

    private static int[] safeDraw(ItemStack stack) {
        try {
            int[] bases = draw(stack);
            return bases.length == 0 ? NOTHING : bases;
        } catch (Throwable t) {
            SilentCrossroads.LOGGER.debug("Silent Crossroads: gear shading couldn't draw {} off-screen: {}", stack, t.toString());
            return NOTHING;
        }
    }

    /** Draws the item as an inventory shows it into a SIZE x SIZE picture and picks its colours. */
    private static int[] draw(ItemStack stack) {
        Minecraft mc = Minecraft.getInstance();
        TextureTarget target = new TextureTarget(SIZE, SIZE, true, Minecraft.ON_OSX);
        NativeImage image = new NativeImage(SIZE, SIZE, false);
        Matrix4f projection = new Matrix4f(RenderSystem.getProjectionMatrix());
        VertexSorting sorting = RenderSystem.getVertexSorting();
        Matrix4fStack modelView = RenderSystem.getModelViewStack();
        modelView.pushMatrix();
        try {
            target.setClearColor(0f, 0f, 0f, 0f);
            target.clear(Minecraft.ON_OSX);
            target.bindWrite(true);
            // the item's 16 units fill the picture, looked at as the inventory does
            RenderSystem.setProjectionMatrix(new Matrix4f().setOrtho(0f, 16f, 16f, 0f, 1000f, 21000f), VertexSorting.ORTHOGRAPHIC_Z);
            modelView.identity();
            modelView.translate(0f, 0f, -11000f);
            RenderSystem.applyModelViewMatrix();
            Lighting.setupFor3DItems();
            GuiGraphics graphics = new GuiGraphics(mc, mc.renderBuffers().bufferSource());
            graphics.renderItem(stack, 0, 0);
            graphics.flush();
            target.unbindWrite();
            target.bindRead();
            image.downloadTexture(0, false);
            image.flipY();
            target.unbindRead();
            int[] px = new int[SIZE * SIZE];
            for (int y = 0; y < SIZE; y++) {
                for (int x = 0; x < SIZE; x++) px[y * SIZE + x] = GearBandSource.fromAbgr(image.getPixelRGBA(x, y));
            }
            return GearShading.pickBases(px, SIZE, SIZE);
        } finally {
            modelView.popMatrix();
            RenderSystem.applyModelViewMatrix();
            RenderSystem.setProjectionMatrix(projection, sorting);
            image.close();
            target.destroyBuffers();
            mc.getMainRenderTarget().bindWrite(true);
        }
    }
}
