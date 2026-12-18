package io.github.rickygamer28.silentcrossroads.client;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterSpriteSourceTypesEvent;

/** Client only: registers the sprite sources that build the alloy ingot textures (AlloyFusionSource), the add-on
 * part casts' textures (CastShapeSource) and the gear shading bands (GearBandSource). */
public final class AlloyTextures {
    private AlloyTextures() {}

    public static void register(IEventBus modBus) {
        modBus.addListener(AlloyTextures::onSpriteSourceTypes);
        io.github.rickygamer28.silentcrossroads.client.shading.BandedItemModels.register(modBus);
        io.github.rickygamer28.silentcrossroads.client.shading.CrossroadsElytraLayer.register(modBus);
        // the alloy armor textures are copies of Silent Gear's, recoloured: make them again after a resource reload
        modBus.addListener((net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent event) ->
                event.registerReloadListener((net.minecraft.server.packs.resources.ResourceManagerReloadListener)
                        manager -> {
                            AlloyArmorTextures.clear();
                            io.github.rickygamer28.silentcrossroads.client.shading.MaterialPalettes.clear();
                            io.github.rickygamer28.silentcrossroads.client.shading.CrossroadsGearRenderer.clear();
                            io.github.rickygamer28.silentcrossroads.client.shading.ArmorShading.clear();
                            io.github.rickygamer28.silentcrossroads.client.shading.ProjectileShading.clear();
                        }));
    }

    private static void onSpriteSourceTypes(RegisterSpriteSourceTypesEvent event) {
        event.register(ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "alloy_fusion"), AlloyFusionSource.TYPE);
        event.register(ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "cast_shapes"), CastShapeSource.TYPE);
        event.register(ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "gear_bands"),
                io.github.rickygamer28.silentcrossroads.client.shading.GearBandSource.TYPE);
    }
}
