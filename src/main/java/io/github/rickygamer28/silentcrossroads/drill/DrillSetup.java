package io.github.rickygamer28.silentcrossroads.drill;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SimpleCraftingRecipeSerializer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.core.BuiltinMaterials;
import net.silentchaos512.gear.item.GearItemSet;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.setup.gear.GearTypes;

/**
 * The drill: its Silent Gear gear type (a harvest tool that digs like a pickaxe and a shovel), the drill item, its
 * drill head part, blueprint and template (Silent Gear's own GearItemSet registers all four), and the recipe that puts
 * a battery in it. The drill head is cast in the Foundry like any other head (tools/casts.py adds its cast).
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

    public static final DeferredHolder<RecipeSerializer<?>, RecipeSerializer<DrillBatteryRecipe>> BATTERY_RECIPE =
            SERIALIZERS.register("drill_battery", () -> new SimpleCraftingRecipeSerializer<>(DrillBatteryRecipe::new));

    private DrillSetup() {}

    public static void register(IEventBus modBus) {
        DRILL.registerGearItem(ITEMS);
        DRILL.registerMainPartItem(ITEMS);
        DRILL.registerBlueprintItem(ITEMS);
        DRILL.registerTemplateItem(ITEMS);
        GEAR_TYPES.register(modBus);
        ITEMS.register(modBus);
        SERIALIZERS.register(modBus);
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
    }
}
