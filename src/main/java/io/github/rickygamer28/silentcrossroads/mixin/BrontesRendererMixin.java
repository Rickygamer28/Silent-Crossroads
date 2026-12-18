package io.github.rickygamer28.silentcrossroads.mixin;

import com.github.L_Ender.cataclysm.client.model.item.Brontes_Model;
import com.github.L_Ender.cataclysm.client.render.entity.Brontes_Renderer;
import com.github.L_Ender.cataclysm.entity.projectile.Brontes_Entity;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import io.github.rickygamer28.silentcrossroads.client.shading.ReverieShading;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.setup.gear.PartTypes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * A thrown Reverie Gear Brontes is Cataclysm's own Brontes entity, which Cataclysm draws with its own texture: in
 * flight it lost the materials it's made of. With thrown-weapon shading on it's drawn as in hand instead: the same
 * model, Reverie's layers (main, rod, tip, grip, its overlay), shaded from its parts (ReverieShading). Cataclysm's
 * glow pass is kept. Only applied with Reverie Gear and Cataclysm installed (SilentCrossroadsMixinPlugin).
 */
@Mixin(value = Brontes_Renderer.class, remap = false)
public abstract class BrontesRendererMixin {
    @WrapOperation(method = "render(Lcom/github/L_Ender/cataclysm/entity/projectile/Brontes_Entity;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V",
            remap = false, require = 0, at = @At(value = "INVOKE", ordinal = 0, remap = false,
            target = "Lcom/github/L_Ender/cataclysm/client/model/item/Brontes_Model;renderToBuffer(Lcom/mojang/blaze3d/vertex/PoseStack;Lcom/mojang/blaze3d/vertex/VertexConsumer;II)V"))
    private void silentcrossroads$reverieLayers(Brontes_Model model, PoseStack pose, VertexConsumer consumer, int light, int overlay,
                                               Operation<Void> original, @Local(argsOnly = true) Brontes_Entity entity,
                                               @Local(argsOnly = true) MultiBufferSource buffers) {
        ItemStack stack = entity.getWeaponItem();
        if (stack == null || !ReverieShading.drawsThrown(stack)) {
            original.call(model, pose, consumer, light, overlay);
            return;
        }
        for (String name : new String[]{"main", "rod", "tip", "grip"}) {
            if (name.equals("tip") && !ReverieShading.hasPart(stack, PartTypes.TIP.get())) continue;
            ResourceLocation layer = ReverieShading.BRONTES.withSuffix(name + ".png");
            ResourceLocation drawn = ReverieShading.thrownLayer(layer, stack);
            model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(drawn)), light, overlay,
                    ReverieShading.thrownTint(stack, layer, drawn));
        }
        model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(ReverieShading.BRONTES.withSuffix("brontes_layer.png"))),
                light, overlay, 0xFFFFFFFF);
    }
}
