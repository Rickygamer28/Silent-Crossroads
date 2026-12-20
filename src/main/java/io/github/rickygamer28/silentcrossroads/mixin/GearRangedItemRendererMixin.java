package io.github.rickygamer28.silentcrossroads.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import io.github.rickygamer28.silentcrossroads.client.shading.CrossroadsGearRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.client.renderer.GearRangedItemRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Draws Silent Gear bows, crossbows and slingshots with Crossroads gear shading; Silent Gear draws what it doesn't. */
@Mixin(value = GearRangedItemRenderer.class, remap = false)
public abstract class GearRangedItemRendererMixin {
    @Inject(method = "renderByItem", at = @At("HEAD"), cancellable = true, remap = false)
    private void silentcrossroads$shade(ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffer,
                                        int light, int overlay, CallbackInfo ci) {
        if (CrossroadsGearRenderer.renderRanged((GearRangedItemRenderer) (Object) this, stack, ctx, pose, buffer, light, overlay)) ci.cancel();
    }
}
