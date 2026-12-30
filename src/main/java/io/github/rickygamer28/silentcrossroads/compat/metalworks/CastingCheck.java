package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import com.mojang.brigadier.CommandDispatcher;
import cy.jdkdigital.productivemetalworks.recipe.ItemCastingRecipe;
import cy.jdkdigital.productivemetalworks.registry.MetalworksRegistrator;
import cy.jdkdigital.productivemetalworks.util.RecipeHelper;
import io.github.rickygamer28.silentcrossroads.AlloyItems;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.fluids.FluidStack;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/**
 * /silentcrossroads check_casting: asks Productive Metalworks' own casting lookup, the one a casting table uses, whether
 * each Crossroads alloy casts into an ingot and into part casts, whether molten iron fills our add-on part casts, and
 * whether every one of our casts can be made. Prints what works and what doesn't. Also runs at server start when the
 * JVM is started with -Dsilentcrossroads.selftest=true (the CI server test does this).
 */
public final class CastingCheck {
    private static final TagKey<Item> PART_CASTS = TagKey.create(net.minecraft.core.registries.Registries.ITEM,
            ResourceLocation.fromNamespaceAndPath(CastItems.SGEAR_METALWORKS, "casts"));
    private static final ResourceLocation INGOT_CAST = ResourceLocation.fromNamespaceAndPath(MetalworksCompat.METALWORKS_ID, "ingot_cast");

    private CastingCheck() {}

    public static void onRegisterCommands(RegisterCommandsEvent event) {
        CommandDispatcher<CommandSourceStack> dispatcher = event.getDispatcher();
        dispatcher.register(Commands.literal(SilentCrossroads.MOD_ID)
                .then(Commands.literal("check_casting").requires(s -> s.hasPermission(2)).executes(ctx -> {
                    CommandSourceStack source = ctx.getSource();
                    Consumer<String> out = line -> source.sendSystemMessage(Component.literal(line));
                    try {
                        run(source.getServer().overworld(), out);
                    } catch (Throwable t) {
                        SilentCrossroads.LOGGER.error("Casting check failed", t);
                        out.accept("Casting check failed: " + t);
                        for (StackTraceElement e : t.getStackTrace()) {
                            if (e.getClassName().contains("silentcrossroads") || e.getClassName().contains("metalworks")) {
                                out.accept("  at " + e);
                            }
                        }
                    }
                    return 1;
                })));
    }

    public static void onServerStarted(ServerStartedEvent event) {
        if (!Boolean.getBoolean("silentcrossroads.selftest")) return;
        SilentCrossroads.LOGGER.info("[casting check] running at server start");
        run(event.getServer().overworld(), line -> SilentCrossroads.LOGGER.info("[casting check] {}", line));
    }

    public static void run(ServerLevel level, Consumer<String> out) {
        List<String> problems = new ArrayList<>();
        Item ingotCast = BuiltInRegistries.ITEM.get(INGOT_CAST);
        List<Item> partCasts = new ArrayList<>();
        BuiltInRegistries.ITEM.getTagOrEmpty(PART_CASTS).forEach(h -> partCasts.add(h.value()));

        // the Crossroads alloys: ingot cast and part casts
        int alloysOk = 0;
        for (AlloyItems.Recipe alloy : AlloyItems.recipes()) {
            Fluid fluid = alloy.fluid(alloy.output()).orElse(null);
            if (fluid == null) {
                problems.add(alloy.id() + ": no molten fluid registered");
                continue;
            }
            ItemStack ingot = castResult(level, new ItemStack(ingotCast), fluid);
            int parts = 0;
            for (Item cast : partCasts) {
                if (!castResult(level, new ItemStack(cast), fluid).isEmpty()) parts++;
            }
            if (ingot.isEmpty()) problems.add(alloy.id() + ": molten alloy doesn't cast into an ingot");
            if (!partCasts.isEmpty() && parts == 0) problems.add(alloy.id() + ": molten alloy fills no part cast");
            if (!ingot.isEmpty() && (partCasts.isEmpty() || parts > 0)) alloysOk++;
            out.accept(alloy.id() + ": ingot cast " + (ingot.isEmpty() ? "NO" : "ok") + ", part casts " + parts + "/" + partCasts.size());
        }
        out.accept(alloysOk + " of " + AlloyItems.recipes().size() + " Crossroads alloys cast correctly");

        // our add-on part casts: molten iron into each, and each cast can be made. Big packs tag several molten irons;
        // Productive Metalworks' own is the one its foundry makes, so that one must work. The rest are only reported.
        List<Fluid> irons = sourceFluids("c:molten_iron");
        Fluid iron = irons.stream().filter(f -> BuiltInRegistries.FLUID.getKey(f).getNamespace().equals("productivemetalworks"))
                .findFirst().orElse(irons.isEmpty() ? null : irons.get(0));
        int filled = 0, makeable = 0;
        List<RecipeHolder<ItemCastingRecipe>> castRecipes = level.getRecipeManager().getAllRecipesFor(MetalworksRegistrator.ITEM_CASTING_TYPE.get());
        for (var cast : CastItems.casts()) {
            Item item = cast.get();
            if (iron != null && !castResult(level, new ItemStack(item), iron).isEmpty()) filled++;
            else problems.add(BuiltInRegistries.ITEM.getKey(item).getPath() + ": molten iron ("
                    + (iron == null ? "none tagged" : BuiltInRegistries.FLUID.getKey(iron)) + ") makes nothing in it");
            for (Fluid other : irons) {
                if (other == iron) continue;
                boolean ok = !castResult(level, new ItemStack(item), other).isEmpty();
                out.accept(BuiltInRegistries.ITEM.getKey(item).getPath() + " with " + BuiltInRegistries.FLUID.getKey(other)
                        + ": " + (ok ? "fills" : "makes nothing (Silent Gear Metalworks doesn't map it to iron)"));
            }
            if (castRecipes.stream().anyMatch(r -> r.value().result.is(item))) makeable++;
            else problems.add(BuiltInRegistries.ITEM.getKey(item).getPath() + ": no recipe makes this cast");
        }
        if (!CastItems.casts().isEmpty()) {
            out.accept("Add-on part casts: " + filled + "/" + CastItems.casts().size() + " take molten iron, "
                    + makeable + "/" + CastItems.casts().size() + " can be made");
        }
        // molten blaze (melted blaze rods) into the Drill Body cast: a blaze rod Drill Body. Like molten iron, only
        // Productive Metalworks' own must work; another mod's molten blaze (Evolved Mekanism has one) is only reported
        Item bodyCast = BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "drill_body_cast"));
        if (bodyCast != Items.AIR) {
            for (Fluid blaze : sourceFluids("c:molten_blaze")) {
                ItemStack body = castResult(level, new ItemStack(bodyCast), blaze);
                boolean own = BuiltInRegistries.FLUID.getKey(blaze).getNamespace().equals("productivemetalworks");
                if (body.isEmpty() && own) problems.add("drill_body_cast: molten blaze makes nothing in it");
                else out.accept("Molten blaze (" + BuiltInRegistries.FLUID.getKey(blaze) + ") in the Drill Body cast makes: "
                        + (body.isEmpty() ? "nothing (Silent Gear Metalworks doesn't map it)" : body.getHoverName().getString()));
            }
        }
        checkGearMeltingAndRepair(level, out, problems);
        if (problems.isEmpty()) {
            out.accept("Casting check passed");
        } else {
            out.accept(problems.size() + " casting problems:");
            problems.stream().limit(40).forEach(p -> out.accept("  " + p));
        }
    }

    /** What a casting table would make from this cast and 1000 mB of the fluid, or empty. */
    private static ItemStack castResult(ServerLevel level, ItemStack cast, Fluid fluid) {
        if (cast.isEmpty() || cast.is(Items.AIR)) return ItemStack.EMPTY;
        FluidStack stack = new FluidStack(fluid, 1000);
        try {
            RecipeHolder<ItemCastingRecipe> recipe = RecipeHelper.getItemCastingRecipe(level, cast, stack);
            if (recipe != null) return recipe.value().getResultItem(level, stack);
            ItemCastingRecipe compat = RecipeHelper.getCompatRecipe(level, cast, stack, true);
            return compat != null ? compat.getResultItem(level, stack) : ItemStack.EMPTY;
        } catch (Exception | LinkageError e) {
            SilentCrossroads.LOGGER.warn("Casting check: lookup failed for {} with {}", cast, fluid, e);
            return ItemStack.EMPTY;
        }
    }

    /**
     * An all-iron drill (no battery) at half durability melts into molten iron (three quarters of its head's four
     * ingots, halved: 130 mB), and molten iron poured over it on a casting table repairs it fully for 180 mB.
     */
    private static void checkGearMeltingAndRepair(ServerLevel level, Consumer<String> out, List<String> problems) {
        try {
            var iron = net.silentchaos512.gear.gear.material.MaterialInstance.of(
                    net.silentchaos512.gear.api.util.DataResource.material(ResourceLocation.fromNamespaceAndPath("silentgear", "iron")));
            ItemStack head = io.github.rickygamer28.silentcrossroads.drill.DrillSetup.DRILL.mainPart().create(iron, 4);
            ItemStack body = io.github.rickygamer28.silentcrossroads.drill.DrillSetup.BODY.get().create(iron, 2);
            ItemStack drill = io.github.rickygamer28.silentcrossroads.drill.DrillAssemblyRecipe.build(head, body);
            if (drill.isEmpty() || drill.getMaxDamage() <= 0) {
                problems.add("gear melting check: couldn't build an iron drill");
                return;
            }
            drill.setDamageValue(drill.getMaxDamage() / 2);
            Fluid molten = MetalMaterialMap.fluidOf(level, iron.getId());
            if (molten == null) {
                problems.add("gear melting check: iron has no Foundry fluid");
                return;
            }
            var melting = RecipeHelper.getItemMeltingRecipe(level, drill,
                    new cy.jdkdigital.productivemetalworks.common.datamap.FuelMap(1500, 1f, 1f));
            if (melting == null || melting.value().result.isEmpty() || !melting.value().result.get(0).is(molten)) {
                problems.add("a worn iron drill doesn't melt into molten iron");
            } else {
                out.accept("A half-worn iron drill melts into " + melting.value().result.get(0).getAmount() + " mB of "
                        + melting.value().result.get(0).getHoverName().getString());
            }
            var repair = GearRepairCasting.repairFor(level, drill, new FluidStack(molten, 1000));
            ItemStack repaired = castResult(level, drill, molten);
            if (repair == null || repaired.isEmpty() || repaired.getDamageValue() != 0) {
                problems.add("pouring molten iron over a worn iron drill doesn't repair it");
            } else {
                out.accept("Pouring " + repair.amount() + " mB of molten iron repairs a half-worn iron drill");
            }
            // melting never pays back more than the repair cost
            if (melting != null && repair != null && !melting.value().result.isEmpty()) {
                ItemStack fresh = drill.copy();
                fresh.setDamageValue(0);
                var whole = RecipeHelper.getItemMeltingRecipe(level, fresh,
                        new cy.jdkdigital.productivemetalworks.common.datamap.FuelMap(1500, 1f, 1f));
                ItemStack broken = drill.copy();
                broken.setDamageValue(broken.getMaxDamage() - 1);
                var fullRepair = GearRepairCasting.repairFor(level, broken, new FluidStack(molten, 1000));
                if (whole != null && fullRepair != null && whole.value().result.get(0).getAmount() >= fullRepair.amount()) {
                    problems.add("melting a repaired drill gives back more than the repair cost");
                }
            }
        } catch (Exception | LinkageError e) {
            problems.add("gear melting check failed: " + e);
        }
    }

    /** Every source fluid in a fluid tag, in tag order. */
    private static List<Fluid> sourceFluids(String tag) {
        List<Fluid> out = new ArrayList<>();
        for (var h : BuiltInRegistries.FLUID.getTagOrEmpty(TagKey.create(net.minecraft.core.registries.Registries.FLUID, ResourceLocation.parse(tag)))) {
            if (h.value().isSource(h.value().defaultFluidState())) out.add(h.value());
        }
        return out;
    }

}
