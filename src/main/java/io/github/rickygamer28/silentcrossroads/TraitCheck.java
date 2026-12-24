package io.github.rickygamer28.silentcrossroads;

import io.github.rickygamer28.silentcrossroads.trait.ModHookEffect.Hook;
import io.github.rickygamer28.silentcrossroads.trait.TraitScan;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.item.ArrowItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.silentchaos512.gear.api.item.GearItem;
import net.silentchaos512.gear.api.item.GearType;
import net.silentchaos512.gear.api.material.Material;
import net.silentchaos512.gear.api.part.PartList;
import net.silentchaos512.gear.api.part.PartType;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.setup.SgRegistries;
import net.silentchaos512.gear.util.GearData;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/**
 * Checks at server start, when the JVM runs with -Dsilentcrossroads.selftest=true (the CI server test does), that the
 * trait mechanics added by the trait rework really fire in a running game, not only load: gear is built from real
 * materials, held by a fake player, and used on test mobs.
 * <ul>
 *   <li>arrows: a Raven Feather fletching blinds what it hits, and a Dragonfly Wing one (Keen Flight) hits harder than a
 *   plain arrow (Silent Gear arrows run no trait effects themselves, TraitEvents reads them)</li>
 *   <li>Static Discharge (Chrome) and Kindling (Lumisene coating): every 8th hit shocks a mob next to the target and a
 *   burning target sets it alight, but a villager standing as close is left alone</li>
 *   <li>Meat Grinder (Pink Slime): over many kills it adds drops, and never copies an item the mob was holding</li>
 *   <li>kill effects (Chronal, Artron Crystal): a kill gives Haste, at level II at most</li>
 *   <li>Wisdom (Warden Tendril binding): picking up experience gives more</li>
 * </ul>
 * Each case is skipped, not failed, when its material didn't load. Anything wrong is logged as an error, which fails
 * the CI run.
 */
public final class TraitCheck {
    private static final ResourceLocation SWORD = ResourceLocation.fromNamespaceAndPath("silentgear", "sword");
    private static final ResourceLocation ARROW = ResourceLocation.fromNamespaceAndPath("silentgear", "arrow");
    private static final int KILLS = 120;

    /** Damage the watched mob is about to take, read after every other handler. */
    private static volatile LivingEntity watched;
    private static volatile float seen = -1f;
    /** Drop counting for the Meat Grinder case: drops before and after the trait handlers. */
    private static volatile boolean counting;
    private static int before;
    private static int added;
    private static int heldCopies;

    private TraitCheck() {}

    public static void onServerStarted(ServerStartedEvent event) {
        if (!Boolean.getBoolean("silentcrossroads.selftest")) return;
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, true, LivingIncomingDamageEvent.class, TraitCheck::capture);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGHEST, false, LivingDropsEvent.class, TraitCheck::dropsBefore);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, LivingDropsEvent.class, TraitCheck::dropsAfter);
        List<String> problems = new ArrayList<>();
        List<String> skipped = new ArrayList<>();
        int[] ran = {0};
        ServerLevel level = event.getServer().overworld();
        Player player = net.neoforged.neoforge.common.util.FakePlayerFactory.get(level, new com.mojang.authlib.GameProfile(
                java.util.UUID.fromString("5c0ffee0-7e57-4a11-b0b5-c5055c0ad5c0"), "[SilentCrossroadsTest]"));
        BlockPos at = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, level.getSharedSpawnPos()).above(2);
        player.moveTo(at.getX() + 0.5, at.getY(), at.getZ() - 3.5, 0f, 0f);
        Map<String, Case> cases = new LinkedHashMap<>();
        cases.put("arrows", () -> arrows(level, player, at, problems));
        cases.put("area effects", () -> areaEffects(level, player, at, problems));
        cases.put("Meat Grinder", () -> meatGrinder(level, player, at, problems));
        cases.put("kill effects", () -> killEffects(level, player, at, problems));
        cases.put("Wisdom", () -> wisdom(player, problems));
        for (Map.Entry<String, Case> c : cases.entrySet()) {
            try {
                String skip = c.getValue().run();
                if (skip == null) ran[0]++;
                else skipped.add(c.getKey() + " (" + skip + ")");
            } catch (Throwable t) {
                problems.add(c.getKey() + " crashed: " + t);
            } finally {
                watched = null;
                counting = false;
                player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
                player.removeAllEffects();
            }
        }
        if (problems.isEmpty()) {
            SilentCrossroads.LOGGER.info("[trait check] passed ({} run, {} skipped){}", ran[0], skipped.size(),
                    skipped.isEmpty() ? "" : ": " + String.join(", ", skipped));
        } else {
            for (String p : problems) SilentCrossroads.LOGGER.error("[trait check] FAILED: {}", p);
        }
    }

    @FunctionalInterface
    private interface Case {
        /** Null when it ran, else why it was skipped. */
        String run();
    }

    private static void capture(LivingIncomingDamageEvent event) {
        if (event.getEntity() == watched) seen = event.isCanceled() ? 0f : event.getAmount();
    }

    private static void dropsBefore(LivingDropsEvent event) {
        if (counting) before = event.getDrops().size();
    }

    private static void dropsAfter(LivingDropsEvent event) {
        if (!counting) return;
        added += Math.max(0, event.getDrops().size() - before);
        for (ItemEntity drop : event.getDrops()) {
            if (drop.getItem().is(Items.DIAMOND_SWORD)) heldCopies++;
        }
        heldCopies--;  // the one it was holding drops once
        event.getDrops().clear();  // no litter at spawn
    }

    // ------------------------------------------------------------------------------------------ the cases

    private static String arrows(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack raven = build(ARROW, Map.of("fletching", "raven_feather"), problems);
        ItemStack keen = build(ARROW, Map.of("fletching", "dragonfly_wing"), problems);
        if (raven.isEmpty() || keen.isEmpty()) return "no Raven Feather or Dragonfly Wing arrow";
        if (TraitScan.find(raven, Hook.ARROW_EFFECT).isEmpty()) problems.add("a Raven Feather arrow carries no arrow effect");
        if (TraitScan.find(keen, Hook.ARROW_DAMAGE).isEmpty()) problems.add("a Dragonfly Wing arrow carries no arrow damage");
        Mob target = mob(level, EntityType.HUSK, at, 0);
        if (target == null) return "couldn't make a husk";
        try {
            float first = arrowHit(level, player, target, raven.copy(), false);
            if (!target.hasEffect(MobEffects.BLINDNESS)) problems.add("a Raven Feather arrow didn't blind what it hit");
            float base = arrowHit(level, player, target, new ItemStack(Items.ARROW), true);
            float boosted = arrowHit(level, player, target, keen.copy(), true);
            if (!(boosted > base + 0.01f)) problems.add("a Keen Flight arrow dealt " + boosted + ", a plain one " + base);
            else SilentCrossroads.LOGGER.info("[trait check] Keen Flight arrow {} against a plain arrow's {}", boosted, base);
            if (first < 0) problems.add("an arrow hit was never seen");
        } finally {
            target.discard();
        }
        return null;
    }

    /** Hits the target with an arrow made from this stack the way a bow fires it; returns the damage before armor. */
    private static float arrowHit(ServerLevel level, Player player, Mob target, ItemStack ammo, boolean clear) {
        if (clear) target.removeAllEffects();
        AbstractArrow arrow = ammo.getItem() instanceof ArrowItem item
                ? item.createArrow(level, ammo, player, null)
                : null;
        if (arrow == null) return -1f;
        target.invulnerableTime = 0;
        watched = target;
        seen = -1f;
        target.hurt(level.damageSources().arrow(arrow, player), 4f);
        watched = null;
        arrow.discard();
        return seen;
    }

    private static String areaEffects(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "chrome", "coating", "lumisene"), problems);
        if (sword.isEmpty()) return "no Chrome sword with a Lumisene coating";
        if (TraitScan.find(sword, Hook.STATIC_DISCHARGE).isEmpty()) problems.add("a Chrome sword has no Static Discharge");
        boolean kindling = !TraitScan.find(sword, Hook.KINDLING).isEmpty();
        if (!kindling) problems.add("a Lumisene coating gives no Kindling");
        Mob target = mob(level, EntityType.HUSK, at, 0);
        Mob near = mob(level, EntityType.HUSK, at, 1.5);
        Mob villager = mob(level, EntityType.VILLAGER, at, -1.5);
        if (target == null || near == null || villager == null) return "couldn't make the test mobs";
        try {
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            target.igniteForSeconds(10f);
            for (int i = 0; i < 8; i++) {
                target.invulnerableTime = 0;
                target.hurt(level.damageSources().playerAttack(player), 1f);
            }
            if (near.getHealth() >= near.getMaxHealth()) problems.add("Static Discharge didn't shock the husk next to the target");
            if (kindling && !near.isOnFire()) problems.add("Kindling didn't set the husk next to the burning target alight");
            if (villager.getHealth() < villager.getMaxHealth()) problems.add("Static Discharge hurt a villager next to the target");
            if (villager.isOnFire()) problems.add("Kindling set a villager next to the target alight");
        } finally {
            target.discard();
            near.discard();
            villager.discard();
        }
        return null;
    }

    private static String meatGrinder(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "pink_slime"), problems);
        if (sword.isEmpty()) return "no Pink Slime sword";
        if (TraitScan.find(sword, Hook.MEAT_GRINDER).isEmpty()) {
            problems.add("a Pink Slime sword has no Meat Grinder");
            return null;
        }
        player.setItemInHand(InteractionHand.MAIN_HAND, sword);
        added = 0;
        heldCopies = 0;
        counting = true;
        for (int i = 0; i < KILLS; i++) {
            Mob husk = mob(level, EntityType.HUSK, at, 0);
            if (husk == null) break;
            husk.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.DIAMOND_SWORD));
            husk.setDropChance(EquipmentSlot.MAINHAND, 2.0f);
            husk.hurt(level.damageSources().playerAttack(player), 1000f);
            if (husk.isAlive()) husk.discard();
        }
        counting = false;
        if (added == 0) problems.add("Meat Grinder added no drops in " + KILLS + " kills");
        if (heldCopies > 0) problems.add("Meat Grinder copied an item the mob was holding " + heldCopies + " times");
        SilentCrossroads.LOGGER.info("[trait check] Meat Grinder added {} drops in {} kills, copied a held item {} times",
                added, KILLS, Math.max(0, heldCopies));
        return null;
    }

    private static String killEffects(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "artron_crystal"), problems);
        if (sword.isEmpty()) return "no Artron Crystal sword";
        if (TraitScan.find(sword, Hook.KILL_EFFECT).isEmpty()) {
            problems.add("an Artron Crystal sword has no kill effect");
            return null;
        }
        player.setItemInHand(InteractionHand.MAIN_HAND, sword);
        Mob husk = mob(level, EntityType.HUSK, at, 0);
        if (husk == null) return "couldn't make a husk";
        husk.hurt(level.damageSources().playerAttack(player), 1000f);
        if (husk.isAlive()) husk.discard();
        MobEffectInstance haste = player.getEffect(MobEffects.DIG_SPEED);
        if (haste == null) problems.add("a kill with Chronal gave no Haste");
        else if (haste.getAmplifier() > 1) problems.add("a kill gave Haste " + (haste.getAmplifier() + 1) + ", above level II");
        return null;
    }

    private static String wisdom(Player player, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("binding", "warden_tendril"), problems);
        if (sword.isEmpty()) return "no sword with a Warden Tendril binding";
        if (TraitScan.find(sword, Hook.WISDOM).isEmpty()) {
            problems.add("a Warden Tendril binding gives no Wisdom");
            return null;
        }
        player.setItemInHand(InteractionHand.MAIN_HAND, sword);
        int start = player.totalExperience;
        player.giveExperiencePoints(100);
        int got = player.totalExperience - start;
        if (got <= 100) problems.add("Wisdom gave " + got + " experience for 100");
        return null;
    }

    // ------------------------------------------------------------------------------------------ helpers

    /** A test mob at the spot (offset along x), with no AI and plenty of health, already in the world. */
    private static Mob mob(ServerLevel level, EntityType<? extends Mob> type, BlockPos at, double dx) {
        Mob mob = type.create(level);
        if (mob == null) return null;
        mob.moveTo(at.getX() + 0.5 + dx, at.getY(), at.getZ() + 0.5, 0f, 0f);
        mob.setNoAi(true);
        mob.setSilent(true);
        var health = mob.getAttribute(Attributes.MAX_HEALTH);
        if (health != null) health.setBaseValue(200.0);
        mob.setHealth(mob.getMaxHealth());
        level.addFreshEntity(mob);
        return mob;
    }

    /**
     * Gear of this type with the given parts (part type path to material path, ours unless it has a namespace); its
     * other required parts from Silent Gear's iron and wood, or the first material allowed there.
     */
    static ItemStack build(ResourceLocation typeId, Map<String, String> chosen, List<String> problems) {
        Optional<GearType> type = GearCommand.find(typeId);
        if (type.isEmpty()) {
            problems.add("no gear type " + typeId);
            return ItemStack.EMPTY;
        }
        GearItem item = GearType.getItem(type.get());
        if (item == null) return ItemStack.EMPTY;
        Map<PartType, Material> wanted = new LinkedHashMap<>();
        for (Map.Entry<String, String> e : chosen.entrySet()) {
            PartType pt = SgRegistries.PART_TYPE.get(ResourceLocation.fromNamespaceAndPath("silentgear", e.getKey()));
            ResourceLocation mid = e.getValue().contains(":") ? ResourceLocation.parse(e.getValue()) : SilentCrossroads.id(e.getValue());
            Material m = SgRegistries.MATERIAL.get(mid);
            if (pt == null || m == null) return ItemStack.EMPTY;  // that material's mod isn't here: the case is skipped
            wanted.put(pt, m);
        }
        ItemStack stack = new ItemStack(item);
        PartList parts = PartList.of();
        Set<PartType> done = new HashSet<>();
        for (PartType pt : item.getRequiredParts()) {
            Material m = wanted.containsKey(pt) ? wanted.get(pt) : fallback(type.get(), pt);
            Optional<PartInstance> part = m == null ? Optional.empty() : part(type.get(), pt, m);
            if (part.isEmpty()) {
                problems.add("couldn't make the " + SgRegistries.PART_TYPE.getKey(pt) + " of a " + typeId + " from "
                        + (m == null ? "anything" : SgRegistries.MATERIAL.getKey(m)));
                return ItemStack.EMPTY;
            }
            parts.add(part.get());
            done.add(pt);
        }
        for (Map.Entry<PartType, Material> e : wanted.entrySet()) {
            if (done.contains(e.getKey())) continue;
            Optional<PartInstance> part = part(type.get(), e.getKey(), e.getValue());
            if (part.isEmpty() || !item.supportsPart(stack, part.get())) {
                problems.add("a " + typeId + " can't take a " + SgRegistries.PART_TYPE.getKey(e.getKey()) + " of "
                        + SgRegistries.MATERIAL.getKey(e.getValue()));
                return ItemStack.EMPTY;
            }
            parts.add(part.get());
        }
        GearData.writeConstructionParts(stack, parts);
        GearData.recalculateGearData(stack, null);
        parts.forEach(p -> p.onAddToGear(stack));
        return stack;
    }

    private static Optional<PartInstance> part(GearType type, PartType pt, Material m) {
        return pt.getCompoundPartItem(type)
                .map(item -> PartInstance.from(item.create(List.of(GearCommand.instance(m)))))
                .filter(p -> p != null && p.isValid());
    }

    private static Material fallback(GearType type, PartType pt) {
        for (String id : List.of("iron", "wood", "flint", "feather", "string")) {
            Material m = SgRegistries.MATERIAL.get(ResourceLocation.fromNamespaceAndPath("silentgear", id));
            if (m != null && GearCommand.instance(m).isCraftingAllowed(pt, type)) return m;
        }
        for (Material m : GearCommand.usable()) {
            if (GearCommand.instance(m).isCraftingAllowed(pt, type)) return m;
        }
        return null;
    }
}
