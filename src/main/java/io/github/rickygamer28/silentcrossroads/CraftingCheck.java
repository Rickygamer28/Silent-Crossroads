package io.github.rickygamer28.silentcrossroads;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeType;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.setup.SgRegistries;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * Checks at server start, when the JVM runs with -Dsilentcrossroads.selftest=true (the CI server test does), that
 * this mod's materials don't break Silent Gear's own crafting. Silent Gear reads every item in a gear recipe as a
 * material before it looks for parts, so a material of ours that claims an item another material uses as a part
 * substitute (the vanilla stick is wood's rod) turns that item into a head material and the recipe fails. So: no item
 * that is any material's part substitute may count as one of our materials, and a flint pickaxe made the quick way (blueprint,
 * three flint, a vanilla stick) must really craft (flint, as Metalworks makes metals cast-only); and
 * /silentcrossroads gear must be able to make gear of every common type. Anything wrong is logged as an error, which fails the CI run.
 */
public final class CraftingCheck {
    private CraftingCheck() {}

    public static void onServerStarted(ServerStartedEvent event) {
        if (!Boolean.getBoolean("silentcrossroads.selftest")) return;
        List<String> problems = new ArrayList<>();
        try {
            run(event.getServer(), problems);
        } catch (Throwable t) {
            problems.add("crashed: " + t);
        }
        if (problems.isEmpty()) {
            SilentCrossroads.LOGGER.info("[crafting check] passed");
        } else {
            for (String p : problems) SilentCrossroads.LOGGER.error("[crafting check] FAILED: {}", p);
        }
    }

    private static void run(MinecraftServer server, List<String> problems) {
        int checked = 0;
        for (Material material : SgRegistries.MATERIAL.getValues(true)) {
            if (!material.hasPartSubstitutes()) continue;
            for (PartType partType : SgRegistries.PART_TYPE) {
                Optional<Ingredient> sub = material.getPartSubstitute(partType);
                if (sub.isEmpty()) continue;
                for (ItemStack stack : sub.get().getItems()) {
                    // an empty tag shows as a barrier: that substitute's mod isn't installed
                    if (stack.is(Items.BARRIER)) continue;
                    checked++;
                    MaterialInstance mat = MaterialInstance.from(stack);
                    if (mat != null && SilentCrossroads.MOD_ID.equals(mat.getId().getNamespace())) {
                        problems.add(BuiltInRegistries.ITEM.getKey(stack.getItem()) + " is " + SgRegistries.MATERIAL.getKey(material)
                                + "'s " + SgRegistries.PART_TYPE.getKey(partType) + " substitute but counts as material " + mat.getId());
                    }
                }
            }
        }
        if (checked == 0) problems.add("found no part substitutes at all (wood's stick rod should be one)");

        ItemStack blueprint = new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath("silentgear", "pickaxe_blueprint")));
        if (blueprint.isEmpty()) {
            problems.add("no silentgear:pickaxe_blueprint item");
            return;
        }
        CraftingInput input = CraftingInput.of(3, 2, List.of(
                blueprint, new ItemStack(Items.FLINT), new ItemStack(Items.FLINT),
                new ItemStack(Items.FLINT), new ItemStack(Items.STICK), ItemStack.EMPTY));
        ResourceLocation pickaxe = ResourceLocation.fromNamespaceAndPath("silentgear", "pickaxe");
        boolean crafted = server.getRecipeManager().getRecipesFor(RecipeType.CRAFTING, input, server.overworld()).stream()
                .map(h -> h.value().assemble(input, server.registryAccess()))
                .anyMatch(out -> !out.isEmpty() && pickaxe.equals(BuiltInRegistries.ITEM.getKey(out.getItem())));
        // /silentcrossroads gear: one of every gear type, mixed materials
        java.util.List<String> noGear = GearCommand.selfTest(server.overworld().getRandom());
        int types = GearCommand.gearTypeCount();
        if (types == 0) problems.add("the gear command finds no gear types");
        for (String common : java.util.List.of("sword", "pickaxe", "helmet")) {
            if (noGear.stream().anyMatch(f -> f.equals(common) || f.startsWith(common + " ("))) problems.add("the gear command can't make a " + common + ": " + noGear);
        }
        SilentCrossroads.LOGGER.info("[crafting check] gear command made {} of {} gear types{}", types - noGear.size(), types,
                noGear.isEmpty() ? "" : "; not: " + noGear);
        if (!crafted) {
            problems.add("flint pickaxe (blueprint + 3 flint + vanilla stick) does not craft");
            ItemStack stick = new ItemStack(Items.STICK);
            ItemStack flint = new ItemStack(Items.FLINT);
            MaterialInstance stickMat = MaterialInstance.from(stick);
            MaterialInstance flintMat = MaterialInstance.from(flint);
            PartInstance stickPart = PartInstance.from(stick);
            SilentCrossroads.LOGGER.error("[crafting check] stick as material: {}, as part: {}; flint as material: {}",
                    stickMat == null ? "none" : stickMat.getId(), stickPart == null ? "none" : stickPart.getId(),
                    flintMat == null ? "none" : flintMat.getId());
            server.getRecipeManager().byKey(ResourceLocation.fromNamespaceAndPath("silentgear", "gear/pickaxe_quick")).ifPresentOrElse(h -> {
                boolean matches = false;
                String out;
                try {
                    @SuppressWarnings("unchecked")
                    net.minecraft.world.item.crafting.Recipe<CraftingInput> r = (net.minecraft.world.item.crafting.Recipe<CraftingInput>) h.value();
                    matches = r.matches(input, server.overworld());
                    out = String.valueOf(r.assemble(input, server.registryAccess()));
                } catch (Throwable t) {
                    out = "crashed: " + t;
                }
                SilentCrossroads.LOGGER.error("[crafting check] silentgear:gear/pickaxe_quick ({}) matches: {}, gives {}",
                        h.value().getClass().getSimpleName(), matches, out);
            }, () -> SilentCrossroads.LOGGER.error("[crafting check] no recipe silentgear:gear/pickaxe_quick"));
        }
    }
}
