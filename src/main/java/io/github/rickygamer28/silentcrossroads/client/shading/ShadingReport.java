package io.github.rickygamer28.silentcrossroads.client.shading;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.commands.Commands;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.GearTypes;
import net.silentchaos512.gear.setup.gear.PartTypes;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * /crossroads_shading report (client side, anyone): where gear shading took each material's colours from (its item's
 * texture, an off-screen drawing of its item, its alloy colours, an override, or the display colour, and why), and the
 * colours and outline it picked, written to
 * silentcrossroads/shading_report.txt in the game folder. Materials that fell back to the display colour come first.
 * Its own command name: a client command under /silentcrossroads would hide the server's /silentcrossroads commands.
 */
public final class ShadingReport {
    private ShadingReport() {}

    public static void register() {
        NeoForge.EVENT_BUS.addListener(ShadingReport::onCommands);
    }

    private static void onCommands(RegisterClientCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("crossroads_shading")
                .then(Commands.literal("report").executes(ctx -> run())));
    }

    private record Row(String id, String item, String source, String colours, boolean fellBack) {}

    /** The report's lines: a summary, the materials on the display colour, then the ones read from their item. */
    public static List<String> lines() {
        GearType sword = GearTypes.SWORD.get();
        PartType main = PartTypes.MAIN.get();
        List<Row> rows = new ArrayList<>();
        Map<String, Integer> counts = new TreeMap<>();
        for (Map.Entry<ResourceLocation, Material> entry : SgRegistries.MATERIAL.entrySet()) {
            ResourceLocation id = entry.getKey();
            Material material = entry.getValue();
            if (id == null || material == null) continue;
            String item = "-", source, colours = "-";
            boolean fellBack;
            try {
                MaterialInstance inst = MaterialInstance.of(material);
                ItemStack stack = MaterialPalettes.pickItem(inst);
                if (!stack.isEmpty()) item = BuiltInRegistries.ITEM.getKey(stack.getItem()).toString();
                MaterialPalettes.Result r = MaterialPalettes.explain(inst, sword, main);
                source = r.source();
                fellBack = r.fellBack();
                colours = hex(r.palette().frames[0]);
                if (r.palette().outline >= 0) colours += String.format(" (outline #%06X)", r.palette().outline & 0xFFFFFF);
            } catch (Throwable t) {
                source = "display colour: error (" + t + ")";
                fellBack = true;
            }
            rows.add(new Row(id.toString(), item, source, colours, fellBack));
            String group = fellBack ? "display colour" : source;
            counts.merge(group, 1, Integer::sum);
        }
        rows.sort((a, b) -> a.fellBack() != b.fellBack() ? (a.fellBack() ? -1 : 1) : a.id().compareTo(b.id()));
        long missed = rows.stream().filter(Row::fellBack).count();

        List<String> lines = new ArrayList<>();
        lines.add("Silent Crossroads gear shading: where each material's colours come from");
        lines.add(rows.size() + " materials, " + missed + " on the display colour (their item's colours couldn't be read)");
        lines.add("");
        counts.forEach((k, v) -> lines.add(String.format("%5d  %s", v, k)));
        lines.add("");
        lines.add("== On the display colour ==");
        lines.add("material\titem\twhy\tcolour");
        for (Row r : rows) if (r.fellBack()) lines.add(r.id() + "\t" + r.item() + "\t" + r.source() + "\t" + r.colours());
        lines.add("");
        lines.add("== Read from the item ==");
        lines.add("material\titem\tfrom\tcolours");
        for (Row r : rows) if (!r.fellBack()) lines.add(r.id() + "\t" + r.item() + "\t" + r.source() + "\t" + r.colours());
        return lines;
    }

    /**
     * For the CI game runs (GuideShots, GalleryShots): the summary, every material on the display colour and a few
     * hand-tuned ones go to the log, where the job log shows them.
     */
    public static void log(String tag) {
        List<String> lines = lines();
        boolean read = false;
        for (String line : lines) {
            if (line.startsWith("== Read from the item")) read = true;
            if (!read || line.startsWith("==") || WATCH.stream().anyMatch(line::startsWith)) {
                if (!line.isEmpty()) SilentCrossroads.LOGGER.info("[{}] gear shading: {}", tag, line);
            }
        }
    }

    /** Materials with hand-made overrides, logged so a CI run shows what they came out as. */
    private static final List<String> WATCH = List.of("silentcrossroads:dragon_heart\t", "silentcrossroads:hellforged",
            "silentcrossroads:overcharged_allthemodium\t", "silentcrossroads:true_perfect_buddysteel\t",
            "silentcrossroads:perfect_buddysteel\t", "silentgear:iron\t", "silentgear:diamond\t");

    private static int run() {
        Minecraft mc = Minecraft.getInstance();
        List<String> lines = lines();
        String summary = lines.get(1);
        Path file = mc.gameDirectory.toPath().resolve(SilentCrossroads.MOD_ID).resolve("shading_report.txt");
        try {
            Files.createDirectories(file.getParent());
            Files.write(file, lines, StandardCharsets.UTF_8);
        } catch (IOException e) {
            say(Component.literal("Couldn't write the shading report: " + e.getMessage()).withStyle(ChatFormatting.RED));
            return 0;
        }
        String path = file.toAbsolutePath().toString();
        say(Component.literal("Gear shading: " + summary + ". Report: ").append(Component.literal(file.getFileName().toString())
                .withStyle(s -> s.withUnderlined(true).withColor(ChatFormatting.AQUA)
                        .withClickEvent(new ClickEvent(ClickEvent.Action.OPEN_FILE, path)))));
        return lines.size();
    }

    private static String hex(int[] colours) {
        StringBuilder b = new StringBuilder();
        for (int c : colours) {
            if (!b.isEmpty()) b.append(' ');
            b.append(String.format("#%06X", c & 0xFFFFFF));
        }
        return b.toString();
    }

    private static void say(Component message) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null) mc.player.displayClientMessage(message, false);
    }
}
