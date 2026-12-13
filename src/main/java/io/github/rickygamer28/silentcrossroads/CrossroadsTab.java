package io.github.rickygamer28.silentcrossroads;

import io.github.rickygamer28.silentcrossroads.compat.metalworks.MetalworksCompat;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The Silent Crossroads creative tab: every item the mod adds. The Crossroads alloy ingots (those whose mods are all
 * installed), then with Productive Metalworks the Gear Forge blocks and the casts for add-on gear parts. The tab
 * hides itself when none of these exist in the pack.
 */
public final class CrossroadsTab {
    private static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, SilentCrossroads.MOD_ID);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.silentcrossroads"))
            .icon(CrossroadsTab::icon)
            .displayItems((params, output) -> {
                io.github.rickygamer28.silentcrossroads.drill.DrillSetup.addCreativeItems(output);
                for (var ingot : AlloyItems.ingots()) output.accept(ingot.get());
                for (var block : AlloyItems.blocks()) output.accept(block.get());
                if (SilentCrossroads.metalworksLoaded) MetalworksCompat.addCreativeItems(output);
            })
            .build());

    private CrossroadsTab() {}

    public static void register(IEventBus modBus) {
        TABS.register(modBus);
    }

    private static ItemStack icon() {
        // the Gear Forge Controller when Productive Metalworks is installed, otherwise the first alloy ingot
        if (SilentCrossroads.metalworksLoaded) return MetalworksCompat.icon();
        if (!AlloyItems.ingots().isEmpty()) return new ItemStack(AlloyItems.ingots().getFirst().get());
        return new ItemStack(Items.IRON_INGOT);
    }
}
