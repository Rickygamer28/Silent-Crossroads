package io.github.rickygamer28.silentcrossroads.drill;

import io.github.rickygamer28.silentcrossroads.Config;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import io.github.rickygamer28.silentcrossroads.trait.GearEnergy;
import io.github.rickygamer28.silentcrossroads.trait.ModComponents;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.common.ItemAbility;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.core.component.GearPropertiesData;
import net.silentchaos512.gear.item.gear.GearPickaxeItem;
import net.silentchaos512.gear.util.GearHelper;

import java.util.List;
import java.util.function.Supplier;

/**
 * A Silent Gear drill, after Super Multi Drills: its head is made of any main material (which sets its harvest tier,
 * speed and damage) and it mines everything a pickaxe or shovel can. It runs on the battery put in it in the crafting
 * grid (any Forge Energy item or block in the silentcrossroads:drill_batteries tag): powered, each block costs energy
 * by its hardness instead of durability; with no battery or an empty one the motor stalls and it digs no faster than
 * a hand, wearing its durability. Any FE charger refills it.
 */
public class DrillItem extends GearPickaxeItem {
    public static final TagKey<Block> MINEABLE = TagKey.create(Registries.BLOCK, SilentCrossroads.id("mineable/drill"));

    public DrillItem(Supplier<GearType> gearType) {
        super(gearType);
    }

    @Override
    public boolean canPerformAction(ItemStack stack, ItemAbility ability) {
        if (GearHelper.isBroken(stack)) return false;
        return ability == ItemAbilities.PICKAXE_DIG || ability == ItemAbilities.SHOVEL_DIG;
    }

    @Override
    public TagKey<Block> getToolBlockSet(GearPropertiesData properties) {
        return MINEABLE;
    }

    /** Energy one block costs, before Efficiency. */
    static int baseCost(BlockState state, Level level, BlockPos pos) {
        float hardness = Math.max(0f, state.getDestroySpeed(level, pos));
        return Math.max(1, Math.round((float) (Config.get(Config.DRILL_ENERGY) * (1f + hardness))));
    }

    static boolean hasBattery(ItemStack stack) {
        return stack.getOrDefault(ModComponents.DRILL_CAPACITY.get(), 0) > 0;
    }

    static boolean powered(ItemStack stack) {
        return hasBattery(stack) && GearEnergy.stored(stack) >= Math.max(1, Config.get(Config.DRILL_ENERGY));
    }

    @Override
    public float getDestroySpeed(ItemStack stack, BlockState state) {
        return powered(stack) ? super.getDestroySpeed(stack, state) : 1f;   // the motor stalls without power
    }

    @Override
    public boolean mineBlock(ItemStack stack, Level level, BlockState state, BlockPos pos, LivingEntity entity) {
        if (!level.isClientSide && hasBattery(stack) && state.getDestroySpeed(level, pos) != 0f) {
            int efficiency = level.registryAccess().lookup(Registries.ENCHANTMENT)
                    .flatMap(reg -> reg.get(Enchantments.EFFICIENCY))
                    .map(stack::getEnchantmentLevel).orElse(0);
            int cost = Math.max(1, Math.round(baseCost(state, level, pos) * Math.max(0.1f, 1f - 0.15f * efficiency)));
            if (GearEnergy.spend(stack, (int) Math.round(cost * Config.get(Config.ENERGY_COST)))) return true;
        }
        return super.mineBlock(stack, level, state, pos, entity);
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        if (!hasBattery(stack)) return super.getBarWidth(stack);
        int capacity = GearEnergy.capacity(stack);
        return capacity <= 0 ? 0 : Math.round(13f * GearEnergy.stored(stack) / capacity);
    }

    @Override
    public int getBarColor(ItemStack stack) {
        if (!hasBattery(stack)) return super.getBarColor(stack);
        int capacity = GearEnergy.capacity(stack);
        float f = capacity <= 0 ? 0f : (float) GearEnergy.stored(stack) / capacity;
        return Mth.hsvToRgb(0.0f + 0.02f * f, 0.85f, 0.55f + 0.45f * f);   // dark to bright red as it fills
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return hasBattery(stack) || super.isBarVisible(stack);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        ItemStack battery = stack.getOrDefault(ModComponents.DRILL_BATTERY.get(), ItemStack.EMPTY);
        tooltip.add(battery.isEmpty()
                ? Component.translatable("tooltip.silentcrossroads.drill.no_battery").withStyle(ChatFormatting.GRAY)
                : Component.translatable("tooltip.silentcrossroads.drill.battery", battery.getHoverName())
                        .withStyle(ChatFormatting.GRAY));
        super.appendHoverText(stack, context, tooltip, flag);
    }
}
