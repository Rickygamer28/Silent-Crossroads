package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.setup.gear.PartTypes;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The Gear Forge: an alloy mixer for the Productive Metalworks Foundry.
 *
 * <p>Structure (3x3, two layers high), seen from above, with the controller (C) facing outward:
 * <pre>
 *  bottom layer      top layer
 *    B B B            B B B
 *    B B B            B . B     . = open basin (air)
 *    B B B            B C B     C = controller, any B on the top ring may be a Link
 * </pre>
 * At least one top-ring brick must be a Gear Forge Link touching a Productive Metalworks Foundry drain.
 *
 * <p>Metals are poured from the Foundry into the basin; Mix turns them into molten alloy and pours it
 * back into the Foundry, where it can be cast into ingots or parts.
 */
public class GearForgeBlockEntity extends BlockEntity implements MenuProvider {
    public static final int STATUS_NOT_FORMED = 0;
    public static final int STATUS_NO_FOUNDRY = 1;
    public static final int STATUS_READY = 2;

    // Button ids stay small: vanilla sends them in a tiny packet field
    public static final int BUTTON_MIX = 0;
    public static final int BUTTON_DUMP = 1;
    public static final int BUTTON_PULL = 10;
    public static final int BUTTON_PULL_ALL = 30;
    public static final int BUTTON_RETURN = 50;
    public static final int BUTTON_RETURN_ALL = 60;

    /** Most ingots' worth of metal the basin holds. */
    public static final int MAX_UNITS = 32;
    /** Same limit as Silent Gear's Metal Alloyer. */
    public static final int MAX_METALS = 6;
    /** Rows shown in the Foundry list. */
    public static final int MAX_VIEW = 9;

    private static final TagKey<Block> FOUNDRY_DRAINS = TagKey.create(Registries.BLOCK,
            ResourceLocation.fromNamespaceAndPath(MetalworksCompat.METALWORKS_ID, "foundry_drains"));

    /** Molten metal waiting in the basin, in the order it was added. */
    private final List<MetalStack> basin = new ArrayList<>();
    /** Metals currently in the connected Foundry that can be mixed, synced to the client for the screen. */
    private final List<MetalStack> foundryView = new ArrayList<>();

    private final List<BlockPos> links = new ArrayList<>();
    private int status = STATUS_NOT_FORMED;
    private Component message = Component.empty();
    private boolean messageIsError = false;
    private int ticks = 0;

    public GearForgeBlockEntity(BlockPos pos, BlockState state) {
        super(MetalworksCompat.GEAR_FORGE_BLOCK_ENTITY.get(), pos, state);
    }

    // ------------------------------------------------------------------ accessors used by the screen

    public List<MetalStack> getBasin() {
        return basin;
    }

    public List<MetalStack> getFoundryView() {
        return foundryView;
    }

    public int getStatus() {
        return status;
    }

    /** Last result of a button press (empty if none). Cleared when the basin changes. */
    public Component getMessage() {
        return message;
    }

    public boolean isMessageError() {
        return messageIsError;
    }

    public int getBasinUnitCount() {
        int total = 0;
        for (MetalStack stack : basin) total += stack.ingots();
        return total;
    }

    // ------------------------------------------------------------------ ticking

    public void serverTick() {
        ticks++;
        if (ticks % 20 == 0) {
            checkStructureNow();
        } else if (ticks % 10 == 0) {
            if (refreshFoundryView()) sync();
        }
    }

    public void checkStructureNow() {
        if (level == null || level.isClientSide) return;

        int oldStatus = status;
        links.clear();
        boolean formed = checkStructure();
        if (!formed) {
            status = STATUS_NOT_FORMED;
        } else {
            status = findFoundry() != null ? STATUS_READY : STATUS_NO_FOUNDRY;
        }

        BlockState state = getBlockState();
        if (state.hasProperty(GearForgeControllerBlock.FORMED) && state.getValue(GearForgeControllerBlock.FORMED) != formed) {
            level.setBlock(worldPosition, state.setValue(GearForgeControllerBlock.FORMED, formed), Block.UPDATE_ALL);
        }

        boolean viewChanged = refreshFoundryView();
        if (oldStatus != status || viewChanged) {
            sync();
        }
    }

    private boolean checkStructure() {
        assert level != null;
        BlockState state = getBlockState();
        if (!state.hasProperty(HorizontalDirectionalBlock.FACING)) return false;

        Direction facing = state.getValue(HorizontalDirectionalBlock.FACING);
        BlockPos center = worldPosition.relative(facing.getOpposite());

        // The basin opening must be empty
        if (!level.isEmptyBlock(center)) return false;

        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                // Bottom layer: all bricks
                BlockPos below = center.offset(dx, -1, dz);
                if (!level.getBlockState(below).is(MetalworksCompat.GEAR_FORGE_BRICKS.get())) return false;

                if (dx == 0 && dz == 0) continue;

                // Top ring: bricks, links, and this controller
                BlockPos ring = center.offset(dx, 0, dz);
                if (ring.equals(worldPosition)) continue;
                BlockState ringState = level.getBlockState(ring);
                if (ringState.is(MetalworksCompat.GEAR_FORGE_LINK.get())) {
                    links.add(ring.immutable());
                } else if (!ringState.is(MetalworksCompat.GEAR_FORGE_BRICKS.get())) {
                    return false;
                }
            }
        }
        return !links.isEmpty();
    }

    /** The Foundry's fluid handler, reached through a drain touching one of the links. */
    @Nullable
    private IFluidHandler findFoundry() {
        if (level == null) return null;
        for (BlockPos link : links) {
            for (Direction dir : Direction.values()) {
                BlockPos neighbor = link.relative(dir);
                if (!level.getBlockState(neighbor).is(FOUNDRY_DRAINS)) continue;
                IFluidHandler handler = level.getCapability(Capabilities.FluidHandler.BLOCK, neighbor, dir.getOpposite());
                if (handler != null) return handler;
            }
        }
        return null;
    }

    /** @return true if what the screen shows has changed */
    private boolean refreshFoundryView() {
        if (level == null) return false;

        List<MetalStack> newView = new ArrayList<>();
        IFluidHandler handler = status == STATUS_READY ? findFoundry() : null;
        if (handler == null && status == STATUS_READY) {
            status = STATUS_NO_FOUNDRY;
        }

        if (handler != null) {
            for (int tank = 0; tank < handler.getTanks() && newView.size() < MAX_VIEW; tank++) {
                MetalStack metal = toMetal(handler.getFluidInTank(tank));
                if (metal != null && metal.ingots() >= 1) {
                    newView.add(metal);
                }
            }
        }

        boolean changed = newView.size() != foundryView.size();
        for (int i = 0; !changed && i < newView.size(); i++) {
            changed = !newView.get(i).sameAs(foundryView.get(i));
        }
        if (changed) {
            foundryView.clear();
            foundryView.addAll(newView);
        }
        return changed;
    }

    /** Wraps a fluid with its Silent Gear metal, or null if it isn't a plain metal Silent Gear can alloy. */
    @Nullable
    private MetalStack toMetal(FluidStack fluid) {
        if (level == null || fluid.isEmpty() || MoltenAlloy.is(fluid)) return null;
        MetalMaterialMap.Entry entry = MetalMaterialMap.get(level, fluid);
        if (entry == null) {
            // not a Silent Gear metal, but a Crossroads alloy input (Fluix, Bedrockium...)
            return isAlloyInput(level, fluid) ? new MetalStack(fluid.copy(), MoltenAlloy.INGOT, fluid.getHoverName()) : null;
        }
        return new MetalStack(fluid.copy(), entry.unitAmount(), materialName(entry, fluid));
    }

    private static Component materialName(MetalMaterialMap.Entry entry, FluidStack fluid) {
        try {
            Component name = entry.instance().getDisplayName(PartTypes.MAIN.get(), ItemStack.EMPTY);
            if (!name.getString().isBlank()) return name;
        } catch (Exception ignored) {
            // fall through to the fluid's own name
        }
        return fluid.getHoverName();
    }

    // ------------------------------------------------------------------ button actions (server side)

    public void handleButton(int id, Player player) {
        if (level == null || level.isClientSide) return;

        try {
            if (id == BUTTON_MIX) {
                mix();
            } else if (id == BUTTON_DUMP) {
                returnAll();
            } else if (id >= BUTTON_RETURN_ALL) {
                returnUnits(id - BUTTON_RETURN_ALL, Integer.MAX_VALUE);
            } else if (id >= BUTTON_RETURN) {
                returnUnits(id - BUTTON_RETURN, 1);
            } else if (id >= BUTTON_PULL_ALL) {
                pullUnits(id - BUTTON_PULL_ALL, Integer.MAX_VALUE);
            } else if (id >= BUTTON_PULL) {
                pullUnits(id - BUTTON_PULL, 1);
            }
        } catch (Exception e) {
            SilentCrossroads.LOGGER.error("Gear Forge at {}: button {} failed", worldPosition, id, e);
            error("crashed", e.getClass().getSimpleName());
        }
        sync();
    }

    private void pullUnits(int index, int wantedIngots) {
        if (index < 0 || index >= foundryView.size()) return;
        IFluidHandler foundry = findFoundry();
        if (foundry == null) {
            error("no_foundry");
            return;
        }

        MetalStack wanted = foundryView.get(index);
        int space = MAX_UNITS - getBasinUnitCount();
        if (space <= 0) {
            error("basin_full", MAX_UNITS);
            return;
        }
        int basinIndex = indexInBasin(wanted.fluid);
        if (basinIndex < 0 && basin.size() >= MAX_METALS) {
            error("too_many_metals", MAX_METALS);
            return;
        }

        int ingots = Math.min(wantedIngots, space);
        FluidStack request = wanted.fluid.copyWithAmount(wanted.unit * ingots);
        FluidStack simulated = foundry.drain(request, IFluidHandler.FluidAction.SIMULATE);
        int canTake = simulated.getAmount() / wanted.unit;
        if (canTake <= 0) {
            error("not_enough_metal");
            return;
        }
        FluidStack drained = foundry.drain(wanted.fluid.copyWithAmount(wanted.unit * canTake), IFluidHandler.FluidAction.EXECUTE);
        if (drained.isEmpty()) return;

        if (basinIndex >= 0) {
            basin.get(basinIndex).fluid.grow(drained.getAmount());
        } else {
            basin.add(new MetalStack(wanted.fluid.copyWithAmount(drained.getAmount()), wanted.unit, wanted.name));
        }
        clearMessage();
        setChanged();
        refreshFoundryView();
    }

    private void returnUnits(int index, int ingots) {
        if (index < 0 || index >= basin.size()) return;
        IFluidHandler foundry = findFoundry();
        if (foundry == null) {
            error("no_foundry");
            return;
        }
        MetalStack metal = basin.get(index);
        long amount = Math.min((long) metal.unit * ingots, metal.fluid.getAmount());
        int filled = foundry.fill(metal.fluid.copyWithAmount((int) amount), IFluidHandler.FluidAction.EXECUTE);
        if (filled <= 0) {
            error("foundry_full");
            return;
        }
        metal.fluid.shrink(filled);
        if (metal.fluid.isEmpty()) {
            basin.remove(index);
        }
        clearMessage();
        setChanged();
        refreshFoundryView();
    }

    private void returnAll() {
        IFluidHandler foundry = findFoundry();
        if (foundry == null) {
            error("no_foundry");
            return;
        }
        for (int i = basin.size() - 1; i >= 0; i--) {
            MetalStack metal = basin.get(i);
            int filled = foundry.fill(metal.fluid.copy(), IFluidHandler.FluidAction.EXECUTE);
            metal.fluid.shrink(filled);
            if (metal.fluid.isEmpty()) {
                basin.remove(i);
            }
        }
        if (!basin.isEmpty()) error("foundry_full");
        else clearMessage();
        setChanged();
        refreshFoundryView();
    }

    /** Mix two or more basin metals into molten alloy and pour it back into the Foundry. */
    private void mix() {
        if (status == STATUS_NOT_FORMED) {
            error("not_formed");
            return;
        }
        if (basin.isEmpty()) {
            error("nothing_to_mix");
            return;
        }
        if (basin.size() < 2) {
            error("need_two_metals");
            return;
        }
        IFluidHandler foundry = findFoundry();
        if (foundry == null) {
            error("no_foundry");
            return;
        }

        // A Crossroads alloy, or one a datapack adds: its metals (two to four), nothing else, in equal amounts
        for (io.github.rickygamer28.silentcrossroads.AlloyItems.Recipe recipe
                : io.github.rickygamer28.silentcrossroads.AlloyItems.recipes(level.getRecipeManager())) {
            if (!recipe.available() || !matches(recipe)) continue;
            var outFluid = recipe.fluid(recipe.output()).orElseThrow();
            FluidStack out = new FluidStack(outFluid, MoltenAlloy.INGOT);
            int each = basin.get(0).ingots();
            for (MetalStack metal : basin) {
                if (metal.ingots() != each) {
                    error("crossroads_ratio", out.getHoverName());
                    return;
                }
            }
            // two metal ingots make one alloy ingot, however many metals go in
            int total = each * basin.size();
            out.setAmount(total * MoltenAlloy.INGOT / 2);
            if (foundry.fill(out.copy(), IFluidHandler.FluidAction.SIMULATE) < out.getAmount()) {
                error("foundry_full");
                return;
            }
            foundry.fill(out.copy(), IFluidHandler.FluidAction.EXECUTE);
            basin.clear();
            success("mixed", total % 2 == 0 ? String.valueOf(total / 2) : (total / 2) + ".5", out.getHoverName());
            setChanged();
            refreshFoundryView();
            return;
        }

        List<MaterialInstance> list = alloyMaterialList();
        if (list == null) {
            SilentCrossroads.LOGGER.warn("Gear Forge at {}: basin metals {} are not all Silent Gear metals", worldPosition, basin.stream().map(m -> m.fluid.getFluid()).toList());
            error("bad_alloy");
            return;
        }

        int ingots = getBasinUnitCount();
        FluidStack alloy = MoltenAlloy.create(list, ingots * MoltenAlloy.INGOT);
        if (MoltenAlloy.material(alloy) == null) {
            SilentCrossroads.LOGGER.warn("Gear Forge at {}: Silent Gear won't alloy {}", worldPosition, MoltenAlloy.materialIds(alloy));
            error("bad_alloy");
            return;
        }

        int fits = foundry.fill(alloy.copy(), IFluidHandler.FluidAction.SIMULATE);
        if (fits < alloy.getAmount()) {
            error("foundry_full");
            return;
        }
        int filled = foundry.fill(alloy.copy(), IFluidHandler.FluidAction.EXECUTE);
        SilentCrossroads.LOGGER.debug("Gear Forge at {}: mixed {} mB of {}", worldPosition, filled, MoltenAlloy.materialIds(alloy));

        basin.clear();
        success("mixed", ingots, alloy.getHoverName());
        setChanged();
        refreshFoundryView();
    }

    /**
     * The basin's metals as an alloy recipe, keeping the ratio but reducing it
     * (6 iron + 2 copper becomes 3 iron : 1 copper).
     */
    @Nullable
    private List<MaterialInstance> alloyMaterialList() {
        Map<MetalMaterialMap.Entry, Integer> counts = new LinkedHashMap<>();
        for (MetalStack metal : basin) {
            MetalMaterialMap.Entry entry = MetalMaterialMap.get(level, metal.fluid);
            if (entry == null) return null;
            counts.merge(entry, metal.ingots(), Integer::sum);
        }
        int gcd = 0;
        for (int c : counts.values()) gcd = gcd(gcd, c);
        if (gcd <= 0) return null;

        List<MaterialInstance> list = new ArrayList<>();
        for (Map.Entry<MetalMaterialMap.Entry, Integer> e : counts.entrySet()) {
            for (int i = 0; i < e.getValue() / gcd; i++) {
                list.add(e.getKey().instance());
            }
        }
        return list;
    }

    /** Whether the basin holds exactly the recipe's metals, one each, in any order. */
    private boolean matches(io.github.rickygamer28.silentcrossroads.AlloyItems.Recipe recipe) {
        var inputs = recipe.inputs();
        if (basin.size() != inputs.size()) return false;
        return assign(0, new boolean[inputs.size()], inputs);
    }

    private boolean assign(int i, boolean[] used,
                           List<net.minecraft.tags.TagKey<net.minecraft.world.level.material.Fluid>> inputs) {
        if (i == basin.size()) return true;
        for (int j = 0; j < inputs.size(); j++) {
            if (used[j] || !basin.get(i).fluid.is(inputs.get(j))) continue;
            used[j] = true;
            if (assign(i + 1, used, inputs)) return true;
            used[j] = false;
        }
        return false;
    }

    private static boolean isAlloyInput(net.minecraft.world.level.Level level, FluidStack fluid) {
        for (io.github.rickygamer28.silentcrossroads.AlloyItems.Recipe recipe
                : io.github.rickygamer28.silentcrossroads.AlloyItems.recipes(level.getRecipeManager())) {
            for (var tag : recipe.inputs()) {
                if (fluid.is(tag)) return true;
            }
        }
        return false;
    }

    private static int gcd(int a, int b) {
        return b == 0 ? a : gcd(b, a % b);
    }

    private int indexInBasin(FluidStack fluid) {
        for (int i = 0; i < basin.size(); i++) {
            if (FluidStack.isSameFluidSameComponents(basin.get(i).fluid, fluid)) return i;
        }
        return -1;
    }

    private void error(String key, Object... args) {
        setMessage(key, true, args);
    }

    private void success(String key, Object... args) {
        setMessage(key, false, args);
    }

    private void setMessage(String key, boolean isError, Object... args) {
        message = Component.translatable("message.silentcrossroads.gear_forge." + key, args);
        messageIsError = isError;
    }

    private void clearMessage() {
        message = Component.empty();
    }

    /** Block broken: pour the basin back into the Foundry if it is still there. */
    public void onBroken() {
        if (level == null || level.isClientSide) return;
        if (!basin.isEmpty()) {
            returnAll();
        }
    }

    // ------------------------------------------------------------------ menu

    @Override
    public Component getDisplayName() {
        return Component.translatable("container.silentcrossroads.gear_forge");
    }

    @Nullable
    @Override
    public AbstractContainerMenu createMenu(int containerId, Inventory inventory, Player player) {
        return new GearForgeMenu(containerId, inventory, this);
    }

    // ------------------------------------------------------------------ saving and syncing

    private void sync() {
        setChanged();
        if (level != null && !level.isClientSide) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        writeSynced(tag, registries);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        MetalStack.loadList(tag.getList("Basin", Tag.TAG_COMPOUND), basin, registries);
        MetalStack.loadList(tag.getList("Foundry", Tag.TAG_COMPOUND), foundryView, registries);
        status = tag.getInt("Status");
        Component msg = MetalStack.readComponent(tag, "Message", registries);
        message = msg != null ? msg : Component.empty();
        messageIsError = tag.getBoolean("MessageError");
    }

    private void writeSynced(CompoundTag tag, HolderLookup.Provider registries) {
        tag.put("Basin", MetalStack.saveList(basin, registries));
        tag.put("Foundry", MetalStack.saveList(foundryView, registries));
        tag.putInt("Status", status);
        MetalStack.writeComponent(tag, "Message", message, registries);
        tag.putBoolean("MessageError", messageIsError);
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        CompoundTag tag = new CompoundTag();
        writeSynced(tag, registries);
        return tag;
    }

    @Nullable
    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }
}
