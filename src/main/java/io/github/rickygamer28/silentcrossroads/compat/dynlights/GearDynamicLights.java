package io.github.rickygamer28.silentcrossroads.compat.dynlights;

import dev.lambdaurora.lambdynlights.api.DynamicLightsContext;
import dev.lambdaurora.lambdynlights.api.DynamicLightsInitializer;
import dev.lambdaurora.lambdynlights.api.item.ItemLightSource;
import dev.lambdaurora.lambdynlights.api.item.ItemLightSourceManager;
import dev.lambdaurora.lambdynlights.api.item.ItemLuminance;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.advancements.critereon.ItemPredicate;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;
import net.silentchaos512.gear.item.CompoundPartItem;
import net.silentchaos512.gear.util.GearHelper;

import java.util.ArrayList;
import java.util.List;

/**
 * LambDynamicLights support: Silent Gear gear and parts made of glowing materials (glowstone, lumisene, star and
 * spirit crystals...) or with fire traits light up the area while held, worn or dropped. LambDynamicLights loads this
 * class itself through the {@code lambdynlights:initializer} entrypoint in our mods.toml, so it only runs when that
 * mod is installed. Its light sources are item predicates with fixed levels, so there is one per light level and
 * kind, each matching gear at exactly that level (GearLight.Level). Fire goes out under water; glow doesn't.
 */
public final class GearDynamicLights implements DynamicLightsInitializer {
    @Override
    public void onInitializeDynamicLights(DynamicLightsContext context) {
        context.itemLightSourceManager().onRegisterEvent().register(ctx -> {
            List<ItemLike> items = new ArrayList<>();
            for (Item item : BuiltInRegistries.ITEM) {
                if (!"silentgear".equals(BuiltInRegistries.ITEM.getKey(item).getNamespace())) continue;
                if (item instanceof CompoundPartItem || GearHelper.isGear(new ItemStack(item))) items.add(item);
            }
            if (items.isEmpty()) return;
            ItemLike[] gear = items.toArray(ItemLike[]::new);
            for (int kind : new int[]{GearLight.FIRE, GearLight.GLOW}) {
                for (int level = 1; level <= 15; level++) {
                    ItemPredicate predicate = ItemPredicate.Builder.item().of(gear)
                            .withSubPredicate(GearLight.LEVEL.get(), new GearLight.Level(kind, level)).build();
                    ctx.register(new ItemLightSource(predicate, ItemLuminance.of(level), kind == GearLight.FIRE));
                }
            }
            GearLight.clearCache();
            SilentCrossroads.LOGGER.info("[dynamic lights] {} Silent Gear items can give off light", items.size());
        });
    }

    @Override
    @SuppressWarnings("removal")
    public void onInitializeDynamicLights(ItemLightSourceManager manager) {
        // the older entrypoint; the context one above does the work
    }
}
