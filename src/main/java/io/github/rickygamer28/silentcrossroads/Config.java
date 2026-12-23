package io.github.rickygamer28.silentcrossroads;

import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.common.ModConfigSpec;
import net.silentchaos512.gear.api.traits.TraitEffect;
import net.silentchaos512.gear.gear.trait.Trait;
import net.silentchaos512.gear.setup.SgRegistries;

import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * Server config (silentcrossroads-server.toml in each world's serverconfig folder, sent to players when they join).
 * It changes how Silent Crossroads' own trait effects behave. Silent Gear's built-in effect types that some of our
 * traits also use (attributes, potion effects, enchantments) are not affected; override the trait JSON in a
 * datapack to change those.
 */
public final class Config {
    private static final ModConfigSpec.Builder BUILDER = new ModConfigSpec.Builder();

    public static final ModConfigSpec.ConfigValue<List<? extends String>> DISABLED_TRAITS = BUILDER
            .comment("Traits whose Silent Crossroads effects do nothing, e.g. [\"silentcrossroads:overcharge\"].",
                    "Silent Gear's own effect types in those traits (attributes, potion effects, enchantments) still work.")
            .defineListAllowEmpty("disabled_traits", List.of(), () -> "silentcrossroads:", o -> o instanceof String s && s.contains(":"));

    static {
        BUILDER.push("energy");
    }

    public static final ModConfigSpec.DoubleValue ENERGY_CAPACITY = BUILDER
            .comment("Multiplies how much Forge Energy gear with an energy trait can hold.")
            .defineInRange("capacity_multiplier", 1.0, 0.0, 100.0);
    public static final ModConfigSpec.DoubleValue ENERGY_COST = BUILDER
            .comment("Multiplies every energy cost: instead of durability, per hit, per second of effects, per point of damage shielded.")
            .defineInRange("cost_multiplier", 1.0, 0.0, 100.0);
    public static final ModConfigSpec.DoubleValue ENERGY_RECHARGE = BUILDER
            .comment("Multiplies self-recharge (Pulse).")
            .defineInRange("recharge_multiplier", 1.0, 0.0, 100.0);

    public static final ModConfigSpec.DoubleValue DRILL_SPEED = BUILDER
            .comment("How much faster a powered drill mines than a pickaxe of the same head material (before Speed modules).")
            .defineInRange("drill_speed_multiplier", 1.5, 0.1, 10.0);
    public static final ModConfigSpec.DoubleValue DRILL_ENERGY = BUILDER
            .comment("Forge Energy a drill spends per block, times (1 + the block's hardness); Efficiency lowers it 15% a level.")
            .defineInRange("drill_energy_per_block", 40.0, 0.0, 100000.0);
    public static final ModConfigSpec.BooleanValue DRILL_HUD = BUILDER
            .comment("Show the drill's readout (area mode, where drops go, modules, energy) beside the hotbar while you hold one.")
            .define("drill_hud", true);

    static {
        BUILDER.pop().push("combat");
    }

    public static final ModConfigSpec.DoubleValue DAMAGE_BONUS = BUILDER
            .comment("Multiplies extra damage from conditional damage, energy and Aureal strikes, Overcharge and familiar boosts.")
            .defineInRange("damage_bonus_multiplier", 1.0, 0.0, 10.0);
    public static final ModConfigSpec.DoubleValue DAMAGE_REDUCTION = BUILDER
            .comment("Multiplies damage reduction, dodge chance and energy shields on armor.")
            .defineInRange("damage_reduction_multiplier", 1.0, 0.0, 10.0);
    public static final ModConfigSpec.DoubleValue SECOND_WIND_COOLDOWN = BUILDER
            .comment("Multiplies Second Wind's cooldown.")
            .defineInRange("second_wind_cooldown_multiplier", 1.0, 0.0, 100.0);

    static {
        BUILDER.pop().push("bonuses");
    }

    public static final ModConfigSpec.BooleanValue SET_BONUSES = BUILDER
            .comment("Alloy set bonuses: a full set of armor whose plates are one Crossroads alloy gets a bonus put together",
                    "from its metals' halves (shown in the armor's tooltip).")
            .define("set_bonuses", true);
    public static final ModConfigSpec.BooleanValue TRAIT_COMBOS = BUILDER
            .comment("Trait combos: two particular traits on one piece of gear unlock an extra effect (shown in its tooltip).",
                    "Combos are not traits and don't take a trait slot.")
            .define("trait_combos", true);

    static {
        BUILDER.pop().push("repair");
    }

    public static final ModConfigSpec.DoubleValue REPAIR_SPEED = BUILDER
            .comment("Multiplies how often self-repairing traits repair (sunlight, vis aura, Klein Stars...). 2 = twice as often.")
            .defineInRange("repair_speed_multiplier", 1.0, 0.01, 100.0);

    static {
        BUILDER.pop().push("rewards");
    }

    public static final ModConfigSpec.DoubleValue KILL_REWARDS = BUILDER
            .comment("Multiplies kill and harvest rewards: Aureal, EMC, souls, blood, XP bonus, and the chances for soul vials, soul shards, extra essence, Catch of the Day, Reel In, Lucky Catch, Wisdom and Meat Grinder.")
            .defineInRange("reward_multiplier", 1.0, 0.0, 100.0);

    static {
        BUILDER.pop().push("mobility");
    }

    public static final ModConfigSpec.BooleanValue TRAVEL_LINK = BUILDER
            .comment("Allow Travel Link (teleport to an Ender IO Travel Anchor).")
            .define("enable_travel_link", true);
    public static final ModConfigSpec.BooleanValue BLINK = BUILDER
            .comment("Allow sneak-jump blinking (Alienis Cap).")
            .define("enable_blink", true);
    public static final ModConfigSpec.BooleanValue RECALL = BUILDER
            .comment("Allow Recall (sneak-right-click to teleport to your bed or world spawn).")
            .define("enable_recall", true);
    public static final ModConfigSpec.DoubleValue TELEPORT_COOLDOWN = BUILDER
            .comment("Multiplies teleport and blink cooldowns.")
            .defineInRange("teleport_cooldown_multiplier", 1.0, 0.0, 100.0);

    static {
        BUILDER.pop().push("mining");
    }

    public static final ModConfigSpec.BooleanValue AREA_MINING = BUILDER
            .comment("Allow area mining (Matter Charge, Matter Collapse).")
            .define("enable_area_mining", true);
    public static final ModConfigSpec.IntValue MAX_AREA_RADIUS = BUILDER
            .comment("Largest area mining radius: 1 = 3x3, 2 = 5x5.")
            .defineInRange("max_area_radius", 2, 0, 4);
    public static final ModConfigSpec.BooleanValue LINKED_STORAGE = BUILDER
            .comment("Allow sending mined drops to a linked storage block (ME Link, RS Link).")
            .define("enable_linked_storage", true);
    public static final ModConfigSpec.IntValue LINK_RANGE = BUILDER
            .comment("How far (in blocks) from the linked storage drops can still be sent. 0 = anywhere in the same dimension.")
            .defineInRange("linked_storage_range", 0, 0, 100000);
    public static final ModConfigSpec.BooleanValue DROPS_TO_INVENTORY = BUILDER
            .comment("Allow mined drops going straight into the inventory (Ender Pocket).")
            .define("enable_drops_to_inventory", true);
    public static final ModConfigSpec.BooleanValue TIME_WARP = BUILDER
            .comment("Allow Time Warp (speeding up blocks).")
            .define("enable_time_warp", true);
    public static final ModConfigSpec.DoubleValue TIME_WARP_TICKS = BUILDER
            .comment("Multiplies how many extra ticks Time Warp runs.")
            .defineInRange("time_warp_tick_multiplier", 1.0, 0.0, 100.0);

    static {
        BUILDER.pop().push("addons");
    }

    public static final ModConfigSpec.DoubleValue AOE_TIME_FACTOR = BUILDER
            .comment("ReverieGear's Mode Pickaxe and Wide Excavator (and other add-on area tools) break many blocks per swing.",
                    "Each swing takes this share of the time the extra blocks would take on their own: 0.2 makes the tool",
                    "five times as efficient as mining them one by one, 0 turns the slowdown off. Sneak to mine one block.")
            .defineInRange("area_tool_time_factor", 0.2, 0.0, 1.0);
    public static final ModConfigSpec.BooleanValue LUNGE_SPEAR = BUILDER
            .comment("ReverieGear's Lunge Spear: hold use to charge, release to dash forward and strike everything in front.",
                    "Off when Reverie Gear Fixes is installed (it reworks the spear itself).")
            .define("lunge_spear", true);
    public static final ModConfigSpec.DoubleValue LUNGE_DAMAGE = BUILDER
            .comment("Multiplies the Lunge Spear's thrust damage (base: the spear's attack damage, up to 1.5x when fully charged).")
            .defineInRange("lunge_damage_multiplier", 1.0, 0.0, 10.0);
    public static final ModConfigSpec.DoubleValue GALE_SPINNER_DAMAGE = BUILDER
            .comment("Multiplies the damage of ReverieGear's Gale Spinner whirl hits (it hits for a quarter of the weapon's",
                    "damage on its own). 1 leaves it as it is. Whirl hits also skip the target's hurt cooldown.")
            .defineInRange("gale_spinner_damage_multiplier", 2.5, 0.0, 10.0);
    public static final ModConfigSpec.BooleanValue HIDE_UNAVAILABLE_MATERIALS = BUILDER
            .comment("Leave materials whose items don't exist in this pack (their mod isn't installed) out of the material book",
                    "and Silent Gear Catalog.")
            .define("hide_unavailable_materials", true);

    static {
        BUILDER.pop();
    }

    public static final ModConfigSpec SPEC = BUILDER.build();

    private Config() {}

    public static double get(ModConfigSpec.DoubleValue value) {
        return SPEC.isLoaded() ? value.get() : value.getDefault();
    }

    public static int get(ModConfigSpec.IntValue value) {
        return SPEC.isLoaded() ? value.get() : value.getDefault();
    }

    public static boolean get(ModConfigSpec.BooleanValue value) {
        return SPEC.isLoaded() ? value.get() : value.getDefault();
    }

    // ------------------------------------------------------------------ disabled traits

    private static final ResourceLocation NONE = SilentCrossroads.id("none");
    private static Map<TraitEffect, ResourceLocation> effectOwners = new IdentityHashMap<>();
    private static List<? extends String> lastList = null;
    private static Set<String> disabled = Set.of();

    /** Whether the trait this effect belongs to is in disabled_traits. */
    /** Changes whenever the disabled-traits list does (the list object is replaced on every config load). */
    public static Object disabledKey() {
        return SPEC.isLoaded() ? DISABLED_TRAITS.get() : null;
    }

    public static boolean disabled(TraitEffect effect) {
        if (!SPEC.isLoaded()) return false;
        List<? extends String> list = DISABLED_TRAITS.get();
        if (list.isEmpty()) return false;
        if (list != lastList) {
            disabled = list.stream().map(String::trim).collect(Collectors.toSet());
            lastList = list;
        }
        ResourceLocation owner = owner(effect);
        return owner != null && disabled.contains(owner.toString());
    }

    private static synchronized ResourceLocation owner(TraitEffect effect) {
        ResourceLocation id = effectOwners.get(effect);
        if (id != null) return id == NONE ? null : id;
        // Trait effects are new objects after every reload, so a miss means the map is stale: rebuild it.
        Map<TraitEffect, ResourceLocation> map = new IdentityHashMap<>();
        for (Map.Entry<ResourceLocation, Trait> entry : SgRegistries.TRAIT.entrySet()) {
            for (TraitEffect e : entry.getValue().getEffects()) map.put(e, entry.getKey());
        }
        map.putIfAbsent(effect, NONE);
        effectOwners = map;
        ResourceLocation found = map.get(effect);
        return found == NONE ? null : found;
    }
}
