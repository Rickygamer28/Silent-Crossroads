package io.github.rickygamer28.silentcrossroads.client;

import com.google.gson.JsonPrimitive;
import io.github.rickygamer28.silentcrossroads.GearCommand;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.HolderLookup;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.setup.SgRegistries;
import vazkii.patchouli.api.IComponentRenderContext;
import vazkii.patchouli.api.ICustomComponent;
import vazkii.patchouli.api.IVariable;

import java.util.ArrayList;
import java.util.List;
import java.util.function.UnaryOperator;

/**
 * The guide's gear preview (a Patchouli custom component, used by the silentcrossroads:gear_preview page template):
 * a row of real Silent Gear gear made from one material, drawn by the normal item renderer, so the book shows exactly
 * what the game does, gear shading and all. Only loaded by Patchouli.
 *
 * Template fields: material (a material id), gear (comma-separated Silent Gear gear types; default sword, pickaxe,
 * axe, chestplate), scale (default 1.5).
 */
public class GuideGearPreview implements ICustomComponent {
    // set from the template's JSON
    String material;
    String gear;
    float scale = 1.5f;

    private transient int x, y;
    private transient Material built;
    private transient List<ItemStack> stacks = List.of();

    @Override
    public void build(int componentX, int componentY, int pageNum) {
        x = componentX;
        y = componentY;
    }

    @Override
    public void onVariablesAvailable(UnaryOperator<IVariable> lookup, HolderLookup.Provider registries) {
        material = resolve(lookup, registries, material);
        gear = resolve(lookup, registries, gear);
    }

    private static String resolve(UnaryOperator<IVariable> lookup, HolderLookup.Provider registries, String raw) {
        if (raw == null || raw.isEmpty()) return raw;
        String v = lookup.apply(IVariable.wrap(new JsonPrimitive(raw), registries)).asString("");
        return v.isEmpty() || v.startsWith("#") ? null : v;
    }

    private List<ItemStack> stacks() {
        ResourceLocation id = material != null ? ResourceLocation.tryParse(material) : null;
        Material mat = id != null ? SgRegistries.MATERIAL.get(id) : null;
        if (mat == null) return List.of();
        if (mat == built) return stacks;          // the materials can change when you join another world
        List<ItemStack> out = new ArrayList<>();
        String types = gear == null || gear.isBlank() ? "sword,pickaxe,axe,chestplate" : gear;
        for (String t : types.split(",")) {
            ResourceLocation tid = ResourceLocation.tryParse(t.trim().contains(":") ? t.trim() : "silentgear:" + t.trim());
            GearType type = tid != null ? SgRegistries.GEAR_TYPE.get(tid) : null;
            if (type == null) continue;
            try {
                ItemStack s = GearCommand.preview(type, mat);
                if (!s.isEmpty()) out.add(s);
            } catch (Throwable ignored) {
                // a gear type that material can't make: left out
            }
        }
        built = mat;
        stacks = out;
        return out;
    }

    @Override
    public void render(GuiGraphics graphics, IComponentRenderContext context, float pticks, int mouseX, int mouseY) {
        List<ItemStack> list = stacks();
        if (list.isEmpty()) return;
        float step = 18 * scale;
        float width = step * list.size() - 2 * scale;
        float left = x + (116 - width) / 2f;               // centred on the page
        graphics.pose().pushPose();
        graphics.pose().translate(left, y, 0);
        graphics.pose().scale(scale, scale, 1);
        for (int i = 0; i < list.size(); i++) graphics.renderItem(list.get(i), i * 18, 0);
        graphics.pose().popPose();
        for (int i = 0; i < list.size(); i++) {
            int ix = (int) (left + i * step), size = (int) (16 * scale);
            if (context.isAreaHovered(mouseX, mouseY, ix, y, size, size)) {
                context.setHoverTooltipComponents(List.of(list.get(i).getHoverName()));
            }
        }
    }
}
