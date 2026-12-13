package io.github.rickygamer28.silentcrossroads.drill;

import net.minecraft.core.HolderLookup;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;
import net.silentchaos512.gear.gear.part.PartInstance;

import javax.annotation.Nullable;
import java.util.List;

/**
 * Builds a drill, shapeless: a Drill Head, a Drill Body and a battery (any Forge Energy item or block in the
 * silentcrossroads:drill_batteries tag). The head and body make the Silent Gear drill; the battery goes in it.
 */
public class DrillAssemblyRecipe extends CustomRecipe {
    public DrillAssemblyRecipe(CraftingBookCategory category) {
        super(category);
    }

    private record Found(ItemStack head, ItemStack body, ItemStack battery) {}

    @Nullable
    private static Found find(CraftingInput input) {
        ItemStack head = ItemStack.EMPTY, body = ItemStack.EMPTY, battery = ItemStack.EMPTY;
        for (int i = 0; i < input.size(); i++) {
            ItemStack s = input.getItem(i);
            if (s.isEmpty()) continue;
            if (s.is(DrillSetup.DRILL.mainPart())) {
                if (!head.isEmpty()) return null;
                head = s;
            } else if (s.is(DrillSetup.BODY.get())) {
                if (!body.isEmpty()) return null;
                body = s;
            } else if (DrillBatteryRecipe.isBattery(s)) {
                if (!battery.isEmpty()) return null;
                battery = s;
            } else {
                return null;
            }
        }
        return head.isEmpty() || body.isEmpty() || battery.isEmpty() ? null : new Found(head, body, battery);
    }

    /** The drill a head and body make (no battery yet), or empty if Silent Gear won't build it. */
    public static ItemStack build(ItemStack head, ItemStack body) {
        PartInstance headPart = PartInstance.from(head.copyWithCount(1));
        PartInstance bodyPart = PartInstance.from(body.copyWithCount(1));
        if (headPart == null || bodyPart == null || !headPart.isValid() || !bodyPart.isValid()) return ItemStack.EMPTY;
        ItemStack drill = DrillSetup.DRILL.gearItem().construct(List.of(headPart, bodyPart));
        drill.setCount(1);
        return drill;
    }

    @Override
    public boolean matches(CraftingInput input, Level level) {
        return find(input) != null;
    }

    @Override
    public ItemStack assemble(CraftingInput input, HolderLookup.Provider registries) {
        Found f = find(input);
        if (f == null) return ItemStack.EMPTY;
        ItemStack drill = build(f.head(), f.body());
        return drill.isEmpty() ? ItemStack.EMPTY : DrillBatteryRecipe.withBattery(drill, f.battery());
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return width * height >= 3;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return DrillSetup.ASSEMBLY_RECIPE.get();
    }
}
