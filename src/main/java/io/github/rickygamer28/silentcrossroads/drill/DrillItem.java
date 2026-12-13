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
 * speed and damage), its body of any rod material, and it mines everything a pickaxe or shovel can. It runs on the
 * battery it's built with (any Forge Energy item or block in the silentcrossroads:drill_batteries tag): powered, it
 * mines faster than a pickaxe of its head (drill_speed_multiplier) and each block costs energy by its hardness instead
 * of durability; with no battery or an empty one the motor stalls and it digs no faster than a hand, wearing its
 * durability. Sneak + right-click switches 1x1 / 3x3 / 5x5 (DrillEvents mines the rest); right-click switches drops
 * going straight into the inventory. Upgrade modules (DrillModule) add speed, efficiency, 5x5, capacity, Silk Touch or
 * Fortune, auto-smelting, voiding junk stone and torch placing.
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

    public static boolean hasBattery(ItemStack stack) {
        return stack.getOrDefault(ModComponents.DRILL_CAPACITY.get(), 0) > 0;
    }

    static boolean powered(ItemStack stack) {
        return hasBattery(stack) && GearEnergy.stored(stack) >= Math.max(1, Config.get(Config.DRILL_ENERGY));
    }

    /** 0 for 1x1, 1 for 3x3, 2 for 5x5 (needs the Area module). */
    public static int radius(ItemStack stack) {
        return Math.max(0, Math.min(maxRadius(stack), stack.getOrDefault(ModComponents.MINE_RADIUS.get(), 0)));
    }

    static int maxRadius(ItemStack stack) {
        return DrillModule.AREA.level(stack) > 0 ? 2 : 1;
    }

    public static boolean collects(ItemStack stack) {
        return stack.getOrDefault(ModComponents.DRILL_COLLECT.get(), false);
    }

    @Override
    public float getDestroySpeed(ItemStack stack, BlockState state) {
        if (!powered(stack)) return 1f;   // the motor stalls without power
        float speed = super.getDestroySpeed(stack, state);
        if (speed <= 1f) return speed;    // not a block it mines
        // faster than a pickaxe of the same head, more with Speed modules, slower over a wider area
        float bonus = (float) (Config.get(Config.DRILL_SPEED) * (1 + 0.25 * DrillModule.SPEED.level(stack)));
        float area = switch (radius(stack)) { case 1 -> 0.6f; case 2 -> 0.35f; default -> 1f; };
        return speed * bonus * area;
    }

    /** Energy one block costs this drill: its hardness, less with Efficiency (enchantment and modules). */
    static int cost(ItemStack stack, Level level, BlockState state, BlockPos pos) {
        int efficiency = level.registryAccess().lookup(Registries.ENCHANTMENT)
                .flatMap(reg -> reg.get(Enchantments.EFFICIENCY))
                .map(stack::getEnchantmentLevel).orElse(0);
        float factor = Math.max(0.1f, 1f - 0.15f * efficiency) * Math.max(0.3f, 1f - 0.2f * DrillModule.EFFICIENCY.level(stack));
        return Math.max(1, (int) Math.round(baseCost(state, level, pos) * factor * Config.get(Config.ENERGY_COST)));
    }

    @Override
    public net.minecraft.world.InteractionResultHolder<ItemStack> use(Level level, net.minecraft.world.entity.player.Player player,
                                                                      net.minecraft.world.InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide) {
            if (player.isShiftKeyDown()) {
                // sneak + right-click: 1x1, 3x3, then 5x5 with the Area module
                int next = (radius(stack) + 1) % (maxRadius(stack) + 1);
                stack.set(ModComponents.MINE_RADIUS.get(), next);
                int size = next * 2 + 1;
                player.displayClientMessage(Component.translatable("message.silentcrossroads.area_mine", size, size), true);
            } else {
                // right-click: drops straight into your inventory, on or off
                boolean on = !collects(stack);
                stack.set(ModComponents.DRILL_COLLECT.get(), on);
                player.displayClientMessage(Component.translatable(on ? "message.silentcrossroads.drill.collect_on"
                        : "message.silentcrossroads.drill.collect_off"), true);
            }
        }
        return net.minecraft.world.InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    /** Torch module: in your hand, powered, somewhere dark and roofed over, it puts a torch from your inventory at your feet. */
    @Override
    public void inventoryTick(ItemStack stack, Level level, net.minecraft.world.entity.Entity entity, int slot, boolean selected) {
        super.inventoryTick(stack, level, entity, slot, selected);
        if (level.isClientSide || !selected || level.getGameTime() % 10 != 0) return;
        if (!(entity instanceof net.minecraft.world.entity.player.Player player) || player.isSpectator()) return;
        if (DrillModule.TORCH.level(stack) <= 0 || !powered(stack)) return;
        BlockPos pos = player.blockPosition();
        // dark (block light 7 or less) and away from the sky, so it lights caves and tunnels but not fields at night
        if (level.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, pos) > 7
                || level.getBrightness(net.minecraft.world.level.LightLayer.SKY, pos) > 7) return;
        BlockState torch = net.minecraft.world.level.block.Blocks.TORCH.defaultBlockState();
        if (!level.getBlockState(pos).canBeReplaced() || !level.getFluidState(pos).isEmpty() || !torch.canSurvive(level, pos)) return;
        var inventory = player.getInventory();
        int found = -1;
        for (int i = 0; i < inventory.getContainerSize() && found < 0; i++) {
            if (inventory.getItem(i).is(net.minecraft.world.item.Items.TORCH)) found = i;
        }
        if (found < 0 && !player.getAbilities().instabuild) return;
        if (!level.setBlock(pos, torch, 3)) return;
        if (found >= 0 && !player.getAbilities().instabuild) inventory.getItem(found).shrink(1);
        level.playSound(null, pos, net.minecraft.sounds.SoundEvents.WOOD_PLACE, net.minecraft.sounds.SoundSource.BLOCKS, 0.8f, 1.2f);
    }

    @Override
    public boolean mineBlock(ItemStack stack, Level level, BlockState state, BlockPos pos, LivingEntity entity) {
        if (!level.isClientSide && hasBattery(stack) && state.getDestroySpeed(level, pos) != 0f) {
            if (GearEnergy.spend(stack, cost(stack, level, state, pos))) return true;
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
        int size = radius(stack) * 2 + 1;
        tooltip.add(Component.translatable("tooltip.silentcrossroads.drill.area", size, size).withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatable(collects(stack) ? "tooltip.silentcrossroads.drill.collect_on"
                : "tooltip.silentcrossroads.drill.collect_off").withStyle(ChatFormatting.GRAY));
        for (DrillModule m : DrillModule.values()) {
            int lvl = m.level(stack);
            if (lvl > 0) tooltip.add(Component.translatable("tooltip.silentcrossroads.drill.module",
                    Component.translatable("item.silentcrossroads.drill_module_" + m.id), lvl, m.maxLevel).withStyle(ChatFormatting.DARK_AQUA));
        }
        super.appendHoverText(stack, context, tooltip, flag);
    }
}
