package io.github.rickygamer28.silentcrossroads;

import net.neoforged.neoforge.common.ModConfigSpec;

import java.util.List;
import java.util.Locale;

/**
 * Startup config (config/silentcrossroads-startup.toml): read once when the game starts, before items are registered,
 * so it can leave alloys out entirely. Changing it needs a restart.
 */
public final class StartupConfig {
    private static final ModConfigSpec.Builder BUILDER = new ModConfigSpec.Builder();

    public static final ModConfigSpec.ConfigValue<List<? extends String>> DISABLED_ALLOYS = BUILDER
            .comment("Crossroads alloys to leave out, as if one of their mods weren't installed: no ingot, block, recipe,",
                    "Gear Forge mix, advancement or guide page, and their material can't be made.",
                    "List alloy ids, e.g. [\"kinetic_brass\", \"eternium\"], or \"mod:<mod id>\" to leave out every alloy made",
                    "with that mod, e.g. [\"mod:create\"]. The Gear Forge mixes of other mods' alloys can be listed too",
                    "(\"unobtainium_vibranium_alloy\"). /silentcrossroads export materials lists every alloy id.",
                    "Restart after changing it, and give the server and its players the same list: a player whose list",
                    "differs from the server's may not be able to join.")
            .defineListAllowEmpty("disabled_alloys", List.of(), () -> "", o -> o instanceof String);

    public static final ModConfigSpec SPEC = BUILDER.build();

    private StartupConfig() {}

    private static List<String> entries() {
        if (!SPEC.isLoaded()) return List.of();
        return DISABLED_ALLOYS.get().stream().map(s -> s.trim().toLowerCase(Locale.ROOT)).filter(s -> !s.isEmpty()).toList();
    }

    /** Whether the config leaves this alloy out: its id is listed, or "mod:" one of its mods ("a|b": any of them). */
    public static boolean disabled(String id, List<String> mods) {
        for (String e : entries()) {
            if (e.startsWith("mod:")) {
                String mod = e.substring(4);
                for (String m : mods) {
                    for (String alias : m.split("\\|")) if (alias.equals(mod)) return true;
                }
            } else if (e.equals(id) || e.equals(SilentCrossroads.MOD_ID + ":" + id)) {
                return true;
            }
        }
        return false;
    }

    /** Listed entries that match no alloy at all (likely typos), for a warning in the log. */
    public static List<String> unknown() {
        java.util.Set<String> ids = new java.util.HashSet<>();
        java.util.Set<String> mods = new java.util.HashSet<>();
        for (AlloyData.Entry a : AlloyData.ALLOYS) {
            ids.add(a.id());
            for (String m : a.mods()) mods.addAll(List.of(m.split("\\|")));
        }
        for (AlloyData.Mix m : AlloyData.MIXES) {
            ids.add(m.id());
            mods.addAll(m.mods());
        }
        return entries().stream().filter(e -> e.startsWith("mod:") ? !mods.contains(e.substring(4))
                : !ids.contains(e.startsWith(SilentCrossroads.MOD_ID + ":") ? e.substring(SilentCrossroads.MOD_ID.length() + 1) : e)).toList();
    }
}
