package io.github.rickygamer28.silentcrossroads;

import net.neoforged.neoforge.common.ModConfigSpec;

/** Client-side options (each player's own look of things). */
public final class ClientConfig {
    private static final ModConfigSpec.Builder BUILDER = new ModConfigSpec.Builder();

    static {
        BUILDER.push("gear_look");
    }

    public static final ModConfigSpec.BooleanValue GEAR_SHADING = BUILDER
            .comment("Gear shading, all of it: each part of Silent Gear gear shaded in bands with the colours of the item it",
                    "was made from (several colours and animations included; alloys show their metals). Off: Silent",
                    "Gear's own flat colouring everywhere. The switches below turn parts of it off.")
            .define("gear_shading", true);
    public static final ModConfigSpec.DoubleValue SHADING_STRENGTH = BUILDER
            .comment("How strong gear shading is: 0 = flat material colours, 1 = normal, up to 2 = deeper shadows and",
                    "brighter highlights.")
            .defineInRange("shading_strength", 1.0, 0.0, 2.0);
    public static final ModConfigSpec.BooleanValue SHADE_ITEMS = BUILDER
            .comment("Shade tools, weapons, bows, armor icons and curios (in hand, inventory, item frames, on the ground).")
            .define("shade_items", true);
    public static final ModConfigSpec.BooleanValue SHADE_WORN = BUILDER
            .comment("Shade armor and elytra as worn on players and armor stands (Reverie Gear's armor sets too).")
            .define("shade_worn_armor", true);
    public static final ModConfigSpec.BooleanValue SHADE_PROJECTILES = BUILDER
            .comment("Shade Silent Gear arrows in flight, the trident's 3D model (held and thrown), and a thrown Reverie Gear Brontes.")
            .define("shade_projectiles", true);
    public static final ModConfigSpec.BooleanValue SHADE_MODELS = BUILDER
            .comment("Shade gear drawn by item models and add-ons' 3D models: Silent Gear's shield and part items, Reverie",
                    "Gear's weapons (flat and 3D) and armor icons, the Shuriken add-on's shuriken, and the drill.")
            .define("shade_models", true);
    public static final ModConfigSpec.BooleanValue VANILLA_SHAPES = BUILDER
            .comment("With gear shading on, draw swords, pickaxes, axes, shovels and hoes in vanilla's shapes (read from",
                    "the game's own textures, so resource packs carry over). Off: Silent Gear's shapes.")
            .define("vanilla_shapes", true);
    public static final ModConfigSpec.BooleanValue TOP_TIER_SHIMMER = BUILDER
            .comment("Gear made from the very top tier of materials (difficulty above 4.75: Draconic Vibranium, Umbral",
                    "Eclipse and the like) shimmers: a faint glint of light runs along its head every few seconds.")
            .define("top_tier_shimmer", true);

    static {
        BUILDER.pop();
    }

    public static final ModConfigSpec SPEC = BUILDER.build();

    private ClientConfig() {}

    public static boolean shadingOn() {
        return SPEC.isLoaded() ? GEAR_SHADING.get() : GEAR_SHADING.getDefault();
    }

    public static boolean itemsOn() {
        return shadingOn() && get(SHADE_ITEMS);
    }

    public static boolean wornOn() {
        return shadingOn() && get(SHADE_WORN);
    }

    public static boolean projectilesOn() {
        return shadingOn() && get(SHADE_PROJECTILES);
    }

    public static boolean modelsOn() {
        return shadingOn() && get(SHADE_MODELS);
    }

    public static double strength() {
        return SPEC.isLoaded() ? SHADING_STRENGTH.get() : SHADING_STRENGTH.getDefault();
    }

    private static boolean get(ModConfigSpec.BooleanValue v) {
        return SPEC.isLoaded() ? v.get() : v.getDefault();
    }

    public static boolean shimmerOn() {
        return itemsOn() && get(TOP_TIER_SHIMMER);
    }

    public static boolean vanillaShapes() {
        return SPEC.isLoaded() ? VANILLA_SHAPES.get() : VANILLA_SHAPES.getDefault();
    }
}
