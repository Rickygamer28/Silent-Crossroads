package io.github.rickygamer28.silentcrossroads.bonus;

import io.github.rickygamer28.silentcrossroads.AlloyData;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.silentchaos512.gear.api.util.DataResource;
import net.silentchaos512.gear.gear.material.MaterialInstance;
import net.silentchaos512.gear.gear.part.PartInstance;
import net.silentchaos512.gear.item.GearItemSet;
import net.silentchaos512.gear.item.gear.GearArmorItem;
import net.silentchaos512.gear.setup.GearItemSets;
import net.silentchaos512.gear.setup.SgItems;
import net.silentchaos512.gear.setup.SgRegistries;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Checks at server start, when the JVM runs with -Dsilentcrossroads.selftest=true (the CI server test does), that set
 * bonuses and combos really work: every alloy has a set bonus, every combo names traits that exist, a full set of
 * Arcane Conduit armor is recognised (and its worn colour is the alloy's flow, so the armor mixin is applied), the set
 * bonus switches on with four pieces and off with three, and it really cuts magic damage; and a full set coated
 * with one Malum spirit adds that coating set's bonus. Anything wrong is logged as
 * an error, which fails the CI run.
 */
public final class BonusCheck {
    /** Thaumium (Arcane I) + Energized Steel (Charged I): iron tier, 10% less magic damage and Speed. */
    private static final String ALLOY = "arcane_conduit";
    /** A coating set (BonusData.COAT_SETS): Regeneration at low health and more damage to undead. */
    private static final String COAT = "sacred_spirit";

    /** The damage the test zombie is about to take, read after every other handler (armor comes later). */
    private static volatile Zombie target;
    private static volatile float seen = -1f;

    private BonusCheck() {}

    private static void capture(net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event) {
        if (event.getEntity() == target) seen = event.isCanceled() ? 0f : event.getAmount();
    }

    public static void onServerStarted(ServerStartedEvent event) {
        if (!Boolean.getBoolean("silentcrossroads.selftest")) return;
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.LOWEST, true,
                net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent.class, BonusCheck::capture);
        List<String> problems = new ArrayList<>();
        try {
            run(event.getServer(), problems);
        } catch (Throwable t) {
            problems.add("crashed: " + t);
        }
        if (problems.isEmpty()) {
            SilentCrossroads.LOGGER.info("[bonus check] passed");
        } else {
            for (String p : problems) SilentCrossroads.LOGGER.error("[bonus check] FAILED: {}", p);
        }
    }

    private static void run(MinecraftServer server, List<String> problems) {
        for (AlloyData.Entry alloy : AlloyData.ALLOYS) {
            if (!BonusData.SETS.containsKey(alloy.id())) problems.add(alloy.id() + " has no set bonus");
            if (alloy.colors().isEmpty()) problems.add(alloy.id() + " has no colours");
        }
        Set<ResourceLocation> traits = new HashSet<>();
        for (Map.Entry<ResourceLocation, ?> e : SgRegistries.TRAIT.entrySet()) traits.add(e.getKey());
        for (BonusData.Combo combo : BonusData.COMBOS) {
            if (!traits.contains(combo.traitA())) problems.add("combo " + combo.id() + ": no trait " + combo.traitA());
            if (!traits.contains(combo.traitB())) problems.add("combo " + combo.id() + ": no trait " + combo.traitB());
            // its discovery advancement (a toast the first time the combo is on)
            if (server.getAdvancements().get(SilentCrossroads.id("combos/" + combo.id())) == null) {
                problems.add("combo " + combo.id() + ": no advancement combos/" + combo.id());
            }
        }

        ResourceLocation materialId = SilentCrossroads.id(ALLOY);
        if (SgRegistries.MATERIAL.get(materialId) == null) {
            problems.add("the " + ALLOY + " material didn't load");
            return;
        }
        MaterialInstance material = MaterialInstance.of(DataResource.material(materialId));
        List<GearItemSet<GearArmorItem>> sets = List.of(GearItemSets.HELMET, GearItemSets.CHESTPLATE,
                GearItemSets.LEGGINGS, GearItemSets.BOOTS);
        EquipmentSlot[] slots = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
        Zombie zombie = EntityType.ZOMBIE.create(server.overworld());
        if (zombie == null) {
            problems.add("couldn't make a zombie to wear the armor");
            return;
        }
        for (int i = 0; i < 4; i++) {
            PartInstance plates = PartInstance.from(sets.get(i).mainPart().create(material, 1));
            if (plates == null) {
                problems.add(sets.get(i).name() + ": " + ALLOY + " plates aren't a valid part");
                return;
            }
            ItemStack piece = sets.get(i).gearItem().construct(List.of(plates));
            if (!ALLOY.equals(AlloyGear.mainAlloy(piece))) {
                problems.add(sets.get(i).name() + " made of " + ALLOY + " isn't recognised as that alloy");
            }
            if (GearArmorItem.getArmorColor(piece) != 0xFFFFFFFF) {
                problems.add("alloy armor isn't drawn in the alloy's colours (the armor mixin didn't apply)");
            }
            zombie.setItemSlot(slots[i], piece);
        }
        int expected = BonusData.SETS.get(ALLOY).bonuses().size();
        int on = BonusEngine.activeCount(zombie);
        if (on != expected) problems.add("a full set of " + ALLOY + " turns on " + on + " bonuses, not " + expected);

        // 10 magic damage is cut 10% by Arcane I before armor (Silent Gear's magic armor takes its share after)
        zombie.setHealth(zombie.getMaxHealth());
        target = zombie;
        seen = -1f;
        zombie.hurt(server.overworld().damageSources().magic(), 10f);
        target = null;
        if (Math.abs(seen - 9f) > 0.01f) problems.add("a full set let " + seen + " of 10 magic damage through, not 9");
        else SilentCrossroads.LOGGER.info("[bonus check] a full set of {} cut 10 magic damage to {}", ALLOY, seen);

        // how long the bonus lookups take: once a second per player, and on every hit for both sides
        Zombie plain = EntityType.ZOMBIE.create(server.overworld());
        if (plain != null) {
            SilentCrossroads.LOGGER.info("[bonus check] timing: bonus lookup {} for a full alloy set, {} for a mob with no gear;"
                            + " full-set check {}", micros(() -> BonusEngine.activeCount(zombie)),
                    micros(() -> BonusEngine.activeCount(plain)), micros(() -> BonusEngine.fullSet(zombie)));
        }

        zombie.setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY);
        if (BonusEngine.activeCount(zombie) != 0) problems.add("three pieces still give the set bonus");

        // coating sets: the same plates with a Sacred Spirit coating on every piece add that coating's bonus
        for (String coat : BonusData.COAT_SETS.keySet()) {
            if (SgRegistries.MATERIAL.get(SilentCrossroads.id(coat)) == null) problems.add("coating set " + coat + ": no such material");
        }
        ResourceLocation coatId = SilentCrossroads.id(COAT);
        if (SgRegistries.MATERIAL.get(coatId) != null) {
            MaterialInstance coatMaterial = MaterialInstance.of(DataResource.material(coatId));
            for (int i = 0; i < 4; i++) {
                PartInstance plates = PartInstance.from(sets.get(i).mainPart().create(material, 1));
                PartInstance coating = PartInstance.from(SgItems.COATING.get().create(coatMaterial, 1));
                if (plates == null || coating == null) {
                    problems.add("couldn't make " + COAT + " coated armor");
                    break;
                }
                ItemStack piece = sets.get(i).gearItem().construct(List.of(plates, coating));
                if (!COAT.equals(AlloyGear.coatingMaterial(piece))) {
                    problems.add(sets.get(i).name() + " coated with " + COAT + " isn't recognised as that coating");
                }
                zombie.setItemSlot(slots[i], piece);
            }
            int coatExpected = expected + BonusData.COAT_SETS.get(COAT).size();
            int coatOn = BonusEngine.activeCount(zombie);
            if (coatOn != coatExpected) {
                problems.add("a full " + COAT + " coated set turns on " + coatOn + " bonuses, not " + coatExpected);
            } else {
                SilentCrossroads.LOGGER.info("[bonus check] a full {} coated set adds its {} bonuses", COAT,
                        BonusData.COAT_SETS.get(COAT).size());
            }
        }
        // a metal set: four pieces of one hard mod metal (the first one whose mod is installed) turn on its half
        java.util.Set<String> alloyIds = new java.util.HashSet<>();
        for (AlloyData.Entry alloy : AlloyData.ALLOYS) alloyIds.add(alloy.id());
        String metal = BonusData.SETS.keySet().stream().sorted()
                .filter(id -> !alloyIds.contains(id) && SgRegistries.MATERIAL.get(SilentCrossroads.id(id)) != null)
                .findFirst().orElse(null);
        if (metal == null) {
            SilentCrossroads.LOGGER.info("[bonus check] no metal with a set of its own is installed, skipped");
        } else {
            MaterialInstance metalMaterial = MaterialInstance.of(DataResource.material(SilentCrossroads.id(metal)));
            boolean made = true;
            for (int i = 0; i < 4; i++) {
                PartInstance plates = PartInstance.from(sets.get(i).mainPart().create(metalMaterial, 1));
                if (plates == null) {
                    made = false;
                    break;
                }
                ItemStack piece = sets.get(i).gearItem().construct(List.of(plates));
                if (!metal.equals(AlloyGear.setMaterial(piece))) {
                    problems.add(sets.get(i).name() + " made of " + metal + " isn't recognised for its set");
                }
                zombie.setItemSlot(slots[i], piece);
            }
            if (made) {
                int metalExpected = BonusData.SETS.get(metal).bonuses().size();
                int metalOn = BonusEngine.activeSetCount(zombie);
                if (metalOn != metalExpected) {
                    problems.add("a full set of " + metal + " turns on " + metalOn + " bonuses, not " + metalExpected);
                } else {
                    SilentCrossroads.LOGGER.info("[bonus check] a full set of {} turns on its {} bonuses", metal, metalOn);
                }
            }
        }
        zombie.discard();
    }

    /** Microseconds per call, as text, after a warm-up. */
    static String micros(Runnable call) {
        for (int i = 0; i < 5000; i++) call.run();
        int n = 50000;
        long t = System.nanoTime();
        for (int i = 0; i < n; i++) call.run();
        return String.format(java.util.Locale.ROOT, "%.2f us", (System.nanoTime() - t) / 1000.0 / n);
    }
}
