package io.github.rickygamer28.silentcrossroads.compat.jei;

import io.github.rickygamer28.silentcrossroads.AlloyItems;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeCategoryRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.fml.ModList;

import java.util.List;

/**
 * JEI page for the Crossroads alloys made in the Gear Forge. JEI only loads this class when it is installed, and
 * the page only appears with Productive Metalworks (without it the alloys use a crafting-table recipe, which JEI
 * already shows).
 */
@JeiPlugin
public class SilentCrossroadsJei implements IModPlugin {
    private static final ResourceLocation UID = ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "jei");
    private static final ResourceLocation CONTROLLER =
            ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "gear_forge_controller");

    private static boolean enabled() {
        return ModList.get().isLoaded("productivemetalworks");
    }

    @Override
    public ResourceLocation getPluginUid() {
        return UID;
    }

    @Override
    public void registerCategories(IRecipeCategoryRegistration registration) {
        if (!enabled()) return;
        registration.addRecipeCategories(new GearForgeAlloyCategory(registration.getJeiHelpers().getGuiHelper(), icon()));
    }

    @Override
    public void registerRecipes(IRecipeRegistration registration) {
        // every installed alloy gets an info page saying how it is made, with or without Productive Metalworks
        for (AlloyItems.Recipe recipe : AlloyItems.recipes()) {
            var item = BuiltInRegistries.ITEM.get(recipe.ingot());
            if (item != Items.AIR) {
                registration.addItemStackInfo(new ItemStack(item),
                        net.minecraft.network.chat.Component.translatable("jei.silentcrossroads.alloy." + recipe.id()));
            }
        }
        // set bonuses: on every alloy ingot and every hard metal or gem with a set of its own
        int sets = 0;
        for (var page : io.github.rickygamer28.silentcrossroads.compat.RecipeViewerInfo.setBonusPages()) {
            registration.addItemStackInfo(page.items(), page.lines().toArray(net.minecraft.network.chat.Component[]::new));
            sets++;
        }
        SilentCrossroads.LOGGER.info("Silent Crossroads: {} set bonus pages shown in JEI", sets);
        int hard = 0;
        for (var page : io.github.rickygamer28.silentcrossroads.compat.RecipeViewerInfo.difficultyPages()) {
            registration.addItemStackInfo(page.items(), page.lines().toArray(net.minecraft.network.chat.Component[]::new));
            hard++;
        }
        SilentCrossroads.LOGGER.info("Silent Crossroads: {} difficulty pages shown in JEI", hard);
        if (!enabled()) return;
        for (var page : io.github.rickygamer28.silentcrossroads.compat.RecipeViewerInfo.gearForgePages()) {
            registration.addItemStackInfo(page.items(), page.lines().toArray(net.minecraft.network.chat.Component[]::new));
        }
        // built-in alloys and the ones datapacks add (silentcrossroads:gear_forge_alloy recipes, synced to the client)
        List<AlloyItems.Recipe> recipes = AlloyItems.recipes(net.minecraft.client.Minecraft.getInstance().level == null ? null
                : net.minecraft.client.Minecraft.getInstance().level.getRecipeManager()).stream()
                .filter(AlloyItems.Recipe::available).toList();
        SilentCrossroads.LOGGER.info("Silent Crossroads: {} Gear Forge alloy recipes shown in JEI", recipes.size());
        registration.addRecipes(GearForgeAlloyCategory.TYPE, recipes);
    }

    @Override
    public void registerRecipeCatalysts(IRecipeCatalystRegistration registration) {
        if (!enabled()) return;
        registration.addRecipeCatalyst(icon(), GearForgeAlloyCategory.TYPE);
    }

    private static ItemStack icon() {
        var item = BuiltInRegistries.ITEM.get(CONTROLLER);
        return new ItemStack(item == Items.AIR ? Items.BLAST_FURNACE : item);
    }
}
