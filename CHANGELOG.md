# Changelog

## Next release (since 0.38.1, not released yet)

### New materials

- **Light Fury Scales** (Book of Dragons 1.4.3): a coating from the new Light Fury, the Night Fury's white cousin,
  with Light, Radiant and Shade.
- **Brood Claw Fossil** and **Brood Scale Fossil** (Antarchy 2.6): the fossils a Brood Womb gives once its bugs are
  beaten. The claw is a tip (Jagged, Heavy Blow) and the scale a coating (Scaled, Ward Shell).
- **72 materials from 20 more mods**, each loading only where its mod is installed:
  - Tech: Extended Crafting (Black Iron, Redstone, Ender, Enhanced Redstone, Enhanced Ender, Crystaltine, The
    Ultimate), Evolved Mekanism (Refined Redstone, Better Gold, Plaslitherite, Noctis Rozuli), MEGA Cells (Sky Steel,
    Sky Bronze, Sky Osmium), RFTools Base (Dimensional Shard, Infused Diamond), Mekanism Elements (Beryllium, Refined
    Californium), Create Nuclear (Thorium) and Northstar (Martian Steel, Polished Lunar Sapphire, Durable Fabric, Dry
    Plant Fiber).
  - Magic: Goety (Cursed Metal, Pale Steel, Dark Alloy, Jade, Awakened Emerald, Ectoplasm, Savage Tooth, Venomous
    Fang), ElementalCraft (the four Pristine gems and the Pure Crystal) and Ars Elemental (Anima Essence).
  - Adventure: Monster Plus (Ancient Crystal, Abyssal Dark Gem, Ethereal Essence, Soulflame Powder), Mutant Monsters
    (Creeper Shard, Mutant Skeleton Bone) and The Graveyard (Dark Iron).
  - Creatures: Naturalist (Fur, Hide, Tooth, Zobster Claw), Caverns & Chasms (Spinel, Zirconia, Turquoise,
    Necromium), Fossils and Archaeology: Legacy (Relic Scrap, Scarab Gem, Tyrannosaurus Tooth, Therizinosaurus Claws),
    Friends&Foes (Penguin Feather, Barnacle Tooth, Wildfire Crown Fragment), Environmental (Yak Hair) and Better
    Archeology (Artifact Shards).
  - Ores: eleven of Megalo's AIO metals (Cobalt, Chromium, Manganese, Molybdenum, Magnesium, Niobium, Hafnium,
    Rhodium, Vanadium, Tantalum, Scandium), with c: tags added so other mods' recipes see them too.
  - Every new metal melts and casts in Productive Metalworks' foundry, and every new metal and gem has a set bonus.
- **218 more from a second pass:**
  - Replication (Replica) and Dungeon Now Loading (Spawner Fragment, Durite, Soul Cloth, Soul Silk).
  - Evolved Mekanism's alloys past Mekanism's atomic alloy: Hypercharged, Subatomic, Singular and Exoversal.
  - Goety: Concentrated Emerald, Ruby of Souls, Forbidden Fragment, Heart of the Night, Essence of Shadow and seven
    ritual fabrics. Monster Plus: Ancient Crystal Fragment and Dark Essence. Naturalist: Antler and Stingray Stinger.
    Caverns & Chasms: Unicorn Horn, Bejeweled Pearl and Tinplate. ElementalCraft: Inert, Fire, Water, Earth and Air
    Crystals and the Pristine Shard. RFTools: Infused Ender Pearl.
  - The rest of Megalo's AIO base metals (23 more), and 160 of its alloys, each made from the metals in its dust
    recipe and never easier than them.
- **80 more from a check of every mod in the pack** for items that drop or are mined, are used in recipes, and
  weren't a material yet:
  - Main materials: Modern Industrialization's Annealed Copper, Blastproof Alloy, Plutonium, Uranium-235 and
    Uranium-238; Eternal Starlight's Oxidized Golem Steel, Unrealium and Starlit Diamond; Enigmatic Legacy's Starlight
    Ingot, Sacred Crystal, The Forger's Gem and Pearl of the Void; Star of Lang, Luminis Crystal, Void Zylex, Golden
    Amber, Bio Crystal, Resonating Redstone Crystal and Shiny Meat.
  - Coatings: Occultism's Afrit, Marid and Cruelty Essences, Essence of Death, Curseflame Powder, Frostbite Essence,
    both Stardusts, Ichor Droplet, Particle of Starlight, Starfire, Soul Dew, Ice Dragon Blood, Glowslime, Banana Slug
    Slime, Pink Slime Ball, Venomgland Sac, Coniceras Shell and Shadow Snail Shell.
  - Tidal Claws (tip), Cockroach Wing Fragment (fletching), Creteor Hide and Milky Resin (bindings, grips), Tenacious
    Vine (cord), Skyroot Stick and Dragonbone Chunk (rods).
  - Settings: all 16 of Botania's runes, Goety's four cores and Echo of the Void, Enigmatic Legacy's Heart of the
    Earth, Eye of the Nebula, Blazing Core and Will of the Ocean, and ten more cores, eyes and stones.
- Megalo's AIO tags none of its items, so its silver, tin, lead, platinum, titanium and the rest didn't work as the
  materials Silent Gear and Crossroads already have: 14 of its metals, its cinnabar and 13 of its alloys (steel,
  bronze, brass, electrum, invar, nichrome, pewter and others) now count as those.
- Friends&Foes' crab claw and Naturalist's snail shell count as the existing Crab Claw and Snail Shell materials.
- Create Crafts & Additions, Create: Alloyed, Oreganized and Atmospheric need nothing new: their metals already work
  through Silent Gear's own silver, lead, tin, steel, bronze and electrum.

<!-- BALANCE START: tools/balance_changelog.py --changelog rewrites this part; run it again just before a release -->

### Balance changes since 0.38.1

<!-- BALANCE END -->

## 0.38.1

Ore rarity, mob drop chances and boss drop amounts are now measured from the mods' own files instead of hand labels,
so each material's difficulty, and its stats, follow how plentiful its source really is. Some materials get stronger
and a few get weaker.

### Balance

- **Measured sources:** an Overworld ore's score comes from how much of it a chunk holds, against vanilla iron and
  diamond (at most 0.75 from its old common, uncommon or rare label). A mob drop scores higher the rarer it drops
  (a one-in-five drop scores half a point more than one that drops every kill) and when its mob lives in only a few
  biomes. A boss drop that gives a lot per kill scores a little lower, and one that gives little a little higher.
  Materials whose mods aren't covered yet keep their old scores.
- **Harder to get, so stronger:** Cthonic Gold, Chrome (and Nichrome, Arc Chrome and Gearwright Alloy, made from it),
  Topaz Shard, Arcane Crystal, Black Quartz, Sapphire, Zeiton, Ignitium, Piglich Heart, Void Worm and more.
- **Easier to get than their labels said, so weaker:** Uraninite (about as common as iron), Iridium, Shimmerstone,
  Ancient Metal and Black Steel (Cataclysm's mobs drop several a kill), Monarch Scale (60 a kill), and the tips of
  Crab Claw, Thrasher Tooth, Hercules Horn, Utheric Shard and Void Jaw.


### Balance changes since 0.38.0

**Buffed (46):** Antzilla Pincer, Arc Chrome, Arcane Crystal, Basic Photovoltaic Cell, Basilisk Fang, Black Quartz, Blue Geode, Brilliance, Chaos Fragment, Chrome, Cinderforged Steel, Crepusculum Shard, Cthonic Gold, Cursium, Cuttlebone, Doomforged Matter, Emperor Scorpion Stinger, Essence of the Storm, Exanimate Essence, Flux Dust, Froststalker Horn, Gaia Spirit, Gearwright Alloy, Glowstone Hook, Godforged Pearl, Hellforged Steel, Ianthium, Icy Fang, Ignitium, Karkinos Claw, Kraken Tooth, Mantis Claw, Nichrome, Piglich Heart, Poison Sac, Quartz Hook, Randomium, Sapphire, Shadowquartz Copper, Straddlite, Tattered Cloth, Topaz Shard, Void Worm, Void Worm Eye, Zeiton, Zeiton Steel

**Nerfed (12):** Ancient Metal, Black Steel, Crab Claw, Hercules Horn, Iridium, Monarch Scale, Nightmare Scale, Shimmerstone, Thrasher Tooth, Uraninite, Utheric Shard, Void Jaw

**Some stats up, some down (3):** Soulgilt, Umbral Arcanite, Voidcursed Metal


## 0.38.0

The first release since 0.36.4 (0.37 was never released, so everything from it is here too), and the biggest update so
far: gear shading draws Silent Gear tools, armor and bows in the colours of what they're made of, every trait was
reworked, every material rebalanced by how hard it is to get, alloys inherit their metals' traits, and 18 more mods are
supported. Gear you already have keeps working. Its traits come from its materials, so it shows the new traits and stats
the next time you log in.

### Gear shading (new)

- Silent Gear draws each part as one grey texture tinted one flat colour. With Silent Crossroads every part is shaded
  in the colours of the item it was made from: iron looks like the iron ingot, an item with several colours keeps
  them, animated materials animate, alloys show their metals along the part, and a head made of several materials
  shows each one.
- Everywhere: tools, bows, crossbows and slingshots (every pull state), armor icons and worn armor, elytra, curios,
  shields, part items, arrows in flight, the trident, broken gear, the drill, ReverieGear's weapons and armor and the
  Shuriken add-on.
- Swords, pickaxes, axes, shovels and hoes can take vanilla's shapes (from the loaded textures, so resource packs
  carry over).
- Client options in `config/silentcrossroads-client.toml`: turn it off, change its strength, or turn off each kind.

### New mods

- **Galosphere:** Palladium, Allurite and Lumiere (Lumiere Glow lights up mobs near you in the dark), Pink Salt tips.
- **Deep Aether:** Skyjade (Skyjade Edge: strongest when new, the opposite of Zanite) and Stratus (slow falling).
- **Auroral:** Shimmersteel and Aurora Shards (Aurora Mend: repairs at night under the open sky), Shimmerweave linings.
- **Nature's Aura:** Infused Iron, Tainted Gold, Ingot of the Skies and Ingot of the Depths (Aura Bloom: repairs from
  the area's Aura), Gold Leaf, Brilliant Fiber and Ancient Wood Rod parts.
- **Neo Vitae:** Hellforged (Life Tithe: half a heart per hit for more damage while above half health) and its
  demons' fangs, marrow, hearts, cores, plates and spiritus gems.

- **Create: New Age:** Overcharged Iron, Gold and Diamond (Energised: holds Forge Energy and spends a little per hit
  for more damage), Copper Wire and Overcharged Golden Wire.
- **Create Big Cannons:** Cast Iron and Nethersteel (Cannon Blast: every 6th hit bursts round the target), Spring Wire.
- **AdvancedAE:** Quantum Alloy (Quantum Tunnel: blink ahead).
- **ExtendedAE:** Entro Crystal and Entro Infused Ingot (ME Link).

- **Modern Industrialization:** Cupronickel, Battery Alloy, Stainless Steel, Kanthal, Tungsten, Superconductor and
  Rubber Sheet.
- **Extreme Reactors and Bigger Reactors Rework:** Yellorium, Cyanite, Blutonium, Magentite, Ludicrite, Ridiculite,
  Inanite and Insanite (Fission Core: makes its own Forge Energy and spends it on hits), Anglesite, Benitoite and
  Graphite.

- **Apotheosis:** Mysterious Scrap Metal and Arcane Sands (every salvage rarity is now a material); the salvage
  materials' difficulty follows Apotheosis' world tiers. New traits on its stats: Rime Strike, Cinder Strike, Giant
  Slayer, Overflow, Armor Piercer and Quickdraw; and Champion's Bane (more damage to its bosses and elites) and
  Capturing (kills can drop spawn eggs). Silent Gear gear already takes its sockets and affixes; the trait check
  now tests that.

- **Shadered+:** Star Gold, Nebula Steel and Sky Crystal.
- **Eternal Starlight:** Deepsilver, Amaramber, Thermal Springstone, Aethersent, Starcore, Malarite, Glacite, Golem
  Steel, Starlight Crystal, Thioquartz, Tooth of Hunger, Yeti Fur and Tenacious Petal.
- **Ad Astra:** Desh, Ostrum (Zero-G: hits lift the target), Calorite and Ice Shard.
- **PneumaticCraft: Repressurized:** Compressed Iron (Air Burst).
- **Integrated Dynamics:** Crystallized Menril and Crystallized Chorus (Chorus Hop).
- **Enigmatic Legacy Plus:** Etherium, Nefarious and the Ender Rod.

- **From packs we play:** Farmer's Delight and its add-ons (Miner's, My Nether's and Twilight Delight), Spawn,
  Thaumaturge Tinkerer, Dragons of Berk's Belzium and Antarchy's Antzilla.

### New parts

- 49 new parts on 46 materials, each where the material makes sense and with its own traits: 27 bindings (leathers
  and hides as lashing, cloths as wraps, Maze Slime and Goo as glue that pulls mobs in), 12 grips (canvas and
  cloths, snakeskin, Dragonskin, Racoon Tail, cord-wrapped Rope and silks, Sea Serpent and Great Naga scales),
  4 bowstrings (Twisting and Weeping Vines, Bison Fur Strand, Dried Kelp), 2 fletchings (Gold Leaf: keener flight,
  Tenacious Petal: sapping shots) and 4 armor linings (Rubber Sheet: insulated, Bison Fur: frostproof, Racoon Tail,
  Luminous Jelly). Lower-tier materials stay useful on late-game gear for their traits.

### Traits

- **Fewer copies, each one does something.** 47 traits that did the same thing as another were folded into it. Your
  gear gets the trait they became. For example, Silver Bane and Undead Ward became **Undead Bane**, which now works both
  ways (more damage to undead and less damage from them). The full list is below.
- **Every supported mod has a mechanic of its own,** all 98 of them. Examples: Meat Grinder (Industrial Foregoing's Pink
  Slime) and Trophy Hunter roll the mob's own loot again; Lucky Catch for the fishing mods; Wisdom (more experience) on the Warden's
  tendril; area effects that hit the mobs around your target but never players, pets, villagers or armor stands.
- **Every material carries at least one Silent Crossroads trait,** chosen to fit its mod and how hard it is to get.
- **Fletchings work now.** Silent Gear doesn't run trait hit effects for arrows, so Silent Crossroads does for its own
  arrow traits. Fletchings only carry arrow traits: Keen Flight (faster, harder-hitting arrows), Raven Omen, Pixie Dust,
  Manticore Sting, Sapping Shot, Paralyzing Sting, Chilling Shot, Dazing Shot, Shadow Shot, Barbed Shot and Starving Shot.
- **No trait on a part where it can't work.** Armor-only traits are gone from tips, rods, bindings, grips and cords.
- **One power scale.** Every trait is priced by what it does (about 1 point for 1% more damage dealt or 1% less taken,
  all the time), so no trait is far stronger or weaker than the rest at its level.
- **Trait levels follow difficulty.** Early-game materials carry level I traits, mid game II, late game
  III, endgame and the very top IV.
- **Potion effects are capped:** kill effects give at most level II, energy effects level I.

- **Bow traits** on bowstrings, read off the bow or crossbow that fired the arrow: **Deadeye** (more damage the
  farther the target, on cannon springs, carbon fibre, red thread and soulwoven silk), **Point Blank** (more damage up
  close, on tendons, tentacles and twistytwig), **Steady Aim** (more damage while sneaking, on quartz fibre, magic
  threads and the warden tendril) and **Fletcher** (arrows that hit can come back, on silks and enchanted strings).

### Alloys

- **Alloys inherit their metals' traits.** Each alloy has 6 trait slots: its own **fusion trait** (108 of them, one per
  alloy, each themed on the metals it joins) plus up to 4 of its metals' Silent Crossroads traits, strongest first.
- **10 new alloys** for the most played mods: Kinetic Brass to Radiant Nitro (Create, Mekanism, Immersive Engineering,
  Applied Energistics 2, Botania, Ars Nouveau, Twilight Forest, the Aether, Iron's Spells and Powah).
- Datapacks can add Gear Forge alloys (`silentcrossroads:gear_forge_alloy` recipes).

### Balance

- **Every material is as strong as it is hard to get.** Each one has a difficulty from 1 to 5 based on where it comes
  from (ore rarity, mob, chest, boss, recipe steps), which dimension it's in, how dangerous getting it is and how long it
  takes. Stats are set from that score against all the other metals and against the metals of their own stage (early
  game, mid game, late game, endgame, the very top).
- **Dimensions count what it takes to get in:** the Nether +0.5, the Bumblezone, the Undergarden and Antarchy +0.75,
  Twilight Forest, the Aether and the Mining dimension +1, the Otherside +1.25, the End and Pastel's dimension +1.5.
  The Undergarden and the Otherside add another +0.25 because their monsters spawn almost everywhere.
- **Boss drops are worth the fight** (from a player's report): Draconic Vibranium 26 → 34 attack; Chaos Shard tips
  +3 → +6.8 attack and 400 → 1350 durability; Gaia Spirit tips +3 → +4.3 attack and 180 → 1200 durability.
- **Strong traits cost a little stat, weak traits give a little back,** so two materials of the same difficulty are
  worth about the same overall.
- **See it in game:** every material and alloy has a Difficulty line in the guide and a difficulty page in JEI or EMI
  (the score, the stage, and where it comes from).
- Almost nothing went below its 0.36.4 stats. The exceptions were far stronger than their effort, such as the
  Gobbers and the Mystical Agriculture essences; they are listed below.

### Guide and advancements

- **Part Finder:** pick a part (grip, binding, bowstring, lining, tip, coating...) and see which materials give each
  trait on it, easiest first. Long lists are split by the traits' first letters.
- New sections: Materials by Mod (every material with its parts, stats and traits), Set Bonuses (alloy sets, metal
  sets, coating sets and trait combos) and The Foundry, and a Gear Shading page. Alloy pages show their gear as the game draws it
  and their melting temperature.
- A Progression advancement line, from your first material to the very top, and a Trait Combos tab.

### For pack makers

- `config/silentcrossroads-startup.toml` → `disabled_alloys`: leave alloys out by id, or every alloy of a mod with
  `"mod:<mod id>"`.
- `/silentcrossroads export materials [usable|crossroads|alloys|all]` writes every material's stats, traits, stage and
  difficulty to a spreadsheet.
- Data condition `silentcrossroads:alloy` for datapacks.
- `/silentcrossroads gear <type>` (operators) gives Silent Gear gear made from random materials it can use, or from a
  material you name.
- `/crossroads_shading report` (client side) writes `silentcrossroads/shading_report.txt`: where gear shading took each
  material's colours from, and why any fell back to the flat display colour.
- `config/silentcrossroads/difficulty.json`: give other mods' materials a difficulty score (where they come from, which
  dimension, a boss, what they're made from), scored with the same rules as Silent Crossroads' own, and add your
  pack's dimensions. Every other metal and gem gets an estimate from its mining tier. The scores show in JEI/EMI and the export.

### Fixes

- Vanilla sticks work as tool rods again (Treated Wood had taken them over; fixed in 0.36.5, which wasn't released).
- Meat Grinder could copy the item in your hand. It now rolls the mob's loot table.
- The arrow damage setting in the config now applies to arrow traits.
- The Gear Forge's blocks dropped nothing when broken. They now drop with a pickaxe.
- Smokey Quartz works with the new Thaumaturge Tinkerer (`black_quartz`).
- The material export missed child materials and alloys whose mods are missing.
- Gravity Well (Collapsar Steel and the other star metals) pulled players, pets and villagers next to the target. Like
  every other area effect it now leaves them alone.
- Aura Bloom (Nature's Aura metals) only draws on spare aura. It no longer pushes the area's aura below normal, which
  harms the area.
- Life Tithe (Neo Vitae's hellforged) costs health once per swing. A sweep used to charge it again for every mob it hit.
- Static Discharge, Cannon Blast and Overcharge (and the traits built on them) count swings, not mobs: a sweep that hit
  several mobs used to count as several hits and set them off sooner.
- Dream Metal follows Void Inspire 1.0.6: one Dream Crystal per solved dream instead of three dream shards, so it's a
  little easier to get.
- Correcting one material's difficulty no longer shifts the stats of others: the materials the balance measures
  against keep fixed difficulties.

### Shading details

- Gear shading finds more materials' colours: it reads item textures as the game loaded them (so textures a mod builds
  while loading work), draws items rendered by code off-screen to read them, picks the material's own item from a tag
  over blocks and other mods' versions, and tries again when tags arrive instead of keeping the flat colour.
- Gear shading picks colours by how much of the item they cover, not just how colourful they are, so small specks
  and glows no longer tint the whole tool; it keeps more of an item's colours along the part, and gives the gear the
  item's own outline colour when its rim has one (Overcharged gold and iron get their teal edge). The outline goes
  round the gear's head and tip only, at the edge of the whole tool, not where the head meets the handle; handles,
  grips, bindings and bowstrings keep the material's own colours.
- Worn armor and elytra use the gentler shading too when a material asks for it (Dragon Heart).
- The shading override list now holds 191 materials, from a review of every material: 173 keep the old picker and
  no outline, 2 keep their flat colour, 3 have colours set by hand (Dragon Heart, and the Hellforged Steel and
  Overcharged Allthemodium alloys, from their ingots), and 13 more from before.
- Gear shading also reads rod-only materials (Blaze Rod, End Rod: from their rod item) and see-through items
  (Aerogel, glassy crystals), which fell back to the flat colour before.
- `assets/silentcrossroads/gear_shading/overrides.json`: set a material's shading colours, outline, item or picker by
  hand, or give it gentler shading (`"soft": true`); resource packs can add entries.
- Material colours (used with gear shading off, and when an item's colours can't be read) checked against every mod's
  current item textures. About 50 changed to match their items (End Gobber is now teal, Mithminite pink, Source Gem
  purple). Near-black ones like Cast Iron, Nethersteel and Revenant Plate were brightened so the gear's
  shape still reads.

### Traits that were folded into another

| Now | Was |
|---|---|
| Ambush | Mantis Strike |
| Battering | Flock Strike, Rut |
| Bioluminescent | Topaz Glow |
| Chant Ward | Ender Scale, Void Heart |
| Charmed | Arcane Grain, Citrine Luck, Palis, Regal |
| Crippling | Frost Gore, Froststeel Chill, Petrify, Static Shock |
| Death Roll | Thrasher Bite |
| Dense | Royal Guard, Serpent Coil |
| End Ward | Ender Lock, Ender Step |
| Fiery Forge | Infernal, Lava Wader, Magma Heart |
| Forged | Enori |
| Frenzy | Elastic, Supple |
| Hardy | Ancient Bone, Silken, Tied Fast |
| Keen Flight | Fleet Footed |
| Kinetic Absorb | Gobber Glide |
| Lucky Catch | Angler |
| Overreach | Myalite |
| Phasing | Crushing Claw |
| Plunderer | Bandit, Emeradic, Enticing, Piglich's Greed |
| Polished | Diamatine, Salis Mundus |
| Power Core | Dark Steel Core, Niotic Charge |
| Serrated | Septic Bite |
| Sky Walker | Moonlit |
| Spiked | Thorny |
| Steadfast | Elder Guard |
| Undead Bane | Silver Bane, Undead Ward |
| Venomous | Naga Venom |


### Balance changes since 0.36.4

**Buffed (518):** Abyssal Bedrockium, Adamant, Adaminite, Adaminite Fabric, Aer Vis Crystal, Aerial Spirit, Aerogel, Alpha Yeti Fur, Amber, Ambergild, Amethyst Crab Shell, Ancient Metal, Andesite Alloy, Antimatter, Antlion Fur, Aqua Vis Crystal, Aqueous Spirit, Arc Chrome, Arcane Conduit, Arcane Crystal, Arcane Dragon Scale, Arcane Gold, Arcane Ingot, Arcane Silver, Arcane Spirit, Arctic Fur, Artron Crystal, Artronic Gold, Ashen Fabric, Atomic Alloy, Aurelian Thaumium, Awakened Draconium, Awakened Red Matter, Basic Photovoltaic Cell, Basilisk Fang, Bear Fur, Bedrockium, Bee Stinger, Bismuth Crystal, Bison Fur, Bison Fur Strand, Black Quartz, Black Steel, Blazegold, Blazing Crystal, Blazing Quartz, Blood Crystal Shard, Blood Sac, Bloomsteel, Blue Geode, Blue Matter, Bonded Leather, Bone Handle, Borer Essence, Bouncing Gildsteel, Bountiful Insanite, Brilliance, Brute Tusk, Buddysteel, Bulwark Steel, Carminite, Celestial Concord, Celestial Crystal, Celestial Pearl, Celestigem, Centipede, Certus Quartz, Chaos Fragment, Chaos Heart, Chaos Shard, Chaos Slimesteel, Chaosforged Allthemodium, Chaotic Violet Matter, Charged Buddysteel, Charged Certus Quartz, Charged Void Metal, Chitin Claw, Chrome, Chrono Gold, Cinderforged Steel, Cinnabar, Citrine Shard, Cloggrum, Cockatrice Eye, Cockroach Wing, Collapsar Steel, Conductive Alloy, Constantan, Corrupted Arcane Crystal, Corrupted Tear, Crab Claw, Crab Leg, Crab Shell, Creaking Heart, Crepusculum Shard, Crimson Alloy, Crimson Metal, Crimson Wyrmstone, Crystal Matrix, Crystallized Blood, Crystallized Coral, Cursium, Cuttlebone, Cyan Matter, Dark Gem, Dark Metal, Dark Metal Armor Plate, Dark Rod, Dark Spike, Dark Steel, Dark Stick, Dawnstone, Deadly Nadder Scales, Deathworm Chitin, Deorum, Diamatine Crystal, Diamond Hook, Diamond Lattice, Diamond Termite Shard, Dielectric Rod, Disjunction Cloth, Doomforged Matter, Draconic Matter, Draconic Vibranium, Draconium, Dragon Heart, Dragon Scale, Dragonslayer Steel, Dragonstone, Drake Backplate, Dread Shard, Dreadbastion Alloy, Dream Crystal, Dream Metal, Dreamstar Zeiton, Dried Kelp, Driftwood, Dropbear Claw, Duratium, Dwarf Star Alloy, Dwarven Mithril, Dying Ember, Earthen Spirit, Echo Shard, Eclipse Alloy, Eclipsed Starmetal, Elder Gaiasteel, Elderscale, Eldritch Spirit, Elementium, Elite Photovoltaic Cell, Elokosa Paw, Elven Fluix, Elvenguard Steel, Ember Crystal, Ember Shard, Emeradic Crystal, Emperor Scorpion Stinger, Emperor's Cloth, Empowered Diamatine Crystal, Empowered Emeradic Crystal, Empowered Enori Crystal, Empowered Palis Crystal, Empowered Restonia Crystal, Empowered Void Crystal, Enchanted Fabric, Enchanted Metal, Enchanted Soul, Enchanted String, End Steel, Endbound Alloy, Ender Crystal, Ender Dragon Scale, Enderite, Endest Pearl, Energetic Alloy, Energite, Energized Steel, Enori Crystal, Enticing Crystal, Essence of the Storm, Eternium, Event Horizon Alloy, Evil Infused Iron, Exanimate Essence, Fading Matter, Ferricore, Fibric, Fiery, Fiery Blood, Fiery Tears, Final Star Shard, Fire Dragon Heart, Fire Dragon Scales, Fire Dragonsteel, Fireproof Scalemail, Fish Bone, Fluix, Fluorite, Flux Dust, Fluxite, Forgotten Metal, Fortune Crystal, Frostcircuit Steel, Frostforged Steel, Frostpulse Steel, Froststalker Horn, Froststeel, Frozen Bone, Fused Bone, Gaia Spirit, Gaia Spirit Ingot, Gearwright Alloy, Glacial Gaiasteel, Glowstone Hook, Godforged Pearl, Goo, Gravitite, Great Naga Scale, Green Matter, Grimsteel, Gronckle Iron, Gronckle Scales, Hallowed Gold, Heart of Diamond, Heart of the Deep, Hearthfire Cinnabar, Hellbound Obsidian, Hellforged Steel, Hemp Fabric, Hercules Horn, Hideous Zippleback Scales, Hippogryph Talon, Hobgobbler Scales, Hogskin, Honey Crystal, HOP Graphite, Hydra Fang, Hydra Heart, Ice Crystal, Ice Dragon Heart, Ice Dragon Scales, Ice Dragonsteel, Ichor, Ichor Cloth, Ichorcloth Rod, Ichorglass Matrix, Ichorium, Icy Fang, Iesnium, Ignis Vis Crystal, Ignitium, Imperial Perfection, Infernal Dawnsteel, Infernal Spirit, Infinity, Infinity Catalyst, Inflictor Gem, Infused Alloy, Insanium, Insect Chitin, Inspired Void Core, Iridium, Ironclad Composite, Ironwood, Kangaroo Hide, Karkinos Claw, Knightly Mithril, Knightmetal, Knightmetal Shard, Kraken Tooth, Lava Crab Claw, Lightning Dragon Heart, Lightning Dragon Scales, Lightning Dragonsteel, Lime Matter, Lionfish Spike, Lizzy Scale, Luminous Crystal, Luminous Jelly, Magebloom Fiber, Magenta Matter, Magic Cloth, Magma Cream, Malignant Pewter, Mana Diamond, Mana Iridium, Mana Pearl, Mana String, Manaforged Draconium, Manasteel, Manaweave Cloth, Mantis Claw, Matrix Unobtainium, Maze Slime, Mermaid's Gem, Mimicream, Mithminite, Mithminite Fabric, Mithril Weave, Mithrillium, Monarch Scale, Monster Skin, Monstrous Nightmare Scales, Moon Stone, Moonsilver, Moonstone Shard, Mossbound Iron, Myalite Crystal, Naga Fang, Naga Scale, Neptunium, Nether Star Hook, Netherveil Steel, Neutronic Draconium, Neutronium, Nichrome, Night Fury Scales, Nightmare Scale, Niotic Crystal, Nitro Crystal, Nitroflame Dragonsteel, Obsidiansteel, Old Cloth, Onyx Shard, Orange Matter, Ordo Vis Crystal, Overcharged Allthemodium, Palis Crystal, Paltaeria, Perditio Vis Crystal, Permafrost Shard, Pewter, Pewter Inlay, Phantom Powder, Phantom Voidmetal, Photovoltaic Cell, Piglich Heart, Pink Matter, Pink Slime, Pixie Dust, Plastic, Poison Sac, Prescient Crystal, Prescient Emerald, Primordial Ichorium, Primordial Pearl, Primordial Scute, Prismarine Rod, Prismatic Chaos, Prometheum, Prosperity, Pulsating Alloy, Pulsating Crystal, Pulse Quartz Copper, Purple Matter, Pyrium, Quadrivium Gold, Quantum Iridite, Quartz Enriched Copper, Quartz Enriched Iron, Quartz Hook, Quartzsteel, Quicksilver, Racoon Tail, Randomium, Ravager Hide, Red Matter, Red Thread, Refined Soulstone, Regalium, Reinforced Alloy, Reinforced Echo Shard, Relic Gold, Resin, Resin Brick, Resonance Shard, Resonant Conductium, Resonarium, Resonating Gem, Restonia Crystal, Rifting Metal, Rock Crystal, Rogdorium, Rope, Rose Quartz, Rotten Flesh, Runeforged Mithril, Runic Starsteel, Sacred Spirit, Salis Metal, Sanctified Gold, Sanctum Silver, Sculk Bone, Sculk Jaw, Sea Serpent Fang, Sea Serpent Scale, Sea Urchin Spine, Selenite, Serpent Tooth, Serrated Shark Tooth, Shadow Gem, Shadow Utherium, Shadowquartz Copper, Shark Tooth, Sherwood Steel, Shimmerstone, Shiny Scale, Silk, Silverleaf, Skrill Scales, Skyborn Manasteel, Skyborne Mithril, Skyglass, Solar Ember, Soul Crystal, Soul Heart, Soul Shard, Soul Stained Steel, Soularium, Soulgilt, Soulium, Soulscale, Soulwoven Silk, Source Gem, Sourcesalt, Sovereign Alloy, Speed Stinger Scales, Spellbinding Cloth, Spellwoven Zeiton, Spider Mandible, Spiked Turtle Shell, Spiny Shell, Spirit Attuned Gem, Spirit Dynamo, Spirit Steel, Spirited Crystal, Starborn Vibranium, Starlit Fluix, Starmetal, Steeleaf, Storm Stone, Stormbloom Dragonsteel, Stormcharged Steel, Straddlite, Stratine, Sun Crystal, Sunforged Pyrium, Supreme Allthemodium, Taint Fibre, Tanned Leather, Tarantula Hawk Wing, Tattered Cloth, Templar Steel, Terra Vis Crystal, Terrasteel, Terrible Terror Scales, Thaumic Fabric, Thaumium, Thrasher Tooth, Tiger's Eye, Time Crystal, Timeworn Fabric, Topaz Shard, Treated Leather, Troll Leather, Troll Tusk, True Perfect Buddysteel, Twilight Crystal, Twisting Vines, Twistytwig, Umbral Arcanite, Umbral Eclipse, Umbral Mithminite, Umbral Spirit, Unobtainium, Unobtainium-Allthemodium Alloy, Unobtainium-Vibranium Alloy, Unstable Ingot, Uraninite, Utherium, Vengeance Essence, Verdant Knightsteel, Vibrant Alloy, Vibrant Crystal, Violet Matter, Vitium Vis Crystal, Void Core, Void Crystal, Void Jaw, Void Metal, Void Worm, Void Worm Eye, Voidcursed Metal, Vortex Steel, Warden Carapace, Weather Crystal, Weeping Vines, Whale Tooth, Whispering Death Scales, White Matter, Wicked Spirit, Wicked Weave, Wild Vines, Wilden Horn, Withering Soul, Witherite, Worm Tooth, Wraithbound Iesnium, Wrought Iron, Wyrmflame Draconium, Wyrmheart Gobber, Xpetrified Orb, Yellow Matter, Zanite, Zeiton, Zeiton Steel, Zephyr Celestium

**Nerfed (4):** Gobber, Ianthium, Inferium, Prudentium

**Some stats up, some down (15):** Allthemodium, Arcanus Dark Matter, Awakened Supremium, Dark Matter, End Gobber, Ghost Ingot, Imperium, Nether Gobber, Perfect Buddysteel, Purple Geode, Red Geode, Supremium, Tertium, Vibranium, Vibranium-Allthemodium Alloy

