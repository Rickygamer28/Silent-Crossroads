package io.github.rickygamer28.silentcrossroads.drill;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SimpleCraftingRecipeSerializer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.core.BuiltinMaterials;
import net.silentchaos512.gear.item.CompoundPartItem;
import net.silentchaos512.gear.item.GearItemSet;
import net.silentchaos512.gear.setup.gear.PartTypes;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.GearTypes;

/**
 * The drill: its Silent Gear gear type (a harvest tool that digs like a pickaxe and a shovel), the drill item, its
 * drill head part, blueprint and template (Silent Gear's own GearItemSet registers all four), the drill body (a rod-type
 * part) and its blueprint and template, the four upgrade modules, and the recipes: the drill from a head, body and
 * battery; swapping the battery; installing a module. The head and body are also cast in the Foundry (tools/casts.py).
 */
public final class DrillSetup {
    private static final DeferredRegister<GearType> GEAR_TYPES = DeferredRegister.create(SgRegistries.GEAR_TYPE, SilentCrossroads.MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(SilentCrossroads.MOD_ID);
    private static final DeferredRegister<RecipeSerializer<?>> SERIALIZERS =
            DeferredRegister.create(Registries.RECIPE_SERIALIZER, SilentCrossroads.MOD_ID);

    public static final DeferredHolder<GearType, GearType> DRILL_TYPE = GEAR_TYPES.register("drill",
            () -> GearType.Builder.of(GearTypes.HARVEST_TOOL)
                    .toolActions(ItemAbilities.PICKAXE_DIG, ItemAbilities.SHOVEL_DIG)
                    .build());

    public static final GearItemSet<DrillItem> DRILL = new GearItemSet<>(DRILL_TYPE, "drill_head", DrillItem::new);

    /** The drill's body: a Silent Gear rod-type part made from any rod material (its colour, stats and traits). */
    public static final net.neoforged.neoforge.registries.DeferredItem<CompoundPartItem> BODY = ITEMS.register("drill_body",
            () -> new CompoundPartItem(PartTypes.ROD, new Item.Properties()));
    public static final net.neoforged.neoforge.registries.DeferredItem<DrillBodyBlueprintItem> BODY_BLUEPRINT =
            ITEMS.register("drill_body_blueprint", () -> new DrillBodyBlueprintItem(false, new Item.Properties()
                    .rarity(net.minecraft.world.item.Rarity.UNCOMMON)));
    public static final net.neoforged.neoforge.registries.DeferredItem<DrillBodyBlueprintItem> BODY_TEMPLATE =
            ITEMS.register("drill_body_template", () -> new DrillBodyBlueprintItem(true, new Item.Properties()));
    public static final java.util.Map<DrillModule, net.neoforged.neoforge.registries.DeferredItem<DrillModuleItem>> MODULES =
            new java.util.EnumMap<>(DrillModule.class);

    static {
        for (DrillModule m : DrillModule.values()) {
            MODULES.put(m, ITEMS.register("drill_module_" + m.id, () -> new DrillModuleItem(m, new Item.Properties().stacksTo(16))));
        }
    }

    public static final DeferredHolder<RecipeSerializer<?>, RecipeSerializer<DrillBatteryRecipe>> BATTERY_RECIPE =
            SERIALIZERS.register("drill_battery", () -> new SimpleCraftingRecipeSerializer<>(DrillBatteryRecipe::new));
    public static final DeferredHolder<RecipeSerializer<?>, RecipeSerializer<DrillAssemblyRecipe>> ASSEMBLY_RECIPE =
            SERIALIZERS.register("drill_assembly", () -> new SimpleCraftingRecipeSerializer<>(DrillAssemblyRecipe::new));
    public static final DeferredHolder<RecipeSerializer<?>, RecipeSerializer<DrillBodyRecipe>> BODY_RECIPE =
            SERIALIZERS.register("drill_body_rods", () -> new SimpleCraftingRecipeSerializer<>(DrillBodyRecipe::new));
    public static final DeferredHolder<RecipeSerializer<?>, RecipeSerializer<DrillModuleRecipe>> MODULE_RECIPE =
            SERIALIZERS.register("drill_module", () -> new SimpleCraftingRecipeSerializer<>(DrillModuleRecipe::new));

    private DrillSetup() {}

    public static void register(IEventBus modBus) {
        DRILL.registerGearItem(ITEMS);
        DRILL.registerMainPartItem(ITEMS);
        DRILL.registerBlueprintItem(ITEMS);
        DRILL.registerTemplateItem(ITEMS);
        GEAR_TYPES.register(modBus);
        ITEMS.register(modBus);
        SERIALIZERS.register(modBus);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.register(DrillEvents.class);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.TagsUpdatedEvent e) ->
                RodSubstitutes.clearCache());
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(DrillCheck::onServerStarted);
        if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient()) {
            io.github.rickygamer28.silentcrossroads.client.DrillClient.register(modBus);   // the bit spins while mining
        }
    }

    /** The drill (an iron one, like Silent Gear's own creative tab shows its tools), its head and its blueprints. */
    public static void addCreativeItems(CreativeModeTab.Output output) {
        try {
            output.accept(DRILL.constructBasicItem(BuiltinMaterials.IRON));
        } catch (RuntimeException e) {
            output.accept(DRILL.gearItem());
        }
        output.accept(DRILL.blueprint());
        output.accept(DRILL.template());
        output.accept(BODY_BLUEPRINT.get());
        output.accept(BODY_TEMPLATE.get());
        for (var module : MODULES.values()) output.accept(module.get());
    }
}
