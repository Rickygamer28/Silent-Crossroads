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
 *   <li>the conditional effects: Sherwood (more damage while sneaking), Bulwark (an armor piece takes less from a hit),
 *   Kinetic (Haste while sprinting, not while walking), Skyleaf (mends under the open sky), Netherveil (mobs nearby
 *   glow in the dark), Ichorglass (life steal) and Collapsar (Gravity Well pulls the mobs near the target, but not a
 *   villager); these use alloys, so they run with the full test pack and are skipped with fewer mods</li>
 *   <li>0.38's hooks: Skyjade Edge (a new skyjade sword beats a worn one) and Life Tithe (a hellforged swing costs life
 *   once, however many mobs it sweeps,
 *   above half health and deals more, and never takes you below half), Cannon Blast (the 6th cast iron hit hurts the
 *   husk beside the target, never a villager, and one swing that sweeps six mobs counts once), Apotheosis (Silent Gear swords, pickaxes, axes, bows, chestplates
 *   and shields get a loot category, so sockets and affixes work on them; Champion's Bane hits an elite harder),
 *   Capturing (a kill drops the husk's spawn egg, a boss's kill none), Zero-G (an ostrum hit makes the husk levitate)</li>
 *   <li>0.38's new parts: every Crossroads binding, grip, bowstring, fletching and lining builds onto real gear (a
 *   sword, a bow, an arrow, a chestplate) and the gear ends up with the traits the material gives that part</li>
 *   <li>saving: a part from every usable material, as the gear command makes them, saves to NBT (a
 *   client run once crashed saving the player's inventory, holding gear with random materials)</li>
 *   <li>performance: how long hits with trait-heavy swords take in a crowd of 40 mobs and how long their inventory
 *   ticks take, logged, with a generous limit (against a plain sword's hit, which in a big pack is mostly other mods'
 *   handlers) that only a runaway trait would pass</li>
 * </ul>
 * Each case is skipped, not failed, when its material didn't load. Anything wrong is logged as an error, which fails
 * the CI run.
 */
public final class TraitCheck {
    private static final ResourceLocation SWORD = ResourceLocation.fromNamespaceAndPath("silentgear", "sword");
    private static final ResourceLocation ARROW = ResourceLocation.fromNamespaceAndPath("silentgear", "arrow");
    private static final ResourceLocation CHESTPLATE = ResourceLocation.fromNamespaceAndPath("silentgear", "chestplate");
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
        noCrits(player);
        Map<String, Case> cases = new LinkedHashMap<>();
        cases.put("arrows", () -> arrows(level, player, at, problems));
        cases.put("area effects", () -> areaEffects(level, player, at, problems));
        cases.put("Meat Grinder", () -> meatGrinder(level, player, at, problems));
        cases.put("kill effects", () -> killEffects(level, player, at, problems));
        cases.put("Wisdom", () -> wisdom(player, problems));
        cases.put("conditional damage", () -> conditionalDamage(level, player, at, problems));
        cases.put("damage reduction", () -> damageReduction(level, at, problems));
        cases.put("wielder effect", () -> wielderEffect(level, player, problems));
        cases.put("repair", () -> repair(level, player, problems));
        cases.put("reveal", () -> reveal(level, player, at, problems));
        cases.put("life steal", () -> lifeSteal(level, player, at, problems));
        cases.put("Gravity Well", () -> gravityWell(level, player, at, problems));
        cases.put("Skyjade Edge", () -> skyjadeEdge(level, player, at, problems));
        cases.put("Life Tithe", () -> lifeTithe(level, player, at, problems));
        cases.put("Cannon Blast", () -> cannonBlast(level, player, at, problems));
        cases.put("Apotheosis", () -> apotheosis(level, player, at, problems));
        cases.put("Capturing", () -> capturing(level, player, at, problems));
        cases.put("Zero-G", () -> zeroG(level, player, at, problems));
        cases.put("new parts", () -> newParts(problems));
        cases.put("saving", () -> saving(level, problems));
        cases.put("performance", () -> performance(level, player, at, problems));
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
                player.setShiftKeyDown(false);
                player.setSprinting(false);
                player.moveTo(at.getX() + 0.5, at.getY(), at.getZ() - 3.5, 0f, 0f);
            }
        }
        if (problems.isEmpty()) {
            SilentCrossroads.LOGGER.info("[trait check] passed ({} run, {} skipped){}", ran[0], skipped.size(),
                    skipped.isEmpty() ? "" : ": " + String.join(", ", skipped));
        } else {
            for (String p : problems) SilentCrossroads.LOGGER.error("[trait check] FAILED: {}", p);
        }
    }

    /** Every Crossroads grip, binding, bowstring, fletching and lining on real gear, with its part's traits. */
    private static String newParts(List<String> problems) {
        String[][] pairs = {{"grip", "sword"}, {"binding", "sword"}, {"cord", "bow"}, {"fletching", "arrow"},
                {"lining", "chestplate"}};
        int built = 0, traits = 0;
        for (var entry : SgRegistries.MATERIAL.entrySet()) {
            ResourceLocation mid = entry.getKey();
            if (!mid.getNamespace().equals(SilentCrossroads.MOD_ID)) continue;
            var inst = GearCommand.instance(entry.getValue());
            for (String[] pair : pairs) {
                PartType pt = SgRegistries.PART_TYPE.get(ResourceLocation.fromNamespaceAndPath("silentgear", pair[0]));
                Optional<GearType> type = GearCommand.find(ResourceLocation.fromNamespaceAndPath("silentgear", pair[1]));
                if (pt == null || type.isEmpty() || !inst.isCraftingAllowed(pt, type.get())) continue;
                List<ResourceLocation> wanted = new ArrayList<>();
                for (var t : inst.getTraits(net.silentchaos512.gear.api.util.PartGearKey.of(type.get(), pt))) {
                    if (t.isValid() && t.getConditions().isEmpty()) wanted.add(t.getTraitId());
                }
                ItemStack gear = build(ResourceLocation.fromNamespaceAndPath("silentgear", pair[1]),
                        Map.of(pair[0], mid.toString()), problems);
                if (gear.isEmpty()) continue;  // build() said why
                built++;
                Set<ResourceLocation> has = new HashSet<>();
                for (var t : net.silentchaos512.gear.util.TraitHelper.getTraits(gear)) has.add(t.getTraitId());
                for (ResourceLocation w : wanted) {
                    traits++;
                    if (!has.contains(w)) problems.add("a " + pair[1] + " with a " + mid.getPath() + " " + pair[0]
                            + " is missing its " + w + " trait (it has " + has + ")");
                }
            }
        }
        if (built == 0) return "no Crossroads grips, bindings, bowstrings, fletchings or linings loaded";
        SilentCrossroads.LOGGER.info("[trait check] new parts: {} pieces of gear built, {} part traits found on them",
                built, traits);
        return null;
    }

    /** Every usable material's parts, made as /silentcrossroads gear makes them, must save: an item that can't crashes a save. */
    private static String saving(ServerLevel level, List<String> problems) {
        var ops = level.registryAccess().createSerializationContext(net.minecraft.nbt.NbtOps.INSTANCE);
        String[][] pairs = {{"main", "sword"}, {"rod", "sword"}, {"tip", "sword"}, {"coating", "sword"}, {"grip", "sword"},
                {"binding", "sword"}, {"cord", "bow"}, {"fletching", "arrow"}, {"main", "arrow"}, {"lining", "chestplate"},
                {"main", "chestplate"}, {"setting", "ring"}, {"main", "ring"}};
        int saved = 0;
        Set<String> bad = new java.util.TreeSet<>();
        for (Material m : GearCommand.usable()) {
            ResourceLocation id = SgRegistries.MATERIAL.getKey(m);
            var inst = GearCommand.instance(m);
            try {
                var r = net.silentchaos512.gear.gear.material.MaterialInstance.CODEC.encodeStart(ops, inst);
                if (r.error().isPresent()) bad.add(id + " (material: " + r.error().get().message() + ")");
            } catch (Throwable t) {
                bad.add(id + " (material: " + t + ")");
            }
            for (String[] pair : pairs) {
                PartType pt = SgRegistries.PART_TYPE.get(ResourceLocation.fromNamespaceAndPath("silentgear", pair[0]));
                Optional<GearType> type = GearCommand.find(ResourceLocation.fromNamespaceAndPath("silentgear", pair[1]));
                if (pt == null || type.isEmpty() || !inst.isCraftingAllowed(pt, type.get())) continue;
                Optional<PartInstance> part = part(type.get(), pt, m);
                if (part.isEmpty()) continue;
                try {
                    var r = ItemStack.CODEC.encodeStart(ops, part.get().getItem());
                    if (r.error().isPresent()) bad.add(id + " " + pair[0] + " (" + r.error().get().message() + ")");
                    else saved++;
                } catch (Throwable t) {
                    bad.add(id + " " + pair[0] + " (" + t + ")");
                }
                break;  // one part each: every check runs in the server's first tick, which the watchdog limits to 60 s
            }
        }
        for (String b : bad) problems.add("can't be saved: " + b);
        SilentCrossroads.LOGGER.info("[trait check] saving: {} parts saved, {} couldn't be", saved, bad.size());
        return null;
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
                newSwing(player);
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

    /** Sherwood (Sherwood Steel): more damage while sneaking than standing. */
    private static String conditionalDamage(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "sherwood_steel"), problems);
        if (sword.isEmpty()) return "no Sherwood Steel sword";
        Mob target = mob(level, EntityType.HUSK, at, 0);
        if (target == null) return "couldn't make a husk";
        try {
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            float standing = hit(level, player, target, 4f);
            player.setShiftKeyDown(true);
            float sneaking = hit(level, player, target, 4f);
            if (!(sneaking > standing + 0.01f)) problems.add("Sherwood dealt " + sneaking + " sneaking, " + standing + " standing");
            else SilentCrossroads.LOGGER.info("[trait check] Sherwood: {} sneaking against {} standing", sneaking, standing);
        } finally {
            target.discard();
        }
        return null;
    }

    /** Bulwark (Bulwark Steel chestplate): a husk wearing it takes less from the same hit than one without. */
    private static String damageReduction(ServerLevel level, BlockPos at, List<String> problems) {
        ItemStack chest = build(CHESTPLATE, Map.of("main", "bulwark_steel"), problems);
        if (chest.isEmpty()) return "no Bulwark Steel chestplate";
        Mob bare = mob(level, EntityType.HUSK, at, 0);
        Mob armored = mob(level, EntityType.HUSK, at, 3);
        Mob attacker = mob(level, EntityType.ZOMBIE, at, -3);
        if (bare == null || armored == null || attacker == null) return "couldn't make the test mobs";
        try {
            armored.setItemSlot(EquipmentSlot.CHEST, chest);
            float without = mobHit(level, attacker, bare);
            float with = mobHit(level, attacker, armored);
            if (!(with < without - 0.01f)) problems.add("Bulwark let " + with + " through, against " + without + " without it");
            else SilentCrossroads.LOGGER.info("[trait check] Bulwark: {} against {} without it", with, without);
        } finally {
            bare.discard();
            armored.discard();
            attacker.discard();
        }
        return null;
    }

    /** Kinetic (Quartzsteel): Haste while sprinting with it in hand, none while walking. */
    private static String wielderEffect(ServerLevel level, Player player, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "quartzsteel"), problems);
        if (sword.isEmpty()) return "no Quartzsteel sword";
        player.setItemInHand(InteractionHand.MAIN_HAND, sword);
        tick(level, player, sword, 6600);
        boolean walking = player.hasEffect(MobEffects.DIG_SPEED);
        player.setSprinting(true);
        tick(level, player, sword, 6600);
        boolean sprinting = player.hasEffect(MobEffects.DIG_SPEED);
        if (walking) problems.add("Kinetic gave Haste without sprinting");
        if (!sprinting) problems.add("Kinetic gave no Haste while sprinting");
        return null;
    }

    /** Skyleaf (Skyleaf Steel): a worn sword mends under the open sky. */
    private static String repair(ServerLevel level, Player player, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "skyleaf_steel"), problems);
        if (sword.isEmpty()) return "no Skyleaf Steel sword";
        player.setItemInHand(InteractionHand.MAIN_HAND, sword);
        sword.setDamageValue(50);
        if (!level.canSeeSky(player.blockPosition().above())) return "the test spot can't see the sky";
        tick(level, player, sword, 6600);
        if (sword.getDamageValue() >= 50) problems.add("Skyleaf didn't mend a sword under the open sky");
        return null;
    }

    /** Netherveil (Netherveil Steel): in the dark, mobs nearby glow; in daylight on the surface, the trait waits. */
    private static String reveal(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "netherveil_steel"), problems);
        if (sword.isEmpty()) return "no Netherveil Steel sword";
        // inside the ground under the test spot: no sky light, no block light
        BlockPos dark = new BlockPos(at.getX(), level.getMinBuildHeight() + 2, at.getZ());
        if (level.getMaxLocalRawBrightness(dark) >= 7) return "no dark spot under the test spot";
        Mob husk = mob(level, EntityType.HUSK, dark, 2);
        if (husk == null) return "couldn't make a husk";
        try {
            husk.moveTo(dark.getX() + 2.5, dark.getY(), dark.getZ() + 0.5, 0f, 0f);
            player.moveTo(dark.getX() + 0.5, dark.getY(), dark.getZ() + 0.5, 0f, 0f);
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            tick(level, player, sword, 6600);
            if (!husk.hasEffect(MobEffects.GLOWING)) problems.add("Netherveil didn't make a husk next to the player glow in the dark");
        } finally {
            husk.discard();
        }
        return null;
    }

    /** Ichorglass (Ichorglass Matrix): a hit heals the attacker by a share of the damage. */
    private static String lifeSteal(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "ichorglass_matrix"), problems);
        if (sword.isEmpty()) return "no Ichorglass Matrix sword";
        Mob target = mob(level, EntityType.HUSK, at, 0);
        if (target == null) return "couldn't make a husk";
        try {
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            player.setHealth(4f);
            hit(level, player, target, 20f);
            if (!(player.getHealth() > 4f)) problems.add("Ichorglass healed nothing from a 20 damage hit");
        } finally {
            target.discard();
            player.setHealth(player.getMaxHealth());
        }
        return null;
    }

    /** Collapsar (Collapsar Steel): a hit pulls the mobs near the target, but not a villager standing as close. */
    private static String gravityWell(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "collapsar_steel"), problems);
        if (sword.isEmpty()) return "no Collapsar Steel sword";
        Mob target = mob(level, EntityType.HUSK, at, 0);
        Mob near = mob(level, EntityType.HUSK, at, 1.5);
        Mob villager = mob(level, EntityType.VILLAGER, at, -1.5);
        if (target == null || near == null || villager == null) return "couldn't make the test mobs";
        try {
            near.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
            villager.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            hit(level, player, target, 1f);
            if (near.getDeltaMovement().lengthSqr() < 1e-6) problems.add("Gravity Well didn't pull the husk next to the target");
            if (villager.getDeltaMovement().lengthSqr() > 1e-6) problems.add("Gravity Well pulled a villager next to the target");
        } finally {
            target.discard();
            near.discard();
            villager.discard();
        }
        return null;
    }

    /** Skyjade Edge (Deep Aether skyjade): a new sword hits harder than a worn one. */
    private static String skyjadeEdge(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "skyjade"), problems);
        if (sword.isEmpty()) return "no Skyjade sword";
        Mob target = mob(level, EntityType.HUSK, at, 0);
        if (target == null) return "couldn't make a husk";
        try {
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            float fresh = hit(level, player, target, 4f);
            sword.setDamageValue(sword.getMaxDamage() - 1);
            float worn = hit(level, player, target, 4f);
            if (!(fresh > worn + 0.01f)) problems.add("Skyjade Edge dealt " + fresh + " new and " + worn + " worn");
            else SilentCrossroads.LOGGER.info("[trait check] Skyjade Edge: {} new against {} worn", fresh, worn);
        } finally {
            target.discard();
        }
        return null;
    }

    /** Cannon Blast (Create Big Cannons cast iron): the 6th hit hurts the husk beside the target, never a villager. */
    private static String cannonBlast(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "cast_iron"), problems);
        if (sword.isEmpty()) return "no Cast Iron sword";
        Mob target = mob(level, EntityType.HUSK, at, 0);
        Mob near = mob(level, EntityType.HUSK, at, 1.5);
        Mob villager = mob(level, EntityType.VILLAGER, at, -1.5);
        if (target == null || near == null || villager == null) return "couldn't make the test mobs";
        try {
            player.getPersistentData().remove("silentcrossroads_blast_hits");
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            float nearBefore = near.getHealth(), villagerBefore = villager.getHealth();
            // one swing that sweeps 6 mobs counts once: no blast yet
            hit(level, player, target, 1f);
            for (int i = 0; i < 5; i++) sweptHit(level, player, target, 1f);
            if (near.getHealth() < nearBefore) problems.add("Cannon Blast counted every mob of one sweep as a swing");
            for (int i = 0; i < 5; i++) hit(level, player, target, 1f);  // swings 2 to 6
            if (!(near.getHealth() < nearBefore)) problems.add("Cannon Blast didn't hurt the husk next to the target");
            if (villager.getHealth() < villagerBefore) problems.add("Cannon Blast hurt a villager next to the target");
        } finally {
            target.discard();
            near.discard();
            villager.discard();
        }
        return null;
    }

    /** Zero-G (Ad Astra ostrum): a hit gives the target Levitation. */
    private static String zeroG(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "ostrum"), problems);
        if (sword.isEmpty()) return "no Ostrum sword";
        Mob target = mob(level, EntityType.HUSK, at, 0);
        if (target == null) return "couldn't make a husk";
        try {
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            hit(level, player, target, 1f);
            if (!target.hasEffect(net.minecraft.world.effect.MobEffects.LEVITATION)) {
                problems.add("Zero-G gave the husk no Levitation");
            }
        } finally {
            target.discard();
        }
        return null;
    }

    /** Capturing (Timeworn Fabric grip): a kill can drop the mob's spawn egg, never a boss's. */
    private static String capturing(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("grip", "timeworn_fabric"), problems);
        if (sword.isEmpty()) return "no sword with a Timeworn Fabric grip";
        if (TraitScan.find(sword, Hook.CAPTURING).isEmpty()) {
            problems.add("a Timeworn Fabric grip gives no Capturing");
            return null;
        }
        player.setItemInHand(InteractionHand.MAIN_HAND, sword);
        io.github.rickygamer28.silentcrossroads.trait.TraitEvents.captureRoll = 0f;  // every roll succeeds
        try {
            int plain = eggsFromKill(level, player, at, false);
            int boss = eggsFromKill(level, player, at, true);
            if (plain < 0 || boss < 0) return "couldn't make a husk";
            if (plain == 0) problems.add("Capturing dropped no spawn egg from a husk");
            if (boss > 0) problems.add("Capturing dropped a spawn egg from a boss");
            SilentCrossroads.LOGGER.info("[trait check] Capturing: {} egg from a husk, {} from a boss", plain, boss);
        } finally {
            io.github.rickygamer28.silentcrossroads.trait.TraitEvents.captureRoll = -1f;
        }
        return null;
    }

    /** Kills a husk (marked as an Apotheosis boss if asked) and counts the husk spawn eggs it dropped. */
    private static int eggsFromKill(ServerLevel level, Player player, BlockPos at, boolean boss) {
        Mob husk = mob(level, EntityType.HUSK, at, 0);
        if (husk == null) return -1;
        if (boss) husk.getPersistentData().putBoolean("apoth.boss", true);
        net.minecraft.world.phys.AABB around = husk.getBoundingBox().inflate(3);
        husk.hurt(level.damageSources().playerAttack(player), 1000f);
        if (husk.isAlive()) husk.discard();
        int eggs = 0;
        for (net.minecraft.world.entity.item.ItemEntity item : level.getEntitiesOfClass(
                net.minecraft.world.entity.item.ItemEntity.class, around)) {
            if (item.getItem().is(Items.HUSK_SPAWN_EGG)) eggs += item.getItem().getCount();
            item.discard();
        }
        return eggs;
    }

    /**
     * Apotheosis: Silent Gear gear has a loot category (so it takes sockets, affixes and reforging), and Champion's Bane
     * (luminous crystal) hits one of its elites harder than a plain mob.
     */
    private static String apotheosis(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        if (!net.neoforged.fml.ModList.get().isLoaded("apotheosis")) return "no Apotheosis";
        List<String> categories = new ArrayList<>();
        try {
            Class<?> cat = Class.forName("dev.shadowsoffire.apotheosis.loot.LootCategory");
            java.lang.reflect.Method forItem = cat.getMethod("forItem", ItemStack.class);
            java.lang.reflect.Method isNone = cat.getMethod("isNone");
            for (String type : List.of("sword", "pickaxe", "axe", "bow", "chestplate", "shield")) {
                ItemStack gear = build(ResourceLocation.fromNamespaceAndPath("silentgear", type), Map.of(), problems);
                if (gear.isEmpty()) continue;  // build said why
                Object category = forItem.invoke(null, gear);
                if ((boolean) isNone.invoke(category)) {
                    problems.add("Apotheosis gives a Silent Gear " + type + " no loot category (no sockets or affixes)");
                } else {
                    categories.add(type + " " + category);
                }
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            problems.add("Apotheosis' loot categories couldn't be read: " + e);
        }
        SilentCrossroads.LOGGER.info("[trait check] Apotheosis loot categories: {}", categories);

        ItemStack sword = build(SWORD, Map.of("main", "luminous_crystal"), problems);
        if (sword.isEmpty()) return "no Luminous Crystal sword";
        Mob target = mob(level, EntityType.HUSK, at, 0);
        if (target == null) return "couldn't make a husk";
        try {
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            float plain = hit(level, player, target, 4f);
            target.getPersistentData().putBoolean("apoth.miniboss", true);
            float elite = hit(level, player, target, 4f);
            if (!(elite > plain + 0.01f)) problems.add("Champion's Bane dealt " + elite + " to an elite, " + plain + " to a plain husk");
            else SilentCrossroads.LOGGER.info("[trait check] Champion's Bane: {} to an elite against {}", elite, plain);
        } finally {
            target.discard();
        }
        return null;
    }

    /** Life Tithe (Neo Vitae hellforged): above half health a hit costs life and deals more; below, neither. */
    private static String lifeTithe(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack sword = build(SWORD, Map.of("main", "hellforged"), problems);
        if (sword.isEmpty()) return "no Hellforged sword";
        Mob target = mob(level, EntityType.HUSK, at, 0);
        if (target == null) return "couldn't make a husk";
        try {
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
            player.setHealth(player.getMaxHealth());
            player.getPersistentData().remove("silentcrossroads_tithe_paid");
            float paid = hit(level, player, target, 4f);
            float after = player.getHealth();
            // a second mob hit in the same tick (a sweep) gets the bonus without a second price
            float swept = sweptHit(level, player, target, 4f);
            float afterSweep = player.getHealth();
            player.setHealth(player.getMaxHealth() / 2f);
            player.getPersistentData().remove("silentcrossroads_tithe_paid");  // a new swing
            float low = hit(level, player, target, 4f);
            float lowAfter = player.getHealth();
            if (!(after < player.getMaxHealth())) problems.add("Life Tithe cost no health at full health");
            if (afterSweep < after) problems.add("Life Tithe charged twice for one swing");
            if (!(swept > low + 0.01f)) problems.add("Life Tithe gave a swept mob no bonus (" + swept + ")");
            if (lowAfter < player.getMaxHealth() / 2f) problems.add("Life Tithe took health below half");
            if (!(paid > low + 0.01f)) problems.add("Life Tithe dealt " + paid + " when paid, " + low + " when not");
        } finally {
            target.discard();
            player.setHealth(player.getMaxHealth());
        }
        return null;
    }

    /**
     * How much slower than a plain sword's hit a hit with trait-heavy gear may be, on average, in a crowd of mobs: a
     * fixed allowance, plus up to HIT_TIMES plain hits, since an area effect really does hurt several mobs at once
     * and each of those costs a whole hit (in a big pack, mostly other mods' damage handlers). Generous: the CI runner
     * is slow and noisy, and only a runaway trait should fail.
     */
    private static final double MAX_HIT_MICROS = 2000;
    private static final double HIT_TIMES = 8;
    /** Slowest one inventory tick of a trait-heavy item may be, on average. */
    private static final double MAX_TICK_MICROS = 200;
    private static final int CROWD = 40;
    private static final int HITS = 400;
    private static final int TICKS = 4000;

    /**
     * How long the trait code takes: hits with trait-heavy swords (area effects, Gravity Well, conditional damage,
     * life steal) on one mob of a crowd of 40, against a plain iron sword, and inventory ticks of those swords and of
     * a Bulwark Steel chestplate (the timers of wielder effects, reveal and repair). Logs the times, and fails only
     * when one is far beyond what a server can carry.
     */
    private static String performance(ServerLevel level, Player player, BlockPos at, List<String> problems) {
        ItemStack plain = build(SWORD, Map.of("main", "silentgear:iron"), problems);
        Map<String, ItemStack> heavy = new LinkedHashMap<>();
        heavy.put("Chrome + Lumisene", build(SWORD, Map.of("main", "chrome", "coating", "lumisene"), problems));
        heavy.put("Collapsar Steel", build(SWORD, Map.of("main", "collapsar_steel"), problems));
        heavy.put("Sherwood Steel", build(SWORD, Map.of("main", "sherwood_steel"), problems));
        heavy.put("Ichorglass Matrix", build(SWORD, Map.of("main", "ichorglass_matrix"), problems));
        heavy.put("Quartzsteel", build(SWORD, Map.of("main", "quartzsteel"), problems));
        heavy.put("Netherveil Steel", build(SWORD, Map.of("main", "netherveil_steel"), problems));
        heavy.put("Bulwark Steel chestplate", build(CHESTPLATE, Map.of("main", "bulwark_steel"), problems));
        if (plain.isEmpty() || heavy.values().stream().anyMatch(ItemStack::isEmpty)) return "not every test alloy loaded";
        List<Mob> crowd = new ArrayList<>();
        try {
            for (int i = 0; i < CROWD; i++) {
                Mob m = mob(level, EntityType.HUSK, at, 0);
                if (m == null) return "couldn't make the crowd";
                m.moveTo(at.getX() + 0.5 + (i % 8) * 0.7 - 2.5, at.getY(), at.getZ() + 0.5 + (i / 8) * 0.7 - 1.5, 0f, 0f);
                crowd.add(m);
            }
            crowd.get(0).igniteForSeconds(100f);  // so Kindling has something to spread
            // warm everything up first (the first gear timed would otherwise pay for loading classes), and time the
            // plain sword before and after the rest, keeping the faster
            for (ItemStack gear : heavy.values()) hits(level, player, gear, crowd);
            double base = hits(level, player, plain, crowd);
            List<String> report = new ArrayList<>();
            report.add(String.format(java.util.Locale.ROOT, "plain iron sword %.1f us a hit", base));
            Map<String, Double> times = new LinkedHashMap<>();
            for (Map.Entry<String, ItemStack> e : heavy.entrySet()) {
                if (e.getValue().getItem() instanceof net.silentchaos512.gear.item.gear.GearArmorItem) continue;
                times.put(e.getKey(), hits(level, player, e.getValue(), crowd));
            }
            base = Math.min(base, hits(level, player, plain, crowd));
            report.set(0, String.format(java.util.Locale.ROOT, "plain iron sword %.1f us a hit", base));
            double limit = MAX_HIT_MICROS + HIT_TIMES * base;
            for (Map.Entry<String, Double> e : times.entrySet()) {
                report.add(String.format(java.util.Locale.ROOT, "%s %.1f", e.getKey(), e.getValue()));
                if (e.getValue() > limit) problems.add(String.format(java.util.Locale.ROOT,
                        "a hit with a %s sword took %.0f us on average (limit %.0f)", e.getKey(), e.getValue(), limit));
            }
            SilentCrossroads.LOGGER.info("[trait check] performance, hits in a crowd of {}: {}", CROWD, String.join(", ", report));
            report.clear();
            BlockPos dark = new BlockPos(at.getX(), level.getMinBuildHeight() + 2, at.getZ());
            for (Map.Entry<String, ItemStack> e : heavy.entrySet()) {
                ItemStack gear = e.getValue();
                boolean armor = gear.getItem() instanceof net.silentchaos512.gear.item.gear.GearArmorItem;
                if (armor) player.setItemSlot(EquipmentSlot.CHEST, gear);
                else player.setItemInHand(InteractionHand.MAIN_HAND, gear);
                player.setSprinting(true);
                // under the crowd's spot in the dark for Netherveil's reveal, which then finds the whole crowd
                if (e.getKey().startsWith("Netherveil")) player.moveTo(dark.getX() + 0.5, dark.getY(), dark.getZ() + 0.5, 0f, 0f);
                gear.setDamageValue(Math.min(gear.getMaxDamage() - 1, 100));
                for (int i = 0; i < 200; i++) tick(level, player, gear, i);  // warm up
                long start = System.nanoTime();
                for (int i = 0; i < TICKS; i++) tick(level, player, gear, 200 + i);
                double t = (System.nanoTime() - start) / 1000.0 / TICKS;
                report.add(String.format(java.util.Locale.ROOT, "%s %.2f", e.getKey(), t));
                if (t > MAX_TICK_MICROS) problems.add(String.format(java.util.Locale.ROOT,
                        "an inventory tick of a %s took %.0f us on average (limit %.0f)", e.getKey(), t, MAX_TICK_MICROS));
                if (armor) player.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY);
                player.setSprinting(false);
                player.removeAllEffects();
                player.moveTo(at.getX() + 0.5, at.getY(), at.getZ() - 3.5, 0f, 0f);
            }
            SilentCrossroads.LOGGER.info("[trait check] performance, us per inventory tick: {}", String.join(", ", report));
        } finally {
            for (Mob m : crowd) m.discard();
        }
        return null;
    }

    /** Average microseconds of one hit with this gear on mobs of the crowd (after a warm-up). */
    private static double hits(ServerLevel level, Player player, ItemStack gear, List<Mob> crowd) {
        player.setItemInHand(InteractionHand.MAIN_HAND, gear);
        for (int i = 0; i < 50; i++) crowdHit(level, player, crowd.get(i % crowd.size()), crowd);
        long start = System.nanoTime();
        for (int i = 0; i < HITS; i++) crowdHit(level, player, crowd.get((i * 7) % crowd.size()), crowd);
        return (System.nanoTime() - start) / 1000.0 / HITS;
    }

    private static void crowdHit(ServerLevel level, Player player, Mob target, List<Mob> crowd) {
        target.invulnerableTime = 0;
        target.hurt(level.damageSources().playerAttack(player), 2f);
        for (Mob m : crowd) {
            if (m.getHealth() < 100f) m.setHealth(m.getMaxHealth());
            m.invulnerableTime = 0;
        }
    }

    // ------------------------------------------------------------------------------------------ helpers

    /**
     * A player melee hit on the target, as a swing of its own; returns the damage after the trait handlers (before
     * armor). The test's hits all land in the same tick, which the swing counters would take for one sweep.
     */
    private static float hit(ServerLevel level, Player player, Mob target, float amount) {
        newSwing(player);
        return sweptHit(level, player, target, amount);
    }

    /** Another mob hit by the same swing (a sweep): the swing counters don't move. */
    private static float sweptHit(ServerLevel level, Player player, Mob target, float amount) {
        target.invulnerableTime = 0;
        watched = target;
        seen = -1f;
        target.hurt(level.damageSources().playerAttack(player), amount);
        watched = null;
        target.setHealth(target.getMaxHealth());
        return seen;
    }

    /** Forgets which tick each swing counter last counted, so the next hit starts a new swing. */
    private static void newSwing(Player player) {
        net.minecraft.nbt.CompoundTag data = player.getPersistentData();
        for (String key : new ArrayList<>(data.getAllKeys())) {
            if (key.startsWith("silentcrossroads_") && key.endsWith(io.github.rickygamer28.silentcrossroads.trait.ModHookEffect.SWING)) data.remove(key);
        }
    }

    /** A mob's melee hit of 10 on the target; returns the damage after the trait handlers (before armor). */
    private static float mobHit(ServerLevel level, Mob attacker, Mob target) {
        target.invulnerableTime = 0;
        watched = target;
        seen = -1f;
        target.hurt(level.damageSources().mobAttack(attacker), 10f);
        watched = null;
        target.setHealth(target.getMaxHealth());
        return seen;
    }

    /** One inventory tick of the held gear on a tick count that every trait timer divides (20, 40, 66, 100...). */
    private static void tick(ServerLevel level, Player player, ItemStack gear, int tickCount) {
        player.tickCount = tickCount;
        gear.inventoryTick(level, player, player.getInventory().selected, true);
    }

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
        noCrits(mob);
        level.addFreshEntity(mob);
        return mob;
    }

    /**
     * Apothic Attributes gives every living thing, players and mobs alike, a 5% base crit chance: a random crit would
     * make the damage comparisons flaky.
     */
    private static void noCrits(net.minecraft.world.entity.LivingEntity entity) {
        net.minecraft.core.registries.BuiltInRegistries.ATTRIBUTE
                .getHolder(ResourceLocation.fromNamespaceAndPath("apothic_attributes", "crit_chance"))
                .map(entity::getAttribute).ifPresent(crit -> crit.setBaseValue(0.0));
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
