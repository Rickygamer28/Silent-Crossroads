package io.github.rickygamer28.silentcrossroads.trait;

import io.github.rickygamer28.silentcrossroads.Config;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.energy.IEnergyStorage;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.silentchaos512.gear.api.item.GearItem;

import java.util.List;

/**
 * Forge Energy on Silent Gear items. Gear holds energy while it has a trait with an energy_storage hook (the sum of
 * those traits' value_per_level times their level) or, for a drill, a battery. Any FE charger can fill it.
 */
public final class GearEnergy {
    private GearEnergy() {}

    public static int capacity(ItemStack stack) {
        float total = 0f;
        for (TraitScan.Found f : TraitScan.find(stack, ModHookEffect.Hook.ENERGY_STORAGE)) total += f.value();
        long traits = (long) Math.max(0, total * Config.get(Config.ENERGY_CAPACITY));
        // a drill also holds what its battery holds
        long battery = stack.getOrDefault(ModComponents.DRILL_CAPACITY.get(), 0);
        // the drill's Capacity module: 50% more a level
        battery = Math.round(battery * (1 + 0.5 * io.github.rickygamer28.silentcrossroads.drill.DrillModule.CAPACITY.level(stack)));
        return (int) Math.min(Integer.MAX_VALUE, traits + battery);
    }

    public static int stored(ItemStack stack) {
        return Math.min(stack.getOrDefault(ModComponents.ENERGY.get(), 0), capacity(stack));
    }

    /** Takes the energy if the gear has all of it; returns whether it did. Zero always succeeds. */
    public static boolean spend(ItemStack stack, int amount) {
        if (amount <= 0) return true;
        int stored = stored(stack);
        if (stored < amount) return false;
        stack.set(ModComponents.ENERGY.get(), stored - amount);
        return true;
    }

    public static int receive(ItemStack stack, int amount) {
        int capacity = capacity(stack);
        int stored = stored(stack);
        int added = Math.max(0, Math.min(amount, capacity - stored));
        if (added > 0) stack.set(ModComponents.ENERGY.get(), stored + added);
        return added;
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        List<Item> gear = BuiltInRegistries.ITEM.stream().filter(item -> item instanceof GearItem).toList();
        if (gear.isEmpty()) return;
        event.registerItem(Capabilities.EnergyStorage.ITEM,
                (stack, ctx) -> capacity(stack) > 0 ? new Storage(stack) : null, gear.toArray(Item[]::new));
        io.github.rickygamer28.silentcrossroads.compat.ModApis.Mekanism.registerShielding(event,
                gear.stream().filter(i -> i instanceof net.minecraft.world.item.ArmorItem).toList());
    }

    public static void onTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (!(stack.getItem() instanceof GearItem)) return;
        int capacity = capacity(stack);
        if (capacity <= 0) return;
        event.getToolTip().add(Component.translatable("tooltip.silentcrossroads.energy",
                String.format("%,d", stored(stack)), String.format("%,d", capacity)).withStyle(ChatFormatting.RED));
    }

    private record Storage(ItemStack stack) implements IEnergyStorage {
        @Override
        public int receiveEnergy(int toReceive, boolean simulate) {
            if (simulate) return Math.max(0, Math.min(toReceive, capacity(stack) - stored(stack)));
            return receive(stack, toReceive);
        }

        @Override
        public int extractEnergy(int toExtract, boolean simulate) {
            int taken = Math.min(toExtract, stored(stack));
            if (!simulate && taken > 0) stack.set(ModComponents.ENERGY.get(), stored(stack) - taken);
            return taken;
        }

        @Override
        public int getEnergyStored() {
            return stored(stack);
        }

        @Override
        public int getMaxEnergyStored() {
            return capacity(stack);
        }

        @Override
        public boolean canExtract() {
            return true;
        }

        @Override
        public boolean canReceive() {
            return true;
        }
    }
}
