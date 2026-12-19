package io.github.rickygamer28.silentcrossroads.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import io.github.rickygamer28.silentcrossroads.client.shading.ProjectileShading;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.silentchaos512.gear.client.model.GearTridentModel;
import net.silentchaos512.gear.client.renderer.entity.GearTridentProjectileRenderer;
import net.silentchaos512.gear.entity.projectile.GearTridentProjectile;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** A thrown trident with gear shading from its parts' colours (ProjectileShading). */
@Mixin(value = GearTridentProjectileRenderer.class, remap = false)
public abstract class GearTridentProjectileRendererMixin {
    @Unique
    private static final String RENDER = "render(Lnet/silentchaos512/gear/entity/projectile/GearTridentProjectile;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V";
    @Unique
    private static boolean silentcrossroads$shaded;

    @Redirect(method = RENDER, remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/silentchaos512/gear/client/model/GearTridentModel;renderType(Lnet/minecraft/resources/ResourceLocation;)Lnet/minecraft/client/renderer/RenderType;"))
    private RenderType silentcrossroads$texture(GearTridentModel model, ResourceLocation texture, GearTridentProjectile entity,
                                                float yaw, float partialTicks, PoseStack pose, MultiBufferSource buffer, int light) {
        ResourceLocation shaded = ProjectileShading.trident(entity.getToolRodColor(), entity.getGripColor(), entity.getSpikesColor(), entity.getTipColor());
        silentcrossroads$shaded = shaded != null;
        return model.renderType(shaded != null ? shaded : texture);
    }

    @Redirect(method = RENDER, remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/silentchaos512/gear/client/model/GearTridentModel;renderWithColors(Lcom/mojang/blaze3d/vertex/PoseStack;Lcom/mojang/blaze3d/vertex/VertexConsumer;IIIIII)V"))
    private void silentcrossroads$colours(GearTridentModel model, PoseStack pose, VertexConsumer vc, int light, int overlay,
                                         int rod, int grip, int spikes, int tip) {
        if (silentcrossroads$shaded) model.renderWithColors(pose, vc, light, overlay, -1, -1, -1, -1);
        else model.renderWithColors(pose, vc, light, overlay, rod, grip, spikes, tip);
    }
}
