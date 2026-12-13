package io.github.rickygamer28.silentcrossroads.drill;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.item.blueprint.IBlueprint;
import net.silentchaos512.gear.setup.gear.PartTypes;

/**
 * The Drill Body Blueprint (kept when crafting) and Template (used up): a Silent Gear blueprint for the rod-type part
 * of a drill, so only the drill body recipe takes it (Silent Gear's own rod recipe wants a blueprint of no gear type).
 */
public class DrillBodyBlueprintItem extends Item implements IBlueprint {
    private final boolean template;

    public DrillBodyBlueprintItem(boolean template, Properties properties) {
        super(properties);
        this.template = template;
    }

    @Override
    public PartType getPartType(ItemStack stack) {
        return PartTypes.ROD.get();
    }

    @Override
    public GearType getGearType(ItemStack stack) {
        return DrillSetup.DRILL_TYPE.get();
    }

    @Override
    public boolean hasCraftingRemainingItem(ItemStack stack) {
        return !template;
    }

    @Override
    public ItemStack getCraftingRemainingItem(ItemStack stack) {
        return template ? ItemStack.EMPTY : stack.copyWithCount(1);
    }
}
