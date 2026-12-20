package io.github.rickygamer28.silentcrossroads.mixin;

import io.github.rickygamer28.silentcrossroads.client.shading.ReverieShading;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import software.bernie.geckolib.animatable.GeoAnimatable;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoArmorRenderer;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.util.Color;

/**
 * Reverie Gear's GeckoLib armor sets (Monk, Ranger, Summoner, Traveler) with gear shading: the renderer draws a
 * shaded copy of the set's grey texture (ReverieShading), and its tint, the armor's one colour, turns white. Only
 * applied when Reverie Gear is installed (SilentCrossroadsMixinPlugin).
 */
@Pseudo
@Mixin(targets = "com.drowningfish233.reveriegear.client.renderer.gear.RFGeoArmorRenderer", remap = false)
public abstract class ReverieGeoArmorMixin {
    /** Overrides GeckoLib's GeoRenderer#getTextureLocation (the model's texture) for this renderer. */
    @SuppressWarnings({"unchecked", "rawtypes"})
    public ResourceLocation getTextureLocation(GeoAnimatable animatable) {
        GeoArmorRenderer<?> self = (GeoArmorRenderer<?>) (Object) this;
        ResourceLocation base = ((GeoModel) self.getGeoModel()).getTextureResource(animatable, (GeoRenderer) self);
        ItemStack stack = self.getCurrentStack();
        return base == null || stack == null ? base : ReverieShading.geoArmor(base, stack);
    }

    @Inject(method = "getRenderColor(Lcom/drowningfish233/reveriegear/item/gear/RFGearSetArmorItem;FI)Lsoftware/bernie/geckolib/util/Color;",
            at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void silentcrossroads$white(CallbackInfoReturnable<Color> cir) {
        ItemStack stack = ((GeoArmorRenderer<?>) (Object) this).getCurrentStack();
        if (stack != null && ReverieShading.armorShades(stack)) cir.setReturnValue(Color.WHITE);
    }
}
