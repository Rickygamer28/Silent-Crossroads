package io.github.rickygamer28.silentcrossroads.drill;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

/** An upgrade module for the drill: craft it together with a drill to install it (DrillModuleRecipe). */
public class DrillModuleItem extends Item {
    private final DrillModule module;

    public DrillModuleItem(DrillModule module, Properties properties) {
        super(properties);
        this.module = module;
    }

    public DrillModule module() {
        return module;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.silentcrossroads.drill_module_" + module.id + ".desc").withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatable("tooltip.silentcrossroads.drill_module.max", module.maxLevel).withStyle(ChatFormatting.DARK_GRAY));
        tooltip.add(Component.translatable("tooltip.silentcrossroads.drill_module.how").withStyle(ChatFormatting.DARK_GRAY));
    }
}
