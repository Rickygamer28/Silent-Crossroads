package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.fluids.BaseFlowingFluid;
import net.neoforged.neoforge.fluids.FluidType;
import net.neoforged.neoforge.registries.NeoForgeRegistries;
import com.mojang.serialization.Codec;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.extensions.IMenuTypeExtension;
import net.neoforged.neoforge.event.TagsUpdatedEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Supplier;

/**
 * Registers the Gear Forge. Only called when Productive Metalworks is installed.
 */
public final class MetalworksCompat {
    public static final String METALWORKS_ID = "productivemetalworks";

    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(SilentCrossroads.MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(SilentCrossroads.MOD_ID);
    private static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, SilentCrossroads.MOD_ID);
    private static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, SilentCrossroads.MOD_ID);
    private static final DeferredRegister<FluidType> FLUID_TYPES = DeferredRegister.create(NeoForgeRegistries.Keys.FLUID_TYPES, SilentCrossroads.MOD_ID);
    private static final DeferredRegister<Fluid> FLUIDS = DeferredRegister.create(Registries.FLUID, SilentCrossroads.MOD_ID);
    private static final DeferredRegister.DataComponents COMPONENTS = DeferredRegister.createDataComponents(net.minecraft.core.registries.Registries.DATA_COMPONENT_TYPE, SilentCrossroads.MOD_ID);

    /** The Silent Gear materials a molten alloy is made of, in their reduced ratio (iron, iron, copper = 2:1). */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<List<ResourceLocation>>> ALLOY_MATERIALS = COMPONENTS.registerComponentType("alloy_materials",
            builder -> builder.persistent(Codec.list(ResourceLocation.CODEC))
                    .networkSynchronized(ResourceLocation.STREAM_CODEC.apply(ByteBufCodecs.list())));

    public static final DeferredHolder<FluidType, MoltenAlloyFluidType> MOLTEN_ALLOY_TYPE = FLUID_TYPES.register("molten_alloy", MoltenAlloyFluidType::new);
    public static final DeferredHolder<Fluid, BaseFlowingFluid.Source> MOLTEN_ALLOY = FLUIDS.register("molten_alloy",
            () -> new BaseFlowingFluid.Source(moltenAlloyProperties()));
    public static final DeferredHolder<Fluid, BaseFlowingFluid.Flowing> MOLTEN_ALLOY_FLOWING = FLUIDS.register("flowing_molten_alloy",
            () -> new BaseFlowingFluid.Flowing(moltenAlloyProperties()));

    private static BaseFlowingFluid.Properties moltenAlloyProperties() {
        return new BaseFlowingFluid.Properties(MOLTEN_ALLOY_TYPE, MOLTEN_ALLOY, MOLTEN_ALLOY_FLOWING);
    }

    private static final Supplier<BlockBehaviour.Properties> BRICK_PROPS = () -> BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_GRAY)
            .requiresCorrectToolForDrops()
            .strength(3.0f, 6.0f)
            .sound(SoundType.NETHER_BRICKS);

    public static final DeferredBlock<Block> GEAR_FORGE_BRICKS = BLOCKS.register("gear_forge_bricks", () -> new Block(BRICK_PROPS.get()));
    public static final DeferredBlock<GearForgeLinkBlock> GEAR_FORGE_LINK = BLOCKS.register("gear_forge_link", () -> new GearForgeLinkBlock(BRICK_PROPS.get()));
    public static final DeferredBlock<GearForgeControllerBlock> GEAR_FORGE_CONTROLLER = BLOCKS.register("gear_forge_controller",
            () -> new GearForgeControllerBlock(BRICK_PROPS.get().lightLevel(state -> state.getValue(GearForgeControllerBlock.FORMED) ? 9 : 0)));

    public static final DeferredItem<BlockItem> GEAR_FORGE_BRICKS_ITEM = ITEMS.registerSimpleBlockItem(GEAR_FORGE_BRICKS);
    public static final DeferredItem<BlockItem> GEAR_FORGE_LINK_ITEM = ITEMS.registerSimpleBlockItem(GEAR_FORGE_LINK);
    public static final DeferredItem<BlockItem> GEAR_FORGE_CONTROLLER_ITEM = ITEMS.registerSimpleBlockItem(GEAR_FORGE_CONTROLLER);

    @SuppressWarnings("DataFlowIssue")
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<GearForgeBlockEntity>> GEAR_FORGE_BLOCK_ENTITY = BLOCK_ENTITIES.register("gear_forge",
            () -> BlockEntityType.Builder.of(GearForgeBlockEntity::new, GEAR_FORGE_CONTROLLER.get()).build(null));

    public static final DeferredHolder<MenuType<?>, MenuType<GearForgeMenu>> GEAR_FORGE_MENU = MENUS.register("gear_forge",
            () -> IMenuTypeExtension.create(GearForgeMenu::fromNetwork));

    /** The Gear Forge blocks and the casts, for the Silent Crossroads creative tab. */
    public static void addCreativeItems(CreativeModeTab.Output output) {
        output.accept(GEAR_FORGE_CONTROLLER_ITEM.get());
        output.accept(GEAR_FORGE_BRICKS_ITEM.get());
        output.accept(GEAR_FORGE_LINK_ITEM.get());
        for (var cast : CastItems.casts()) output.accept(cast.get());
    }

    public static ItemStack icon() {
        return new ItemStack(GEAR_FORGE_CONTROLLER_ITEM.get());
    }

    private MetalworksCompat() {}

    public static void init(IEventBus modBus) {
        SilentCrossroads.metalworksLoaded = true;
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        BLOCK_ENTITIES.register(modBus);
        MENUS.register(modBus);
        FLUID_TYPES.register(modBus);
        FLUIDS.register(modBus);
        COMPONENTS.register(modBus);
        MoltenMetals.register(modBus);
        CastItems.register(modBus);

        // Lets Metalworks casting tables cast molten alloy into parts and alloy ingots
        modBus.addListener(EventPriority.LOWEST, AlloyCasting::onCastingRecipe);
        // ...and molten blaze (or another melted rod item) into rod-part casts like the Drill Body cast
        modBus.addListener(EventPriority.LOWEST, RodSubstituteCasting::onCastingRecipe);
        // ...and repairs Silent Gear gear poured over with its own metal
        modBus.addListener(EventPriority.LOWEST, GearRepairCasting::onCastingRecipe);

        // Rebuild the fluid -> Silent Gear material table whenever recipes/tags reload
        NeoForge.EVENT_BUS.addListener((TagsUpdatedEvent event) -> {
            MetalMaterialMap.invalidate();
            RodSubstituteCasting.invalidate();
        });
        NeoForge.EVENT_BUS.addListener(CastingCheck::onRegisterCommands);
        NeoForge.EVENT_BUS.addListener(CastingCheck::onServerStarted);

        if (FMLEnvironment.dist.isClient()) {
            GearForgeClient.init(modBus);
        }
    }
}
