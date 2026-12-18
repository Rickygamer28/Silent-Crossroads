package io.github.rickygamer28.silentcrossroads;

import net.neoforged.neoforge.common.ModConfigSpec;

/** Client-side options (each player's own look of things). */
public final class ClientConfig {
    private static final ModConfigSpec.Builder BUILDER = new ModConfigSpec.Builder();

    static {
        BUILDER.push("gear_look");
    }

    public static final ModConfigSpec.BooleanValue GEAR_SHADING = BUILDER
            .comment("Draw Silent Gear tools, armor icons and curios with Crossroads shading: each part shaded in bands with",
                    "the colours of the item it was made from (several colours and animations included; alloys show",
                    "their metals). Off: Silent Gear's own flat colouring.")
            .define("gear_shading", true);
    public static final ModConfigSpec.BooleanValue VANILLA_SHAPES = BUILDER
            .comment("With gear shading on, draw swords, pickaxes, axes, shovels and hoes in vanilla's shapes (read from",
                    "the game's own textures, so resource packs carry over). Off: Silent Gear's shapes.")
            .define("vanilla_shapes", true);

    static {
        BUILDER.pop();
    }

    public static final ModConfigSpec SPEC = BUILDER.build();

    private ClientConfig() {}

    public static boolean shadingOn() {
        return SPEC.isLoaded() ? GEAR_SHADING.get() : GEAR_SHADING.getDefault();
    }

    public static boolean vanillaShapes() {
        return SPEC.isLoaded() ? VANILLA_SHAPES.get() : VANILLA_SHAPES.getDefault();
    }
}
