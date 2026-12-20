package io.github.rickygamer28.silentcrossroads.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import io.github.rickygamer28.silentcrossroads.client.shading.ReverieShading;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.client.util.GearColorUtils;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Reverie Gear's 3D weapons (its Cataclysm and Nether Expansion renderers) with gear shading: each grey layer (main,
 * rod, tip, grip, string) is drawn from a copy shaded in its part's colours, untinted (ReverieShading). The renderers
 * ask for every part's colour before drawing the layers, so the colour and the texture of a layer are decided the
 * same way. Only applied when Reverie Gear is installed (SilentCrossroadsMixinPlugin).
 */
@Pseudo
@Mixin(targets = {"com.drowningfish233.reveriegear.client.renderer.CataclysmGearRenderer",
        "com.drowningfish233.reveriegear.client.renderer.NetherexpGearRenderer"}, remap = false)
public abstract class ReverieWeaponRendererMixin {
    @Redirect(method = "renderByItem", remap = false, require = 0, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/minecraft/client/renderer/RenderType;entityCutoutNoCull(Lnet/minecraft/resources/ResourceLocation;)Lnet/minecraft/client/renderer/RenderType;"))
    private RenderType silentcrossroads$entityLayer(ResourceLocation texture, ItemStack stack, ItemDisplayContext ctx,
                                                     PoseStack pose, MultiBufferSource buffer, int light, int overlay) {
        return RenderType.entityCutoutNoCull(ReverieShading.weaponLayer(texture, stack));
    }

    @Redirect(method = "renderByItem", remap = false, require = 0, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/minecraft/client/renderer/RenderType;armorCutoutNoCull(Lnet/minecraft/resources/ResourceLocation;)Lnet/minecraft/client/renderer/RenderType;"))
    private RenderType silentcrossroads$armorLayer(ResourceLocation texture, ItemStack stack, ItemDisplayContext ctx,
                                                    PoseStack pose, MultiBufferSource buffer, int light, int overlay) {
        return RenderType.armorCutoutNoCull(ReverieShading.weaponLayer(texture, stack));
    }

    @Redirect(method = "renderByItem", remap = false, require = 0, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/silentchaos512/gear/client/util/GearColorUtils;getBlendedColorForPartInGear(Lnet/minecraft/world/item/ItemStack;Lnet/silentchaos512/gear/api/part/PartType;)I"))
    private int silentcrossroads$partColour(ItemStack stack, PartType type) {
        return ReverieShading.shades(stack, type) ? 0xFFFFFFFF : GearColorUtils.getBlendedColorForPartInGear(stack, type);
    }
}
