package io.github.rickygamer28.silentcrossroads.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import io.github.rickygamer28.silentcrossroads.client.shading.CrossroadsGearRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.client.renderer.GearItemRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Draws Silent Gear gear with Crossroads gear shading (CrossroadsGearRenderer); Silent Gear draws whatever it doesn't. */
@Mixin(value = GearItemRenderer.class, remap = false)
public abstract class GearItemRendererMixin {
    @Inject(method = "renderByItem", at = @At("HEAD"), cancellable = true, remap = false)
    private void silentcrossroads$shade(ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffer,
                                        int light, int overlay, CallbackInfo ci) {
        if (CrossroadsGearRenderer.render((GearItemRenderer) (Object) this, stack, ctx, pose, buffer, light, overlay)) ci.cancel();
    }
}
