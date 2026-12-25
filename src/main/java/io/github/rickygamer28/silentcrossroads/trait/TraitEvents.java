package io.github.rickygamer28.silentcrossroads.trait;

import io.github.rickygamer28.silentcrossroads.Config;
import io.github.rickygamer28.silentcrossroads.compat.ModApis;
import io.github.rickygamer28.silentcrossroads.trait.ModHookEffect.Hook;
import io.github.rickygamer28.silentcrossroads.trait.TraitScan.Found;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.GlobalPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingEvent;
import net.neoforged.neoforge.event.entity.living.LivingExperienceDropEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.BlockDropsEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.fluids.capability.IFluidHandlerItem;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.ItemHandlerHelper;

import java.util.Iterator;
import java.util.List;
import java.util.Optional;

/** The {@link ModHookEffect} hooks that run on game events: kills, block drops, mining, right-clicks, jumps. */
public final class TraitEvents {
    private static final ThreadLocal<Boolean> AREA_MINING = ThreadLocal.withInitial(() -> false);
    private static final String STREAK_TIME = "silentcrossroads_streak_time";
    private static final String STREAK_COUNT = "silentcrossroads_streak_count";
    private static final String BLINK_TIME = "silentcrossroads_blink";
    private static final String SOULBOUND = "silentcrossroads_soulbound";

    private TraitEvents() {}

    // ------------------------------------------------------------------ kills

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        if (!(event.getSource().getEntity() instanceof ServerPlayer player)) return;
        LivingEntity killed = event.getEntity();
        ItemStack weapon = player.getMainHandItem();
        var random = player.getRandom();
        float reward = (float) Config.get(Config.KILL_REWARDS);

        for (Found f : TraitScan.find(weapon, Hook.KILL_EFFECT)) {
            if (f.effect().effect().isEmpty() || !GearEnergy.spend(weapon, ModHookEffect.energyCost(f.effect().cost()))) {
                continue;
            }
            // level II at most: with trait levels up to 4 on endgame gear, Strength or Regeneration IV per kill is too much
            player.addEffect(new MobEffectInstance(f.effect().effect().get(),
                    Math.max(20, f.effect().interval() * 20), Math.min(1, f.level() - 1)));
        }
        for (Found f : TraitScan.find(weapon, Hook.AUREAL_KILL)) {
            ModApis.ForbiddenArcanus.addAureal(player, Math.max(1, Math.round(f.value() * reward)));
        }
        for (Found f : TraitScan.find(weapon, Hook.SOUL_VIAL)) {
            if (random.nextFloat() < f.value() * reward) ModApis.EnderIO.fillSoulVial(player, killed);
        }
        for (Found f : TraitScan.find(weapon, Hook.SOUL_JAR)) {
            ModApis.MysticalAgriculture.addSouls(player, killed, f.value() * reward);
        }
        for (Found f : TraitScan.find(weapon, Hook.SOUL_SHARD)) {
            if (killed.getType().is(EntityTypeTags.UNDEAD) && random.nextFloat() < f.value() * reward) {
                ModApis.eidolonSoulShard().ifPresent(item -> killed.spawnAtLocation(new ItemStack(item)));
            }
        }
        for (Found f : TraitScan.find(weapon, Hook.BLOOD_FILL)) {
            ModApis.fluid("evilcraft:blood").ifPresent(blood -> fill(player, blood, Math.round(f.value() * reward)));
        }
        for (Found f : TraitScan.find(weapon, Hook.EMC_KILL)) {
            ModApis.ProjectE.addEmc(player, (long) (f.value() * killed.getMaxHealth() * reward));
        }
        for (Found f : TraitScan.find(weapon, Hook.CAPTURING)) {
            // like Apotheosis' Capturing: a chance for the mob's spawn egg, never from bosses
            if (killed instanceof Player || ModHookEffect.isChampion(killed)) continue;
            float roll = captureRoll >= 0f ? captureRoll : random.nextFloat();
            if (roll >= f.value() * reward) continue;
            net.minecraft.world.item.SpawnEggItem egg = net.minecraft.world.item.SpawnEggItem.byId(killed.getType());
            if (egg != null) killed.spawnAtLocation(new ItemStack(egg));
        }
    }

    /** TraitCheck sets this to 0 so every Capturing roll succeeds; below 0 (always, in play) the roll is random. */
    public static float captureRoll = -1f;

    @SubscribeEvent
    public static void onExperience(LivingExperienceDropEvent event) {
        Player player = event.getAttackingPlayer();
        if (player == null || player.level().isClientSide) return;
        ItemStack weapon = player.getMainHandItem();
        List<Found> xp = TraitScan.find(weapon, Hook.XP_BONUS);
        float bonus = TraitScan.total(xp);
        for (Found f : TraitScan.find(weapon, Hook.AUREAL_KILL)) bonus += f.effect().amount();
        int base = event.getDroppedExperience();
        int extra = Math.round(base * bonus * (float) Config.get(Config.KILL_REWARDS));
        if (extra <= 0) return;
        boolean toTank = xp.stream().anyMatch(f -> f.effect().amount() > 0);
        if (toTank) {
            Optional<Fluid> fluid = ModApis.experienceFluid();
            if (fluid.isPresent()) {
                int filled = fill(player, fluid.get(), extra * 20);
                extra -= filled / 20;
            }
        }
        event.setDroppedExperience(base + extra);
    }

    /** Puts fluid into tanks and containers in the inventory; returns how much went in. */
    private static int fill(Player player, Fluid fluid, int millibuckets) {
        if (millibuckets <= 0) return 0;
        var inv = player.getInventory();
        int remaining = millibuckets;
        for (int slot = 0; slot < inv.items.size() && remaining > 0; slot++) {
            ItemStack stack = inv.items.get(slot);
            if (stack.isEmpty() || stack.getCount() != 1) continue;
            IFluidHandlerItem handler = stack.getCapability(Capabilities.FluidHandler.ITEM);
            if (handler == null) continue;
            int filled = handler.fill(new FluidStack(fluid, remaining), IFluidHandler.FluidAction.EXECUTE);
            if (filled > 0) {
                inv.items.set(slot, handler.getContainer());
                remaining -= filled;
            }
        }
        return millibuckets - remaining;
    }

    // ------------------------------------------------------------------ Zanite Edge: faster the more worn (Skyjade Edge: the newer)

    @SubscribeEvent
    public static void onBreakSpeed(net.neoforged.neoforge.event.entity.player.PlayerEvent.BreakSpeed event) {
        ItemStack tool = event.getEntity().getMainHandItem();
        float bonus = TraitScan.total(TraitScan.find(tool, Hook.ZANITE));
        if (bonus > 0) {
            event.setNewSpeed(event.getNewSpeed() * (1f + bonus * ModHookEffect.wornFraction(tool)));
        }
        float fresh = TraitScan.total(TraitScan.find(tool, Hook.SKYJADE));
        if (fresh > 0) {
            event.setNewSpeed(event.getNewSpeed() * (1f + fresh * (1f - ModHookEffect.wornFraction(tool))));
        }
    }

    // ------------------------------------------------------------------ Catch of the Day: a fishing catch from kills in water

    @SubscribeEvent
    public static void onCatchDrops(net.neoforged.neoforge.event.entity.living.LivingDropsEvent event) {
        LivingEntity dead = event.getEntity();
        if (dead instanceof Player || !dead.isInWaterOrBubble()) return;
        if (!(event.getSource().getEntity() instanceof ServerPlayer player)) return;
        float chance = TraitScan.total(TraitScan.held(player, Hook.CATCH)) * (float) Config.get(Config.KILL_REWARDS);
        if (chance <= 0 || player.getRandom().nextFloat() >= chance) return;
        ServerLevel level = player.serverLevel();
        net.minecraft.world.level.storage.loot.LootTable table = level.getServer().reloadableRegistries()
                .getLootTable(net.minecraft.world.level.storage.loot.BuiltInLootTables.FISHING);
        net.minecraft.world.level.storage.loot.LootParams params = new net.minecraft.world.level.storage.loot.LootParams.Builder(level)
                .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.ORIGIN, dead.position())
                .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.TOOL, player.getMainHandItem())
                .withLuck(player.getLuck())
                .create(net.minecraft.world.level.storage.loot.parameters.LootContextParamSets.FISHING);
        for (ItemStack stack : table.getRandomItems(params)) {
            event.getDrops().add(new ItemEntity(level, dead.getX(), dead.getY(), dead.getZ(), stack));
        }
    }

    // ------------------------------------------------------------------ Reel In: fishing can land one more

    @SubscribeEvent
    public static void onReelIn(net.neoforged.neoforge.event.entity.player.ItemFishedEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        float chance = TraitScan.total(TraitScan.find(player.getMainHandItem(), Hook.REEL))
                + TraitScan.total(TraitScan.find(player.getOffhandItem(), Hook.REEL));
        chance *= (float) Config.get(Config.KILL_REWARDS);
        if (chance <= 0 || player.getRandom().nextFloat() >= chance) return;
        java.util.List<ItemStack> caught = event.getDrops().stream().filter(s -> !s.isEmpty()).toList();
        if (caught.isEmpty()) return;
        ItemStack extra = caught.get(player.getRandom().nextInt(caught.size())).copyWithCount(1);
        if (!player.getInventory().add(extra)) player.drop(extra, false);
    }

    // ------------------------------------------------------------------ Hive Friend: bees leave you alone

    @SubscribeEvent
    public static void onBeeTarget(net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent event) {
        if (!(event.getEntity() instanceof net.minecraft.world.entity.animal.Bee bee)) return;
        if (!(event.getNewAboutToBeSetTarget() instanceof Player player) || player.level().isClientSide) return;
        if (TraitScan.equipped(player, Hook.HIVE_FRIEND).isEmpty()) return;
        event.setCanceled(true);
        bee.stopBeingAngry();
    }

    // ------------------------------------------------------------------ Hearty: food restores more

    @SubscribeEvent
    public static void onHearty(net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent.Finish event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        net.minecraft.world.food.FoodProperties food = event.getItem().getFoodProperties(player);
        if (food == null || food.nutrition() <= 0) return;
        float bonus = TraitScan.total(TraitScan.equipped(player, Hook.HEARTY));
        if (bonus <= 0) return;
        int extra = Math.max(1, Math.round(food.nutrition() * bonus));
        player.getFoodData().eat(extra, food.saturation() / (2f * food.nutrition()));
    }

    // ------------------------------------------------------------------ Riposte: a shield block sets up a stronger hit

    private static final String RIPOSTE_BONUS = "silentcrossroads_riposte_bonus";
    private static final String RIPOSTE_UNTIL = "silentcrossroads_riposte_until";

    @SubscribeEvent
    public static void onRiposteBlock(net.neoforged.neoforge.event.entity.living.LivingShieldBlockEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !event.getBlocked()) return;
        float bonus = TraitScan.total(TraitScan.equipped(player, Hook.RIPOSTE));
        if (bonus <= 0) return;
        CompoundTag data = player.getPersistentData();
        data.putFloat(RIPOSTE_BONUS, bonus);
        data.putLong(RIPOSTE_UNTIL, player.level().getGameTime() + 60);
    }

    @SubscribeEvent
    public static void onRiposteHit(LivingIncomingDamageEvent event) {
        if (!(event.getSource().getEntity() instanceof ServerPlayer player)) return;
        CompoundTag data = player.getPersistentData();
        if (!data.contains(RIPOSTE_UNTIL)) return;
        long until = data.getLong(RIPOSTE_UNTIL);
        float bonus = data.getFloat(RIPOSTE_BONUS);
        data.remove(RIPOSTE_UNTIL);
        data.remove(RIPOSTE_BONUS);
        if (player.level().getGameTime() > until) return;
        event.setAmount(event.getAmount() * (1f + bonus * (float) Config.get(Config.DAMAGE_BONUS)));
    }

    // ------------------------------------------------------------------ Shell Retreat: Resistance when you drop low

    private static final String SHELL_READY = "silentcrossroads_shell_ready";

    @SubscribeEvent
    public static void onShellRetreat(net.neoforged.neoforge.event.entity.living.LivingDamageEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !player.isAlive()) return;
        if (player.getHealth() > player.getMaxHealth() * 0.3f) return;
        java.util.List<Found> found = TraitScan.equipped(player, Hook.SHELL_RETREAT);
        if (found.isEmpty()) return;
        long now = player.level().getGameTime();
        CompoundTag data = player.getPersistentData();
        if (data.getLong(SHELL_READY) > now) return;
        int seconds = Math.max(1, Math.round(TraitScan.total(found)));
        player.addEffect(new MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE, seconds * 20, 1));
        int cooldown = Math.max(1, found.get(0).effect().interval());
        data.putLong(SHELL_READY, now + cooldown * 20L);
    }

    // ------------------------------------------------------------------ Lucky Catch: fishing can land a treasure

    @SubscribeEvent
    public static void onLuckyCatch(net.neoforged.neoforge.event.entity.player.ItemFishedEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        float chance = TraitScan.total(TraitScan.equipped(player, Hook.LUCKY_CATCH)) * (float) Config.get(Config.KILL_REWARDS);
        if (chance <= 0 || player.getRandom().nextFloat() >= chance) return;
        ServerLevel level = player.serverLevel();
        net.minecraft.world.level.storage.loot.LootTable table = level.getServer().reloadableRegistries()
                .getLootTable(net.minecraft.world.level.storage.loot.BuiltInLootTables.FISHING_TREASURE);
        net.minecraft.world.level.storage.loot.LootParams params = new net.minecraft.world.level.storage.loot.LootParams.Builder(level)
                .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.ORIGIN, event.getHookEntity().position())
                .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.TOOL, player.getMainHandItem())
                .withLuck(player.getLuck())
                .create(net.minecraft.world.level.storage.loot.parameters.LootContextParamSets.FISHING);
        for (ItemStack stack : table.getRandomItems(params)) {
            if (!player.getInventory().add(stack)) player.drop(stack, false);
        }
    }

    // ------------------------------------------------------------------ Wisdom: more experience

    @SubscribeEvent
    public static void onWisdom(net.neoforged.neoforge.event.entity.player.PlayerXpEvent.XpChange event) {
        if (event.getAmount() <= 0 || !(event.getEntity() instanceof ServerPlayer player)) return;
        float bonus = TraitScan.total(TraitScan.equipped(player, Hook.WISDOM)) * (float) Config.get(Config.KILL_REWARDS);
        if (bonus <= 0) return;
        event.setAmount(event.getAmount() + (int) Math.floor(event.getAmount() * bonus + player.getRandom().nextFloat()));
    }

    // ------------------------------------------------------------------ Kindred: your pets nearby regenerate

    @SubscribeEvent
    public static void onKindred(net.neoforged.neoforge.event.tick.PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 100 != 0) return;
        java.util.List<Found> found = TraitScan.equipped(player, Hook.KINDRED);
        if (found.isEmpty()) return;
        int lvl = found.stream().mapToInt(Found::level).max().orElse(1);
        for (net.minecraft.world.entity.TamableAnimal pet : player.level().getEntitiesOfClass(
                net.minecraft.world.entity.TamableAnimal.class, player.getBoundingBox().inflate(16), p -> p.isOwnedBy(player))) {
            pet.addEffect(new MobEffectInstance(net.minecraft.world.effect.MobEffects.REGENERATION, 60 + 40 * lvl, 0));
        }
    }

    // ------------------------------------------------------------------ Heat Sink: fire damage repairs the gear

    @SubscribeEvent
    public static void onHeatSink(LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)
                || !event.getSource().is(net.minecraft.tags.DamageTypeTags.IS_FIRE)) return;
        for (net.minecraft.world.entity.EquipmentSlot slot : net.minecraft.world.entity.EquipmentSlot.values()) {
            ItemStack gear = player.getItemBySlot(slot);
            if (!gear.isDamaged()) continue;
            int repair = Math.round(TraitScan.total(TraitScan.find(gear, Hook.HEAT_SINK)));
            if (repair > 0) gear.setDamageValue(Math.max(0, gear.getDamageValue() - repair));
        }
    }

    // ------------------------------------------------------------------ Meat Grinder: kills can drop one more

    @SubscribeEvent
    public static void onMeatGrinder(net.neoforged.neoforge.event.entity.living.LivingDropsEvent event) {
        LivingEntity dead = event.getEntity();
        if (dead instanceof Player || dead.getType().is(net.neoforged.neoforge.common.Tags.EntityTypes.BOSSES)) return;
        if (!(event.getSource().getEntity() instanceof ServerPlayer player)) return;
        float chance = TraitScan.total(TraitScan.held(player, Hook.MEAT_GRINDER)) * (float) Config.get(Config.KILL_REWARDS);
        if (chance <= 0 || player.getRandom().nextFloat() >= chance) return;
        // one more from the mob's own loot table: copying one of its drops could copy an item it had picked up
        // (a zombie holding your sword, an allay's stack, a donkey's chest), which would duplicate it
        java.util.List<ItemStack> loot = rollLoot(event, player);
        if (loot.isEmpty()) return;
        ItemStack extra = loot.get(player.getRandom().nextInt(loot.size())).copyWithCount(1);
        event.getDrops().add(new ItemEntity(dead.level(), dead.getX(), dead.getY(), dead.getZ(), extra));
    }

    /** The dead mob's own loot table rolled again for its killer, or nothing when it has none. */
    private static java.util.List<ItemStack> rollLoot(net.neoforged.neoforge.event.entity.living.LivingDropsEvent event,
                                                      ServerPlayer player) {
        LivingEntity dead = event.getEntity();
        if (!(dead.level() instanceof ServerLevel level)) return java.util.List.of();
        net.minecraft.world.level.storage.loot.LootTable table = level.getServer().reloadableRegistries()
                .getLootTable(dead.getLootTable());
        net.minecraft.world.level.storage.loot.LootParams params = new net.minecraft.world.level.storage.loot.LootParams.Builder(level)
                .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.THIS_ENTITY, dead)
                .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.ORIGIN, dead.position())
                .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.DAMAGE_SOURCE, event.getSource())
                .withOptionalParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.ATTACKING_ENTITY, event.getSource().getEntity())
                .withOptionalParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.DIRECT_ATTACKING_ENTITY, event.getSource().getDirectEntity())
                .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.LAST_DAMAGE_PLAYER, player)
                .withLuck(player.getLuck())
                .create(net.minecraft.world.level.storage.loot.parameters.LootContextParamSets.ENTITY);
        return table.getRandomItems(params).stream().filter(s -> !s.isEmpty()).toList();
    }

    // ------------------------------------------------------------------ Tail Drop: escape when you drop low

    private static final String TAIL_READY = "silentcrossroads_tail_ready";

    @SubscribeEvent
    public static void onTailDrop(net.neoforged.neoforge.event.entity.living.LivingDamageEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !player.isAlive()) return;
        if (player.getHealth() > player.getMaxHealth() * 0.25f) return;
        java.util.List<Found> found = TraitScan.equipped(player, Hook.TAIL_DROP);
        if (found.isEmpty()) return;
        long now = player.level().getGameTime();
        CompoundTag data = player.getPersistentData();
        if (data.getLong(TAIL_READY) > now) return;
        int ticks = Math.max(1, Math.round(TraitScan.total(found))) * 20;
        player.addEffect(new MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SPEED, ticks, 1));
        player.addEffect(new MobEffectInstance(net.minecraft.world.effect.MobEffects.INVISIBILITY, ticks, 0));
        data.putLong(TAIL_READY, now + Math.max(1, found.get(0).effect().interval()) * 20L);
    }

    // ------------------------------------------------------------------ Echo Mark: arrows make what they hit glow

    @SubscribeEvent
    public static void onEchoMark(LivingIncomingDamageEvent event) {
        if (!(event.getSource().getDirectEntity() instanceof net.minecraft.world.entity.projectile.AbstractArrow arrow)) return;
        if (arrow.level().isClientSide) return;
        int seconds = Math.round(TraitScan.total(TraitScan.find(arrow.getPickupItemStackOrigin(), Hook.ECHO_MARK)));
        if (seconds > 0) {
            event.getEntity().addEffect(new MobEffectInstance(net.minecraft.world.effect.MobEffects.GLOWING, seconds * 20, 0));
        }
    }

    // ------------------------------------------------------------------ Fletching traits: Silent Gear arrows run no
    // trait hit effects of their own, so arrow traits read the arrow's stack here

    @SubscribeEvent
    public static void onArrowTraits(LivingIncomingDamageEvent event) {
        if (!(event.getSource().getDirectEntity() instanceof net.minecraft.world.entity.projectile.AbstractArrow arrow)) return;
        if (arrow.level().isClientSide) return;
        bowTraits(event, arrow);
        ItemStack stack = arrow.getPickupItemStackOrigin();
        if (stack.isEmpty()) return;
        LivingEntity target = event.getEntity();
        for (TraitScan.Found f : TraitScan.find(stack, Hook.ARROW_EFFECT)) {
            int ticks = Math.round(f.value() * 20);
            if (ticks > 0) {
                f.effect().effect().ifPresent(effect ->
                        target.addEffect(new MobEffectInstance(effect, ticks, Math.max(0, (int) f.effect().amount()))));
            }
        }
        float bonus = TraitScan.total(TraitScan.find(stack, Hook.ARROW_DAMAGE));
        if (bonus > 0) {
            event.setAmount(event.getAmount() * (1 + bonus * (float) Config.get(Config.DAMAGE_BONUS)));
        }
    }

    /** Bow traits: arrows remember the bow or crossbow that fired them, so its traits are read off that. */
    private static void bowTraits(LivingIncomingDamageEvent event, net.minecraft.world.entity.projectile.AbstractArrow arrow) {
        ItemStack bow = arrow.getWeaponItem();
        if (bow == null || bow.isEmpty() || !(arrow.getOwner() instanceof Player shooter)) return;
        LivingEntity target = event.getEntity();
        double distance = shooter.distanceTo(target);
        float more = 0f;
        float deadeye = TraitScan.total(TraitScan.find(bow, Hook.DEADEYE));
        if (deadeye > 0) more += deadeye * (float) Math.min(3, Math.floor(distance / 10.0));  // per 10 blocks, up to 30
        float close = TraitScan.total(TraitScan.find(bow, Hook.POINT_BLANK));
        if (close > 0 && distance <= 6) more += close;
        float steady = TraitScan.total(TraitScan.find(bow, Hook.STEADY_AIM));
        if (steady > 0 && shooter.isCrouching()) more += steady;
        if (more > 0) event.setAmount(event.getAmount() * (1 + more * (float) Config.get(Config.DAMAGE_BONUS)));
        float back = TraitScan.total(TraitScan.find(bow, Hook.FLETCHER));
        if (back > 0 && arrow.pickup == net.minecraft.world.entity.projectile.AbstractArrow.Pickup.ALLOWED
                && shooter.getRandom().nextFloat() < back) {
            ItemStack ammo = arrow.getPickupItemStackOrigin().copyWithCount(1);
            if (!ammo.isEmpty()) {
                if (!shooter.getInventory().add(ammo)) shooter.drop(ammo, false);
                // a piercing arrow goes on to hit more: it can come back once, and isn't picked up again later
                arrow.pickup = net.minecraft.world.entity.projectile.AbstractArrow.Pickup.DISALLOWED;
            }
        }
    }

    // ------------------------------------------------------------------ Trophy Hunter: extra boss drops

    @SubscribeEvent
    public static void onBossDrops(net.neoforged.neoforge.event.entity.living.LivingDropsEvent event) {
        LivingEntity dead = event.getEntity();
        if (dead instanceof Player || !dead.getType().is(net.neoforged.neoforge.common.Tags.EntityTypes.BOSSES)) return;
        if (!(event.getSource().getEntity() instanceof ServerPlayer player)) return;
        float chance = TraitScan.total(TraitScan.held(player, Hook.TROPHY_HUNTER));
        if (chance <= 0 || event.getDrops().isEmpty() || player.getRandom().nextFloat() >= chance) return;
        // from the boss's loot table; some bosses drop their trophies from code instead, and only for those is one of
        // its drops copied (a boss doesn't pick up items, so that can't duplicate yours)
        java.util.List<ItemStack> loot = rollLoot(event, player);
        ItemStack extra;
        if (!loot.isEmpty()) {
            extra = loot.get(player.getRandom().nextInt(loot.size())).copyWithCount(1);
        } else {
            java.util.List<ItemEntity> drops = new java.util.ArrayList<>(event.getDrops());
            extra = drops.get(player.getRandom().nextInt(drops.size())).getItem().copyWithCount(1);
        }
        event.getDrops().add(new ItemEntity(dead.level(), dead.getX(), dead.getY(), dead.getZ(), extra));
    }

    @SubscribeEvent
    public static void onBondTooltip(net.neoforged.neoforge.event.entity.player.ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        for (Found f : TraitScan.find(stack, Hook.BONDED)) {
            int steps = ModHookEffect.bondSteps(stack, f.level());
            event.getToolTip().add(Component.translatable("tooltip.silentcrossroads.bond", steps, 5 * Math.max(1, f.level()),
                    Math.round(steps * ModHookEffect.BOND_STEP * 100)).withStyle(net.minecraft.ChatFormatting.LIGHT_PURPLE));
            break;
        }
    }

    // ------------------------------------------------------------------ Soulbound: kept on death

    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.LOW)
    public static void onPlayerDrops(net.neoforged.neoforge.event.entity.living.LivingDropsEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        net.minecraft.nbt.ListTag kept = new net.minecraft.nbt.ListTag();
        Iterator<ItemEntity> it = event.getDrops().iterator();
        while (it.hasNext()) {
            ItemStack stack = it.next().getItem();
            if (!TraitScan.find(stack, Hook.SOULBOUND).isEmpty()) {
                kept.add(stack.save(player.registryAccess()));
                it.remove();
            }
        }
        if (!kept.isEmpty()) player.getPersistentData().put(SOULBOUND, kept);
    }

    @SubscribeEvent
    public static void onRespawnClone(net.neoforged.neoforge.event.entity.player.PlayerEvent.Clone event) {
        if (!event.isWasDeath()) return;
        CompoundTag old = event.getOriginal().getPersistentData();
        if (!old.contains(SOULBOUND)) return;
        Player player = event.getEntity();
        net.minecraft.nbt.ListTag kept = old.getList(SOULBOUND, net.minecraft.nbt.Tag.TAG_COMPOUND);
        for (int i = 0; i < kept.size(); i++) {
            ItemStack.parse(player.registryAccess(), kept.getCompound(i)).ifPresent(stack -> {
                if (!player.getInventory().add(stack)) player.drop(stack, false);
            });
        }
        old.remove(SOULBOUND);
    }

    // ------------------------------------------------------------------ damage dealt by Occultism familiars

    @SubscribeEvent
    public static void onDamage(LivingIncomingDamageEvent event) {
        Entity attacker = event.getSource().getEntity();
        if (attacker == null || attacker instanceof Player || attacker.level().isClientSide) return;
        // pets: Beastmaster makes your tamed animals hit harder and take less
        if (attacker instanceof net.minecraft.world.entity.TamableAnimal pet && pet.getOwner() instanceof Player petOwner) {
            float beast = TraitScan.total(TraitScan.equipped(petOwner, Hook.BEASTMASTER));
            if (beast > 0) event.setAmount(event.getAmount() * (1f + beast * ModHookEffect.damageBonus()));
        }
        Player owner = ModApis.Occultism.owner(attacker);
        if (owner == null) return;
        float bonus = TraitScan.total(TraitScan.equipped(owner, Hook.FAMILIAR_BOOST));
        if (bonus > 0) event.setAmount(event.getAmount() * (1f + bonus * ModHookEffect.damageBonus()));
    }

    @SubscribeEvent
    public static void onPetHurt(LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof net.minecraft.world.entity.TamableAnimal pet)
                || !(pet.getOwner() instanceof Player owner) || pet.level().isClientSide) return;
        float beast = TraitScan.total(TraitScan.equipped(owner, Hook.BEASTMASTER));
        if (beast > 0) {
            event.setAmount(event.getAmount() * (1f - Math.min(0.6f, beast * (float) Config.get(Config.DAMAGE_REDUCTION))));
        }
    }

    // ------------------------------------------------------------------ Grievous Wounds: no healing

    @SubscribeEvent
    public static void onHeal(net.neoforged.neoforge.event.entity.living.LivingHealEvent event) {
        CompoundTag data = event.getEntity().getPersistentData();
        if (data.contains(ModHookEffect.GRIEVOUS_KEY)
                && event.getEntity().level().getGameTime() < data.getLong(ModHookEffect.GRIEVOUS_KEY)) {
            event.setCanceled(true);
        }
    }

    // ------------------------------------------------------------------ block drops

    @SubscribeEvent
    public static void onBlockDrops(BlockDropsEvent event) {
        if (!(event.getBreaker() instanceof ServerPlayer player)) return;
        ItemStack tool = event.getTool();
        ServerLevel level = event.getLevel();
        BlockState state = event.getState();
        BlockPos pos = event.getPos();

        for (Found f : TraitScan.find(tool, Hook.ESSENCE_HARVEST)) {
            int tier = ModApis.MysticalAgriculture.cropTier(state.getBlock());
            if (tier <= 0 || tier > Math.round(f.effect().amount())) continue;
            if (!(state.getBlock() instanceof CropBlock crop) || !crop.isMaxAge(state)) continue;
            if (level.random.nextFloat() >= f.value() * Config.get(Config.KILL_REWARDS)) continue;
            ItemStack essence = ModApis.MysticalAgriculture.cropEssence(state.getBlock());
            if (!essence.isEmpty()) {
                event.getDrops().add(new ItemEntity(level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, essence));
            }
        }

        if (state.getBlock() instanceof CropBlock grown && grown.isMaxAge(state) && !event.getDrops().isEmpty()) {
            float bountiful = TraitScan.total(TraitScan.find(tool, Hook.BOUNTIFUL));
            if (bountiful > 0 && level.getRandom().nextFloat() < bountiful) {
                ItemEntity pick = event.getDrops().get(level.getRandom().nextInt(event.getDrops().size()));
                event.getDrops().add(new ItemEntity(level, pick.getX(), pick.getY(), pick.getZ(), pick.getItem().copy()));
            }
        }

        if (!TraitScan.find(tool, Hook.REPLANT).isEmpty() && state.getBlock() instanceof CropBlock crop
                && crop.isMaxAge(state)) {
            ItemStack seed = state.getBlock().getCloneItemStack(level, pos, state);
            for (ItemEntity drop : event.getDrops()) {
                if (!seed.isEmpty() && drop.getItem().is(seed.getItem())) {
                    drop.getItem().shrink(1);
                    if (level.getBlockState(pos).isAir()) level.setBlock(pos, crop.getStateForAge(0), 3);
                    break;
                }
            }
            event.getDrops().removeIf(drop -> drop.getItem().isEmpty());
        }

        if (Config.get(Config.LINKED_STORAGE) && !TraitScan.find(tool, Hook.LINKED_STORAGE).isEmpty()) {
            GlobalPos link = tool.get(ModComponents.STORAGE_LINK.get());
            int range = Config.get(Config.LINK_RANGE);
            if (link != null && link.dimension() == level.dimension() && level.isLoaded(link.pos())
                    && (range <= 0 || link.pos().distSqr(pos) <= (double) range * range)) {
                IItemHandler handler = level.getCapability(Capabilities.ItemHandler.BLOCK, link.pos(), null);
                if (handler != null) insertDrops(event.getDrops(), handler);
            }
        }

        if (Config.get(Config.DROPS_TO_INVENTORY) && !TraitScan.find(tool, Hook.DROPS_TO_INVENTORY).isEmpty()) {
            Iterator<ItemEntity> it = event.getDrops().iterator();
            while (it.hasNext()) {
                ItemEntity drop = it.next();
                ItemStack stack = drop.getItem().copy();
                player.getInventory().add(stack);
                if (stack.isEmpty()) it.remove();
                else drop.setItem(stack);
            }
        }
    }

    private static void insertDrops(List<ItemEntity> drops, IItemHandler handler) {
        Iterator<ItemEntity> it = drops.iterator();
        while (it.hasNext()) {
            ItemEntity drop = it.next();
            ItemStack rest = ItemHandlerHelper.insertItemStacked(handler, drop.getItem().copy(), false);
            if (rest.isEmpty()) it.remove();
            else drop.setItem(rest);
        }
    }

    // ------------------------------------------------------------------ mining

    @SubscribeEvent
    public static void onBreak(BlockEvent.BreakEvent event) {
        if (!(event.getPlayer() instanceof ServerPlayer player) || AREA_MINING.get()) return;
        ItemStack tool = player.getMainHandItem();

        for (Found f : TraitScan.find(tool, Hook.MINE_STREAK)) {
            if (f.effect().effect().isEmpty()) continue;
            CompoundTag data = player.getPersistentData();
            long now = player.level().getGameTime();
            int count = now - data.getLong(STREAK_TIME) <= 60 ? data.getInt(STREAK_COUNT) + 1 : 1;
            data.putLong(STREAK_TIME, now);
            if (count >= Math.max(2, Math.round(f.effect().amount()))) {
                player.addEffect(new MobEffectInstance(f.effect().effect().get(),
                        Math.max(20, f.effect().interval() * 20), f.level() - 1));
                count = 0;
            }
            data.putInt(STREAK_COUNT, count);
        }

        if (!Config.get(Config.AREA_MINING)) return;
        List<Found> area = TraitScan.find(tool, Hook.AREA_MINE);
        if (area.isEmpty()) return;
        int radius = Math.min(tool.getOrDefault(ModComponents.MINE_RADIUS.get(), 0), maxRadius(area));
        if (radius <= 0) return;
        HitResult hit = player.pick(player.blockInteractionRange(), 1f, false);
        Direction face = hit instanceof BlockHitResult b ? b.getDirection() : Direction.UP;
        BlockPos center = event.getPos();
        ServerLevel level = player.serverLevel();
        AREA_MINING.set(true);
        try {
            for (int a = -radius; a <= radius; a++) {
                for (int b = -radius; b <= radius; b++) {
                    if (a == 0 && b == 0) continue;
                    BlockPos p = switch (face.getAxis()) {
                        case X -> center.offset(0, a, b);
                        case Y -> center.offset(a, 0, b);
                        case Z -> center.offset(a, b, 0);
                    };
                    BlockState s = level.getBlockState(p);
                    if (s.isAir() || s.getDestroySpeed(level, p) < 0 || !tool.isCorrectToolForDrops(s)) continue;
                    if (tool.isEmpty()) return;
                    player.gameMode.destroyBlock(p);
                }
            }
        } finally {
            AREA_MINING.set(false);
        }
    }

    private static int maxRadius(List<Found> area) {
        int max = 0;
        for (Found f : area) max = Math.max(max, Math.round(f.effect().value()));
        return Math.min(max, Config.get(Config.MAX_AREA_RADIUS));
    }

    // ------------------------------------------------------------------ right-click in the air

    @SubscribeEvent
    public static void onRightClickItem(PlayerInteractEvent.RightClickItem event) {
        Player player = event.getEntity();
        ItemStack stack = event.getItemStack();
        Level level = player.level();

        List<Found> area = TraitScan.find(stack, Hook.AREA_MINE);
        if (player.isShiftKeyDown() && !area.isEmpty()) {
            if (!Config.get(Config.AREA_MINING) || maxRadius(area) <= 0) return;
            if (!level.isClientSide) {
                int max = maxRadius(area);
                int radius = (stack.getOrDefault(ModComponents.MINE_RADIUS.get(), 0) + 1) % (max + 1);
                stack.set(ModComponents.MINE_RADIUS.get(), radius);
                int size = radius * 2 + 1;
                player.displayClientMessage(Component.translatable("message.silentcrossroads.area_mine", size, size), true);
            }
            event.setCanceled(true);
            event.setCancellationResult(InteractionResult.SUCCESS);
            return;
        }

        List<Found> recall = TraitScan.find(stack, Hook.RECALL);
        if (!recall.isEmpty() && player.isShiftKeyDown() && Config.get(Config.RECALL)
                && !player.getCooldowns().isOnCooldown(stack.getItem())) {
            if (player instanceof ServerPlayer server) {
                ServerLevel home = server.server.getLevel(server.getRespawnDimension());
                BlockPos spot = server.getRespawnPosition();
                if (home == null || spot == null) {
                    home = server.server.overworld();
                    spot = home.getSharedSpawnPos();
                }
                server.teleportTo(home, spot.getX() + 0.5, spot.getY() + 1, spot.getZ() + 0.5, server.getYRot(), server.getXRot());
                server.fallDistance = 0f;
                home.playSound(null, spot, SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 1f, 1f);
                int base = recall.stream().mapToInt(f -> f.effect().interval()).max().orElse(300);
                int lvl = recall.stream().mapToInt(Found::level).max().orElse(1);
                player.getCooldowns().addCooldown(stack.getItem(),
                        (int) Math.max(100, base * 20 / lvl * Config.get(Config.TELEPORT_COOLDOWN)));
            }
            event.setCanceled(true);
            event.setCancellationResult(InteractionResult.SUCCESS);
            return;
        }

        List<Found> travel = TraitScan.find(stack, Hook.TRAVEL_LINK);
        if (travel.isEmpty() || !Config.get(Config.TRAVEL_LINK) || player.getCooldowns().isOnCooldown(stack.getItem())) {
            return;
        }
        float range = TraitScan.total(travel);
        HitResult hit = player.pick(range, 1f, false);
        if (!(hit instanceof BlockHitResult blockHit) || hit.getType() != HitResult.Type.BLOCK) return;
        BlockPos anchor = blockHit.getBlockPos();
        if (!ModApis.EnderIO.isTravelAnchor(level.getBlockState(anchor).getBlock())) return;
        BlockPos feet = anchor.above();
        if (!level.getBlockState(feet).getCollisionShape(level, feet).isEmpty()
                || !level.getBlockState(feet.above()).getCollisionShape(level, feet.above()).isEmpty()) {
            return;
        }
        if (player instanceof ServerPlayer server) {
            server.teleportTo(feet.getX() + 0.5, feet.getY(), feet.getZ() + 0.5);
            server.fallDistance = 0f;
            level.playSound(null, feet, SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 1f, 1f);
            int cooldown = travel.stream().mapToInt(f -> f.effect().interval()).max().orElse(1);
            player.getCooldowns().addCooldown(stack.getItem(),
                    (int) Math.max(10, cooldown * 20 * Config.get(Config.TELEPORT_COOLDOWN)));
        }
        event.setCanceled(true);
        event.setCancellationResult(InteractionResult.SUCCESS);
    }

    // ------------------------------------------------------------------ sneak-jump blink

    @SubscribeEvent
    public static void onJump(LivingEvent.LivingJumpEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !player.isShiftKeyDown()) return;
        if (!Config.get(Config.BLINK)) return;
        List<Found> blink = TraitScan.equipped(player, Hook.BLINK);
        if (blink.isEmpty()) return;
        CompoundTag data = player.getPersistentData();
        long now = player.level().getGameTime();
        int cooldown = blink.stream().mapToInt(f -> f.effect().interval()).max().orElse(5);
        long wait = (long) (cooldown * 20L * Config.get(Config.TELEPORT_COOLDOWN));
        if (data.contains(BLINK_TIME) && now - data.getLong(BLINK_TIME) < wait) return;

        float distance = Math.min(16f, TraitScan.total(blink));
        Vec3 look = player.getLookAngle();
        Vec3 dir = new Vec3(look.x, 0, look.z);
        if (dir.lengthSqr() < 1.0E-4) return;
        dir = dir.normalize();
        Vec3 start = player.position();
        for (float d = distance; d >= 1f; d -= 0.5f) {
            Vec3 dest = start.add(dir.scale(d));
            AABB box = player.getBoundingBox().move(dest.subtract(start));
            if (player.level().noCollision(player, box)) {
                player.teleportTo(dest.x, dest.y, dest.z);
                player.fallDistance = 0f;
                player.level().playSound(null, player.blockPosition(), SoundEvents.ENDERMAN_TELEPORT,
                        SoundSource.PLAYERS, 0.6f, 1.4f);
                data.putLong(BLINK_TIME, now);
                return;
            }
        }
    }
}
