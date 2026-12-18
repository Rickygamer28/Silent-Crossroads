package io.github.rickygamer28.silentcrossroads.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import io.github.rickygamer28.silentcrossroads.client.shading.ProjectileShading;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.silentchaos512.gear.client.renderer.entity.GearArrowRenderer;
import net.silentchaos512.gear.entity.projectile.GearArrowEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Arrows in flight with gear shading: a shaded copy of the arrow texture, drawn untinted (ProjectileShading). */
@Mixin(value = GearArrowRenderer.class, remap = false)
public abstract class GearArrowRendererMixin {
    @Unique
    private static final String RENDER = "render(Lnet/silentchaos512/gear/entity/projectile/GearArrowEntity;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V";
    @Unique
    private static boolean silentcrossroads$shaded;

    @Redirect(method = RENDER, remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/minecraft/client/renderer/RenderType;entityCutout(Lnet/minecraft/resources/ResourceLocation;)Lnet/minecraft/client/renderer/RenderType;"))
    private RenderType silentcrossroads$texture(ResourceLocation texture, GearArrowEntity entity, float yaw, float partialTicks,
                                                PoseStack pose, MultiBufferSource buffer, int light) {
        ResourceLocation shaded = ProjectileShading.arrow(entity.getRodColor(), entity.getTipColor(), entity.getFletchingColor());
        silentcrossroads$shaded = shaded != null;
        return RenderType.entityCutout(shaded != null ? shaded : texture);
    }

    @Redirect(method = RENDER, remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/silentchaos512/gear/entity/projectile/GearArrowEntity;getRodColor()I"))
    private int silentcrossroads$rod(GearArrowEntity entity) {
        return silentcrossroads$shaded ? -1 : entity.getRodColor();
    }

    @Redirect(method = RENDER, remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/silentchaos512/gear/entity/projectile/GearArrowEntity;getTipColor()I"))
    private int silentcrossroads$tip(GearArrowEntity entity) {
        return silentcrossroads$shaded ? -1 : entity.getTipColor();
    }

    @Redirect(method = RENDER, remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/silentchaos512/gear/entity/projectile/GearArrowEntity;getFletchingColor()I"))
    private int silentcrossroads$fletching(GearArrowEntity entity) {
        return silentcrossroads$shaded ? -1 : entity.getFletchingColor();
    }
}
