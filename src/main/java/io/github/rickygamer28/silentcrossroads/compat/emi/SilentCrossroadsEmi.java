package io.github.rickygamer28.silentcrossroads.compat.emi;

import dev.emi.emi.api.EmiEntrypoint;
import dev.emi.emi.api.EmiPlugin;
import dev.emi.emi.api.EmiRegistry;
import dev.emi.emi.api.recipe.EmiInfoRecipe;
import dev.emi.emi.api.recipe.EmiRecipe;
import dev.emi.emi.api.recipe.EmiRecipeCategory;
import dev.emi.emi.api.render.EmiTexture;
import dev.emi.emi.api.stack.EmiIngredient;
import dev.emi.emi.api.stack.EmiStack;
import dev.emi.emi.api.widget.WidgetHolder;
import io.github.rickygamer28.silentcrossroads.AlloyItems;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.fml.ModList;

import java.util.ArrayList;
import java.util.List;

/**
 * EMI's page for the Crossroads alloys made in the Gear Forge, the same as the JEI one (compat/jei): the metals in
 * equal amounts, the molten alloy, and the ingots it casts into; and an info page on every alloy ingot. EMI only loads
 * this class when it is installed (it finds it by its annotation); it then uses this instead of the JEI plugin. The
 * Gear Forge page only appears with Productive Metalworks.
 */
@EmiEntrypoint
public class SilentCrossroadsEmi implements EmiPlugin {
    /** One ingot of molten metal, in mB. */
    private static final long INGOT = 90;
    private static final ResourceLocation CONTROLLER = SilentCrossroads.id("gear_forge_controller");

    @Override
    public void register(EmiRegistry registry) {
        for (AlloyItems.Recipe recipe : AlloyItems.recipes()) {
            var item = BuiltInRegistries.ITEM.get(recipe.ingot());
            if (item == Items.AIR) continue;
            registry.addRecipe(new EmiInfoRecipe(List.of(EmiStack.of(item)),
                    List.of(Component.translatable("jei.silentcrossroads.alloy." + recipe.id())),
                    SilentCrossroads.id("/info/alloy/" + recipe.id())));
        }
        int sets = 0;
        for (var page : io.github.rickygamer28.silentcrossroads.compat.RecipeViewerInfo.setBonusPages()) {
            registry.addRecipe(info(page));
            sets++;
        }
        SilentCrossroads.LOGGER.info("Silent Crossroads: {} set bonus pages shown in EMI", sets);
        int hard = 0;
        for (var page : io.github.rickygamer28.silentcrossroads.compat.RecipeViewerInfo.difficultyPages()) {
            registry.addRecipe(info(page));
            hard++;
        }
        SilentCrossroads.LOGGER.info("Silent Crossroads: {} difficulty pages shown in EMI", hard);
        if (!ModList.get().isLoaded("productivemetalworks")) return;
        for (var page : io.github.rickygamer28.silentcrossroads.compat.RecipeViewerInfo.gearForgePages()) {
            registry.addRecipe(info(page));
        }
        var controller = BuiltInRegistries.ITEM.get(CONTROLLER);
        EmiStack icon = EmiStack.of(new ItemStack(controller == Items.AIR ? Items.BLAST_FURNACE : controller));
        EmiRecipeCategory category = new EmiRecipeCategory(SilentCrossroads.id("gear_forge_alloys"), icon) {
            @Override
            public Component getName() {
                return Component.translatable("jei.silentcrossroads.gear_forge_alloys");
            }
        };
        registry.addCategory(category);
        registry.addWorkstation(category, icon);
        int shown = 0;
        // built-in alloys and the ones datapacks add (silentcrossroads:gear_forge_alloy recipes, synced to the client)
        for (AlloyItems.Recipe recipe : AlloyItems.recipes(net.minecraft.client.Minecraft.getInstance().level == null ? null
                : net.minecraft.client.Minecraft.getInstance().level.getRecipeManager())) {
            if (!recipe.available()) continue;
            registry.addRecipe(new AlloyRecipe(category, recipe));
            shown++;
        }
        SilentCrossroads.LOGGER.info("Silent Crossroads: {} Gear Forge alloy recipes shown in EMI", shown);
    }

    private static EmiInfoRecipe info(io.github.rickygamer28.silentcrossroads.compat.RecipeViewerInfo.Page page) {
        List<EmiIngredient> stacks = page.items().stream().map(s -> (EmiIngredient) EmiStack.of(s)).toList();
        return new EmiInfoRecipe(stacks, page.lines(), SilentCrossroads.id("/info/" + page.id()));
    }

    /** Two to four molten metals, two ingots' worth each, mixed into molten alloy that casts into alloy ingots. */
    private static final class AlloyRecipe implements EmiRecipe {
        private final EmiRecipeCategory category;
        private final AlloyItems.Recipe recipe;
        private final List<EmiIngredient> inputs = new ArrayList<>();
        private final List<EmiStack> outputs = new ArrayList<>();
        private final EmiStack molten;

        AlloyRecipe(EmiRecipeCategory category, AlloyItems.Recipe recipe) {
            this.category = category;
            this.recipe = recipe;
            int n = recipe.inputs().size();
            for (var tag : recipe.inputs()) {
                List<EmiStack> fluids = recipe.fluids(tag).stream().map(f -> EmiStack.of(f, 2 * INGOT)).toList();
                inputs.add(EmiIngredient.of(fluids));
            }
            molten = recipe.fluid(recipe.output()).map(f -> EmiStack.of(f, n * INGOT)).orElse(EmiStack.EMPTY);
            if (!molten.isEmpty()) outputs.add(molten);
            outputs.add(EmiStack.of(new ItemStack(BuiltInRegistries.ITEM.get(recipe.ingot()), n)));
        }

        @Override
        public EmiRecipeCategory getCategory() {
            return category;
        }

        @Override
        public ResourceLocation getId() {
            return SilentCrossroads.id("/gear_forge/" + recipe.id());
        }

        @Override
        public List<EmiIngredient> getInputs() {
            return inputs;
        }

        @Override
        public List<EmiStack> getOutputs() {
            return outputs;
        }

        @Override
        public int getDisplayWidth() {
            return 4 + inputs.size() * 22 + 80;
        }

        @Override
        public int getDisplayHeight() {
            return 58;
        }

        @Override
        public void addWidgets(WidgetHolder widgets) {
            int n = inputs.size();
            for (int i = 0; i < n; i++) {
                widgets.addTank(inputs.get(i), 4 + i * 22, 4, 18, 42, (int) (2 * INGOT));
                if (i + 1 < n) widgets.addText(Component.literal("+"), 4 + i * 22 + 18, 20, 0xFF404040, false);
            }
            int outX = 4 + (n - 1) * 22 + 36;
            widgets.addTexture(EmiTexture.EMPTY_ARROW, outX - 30, 17);
            if (!molten.isEmpty()) widgets.addTank(molten, outX, 4, 18, 42, (int) (n * INGOT)).recipeContext(this);
            widgets.addSlot(outputs.get(outputs.size() - 1), outX + 30, 16).large(false).recipeContext(this);
            String ratio = String.join(" : ", java.util.Collections.nCopies(n, "1"));
            widgets.addText(Component.literal(ratio).withStyle(ChatFormatting.DARK_GRAY), 4, 48, 0xFF404040, false);
        }
    }
}
