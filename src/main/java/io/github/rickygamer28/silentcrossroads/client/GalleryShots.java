package io.github.rickygamer28.silentcrossroads.client;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import io.github.rickygamer28.silentcrossroads.AlloyData;
import io.github.rickygamer28.silentcrossroads.ClientConfig;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.ShowcaseCommand;
import io.github.rickygamer28.silentcrossroads.client.shading.CrossroadsGearRenderer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.worldselection.CreateWorldScreen;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.util.GearHelper;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

/**
 * Gallery pictures, off unless the game starts with -Dsilentcrossroads.gallery=true (the "Gallery" workflow does): it
 * makes a world, builds a floor in the sky, and for each group of materials puts up showcase armor stands
 * (ShowcaseCommand) and photographs them with the HUD and hand hidden, some a second time with gear shading off.
 * Screenshots go to screenshots/gallery_*.png. It also times drawing gear with and without the shading.
 */
public final class GalleryShots {
    private GalleryShots() {}

    private static final int Y = 200;
    private static final double SPACING = 1.6;
    /** tan of half the horizontal field of view at the default 70 degree FOV and a 16:9 window. */
    private static final double TAN_HALF_H = Math.tan(Math.toRadians(35)) * 16 / 9;

    /** A picture: the materials on stands left to right, and whether to take it again with shading off. */
    private record Group(String name, List<ResourceLocation> materials, boolean compare) {}

    private static volatile List<Group> groups;
    private static volatile BlockPos origin;
    private static boolean shooting;
    private static int step, wait, index, ticks;
    private static final List<String> done = new ArrayList<>();

    public static void register() {
        if (!Boolean.getBoolean("silentcrossroads.gallery")) return;
        NeoForge.EVENT_BUS.addListener(GalleryShots::onTick);
        NeoForge.EVENT_BUS.addListener((RenderGuiLayerEvent.Pre e) -> {
            if (shooting) e.setCanceled(true);
        });
        NeoForge.EVENT_BUS.addListener((RenderHandEvent e) -> {
            if (shooting) e.setCanceled(true);
        });
    }

    private static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (++ticks % 200 == 0) {
            SilentCrossroads.LOGGER.info("[gallery] step {} picture {} screen {}", step, index,
                    mc.screen == null ? "none" : mc.screen.getClass().getName());
        }
        if (wait > 0) {
            wait--;
            return;
        }
        try {
            MinecraftServer server = mc.getSingleplayerServer();
            switch (step) {
                case 0 -> {
                    if (mc.screen instanceof TitleScreen) {
                        CreateWorldScreen.openFresh(mc, mc.screen);
                        step = 1;
                        wait = 20;
                    }
                }
                case 1 -> {
                    if (mc.screen instanceof CreateWorldScreen screen) {
                        for (var child : screen.children()) {
                            if (child instanceof Button button && button.getMessage().getContents()
                                    instanceof TranslatableContents t && t.getKey().equals("selectWorld.create")) {
                                button.onPress();
                                step = 2;
                                wait = 20;
                                break;
                            }
                        }
                    }
                }
                case 2 -> {
                    if (mc.screen instanceof net.minecraft.client.gui.screens.ConfirmScreen confirm) {
                        for (var child : confirm.children()) {
                            if (child instanceof Button button) {
                                button.onPress();
                                break;
                            }
                        }
                        wait = 40;
                        return;
                    }
                    if (mc.player != null && mc.level != null && server != null) {
                        for (String c : List.of("gamerule sendCommandFeedback false", "gamerule doDaylightCycle false",
                                "gamerule doWeatherCycle false", "gamerule doMobSpawning false", "difficulty peaceful",
                                "time set noon", "weather clear", "gamemode creative @a")) {
                            run(server, c);
                        }
                        // gear of several kinds in the inventory, for the drawing time test
                        for (String type : List.of("sword", "pickaxe", "axe", "bow", "helmet", "chestplate")) {
                            run(server, "silentcrossroads gear silentgear:" + type + " mixed 4 @a");
                        }
                        server.execute(() -> prepare(server));
                        step = 3;
                        wait = 200;
                    }
                }
                case 3 -> {
                    if (groups == null) return;
                    timing(mc);
                    step = 4;
                }
                case 4 -> {
                    if (index >= groups.size()) {
                        shooting = false;
                        SilentCrossroads.LOGGER.info("[gallery] done: {} pictures", done.size());
                        // the full test pack's materials: where each one's colours came from, in the job log
                        io.github.rickygamer28.silentcrossroads.client.shading.ShadingReport.log("gallery");
                        mc.stop();
                        step = 99;
                        return;
                    }
                    Group g = groups.get(index);
                    if (server != null) server.execute(() -> setUp(server, g));
                    mc.setScreen(null);
                    mc.getToasts().clear();
                    shooting = true;
                    step = 5;
                    // the first stands go up while the world is still settling (chunks, the floor): give them longer,
                    // or the first picture can catch an empty sky on a slow runner
                    wait = index == 0 ? 300 : 80;
                }
                case 5 -> {
                    Group g = groups.get(index);
                    grab(mc, g, "shaded");
                    if (g.compare()) {
                        ClientConfig.GEAR_SHADING.set(false);
                        step = 6;
                        wait = 30;
                    } else {
                        index++;
                        step = 4;
                    }
                }
                case 6 -> {
                    grab(mc, groups.get(index), "flat");
                    ClientConfig.GEAR_SHADING.set(true);
                    index++;
                    step = 4;
                    wait = 10;
                }
                default -> {}
            }
        } catch (Throwable t) {
            SilentCrossroads.LOGGER.error("[gallery] failed at step {}", step, t);
            step = 99;
            mc.stop();
        }
    }

    private static void grab(Minecraft mc, Group g, String look) {
        String name = String.format(Locale.ROOT, "gallery_%02d_%s_%s.png", index, g.name(), look);
        Screenshot.grab(mc.gameDirectory, name, mc.getMainRenderTarget(),
                msg -> SilentCrossroads.LOGGER.info("[gallery] {}", msg.getString()));
        done.add(name);
        SilentCrossroads.LOGGER.info("[gallery] picture {}: {}", name, g.materials());
    }

    private static void run(MinecraftServer server, String command) {
        server.execute(() -> server.getCommands().performPrefixedCommand(
                server.createCommandSourceStack().withSuppressedOutput(), command));
    }

    // ------------------------------------------------------------------------------------------ on the server

    /** The floor and the list of pictures. */
    private static void prepare(MinecraftServer server) {
        ServerLevel level = server.overworld();
        BlockPos spawn = level.getSharedSpawnPos();
        origin = new BlockPos(spawn.getX(), Y, spawn.getZ());
        int x = origin.getX(), z = origin.getZ();
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(),
                String.format(Locale.ROOT, "fill %d %d %d %d %d %d minecraft:polished_deepslate", x - 24, Y - 1, z - 24, x + 24, Y - 1, z + 12));

        List<Group> out = new ArrayList<>();
        chunk(out, "new_alloys", ShowcaseCommand.alloys(ShowcaseCommand.NEW_ALLOYS), 5, true);
        List<Material> alloys = new ArrayList<>(ShowcaseCommand.alloys(AlloyData.ALLOYS.stream().map(AlloyData.Entry::id).toList()));
        JsonObject difficulty = difficulty();
        alloys.sort(Comparator.comparingDouble(m -> {
            ResourceLocation key = SgRegistries.MATERIAL.getKey(m);
            return key != null && difficulty.has(key.getPath()) ? difficulty.getAsJsonObject(key.getPath()).get("d").getAsDouble() : 9;
        }));
        chunk(out, "alloys", alloys, 5, false);
        chunk(out, "silentgear", ShowcaseCommand.withArmor(ShowcaseCommand.byNamespace("silentgear")), 5, true);
        for (String id : List.of("silentcrossroads:radiant_nitro", "silentcrossroads:bastion_knightmetal",
                "silentcrossroads:kinetic_brass", "silentgear:crimson_steel", "silentgear:azure_electrum")) {
            Material m = SgRegistries.MATERIAL.get(ResourceLocation.parse(id));
            if (m != null) chunk(out, "closeup_" + ResourceLocation.parse(id).getPath(), List.of(m), 1, true);
        }
        SilentCrossroads.LOGGER.info("[gallery] {} pictures planned ({} alloys)", out.size(), alloys.size());
        groups = out;
    }

    private static void chunk(List<Group> out, String name, List<Material> materials, int size, boolean compare) {
        for (int i = 0; i < materials.size(); i += size) {
            List<ResourceLocation> ids = new ArrayList<>();
            for (Material m : materials.subList(i, Math.min(materials.size(), i + size))) ids.add(SgRegistries.MATERIAL.getKey(m));
            String label = size == 1 ? name : name + "_" + (i / size + 1);
            out.add(new Group(label, ids, compare));
        }
    }

    private static JsonObject difficulty() {
        try (InputStream in = GalleryShots.class.getResourceAsStream("/assets/" + SilentCrossroads.MOD_ID + "/material_difficulty.json")) {
            if (in != null) return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (Exception ignored) {
        }
        return new JsonObject();
    }

    /** This picture's stands, and the player stood back far enough to see them all. */
    private static void setUp(MinecraftServer server, Group g) {
        ServerLevel level = server.overworld();
        for (ArmorStand s : level.getEntitiesOfClass(ArmorStand.class, new AABB(origin).inflate(64), e -> e.getTags().contains(ShowcaseCommand.TAG))) {
            s.discard();
        }
        List<Material> materials = new ArrayList<>();
        for (ResourceLocation id : g.materials()) {
            Material m = SgRegistries.MATERIAL.get(id);
            if (m != null) materials.add(m);
        }
        int n = Math.max(1, materials.size());
        ShowcaseCommand.place(level, origin, Direction.NORTH, materials, n, SPACING);
        double width = SPACING * (n - 1) + 1.6;
        double back = Math.max(width / 2 / TAN_HALF_H + 0.7, 2.7);
        double standZ = origin.getZ() - 3 + 0.5;
        float pitch = (float) Math.toDegrees(Math.atan2(1.62 - 1.1, back));
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            p.getAbilities().flying = false;
            p.teleportTo(level, origin.getX() + 0.5, Y, standZ + back, 180f, pitch);
        }
    }

    // ------------------------------------------------------------------------------------------ drawing time

    /** Draws the inventory's gear into nothing, many times, with Silent Gear's drawing and with the shading. */
    private static void timing(Minecraft mc) {
        if (mc.player == null) return;
        List<ItemStack> gear = new ArrayList<>();
        for (ItemStack s : mc.player.getInventory().items) if (!s.isEmpty() && GearHelper.isGear(s)) gear.add(s);
        if (gear.isEmpty()) {
            SilentCrossroads.LOGGER.info("[gallery] timing: no gear in the inventory");
            return;
        }
        boolean was = ClientConfig.GEAR_SHADING.get();
        ClientConfig.GEAR_SHADING.set(false);
        double plain = perItem(mc, gear);
        ClientConfig.GEAR_SHADING.set(true);
        CrossroadsGearRenderer.cachePlans = false;
        double uncached = perItem(mc, gear);
        CrossroadsGearRenderer.cachePlans = true;
        double shaded = perItem(mc, gear);
        ClientConfig.GEAR_SHADING.set(was);
        SilentCrossroads.LOGGER.info(String.format(Locale.ROOT,
                "[gallery] timing: drawing %d gear items, per item: Silent Gear's own %.1f us, shaded %.1f us (%.1f us without the plan cache)",
                gear.size(), plain, shaded, uncached));
    }

    private static double perItem(Minecraft mc, List<ItemStack> gear) {
        PoseStack pose = new PoseStack();
        MultiBufferSource nowhere = type -> NOWHERE;
        Runnable all = () -> {
            for (ItemStack s : gear) {
                mc.getItemRenderer().renderStatic(s, ItemDisplayContext.GUI, 0xF000F0, OverlayTexture.NO_OVERLAY, pose, nowhere, mc.level, 0);
            }
        };
        for (int i = 0; i < 50; i++) all.run();
        int rounds = 300;
        long t = System.nanoTime();
        for (int i = 0; i < rounds; i++) all.run();
        return (System.nanoTime() - t) / 1000.0 / rounds / gear.size();
    }

    /** Takes vertices and throws them away. */
    private static final VertexConsumer NOWHERE = new VertexConsumer() {
        @Override
        public VertexConsumer addVertex(float x, float y, float z) {
            return this;
        }

        @Override
        public VertexConsumer setColor(int r, int g, int b, int a) {
            return this;
        }

        @Override
        public VertexConsumer setUv(float u, float v) {
            return this;
        }

        @Override
        public VertexConsumer setUv1(int u, int v) {
            return this;
        }

        @Override
        public VertexConsumer setUv2(int u, int v) {
            return this;
        }

        @Override
        public VertexConsumer setNormal(float x, float y, float z) {
            return this;
        }
    };
}
