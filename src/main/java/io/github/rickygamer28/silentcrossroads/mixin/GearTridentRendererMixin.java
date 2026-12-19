package io.github.rickygamer28.silentcrossroads.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import io.github.rickygamer28.silentcrossroads.client.shading.ProjectileShading;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.client.model.GearTridentModel;
import net.silentchaos512.gear.client.renderer.GearTridentRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The trident in hand (its 3D model) with gear shading from its materials (ProjectileShading). */
@Mixin(value = GearTridentRenderer.class, remap = false)
public abstract class GearTridentRendererMixin {
    @Unique
    private static boolean silentcrossroads$shaded;

    @Redirect(method = "renderByItem", remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/silentchaos512/gear/client/model/GearTridentModel;renderType(Lnet/minecraft/resources/ResourceLocation;)Lnet/minecraft/client/renderer/RenderType;"))
    private RenderType silentcrossroads$texture(GearTridentModel model, ResourceLocation texture, ItemStack stack,
                                                ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffer, int light, int overlay) {
        ResourceLocation shaded = ProjectileShading.trident(stack);
        silentcrossroads$shaded = shaded != null;
        return model.renderType(shaded != null ? shaded : texture);
    }

    @Redirect(method = "renderByItem", remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/silentchaos512/gear/client/model/GearTridentModel;renderWithColors(Lcom/mojang/blaze3d/vertex/PoseStack;Lcom/mojang/blaze3d/vertex/VertexConsumer;IIIIII)V"))
    private void silentcrossroads$colours(GearTridentModel model, PoseStack pose, VertexConsumer vc, int light, int overlay,
                                         int rod, int grip, int spikes, int tip) {
        if (silentcrossroads$shaded) model.renderWithColors(pose, vc, light, overlay, -1, -1, -1, -1);
        else model.renderWithColors(pose, vc, light, overlay, rod, grip, spikes, tip);
    }
}
