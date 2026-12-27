# Every change for weapons and builds

The full list from 2026-12-27, to look over before building. Kemal's corrections from the same day are included. **Built on 2026-12-27.** All numbers are first guesses for the playtest. Where this list differs from [BUILD_VARIETY.md](BUILD_VARIETY.md), this list counts.

| Part | What | New things |
|---|---|---|
| [1](#1-weapon-habits) | Every weapon gets a habit | 13 new habits (the Axe keeps its own), 1 new weapon |
| [2](#2-staves-wands-and-orbs) | Staves, wands and orbs | 3 new bases, 3 habits, 2 traits |
| [3](#3-monk-fists) | Monk fists | 3 habits |
| [4](#4-traits-that-belong-to-one-weapon) | Traits for one weapon only | 17 traits |
| [5](#5-difficult-traits) | Difficult traits | 13 new traits, 1 moved |
| [6](#6-traits-that-reward-a-setup) | Traits that reward a setup | 6 traits |
| [7](#7-enchanting-to-3) | +3 makes a habit stronger | 17 upgrades |
| [8](#8-loot-changes) | Loot, resistances, legendaries, Transfer | 8 changes |
| [9](#9-everything-around-it) | Pictures, texts, tests | – |

With this, the game goes from 42 traits to 80.

## 1. Weapon habits

**Rules for all habits**

- Even a plain Rusty weapon has its habit.
- Habits work with **normal attacks and shots only**. Abilities keep their own rules.
- With two weapons, only the stronger one uses its habit. Traits still work on both.
- A habit never stuns the same enemy twice in a row.
- Trolls, Ogres and bosses can't be pushed. They are slowed for a turn instead.
- Your Echo strikes without habits.
- Monsters don't use habits yet. That stays a later step.

| # | Weapon | Today | New habit |
|---|---|---|---|
| 1 | **Dagger** | Nothing | 50% more damage to an unaware enemy, for every class. A Rogue's backstab goes from x3 to x3.5 with it |
| 2 | **Sword** | Nothing | After you dodge or block, your next hit takes no time. Once per turn |
| 3 | **Axe** | Enemies beside the target take 30% | Stays as it is |
| 4 | **Mace** | Nothing | Each hit breaks 15% of the enemy's Defense, up to 60%. It recovers after 2 turns without a mace hit |
| 5 | **Spear** (new) | – | Hits two tiles in a line. It strikes an enemy from a tile away, and the one behind your target takes 60% |
| 6 | **Greatsword** | Nothing | An enemy that steps next to you takes 25% of a hit. Not when you step next to it. One enemy per turn |
| 7 | **Greataxe** | Enemies beside the target take 50% | Keeps that. Also, damage left over from a kill carries on to one more enemy next to you |
| 8 | **Warhammer** | Nothing | Pushes the enemy back a tile. If a wall is in the way, it takes another 15% of the hit's damage. If another enemy is in the way, both take that 15% |
| 9 | **Shortbow** | Nothing | Your first step after a shot takes half the time |
| 10 | **Hunting Bow** | Nothing | The effects of special arrows are 50% stronger: poison, fire, frost, bleeding, blasts and draining |
| 11 | **Longbow** | Nothing | 50% more damage to unhurt enemies |
| 12 | **Repeating Crossbow** | Shots take 130% | Holds 3 bolts. Shots take 100%, then reloading takes a turn. It also reloads by itself after 2 turns without a shot. The average pace stays the same |
| 13 | **Light Crossbow** | Nothing | A shot at an enemy next to you pushes it back 2 tiles. The Ranger's penalty for close shots doesn't count |
| 14 | **Heavy Crossbow** | Nothing | Bolts go through every enemy in the line. Each one takes 20% less than the one before |

**New weapon: Spear.** Metal, one hand, swing time 110%. Damage 3, 4, 6, 7, 9, 11 from T1 to T6, as in ITEM_DESIGN.md. Walking straight at an enemy two tiles away strikes instead of stepping.

## 2. Staves, wands and orbs

The numbers come from ITEM_DESIGN.md. The habits are new.

| # | Base | Hands | Damage T1-T6 | Swing | Stronger magic T1-T6 | Habit |
|---|---|---|---|---|---|---|
| 15 | **Staff** | 2 | 2, 3, 4, 5, 7, 8 | 110% | 5, 10, 18, 26, 34, 45% | **Focus:** stand still for a turn, and your next magic is 30% stronger |
| 16 | **Wand** | 1 | 2, 3, 4, 5, 6, 7 | 100% | 3, 5, 9, 13, 17, 22% | **Weave:** a spell costs 30% less if the one before it was a different spell |
| 17 | **Orb** | Off hand | – | – | 3, 5, 9, 13, 17, 22% | **Harvest:** a spell that kills gives back half of its cost |

- **"Magic"** means spells and every ability that grows with Intelligence, such as Bomb, Elemental Bolt and Blood Curse.
- **Cost** means mana, or health for a Blood Warlock.
- So a staff is for standing and hitting hard, a wand for mixing many spells, and an orb for finishing weak enemies.
- Staves, wands and orbs are wood: Cracked, Oak, Yew, Ironwood and so on.

| # | Other changes | |
|---|---|---|
| 18 | **Elementalist** starts with a Cracked Staff | instead of a Rusty Dagger |
| 19 | **Blood Warlock** starts with a Cracked Wand | instead of a Rusty Dagger |
| 20 | **Alchemist** keeps the Rusty Dagger | Mutagen is about melee |
| 21 | **Ashen Tome** no longer drops | It was a stand-in until orbs exist |
| 22 | **Resonant** (staff, wand, orb) | Every third spell costs half. On a staff, a quarter |
| 23 | **Restless** (staff, wand, orb) | Killing with a spell shortens your other waiting times by 2 turns |

## 3. Monk fists

Monks hold no weapon, so what they wear on their hands decides how they fight. This only works with bare fists.

| # | Hands | Fists |
|---|---|---|
| 24 | **Wraps** | After two hits in a row on the same enemy, your next step takes no time |
| 25 | **Gloves** | 40% more damage to an enemy that is stunned, frozen or rooted |
| 26 | **Gauntlets** | 60% more damage, but fists swing at 110% instead of 80%. Was 30%, which the fight simulation showed to be weaker than bare fists |

## 4. Traits that belong to one weapon

Each one bends the habit of its weapon. They are normal Awakened items.

| # | Trait | Only on | Effect |
|---|---|---|---|
| 27 | **Twisting** | Dagger | A hit on an unaware enemy also makes it bleed for 4 turns |
| 28 | **Dueling** | Sword | The free hit after a dodge or block deals 40% more |
| 29 | **Sweeping** | Axe | Enemies beside the target take 60% instead of 30% |
| 30 | **Tolling** | Mace | When an enemy's Defense is fully broken, it loses a turn. Once per enemy |
| 31 | **Vaulting** | Spear | After you hit from a tile away, your next step is free |
| 32 | **Patient** | Greatsword | The hit on an approaching enemy is 50%, but your own attacks deal 15% less |
| 33 | **Reaping** | Greataxe | Damage left over from a kill is doubled |
| 34 | **Toppling** | Warhammer | An enemy pushed into another makes both lose a turn |
| 35 | **Fleeting** | Shortbow | Once every 3 turns, the step after a shot is free |
| 36 | **Thorough** | Hunting Bow | You find special arrows again twice as often |
| 37 | **Keen-eyed** | Longbow | The bonus counts for every enemy above three quarters of its health |
| 38 | **Talkative** | Repeating Crossbow | Holds 5 bolts instead of 3 |
| 39 | **Rude** | Light Crossbow | Pushes 3 tiles. If something is in the way, the enemy loses a turn |
| 40 | **Spiteful** | Heavy Crossbow | Each enemy in the line takes 15% more than the one before, not 20% less |
| 41 | **Unmoving** | Staff | Focus grows for each turn you stand still: 30%, 45%, then 60% |
| 42 | **Fickle** | Wand | Weave saves 60%, but casting the same spell twice in a row costs 50% more |
| 43 | **Kindled** | Orb | After your spell hurts an enemy, your next weapon hit on it deals 40% more |

**Kindled** makes an orb with a sword a real choice, for a hero who mixes blade and magic.

## 5. Difficult traits

Awakened items in a bad mood: clearly stronger, with a price. You can always take them off. The game marks them as difficult and shows both halves of the text.

| # | Trait | Found on | Good | Price |
|---|---|---|---|---|
| 44 | **Boastful** | Melee weapons | +25% damage | Each kill is heard across half the floor |
| 45 | **Jealous** | All weapons | +40% damage | Only while nothing else you wear is Awakened |
| 46 | **Impatient** | Melee weapons | Swings 20% faster | Waiting a turn halves your next hit |
| 47 | ~~Sulking~~ | – | Dropped by Kemal | – |
| 48 | **Fussy** | Staves, wands, orbs | One random school, fixed for the item: +25% | All other schools: -25% |
| 49 | **Clingy** | Shields | Blocks 20% more often | You can't step away from an enemy next to you |
| 50 | **Heavy-hearted** | Chainmail, plate | 50% more Defense | -2 Speed |
| 51 | **Thin-skinned** | Robes, jerkins | +15% dodge | You take 20% more damage from hits |
| 52 | **Proud** | Helmets | +12% crit chance | Potions heal you half as much |
| 53 | **Showy** | Everything worn on the hands | Crits deal 50% more | Normal hits deal 20% less |
| 54 | **Nervous** | Boots | +2 Speed while an enemy sees you | Monsters notice you sooner: -10 Stealth |
| 55 | **Dramatic** | Capes | +15 Stealth | When one enemy notices you, everyone within 8 tiles does |
| 56 | **Greedy** | Belts | Potions are 50% stronger | 1 in 4 uses up a second one, if you have it |
| 57 | **Grudging** | Amulets | +30% maximum health | You can't rest |
| 58 | **Reckless** | Rings | As today | Exists already, and now counts as difficult |

## 6. Traits that reward a setup

They sit in different slots than what sets them up, so the pieces can be worn together.

| # | Trait | Found on | Effect | Goes well with |
|---|---|---|---|---|
| 59 | **Ringing** | Gauntlets | After you block, your next hit deals 40% more | Shields, swords |
| 60 | **Tipsy** | Leather gloves, wraps | After a potion, 25% more damage for 5 turns | Belts, Alchemists |
| 61 | **Festering** | Rings | +20% damage to poisoned or bleeding enemies | Venomous, Twisting, Poisoned Blade |
| 62 | **Brittle** | Rings | +25% crit chance against slowed or frozen enemies | Frozen, frost spells and arrows |
| 63 | **Smouldering** | Capes | Burning enemies hit you 20% weaker | Fiery, fire spells, bombs |
| 64 | **Studious** | Amulets | After a weapon hit, your next spell costs 30% less | Kindled, Paladins |

## 7. Enchanting to +3

At **+3** the habit of a weapon gets stronger, so a better plain weapon is no longer an automatic swap. The extra damage from enchanting stays. Staves, wands and orbs can be enchanted with the Scroll of Enchant Weapon too. With an orb in your off hand, you choose which of the two gets it.

| # | Weapon | At +3 |
|---|---|---|
| 65 | **Dagger** | 75% more damage to unaware enemies instead of 50% |
| 66 | **Sword** | The free hit also has +15% crit chance |
| 67 | **Axe** | Enemies beside the target take 45% |
| 68 | **Mace** | Breaks 25% per hit, up to 75%. It still recovers after 2 turns |
| 69 | **Spear** | The enemy behind takes full damage |
| 70 | **Greatsword** | The hit on an approaching enemy is 40% instead of 25% |
| 71 | **Greataxe** | Leftover damage can carry on twice |
| 72 | **Warhammer** | Pushes 2 tiles, and hitting a wall or another enemy does 25% instead of 15% |
| 73 | **Shortbow** | The first two steps after a shot take half the time |
| 74 | **Hunting Bow** | Special arrows are 75% stronger |
| 75 | **Longbow** | 75% more damage to unhurt enemies |
| 76 | **Repeating Crossbow** | Holds 4 bolts |
| 77 | **Light Crossbow** | Pushes 3 tiles |
| 78 | **Heavy Crossbow** | Bolts lose only 10% per enemy |
| 79 | **Staff** | Focus gives 45% |
| 80 | **Wand** | Weave saves 45% |
| 81 | **Orb** | Harvest gives back three quarters |

If a weapon also has its own trait from part 4, the better number counts. They never add up.

## 8. Loot changes

| # | Change | From | To |
|---|---|---|---|
| 82 | **New bases in the loot** | 29 bases | 33. Spear as common as a sword, staff, wand and orb a little rarer. Every other base becomes about 15% rarer |
| 83 | **Which trait an Awakened item rolls** | All equally likely | 1 in 4 is difficult. For weapons, another 1 in 4 is the weapon's own trait |
| 84 | **Shared traits fit the weapon** | All equally likely | Elements twice as often on daggers and swords, Eager and Merciless on two-handed weapons, Hungry on axes |
| 85 | **Magic armour and shields** | Dungeon 20%, Crypts 24% | 14% and 17%. The rest becomes Awakened |
| 86 | **Magic rings, capes, belts, amulets** | Dungeon 76%, Crypts 71% | 60% and 56%. The rest becomes Awakened |
| 87 | **Opposed rings** | – | 1 in 3 Magic rings: double resistance to one element, and a weakness of half that size to its opposite. Embers (fire) against Winter (frost), Vipers (venom) against Storms (lightning) |
| 88 | **Crypts favour frost** | All elements equal | Half of all Magic items in the Crypts carry frost resistance. The Dungeon stays even |
| 89 | **Flawed legendaries** | 4 good stats, 5 from T5 | 1 in 3 has one more good stat and one bad one: a weakness or a lower attribute |
| 90 | **Fewer outdated plain pieces** | – | A plain piece below the floor's most common material is rolled again once |
| 91 | **Scroll of Transfer** | – | From floor 5, rare. Destroys an Awakened weapon, shield or armour piece and moves its trait onto a plain one that may carry it |

Changes 85 and 86 raise the Awakened items in a fully cleared Dungeon from about 16 to about 21. About 5 of those are difficult.

**Piercing** no longer rolls on Heavy Crossbows, because their habit already does it.

## 9. Everything around it

- **Pictures:** Spear, Staff, Wand and Orb need an icon and a drawing on the hero.
- **Texts:** every weapon shows its habit in its description, also on the floor and in the comparison. At +3 the text shows the stronger version.
- **On screen:** bolts left in a Repeating Crossbow, a ready Focus, a free sword hit and a broken Defense are visible.
- **Old saves** can't be continued, because a save replays every step and the loot has changed. This was wrong in the first version of the list.
- **Tests:** each habit and trait gets its own, and a fight simulation compares all weapons, so none is far ahead or useless.
- **Documents:** the game guide, ITEM_DESIGN.md and the changelog.

## 10. Not in this round

- The Undecided Room (draft C) and steadier enchant scrolls (draft D), as you decided
- New time traits, until the time mechanic is rebuilt
- Monsters that use weapon habits
- The special effects of Void, Heavenly and Demonic

## 11. Building order

Each step can be played by itself.

1. Habits for the 13 weapons and the Spear (1-14)
2. Staves, wands, orbs and Monk fists (15-26)
3. All new traits (27-64)
4. The +3 upgrades (65-81)
5. Loot changes (82-91)
6. Fight simulation, tuning and documents
