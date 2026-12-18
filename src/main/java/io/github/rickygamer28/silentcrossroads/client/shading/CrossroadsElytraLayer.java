package io.github.rickygamer28.silentcrossroads.client.shading;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.model.ElytraModel;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.ElytraLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.PlayerModelPart;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.silentchaos512.gear.client.util.GearColorUtils;
import net.silentchaos512.gear.item.gear.GearElytraItem;
import net.silentchaos512.gear.setup.gear.PartTypes;

/**
 * Draws worn Silent Gear elytra. Silent Gear 4.2.6 and older don't draw them at all (vanilla's elytra layer only
 * draws vanilla elytra; Silent Gear issue #675, fixed by a layer of its own after 4.2.6), so this layer is added only
 * when Silent Gear has none. With gear shading on the wings are shaded from their material (ArmorShading), otherwise
 * tinted with its colour as Silent Gear does; a player's own elytra or cape texture is drawn untinted.
 */
public class CrossroadsElytraLayer<T extends LivingEntity, M extends EntityModel<T>> extends ElytraLayer<T, M> {
    private final ElytraModel<T> model;

    public CrossroadsElytraLayer(RenderLayerParent<T, M> parent, EntityModelSet models) {
        super(parent, models);
        this.model = new ElytraModel<>(models.bakeLayer(ModelLayers.ELYTRA));
    }

    public static void register(IEventBus modBus) {
        if (silentGearDrawsElytra()) return;
        modBus.addListener((EntityRenderersEvent.AddLayers event) -> onAddLayers(event));
    }

    private static boolean silentGearDrawsElytra() {
        try {
            Class.forName("net.silentchaos512.gear.client.renderer.entity.GearElytraLayer", false, CrossroadsElytraLayer.class.getClassLoader());
            return true;
        } catch (ClassNotFoundException e) {
            return false;
        }
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void onAddLayers(EntityRenderersEvent.AddLayers event) {
        int added = 0;
        for (PlayerSkin.Model skin : event.getSkins()) {
            if (event.getSkin(skin) instanceof LivingEntityRenderer renderer) {
                renderer.addLayer(new CrossroadsElytraLayer(renderer, event.getEntityModels()));
                added++;
            }
        }
        if (event.getRenderer(EntityType.ARMOR_STAND) instanceof LivingEntityRenderer renderer) {
            renderer.addLayer(new CrossroadsElytraLayer(renderer, event.getEntityModels()));
            added++;
        }
        SilentCrossroads.LOGGER.info("Silent Crossroads: drawing worn Silent Gear elytra ({} renderers)", added);
    }

    @Override
    public boolean shouldRender(ItemStack stack, T entity) {
        return stack.getItem() instanceof GearElytraItem;
    }

    @Override
    public void render(PoseStack pose, MultiBufferSource buffer, int light, T entity, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        ItemStack stack = entity.getItemBySlot(EquipmentSlot.CHEST);
        if (!shouldRender(stack, entity)) return;
        ResourceLocation texture = ArmorShading.ELYTRA;
        int colour;
        ResourceLocation shaded = ArmorShading.elytra(stack);
        if (shaded != null) {
            texture = shaded;
            colour = 0xFFFFFFFF;
        } else {
            colour = 0xFF000000 | GearColorUtils.getBlendedColorForPartInGear(stack, PartTypes.MAIN.get());
        }
        if (entity instanceof AbstractClientPlayer player) {
            PlayerSkin skin = player.getSkin();
            if (skin.elytraTexture() != null) {
                texture = skin.elytraTexture();
                colour = 0xFFFFFFFF;
            } else if (skin.capeTexture() != null && player.isModelPartShown(PlayerModelPart.CAPE)) {
                texture = skin.capeTexture();
                colour = 0xFFFFFFFF;
            }
        }
        pose.pushPose();
        pose.translate(0.0F, 0.0F, 0.125F);
        getParentModel().copyPropertiesTo(model);
        model.setupAnim(entity, limbSwing, limbSwingAmount, ageInTicks, netHeadYaw, headPitch);
        VertexConsumer vc = ItemRenderer.getArmorFoilBuffer(buffer, RenderType.armorCutoutNoCull(texture), stack.hasFoil());
        model.renderToBuffer(pose, vc, light, OverlayTexture.NO_OVERLAY, colour);
        pose.popPose();
    }
}
