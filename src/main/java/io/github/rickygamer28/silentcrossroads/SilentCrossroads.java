package io.github.rickygamer28.silentcrossroads;

import io.github.rickygamer28.silentcrossroads.compat.metalworks.MetalworksCompat;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

@Mod(SilentCrossroads.MOD_ID)
public class SilentCrossroads {
    public static final String MOD_ID = "silentcrossroads";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    /** True once the Productive Metalworks content (Gear Forge, molten alloy) is registered. */
    public static volatile boolean metalworksLoaded = false;

    public SilentCrossroads(IEventBus modBus, ModContainer container) {
        container.registerConfig(net.neoforged.fml.config.ModConfig.Type.SERVER, Config.SPEC);
        // read right away, before AlloyItems registers the alloys it may leave out
        container.registerConfig(net.neoforged.fml.config.ModConfig.Type.STARTUP, StartupConfig.SPEC);
        if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient()) {
            container.registerConfig(net.neoforged.fml.config.ModConfig.Type.CLIENT, ClientConfig.SPEC);
            ConfigScreen.register(container);
            io.github.rickygamer28.silentcrossroads.client.GuideShots.register();
            io.github.rickygamer28.silentcrossroads.client.GalleryShots.register();
        }
        modBus.addListener(CompatPacks::onAddPackFinders);
        io.github.rickygamer28.silentcrossroads.trait.SilentCrossroadsTraits.register(modBus);
        io.github.rickygamer28.silentcrossroads.trait.ModComponents.register(modBus);
        AlloyItems.register(modBus);
        AlloyCondition.register(modBus);
        GearForgeAlloyRecipe.register(modBus);
        io.github.rickygamer28.silentcrossroads.drill.DrillSetup.register(modBus);
        CrossroadsTab.register(modBus);
        // the item predicate LambDynamicLights uses for glowing gear (compat/dynlights; harmless without it)
        io.github.rickygamer28.silentcrossroads.compat.dynlights.GearLight.register(modBus);
        modBus.addListener(io.github.rickygamer28.silentcrossroads.trait.GearEnergy::registerCapabilities);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.register(io.github.rickygamer28.silentcrossroads.trait.TraitEvents.class);
        // alloy set bonuses and trait combos (not traits: worked out from the gear worn and held)
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.register(io.github.rickygamer28.silentcrossroads.bonus.BonusEngine.class);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(io.github.rickygamer28.silentcrossroads.bonus.BonusCheck::onServerStarted);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(io.github.rickygamer28.silentcrossroads.CraftingCheck::onServerStarted);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(io.github.rickygamer28.silentcrossroads.TraitCheck::onServerStarted);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(ProgressCheck::onServerStarted);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(GearCommand::register);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(ShowcaseCommand::register);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(ExportCommand::register);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(io.github.rickygamer28.silentcrossroads.compat.EpicKnightsCheck::onServerStarted);
        // trait effects are rebuilt on every data reload: drop the cached trait indexes then
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.TagsUpdatedEvent e) ->
                io.github.rickygamer28.silentcrossroads.trait.TraitScan.clearCache());
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(io.github.rickygamer28.silentcrossroads.trait.GearEnergy::onTooltip);
        if (ModList.get().isLoaded("reveriegear")) {
            net.neoforged.neoforge.common.NeoForge.EVENT_BUS.register(io.github.rickygamer28.silentcrossroads.compat.addons.AreaToolBalance.class);
            if (io.github.rickygamer28.silentcrossroads.compat.addons.ReverieAbilities.active()) {
                net.neoforged.neoforge.common.NeoForge.EVENT_BUS.register(io.github.rickygamer28.silentcrossroads.compat.addons.ReverieAbilities.class);
            }
        }
        // Everything that touches Productive Metalworks lives in the compat package and is only
        // class-loaded when the mod is present, so Silent Crossroads still runs without it.
        if (ModList.get().isLoaded(MetalworksCompat.METALWORKS_ID)) {
            LOGGER.info("Productive Metalworks found, enabling the Gear Forge");
            MetalworksCompat.init(modBus);
        }
        // the guide's flags for materials two mods share under different mod ids (tools/mod_aliases.py)
        if (ModList.get().isLoaded("patchouli")) {
            modBus.addListener((net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent e) ->
                    e.enqueueWork(io.github.rickygamer28.silentcrossroads.compat.PatchouliFlags::set));
        }
    }

    /** Whether a mod is loaded; "a|b" (tools/mod_aliases.py): whether any of them is. */
    public static boolean loaded(String mods) {
        for (String mod : mods.split("\\|")) {
            if (ModList.get().isLoaded(mod)) return true;
        }
        return false;
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MOD_ID, path);
    }
}
