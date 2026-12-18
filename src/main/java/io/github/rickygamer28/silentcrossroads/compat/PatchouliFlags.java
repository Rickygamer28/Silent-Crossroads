package io.github.rickygamer28.silentcrossroads.compat;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import vazkii.patchouli.api.PatchouliAPI;

/**
 * Guide book flags for materials that two mods ship under different mod ids (tools/mod_aliases.py): Patchouli's
 * flags can't put an OR inside an AND, so the guide uses one config flag per pair, set here. Only class-loaded with
 * Patchouli installed.
 */
public final class PatchouliFlags {
    private PatchouliFlags() {}

    public static void set() {
        // Ichorium, Ichor and the rest: Thaumaturge Tinkerer or Thaumaturgic Tinkerer
        PatchouliAPI.get().setConfigFlag("silentcrossroads_tinkerer", SilentCrossroads.loaded("thaumaturge_tinkerer|thaumaturgictinkerer"));
    }
}
