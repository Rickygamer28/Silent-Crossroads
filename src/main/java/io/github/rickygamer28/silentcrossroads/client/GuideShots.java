package io.github.rickygamer28.silentcrossroads.client;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.worldselection.CreateWorldScreen;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;

import java.util.ArrayList;
import java.util.List;

/**
 * A test run for the guide's look, off unless the game starts with -Dsilentcrossroads.guideshots=true (the
 * "Guide screenshots" workflow does): it makes a world, opens the guide at a list of pages, saves a screenshot of
 * each to screenshots/, and quits.
 */
public final class GuideShots {
    private static final ResourceLocation BOOK = ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "guide");

    /** entry id (or "landing"), page. */
    private static final String[][] SHOTS = {
            {"inventory", "0"}, {"landing", "0"},
            {"basics/overview", "0"}, {"basics/whats_new", "0"}, {"basics/gear_shading", "0"},
            {"materials_nature/minecraft", "0"}, {"materials_nature/minecraft", "2"},
            {"materials_adventure/twilightforest", "0"}, {"materials_adventure/magistuarmory", "0"},
            {"alloys/overview", "0"}, {"alloys/sherwood_steel", "0"}, {"alloys/sherwood_steel", "2"},
            {"bonuses/overview", "0"}, {"bonuses/halves", "0"}, {"bonuses/combos", "0"},
            {"foundry/heat", "0"}, {"foundry/hot", "0"}, {"foundry/wont_melt", "0"}, {"foundry/amounts", "0"},
            {"gear_forge/building", "0"}, {"gear_forge/building", "2"}, {"gear_forge/building", "4"},
            {"gear_forge/building", "6"}, {"gear_forge/mixing", "0"},
            {"addons/casts", "0"}, {"drill/overview", "0"}, {"drill/crafting", "0"},
            {"part_finder/overview", "0"}, {"part_finder/grip", "0"}, {"part_finder/fletching", "0"},
            {"part_finder/tip_a", "0"}, {"part_finder/tip_a", "1"},
    };

    private static int step = 0;
    private static int wait = 0;
    private static int shot = 0;
    private static int ticks = 0;
    private static final List<String> done = new ArrayList<>();

    private GuideShots() {}

    public static void register() {
        if (Boolean.getBoolean("silentcrossroads.guideshots") && ModList.get().isLoaded("patchouli")) {
            NeoForge.EVENT_BUS.addListener(GuideShots::onTick);
        }
    }

    private static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (++ticks % 200 == 0) {
            SilentCrossroads.LOGGER.info("[guide shots] step {} shot {} screen {}", step, shot,
                    mc.screen == null ? "none" : mc.screen.getClass().getName());
        }
        if (wait > 0) {
            wait--;
            return;
        }
        try {
            switch (step) {
                case 0 -> { // title screen: start making a world the way a player would
                    if (mc.screen instanceof TitleScreen) {
                        CreateWorldScreen.openFresh(mc, mc.screen);
                        step = 1;
                        wait = 20;
                    }
                }
                case 1 -> { // press "Create New World" once the screen is ready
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
                case 2 -> { // in the world: unlock every page, then give the chunks a moment
                    if (mc.screen instanceof net.minecraft.client.gui.screens.ConfirmScreen confirm) {
                        // "experimental settings" and similar questions while the world is made: say yes
                        for (var child : confirm.children()) {
                            if (child instanceof Button button) {
                                SilentCrossroads.LOGGER.info("[guide shots] answering '{}' with '{}'",
                                        confirm.getTitle().getString(), button.getMessage().getString());
                                button.onPress();
                                break;
                            }
                        }
                        wait = 40;
                        return;
                    }
                    MinecraftServer server = mc.getSingleplayerServer();
                    if (mc.player != null && mc.level != null && server != null) {
                        run(server, "gamerule sendCommandFeedback false");
                        server.execute(() -> testCombo(server));
                        // gear of every kind in the inventory, for the shading test shot
                        for (String type : GEAR) run(server, "silentcrossroads gear silentgear:" + type + " mixed 1 @a");
                        server.execute(() -> breakFirstSword(server));
                        run(server, "advancement grant @a everything");
                        run(server, "time set noon");
                        run(server, "weather clear");
                        checkAssets(mc);
                        step = 3;
                        wait = 200;
                    }
                }
                case 3 -> { // open the next page
                    if (shot >= SHOTS.length) {
                        SilentCrossroads.LOGGER.info("[guide shots] done: {}", done);
                        io.github.rickygamer28.silentcrossroads.client.shading.ShadingReport.log("guide shots");
                        mc.stop();
                        step = 99;
                        return;
                    }
                    String[] s = SHOTS[shot];
                    var api = vazkii.patchouli.api.PatchouliAPI.get();
                    if (s[0].equals("inventory")) {
                        mc.setScreen(new net.minecraft.client.gui.screens.inventory.InventoryScreen(mc.player));
                    } else if (s[0].equals("landing")) {
                        api.openBookGUI(BOOK);
                    } else {
                        api.openBookEntry(BOOK, ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, s[0]),
                                Integer.parseInt(s[1]));
                    }
                    step = 4;
                    wait = 40;
                }
                case 4 -> { // move the mouse out of the way, clear toasts, then take the picture
                    mc.getToasts().clear();
                    org.lwjgl.glfw.GLFW.glfwSetCursorPos(mc.getWindow().getWindow(), 2, 2);
                    step = 5;
                    wait = 10;
                }
                case 5 -> {
                    String[] s = SHOTS[shot];
                    String name = String.format("guide_%02d_%s_p%s.png", shot, s[0].replace('/', '_'), s[1]);
                    Screenshot.grab(mc.gameDirectory, name, mc.getMainRenderTarget(),
                            msg -> SilentCrossroads.LOGGER.info("[guide shots] {}", msg.getString()));
                    done.add(name);
                    mc.setScreen(null);
                    shot++;
                    step = 3;
                    wait = 10;
                }
                default -> {}
            }
        } catch (Throwable t) {
            SilentCrossroads.LOGGER.error("[guide shots] failed at step {} shot {}", step, shot, t);
            shot++;
            step = shot < SHOTS.length && step >= 3 ? 3 : 99;
            if (step == 99) mc.stop();
        }
    }

    /** Logs every item or block of ours without a name or a model, and Patchouli book problems. */
    private static void checkAssets(Minecraft mc) {
        var models = mc.getModelManager();
        var missing = models.getMissingModel();
        int items = 0, blocks = 0;
        for (var entry : net.minecraft.core.registries.BuiltInRegistries.ITEM.entrySet()) {
            ResourceLocation id = entry.getKey().location();
            if (!id.getNamespace().equals(SilentCrossroads.MOD_ID)) continue;
            items++;
            var item = entry.getValue();
            if (!net.minecraft.client.resources.language.I18n.exists(item.getDescriptionId())) {
                SilentCrossroads.LOGGER.warn("[guide shots] item without a name: {}", id);
            }
            var model = mc.getItemRenderer().getModel(new net.minecraft.world.item.ItemStack(item), null, null, 0);
            if (model == missing) {
                SilentCrossroads.LOGGER.warn("[guide shots] item without a model: {}", id);
            }
        }
        for (var entry : net.minecraft.core.registries.BuiltInRegistries.BLOCK.entrySet()) {
            ResourceLocation id = entry.getKey().location();
            if (!id.getNamespace().equals(SilentCrossroads.MOD_ID)) continue;
            blocks++;
            for (var state : entry.getValue().getStateDefinition().getPossibleStates()) {
                if (mc.getBlockRenderer().getBlockModel(state) == missing
                        && state.getRenderShape() == net.minecraft.world.level.block.RenderShape.MODEL) {
                    SilentCrossroads.LOGGER.warn("[guide shots] block state without a model: {}", state);
                    break;
                }
            }
        }
        SilentCrossroads.LOGGER.info("[guide shots] checked {} items and {} blocks", items, blocks);
    }

    /** Silent Gear gear types given for the inventory shot (every kind the gear shading draws). */
    private static final String[] GEAR = {"sword", "pickaxe", "axe", "shovel", "hoe", "knife", "dagger", "katana",
            "spear", "hammer", "sickle", "fishing_rod", "bow", "crossbow", "slingshot", "shield", "ring", "bracelet",
            "necklace", "helmet", "chestplate", "leggings", "boots", "elytra", "arrow", "trident", "mace", "paxel"};

    /** A combo's discovery advancement is awarded once and is done afterwards (BonusEngine.foundCombo). */
    private static void testCombo(MinecraftServer server) {
        var player = server.getPlayerList().getPlayers().isEmpty() ? null : server.getPlayerList().getPlayers().get(0);
        var holder = server.getAdvancements().get(SilentCrossroads.id("combos/thermal_shock"));
        if (player == null || holder == null) {
            SilentCrossroads.LOGGER.error("[guide shots] combo test: no player or no combos/thermal_shock advancement");
            return;
        }
        boolean before = player.getAdvancements().getOrStartProgress(holder).isDone();
        io.github.rickygamer28.silentcrossroads.bonus.BonusEngine.foundCombo(player, "thermal_shock");
        boolean after = player.getAdvancements().getOrStartProgress(holder).isDone();
        if (before || !after) SilentCrossroads.LOGGER.error("[guide shots] combo test failed: before {} after {}", before, after);
        else SilentCrossroads.LOGGER.info("[guide shots] combo test passed: Thermal Shock found");
    }

    /** The first sword in the inventory, worn down until it breaks: broken gear has its own textures. */
    private static void breakFirstSword(MinecraftServer server) {
        if (server.getPlayerList().getPlayers().isEmpty()) return;
        var inv = server.getPlayerList().getPlayers().get(0).getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            var stack = inv.getItem(i);
            if (stack.getItem() instanceof net.silentchaos512.gear.api.item.GearItem g
                    && g.getGearType().matches(net.silentchaos512.gear.setup.gear.GearTypes.SWORD.get())) {
                stack.setDamageValue(stack.getMaxDamage());
                SilentCrossroads.LOGGER.info("[guide shots] broke a sword for the inventory shot");
                return;
            }
        }
    }

    private static void run(MinecraftServer server, String command) {
        // on the server's own thread: running it from the render thread races the server's tick
        server.execute(() -> server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), command));
    }
}
