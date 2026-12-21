package io.github.rickygamer28.silentcrossroads.compat;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.TagsUpdatedEvent;
import vazkii.patchouli.api.PatchouliAPI;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * The guide book's config flags. Only class-loaded with Patchouli installed.
 *
 * <ul>
 * <li>silentcrossroads_tinkerer: materials that several mods ship under different mod ids (tools/mod_aliases.py):
 * Patchouli's flags can't put an OR inside an AND, so the pair gets one flag.</li>
 * <li>silentcrossroads_alloy_&lt;id&gt;: whether that Crossroads alloy is in the game (AlloyItems.on), for its page.</li>
 * <li>silentcrossroads_tag_&lt;namespace&gt;_&lt;path&gt;: whether an item tag a guide page shows has any item in this
 * game, so each Materials by Mod page only shows when its material can be made. A page that names a missing item
 * would stop the whole book loading; pages show tags instead and hide when the tag is empty. The tags are listed in
 * guide_tags.json (tools/guide.py). Set when tags arrive, before Patchouli builds the book.</li>
 * </ul>
 */
public final class PatchouliFlags {
    private static List<String> tags;

    private PatchouliFlags() {}

    public static void set() {
        // Ichorium, Ichor and the rest: Thaumaturge Tinkerer, Thaumaturgic Tinkerer or Thaumaturge Tinkers
        PatchouliAPI.get().setConfigFlag("silentcrossroads_tinkerer", SilentCrossroads.loaded("thaumaturge_tinkerer|thaumaturgictinkerer|thaumaturgetinker"));
        // each alloy's page: shown when the alloy is in the game (its mods installed, not left out by the startup config)
        for (io.github.rickygamer28.silentcrossroads.AlloyData.Entry a : io.github.rickygamer28.silentcrossroads.AlloyData.ALLOYS) {
            PatchouliAPI.get().setConfigFlag("silentcrossroads_alloy_" + a.id(), io.github.rickygamer28.silentcrossroads.AlloyItems.on(a.id()));
        }
        // known (and off) until the tags arrive, so a book built before that doesn't ask about unknown flags
        for (String tag : tags()) PatchouliAPI.get().setConfigFlag(flagFor(tag), false);
        NeoForge.EVENT_BUS.addListener(PatchouliFlags::onTags);
    }

    /** The flag a guide page uses for a tag: silentcrossroads_tag_ plus the tag with ':' and '/' as '_'. */
    public static String flagFor(String tag) {
        return "silentcrossroads_tag_" + tag.replace(':', '_').replace('/', '_');
    }

    private static void onTags(TagsUpdatedEvent event) {
        var items = event.getRegistryAccess().lookup(Registries.ITEM).orElse(null);
        if (items == null) return;
        int shown = 0;
        for (String tag : tags()) {
            ResourceLocation id = ResourceLocation.tryParse(tag);
            if (id == null) continue;
            boolean any = items.get(TagKey.create(Registries.ITEM, id)).map(set -> set.size() > 0).orElse(false);
            PatchouliAPI.get().setConfigFlag(flagFor(tag), any);
            if (any) shown++;
        }
        SilentCrossroads.LOGGER.debug("Silent Crossroads guide: {} of {} material pages have items", shown, tags().size());
    }

    private static List<String> tags() {
        if (tags == null) {
            tags = new ArrayList<>();
            try (InputStream in = PatchouliFlags.class.getResourceAsStream("/assets/silentcrossroads/guide_tags.json")) {
                if (in != null) {
                    JsonArray array = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray();
                    array.forEach(e -> tags.add(e.getAsString()));
                }
            } catch (Exception e) {
                SilentCrossroads.LOGGER.warn("Silent Crossroads guide: couldn't read guide_tags.json", e);
            }
        }
        return tags;
    }
}
