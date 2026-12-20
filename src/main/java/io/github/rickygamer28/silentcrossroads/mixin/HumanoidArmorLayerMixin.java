package io.github.rickygamer28.silentcrossroads.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import io.github.rickygamer28.silentcrossroads.client.shading.ReverieShading;
import net.minecraft.client.renderer.entity.layers.HumanoidArmorLayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Reverie Gear's worn armor drawn by the game's armor layer (its plain armor, Soul Hunter, Malignant Stronghold...)
 * with gear shading: the layer's tint turns white and its texture is shaded from the armor's materials, as Silent
 * Gear's own armor is (ReverieShading, ArmorShading). Reverie's GeckoLib sets draw themselves (ReverieGeoArmorMixin).
 * Only Reverie Gear's items are touched; NeoForge 1.21.1's armor hooks, changed in a way that chains with other mods'.
 */
@Mixin(value = HumanoidArmorLayer.class, remap = false)
public abstract class HumanoidArmorLayerMixin {
    private static final String PIECE = "renderArmorPiece(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/entity/EquipmentSlot;ILnet/minecraft/client/model/HumanoidModel;FFFFFF)V";

    @ModifyExpressionValue(method = PIECE, remap = false, require = 0, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/neoforged/neoforge/client/extensions/common/IClientItemExtensions;getArmorLayerTintColor(Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/item/ArmorMaterial$Layer;II)I"))
    private int silentcrossroads$tint(int colour, @Local ItemStack stack) {
        if (colour == 0 || ReverieShading.isGeoArmor(stack.getItem()) || !ReverieShading.armorShades(stack)) return colour;
        return 0xFFFFFFFF;
    }

    @ModifyExpressionValue(method = PIECE, remap = false, require = 0, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/neoforged/neoforge/client/ClientHooks;getArmorTexture(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/item/ArmorMaterial$Layer;ZLnet/minecraft/world/entity/EquipmentSlot;)Lnet/minecraft/resources/ResourceLocation;"))
    private ResourceLocation silentcrossroads$texture(ResourceLocation texture, @Local ItemStack stack) {
        if (texture == null || ReverieShading.isGeoArmor(stack.getItem())) return texture;
        return ReverieShading.layerArmor(texture, stack);
    }
}
