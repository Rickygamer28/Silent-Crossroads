package io.github.rickygamer28.silentcrossroads.compat;

import io.github.rickygamer28.silentcrossroads.AlloyData;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.SgRegistries;

import java.util.ArrayList;
import java.util.List;

/**
 * Checks at server start, when Epic Knights is installed and the JVM runs with -Dsilentcrossroads.selftest=true (the CI
 * server test does), that its compat works: Epic Knights' steel ingot is Silent Gear's Steel material (through
 * c:ingots/steel), its Steel Chainmail is our chainmail lining, with Productive Metalworks Steel melts into Molten
 * Steel (so its parts cast and it goes in the Gear Forge), and every steel alloy whose mods are installed has its
 * ingot, block, material and recipes. Anything wrong is logged as an error, which fails the CI run.
 */
public final class EpicKnightsCheck {
    private static final String EPIC_KNIGHTS = "magistuarmory";
    private static final String METALWORKS = "productivemetalworks";

    private EpicKnightsCheck() {}

    public static void onServerStarted(ServerStartedEvent event) {
        if (!Boolean.getBoolean("silentcrossroads.selftest") || !ModList.get().isLoaded(EPIC_KNIGHTS)) return;
        List<String> problems = new ArrayList<>();
        try {
            run(event.getServer(), problems);
        } catch (Throwable t) {
            problems.add("crashed: " + t);
        }
        if (problems.isEmpty()) {
            SilentCrossroads.LOGGER.info("[epic knights check] passed");
        } else {
            for (String p : problems) SilentCrossroads.LOGGER.error("[epic knights check] FAILED: {}", p);
        }
    }

    private static Item item(String id) {
        return BuiltInRegistries.ITEM.get(ResourceLocation.parse(id));
    }

    private static void materialOf(List<String> problems, String itemId, String materialId) {
        Item item = item(itemId);
        if (item == Items.AIR) {
            problems.add(itemId + " isn't registered");
            return;
        }
        MaterialInstance material = MaterialInstance.from(new ItemStack(item));
        ResourceLocation got = material == null ? null : material.getId();
        if (got == null || !got.toString().equals(materialId)) {
            problems.add(itemId + " is the Silent Gear material " + got + ", not " + materialId);
        } else {
            SilentCrossroads.LOGGER.info("[epic knights check] {} is the material {}", itemId, materialId);
        }
    }

    private static void recipe(MinecraftServer server, List<String> problems, String id) {
        if (server.getRecipeManager().byKey(ResourceLocation.parse(id)).isEmpty()) problems.add("recipe " + id + " didn't load");
    }

    private static void run(MinecraftServer server, List<String> problems) {
        materialOf(problems, "magistuarmory:steel_ingot", "silentgear:steel");
        materialOf(problems, "magistuarmory:steel_chainmail", "silentcrossroads:steel_chainmail");
        boolean metalworks = ModList.get().isLoaded(METALWORKS);
        if (metalworks) {
            var fluid = io.github.rickygamer28.silentcrossroads.compat.metalworks.MetalMaterialMap.fluidOf(
                    server.overworld(), ResourceLocation.parse("silentgear:steel"));
            String fluidId = fluid == null ? null : BuiltInRegistries.FLUID.getKey(fluid).toString();
            if (!"productivemetalworks:molten_steel".equals(fluidId)) {
                problems.add("Silent Gear's Steel melts into " + fluidId + ", not productivemetalworks:molten_steel");
            }
            // Productive Metalworks' own recipes: Molten Steel casts into Epic Knights' steel
            recipe(server, problems, "productivemetalworks:casting/magistuarmory/steel_ingot");
        }
        for (AlloyData.Entry alloy : AlloyData.ALLOYS) {
            if (!alloy.mods().contains(EPIC_KNIGHTS) || !io.github.rickygamer28.silentcrossroads.AlloyItems.on(alloy.id())) continue;
            String id = alloy.id();
            if (item(SilentCrossroads.MOD_ID + ":" + id + "_ingot") == Items.AIR) problems.add(id + " ingot isn't registered");
            if (item(SilentCrossroads.MOD_ID + ":" + id + "_block") == Items.AIR) problems.add(id + " block isn't registered");
            if (SgRegistries.MATERIAL.get(SilentCrossroads.id(id)) == null) problems.add(id + " material didn't load");
            materialOf(problems, SilentCrossroads.MOD_ID + ":" + id + "_ingot", SilentCrossroads.MOD_ID + ":" + id);
            recipe(server, problems, SilentCrossroads.MOD_ID + ":alloy_block/" + id + "_block");
            if (metalworks) {
                recipe(server, problems, SilentCrossroads.MOD_ID + ":casting/" + id + "_ingot");
                recipe(server, problems, SilentCrossroads.MOD_ID + ":casting/" + id + "_block");
                recipe(server, problems, SilentCrossroads.MOD_ID + ":melting/" + id + "_block");
            } else {
                recipe(server, problems, SilentCrossroads.MOD_ID + ":alloy/" + id);
            }
            SilentCrossroads.LOGGER.info("[epic knights check] {} is in the game", id);
        }
    }
}
