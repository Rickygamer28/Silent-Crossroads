package io.github.rickygamer28.silentcrossroads.drill;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.trait.GearEnergy;
import io.github.rickygamer28.silentcrossroads.trait.ModComponents;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.energy.IEnergyStorage;

import javax.annotation.Nullable;

/**
 * Puts a battery in a drill, or swaps it: a drill plus any Forge Energy item or block from the
 * silentcrossroads:drill_batteries tag (Mekanism energy cubes and tablets, Draconic Evolution capacitors, Powah
 * batteries and energy cells, ...). The drill then holds what the battery holds, and takes the battery's charge. A
 * battery already in the drill comes back out with the drill's charge in it. A drill on its own gives its battery back.
 */
public class DrillBatteryRecipe extends CustomRecipe {
    public static final TagKey<Item> BATTERIES = TagKey.create(Registries.ITEM, SilentCrossroads.id("drill_batteries"));

    public DrillBatteryRecipe(CraftingBookCategory category) {
        super(category);
    }

    private record Found(ItemStack drill, ItemStack battery) {}

    @Nullable
    private static Found find(CraftingInput input) {
        ItemStack drill = ItemStack.EMPTY, battery = ItemStack.EMPTY;
        for (int i = 0; i < input.size(); i++) {
            ItemStack s = input.getItem(i);
            if (s.isEmpty()) continue;
            if (s.getItem() instanceof DrillItem) {
                if (!drill.isEmpty()) return null;
                drill = s;
            } else if (isBattery(s)) {
                if (!battery.isEmpty()) return null;
                battery = s;
            } else {
                return null;
            }
        }
        if (drill.isEmpty()) return null;
        if (battery.isEmpty() && !DrillItem.hasBattery(drill)) return null;   // nothing to do
        return new Found(drill, battery);
    }

    @Nullable
    private static IEnergyStorage energyOf(ItemStack stack) {
        return stack.getCapability(Capabilities.EnergyStorage.ITEM);
    }

    public static int capacityOf(ItemStack stack) {
        IEnergyStorage e = energyOf(stack.copyWithCount(1));
        return e == null ? 0 : e.getMaxEnergyStored();
    }

    @Override
    public boolean matches(CraftingInput input, Level level) {
        return find(input) != null;
    }

    @Override
    public ItemStack assemble(CraftingInput input, HolderLookup.Provider registries) {
        Found f = find(input);
        if (f == null) return ItemStack.EMPTY;
        ItemStack drill = f.drill().copyWithCount(1);
        if (f.battery().isEmpty()) {
            drill.remove(ModComponents.DRILL_BATTERY.get());
            drill.remove(ModComponents.DRILL_CAPACITY.get());
            drill.set(ModComponents.ENERGY.get(), Math.min(drill.getOrDefault(ModComponents.ENERGY.get(), 0), GearEnergy.capacity(drill)));
            return drill;
        }
        return withBattery(drill, f.battery());
    }

    /** True for an item that can power a drill: in the drill_batteries tag and holding Forge Energy. */
    public static boolean isBattery(ItemStack stack) {
        return !stack.isEmpty() && stack.is(BATTERIES) && capacityOf(stack) > 0;
    }

    /** The drill with this battery in it: it holds what the battery holds and takes its charge. */
    public static ItemStack withBattery(ItemStack drill, ItemStack batteryStack) {
        ItemStack battery = batteryStack.copyWithCount(1);
        IEnergyStorage e = energyOf(battery);
        int capacity = e == null ? 0 : e.getMaxEnergyStored();
        int stored = e == null ? 0 : e.getEnergyStored();
        drill.set(ModComponents.DRILL_BATTERY.get(), battery);
        drill.set(ModComponents.DRILL_CAPACITY.get(), capacity);
        drill.set(ModComponents.ENERGY.get(), Math.min(stored, GearEnergy.capacity(drill)));
        return drill;
    }

    @Override
    public NonNullList<ItemStack> getRemainingItems(CraftingInput input) {
        NonNullList<ItemStack> out = NonNullList.withSize(input.size(), ItemStack.EMPTY);
        Found f = find(input);
        if (f == null || !DrillItem.hasBattery(f.drill())) return out;
        // the old battery comes back, with the drill's charge put back into it
        ItemStack old = f.drill().getOrDefault(ModComponents.DRILL_BATTERY.get(), ItemStack.EMPTY).copy();
        if (old.isEmpty()) return out;
        IEnergyStorage e = energyOf(old);
        if (e != null) {
            int target = GearEnergy.stored(f.drill());
            int now = e.getEnergyStored();
            if (target > now) e.receiveEnergy(target - now, false);
            else if (target < now) e.extractEnergy(now - target, false);
        }
        for (int i = 0; i < input.size(); i++) {
            if (input.getItem(i).getItem() instanceof DrillItem) {
                out.set(i, old);
                break;
            }
        }
        return out;
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return width * height >= 1;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return DrillSetup.BATTERY_RECIPE.get();
    }
}
