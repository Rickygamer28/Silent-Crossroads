package io.github.rickygamer28.silentcrossroads.mixin;

import io.github.rickygamer28.silentcrossroads.bonus.AlloyGear;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Worn armor made of a Crossroads alloy shows the alloy's colour flow (through every one of its metals) instead of one
 * flat colour. Silent Gear draws worn armor as a grey texture tinted by {@code getArmorColor}; for alloy armor the tint
 * is white and the texture is a copy of Silent Gear's own, recoloured along the alloy's metals (AlloyArmorTextures,
 * built on the client while the game runs). With gear shading on (the client option), every Silent Gear armor is drawn
 * that way instead, shaded from its materials' colours (ArmorShading). Both methods are the same in Silent Gear 4.1 and 4.2.
 */
@Mixin(targets = "net.silentchaos512.gear.item.gear.GearArmorItem", remap = false)
public abstract class GearArmorItemMixin {
    @Inject(method = "getArmorColor", at = @At("HEAD"), cancellable = true, remap = false)
    private static void silentcrossroads$alloyColor(ItemStack stack, CallbackInfoReturnable<Integer> cir) {
        if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient()
                && io.github.rickygamer28.silentcrossroads.client.shading.ArmorShading.applies(stack)) {
            cir.setReturnValue(0xFFFFFFFF);         // gear shading: the texture carries the colours
            return;
        }
        if (AlloyGear.outerAlloy(stack) != null) cir.setReturnValue(0xFFFFFFFF);
    }

    @Inject(method = "getArmorTexture", at = @At("RETURN"), cancellable = true, remap = false)
    private void silentcrossroads$alloyTexture(ItemStack stack, Entity entity, EquipmentSlot slot, ArmorMaterial.Layer layer,
                                               boolean innerModel, CallbackInfoReturnable<ResourceLocation> cir) {
        ResourceLocation base = cir.getReturnValue();
        if (base == null || base.getPath().endsWith("empty.png")) return;
        if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient()
                && io.github.rickygamer28.silentcrossroads.client.shading.ArmorShading.applies(stack)) {
            ResourceLocation shaded = io.github.rickygamer28.silentcrossroads.client.shading.ArmorShading.get(base, stack);
            if (shaded != null) cir.setReturnValue(shaded);
            return;
        }
        String alloy = AlloyGear.outerAlloy(stack);
        if (alloy == null) return;
        ResourceLocation tinted = io.github.rickygamer28.silentcrossroads.client.AlloyArmorTextures.get(base, alloy);
        if (tinted != null) cir.setReturnValue(tinted);
    }
}
