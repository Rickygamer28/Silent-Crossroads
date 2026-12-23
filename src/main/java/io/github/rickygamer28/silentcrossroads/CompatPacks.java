package io.github.rickygamer28.silentcrossroads;

import net.minecraft.network.chat.Component;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.AddPackFindersEvent;

import java.util.List;

/**
 * Data that only works when another mod is installed lives in {@code compat/<modid>} and is added as an
 * always-on built-in data pack only when that mod is loaded. Silent Gear can't skip a trait whose attribute
 * doesn't exist, and NeoForge warns about data maps whose type doesn't exist, so this keeps the log clean.
 * The packs for other Silent Gear add-ons (Dragons SGear Compat, TheAlest's SilentGear Addons) blank out their
 * materials for items Silent Crossroads already makes a material from, so each item has one material.
 */
public final class CompatPacks {
    private static final List<String> MODS = List.of("alexsmobs", "apothic_attributes", "aquaculture", "ars_nouveau",
            "cataclysm", "dragons_sgear_compat", "hybrid_aquatic", "iceandfire", "irons_spellbooks", "malum", "occultism",
            "pastel", "productivemetalworks", "thaumaturge", "the_bumblezone", "thealestsilentaddons", "tide",
            "twilightforest");

    private CompatPacks() {}

    public static void onAddPackFinders(AddPackFindersEvent event) {
        if (event.getPackType() != PackType.SERVER_DATA) return;
        for (String mod : MODS) {
            if (!ModList.get().isLoaded(mod)) continue;
            event.addPackFinders(SilentCrossroads.id("compat/" + mod), PackType.SERVER_DATA,
                    Component.literal("Silent Crossroads: " + mod), PackSource.BUILT_IN, true, Pack.Position.TOP);
        }
    }
}
