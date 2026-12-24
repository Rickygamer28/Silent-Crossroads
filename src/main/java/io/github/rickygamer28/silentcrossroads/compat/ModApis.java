package io.github.rickygamer28.silentcrossroads.compat;

import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.neoforged.fml.LogicalSide;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.capabilities.EntityCapability;
import net.neoforged.neoforge.capabilities.ItemCapability;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.math.BigInteger;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.Arrays;

/**
 * Calls into other mods by reflection, so Silent Crossroads needs none of them to build or run. Every method checks
 * that its mod is loaded and returns a neutral value (0, false, empty) if it isn't or if the call fails; a failing
 * call is logged once.
 */
public final class ModApis {
    private static final Map<String, Method> METHODS = new ConcurrentHashMap<>();
    private static final Set<String> FAILED = ConcurrentHashMap.newKeySet();

    private ModApis() {}

    private static boolean loaded(String modId) {
        return ModList.get().isLoaded(modId);
    }

    private static Class<?> cls(String name) throws ClassNotFoundException {
        return Class.forName(name, true, ModApis.class.getClassLoader());
    }

    private static Method method(String cls, String name, Class<?>... params) throws ReflectiveOperationException {
        String key = cls + "#" + name + Arrays.toString(params);
        Method m = METHODS.get(key);
        if (m == null) {
            m = findMethod(cls(cls), name, params);
            m.setAccessible(true);
            METHODS.put(key, m);
        }
        return m;
    }

    private static Method findMethod(Class<?> c, String name, Class<?>... params) throws NoSuchMethodException {
        try {
            return c.getMethod(name, params);
        } catch (NoSuchMethodException e) {
            return c.getDeclaredMethod(name, params);
        }
    }

    /** Calls an instance method found by name on the object's own class (for interface default methods too). */
    private static Object call(Object target, String name, Class<?>[] types, Object... args)
            throws ReflectiveOperationException {
        Method m = findMethod(target.getClass(), name, types);
        m.setAccessible(true);
        return m.invoke(target, args);
    }

    private static Object field(String cls, String name) throws ReflectiveOperationException {
        Field f = cls(cls).getField(name);
        return f.get(null);
    }

    private static void fail(String what, Throwable t) {
        if (FAILED.add(what)) SilentCrossroads.LOGGER.warn("Silent Crossroads could not use {}: {}", what, t.toString());
    }

    private static Optional<Item> item(String id) {
        ResourceLocation rl = ResourceLocation.tryParse(id);
        if (rl == null || !BuiltInRegistries.ITEM.containsKey(rl)) return Optional.empty();
        return Optional.of(BuiltInRegistries.ITEM.get(rl));
    }

    public static String namespace(EntityType<?> type) {
        return BuiltInRegistries.ENTITY_TYPE.getKey(type).getNamespace();
    }

    public static String blockId(Block block) {
        return BuiltInRegistries.BLOCK.getKey(block).toString();
    }

    // ================================================================== Thaumaturge: vis aura

    public static final class Thaumaturge {
        private static final String AURA = "com.leclowndu93150.thaumaturge.api.aura.AuraHelper";

        /** Takes up to amount vis from the aura at pos; returns how much it took. */
        public static float drainVis(Level level, BlockPos pos, float amount) {
            if (!loaded("thaumaturge") || amount <= 0) return 0f;
            try {
                return (float) method(AURA, "drainVis", Level.class, BlockPos.class, float.class, boolean.class)
                        .invoke(null, level, pos, amount, false);
            } catch (Throwable t) {
                fail("Thaumaturge aura", t);
                return 0f;
            }
        }

        public static void addFlux(Level level, BlockPos pos, float amount) {
            if (!loaded("thaumaturge") || amount <= 0) return;
            try {
                method(AURA, "addFlux", Level.class, BlockPos.class, float.class).invoke(null, level, pos, amount);
            } catch (Throwable t) {
                fail("Thaumaturge flux", t);
            }
        }
    }

    // ================================================================== Nature's Aura

    public static final class NaturesAura {
        private static final String CHUNK = "de.ellpeck.naturesaura.api.aura.chunk.IAuraChunk";

        /**
         * Takes amount aura from the richest spot within 15 blocks of pos, only out of a surplus (Nature's Aura lets aura
         * go below its normal level, which harms the area, so a spot without that much to spare gives nothing); returns
         * how much it took.
         */
        public static int drainAura(Level level, BlockPos pos, int amount) {
            if (!loaded("naturesaura") || amount <= 0) return 0;
            try {
                BlockPos spot = (BlockPos) method(CHUNK, "getHighestSpot", Level.class, BlockPos.class, int.class,
                        BlockPos.class).invoke(null, level, pos, 15, pos);
                Object chunk = method(CHUNK, "getAuraChunk", Level.class, BlockPos.class).invoke(null, level, spot);
                if (chunk == null) return 0;
                int spare = (int) method(CHUNK, "getDrainSpot", BlockPos.class).invoke(chunk, spot);
                if (spare < amount) return 0;
                return (int) method(CHUNK, "drainAura", BlockPos.class, int.class, boolean.class, boolean.class)
                        .invoke(chunk, spot, amount, true, false);
            } catch (Throwable t) {
                fail("Nature's Aura aura", t);
                return 0;
            }
        }
    }

    // ================================================================== Forbidden Arcanus: Aureal

    public static final class ForbiddenArcanus {
        private static final String PROVIDER = "com.stal111.forbidden_arcanus.common.essence.EssenceProvider";
        private static final String TYPE = "com.stal111.forbidden_arcanus.common.block.entity.forge.essence.EssenceType";

        @SuppressWarnings("unchecked")
        private static Object provider(Player player) throws ReflectiveOperationException {
            EntityCapability<Object, Void> cap = (EntityCapability<Object, Void>) field(PROVIDER, "ENTITY_ESSENCE");
            return player.getCapability(cap);
        }

        @SuppressWarnings({"unchecked", "rawtypes"})
        private static Object aureal() throws ReflectiveOperationException {
            return Enum.valueOf((Class<Enum>) cls(TYPE), "AUREAL");
        }

        public static int getAureal(Player player) {
            if (!loaded("forbidden_arcanus")) return 0;
            try {
                Object p = provider(player);
                if (p == null) return 0;
                return (int) method(PROVIDER, "getAmount", cls(TYPE)).invoke(p, aureal());
            } catch (Throwable t) {
                fail("Forbidden Arcanus Aureal", t);
                return 0;
            }
        }

        /** Adds Aureal up to the player's limit; returns how much it added. */
        public static int addAureal(Player player, int amount) {
            if (!loaded("forbidden_arcanus") || amount <= 0) return 0;
            try {
                Object p = provider(player);
                if (p == null) return 0;
                Object type = aureal();
                int now = (int) method(PROVIDER, "getAmount", cls(TYPE)).invoke(p, type);
                int limit = (int) method(PROVIDER, "getLimit", cls(TYPE)).invoke(p, type);
                int next = Math.min(limit, now + amount);
                if (next != now) method(PROVIDER, "setAmount", cls(TYPE), int.class).invoke(p, type, next);
                return next - now;
            } catch (Throwable t) {
                fail("Forbidden Arcanus Aureal", t);
                return 0;
            }
        }

        public static boolean spendAureal(Player player, int amount) {
            if (!loaded("forbidden_arcanus")) return false;
            if (amount <= 0) return true;
            try {
                Object p = provider(player);
                if (p == null) return false;
                Object type = aureal();
                int now = (int) method(PROVIDER, "getAmount", cls(TYPE)).invoke(p, type);
                if (now < amount) return false;
                method(PROVIDER, "setAmount", cls(TYPE), int.class).invoke(p, type, now - amount);
                return true;
            } catch (Throwable t) {
                fail("Forbidden Arcanus Aureal", t);
                return false;
            }
        }
    }

    // ================================================================== ProjectE: EMC

    public static final class ProjectE {
        private static final String CAPS = "moze_intel.projecte.api.capabilities.PECapabilities";
        private static final String KNOWLEDGE = "moze_intel.projecte.api.capabilities.IKnowledgeProvider";
        private static final String HOLDER = "moze_intel.projecte.api.capabilities.item.IItemEmcHolder";
        private static final String ACTION = "moze_intel.projecte.api.capabilities.block_entity.IEmcStorage$EmcAction";

        @SuppressWarnings("unchecked")
        public static void addEmc(ServerPlayer player, long amount) {
            if (!loaded("projecte") || amount <= 0) return;
            try {
                EntityCapability<Object, Void> cap = (EntityCapability<Object, Void>) field(CAPS, "KNOWLEDGE_CAPABILITY");
                Object knowledge = player.getCapability(cap);
                if (knowledge == null) return;
                BigInteger emc = (BigInteger) method(KNOWLEDGE, "getEmc").invoke(knowledge);
                method(KNOWLEDGE, "setEmc", BigInteger.class).invoke(knowledge, emc.add(BigInteger.valueOf(amount)));
                method(KNOWLEDGE, "syncEmc", ServerPlayer.class).invoke(knowledge, player);
            } catch (Throwable t) {
                fail("ProjectE EMC", t);
            }
        }

        /** Takes EMC from Klein Stars (or any EMC-holding item) in the inventory; returns how much it took. */
        @SuppressWarnings({"unchecked", "rawtypes"})
        public static long drainKleinStars(Player player, long amount) {
            if (!loaded("projecte") || amount <= 0) return 0;
            try {
                ItemCapability<Object, Void> cap = (ItemCapability<Object, Void>) field(CAPS, "EMC_HOLDER_ITEM_CAPABILITY");
                Object execute = Enum.valueOf((Class<Enum>) cls(ACTION), "EXECUTE");
                Method extract = method(HOLDER, "extractEmc", ItemStack.class, long.class, cls(ACTION));
                long taken = 0;
                for (ItemStack stack : player.getInventory().items) {
                    if (stack.isEmpty()) continue;
                    Object holder = stack.getCapability(cap);
                    if (holder == null) continue;
                    taken += (long) extract.invoke(holder, stack, amount - taken, execute);
                    if (taken >= amount) break;
                }
                return taken;
            } catch (Throwable t) {
                fail("ProjectE Klein Stars", t);
                return 0;
            }
        }
    }

    // ================================================================== Ender IO: soul vials

    public static final class EnderIO {
        private static final String SOUL = "com.enderio.enderio.api.soul.Soul";
        private static final String VIAL = "com.enderio.enderio.content.tools.vials.SoulVialItem";
        private static final String CAPTURE = "com.enderio.enderio.foundation.util.EntityCaptureUtils";

        /** Swaps one empty Soul Vial in the inventory for one holding this mob's soul. */
        public static boolean fillSoulVial(Player player, LivingEntity killed) {
            if (!loaded("enderio")) return false;
            Optional<Item> vial = item("enderio:soul_vial");
            if (vial.isEmpty()) return false;
            try {
                Object status = method(CAPTURE, "getCapturableStatus", EntityType.class).invoke(null, killed.getType());
                if (!"CAPTURABLE".equals(((Enum<?>) status).name())) return false;
                var inv = player.getInventory();
                for (int slot = 0; slot < inv.items.size(); slot++) {
                    ItemStack stack = inv.items.get(slot);
                    if (!stack.is(vial.get()) || stack.getItem().isFoil(stack)) continue;
                    Object soul = method(SOUL, "of", EntityType.class).invoke(null, killed.getType());
                    ItemStack filled = (ItemStack) method(VIAL, "forSoul", cls(SOUL)).invoke(null, soul);
                    stack.shrink(1);
                    if (!player.addItem(filled)) player.drop(filled, false);
                    return true;
                }
            } catch (Throwable t) {
                fail("Ender IO soul vials", t);
            }
            return false;
        }

        public static boolean isTravelAnchor(Block block) {
            String id = blockId(block);
            return id.equals("enderio:travel_anchor") || id.equals("enderio:painted_travel_anchor");
        }
    }

    // ================================================================== Mystical Agriculture: soul jars and crops

    public static final class MysticalAgriculture {
        private static final String API = "com.blakebr0.mysticalagriculture.api.MysticalAgricultureAPI";
        private static final String SOUL_TYPE = "com.blakebr0.mysticalagriculture.api.soul.MobSoulType";
        private static final String SOUL_UTILS = "com.blakebr0.mysticalagriculture.api.util.MobSoulUtils";

        /** Adds souls of the killed mob's type to Soul Jars in the inventory. */
        public static void addSouls(Player player, LivingEntity killed, double souls) {
            if (!loaded("mysticalagriculture") || souls <= 0) return;
            Optional<Item> jar = item("mysticalagriculture:soul_jar");
            if (jar.isEmpty()) return;
            try {
                Object registry = method(API, "getMobSoulTypeRegistry").invoke(null);
                Object type = call(registry, "getMobSoulTypeByEntity", new Class<?>[]{LivingEntity.class}, killed);
                if (type == null || !(boolean) method(SOUL_TYPE, "isEnabled").invoke(type)) return;
                Method canAdd = method(SOUL_UTILS, "canAddTypeToJar", ItemStack.class, cls(SOUL_TYPE));
                Method add = method(SOUL_UTILS, "addSoulsToJar", ItemStack.class, cls(SOUL_TYPE), double.class);
                double remaining = souls;
                for (ItemStack stack : player.getInventory().items) {
                    if (!stack.is(jar.get()) || !(boolean) canAdd.invoke(null, stack, type)) continue;
                    remaining = (double) add.invoke(null, stack, type, remaining);
                    if (remaining <= 0) break;
                }
            } catch (Throwable t) {
                fail("Mystical Agriculture soul jars", t);
            }
        }

        /** The tier (1 inferium .. 6 insanium) of a Mystical Agriculture crop block, or 0. */
        public static int cropTier(Block block) {
            if (!loaded("mysticalagriculture") || !blockId(block).contains("_crop")) return 0;
            try {
                Object crop = call(block, "getCrop", new Class<?>[0]);
                if (crop == null) return 0;
                Object tier = call(crop, "getTier", new Class<?>[0]);
                return (int) call(tier, "getValue", new Class<?>[0]);
            } catch (NoSuchMethodException e) {
                return 0;
            } catch (Throwable t) {
                fail("Mystical Agriculture crops", t);
                return 0;
            }
        }

        public static ItemStack cropEssence(Block block) {
            try {
                Object crop = call(block, "getCrop", new Class<?>[0]);
                Item essence = (Item) call(crop, "getEssenceItem", new Class<?>[0]);
                return essence == null ? ItemStack.EMPTY : new ItemStack(essence);
            } catch (Throwable t) {
                fail("Mystical Agriculture crops", t);
                return ItemStack.EMPTY;
            }
        }
    }

    // ================================================================== Astral Sorcery: attuned constellation

    public static final class AstralSorcery {
        private static final String RESEARCH = "hellfirepvp.astralsorcery.common.research.ResearchManager";
        private static final Map<String, Holder<MobEffect>> EFFECTS = Map.of(
                "aevitas", MobEffects.REGENERATION, "armara", MobEffects.DAMAGE_RESISTANCE,
                "discidia", MobEffects.DAMAGE_BOOST, "evorsio", MobEffects.DIG_SPEED, "vicio", MobEffects.MOVEMENT_SPEED);

        @SuppressWarnings("unchecked")
        public static Optional<Holder<MobEffect>> attunedEffect(Player player) {
            if (!loaded("astralsorcery")) return Optional.empty();
            try {
                Object progress = method(RESEARCH, "getProgress", Player.class, LogicalSide.class)
                        .invoke(null, player, LogicalSide.SERVER);
                if (progress == null) return Optional.empty();
                Optional<Object> constellation = (Optional<Object>) call(progress, "getAttunedConstellation", new Class<?>[0]);
                if (constellation.isEmpty()) return Optional.empty();
                Optional<Holder<?>> holder = (Optional<Holder<?>>) call(constellation.get(), "getHolder", new Class<?>[0]);
                if (holder.isEmpty()) return Optional.empty();
                Optional<? extends ResourceKey<?>> key = holder.get().unwrapKey();
                if (key.isEmpty()) return Optional.empty();
                return Optional.ofNullable(EFFECTS.get(key.get().location().getPath()));
            } catch (Throwable t) {
                fail("Astral Sorcery attunement", t);
                return Optional.empty();
            }
        }
    }

    // ================================================================== Occultism: familiars and spirits

    public static final class Occultism {
        /** The player who owns an Occultism familiar or summoned spirit, or null. */
        public static Player owner(net.minecraft.world.entity.Entity entity) {
            if (!"occultism".equals(namespace(entity.getType()))) return null;
            if (entity instanceof net.minecraft.world.entity.OwnableEntity ownable
                    && ownable.getOwner() instanceof Player p) {
                return p;
            }
            try {
                Object owner = call(entity, "getFamiliarOwner", new Class<?>[0]);
                return owner instanceof Player p ? p : null;
            } catch (NoSuchMethodException e) {
                return null;
            } catch (Throwable t) {
                fail("Occultism familiars", t);
                return null;
            }
        }
    }

    // ================================================================== Botania: Mana Mend

    public static final class Botania {
        /** Botania Revived moved Botania's API package; the official mod keeps vazkii's. */
        private static final String[] HANDLERS = {"velrondevs.botania.api.mana.ManaItemHandler",
                "vazkii.botania.api.mana.ManaItemHandler"};

        /** Takes mana from the player's mana tablets, rings and other mana items, as Botania's tools do. */
        public static boolean requestMana(ItemStack gear, Player player, int mana) {
            if (!loaded("botania") || mana <= 0) return false;
            for (String handler : HANDLERS) {
                try {
                    Object instance = method(handler, "instance").invoke(null);
                    return (boolean) method(handler, "requestManaExactForTool", ItemStack.class, Player.class,
                            int.class, boolean.class).invoke(instance, gear, player, mana, true);
                } catch (ClassNotFoundException e) {
                    // try the other package
                } catch (Throwable t) {
                    fail("Botania mana", t);
                    return false;
                }
            }
            return false;
        }
    }

    // ================================================================== Ars Nouveau: Spellbound

    public static final class ArsNouveau {
        private static final String REGISTRY = "com.hollingsworth.arsnouveau.api.registry.SpellCasterRegistry";
        private static final String SPELL = "com.hollingsworth.arsnouveau.api.spell.Spell";
        private static final String CONTEXT = "com.hollingsworth.arsnouveau.api.spell.SpellContext";
        private static final String RESOLVER = "com.hollingsworth.arsnouveau.api.spell.SpellResolver";

        /** Casts the spell in the player's offhand caster (spell book, parchment...) at the target. */
        public static boolean castOffhandSpell(Player player, LivingEntity target) {
            if (!loaded("ars_nouveau")) return false;
            ItemStack caster = player.getOffhandItem();
            if (caster.isEmpty()) return false;
            try {
                if (!(boolean) method(REGISTRY, "hasCaster", ItemStack.class).invoke(null, caster)) return false;
                Object abstractCaster = method(REGISTRY, "from", ItemStack.class).invoke(null, caster);
                Object spell = call(abstractCaster, "getSpell", new Class<?>[0]);
                if (spell == null || !(boolean) method(SPELL, "isValid").invoke(spell)) return false;
                Object context = method(CONTEXT, "fromEntity", cls(SPELL), LivingEntity.class, ItemStack.class)
                        .invoke(null, spell, player, caster);
                Object resolver = cls(RESOLVER).getConstructor(cls(CONTEXT)).newInstance(context);
                if (!(boolean) method(RESOLVER, "canCast", LivingEntity.class).invoke(resolver, player)) return false;
                return (boolean) method(RESOLVER, "onCastOnEntity", ItemStack.class, net.minecraft.world.entity.Entity.class,
                        net.minecraft.world.InteractionHand.class)
                        .invoke(resolver, caster, target, net.minecraft.world.InteractionHand.OFF_HAND);
            } catch (Throwable t) {
                fail("Ars Nouveau spells", t);
                return false;
            }
        }
    }

    // ================================================================== Mekanism: radiation shielding

    public static final class Mekanism {
        private static final String CAPS = "mekanism.common.capabilities.Capabilities";
        private static final String SHIELDING = "mekanism.api.radiation.capability.IRadiationShielding";
        private static final java.util.Map<net.minecraft.world.entity.EquipmentSlot, Double> SHARE = java.util.Map.of(
                net.minecraft.world.entity.EquipmentSlot.HEAD, 0.25, net.minecraft.world.entity.EquipmentSlot.CHEST, 0.4,
                net.minecraft.world.entity.EquipmentSlot.LEGS, 0.2, net.minecraft.world.entity.EquipmentSlot.FEET, 0.15);

        /** Gear armor with the Radiation Shield trait counts as hazmat gear for Mekanism's radiation. */
        @SuppressWarnings({"unchecked", "rawtypes"})
        public static void registerShielding(net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent event,
                                             java.util.List<Item> armor) {
            if (!loaded("mekanism") || armor.isEmpty()) return;
            try {
                ItemCapability cap = (ItemCapability) field(CAPS, "RADIATION_SHIELDING");
                Class<?> iface = cls(SHIELDING);
                event.registerItem(cap, (stack, ctx) -> {
                    ItemStack s = (ItemStack) stack;
                    float value = io.github.rickygamer28.silentcrossroads.trait.TraitScan.total(
                            io.github.rickygamer28.silentcrossroads.trait.TraitScan.find(s,
                                    io.github.rickygamer28.silentcrossroads.trait.ModHookEffect.Hook.RADIATION_SHIELD));
                    if (value <= 0 || !(s.getItem() instanceof net.minecraft.world.item.ArmorItem item)) return null;
                    double shielding = Math.min(1.0, value) * SHARE.getOrDefault(item.getEquipmentSlot(), 0.0);
                    return java.lang.reflect.Proxy.newProxyInstance(iface.getClassLoader(), new Class<?>[]{iface},
                            (proxy, m, args) -> switch (m.getName()) {
                                case "getRadiationShielding" -> shielding;
                                case "hashCode" -> System.identityHashCode(proxy);
                                case "equals" -> proxy == args[0];
                                case "toString" -> "SilentCrossroadsRadiationShielding";
                                default -> null;
                            });
                }, armor.toArray(Item[]::new));
            } catch (Throwable t) {
                fail("Mekanism radiation shielding", t);
            }
        }
    }

    // ================================================================== Eidolon and EvilCraft items and fluids

    public static Optional<Item> eidolonSoulShard() {
        return item("eidolon:soul_shard").or(() -> item("eidolon_repraised:soul_shard"));
    }

    public static Optional<net.minecraft.world.level.material.Fluid> fluid(String id) {
        ResourceLocation rl = ResourceLocation.tryParse(id);
        if (rl == null || !BuiltInRegistries.FLUID.containsKey(rl)) return Optional.empty();
        return Optional.of(BuiltInRegistries.FLUID.get(rl));
    }

    /** The first fluid in the c:experience tag (Ender IO's XP Juice, Mob Grinding Utils' liquid XP...). */
    public static Optional<net.minecraft.world.level.material.Fluid> experienceFluid() {
        var tag = net.minecraft.tags.TagKey.create(Registries.FLUID, ResourceLocation.parse("c:experience"));
        return BuiltInRegistries.FLUID.getTag(tag).flatMap(set -> set.stream().findFirst()).map(Holder::value)
                .filter(f -> f.isSource(f.defaultFluidState()));
    }
}
