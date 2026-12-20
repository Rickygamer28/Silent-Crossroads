package io.github.rickygamer28.silentcrossroads;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeInput;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.List;

/**
 * A Gear Forge alloy added by a datapack: two to four molten metals (fluid tags), mixed in equal amounts, become half
 * as much of the output fluid, which casts into the ingot (the ingot is what recipe viewers show). The ingot and
 * output fluid are any mod's own: a datapack can't add new items, so the alloy itself comes from another mod, or from
 * KubeJS and the like. Recipes of this type are synced to clients like any recipe, so JEI and EMI show them.
 *
 * <pre>
 * data/&lt;pack&gt;/recipe/&lt;name&gt;.json
 * {
 *   "type": "silentcrossroads:gear_forge_alloy",
 *   "inputs": ["c:molten_copper", "c:molten_zinc"],
 *   "output": "productivemetalworks:molten_brass",
 *   "ingot": "create:brass_ingot"
 * }
 * </pre>
 *
 * Only vanilla and NeoForge classes: the type is registered with or without Productive Metalworks (which the Gear
 * Forge needs), so packs that ship these recipes always load.
 */
public record GearForgeAlloyRecipe(List<TagKey<Fluid>> inputs, ResourceLocation output, ResourceLocation ingot)
        implements Recipe<RecipeInput> {

    private static final DeferredRegister<RecipeType<?>> TYPES =
            DeferredRegister.create(Registries.RECIPE_TYPE, SilentCrossroads.MOD_ID);
    private static final DeferredRegister<RecipeSerializer<?>> SERIALIZERS =
            DeferredRegister.create(Registries.RECIPE_SERIALIZER, SilentCrossroads.MOD_ID);

    public static final DeferredHolder<RecipeType<?>, RecipeType<GearForgeAlloyRecipe>> TYPE =
            TYPES.register("gear_forge_alloy", () -> RecipeType.simple(SilentCrossroads.id("gear_forge_alloy")));

    public static final MapCodec<GearForgeAlloyRecipe> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            TagKey.codec(Registries.FLUID).listOf(2, 4).fieldOf("inputs").forGetter(GearForgeAlloyRecipe::inputs),
            ResourceLocation.CODEC.fieldOf("output").forGetter(GearForgeAlloyRecipe::output),
            ResourceLocation.CODEC.fieldOf("ingot").forGetter(GearForgeAlloyRecipe::ingot)
    ).apply(i, GearForgeAlloyRecipe::new));

    public static final StreamCodec<RegistryFriendlyByteBuf, GearForgeAlloyRecipe> STREAM_CODEC = StreamCodec.composite(
            ResourceLocation.STREAM_CODEC.apply(ByteBufCodecs.list()),
            r -> r.inputs().stream().map(TagKey::location).toList(),
            ResourceLocation.STREAM_CODEC, GearForgeAlloyRecipe::output,
            ResourceLocation.STREAM_CODEC, GearForgeAlloyRecipe::ingot,
            (inputs, output, ingot) -> new GearForgeAlloyRecipe(
                    inputs.stream().map(rl -> TagKey.create(Registries.FLUID, rl)).toList(), output, ingot));

    public static final DeferredHolder<RecipeSerializer<?>, RecipeSerializer<GearForgeAlloyRecipe>> SERIALIZER =
            SERIALIZERS.register("gear_forge_alloy", () -> new RecipeSerializer<>() {
                @Override
                public MapCodec<GearForgeAlloyRecipe> codec() {
                    return CODEC;
                }

                @Override
                public StreamCodec<RegistryFriendlyByteBuf, GearForgeAlloyRecipe> streamCodec() {
                    return STREAM_CODEC;
                }
            });

    public static void register(IEventBus modBus) {
        TYPES.register(modBus);
        SERIALIZERS.register(modBus);
    }

    // The Gear Forge matches its basin itself (GearForgeBlockEntity): this is never a crafting recipe.

    @Override
    public boolean matches(RecipeInput input, Level level) {
        return false;
    }

    @Override
    public ItemStack assemble(RecipeInput input, HolderLookup.Provider registries) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return false;
    }

    @Override
    public ItemStack getResultItem(HolderLookup.Provider registries) {
        return new ItemStack(BuiltInRegistries.ITEM.get(ingot));
    }

    @Override
    public boolean isSpecial() {
        return true;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return SERIALIZER.get();
    }

    @Override
    public RecipeType<?> getType() {
        return TYPE.get();
    }
}
