package io.github.rickygamer28.silentcrossroads.drill;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.block.Block;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.level.BlockDropsEvent;
import net.neoforged.neoforge.event.level.BlockEvent;

import java.util.Iterator;

/**
 * The drill at work: in 3x3 or 5x5 mode it breaks the blocks around the one you mine, in the plane facing you (each
 * costs its own energy, through DrillItem.mineBlock, and it stops when the battery runs dry); with collecting on, what
 * it mines goes straight into your inventory (what doesn't fit drops as usual).
 */
public final class DrillEvents {
    private static final ThreadLocal<Boolean> MINING_AREA = ThreadLocal.withInitial(() -> false);

    private DrillEvents() {}

    @SubscribeEvent
    public static void onBreak(BlockEvent.BreakEvent event) {
        if (!(event.getPlayer() instanceof ServerPlayer player) || MINING_AREA.get()) return;
        ItemStack tool = player.getMainHandItem();
        if (!(tool.getItem() instanceof DrillItem) || !DrillItem.powered(tool)) return;
        int radius = DrillItem.radius(tool);
        if (radius <= 0) return;
        ServerLevel level = player.serverLevel();
        BlockPos center = event.getPos();
        BlockState centerState = event.getState();
        if (!tool.isCorrectToolForDrops(centerState)) return;
        float centerHardness = centerState.getDestroySpeed(level, center);
        HitResult hit = player.pick(player.blockInteractionRange(), 1f, false);
        Direction face = hit instanceof BlockHitResult b ? b.getDirection() : Direction.UP;
        MINING_AREA.set(true);
        try {
            for (int a = -radius; a <= radius; a++) {
                for (int b = -radius; b <= radius; b++) {
                    if (a == 0 && b == 0) continue;
                    BlockPos p = switch (face.getAxis()) {
                        case X -> center.offset(0, a, b);
                        case Y -> center.offset(a, 0, b);
                        case Z -> center.offset(a, b, 0);
                    };
                    BlockState s = level.getBlockState(p);
                    float hardness = s.getDestroySpeed(level, p);
                    // only what the drill can mine, and nothing much harder than the block you aimed at
                    if (s.isAir() || hardness < 0 || hardness > centerHardness * 2f + 1f || !tool.isCorrectToolForDrops(s)) continue;
                    if (tool.isEmpty() || !DrillItem.powered(tool)) return;
                    player.gameMode.destroyBlock(p);
                }
            }
        } finally {
            MINING_AREA.set(false);
        }
    }

    public static final TagKey<Item> VOID_ITEMS = TagKey.create(Registries.ITEM, SilentCrossroads.id("drill_void"));
    private static final TagKey<Item> ORES = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("c", "ores"));
    private static final TagKey<Item> RAW = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("c", "raw_materials"));

    /**
     * The drop modules, before collecting: Silk Touch and Fortune re-roll the block's drops as if the drill had that
     * enchantment; Auto-smelt smelts ores and raw ores (what a furnace would); Void deletes junk stone.
     */
    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onModuleDrops(BlockDropsEvent event) {
        ItemStack tool = event.getTool();
        if (!(tool.getItem() instanceof DrillItem)) return;
        ServerLevel level = event.getLevel();
        int silk = DrillModule.SILK_TOUCH.level(tool), fortune = DrillModule.FORTUNE.level(tool);
        if (silk > 0 || fortune > 0) {
            ItemStack enchanted = tool.copy();
            var enchantments = level.registryAccess().registryOrThrow(Registries.ENCHANTMENT);
            if (silk > 0) enchanted.enchant(enchantments.getHolderOrThrow(Enchantments.SILK_TOUCH), 1);
            if (fortune > 0) enchanted.enchant(enchantments.getHolderOrThrow(Enchantments.FORTUNE), fortune);
            BlockPos pos = event.getPos();
            List<ItemStack> drops = Block.getDrops(event.getState(), level, pos, event.getBlockEntity(), event.getBreaker(), enchanted);
            event.getDrops().clear();
            for (ItemStack stack : drops) {
                if (stack.isEmpty()) continue;
                ItemEntity entity = new ItemEntity(level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, stack);
                entity.setDefaultPickUpDelay();
                event.getDrops().add(entity);
            }
            if (silk > 0) event.setDroppedExperience(0);   // no ore experience for a block that drops itself
        }
        boolean smelt = DrillModule.AUTO_SMELT.level(tool) > 0, voids = DrillModule.VOID.level(tool) > 0;
        if (!smelt && !voids) return;
        Iterator<ItemEntity> it = event.getDrops().iterator();
        while (it.hasNext()) {
            ItemEntity drop = it.next();
            ItemStack stack = drop.getItem();
            if (voids && stack.is(VOID_ITEMS)) {
                it.remove();
            } else if (smelt && (stack.is(ORES) || stack.is(RAW))) {
                ItemStack result = smelted(level, stack);
                if (!result.isEmpty()) drop.setItem(result);
            }
        }
    }

    /** What a furnace makes of this stack, the whole stack at once; empty if it doesn't smelt. */
    public static ItemStack smelted(ServerLevel level, ItemStack stack) {
        return level.getRecipeManager().getRecipeFor(RecipeType.SMELTING, new SingleRecipeInput(stack.copyWithCount(1)), level)
                .map(holder -> {
                    ItemStack out = holder.value().getResultItem(level.registryAccess());
                    return out.isEmpty() ? ItemStack.EMPTY : out.copyWithCount(out.getCount() * stack.getCount());
                })
                .orElse(ItemStack.EMPTY);
    }

    @SubscribeEvent(priority = EventPriority.LOW)
    public static void onBlockDrops(BlockDropsEvent event) {
        if (!(event.getBreaker() instanceof ServerPlayer player)) return;
        ItemStack tool = event.getTool();
        if (!(tool.getItem() instanceof DrillItem) || !DrillItem.collects(tool)) return;
        Iterator<ItemEntity> it = event.getDrops().iterator();
        while (it.hasNext()) {
            ItemEntity drop = it.next();
            ItemStack stack = drop.getItem().copy();
            player.getInventory().add(stack);
            if (stack.isEmpty()) it.remove();
            else drop.setItem(stack);
        }
    }
}
