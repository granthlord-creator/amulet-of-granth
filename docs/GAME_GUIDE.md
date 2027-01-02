# The Amulet of Granth: full game guide

Every rule, formula and number in the game, taken from the current code and data files.

**Version:** 0.31, 28 December 2026. If balance numbers change later, this guide needs updating too.

**Contents:** 1 Basics · 2 Controls · 3 Turns and speed · 4 Attributes · 5 Dealing damage · 6 Taking damage · 7 Stealth · 8 Status effects · 9 Spells · 10 Bows · 11 Levels and perks · 12 Races · 13 Classes and abilities · 14 Monsters · 15 Floors and loot · 16 Items · 17 Spell list · 18 Time magic · 19 Things that don't work as described

**Rounding:** unless noted, every division rounds down. "a to b" means each value is equally likely.

## 1. Basics

- Fight down 15 floors of the Dungeon, beat Old Grumhold on the last one, and go on through the 10 floors of the Crypts. For now you win by beating Queen Ossaria on Crypts 10.
- Death is permanent, unless you start the run as Merciful (see Difficulty).
- Every window has an X in its top right corner. Clicking it does the same as Esc.

### Practice

New game offers a practice floor the first time, and it stays in the title menu. You play a ready-made level 4 Warrior in seven small rooms. A bubble points at the next thing to do and goes away once you have done it. If you fall, the room starts again with full health and Sands. Leaving a room early skips what is left in it. Practice is never saved and gives your real heroes nothing.

### Name

You can name your hero while creating them, with up to 14 letters. Click the box at the top left or press Tab until it lights up. The name is optional and changes nothing in the game.

Every race and class together have their own title, so an orc warrior called Grumbold becomes Grumbold the Warchief. Without a name, the hero is simply The Warchief. The titles are in `src/aog/data/titles.json`.

### Difficulty

You choose this next to your race and class. It is saved with the run and can't be changed later.

| Difficulty | When you die |
|---|---|
| **Final death** (default) | The run is over, even if you still hold Time Sands. |
| **Merciful** | You may spend all the Time Sands you hold (at least 1) to go back 3 turns for each. |

Dying in a boss fight is final on both.

### Auto-explore and items

Auto-explore and automatic pickup ignore items you dropped yourself, until you pick them up by hand. They also ignore Poison and Sloth potions and Noise scrolls once you know what they are. Alchemists still collect bad potions, because Distill turns them into Healing.
- You see about 8 tiles. Walls, pillars and fog block sight.
- Floors stay as you left them. All 15 are created when the run starts.

## 2. Controls

| Key | Action |
|---|---|
| W A S D, arrows, numpad | Move, or attack by walking into an enemy |
| Q E Z C | Move diagonally |
| Space | Attack the nearest enemy, or aim and shoot a bow |
| F | Use your weapon: strike at full reach without stepping, or aim a bow |
| X | Look around: move the cursor, Tab jumps, Enter walks there |
| O | Explore automatically |
| . or numpad 5 | Wait one turn |
| T | Rest: spend 1 Dream Sand for full health and mana |
| G or , | Pick up |
| Shift+Enter | On the death or victory screen: same hero, new dungeon |
| Enter | Take the stairs, pray, or trade with the merchant beside you. Anywhere else: walk to the stairs down once you have seen them |
| 1 2 3 | Class abilities |
| 4 to 0 | Spells and shooting |
| R | Rewind: 1 Time Sand for up to 3 turns, one per press |
| Tab (hold) | Foresee the future |
| I | Character and bag |
| Shift+Q, Shift+R | Drink a potion, read a scroll or tome |
| Shift+W, Shift+D | Wear or wield, drop |
| M | Spellbook |
| V | Large map |
| Shift+V | Travel to a floor you know |
| Alt | Hold to name the items on the floor |
| F1 | Help |
| Ctrl+S | Save. The game also saves by itself on every floor you reach |
| Esc | Pause and settings |

These are the default keys. Esc > Settings > Change keys puts any of them somewhere else, with or without Shift.

**Without the mouse:** in the bag, the arrow keys move from item to item and to the Sort button, and Enter opens a menu of what you can do. Pressing an item's letter opens the same menu. In the spellbook, a spell's letter or Enter puts it on the hotbar. While aiming, blinking or on the large map, the movement keys move a cursor (Shift: five tiles), Tab jumps to the next target and Enter confirms. Space takes the nearest enemy if you haven't moved the cursor.

Click an explored spot on the minimap or the large map to walk there. Every automatic walk stops when a new enemy comes into view.

**Travel:** the boot button under the minimap or Shift+V lists every floor you have visited, with the altars and merchants you have seen there. Click a floor to go to the stairs where you would arrive, or click an altar or merchant to go right there. Point at a merchant to see how many of the goods you could afford.

- The way is really walked, over ground you have explored, but almost instantly. It takes as many turns as walking it yourself.
- You stop when a new enemy comes into view, even one that hasn't noticed you. Travel again to go on.
- You can't set out in a boss fight, with an enemy in sight that is after you, or while poisoned, bleeding or burning.
- **Back to where you were** leads to the place where your last trip began. The game forgets that place when you close it.
- A floor says "No known way" when you have only reached it past unexplored ground.

A small blue diamond on the bag button means that you carry something new. The same sign marks the item in the bag, until you point at it or close the bag.

The **Sort** button in the bag groups gear, potions, scrolls and tomes, and takes no time. **Shift-click** an item to drop it, with its whole stack, or drag it onto **Drop**. Point at an item in the bag and press **Delete**, or drag it onto **Destroy**, to get rid of it for good. Special and enchanted gear asks for a second click first. All of this is free, except for dropping something you wear. Point at gear on the floor to compare it with what you wear. Rest the mouse on a description to have words like Bleed or Backstab explained.

**Character animations** in the settings makes the hero and every monster walk, swing, shoot, cast and fall. Most abilities have a move of their own. It only changes the picture, never the rules, and a new action always cuts the old move short. Switch it off for still figures.

The settings also hold three volumes, the animation speed, the pace of auto-explore and of click-to-walk (Slow, Normal, Fast or Instant), the lighting, screen shake, large text and the rewind reminder. Lighting can be Full, Steady (no flicker or flashes) or Off (the plain picture, which is also the fastest). During a run they offer **auto-pickup** for potions, scrolls, tomes, ammunition and gear. Picking up still costs its normal turn, so it waits while an enemy is in view, and it skips things you dropped yourself.

## 3. Turns and speed

One turn is 100 time units.

```
move time   = 1000 / Speed                 (Speed 10 = 100 units = 1 turn)
attack time = move time x weapon swing %   (a 150% weapon at Speed 10 takes 1.5 turns)
```

- Your Speed can't drop below 3. With two weapons, the slower one sets your swing time.
- Monsters save up time while you act and spend it on moves and attacks, so a Speed 16 dog acts 1.6 times per turn.
- Cooldowns, poison, buffs and noticing rolls all count whole turns, not actions.
- Using an item takes one move. Rearranging the bag, swapping slots, dropping items, raising a stat and changing hotbar spells are free.

## 4. Attributes

| Attribute | What each point gives |
|---|---|
| Strength | +3% melee damage, and +1 weapon damage per 8 points |
| Vitality | +2 max health |
| Dexterity | +1% crit, +1.5% dodge, +1 stealth, +3% bow damage (+2% crossbow) |
| Intelligence | +5% spell and ability damage, +3 max mana, slightly faster mana, fewer failed spells |
| Speed | Shorter moves and attacks |

```
max health = (10 + 2 x Vitality + 2 x (Level - 1) + gear) x (100% + health bonuses)
max mana   = 6 + 3 x Intelligence + 2 x (Level - 1)
mana/turn  = (6 + Intelligence + Level / 2) / 100
crit %     = 5 + Dexterity + bonuses                         (max 50)
dodge %    = 1.5 x Dexterity (this part max 40) + bonuses
regen      = 1 health every 20 / (1 + regeneration) turns    (fastest: every 4)
```

Natural healing only works **up to half of your max health**, and stops while you are poisoned, bleeding, burning or raging. Regeneration gear and perks make it faster, but don't raise that limit. Potions, lifesteal and spells can heal you fully.

**Resting** takes one turn and 1 Dream Sand, and recovers all your health and mana. You can't rest with an enemy in view, or while you are poisoned, bleeding or burning.

## 5. Dealing damage

### Melee

```
1. weapon  = best weapon attack + half of the second weapon's attack
             each includes its own enchantment (+1 to +5); bare hands = 1
             Might potion: +3
2. base    = (weapon + Strength / 8) x (100 + 3 x Strength) / 100
             Halfling with a two-handed weapon: x 60%
3. roll    = base + (0 to 2)
4. boosted = roll x ability multiplier x boosts
5. hit     = boosted x 50 / (50 + enemy Defense)      (rounded, at least 1)
6. crit    = hit x 200%, elemental x 200%   (Orc: 250%, backstab: 125%)
7. TOTAL   = hit + elemental
```

Elemental damage ignores Defense and isn't raised by step 4.

**Boosts** all multiply together:

| Boost | Multiplier |
|---|---|
| Damage bonuses | 1 + sum of: Blood Pact 40%, Heavy Hands perk 10% |
| Fury (Berserker) | 1 + half the percent of health missing (at 60% missing: x1.3). Rampage counts it double, Grudge adds half again, and the bonus stops at x1.9 |
| Backstab (Rogue) | x3 on an unaware enemy, also with Kunai and arrows. Each backstab perk adds 1 more |
| Weapon habit | See Weapon habits in section 16 |
| Holy (Paladin) | x1.25 against undead and cultists (x1.5 with Zealot) |
| Opening blow (Warrior) | x1.5 on the first hit after Switch |
| Run-up (Minotaur) | x1.5 after 3 steps straight at the enemy |
| Hexed target | x1.3 |

**Ability multipliers:** Cleave 1.25 with a two-handed weapon, otherwise 1.

**Daggers and fists** use Dexterity instead of Strength: base = weapon x (200 + 3 x Dexterity) / 200, without the flat bonus.

**Monk fists** replace the weapon when you hold no weapon and wear no body armour: weapon = 2, plus wraps and perks. They swing at 80% and give +2 Speed and +10% dodge. What you wear on your hands gives them a habit, see section 16.

**Elemental damage** is the sum of gear with elemental damage, plus the element on each piece:

| Element | Effect on each melee hit |
|---|---|
| Fire | +3 damage |
| Frost | +1 damage, and the enemy loses half a move |
| Venom | +1 damage, and adds 2 poison for 4 turns (stacks) |
| Storm | +1 damage, and a 25% chance of 6 more |

**Starting damage of each class** (human, level 1):

| Class | Weapon | Str or Dex | Base | Damage | Against a goblin (Defense 5) |
|---|---|---|---|---|---|
| Warrior | 3 | 10 | (3 + 1) x 130% = 5 | 5 to 7 | 5 to 6 |
| Rogue | 3 | 12 Dex | 3 x 118% = 3 | 3 to 5 | 3 to 5 |
| Berserker | 3 | 12 | (3 + 1) x 136% = 5 | 5 to 7 | 5 to 6 |
| Paladin | 4 | 8 | (4 + 1) x 124% = 6 | 6 to 8 | 5 to 7 |
| Monk | 3 | 10 Dex | 3 x 115% = 3 | 3 to 5 | 3 to 5 |
| Ranger, one shot | 3 | 11 Dex | 3 x 133% = 3 | 3 to 5 | 3 to 5 |
| Alchemist | 2 | 7 Dex | 2 x 110% = 2 | 2 to 4 | 2 to 4 |
| Blood Warlock | 2 | 5 | (2 + 0) x 115% = 2 | 2 to 4 | 2 to 4 |
| Elementalist | 2 | 4 | (2 + 0) x 112% = 2 | 2 to 4 | 2 to 4 |

**Worked example.** A human Rogue backstabs a floor 1 skeleton (Defense 18, which blocks 26%). Base 3, roll 3 to 5, x3 = 9 to 15, and 74% of that = **7 to 11**. A crit adds 25%: 8 to 13. The skeleton has 18 health.

### Spells and abilities

```
spell % = 100 + 5 x Intelligence + 3 x (Level - 1) + robe and cowl + elemental perks (15 or 20 each)
damage  = power x spell % / 100, then x boosts
```

- Spells ignore Defense, never miss once they connect, and can't crit or backstab. All the other boosts apply.
- They don't trigger lifesteal. Drain spells heal by their own percentage.
- The same percentage raises damage over time, shields and healing from spells.
- Walls stop every area: spells, bombs, clouds, Holy Ground and exploding ammo. A blast fills the room it goes off in and flows around pillars, but never reaches through a wall. The aiming marks show exactly which tiles it hits.
- Ability power: Bomb 8 plus perks, Blood Curse 1 each turn, Blood Harvest 5, 7 or 9 with 1, 2 or 3 cursed, plus the blood you owe.

Example: Intelligence 10 at level 1 gives 150%, so Firebolt does 10 x 1.5 = **15**.

### Lifesteal

```
health gained = total damage x lifesteal % / 100
```

It works on melee hits and arrows. Fractions are saved between hits: at 5%, a 6-damage hit stores 0.3 health, and you heal 1 once a full point has built up. The stored part is lost at full health.

### Thorns and Headbutt

Thorns hurt a monster that hits you, ignoring its Defense. The Minotaur's Headbutt has a 30% chance to add (4 + Strength / 8) x (100 + 3 x Strength)% damage. Neither works if the attack missed.

## 6. Taking damage

A monster's melee attack is checked in this order:

```
1. Flowing Water (Monk): the first attack each turn is turned away, or two with Still Water. After an Empty Step, whoever took your place is hit
2. Luck (Halfling 12%), then dodge %, then block % (from your shield, plus your class and perks)
3. damage = attack + (0 to 2);  5% chance to crit: x2
4. physical part:  x 50 / (50 + your Defense)
5. elemental part: x (100 - resistance %)          (half of the blow, if the monster has an element)
6. Brace: x 60% with a shield, x 80% without;  Holy Ground: x 75%;  Gargoyle's stillness: x 70%   (at least 1)
7. Pressure Point: x 50%;  Stone Breaker: x 75%   (at least 1)
8. your shield points absorb what is left
```

Enemy arrows can't be dodged by chance, but **a shield can block them and Defense softens them**. Enemy spells ignore Defense, dodge and block, so step aside. Resistances, Brace, Holy Ground and shields still protect you. Fire resistance also weakens burning, and poison and bleeding resistance weaken spells that poison or bleed. Their damage is power x (100 + 8 x (Floor - 1))%.

Shots wait for one of your actions before they fly. Red tiles are hit next turn, orange ones later.

**Defense** = armour and shields + 3 for each of their enchantments + perks + buffs. A belt or cape gives +1 for each enchantment and never more than 3 in all. Rings and amulets give no Defense. A Gargoyle also gets 5 + Level.

| Defense | 5 | 10 | 25 | 50 | 100 | 150 and more |
|---|---|---|---|---|---|---|
| Physical damage blocked | 9% | 17% | 33% | 50% | 67% | 75% |

Below 0, which Rampage can cause, you take more damage instead.

**Resistances** cover Fire, Frost, Lightning and Venom (which includes all poison). Traits and gear add up to **at most 75%**. A race or perk that makes you immune ignores that limit, but items never can. Negative numbers are weaknesses.

## 7. Stealth

### Your stealth score

```
stealth = Dexterity + class + race + perks + gear - 8 x heavy pieces (4 for Elven) - 8 for a loud weapon     (-50 to 90)
```

| Source | Stealth |
|---|---|
| Rogue | +10 |
| Monk, Blood Warlock | +5 |
| Warrior, Paladin, Berserker, Alchemist | -10 |
| Shadow Kin perk (Halfling Rogue) | +10 |
| Shadow Skin mutation | +15 |
| Leather body armour | +6 |
| Leather hood or boots | +3 each |
| Ring of Shadows | +8 |
| Shroud of Smoke | +10 |
| Each heavy armour piece | -8 |
| Greatsword, greataxe, warhammer or heavy crossbow | -8 |

Loud heroes start below zero, so quiet gear first has to pay off that debt.

### Chance to be noticed

Each unaware monster you can see rolls once per turn:

```
chance % = perception x (100 - 0.6 x stealth)% x distance factor + suspicion
distance factor = 30% + 70% x (9 - distance) / 8
```

- **Perception** belongs to the monster (table below).
- **Suspicion** starts at 0. After each turn a monster can see you without noticing, it grows by perception x 50% x (100 - stealth)%. It drops by 15 for each turn out of sight. The closed eye turns from blue to orange as it grows.
- **Stealth** removes at most 54% of the first chance, at the 90 cap, and slows suspicion by up to 90%.
- **Distance factor** is 100% next to the monster, 65% at 5 tiles and 39% at 8.
- The chance is zero while you are out of sight.

**Worked example.** A Halfling Rogue has 15 Dexterity + 10 = 25 stealth. A goblin has 60 perception. At 4 tiles: 60 x 85% x 73.75% = **38%** on the first turn, and 22 more for every turn it keeps looking.

First-turn chance at 1 / 4 / 8 tiles, and how often you reach the monster unseen from 8 tiles away (200 simulated walks each). The last hero is level 20 and wears Shadow Leathers, Ring of Shadows and Shroud of Smoke:

| Monster | Perception | Halfling Rogue, level 1 (25) | reaches | Human Paladin, level 1 (-7) | reaches | Halfling Rogue, late game (72) | reaches |
|---|---|---|---|---|---|---|---|
| Giant Rat | 20 | 17% / 13% / 7% | 19% | 21% / 15% / 8% | 0% | 11% / 8% / 4% | 43% |
| Goblin | 60 | 51% / 38% / 20% | 0% | 63% / 46% / 24% | 0% | 34% / 25% / 13% | 6% |
| Ash Cultist | 60 | 51% / 38% / 20% | 0% | 63% / 46% / 24% | 0% | 34% / 25% / 13% | 6% |
| Skeleton | 50 | 42% / 31% / 16% | 0% | 52% / 38% / 20% | 0% | 28% / 21% / 11% | 10% |
| Hunting Dog | 100 | 85% / 63% / 33% | 0% | 100% / 77% / 40% | 0% | 57% / 42% / 22% | 0% |
| Deathadder | 75 | 64% / 47% / 25% | 0% | 78% / 58% / 30% | 0% | 43% / 31% / 17% | 3% |
| The Hunter | 95 | 81% / 60% / 31% | 0% | 99% / 73% / 38% | 0% | 54% / 40% / 21% | 0% |
| Rime Wolf | 90 | 76% / 56% / 30% | 0% | 94% / 69% / 36% | 0% | 51% / 38% / 20% | 0% |
| Skeleton Archer | 22 | 9 to 11 | 6 | 9 | 65 | 15 | – | undead | casts Bone Arrow (75% a turn within 7 tiles) |
| Bone Priest | 26 | 4 to 6 | 6 | 9 | 60 | 18 | – | undead | rings a handbell, sends out waves of cold |
| Ghoul | 46 | 10 to 12 | 6 | 10 | 60 | 24 | – | undead | sleeps in coffins, eats bodies |
| Undead Wolf | 20 | 7 to 9 | 0 | 13 | 85 | 9 | – | undead, beast | howls |
| Frost Wraith | 24 | 15 to 17 | 0 | 10 | 80 | 20 | Frost | undead | walks through walls |
| Crypt Guardian | 80 | 7 to 9 | 36 | 6 | 45 | 40 | – | undead | guards others |
| Grave Robber | 30 | 8 to 10 | 6 | 12 (9 with loot) | 70 | 15 | – | – | steals, always leaves gear |
| Risen Orc | 22 | 6 to 8 | 6 | 8 | 50 | – | – | undead | starts at half health |
| Risen Troll | 46 | 11 to 13 | 10 | 6 | 50 | – | – | undead | starts at half health |
| Goblin Archer | 75 | 64% / 47% / 25% | 0% | 78% / 58% / 30% | 0% | 43% / 31% / 17% | 3% |
| Bog Witch | 65 | 55% / 41% / 21% | 0% | 68% / 50% / 26% | 0% | 37% / 27% / 14% | 4% |
| Cult Pyromancer | 65 | 55% / 41% / 21% | 0% | 68% / 50% / 26% | 0% | 37% / 27% / 14% | 4% |
| Frost Shaman | 70 | 60% / 44% / 23% | 0% | 73% / 54% / 28% | 0% | 40% / 29% / 15% | 3% |
| Storm Caller | 75 | 64% / 47% / 25% | 0% | 78% / 58% / 30% | 0% | 43% / 31% / 17% | 3% |

### After you are noticed

- The monster chases you to the last place it saw you. If it gets there and can't see you, it becomes unaware again. A Halfling is forgotten after 2 turns out of sight, except by bosses.
- Hitting, hexing or frightening a monster makes it aware. A Scroll of Noise alerts the whole floor.
- One monster noticing you does **not** alert the others, unless it is a Hunting Dog that gets to bark or a coward that reaches a friend. See Behaviours in section 14.
- While you or a monster stand in fog, that monster can't notice you.
- A closed eye marks unaware monsters. Point at one to see its exact chance.

### Backstab

Only Rogues backstab, with melee weapons, arrows or Kunai. The target must be unaware.

An enemy that survives a backstab stays wary for good: later backstabs on it get half the bonus, so x2 instead of x3.

A crit on a backstab adds only 25% damage, for everyone. Bonuses to crit damage don't change that.

## 8. Status effects

| Effect | On you | On monsters |
|---|---|---|
| Poison | Half the bite's strength each turn for 5 turns; a second bite can double it, more bites only keep it going | Venom: +2 per hit, 4 turns |
| Bleeding | 4% of max health per stack each turn, 6 turns, up to 4 stacks | 2 per stack each turn |
| Burning and spell effects | Power each turn; the strongest one counts unless it stacks | The same |
| Slowed, frozen or rooted | -4 Speed | Slowed: -40% speed. Frozen: can't act. Rooted: can't move |
| Afraid | – | Runs away for 5 turns |
| Blinded | – | Can't shoot, cast or find you, but still hits you if you stand next to it |
| Hexed | – | Takes 30% more damage |

**Your buffs:**

| Buff | Default turns | Effect |
|---|---|---|
| Hasted | 15 | +5 Speed |
| Slowed | 10 | -4 Speed |
| Mighty | 20 | +3 weapon damage |
| Stoneskin | 20 | +12 Defense |
| Rampaging | 10 | Fury counts double, -9 Defense, kills give a free move, no scrolls or healing over time |
| Unstoppable | waits | Your next step or attack takes no time |
| Braced | 5 | 40% less damage |
| Rooted to the spot | 5 | 20% less damage; can't be pushed, pulled or stunned |
| Ready to surprise | waits | Next hit deals 50% more |
| Flowing like water | 3 | The first attack each turn turns back |
| Seeing an opening | waits | Next hit is a crit |
| Still as stone | until you act | 30% less damage |
| Poison-bladed | waits | Next melee hit poisons |
| Stone-warded | 15 | +15 Defense |
| Earth-strong | 15 | +4 Str |
| Mountain-hearted | 20 | +9 Defense |
| Granite | 10 | -3 Spd, +30 Defense, +4 thorns |
| Blood-pacted | 10 | +40% damage |
| Bloodstone-skinned | 12 | +24 Defense, +4 thorns, +4% lifesteal |
| Thornrot-hided | 12 | +9 Defense, +6 thorns |
| Magma-shelled | 12 | +18 Defense, +5 thorns |
| Thunder-warded | 12 | +15 Defense, +6 thorns |
| Glacier-shelled | 14 | +24 Defense |

Spells can set their own duration.

## 9. Spells

```
fail % = 10 x missing Intelligence + what is left of the burden     (max 95)
burden left = burden of your gear - 2 x Strength
needed Intelligence: tier 1 = 8 to 12, tier 2 = 15 to 20, tier 3 = 24 to 30 (each spell has its own number, see the spell list)
```

- Every piece of armour has a burden, whatever its material:

| Leather | Burden | Metal | Burden | Shield | Burden |
|---|---|---|---|---|---|
| Jerkin | 12 | Chainmail | 30 | Buckler | 8 |
| Hood, Gloves, Boots | 4 each | Plate | 40 | Kite Shield | 14 |
| | | Helm, Gauntlets, Greaves | 10 each | Tower Shield | 22 |

- Cloth has no burden. Example: Plate with Helm, Gauntlets and Greaves is 70. With 15 Strength, 40% is left. Extra Intelligence does not help.
- Monsters that know the same spells use their own, shorter cooldowns.
- A failed cast costs the turn and the mana or blood, but the spell has no cooldown.
- Blood spells cost a percentage of max health and can't be cast if they would kill you.
- Read a tome to learn a spell. Eight fit on the hotbar, on Shift and 1 to 8.
- Two-school spells need a known spell from each school. They are never learned for free: you have to find the tome.
- Monsters never fail.

## 10. Bows and crossbows

```
power  = (launcher + enchantment + ammo) x (100 + 3 x Dexterity) / 100     (crossbow: 2 x)
damage = (power + (0 to 2)) x boosts x 50 / (50 + Defense x (100 - pierce %))      (at least 1)
crit   = damage x 200%        (backstab: 125%)
```

- Backstab, Fury, holy damage and lifesteal all work. Your gear's elemental damage does not.
- Range is limited by the weapon's reach and by your sight of about 8 tiles.
- A Ranger's shots deal 10% more for each tile past 3, up to 50%, and 40% less at an enemy next to them.
- Shots can miss if the target walks out of the way.
- Exploding ammo hits a 3x3 area for a fixed amount.
- Each bow and crossbow has a habit, see section 16. A Repeating Crossbow holds 3 bolts. Then reloading takes a turn, and it also reloads after 2 turns without a shot.

## 11. Levels and perks

```
XP for next level = 9 x Level^1.6
XP from a kill    = monster XP, the same on every floor              (Human: +10%)
```

Each level gives +2 max health and one point. You choose where it goes: Strength, Vitality, Dexterity or Intelligence. Each card shows what would change. The choice is free, final and saved, and rewinding past the level-up takes it back. Speed can't be raised this way. The cap is level 40.

| Level | Total XP |
|---|---|
| 2 | 9 |
| 3 | 36 |
| 4 | 88 |
| 5 | 171 |
| 6 | 289 |
| 8 | 649 |
| 10 | 1,203 |
| 12 | 1,978 |
| 15 | 3,617 |
| 18 | 5,899 |
| 20 | 7,818 |
| 22 | 10,078 |
| 25 | 14,155 |
| 30 | 22,945 |
| 35 | 34,476 |
| 40 | 49,018 |

At levels 5, 10, 15 and 20 every class also picks one of two talents, and at levels 8 and 18 one of two upgrades for its [Echo](#your-echo). The talents are listed under [Classes and abilities](#13-classes-and-abilities). The game waits until you choose.

### Perks

**Perks are switched off for now.** They will come from the bosses at the end of each branch. This is the list as it stands.

| Perk | Effect | Who |
|---|---|---|
| Toughness | +15% max health | Anyone |
| Brute | +2 Strength | Anyone |
| Hardy | +2 Vitality | Anyone |
| Nimble | +2 Dexterity | Anyone |
| Scholar | +2 Intelligence | Anyone |
| Fleet Foot | +1 Speed | Anyone |
| Keen Edge | +6% crit chance | Anyone |
| Iron Skin | +6 defense | Anyone |
| Evasion | +6% dodge | Anyone |
| Pocket Hourglass | +1 Time Sand | Anyone |
| Regenerator | Heal over time twice as fast, up to half health | Anyone |
| Thick Blood | Poison and bleeding are 40% weaker | Anyone |
| Vampiric Touch | Steal 2% of melee damage as health | Anyone |
| Spiked Hide | Melee attackers take 2 damage | Anyone |
| Elemental Attunement | Spells, abilities and elemental gear deal 15% more | Anyone |
| Heavy Hands | +10% damage | Anyone |
| Deadly Crits | Crits deal +40% damage | Anyone |
| Fire Ward | Take 35% less fire damage | Anyone |
| Frost Ward | Take 35% less frost damage | Anyone |
| Storm Ward | Take 35% less lightning damage | Anyone |
| Quick Study | +15% experience | Anyone |
| Versatile | +1 to every attribute | Human |
| Elven Eyes | +6% crit, recognise 25% more items | Elf |
| Mountain Heart | +20% health, poison immunity | Dwarf |
| Blood Frenzy | Crits deal another +50% damage | Orc |
| Lucky Charm | Another 8% of hits on you miss | Halfling |
| Bull Rush | Headbutt 20% more often | Minotaur |
| Night Hunger | Steal another 3% of damage as health | Vampire |
| Infernal Core | Magic and elemental gear deal 20% more, fire immunity | Ashborn |
| Granite Body | +9 defense | Gargoyle |
| Shield Master | Block 15% more often with a shield | Warrior, Paladin |
| Assassin | Backstabs deal 4x instead of 3x | Rogue |
| Unstoppable | Fury grows 50% faster | Berserker |
| Zealot | +25% more damage to undead and cultists | Paladin |
| Iron Fist | Fists hit 3 harder | Monk |
| Sharpshooter | Long shots deal another 3% for each tile past 3 | Ranger |
| Potent Brews | Potions 25% stronger, bombs hit 3 harder | Alchemist |
| Crimson Pact | Spells cost 30% less blood, +2% lifesteal | Blood Warlock |
| Blood Moon | spells cost half, +3% lifesteal | Vampire + Blood Warlock |
| Living Statue | +9 defense, fists hit 2 harder | Gargoyle + Monk |
| Deathless Fury | Relentless twice per floor | Orc + Berserker |
| Shadow Kin | +10 Stealth, 4x backstabs | Halfling + Rogue |
| Poison Brewer | poison immunity, bombs hit 4 harder | Dwarf + Alchemist |
| Hellforged | fire immunity, +25% holy damage | Ashborn + Paladin |
| Iron Hide | +9 defense, 10% more blocks | Dwarf + Warrior |

Two-part perks are always offered first when you qualify.

### Mutations (Ashborn: one at the start, then every 5 levels)

| Mutation | Effect |
|---|---|
| Demonic Horns | +2 Strength, but no helmet fits |
| Leathery Wings | +2 Speed, 10% less health |
| Ember Scales | +9 defense, -1 Dexterity |
| Venom Fangs | Your attacks poison |
| Third Eye | +6% crit, recognise 30% of items |
| Furnace Heart | Magic and elemental gear deal 20% more, 20% more frost damage taken |
| Thick Hide | +20% health, -1 Speed |
| Barbed Tail | Melee attackers take 3 damage |
| Shadow Skin | +15 Stealth |

## 12. Races

A race is what you are: only passive powers, no buttons.

### Human

Adaptable and ambitious. Good at everything, great at nothing.

- +10% experience
- Quick to act: class abilities recharge 20% faster
- *Drawback:* No resistances or special senses

### Elf

Graceful, keen-eyed and steeped in lore. **Attributes:** +2 Dex, +2 Int, -1 Vit.

- +5% crit, +Dex and +Int
- 25% chance to recognise a scroll or potion on pickup
- Keen eye: after a dodge, your next hit is a crit
- *Drawback:* 15% less health
- *Drawback:* Each heavy armour piece costs 5% dodge

### Dwarf

Stout, stubborn and at home in heavy steel. **Attributes:** +2 Vit, +1 Str, -1 Spd, -1 Dex.

- Poison and venom do half as much
- Heavy armour never slows you down
- Senses treasure: the minimap shows every item on the floor
- *Drawback:* -1 Speed
- *Drawback:* Teleport and Blink scrolls fail half the time

### Orc

Savage, hard to kill, not much of a reader. **Attributes:** +3 Str, +1 Vit, -3 Int.

- Relentless: once per floor, a killing blow leaves you at 1 HP
- Crits deal +50% damage
- *Drawback:* Very low Intelligence
- *Drawback:* Misreads 20% of scrolls

### Halfling

Small, slippery and outrageously lucky. **Attributes:** +3 Dex, -2 Str.

- Lucky: 12% of hits on you miss anyway
- Small and quick: enemies out of sight soon lose track of you
- *Drawback:* -2 Strength
- *Drawback:* Two-handed weapons do 40% less damage

### Minotaur

A wall of muscle with horns to match. **Attributes:** +3 Str, +2 Vit, -3 Int, -2 Dex.

- Headbutt: 30% chance to strike back when hit
- +Str and +Vit
- Horns first: walk 3 tiles straight at an enemy for +50% damage on that hit
- *Drawback:* Horns: cannot wear helmets
- *Drawback:* Low Int and Dex

### Vampire

Undying hunger. Heals by feeding, burns in fire. **Attributes:** +1 Str, +1 Dex.

- Steals 5% of melee damage as health
- Immune to poison and bleeding
- *Drawback:* Healing potions work half as well
- *Drawback:* Takes 50% more fire damage

### Ashborn

Demon-blooded. Every few levels the blood changes you. **Attributes:** +2 Int, +1 Str.

- Resists fire
- A random demonic mutation at the start and every 5 levels
- Burning blood: 20% chance to set melee attackers on fire
- *Drawback:* Takes 30% more frost damage
- *Drawback:* Some mutations have a cost

### Gargoyle

Living stone. Slow, hard, and nearly unbreakable. **Attributes:** +1 Vit, -1 Spd.

- Stone skin: armour that grows with your level
- Immune to poison and bleeding
- Still as stone: wait a turn to take 30% less damage until you act
- *Drawback:* -1 Speed and 20% less health
- *Drawback:* Frost cracks stone: 30% more frost damage

## 13. Classes and abilities

A class is what you do. Every class has two abilities that no other class can get. The Warrior's Switch comes on top, because it only changes what the other two do.

| Class | Str | Vit | Dex | Int | Spd | Health | Mana | Defense | Stealth |
|---|---|---|---|---|---|---|---|---|---|
| Warrior | 10 | 10 | 4 | 1 | 10 | 30 | 9 | 6 | 0 |
| Rogue | 5 | 6 | 12 | 3 | 12 | 19 | 15 | 4 | 28 |
| Berserker | 12 | 9 | 5 | 0 | 10 | 28 | 6 | 4 | 1 |
| Paladin | 8 | 9 | 3 | 5 | 10 | 28 | 21 | 6 | -1 |
| Monk | 6 | 7 | 10 | 3 | 11 | 24 | 17 | 4 | 15 |
| Ranger | 5 | 7 | 11 | 3 | 10 | 24 | 15 | 4 | 17 |
| Alchemist | 4 | 6 | 7 | 9 | 10 | 19 | 33 | 2 | -3 |
| Blood Warlock | 5 | 6 | 5 | 10 | 10 | 19 | 0 | 2 | 10 |
| Elementalist | 4 | 6 | 6 | 10 | 10 | 19 | 36 | 2 | 6 |

Values are for a human at level 1 with starting gear.

**Weaknesses that several classes share:**

- **Inaccurate:** 25% of bow and crossbow shots miss. A missed shot still alerts its target.
- **Frail:** 1.5 health per Vitality instead of 2.
- **Loud:** -10 Stealth.

### Warrior

Weapon master who switches weapons mid-fight.

- Carries two sets of weapons
- +15% to block a hit with a shield
- *Drawback:* 25% of bow and crossbow shots miss
- *Drawback:* Loud: -10 Stealth
- **Abilities:** Cleave, Brace, Switch
- **Starts with:** Rusty Sword, Rusty Buckler, Worn Jerkin, Rusty Greatsword (second set)

| Level | Pick one | |
|---|---|---|
| 5 | **Weapon Throw** (ability) | **Lunge** (ability) |
| 10 | **Rhythm:** Cleave and Shield Bash make Switch ready again | **Sunder:** Cleave and Shield Bash halve Defense for 4 turns |
| 15 | **Execute** (ability) | **Disarm** (ability) |
| 20 | **Zwerchhau:** for the first 4 turns of Brace, you hit back every enemy that hits you in melee, once per enemy each turn. Blocked hits count too | **Follow-Up:** after a Switch, your first two hits deal 50% more, instead of one |

### Rogue

Fragile but slippery. Strikes once, then runs.

- Triple damage on enemies that have not noticed you
- Quiet: +10 Stealth
- *Drawback:* Frail: a quarter less health from Vitality
- *Drawback:* Two-handed weapons do 40% less damage
- **Abilities:** Kunai, Poisoned Blade
- **Starts with:** Rusty Dagger, Rusty Dagger, Worn Jerkin

| Level | Choose one | or the other |
|---|---|---|
| 5 | **Smoke Bomb** (ability) | **Caltrops** (ability) |
| 10 | **Coated Kunai:** Poisoned Blade also works on your next Kunai | **Cruel Venom:** when an enemy dies with your poison in it, Poisoned Blade is ready again |
| 15 | **Shadowstep** (ability) | **Decoy** (ability) |
| 20 | **Unseen:** killing an enemy that hasn't noticed you hides you for 3 turns | **Spreading Venom:** when an enemy dies with your poison in it, the poison jumps once to the nearest enemy within 3 tiles |

Coated Kunai and Cruel Venom also make the poison ignore half of an enemy's poison resistance.

### Berserker

The closer to death, the harder the blows.

- Fury: +0.5% damage for every 1% of health missing
- *Drawback:* Cannot use shields
- *Drawback:* 25% of bow and crossbow shots miss
- *Drawback:* Loud: -10 Stealth
- **Abilities:** Rampage, Blood Call
- **Starts with:** Rusty Axe, Worn Jerkin

| Level | Choose one |
|---|---|
| 5 | **Leap** or **Skullsplitter** |
| 10 | **Red Mist:** every kill makes Rampage last 1 turn longer, up to 15 turns in total. **Come and Die:** enemies that answer Blood Call have half Defense as long as it lasts |
| 15 | **Rend** or **Shrug Off** |
| 20 | **Old Wounds:** Fury counts your lowest health from the last 10 turns. **Grudge:** Fury is 50% stronger while exactly one enemy is next to you |

### Paladin

Holy warrior who makes a stand on blessed ground.

- +25% damage to undead and cultists
- Resists Fire and Frost
- +5% to block a hit with a shield
- *Drawback:* Poison breaks the oath: no Holy Ground on that floor
- *Drawback:* No Demonic weapons or lifesteal gear
- *Drawback:* 25% of bow and crossbow shots miss
- *Drawback:* Loud: -10 Stealth
- **Abilities:** Holy Ground, Aegis
- **Starts with:** Rusty Mace, Rusty Buckler, Worn Jerkin

| Level | Choose one |
|---|---|
| 5 | **Judgement** or **Lay on Hands** |
| 10 | **Wide Blessing:** Holy Ground covers 5x5 tiles. **Faithful Shield:** raising Aegis on your Holy Ground renews the ground to its full 8 turns |
| 15 | **Chains of Light** or **Shield of Faith** |
| 20 | **Crusade:** Holy Ground moves with you, but burns for half. **Sanctuary:** Holy Ground lasts until you leave it. It stops burning after 8 turns and starts to recharge when you leave |

### Ranger

Deadly from afar, in trouble up close.

- Long shot: shots deal 10% more for each tile past 3, up to 50% at 8 tiles
- Fletcher: with fewer than 20 arrows, you make up to 10 plain ones the first time you reach a floor. With a crossbow you make bolts
- *Drawback:* shots at an enemy next to you deal 40% less
- *Drawback:* melee weapons deal 25% less damage
- **Abilities:** Falcon, Disengage
- **Starts with:** Cracked Shortbow, 30 arrows, Worn Jerkin, Rusty Dagger (in the bag)

| Level | Choose one |
|---|---|
| 5 | **Volley** or **Pinning Shot** |
| 10 | **Keen Falcon:** your next shot at the falcon's target is a sure crit. **Light Feet:** Disengage also gives you +5 Speed for 3 turns |
| 15 | **Ricochet** or **Driving Shot** |
| 20 | **Eagle Eye:** you see and shoot 3 tiles farther, and enemies don't notice you from that far away. **Skirmisher:** your first shot after moving takes half the time, once every 3 turns |

### Monk

Bare fists, quick feet. Uses enemies against each other.

- Fast fists that grow with Dexterity, +2 Speed, +10% dodge
- Light on their feet: +5 Stealth
- *Drawback:* Loses every martial arts bonus while holding a weapon or wearing body armour
- **Abilities:** Throw, Flowing Water
- **Starts with:** Ragged Wraps, Ragged Sandals

| Level | Choose one |
|---|---|
| 5 | **Empty Step** or **Hundred Palms** |
| 10 | **Rolling Stone:** a thrown enemy knocks down everyone in its path for 50% damage, and they lose a turn. **Still Water:** Flowing Water turns back two attacks each turn |
| 15 | **Pressure Point** or **Stone Breaker** |
| 20 | **Crane Style:** once per turn, dodging a blow makes your next step or hit take no time. **Tiger Style:** each hit in a row on the same enemy deals 10% more, up to 50%. It resets when you hit someone else or go 2 turns without a hit |

### Alchemist

Drinks brews, throws them or distills them.

- Knows every potion from the start
- Potions work 50% better
- *Drawback:* Frail: a quarter less health from Vitality
- *Drawback:* Misreads 10% of scrolls
- *Drawback:* Coughs from the fumes: -10 Stealth
- **Abilities:** Bomb, Distill
- **Starts with:** Rusty Dagger, Ragged Robe, Potion of Healing, Potion of Poison, Potion of Might

| Level | Choose one |
|---|---|
| 5 | **Tar Flask** or **Mutagen** |
| 10 | **Strong Mixture:** a potion in your bombs lasts for 5 bombs instead of 3. **Fine Distilling:** Distill can make any potion you have already drunk, except Fortitude |
| 15 | **Acid Flask** or **Field Brew** |
| 20 | **Toxic Clouds:** bombs with Poison, Sloth, Stoneskin or Purity in them leave a cloud of it for 3 turns. **Long Brew:** Might and Stoneskin last three times as long when you drink them, and Haste twice, but only one works at a time |

### Blood Warlock

Borrows power from their own blood.

- Cursed enemies that die pay back health you spent
- Lurks in the dark: +5 Stealth
- *Drawback:* No mana: every spell costs health
- *Drawback:* Frail: a quarter less health from Vitality
- *Drawback:* Can't use Heavenly weapons
- **Abilities:** Blood Curse, Blood Harvest
- **Starts with:** Cracked Wand, Ragged Robe

| Level | Choose one |
|---|---|
| 5 | **Crimson Veil** or **Vein Rip** |
| 10 | **Shared Curse:** Blood Curse also curses one enemy next to the target, up to the limit of 3. **Heavy Curse:** if only one enemy is cursed, it bleeds three times as much |
| 15 | **Blood Terror** or **Share Wounds** |
| 20 | **Inheritance:** when a cursed enemy dies, the rest of its curse moves to the nearest enemy within 5 tiles. **Blood Price:** your spells hit 2% harder for each 1% of your maximum health that you owe, up to 50% |

### Elementalist

Picks two elements and makes them react.

- Elemental hits leave a mark. A different element makes it react
- A free attack at range from the start
- *Drawback:* Frail: a quarter less health from Vitality
- *Drawback:* Can't learn blood or poison spells
- **Abilities:** Elemental Bolt, Elemental Burst
- **Starts with:** Cracked Staff, Ragged Robe, Potion of Mana

**Two elements.** The run begins with a choice of two of the five elements. The abilities use them in turns: the next one is shown on their buttons. They move on to the next element after leaving a mark, but not after a reaction.

**Marks and reactions.** Every elemental hit of yours, also from spells of elements you did not pick, leaves a mark for 10 turns. A hit with a different element uses up the mark, and the second element decides what happens:

| Second element | Reaction | Elemental Burst also |
|---|---|---|
| Fire | Explodes: 4 power to the enemy and everyone next to it | burns (2 power, 3 turns) |
| Frost | Freezes for 1 turn | slows for 3 turns |
| Lightning | Jumps to the nearest other enemy within 3 tiles for 5 power | costs half a turn |
| Earth | Roots for 2 turns | roots for 2 turns |
| Wind | Gives the first mark to everyone next to the enemy | pushes 2 tiles away |

- An enemy reacts at most once per turn, and a reaction never causes another one.
- After a freeze or root an enemy can't be frozen or rooted by your elements for 4 turns. It is slowed for 2 turns instead, and so are bosses.
- Aiming a bolt or a spell says what it would do.

| Level | Choose one |
|---|---|
| 5 | **Elemental Wall** or **Absorb** |
| 10 | **Forked Bolt:** the Bolt also hits a second enemy up to 3 tiles from the first for half. **Quick Change:** every reaction makes Elemental Burst ready |
| 15 | **Prime** or **Conduit** |
| 20 | **Third Element:** pick one more element. **Devotion:** spells of your two elements cost a quarter less mana |

### All abilities

Humans recharge 20% faster, Kunai included.

| Ability | Who | Recharge | Effect |
|---|---|---|---|
| Cleave | Warrior | 5 | Hit every enemy next to you, for 125% with a two-handed weapon |
| Shield Bash | Warrior | 5 | Hit an enemy next to you, push it back and stun it |
| Brace | Warrior | 20 | For 5 turns take 40% less damage with a shield, or 20% less and stand too firm to be pushed or stunned |
| Switch | Warrior | 4 | Change to your other weapons in no time; your next hit deals 50% more |
| Weapon Throw | Warrior, level 5 | 8 | Hurl your weapon up to 5 tiles for 150% damage and draw your other set at once. Walk over the weapon to get it back |
| Lunge | Warrior, level 5 | 8 | Cross up to 3 tiles in a straight line and strike for 125% damage |
| Execute | Warrior, level 15 | 10 | Strike an enemy below a third of its health for 250% damage. A kill makes your other abilities ready |
| Disarm | Warrior, level 15 | 12 | An enemy next to you deals half damage and can't shoot for 5 turns, or 2 turns if it is a boss |
| Kunai | Rogue | 6 per Kunai | Throw one of three knives up to 5 tiles in half a turn. An enemy that hasn't noticed you takes triple damage |
| Poisoned Blade | Rogue | 15 | Your next melee hit poisons for 12 turns, and the poison hurts again with every step the enemy takes |
| Smoke Bomb | Rogue, level 5 | 20 | A 3x3 cloud up to 5 tiles away, or on yourself, for 4 turns. Enemies in it or behind it lose track of you |
| Caltrops | Rogue, level 5 | 12 | Spikes on a 3x3 area up to 5 tiles away for 8 turns. Every enemy step onto them deals 50% damage |
| Shadowstep | Rogue, level 15 | 10 | Appear behind an enemy up to 5 tiles away. This doesn't hide you |
| Decoy | Rogue, level 15 | 20 | Put a dummy next to you. Enemies that are fighting you attack it for 4 turns, or 2 turns if it is a boss |
| Rampage | Berserker | 30 | For 10 turns Fury counts double and every kill makes your next step or attack free, but you have 9 less Defense and can't read scrolls. It starts to recharge when it ends |
| Blood Call | Berserker | 20 | Every enemy within 5 tiles must come and fight you up close for 4 turns |
| Leap | Berserker, level 5 | 10 | Jump up to 4 tiles, even over enemies, and hit everyone next to where you land for 60% damage |
| Skullsplitter | Berserker, level 5 | 10 | Hit an enemy next to you for 175% damage, ignoring Defense |
| Rend | Berserker, level 15 | 12 | 50% damage, then the enemy bleeds for 25% of a normal hit each turn for 6 turns. It keeps the Fury you had when you struck |
| Shrug Off | Berserker, level 15 | 20 | Lose stuns, slows, roots and poison, and ignore new ones for 3 turns |
| Holy Ground | Paladin | 20 | Bless the 3x3 tiles around you for 8 turns. You take 25% less damage there, and enemies burn, the undead and cultists most of all |
| Aegis | Paladin | 25 | A shield absorbs damage worth 30% of your health for 8 turns. When it ends, all the pain you took strikes the enemies next to you |
| Judgement | Paladin, level 5 | 10 | Drag an enemy up to 6 tiles away to you for 50% damage. Trolls, Ogres and bosses move only 2 tiles |
| Lay on Hands | Paladin, level 5 | once per floor | Heal 20% of your maximum health, or 40% on Holy Ground |
| Chains of Light | Paladin, level 15 | 15 | Enemies on Holy Ground can't leave it for 3 turns, 1 for bosses |
| Shield of Faith | Paladin, level 15 | 20 | For 4 turns, arrows and spells can't enter your Holy Ground |
| Throw | Monk | 6 | Choose an enemy next to you, then where it lands, up to 3 tiles away. If it lands on another enemy, both are hurt and lose a turn |
| Flowing Water | Monk | 15 | For 3 turns, the first attack against you each turn hits another enemy or flies back |
| Empty Step | Monk, level 5 | 10 | Swap places with an enemy up to 3 tiles away. The next blow or arrow aimed at you this turn hits it instead |
| Hundred Palms | Monk, level 5 | 12 | Four hits on an enemy next to you for 60% damage each |
| Pressure Point | Monk, level 15 | 15 | For 3 turns, an enemy attacks its nearest ally. Bosses and lone enemies deal half damage to you instead |
| Stone Breaker | Monk, level 15 | 12 | 100% damage. For 5 turns the enemy has half Defense and deals 25% less damage |
| Falcon | Ranger | 15 | Blinds an enemy in sight for 3 turns, or a boss for 2. It can't shoot, cast or find you |
| Disengage | Ranger | 8 | Shoot an enemy next to you for 50% damage, then leap back up to 3 tiles |
| Volley | Ranger, level 5 | 10 | Arrows rain on a 3x3 area for 75% damage |
| Pinning Shot | Ranger, level 5 | 12 | 100% damage, and the enemy can't move for 3 turns, or a boss for 1 |
| Ricochet | Ranger, level 15 | 8 | 100% damage, then 50% to 2 more enemies within 3 tiles |
| Driving Shot | Ranger, level 15 | 10 | 100% damage, and the enemy flies back 3 tiles. If it hits a wall or another enemy, it loses a turn |
| Bomb | Alchemist | 10 | Hit a 3x3 group up to 7 tiles away; choose a potion from your bag to mix in |
| Distill | Alchemist | 5 | Turn two other potions into a Potion of Healing |
| Tar Flask | Alchemist, level 5 | 12 | Sticky tar on a 3x3 area up to 7 tiles away for 5 turns. Steps in it take enemies twice as long. A bomb sets it on fire: 3 power a turn for 3 turns |
| Mutagen | Alchemist, level 5 | 25 | For 8 turns, +5% melee damage for each point of Intelligence, and a shield worth 20% of your maximum health |
| Acid Flask | Alchemist, level 15 | 15 | A 3x3 pool up to 7 tiles away for 4 turns. 3 power a turn, and enemies in it have half Defense |
| Field Brew | Alchemist, level 15 | once per floor | Brew 1 of 3 random potions |
| Blood Curse | Blood Warlock | 3 | An enemy bleeds for 8 turns, and up to 3 cursed enemies share half of the damage you deal to one. When one dies, it pays back health you spent. Costs 5% health |
| Blood Harvest | Blood Warlock | 8 | End all curses; each cursed enemy takes a hit plus all the health you owe. The more enemies are cursed, the harder it hits |
| Crimson Veil | Blood Warlock, level 5 | 15 | A shield worth 25% of your maximum health for 8 turns. Costs 10% health |
| Vein Rip | Blood Warlock, level 5 | 8 | A hit of power 12 on a cursed enemy up to 7 tiles away. Pays back up to 5% of your maximum health from what you owe |
| Blood Terror | Blood Warlock, level 15 | 20 | All your cursed enemies flee for 3 turns, Champions for 1. Bosses ignore it. Costs 5% health |
| Share Wounds | Blood Warlock, level 15 | 20 | For 4 turns, cursed enemies take half of the damage meant for you, or a quarter of a boss's. Costs 5% health |
| Elemental Bolt | Elementalist | none | 2 power up to 4 tiles away, ignores Defense. 5 tiles from level 5, 3 power and 6 tiles from level 10, 7 tiles from level 15. Switches to your other element each time it leaves a mark |
| Elemental Burst | Elementalist | 6 | 5 power to every enemy next to you, plus an effect of the element |
| Elemental Wall | Elementalist, level 5 | 15 | A wall 3 tiles wide, up to 5 tiles away, for 5 turns. Every enemy step into it deals 4 power and leaves a mark |
| Absorb | Elementalist, level 5 | 15 | For 5 turns, the next enemy spell or arrow does nothing and gives a quarter of your maximum mana |
| Prime | Elementalist, level 15 | 10 | Mark every enemy in a 3x3 area up to 7 tiles away, without damage |
| Conduit | Elementalist, level 15 | 20 | A crystal up to 5 tiles away for 8 turns. Your Bolt and spells come from it when they can reach their target, and Elemental Burst also hits everyone next to it |

### How the class powers work

- **Second weapon set (Warrior):** fill the two extra slots beside the helmet in the bag screen. Only the weapons in your hands count. With a shield, button 1 is Shield Bash; without one it is Cleave. Switching during Brace changes the kind of guard. Bosses, Trolls and Ogres can't be pushed.
- **Hurled weapons (Warrior):** the weapon hits the first enemy in its way and lands there. Picking it up costs no time, and taking the stairs brings it along. It returns to the set that misses it, or to your bag.
- **Kunai (Rogue):** weapon + 2 for every 3 Dexterity decides the damage. Each one comes back 6 turns after the last. From the shadows it counts as a backstab.
- **Poisoned Blade (Rogue):** waits for your next melee hit. Dexterity makes the poison stronger, and it hurts again whenever the enemy takes a step. So hit once and run. A step onto Caltrops makes it hurt twice.
- **Smoke Bomb (Rogue):** you can't see through the cloud either. The quick key throws it at your own feet.
- **Decoy (Rogue):** fooled enemies still know about you, so you can't backstab them. Archers and casters walk up to the dummy instead of shooting.
- **Rampage (Berserker):** Fury counts double. A kill makes the next step or attack free. No scrolls and no healing over time while it lasts.
- **Blood Call (Berserker):** archers and casters drop their tricks too. Champions listen for half as long, bosses not at all.
- **Holy Ground (Paladin):** each turn it burns enemies for 7% of your maximum health, twice as much for undead and cultists. Poison potions and Venom weapons break your oath until the next new floor, and end a Holy Ground that is already there.
- **Aegis (Paladin):** when it fades, everything it saw hits the enemies next to you. If it breaks, the blast reaches 2 tiles. It never counts more pain than your maximum health.
- **Judgement (Paladin):** the way has to be free, so walls and other enemies stop the chain. It also breaks off a charge.
- **Lay on Hands (Paladin):** only a floor you have never seen brings it back, so walking up and down the stairs doesn't help.
- **Chains of Light (Paladin):** chained enemies can still fight and move around on the ground, but they can't step off, flee or charge away.
- **Shield of Faith (Paladin):** an archer who stands on the ground can still shoot you. It also stops the Queen's roses, flames, Grave Hands and Lifted Veil.
- **Throw (Monk):** click the enemy you want to throw, then the place, up to 3 tiles from where it stands. With one enemy in reach the first click is skipped. If it lands on another enemy, both take a hit and lose a turn. Trolls, Ogres and bosses are too heavy: you vault over them and strike, with one click.
- **Flowing Water (Monk):** the first attack each turn hits another enemy next to you, or the attacker itself. Arrows fly back to the archer. Bosses only miss.
- **Empty Step (Monk):** nobody is too heavy for it. The quick key takes the nearest enemy that isn't next to you. Spells still hit you.
- **Hundred Palms (Monk):** fire, venom and other extras only work with the first hit, and Defense counts against all four. Stone Breaker first makes it much stronger.
- **Pressure Point (Monk):** the enemy looks for allies within 5 tiles that it can see. Enemies it kills give you experience. If it has nobody to attack, its blows, arrows and spells do half damage.
- **Shooting abilities (Ranger):** they need a bow or crossbow and use one arrow or bolt each. Range, walls and the distance bonus are the same as for a normal shot, and the aiming hint shows the bonus.
- **Falcon (Ranger):** the falcon can't be attacked. A blinded enemy goes to where it last saw you, so walk away. If you stand next to it, it can still hit you.
- **Disengage (Ranger):** the preview shows where you will land. It doesn't work while you can't move, or without room.
- **Volley (Ranger):** the arrows come from above, so enemies in front don't protect the others.
- **Driving Shot (Ranger):** Trolls, Ogres and bosses are too heavy. They are slowed instead.
- **Pouring (Alchemist):** press Bomb with a fitting potion in your bag, and a small list opens above the button. Choose a potion or a plain bomb, then aim. Mixing costs no extra turn, and the potion is only used up when the bomb flies. It changes that bomb and your next 2, and a new potion replaces the old one. You can also pour one from the bag, which takes a turn. Healing and Fortitude can only be drunk.

| Potion | In a bomb |
|---|---|
| Poison | Poisons the group for 5 turns |
| Sloth | Slows the group for 5 turns |
| Might | 50% more damage |
| Stoneskin | Turns the group to stone for 1 turn, but not again for 4 turns. Bosses are only slowed |
| Haste | Throwing takes no time |
| Purity | Melts armour for 5 turns |

- **Tar Flask (Alchemist):** enemies in the tar can still fight and shoot. The edge of a blast is enough to set the whole pool on fire, and burning tar is still sticky.
- **Toxic Clouds (Alchemist):** the cloud also works on enemies who walk in later. It renews the potion's effect but never adds a second dose.
- **Distill and Field Brew (Alchemist):** when there is more than one potion to make, a small list opens above the button. Distill never uses up a Potion of Healing. Field Brew offers the same three potions until you use it, and only a new floor brings it back.
- **Blood magic (Blood Warlock):** you have no mana. A spell that costs mana for others costs you 0.7% health for each point. A price can never kill you.
- **Blood owed:** health you spend is remembered for 10 turns (the dark part of your health bar). When a cursed enemy dies, it pays back up to 10% of your maximum health from that debt.
- **Blood Curse:** a red drop marks cursed enemies. Up to 3 share half of the damage you deal to one of them.
- **Blood Harvest:** hits every cursed enemy for power 5, 7 or 9 with 1, 2 or 3 cursed, plus the blood you owe (at most half of your maximum health), then the curses end.
- **Blood Terror:** cursed enemies keep bleeding and sharing pain as they run. One with nowhere to run cowers and doesn't attack. Their screams can wake others.
- **Share Wounds:** the cursed enemies split the damage between them. Poison and bleeding are not shared.

## 14. Monsters

A monster has the same numbers on every floor. Deeper floors bring deadlier kinds instead, so early monsters fall faster and faster as you grow.

| Monster | Health | Attack | Defense | Speed | Perception | XP | Element | Type | Special |
|---|---|---|---|---|---|---|---|---|---|
| Giant Rat | 6 | 2 to 4 | 0 | 11 | 20 | 3 | – | beast | – |
| Goblin | 11 | 3 to 5 | 5 | 10 | 60 | 5 | – | goblin | – |
| Ash Cultist | 14 | 5 to 7 | 5 | 9 | 60 | 8 | Fire | cultist | – |
| Skeleton | 18 | 6 to 8 | 18 | 8 | 50 | 14 | – | undead | – |
| Hunting Dog | 7 | 3 to 5 | 0 | 16 | 100 | 3 | – | beast | – |
| Deathadder | 17 | 2 to 4 | 5 | 13 | 75 | 14 | – | beast | poison 3 |
| The Hunter | 46 | 10 to 12 | 18 | 7 | 95 | 45 | – | – | bleed 1; swing 150% |
| Rime Wolf | 12 | 4 to 6 | 5 | 14 | 90 | 1 | Frost | beast | – |
| Frost Wraith | 18 | 5 to 7 | 12 | 10 | 80 | 1 | Frost | undead | – |
| Goblin Archer | 8 | 2 to 4 | 0 | 10 | 75 | 5 | – | goblin | casts Goblin Arrow (75% a turn within 7 tiles) |
| Bog Witch | 13 | 2 to 4 | 5 | 9 | 65 | 13 | – | – | casts Fetid Hands, Venom Bolt (55% a turn within 6 tiles) |
| Cult Pyromancer | 14 | 3 to 5 | 5 | 9 | 65 | 11 | Fire | cultist | casts Firebolt (60% a turn within 7 tiles) |
| Frost Shaman | 17 | 3 to 5 | 12 | 9 | 70 | 12 | Frost | – | casts Frost Nova, Frost Bolt (60% a turn within 6 tiles) |
| Storm Caller | 19 | 4 to 6 | 12 | 10 | 75 | 15 | Storm | – | casts Chain Lightning, Spark (50% a turn within 7 tiles) |
| Goblin Shieldbearer | 16 | 2 to 4 | 12 | 9 | 60 | 9 | – | goblin | shield, charges |
| Goblin Pickpocket | 10 | 2 to 4 | 0 | 13 (8 with loot) | 70 | 8 | – | goblin | steals |
| Orc | 24 | 6 to 8 | 12 | 9 | 55 | 16 | – | – | – |
| Orc Drummer | 16 | 2 to 4 | 5 | 9 | 60 | 12 | – | – | drums |
| Troll | 46 | 7 to 9 | 16 | 7 | 45 | 40 | – | – | heals 3 a turn |
| Cave Bat | 7 | 3 to 5 | 0 | 15 | 70 | 4 | – | beast | bites and flies off |
| Slime | 17 | 3 to 5 | 0 | 7 | 35 | 8 | – | – | splits |
| Small Slime | 7 | 2 to 4 | 0 | 9 | 35 | 4 | – | – | – |
| Goblin Bomber | 10 | 3 to 5 | 0 | 10 | 70 | 8 | – | goblin | bombs |
| Goblin Shaman | 12 | 2 to 4 | 0 | 9 | 65 | 10 | – | goblin | heals goblins; casts Spirit Bolt (60% a turn within 6 tiles) |
| Orc Chainman | 20 | 5 to 7 | 12 | 9 | 60 | 17 | – | – | casts Chain (every 7 turns within 4 tiles) |
| Orc Reaver | 36 | 10 to 12 | 12 | 10 | 60 | 32 | – | – | charges |
| Bone Knight | 32 | 9 to 11 | 30 | 8 | 50 | 42 | – | undead | rises once |
| Ogre | 70 | 14 to 16 | 8 | 7 | 45 | 75 | – | – | slams |
| Orc Netter | 22 | 4 to 6 | 10 | 9 | 60 | 18 | – | – | casts Net (every 6 turns within 5 tiles) |
| Cave Spider | 17 | 5 to 7 | 5 | 12 | 80 | 14 | – | beast | webs |
| Mourner | 24 | never attacks | 0 | 9 | 70 | 20 | – | undead | strengthens the dead |
| Bone Collector | 43 | 10 to 12 | 12 | 8 | 55 | 40 | – | undead | eats bodies and grows |
| Grave Twin | 34 | 9 to 11 | 18 | 9 | 60 | 20 | – | undead | returns while its twin stands |

Ash Cultists, Cult Pyromancers, Frost Shamans, Storm Callers and Rime Wolves don't appear yet. They wait for portals and later branches. The last five only live in the themed places of section 15. The undead from the Skeleton Archer down to the Risen Troll, and the Grave Robber, live in the Crypts, together with Skeletons and Bone Knights.

### Behaviours

| Behaviour | Monsters | What it does |
|---|---|---|
| **Rusher** | Skeleton, Bone Knight, Ash Cultist, Deathadder, The Hunter, Orc, Orc Chainman, Troll | Comes straight at you |
| **Shooter** | Goblin Archer, Skeleton Archer, Goblin Bomber, Goblin Shaman, Bog Witch, Cult Pyromancer, Frost Shaman, Storm Caller | Comes no closer than 4 tiles. Within 3 tiles it steps back every second action, at most 2 times, and then stands its ground. The Frost Shaman never steps back |
| **Coward** | Goblin, Giant Rat | At 30% health or less it runs, once, for up to 10 actions. If it reaches a friend who hasn't noticed you, up to 2 of them come for you. Rats stay brave while three are together |
| **Caller** | Hunting Dog, Rime Wolf, Undead Wolf | Warns for one action, then wakes everything within 8 tiles. Only calls when someone nearby is still unaware |
| **Protector** | Goblin Shieldbearer, Crypt Guardian | Stands in front of the nearest shooter, drummer, shaman or Bone Priest. The Shieldbearer's shield halves direct hits from its three front tiles |
| **Helper** | Orc Drummer | Raises its sticks for one action, then drums. Aware friends within 6 tiles move and strike 30% faster. Every beat also wakes sleepers within 5 tiles |
| **Thief** | Goblin Pickpocket, Grave Robber | A hit that hurts you also takes a third of your gold if you carry at least 50, or else one random item from your bag, never worn gear. Then it runs for the stairs down |
| **Flutterer** | Cave Bat | Bites, flies two steps away and comes back. With no room to fly, it stays and bites |
| **Splitter** | Slime | On its action, if it lost 40% of its full health since its last one, it becomes two Small Slimes that share what health is left |
| **Bomber** | Goblin Bomber | Every 5 turns, within 6 tiles, throws a bomb at your tile. It marks 3 x 3 tiles and explodes two turns later for 300% of the thrower's attack. Never throws one that would reach itself |
| **Mender** | Goblin Shaman | Every 4 turns, heals the weakest goblin at 70% health or less within 5 tiles for 35%. If none needs it, shields the goblin nearest to you: 40% less damage from direct hits for 4 turns. In between it fights like a Shooter |
| **Charger** | Orc Reaver, Goblin Shieldbearer | From 2 or 3 tiles away it runs into you at once, for 125% of its attack. There is no warning, and you can't dodge, block or step aside. It needs a free way to you, in any direction. Once every 6 turns |
| **Slammer** | Ogre | Next to you, it marks the 8 tiles around itself and hits them a turn later for 150% of its attack. You can't dodge or block it, only step back. Once every 5 turns |

| **Toller** | Bone Priest | If it sees a body within 8 tiles, it raises its bell for one action and then rings. Every body it can see stands up. It can ring again after 5 turns. With nobody to wake, it breathes out **waves of cold** when you are 2 to 7 tiles away: a spiral turns outward from where it stood, one tile a turn and up to 6 tiles far, for 12 turns. The marked tiles are hit next turn, for 150% of its attack as frost damage and 3 turns of slowness. Stand between the arms, or step through them towards the priest. The waves end when it dies, and it can cast again after 18 turns |
| **Feeder** | Ghoul | At 60% health or less it goes to a body within 5 tiles and eats it, which heals 40% of its full health and destroys the body |
| **Netter** | Orc Netter | While an awake friend of another kind is within 7 tiles, it keeps its distance like a Shooter and throws nets. Alone, it comes at you |
| **Weaver** | Cave Spider | Every 8 turns, from 2 to 7 tiles away, it spins a web of up to 3 tiles in the narrowest place between you. Then it attacks. It runs fast, but a bite takes 30% longer than a step |
| **Mourner** | Mourner | The undead within 5 tiles deal 25% more damage with everything they do. It runs when you are within 3 tiles, but it is slower than you |
| **Collector** | Bone Collector | Goes to a body within 6 tiles and eats it, even when healthy. Next to you it only eats what lies within its reach, and that costs it its attack. Each one gives 25% more health and 2 attack for good, up to 3 times |
| **Twin** | Grave Twin | When one falls, the other calls it back after 3 turns with half its health, every time |
| **Phaser** | Frost Wraith | Walks through walls and furniture when the way around is longer. It never strikes from inside a wall |

- **Up close:** every Shooter, Bomber, Mender and Toller loses its next action when you step next to it. If it stays, it strikes only every second action, for half its damage. If it steps away and you catch it, it loses an action again.
- **Stopping a call:** kill, stun, freeze or frighten the caller during its warning. It doesn't try again. If you take the stairs instead, it warns afresh the next time it sees you.
- **Shields:** the plate drawn beside the monster shows the covered side. Next to you it turns only on its third action after you step around it. The shield does nothing against burning, poison and bleeding, or while its bearer is unaware, frozen or afraid.
- **Stopping a drum:** kill, stun, freeze or frighten the drummer. The speed fades within 2 turns. Unlike a dog, it can start again.
- **Thieves:** killing one always returns the item. If it reaches the stairs, it waits on the next floor with your item. On floor 14 it has nowhere to run and fights.
- **Slimes:** a killing blow, many light hits, or fire all prevent the split. A split slime gives the same experience as a whole one.
- **Bombs:** they hurt monsters as well, and Defense softens them. They explode even if the bomber is dead. Two steps straight away from the middle always get you out.
- **Shamans:** they only help goblins who have noticed you, and only while you can see the shaman. Between prayers, or alone, they keep their distance and throw Spirit Bolts.
- **Chains:** the chain deals 2 damage and drags you up to 3 tiles towards the orc. Walls stop it.
- **Nets:** a net deals almost no damage and roots you for 2 turns. You can still attack, cast and shoot. Dodge it, or put something in between.
- **Webs:** a web slows you while you stand in it and for a moment after. It never stops you and never slows monsters. Fire burns the whole web: a fire spell, burning ground or a burning creature. Webs in combat last 40 turns, and spiders that wait for you already have one nearby. Old cobwebs in corners are only decoration.
- **Grave Twins:** the tile of a fallen twin glows until it returns. Its body can't be broken, eaten or raised by a bell. Bring down the second within those 3 turns and both stay dead. Experience and loot of both come then. If you leave the floor, both stand again.
- **Poison resistance:** some monsters lose less health to poison, whatever it comes from. The first hit of a poison spell is not affected. Hovering over a monster shows it.

| Less poison damage | Monsters |
|---|---|
| 75% | Skeleton, Skeleton Archer, Bone Knight and its bones, Bone Priest, Crypt Guardian, Frost Wraith, Mourner, Grave Twin |
| 50% | Ghoul, Bone Collector, Undead Wolf, Risen Orc, Risen Troll, Deathadder, Slime, Small Slime, Bog Witch |

- **Trolls:** burning stops the healing, and so does a weapon with fire damage, for 3 turns. Poison, bleeding and other lingering damage lower it to 1 a turn.
- **Bone Knights:** the first time one falls, it leaves bones that glow on the ground. Any hit destroys them. Otherwise it stands up after 3 turns with half its health. It rises only once, and only its real death gives experience and loot. Leave the floor and it is standing again when you return.
- **Stopping a charge:** root, freeze, blind or frighten the monster, or put a wall, furniture or another monster in between. Defense softens the hit.

### Bodies that rise again

This happens only in the Crypts.

- **Who leaves a body:** Skeletons, Skeleton Archers, Bone Knights, Undead Wolves, orcs of every kind and trolls. Ghouls, Bone Priests, Crypt Guardians, Frost Wraiths, Mourners, Bone Collectors and Grave Twins leave none.
- **A body does nothing by itself.** Walk into it to break it for good. That costs a turn, and you stay where you are.
- **When the bell rings,** the body stands up with half its health and attacks you. It rises only once, and killing it again gives no experience and no loot.
- **Stopping the bell:** kill, stun, freeze or frighten the priest while its bell is raised, stay out of its sight, or break the bodies first.
- **Risen orcs** forget everything they knew. They have no drum, chain or charge, and only come at you. **Risen trolls** no longer heal, but hit harder than living ones.
- **Rewinding** brings a body back as it was.

### Champions

A Champion is a normal monster with a blue glow, **one modifier and one power**. Both are in its name, such as "Armored Vampiric Orc", and hovering over it explains them.

- **How many:** none on floor 1, a 50% chance on floor 2, then one per floor. It replaces a normal monster. If the floor has a pack, there is a 50% chance that the Champion belongs to it.
- **Strength:** x1.3 health before its modifier.
- **Reward:** x3 experience, and always one piece of better gear. Weapons are Awakened, armour and shields are Magic (65%) or Awakened (35%), and any of them is Legendary as rarely as usual. It can also be a ring, amulet, cape or belt: Magic (80%), Awakened (19%) or Legendary (1%).
- **It fits you:** 3 in 4 Champions leave something that suits your class. If the piece is Awakened, half of the time it becomes one whose trait is a partner of a trait you wear or keep in your second weapon set. This counts only for gear that a Champion drops when it dies, not for gear lying on the floor.
- **Never Champions:** The Hunter and the Deathadder.

| Modifier | Effect | From floor |
|---|---|---|
| **Brutal** | +1 damage, +2 from floor 5, +3 from floor 8. Spells and arrows count too | 2 |
| **Hardy** | x1.7 health instead of x1.3 | 2 |
| **Swift** | +20% speed | 2 |
| **Watchful** | x1.5 perception, up to 100 | 2 |
| **Armored** | +3 Defense, +6 from floor 5, +9 from floor 8 | 3 |
| **Precise** | Your dodge chance is halved against it | 3 |
| **Warded** | 30% less damage from spells and abilities that ignore Defense | 4 |
| **Unshaken** | Stuns, freezes, slows, roots and fear last half as long, rounded up | 4 |

| Power | Effect | From floor |
|---|---|---|
| **Volatile** | Two turns after death it bursts on its tile and the 8 around it. If you are inside you are Weakened: 25% less damage for 6 turns. Monsters are not affected. Half as common as other powers | 2 |
| **Vampiric** | Heals 30% of the damage it deals to you. Bleeding stops the healing | 2 |
| **Frenzied** | +15% speed for each turn it sees you, up to +75%. Resets when it hurts you | 3 |
| **Shielding** | Friends within 3 tiles take half damage from direct hits. It does not protect itself | 3 |
| **Bonded** | Takes half of each direct hit. Friends within 6 tiles share the rest | 3 |
| **Sandthief** | Each hit that hurts you takes 1 Time Sand, up to 5. You get them back when it dies, or when you leave the floor without it | 5 |
| **Echoing** | Each blow strikes the same tile again about a turn later, hit or miss. You can't dodge the second strike, only step away. Killing it ends the echo | 8 |
| **Timeworn** | Its first death is taken back. It returns to where it was three turns ago, with the health it had then, but at most half. Only the second kill gives rewards | 8 |

- **Limits:** Shielding and Bonded need a pack. Precise, Vampiric, Frenzied and Echoing only go to melee fighters. Trolls are never Hardy, Vampiric or Timeworn, and Bone Knights are never Timeworn. Swift never comes with Frenzied, or Hardy with Vampiric or Timeworn.
- **Sands and rewinding:** rewinding past a theft undoes it, for the usual price. If the last Time Sand is stolen you can't rewind until you get it back.
- **Weakened** wears off on its own.

### Old Grumhold, the Troll King

He waits on floor 15, in one big hall with six burning braziers.

| Health | Attack | Defense | Speed | Healing | XP |
|---|---|---|---|---|---|
| 200 | 8 to 10, swing 150% | 20 | 7, then 9 | 7 a turn | 480 |

| Move | What it does |
|---|---|
| **Club slam** | He marks four tiles in front of him and strikes them on the second turn after, for 250% of his attack minus your Defense. Dodge and shields don't help, only stepping out. Freezing him in time stops it. Ready again after 7 turns |
| **Boulder** | 25 damage, thrown from up to 7 tiles away. It knocks you back |
| **Rage** | At half health he gets 30% faster. Every 8 turns he also smashes a brazier near him, which puts it out |

- **Braziers:** walk into one to kick it over. The coals spill in a half circle on the far side and stay for 4 turns. Each brazier works once.
- **Coals** burn everyone in them for 3 more turns: Grumhold for 4 a turn, you for 3, less with fire resistance. They also stop his healing for 12 turns.
- **Boss rules:** once he has noticed you, you can rewind with one Time Sand per fight, but not foresee or rest. You can't rewind to before the fight, and you can't take it back afterwards. If you leave the floor he heals fully and the braziers burn again.
- Stuns, freezes, slows and fear last half as long on him.
- The stairs behind him stay sealed until he is dead. They lead to the Crypts.
- His perk is not in the game yet.

### Queen Ossaria, the Unburied

She waits at her throne on Crypts 10, with four coffins and her own open grave. Beating her wins the run.

| Health | Attack | Defense | Speed | Healing | XP |
|---|---|---|---|---|---|
| 300 | 20 to 22 | 20 | 6 | none | 1000 |

She walks towards you and never stops, not even behind her barrier.

| Move | What it does | Ready again after |
|---|---|---|
| **Burial Sweep** | When you stand next to her, she marks all 8 tiles around her and strikes them two turns later, for 200% of her attack | 7 turns |
| **Grave Hands** | Marks 3x3 tiles under you from up to 8 tiles away. Two turns later they deal 25 damage and hold you in place for 2 turns | 9 turns |
| **Thorned Roses** | Three roses in a spread, up to 8 tiles. Each deals 14 damage and 2 bleeding for 3 turns. They count as arrows | 4 turns |
| **Funeral Flame** | From 80% health. A slow flame that bursts over 3x3 tiles for 22 frost damage and slows you for 3 turns | 10 turns |
| **Lifted Veil** | From 60% health. She stops, and three turns later everyone who can see her takes 20 damage and is slowed for 4 turns. Stand behind a pillar | 15 turns |

- **What helps:** Defense lowers the Sweep, the Hands and the Roses. Only frost resistance lowers the Flame, and nothing lowers the Veil. Dodge and shields don't stop the Sweep, the Hands or the Veil.
- **Between two attacks** she only walks and hits for at least 2 turns.
- **Slow coffins:** every 10 turns a Skeleton climbs out, with at most 3 alive. After two broken coffins it is a Skeleton Archer or an Undead Wolf. They give no experience.
- **The barrier** protects the coffins. At 80%, 60%, 40% and 20% health it moves to her and a wave comes. No blow takes her past one of these marks, and nothing hurts her behind it. There she uses only the Sweep, the Hands and the Roses.
- **Breaking a coffin** takes 3 turns next to it and works only while the barrier is on her. You don't have to kill the wave first. Then the barrier goes back to the coffins that are left.
- **The last bell:** when the fourth coffin breaks, every whole body in the hall stands up with half its health, and the barrier is gone for good.
- **When she falls,** her army falls with her.
- **Boss rules** are the same as for Grumhold. If you leave, the whole fight starts over, and waves that already came give no experience again.
- Her perk is not in the game yet.

| Her health | Wave |
|---|---|
| 80% | 4 Skeletons |
| 60% | 3 Skeleton Archers and 3 Undead Wolves |
| 40% | 2 Ghouls and 2 Bone Knights |
| 20% | A Crypt Guardian, a Bone Knight, 2 Skeleton Archers and a Ghoul |

### Before they notice you

Every monster is busy with something until it notices you. A pack or party shares one activity.

| Activity | Share | What it means for you | Sign |
|---|---|---|---|
| **Sleeping** | 30% | Its perception is halved. Loud noises wake it | Letters Z |
| **Patrolling** | 25% | Walks between two places at half speed, and rests at each end | Closed eye |
| **Working or eating** | 25% | Can't see anything behind its back | Closed eye, arrow for its gaze |
| **Arguing** | 10% | Two monsters with halved perception. You can overhear them | Closed eye, speech |
| **On guard** | 10% | Stands still and watches | Closed eye |

- The shares are for monsters that can do everything. Beasts and The Hunter never argue, and undead only patrol or stand guard. Trolls only sleep or stand guard. Vault guards don't wander off.
- **Loud noises:** melee hits by you or a monster, and damaging spells. They wake every sleeper within 5 tiles, walls or not, and it attacks at once. A bark wakes everything within 8 tiles.
- **Quiet:** backstabs, and anything shot from a bow or crossbow. Explosive ammunition is still loud.
- **A death in sight:** any awake monster that sees another one die within 5 tiles comes for you. Backstab kills don't alert anyone, and neither does a kill while you are hidden.
- Burning, poison and bleeding also end a sleep, but the monster doesn't know where you are.
- A monster that loses track of you stands guard from then on.

## 15. Floors and loot

Floors favour variety over numbers. The early ones are small and mixed, and real crowds are saved for later branches.

| Floor | Monsters | First-draw chances of ordinary monsters |
|---|---|---|
| 1 | 8 | Giant Rat 33%, Goblin 33%, Goblin Archer 17%, Cave Bat 17% |
| 2 | 9 | Giant Rat 29%, Goblin 29%, Goblin Archer 14%, Cave Bat 14%, Slime 14% |
| 3 | 11 | Giant Rat 21%, Goblin 29%, Goblin Archer 14%, Cave Bat 14%, Slime 14%, Goblin Bomber 7% |
| 4 | 14 | Giant Rat 19%, Goblin 25%, Goblin Archer 12%, Goblin Shieldbearer 6%, Cave Bat 12%, Slime 12%, Goblin Bomber 6%, Goblin Shaman 6% |
| 5 | 15 | Giant Rat 11%, Goblin 21%, Goblin Archer 11%, Goblin Shieldbearer 5%, Skeleton 16%, Bog Witch 5%, Cave Bat 11%, Slime 11%, Goblin Bomber 5%, Goblin Shaman 5% |
| 6 | 16 | Goblin 20%, Goblin Archer 10%, Goblin Shieldbearer 5%, Skeleton 15%, Orc 10%, Bog Witch 5%, Cave Bat 10%, Slime 10%, Goblin Bomber 5%, Goblin Shaman 5%, Orc Chainman 5% |
| 7 | 18 | Goblin 14%, Goblin Archer 10%, Goblin Shieldbearer 5%, Skeleton 14%, Orc 14%, Bog Witch 5%, Cave Bat 10%, Slime 10%, Goblin Bomber 5%, Goblin Shaman 5%, Orc Chainman 10% |
| 8 | 19 | Goblin 15%, Goblin Archer 8%, Goblin Shieldbearer 4%, Goblin Bomber 4%, Goblin Shaman 4%, Slime 4%, Bog Witch 4%, Cave Bat 4%, Skeleton 15%, Orc 15%, Orc Chainman 8%, Orc Reaver 8%, Deathadder 8% |
| 9 | 21 | Goblin 15%, Goblin Archer 7%, Goblin Shieldbearer 4%, Goblin Bomber 4%, Goblin Shaman 4%, Slime 4%, Bog Witch 4%, Cave Bat 4%, Skeleton 15%, Orc 15%, Orc Chainman 7%, Orc Reaver 7%, Deathadder 7%, The Hunter 4% |
| 10 | 22 | Goblin 13%, Goblin Archer 7%, Goblin Shieldbearer 3%, Goblin Bomber 3%, Goblin Shaman 3%, Slime 3%, Bog Witch 3%, Cave Bat 3%, Skeleton 13%, Orc 13%, Orc Chainman 7%, Orc Reaver 10%, Bone Knight 3%, Deathadder 10%, The Hunter 3% |
| 11 | 25 | Goblin 13%, Goblin Archer 6%, Goblin Shieldbearer 3%, Goblin Bomber 3%, Goblin Shaman 3%, Slime 3%, Bog Witch 3%, Cave Bat 3%, Skeleton 13%, Orc 13%, Orc Chainman 6%, Orc Reaver 10%, Bone Knight 6%, Deathadder 10%, The Hunter 3% |
| 12 | 25 | Goblin 12%, Goblin Archer 6%, Goblin Shieldbearer 3%, Goblin Bomber 3%, Goblin Shaman 3%, Slime 3%, Bog Witch 3%, Cave Bat 3%, Skeleton 12%, Orc 12%, Orc Chainman 6%, Orc Reaver 9%, Bone Knight 6%, Deathadder 9%, The Hunter 6% |
| 13 | 26 | Goblin 12%, Goblin Archer 6%, Goblin Shieldbearer 3%, Goblin Bomber 3%, Goblin Shaman 3%, Slime 3%, Bog Witch 3%, Cave Bat 3%, Skeleton 9%, Orc 12%, Orc Chainman 6%, Orc Reaver 9%, Bone Knight 9%, Ogre 3%, Deathadder 9%, The Hunter 6% |
| 14 | 29 | Goblin 12%, Goblin Archer 6%, Goblin Shieldbearer 3%, Goblin Bomber 3%, Goblin Shaman 3%, Slime 3%, Bog Witch 3%, Cave Bat 3%, Skeleton 9%, Orc 12%, Orc Chainman 6%, Orc Reaver 9%, Bone Knight 9%, Ogre 3%, Deathadder 9%, The Hunter 6% |
| 15 | Old Grumhold, alone in his hall | – |

The Crypts below have their own table at the end of this section.

**No run repeats.** Every ordinary kind arrives on its usual floor, one floor earlier or one later, decided once per run.

**Special monsters** follow no schedule. Each floor makes 4 draws, and each draw has a chance of (0.25 + 0.15 x (Floor - 1)) / 4 to bring one. Depth only shifts the odds. The same special never comes twice on one floor.

| Special | Floor 2 | Floor 5 | Floor 8 | Floor 12 | Floor 14 |
|---|---|---|---|---|---|
| Goblin Pickpocket | 11% | 14% | 17% | 19% | 22% |
| Dog pack | 7% | 14% | 16% | 19% | 22% |
| Goblin patrol | 7% | 14% | 16% | 20% | 22% |
| Shaman band | 4% | 13% | 16% | 20% | 22% |
| Goblin mob | never | 3% | 16% | 19% | 22% |
| Deathadder | never | 14% | 16% | 19% | 22% |
| Orc warband | never | 5% | 16% | 19% | 22% |
| Hunter with 2 dogs | never | 2% | 8% | 16% | 18% |
| Troll | never | 1% | 3% | 25% | 29% |

The last five never appear on floors 1 to 4.

The Deathadder is also an ordinary monster from about floor 8, and The Hunter from about floor 9. There they come on top of these chances, and several can share a floor. An ordinary Hunter has no dogs.

- **Monster count:** the number in the table, times 0.9 to 1.15 by floor size. Special monsters and guards of special rooms count towards it. When a special room brings many monsters, the rest of the floor still gets at least half of its number.
- **Variety:** each monster already on the floor makes its kind less likely to be drawn again.
- **Packs:** a dog pack is 3 dogs. A goblin patrol is a Shieldbearer and 2 archers. A shaman band is a Shaman, 2 goblins and a Shieldbearer. A goblin mob is 5 goblins, or 6 in a large one, which gets more likely below floor 8. An orc warband is a Drummer with 2 orcs, or 3 in a large one, which gets more likely below floor 7.
- **Placement:** monsters start at least 10 steps from where you arrive, and members of a group at least 6. You never arrive within 10 steps of the door of a special room.
- **On the ground:** 2 pieces of gear and 3 consumables per floor, plus a 60% chance for each treasure spot in special rooms. Loose loot favours places far off the direct way to the stairs and avoids corridors.
- **From monsters:** 6.5% chance of gear, otherwise 10.5% chance of a consumable.
- **Spell tomes:** consumables are potions, scrolls and tomes. How many of them are tomes depends on the floor and on the spell's tier. Within a tier every spell is equally likely.

| Floors | Tier 1 | Tier 2 | Tier 3 | Two schools |
|---|---|---|---|---|
| Dungeon 1-2 | 21% | 0.3% | 0.05% | 0.015% |
| Dungeon 3-7 | 17% | 0.3% | 0.05% | 0.015% |
| Dungeon 8-14 | 17% | 1% rising to 4% | 0.05% | 0.015% |
| Crypts | 17% | 4.5% rising to 7.5% | 0.05% | 0.015% |

Tier 3 and two-school spells are meant for later branches. Until then they stay just above never.

- **Gear chance:** weapons, shields and armour follow the material table in section 16. Of the rest, 70% are rings, amulets, capes and belts. Ammunition is weighted by rarity x (1 + the item's first floor). A plain piece below the floor's most common material is rolled again once.

**Level styles:** more than half of all floors are mosaics of several regions: caves, chambers, pillar halls, ruins, cells, rings and small maze courts. The rest use a classic layout with 2 to 4 patches of other terrain. Extra links are dug only where a wall hides a long way round: up to 12 straight ones that save more than 20 steps, and up to 2 bent ones that save more than 34. Most floors have a second way to the stairs.

**Special rooms:** 39 hand-made rooms, 23 for the Dungeon and 16 for the Crypts, from a gap in the wall to a throne hall.

- Each has one door, so it is always a dead end. Its monsters and its loot are always the same in kind and place.
- About a quarter of the floors have none. The rest have one, or sometimes two. None comes twice in a run, and the two largest are half as likely as the others. A second room must fit in half of the floor's monster number.
- Its gear is extra. Its potions and scrolls count towards the floor's 3, and only what goes past 3 is extra. A ranked piece is never plain.
- Monsters that watch something can't see behind their backs, like any busy monster.
- One room has the floor's Champion in it. Then there is no other on that floor.

**Themed floors:** 3 floors of the Dungeon and 2 of the Crypts belong to somebody, with their own walls, ground, furniture and monsters. No theme fills two floors of a run, and two themed floors never follow each other. Floor 1 and boss floors stay plain.

| Theme | Floors | Who lives there |
|---|---|---|
| The Goblin Market | 2-11 | Goblins of every kind. Nobody there wants to trade |
| The Dripping Vats | 3-10 | Slimes, later a few Bog Witches |
| The Spider Nest | 4-12 | Cave Spiders and Cave Bats |
| The Old Halls | 5-14 | Skeletons, from floor 9 with Bone Knights |
| The War Camp | 6-14 | Orcs of every kind with their Netters and dogs |
| The Plague Crypt | Crypts 1-9 | Ghouls, Skeletons, Bone Priests, from Crypts 4 Frost Wraiths |
| The Bone Crypt | Crypts 1-9 | Skeletons, Skeleton Archers, Bone Collectors, later Bone Knights |
| The Royal Graves | Crypts 1-9 | Mourners, Grave Twins, Skeletons, Undead Wolves |

A floor keeps its number of monsters. A theme changes who they are. Special rooms only appear there if their monsters fit.

**Themed areas:** 4 other floors of the Dungeon and 2 of the Crypts have one part that belongs to a theme. It is up to 15 x 11 tiles large, a row of kerb stones shows where it begins, and it is never close to where you arrive. A group of 3 to 5 lives there and counts towards the floor's number. Between them lies one extra piece of gear that is never plain.

**Looks:** the walls and the ground of ordinary floors change slowly: floors 1-4, 5-8, 9-11 and 12-14. The Crypts change with their three places.

**Everyday things:** 7 to 11 small groups and 10 to 16 single things stand along the walls, as far as there is room. The Dungeon has crates, beds, campfires and tables. The Crypts have urns, shrouds, prayer chairs and embalming tables. They block your way but never close a passage. Only bookshelves and linen shelves block your sight. Bedrolls, blood and cobwebs lie flat.

**Music:** it grows darker in four stages as you near a biome's last floor. In the Dungeon the stages are floors 1-5, 6-10, 11-14 and 15. The Crypts have three slow organ pieces: floors 1-3, 4-9 and 10.

**Light:** torches, stairs and spells light the halls, and every floor is a little darker than the one above it. Light is only decoration. It does not change what you see, your Stealth or what monsters notice.

### Gold and shops

**Gold.** A floor holds about 60 gold plus 5 for each floor of depth, up to 20% more or less, in 4 or 5 piles away from the direct route. In the Crypts one of them often lies in a coffin. Boss floors have none, and monsters never drop any of their own. Gold is picked up by walking over it.

**Merchants** stand in niches in the walls. The Dungeon has 2 to 4 and the Crypts 1 to 3, from Dungeon 3 on, never two on one floor and never the same kind twice in a branch. Walk into a merchant, click them or press Enter beside them.

| Shop | Goods |
|---|---|
| Variety | 4 potions or scrolls, 1 enchanting scroll, 1 weapon or piece of armour, 2 trinkets, 1 Time Sand |
| Weapon | 6 weapons, bows, staves, wands or orbs |
| Armour | 6 pieces of armour or shields |
| Trinket | 6 rings, amulets, capes or belts |
| Book | 4 tomes, 1 Scroll of Identify, 1 enchanting scroll |

- **Value of gear:** by tier 40, 60, 90, 135, 200 or 300, times 2 for Magic, 5 for Awakened and 10 for Legendary. Helmets, gloves, boots and trinkets cost 75% of that. Each enchantment adds 50.
- **Value of the rest:** potions and scrolls 30 to 200, tomes 80, 200 or 500 by tier and 700 for spells of two schools.
- At least half of the goods suit your class and race, and at least one costs 60 or less.
- The goods never change, and a shop never closes. You can't sell.
- Buying takes no time, but it needs room in the bag and no enemy after you. A rewind undoes it.
- **A Time Sand** costs 120 and fills an empty place. You can't rewind past that purchase.
- Opening a shop identifies all its potions and scrolls.

### Gods and altars

Eight gods can be joined, each at its own altar. You never pick a god when you create a hero.

- **Where:** four or five gods have an altar somewhere on Dungeon 4 to 9, each on a random tile. All eight have one in the Polytheistic Temple. Altars show on the minimap, and auto-explore stops when you first see one.
- **Joining:** stand on the altar and press Enter. The window shows everything about the god. Following it takes a turn and gives you 10 Favour, or 20 as a Paladin.
- **Changing gods** loses all Favour and the relic of the old one, whose wrath falls on you once.
- **Favour** goes from -50 to 100. If you fall below the mark of a gift, you lose it until you are back.
- **Limits per floor:** likes count 4 times together, the love once and the dislike twice. The hate always counts.
- **The hate** costs 25 Favour, and the god **scolds** you at once. At -25 or less the god's **wrath** falls, and your Favour goes back to 0. The game asks once before you do it, when it can know in advance.
- Raised and summoned monsters never count.
- **Rewinding** also takes back what a god thought of it. Only Tamsin remembers.

**What they think**

| God | +1 | +3 | -2 | -25 |
|---|---|---|---|---|
| **Gorrum** | Wearing a better material in a place than ever before. Giving him a Magic, Awakened or Legendary piece | Enchanting a weapon or armour | Going down with an unused enchanting scroll | Reading a Scroll of Transfer, which destroys a good piece |
| **Sister Hush** | Killing someone who never noticed you. Going down without disturbing a sleeper you saw | Leaving a floor where fewer than a third noticed you | Taking the stairs while an enemy is after you | Loud noises: bombs and Scrolls of Noise |
| **Veshka** | An enemy dying of poison or bleeding. Healing yourself with a potion or a rest | Going down in full health | Killing someone who is running away | Killing with fire |
| **Aldren** | Destroying an undead, twice per floor. Winning against two or more who saw you coming | Beating a Champion who saw you coming | Killing someone awake who never noticed you | Killing someone in their sleep |
| **Ozmund** | Using an ability, spell, scroll or potion for the first time. Winning a fight with three different ones | Learning a spell or ability | Going down with an unknown scroll | The same ability or spell four times in one fight, except against bosses |
| **Hroth** | Killing while at least two others fight you. Beating a Champion | Winning a fight against four or more | Killing someone who never noticed you | Taking the stairs while an enemy is after you |
| **Ulla** | Winning a fight after falling below half of your health. Surviving a blow that takes over a quarter of your health | Beating a Champion while below half of your health | Drinking a healing potion in a fight | Resting with more than half of your health |
| **Tamsin** | Rewinding. Going back to an earlier floor, once for each floor | Rewinding below a quarter of your health | Going down with all Time Sands unused | Having less health after a rewind than without it |

**What they give.** The number in brackets is the recharge time in turns.

| God | 10 Favour | 25 Favour | 45 Favour | 80 Favour |
|---|---|---|---|---|
| **Gorrum** | **Fresh Off the Anvil:** A new kind of weapon or armour is 20% stronger on this floor and the next | **Set the Anvil:** An anvil lands on a free tile and blocks the way and all shots. An enemy between you and it takes 50% more damage from you (25) | **Temper:** Every blow you take gives you 3 Defense while it lasts, up to 15 (25) | **Finished:** Once, Gorrum finishes one weapon or armour piece you wear: it rises one material, and a plain or Magic one becomes Legendary |
| **Sister Hush** | **Discretion:** +5 Stealth, and busy monsters don't notice when somebody dies near them | **Silence:** Nothing in the area can cast, call or make a noise. That includes you (25) | **Forget:** An enemy forgets that you exist. A boss only loses a turn (25) | **Unwitnessed:** Once per floor, when everyone who saw you is dead, you are hidden until you attack |
| **Veshka** | **Redcaps:** Every fifth kill leaves a mushroom. Step on it to heal 6% | **Supper:** Heals a quarter of your health over a few turns. You are slowed while you eat (30) | **Thicket:** A hedge 5 tiles wide. Whoever pushes through is hurt and bleeds, you too (25) | **Second Helping:** Once per floor, Supper comes by itself when you fall below a quarter of your health, and doesn't slow you |
| **Aldren** | **Candlelight:** In every fight, the first blow that would take over a third of your health takes only a third | **Flare:** A flash blinds everyone around you and shows whatever hides (25) | **Leave a Light:** Enemies that aren't fighting you walk to the candle. Sleepers and bosses don't (25) | **Dawn:** The whole floor is as bright as day. You see everything, and the undead in sight burn. Everything sees you too (once per floor) |
| **Ozmund** | **New Idea:** Your first use of each ability and spell in a fight recharges 25% faster | **Never Mind:** Everyone in sight forgets the attack, call or spell they had begun. Bosses only once per fight (30) | **Footnote:** Your last ability or spell happens once more at half strength. It never repeats the gift of a god (30) | **The First Spell:** For a few turns, your abilities and spells are ready again as soon as you used them (once per floor) |
| **Hroth** | **Showman:** 3% more damage for each enemy that is fighting you, up to 15% | **Duel:** Only you and one enemy fight. The others watch, and you can't hit them (25) | **Encore:** An enemy that just died gets up with half its health. Beat it again and your class abilities are ready. It gives no experience, loot or Favour (30) | **Standing Ovation:** Once per floor, when three or more fight you, nothing can stun, root, slow or push you for 5 turns, and the crowd throws you a potion |
| **Ulla** | **Thick Skin:** A blow over a fifth of your health makes you take 10% less damage for the rest of the fight, up to 30% | **Walk It Off:** Ends poison, bleeding, burning, slows and roots, and gives back half of what the last blow took (25) | **Tell the Story:** Everyone close is afraid of you. It only works below half of your health, and bosses ignore it (25) | **One More Scar:** Once per floor, a blow that would kill you leaves you at 1 health. Not in boss fights |
| **Tamsin** | **Kept Moments:** Your Echo has all of your health instead of half | **Give It Back:** The damage that you took in your last rewound turns hits one enemy instead (20) | **Lend Me Tomorrow:** Your next action takes no time. Five turns later you have to stand still for one (30) | **The Day That Was:** You are where you were 10 turns ago, with the health you had there. Everyone else stays as they are. Not in boss fights (once per floor) |

**Relics.** At 60 Favour your god offers three, and you keep one. It is the only relic of the run. Below 60 it slips off into your bag, or onto the floor when the bag is full. Relics never drop, and they can't be destroyed or enchanted.

| God | Relic | What it does |
|---|---|---|
| Gorrum | **Second Pair of Hands** (gloves) | When you enchant armour, a second worn piece gets better too |
| Gorrum | **Sooty Belt** (belt) | Temper, and the Defense it gives you, stays until the fight is over |
| Gorrum | **Measuring Ring** (ring) | Fresh Off the Anvil lasts three floors longer |
| Sister Hush | **Felt Slippers** (boots) | Your steps never wake a sleeper |
| Sister Hush | **Soft Hands** (gloves) | An enemy you hit before it noticed you can't cast or call for 3 turns |
| Sister Hush | **Blank Face** (ring) | Enemies that lose sight of you stop searching after 2 turns |
| Veshka | **Green Thumb** (gloves) | Every enemy that dies poisoned or bleeding leaves a mushroom |
| Veshka | **Kitchen Apron** (belt) | A healing potion heals you again 5 turns later, half as much |
| Veshka | **Thorn Ring** (ring) | Every third melee hit or shot makes the enemy bleed |
| Aldren | **Night Lamp** (amulet) | Candlelight works twice in every fight |
| Aldren | **Long Watch** (cape) | Nothing within 5 tiles of you can hide |
| Aldren | **Sleepless Ring** (ring) | Flare also burns the undead, and holds everyone else in place for a turn |
| Ozmund | **Bookmark** (amulet) | On every floor, one of your abilities or spells recharges twice as fast |
| Ozmund | **Inky Ring** (ring) | The first scroll you read on each floor isn't used up |
| Ozmund | **Dog-Eared Cape** (cape) | When an enemy spell or shot misses you, your longest waiting time gets 2 turns shorter |
| Hroth | **The Loud Shirt** (cape) | Everyone who sees you comes for you, and their first blow always misses |
| Hroth | **Champion's Belt** (belt) | 3% more damage for each Champion you beat while you follow Hroth, up to 30% |
| Hroth | **Spotlight** (amulet) | Only the enemy you hit last hurts you fully. All others deal 25% less |
| Ulla | **Dented Medal** (amulet) | The first time you fall below half of your health in a fight, your longest waiting ability is ready again |
| Ulla | **Old Bandages** (gloves) | Poison, bleeding and burning can't take you below a quarter of your health |
| Ulla | **Marching Boots** (boots) | You are 15% faster while you are below half of your health |
| Tamsin | **Old Locket** (amulet) | Give It Back hits every enemy in sight, at half strength |
| Tamsin | **Mended Shawl** (cape) | When your Echo fades, what is left of its health heals you, up to 20% |
| Tamsin | **Ring of Second Thoughts** (ring) | The first ability or spell after a rewind is ready again at once |

**When they are angry**

| God | Scolding | Wrath |
|---|---|---|
| **Gorrum** | 15% less damage for 20 turns | He takes a piece you wear until the next new floor |
| **Sister Hush** | Your steps ring like bells for 20 turns | The whole floor wakes up |
| **Veshka** | Slowed and no healing for 8 turns | You are rooted for 3 turns, and every enemy in sight is healed |
| **Aldren** | You see 3 tiles less far for 20 turns | The next floor is dark |
| **Ozmund** | Two of your buttons trade places for 20 turns | You forget one ability until the next new floor |
| **Hroth** | Everyone within 15 tiles hears the crowd boo | A Champion comes looking for you |
| **Ulla** | All healing is halved for 20 turns | You lose half of the health you have |
| **Tamsin** | One Time Sand is stuck until the next new floor | The toughest enemy you killed is back |

- **After you** means awake, in sight, aware of you and not afraid.
- **A fight is over** after 3 turns without an enemy after you, or when you take the stairs with nobody after you.
- **Going down** counts the first time you take the stairs down from a floor.
- **A Scroll of Noise** you hadn't identified yet is forgiven. So is a bomb that lands in Silence.
- Arrows, nets and chains still work in Silence, because they make no sound.
- **Champion's Belt** counts the Champions you beat while you follow Hroth.
- **Finished** doesn't work on uniques or on the best material. An Awakened or Legendary piece keeps its trait.

### The Polytheistic Temple

- **The portal** stands on one random floor from Dungeon 10 to 14, always in a spot you can reach, and never closes. Stand on it and press Enter, which takes a turn. You come back out on the same spot.
- It shows on the minimap and in the travel list, and auto-explore stops when you first see it. Travel takes you to the portal, not through it.
- **Enemies don't follow you.** Going in with an enemy after you still counts as fleeing for Hroth and Sister Hush.
- **Nobody fights inside.** There is no loot, no gold, and no Sands for arriving. Your god gives no Favour there, but still minds what they dislike.
- **Your first god** gives you 25 Favour here instead of 10. If you change gods, you start as at any altar.
- **Wrath waits outside.** It falls when you step back through the portal.

### The Crypts

Ten floors below Old Grumhold. The screen counts them as Crypts 1 to 10.

| Floors | Place | Monsters | First-draw chances of ordinary monsters |
|---|---|---|---|
| 1-3 | Guests' tombs | 20 to 22 | Skeleton 38%, Bone Knight 12%, Skeleton Archer 25%, Bone Priest 6%, Ghoul 19% |
| 4-6 | Chapels | 23 to 25 | Skeleton 28%, Bone Knight 17%, Skeleton Archer 22%, Bone Priest 6%, Ghoul 17%, Frost Wraith 11% |
| 7-9 | Royal tombs | 26 to 28 | Skeleton 20%, Bone Knight 15%, Skeleton Archer 20%, Bone Priest 5%, Ghoul 15%, Frost Wraith 15%, Crypt Guardian 10% |
| 10 | The Queen's hall | Queen Ossaria, alone | – |

Frost Wraiths and Crypt Guardians can arrive a floor early or late, like any ordinary kind.

- **Special monsters** of the Crypts are their own list. Common ones are a funeral (a Bone Priest and 3 Skeletons), a skeleton band (3 Skeletons), a bone guard (a Bone Knight and 2 Skeleton Archers), undead wolf packs of 3 from floor 3, guard posts (a Crypt Guardian, a Bone Priest and a Skeleton Archer) from floor 6, and lone Grave Robbers. An orc warband or a troll sometimes wanders in from above.
- **Coffins:** walk into a closed one to push the lid off. It costs a turn and wakes nobody. Part of the floor's normal loot lies in coffins, so they add no extra treasure. Many are empty.
- **A crooked lid** means a Ghoul sleeps inside. You can attack it there.
- **Furniture** such as pews, tombs and statues blocks your way, but not your sight or your shots.
- **Special rooms:** the set table, the dug-up grave, the wolf tombs and the unfinished statue come at most once per floor. Look around in them.
- **Queen Ossaria** waits on Crypts 10. Section 14 describes her fight.

## 16. Items

### Materials

Weapons, shields and most armour are a **base** in a **material**, such as Iron Axe or Hide Hood. A better material raises the numbers of the base.

| Tier | Metal | Wood | Leather | Cloth | Extra |
|---|---|---|---|---|---|
| T1 | Rusty | Cracked | Worn | Ragged | – |
| T2 | Iron | Oak | Hide | Linen | – |
| T3 | Steel | Yew | Hardened | Silk | – |
| T4 | Orichalcum | Ironwood | Wyvern | Runewoven | Can be enchanted up to +7 |
| T5 | Elven | Elven | Elven | Elven | Weapons swing 10% faster, heavy pieces cost half the Stealth |
| T6 | Void, Heavenly or Demonic | the same | the same | the same | Equally strong for now |

The Dungeon and the Crypts are made for T1 to T3. Anything better than a floor's own materials is almost impossible, but never quite. These chances stay the same on every floor:

| A better tier than the floor's own | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|
| Chance per piece | 0.3% | 0.05% | 0.02% | 0.008% | 0.002% |

| Floors | T1 | T2 | T3 |
|---|---|---|---|
| 1-3 | 100% | – | – |
| 4 | 80% | 20% | – |
| 5 | 50% | 50% | – |
| 6 | 25% | 75% | – |
| 7-11 | – | 100% | – |
| 12 | – | 92% | 8% |
| 13 | – | 86% | 14% |
| 14 | – | 80% | 20% |

- 65% of the gear you find has a material. The rest is rings, amulets, belts, capes and ammunition.
- Most of it is plain. The rest has a rank, see Ranked weapons and armour below.
- Every class starts with T1 gear.

### Melee weapons (metal, damage)

Enemies beside your target must stand next to you as well to be hit by an axe. Staff and Wand are in the next table.

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Swing |
|---|---|---|---|---|---|---|---|
| Dagger | 2 | 3 | 4 | 5 | 7 | 8 | 75% |
| Sword | 3 | 4 | 6 | 7 | 9 | 11 | 100% |
| Axe | 3 | 4 | 6 | 7 | 9 | 11 | 105% |
| Mace | 4 | 5 | 7 | 9 | 11 | 14 | 120% |
| Spear | 3 | 4 | 6 | 7 | 9 | 11 | 110% |
| Greatsword | 6 | 8 | 11 | 14 | 18 | 22 | 150%, two-handed |
| Greataxe | 6 | 8 | 11 | 14 | 18 | 22 | 165%, two-handed |
| Warhammer | 7 | 10 | 14 | 18 | 22 | 28 | 170%, two-handed |

### Staves, wands and orbs (wood)

| Base | Damage T1-T6 | Swing | Spell power T1-T6 | Hands |
|---|---|---|---|---|
| Staff | 2, 3, 4, 5, 7, 8 | 110% | +5/10/18/26/34/45% | Two |
| Wand | 2, 3, 4, 5, 6, 7 | 100% | +3/5/9/13/17/22% | One |
| Orb | – | – | +3/5/9/13/17/22% | Off hand |

Each enchantment on one of them also gives 2% spell power. An orb gives no Defense.

### Weapon habits

Every weapon does something of its own, even a Rusty one. Enchanted to +3 it does it better.

| Base | Habit | At +3 |
|---|---|---|
| Dagger | 50% more damage to enemies that haven't noticed you | 75% more damage to enemies that haven't noticed you |
| Sword | After you dodge or block, your next hit takes no time | After you dodge or block, your next hit takes no time and crits 15% more often |
| Axe | Also hits enemies beside your target for 30% damage | Also hits enemies beside your target for 45% damage |
| Mace | Each hit breaks 15% of the enemy's Defense, up to 60%, until 2 turns pass without one | Each hit breaks 25% of the enemy's Defense, up to 75%, until 2 turns pass without one |
| Spear | Reaches enemies a tile away. The enemy behind your target takes 60% damage | Reaches enemies a tile away. The enemy behind your target takes full damage |
| Greatsword | An enemy that steps next to you takes 25% of a hit | An enemy that steps next to you takes 40% of a hit |
| Greataxe | Also hits enemies beside your target for 50% damage. Damage left over from a kill hits one more | Also hits enemies beside your target for 50% damage. Damage left over from a kill can carry on twice |
| Warhammer | Pushes the enemy back a tile. Hitting a wall or another enemy deals 15% more, to both | Pushes the enemy back 2 tiles. Hitting a wall or another enemy deals 25% more, to both |
| Shortbow | Your first step after a shot takes half the time | Your first two steps after a shot take half the time |
| Hunting Bow | The effects of special arrows are 50% stronger | The effects of special arrows are 75% stronger |
| Longbow | 50% more damage to unhurt enemies | 75% more damage to unhurt enemies |
| Repeating Crossbow | Holds 3 bolts. Reloading takes a turn, and happens by itself after 2 turns without a shot | Holds 4 bolts. Reloading takes a turn, and happens by itself after 2 turns without a shot |
| Light Crossbow | Pushes an enemy next to you back 2 tiles | Pushes an enemy next to you back 3 tiles |
| Heavy Crossbow | Goes through every enemy in the line, 20% weaker each time | Goes through every enemy in the line, 10% weaker each time |
| Staff | After a turn without moving or casting, your next magic is 30% stronger | After a turn without moving or casting, your next magic is 45% stronger |
| Wand | A spell costs 30% less if the one before it was a different spell | A spell costs 45% less if the one before it was a different spell |
| Orb | A spell that kills gives back half of its cost | A spell that kills gives back three quarters of its cost |
| Wraps | Fists: after two hits in a row on the same enemy, your next step is free | – |
| Gloves | Fists: 40% more damage to stunned, frozen or rooted enemies | – |
| Gauntlets | Fists: 60% more damage, but a hit takes 110% of the time | – |

- Habits work with normal attacks and shots only. Abilities keep their own rules, and your Echo has no habits.
- With two weapons, only the stronger one uses its habit. Traits work on both.
- If a trait changes the same habit, the better number counts. They never add up.
- The free sword hit comes once per turn at most, and the Greatsword stops one enemy per turn. It does nothing when you are the one who steps closer, or when an enemy follows you after you stepped away from it.
- Trolls, Ogres and bosses can't be pushed. They are slowed instead.
- With a Spear, walking straight at an enemy two tiles away strikes instead of stepping. The weapon key (F) and Space do the same.
- A Rogue's backstab with a dagger deals x3.5 instead of x3.
- A Ranger's penalty for close shots doesn't count with a Light Crossbow.
- "Magic" means spells and the abilities that grow with Intelligence, such as Bomb, Elemental Bolt and Blood Curse. "Cost" means mana, or health for a Blood Warlock.
- The rows for Wraps, Gloves and Gauntlets count for bare Monk fists only.

### Shields (metal, Defense)

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Extra |
|---|---|---|---|---|---|---|---|
| Buckler | 2 | 3 | 4 | 5 | 7 | 8 | blocks 5% |
| Kite Shield | 4 | 6 | 8 | 11 | 13 | 17 | blocks 10% |
| Tower Shield | 8 | 12 | 17 | 22 | 26 | 34 | blocks 15%, heavy, -1 Speed |

Warriors and Paladins add their class bonus to the block chance.

### Armour (Defense)

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Slot | Extra |
|---|---|---|---|---|---|---|---|---|
| Robe | 2 | 3 | 4 | 5 | 7 | 8 | Body | spell power +3/5/9/13/17/22% |
| Jerkin | 4 | 6 | 8 | 11 | 13 | 17 | Body | +6 Stealth |
| Chainmail | 8 | 12 | 17 | 22 | 26 | 34 | Body | heavy |
| Plate | 13 | 18 | 25 | 32 | 40 | 50 | Body | heavy, -1 Speed |
| Cowl | 2 | 3 | 4 | 5 | 7 | 8 | Helmet | spell power +1/2/3/4/6/7% |
| Hood | 2 | 3 | 4 | 5 | 7 | 8 | Helmet | +3 Stealth |
| Helm | 4 | 6 | 8 | 11 | 13 | 17 | Helmet | heavy |
| Wraps | 2 | 3 | 4 | 5 | 7 | 8 | Gloves | Monk fist damage +1/2/3/4/5/6 |
| Gloves | 2 | 3 | 4 | 5 | 7 | 8 | Gloves | +3% crit chance |
| Gauntlets | 4 | 6 | 8 | 11 | 13 | 17 | Gloves | heavy |
| Sandals | 2 | 3 | 4 | 5 | 7 | 8 | Boots | mana +2/4/6/8/10/12 |
| Boots | 2 | 3 | 4 | 5 | 7 | 8 | Boots | +3 Stealth |
| Greaves | 4 | 6 | 8 | 11 | 13 | 17 | Boots | heavy |

Robes, cowls, wraps and sandals are cloth. Jerkins, hoods, gloves and boots are leather. The rest is metal. Each heavy piece costs 8 Stealth.

### Ranked weapons and armour

A ranked piece keeps everything its plain version has. Starting gear is always plain.

| Rank | Colour | What it adds | Weapons, Dungeon | Weapons, Crypts | Armour and shields, Dungeon | Armour and shields, Crypts |
|---|---|---|---|---|---|---|
| Plain | White | – | 88% | 82% | 70% | 62% |
| Magic | Blue | 1 resistance | – | – | 14% | 17% |
| Awakened | Purple | 1 trait and 2 affixes | 11.7% | 17.4% | 15.7% | 20.4% |
| Legendary | Gold | 5 random stats (6 from T5) and a random name | 0.3% | 0.6% | 0.3% | 0.6% |

The sizes are those of rings and belts, in the table further down. A Legendary weapon never gives Defense, and neither does an Awakened one.

**Affixes:** the 2 affixes of an Awakened item are different stats. In 1 of 4 Awakened items, one of the two is a resistance instead, as large as one of a Legendary. A weapon that a Scroll of Enchantment gave its element has no affixes.

**What fits comes more often.** Awakened and Legendary gear can roll any stat, but some have more weight. Everything not listed has a weight of 1:

| Base | Likely stats (weight) |
|---|---|
| Dagger | Dexterity 6, Stealth 5, crit 5 |
| Sword | Strength 5, crit 5, Dexterity 3, Vitality 2 |
| Spear | Strength 5, crit 4, Dexterity 3, Vitality 2 |
| Axe | Strength 6, crit 5, Vitality 2, health 2 |
| Mace | Strength 6, crit 4, Vitality 3, health 3 |
| Greatsword, Greataxe, Warhammer | Strength 8, crit 5, Vitality 3, health 3 |
| Bows | Dexterity 7, crit 5, Stealth 3 |
| Crossbows | Dexterity 6, crit 6, Vitality 2, health 2 |
| Staff, Wand, Orb | Intelligence 8, mana 6, Vitality 2, health 2 |
| Buckler | Defense 5, Dexterity 4, Vitality 3, health 3, crit 2 |
| Kite Shield, Tower Shield | Defense 5, Vitality 5, health 5, Strength 4 |
| Robe, Cowl, Sandals | Intelligence 7, mana 6, Vitality 2, health 2 |
| Wraps | Dexterity 6, crit 5, Intelligence 3, Vitality 3, health 2 |
| Jerkin, Hood, Boots | Dexterity 6, Stealth 5, crit 3, Vitality 2, health 2 |
| Gloves | Dexterity 6, crit 6, Stealth 3 |
| Chainmail, Plate, Helm, Greaves | Vitality 5, health 5, Strength 5, Defense 4 |
| Gauntlets | Strength 6, crit 4, Vitality 3, health 3, Defense 3 |

| Trait | Found on | Effect |
|---|---|---|
| Fiery, Frozen, Venomous, Stormy | Melee weapon | The four elements, see section 5 |
| Eager | Melee weapon | +40% damage to enemies at full health |
| Merciless | Melee weapon | +40% damage to enemies below a third of their health |
| Hungry | Melee weapon | Each kill heals 5% of your maximum health |
| Silent | Dagger, bow | Killing an enemy that hasn't noticed you hides you for 3 turns |
| Piercing | Bow, Light and Repeating Crossbow | Shots also hit the enemy behind the first |
| Returning | Bow, crossbow | Every shot that isn't burned up can be picked up again |
| Steady | Bow, crossbow | +30% damage if you didn't move last turn |
| Answering | Shield | A melee attacker you block loses its next turn |
| Mirrored | Shield | Blocked arrows fly back |
| Rallying | Shield | Each block heals 3% of your maximum health |
| Thorned | Body armour | Melee attackers take 4 damage |
| Stubborn | Body armour | 50% more Defense while you are below a third of your health |
| Feathered | Chainmail, plate | Half as loud and half as much in the way of spells, and it never slows you |
| Watchful | Helmet | The first hit from an enemy you hadn't seen is halved |
| Clear-headed | Helmet | Stuns, slows and freezes last half as long |
| Thoughtful | Helmet | A spell that fails costs nothing |
| Quick-handed | Gloves | Changing weapons takes no time |
| Crushing | Gloves | Your crits stun for a turn, but never twice in a row |
| Flurrying | Gloves | Every fourth melee hit lands twice |
| Springing | Boots | Your first step after a kill is free |
| Sure-footed | Boots | You can't be pushed, rooted or slowed by the ground |
| Soft | Boots | Monsters that can see you grow suspicious half as fast |
| Twisting | Dagger | Hitting an enemy that hasn't noticed you also makes it bleed for 4 turns |
| Dueling | Sword | The free hit after a dodge or block deals 40% more |
| Sweeping | Axe | Enemies beside your target take 60% damage |
| Tolling | Mace | An enemy whose Defense you break completely loses a turn, once |
| Vaulting | Spear | After you hit from a tile away, your next step is free |
| Patient | Greatsword | An enemy that steps next to you takes 50% of a hit, but your own attacks deal 15% less |
| Reaping | Greataxe | Damage left over from a kill is doubled |
| Toppling | Warhammer | An enemy pushed into another makes both lose a turn |
| Fleeting | Shortbow | Once every 3 turns, your first step after a shot is free |
| Thorough | Hunting Bow | You find special arrows again twice as often |
| Keen-eyed | Longbow | The bonus against unhurt enemies counts above three quarters of their health |
| Talkative | Repeating Crossbow | Holds 5 bolts. Reloading takes a turn, and happens by itself after 2 turns without a shot |
| Rude | Light Crossbow | Pushes an enemy next to you back 3 tiles. If something is in the way, it loses a turn |
| Spiteful | Heavy Crossbow | Bolts go through every enemy in the line, and each one takes 15% more than the one before |
| Unmoving | Staff | The bonus for standing still grows by 15% each turn, up to 60% |
| Fickle | Wand | A different spell costs 60% less, but the same spell twice in a row costs 50% more |
| Kindled | Orb | After your spell hurts an enemy, your next weapon hit on it deals 40% more |
| Resonant | Staff, wand, orb | Every third spell costs half, and a quarter on a staff |
| Restless | Staff, wand, orb | Killing with a spell shortens your other waiting times by 2 turns |
| Ringing | Gauntlets | After you block, your next hit deals 40% more |
| Tipsy | Gloves, Wraps | After a potion, +25% damage for 5 turns |

**Which trait:** 1 in 4 Awakened items is difficult. 1 in 4 Awakened weapons has the trait of its own base, such as Twisting on a Dagger. The rest share the common traits. Elements come twice as often on Daggers and Swords, Eager and Merciless on Greatswords, Greataxes and Warhammers, and Hungry on Axes. Staves, wands, orbs and shields count the same way.

**Difficult traits** are stronger than others and have a price. You can always take the item off.

| Trait | Found on | Good | Price |
|---|---|---|---|
| Boastful | Melee weapon | +25% damage | Each kill is heard across half the floor |
| Jealous | Melee weapon, bow, crossbow | +40% damage | Only while nothing else you wear is Awakened. The tooltip names the item that switches it off |
| Impatient | Melee weapon | Swings 20% faster | Waiting a turn halves your next hit |
| Fussy | Staff, wand, orb | Spells of one random school, fixed for the item, are 25% stronger | All other spells are 25% weaker |
| Clingy | Shield | Blocks 20% more often | You can't step away from an enemy next to you |
| Heavy-hearted | Chainmail, plate | 50% more Defense | -2 Speed |
| Thin-skinned | Robe, Jerkin | +15% dodge | You take 20% more damage from hits |
| Proud | Helmet | +12% crit chance | Potions heal you half as much |
| Showy | Everything worn on the hands | Your crits deal 50% more | Your normal hits deal 20% less |
| Nervous | Boots | +2 Speed while an enemy sees you | -10 Stealth |
| Reckless | Ring | +20% damage | You take 15% more damage |
| Dramatic | Cape | +15 Stealth | When one enemy notices you, everyone within 8 tiles does |
| Greedy | Belt | Potions are 50% stronger | 1 in 4 uses up a second one |
| Grudging | Amulet | +30% maximum health | You can't rest |

Half of all Magic items in the Crypts carry frost resistance.

### Rings, amulets, capes and belts

Each one is made of a gem or a hide, which gives a resistance. All four are equally common on every floor, and the tier, which follows the material table above, only decides the size.

| Resistance | Rings and amulets | Capes and belts |
|---|---|---|
| Fire | Ruby | Salamander |
| Frost | Sapphire | Winterwolf |
| Lightning | Topaz | Thunderbird |
| Venom | Emerald | Basilisk |

Each one also rolls a rank, which adds to the material. Champions never carry a plain one.

| Rank | Colour | What it gives | Dungeon | Crypts |
|---|---|---|---|---|
| Plain | White | – | 50% | 44% |
| Magic | Blue | 1 resistance and 1 stat | 34% | 35% |
| Awakened | Purple | 1 trait and 2 affixes, as above | 15% | 19% |
| Legendary | Gold | 5 random stats (6 from T5) and a random name | 1% | 2% |

| Slot | Share of all gear | Possible stats (weight) |
|---|---|---|
| Ring | 10% | crit 4, Strength 3, Dexterity 3, Intelligence 3, Vitality 3 |
| Cape | 6% | Stealth 4, Dexterity 3, Intelligence 3, Defense 2 |
| Belt | 5% | Vitality 4, health 4, Strength 3, Defense 2 |
| Amulet | 3% | Intelligence 4, mana 3, health 3, Strength 3, Dexterity 3, Vitality 3 |

| Size | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| Material resistance | 4% | 6% | 8% | 10% | 12% | 15% |
| Magic resistance | 8% | 12% | 16% | 20% | 24% | 30% |
| Attribute | 1 | 1-2 | 2-3 | 3-4 | 4-5 | 5-6 |
| Health | 3 | 5 | 8 | 11 | 14 | 18 |
| Mana | 4 | 7 | 10 | 14 | 18 | 23 |
| Crit | 2% | 3% | 4% | 5% | 6% | 8% |
| Stealth | 3 | 5 | 8 | 10 | 12 | 15 |
| Defense | 1 | 1 | 2 | 2 | 3 | 3 |
| Legendary resistance, each | 5-8% | 8-12% | 11-16% | 15-20% | 18-24% | 22-30% |
| Legendary attribute | 1-2 | 2-3 | 2-4 | 3-5 | 4-6 | 5-8 |

| Trait | Slot | Effect |
|---|---|---|
| Crowded | Ring | +8% damage for each enemy next to you |
| Lonely | Ring | 15% less damage taken while only one enemy is in sight |
| Vengeful | Ring | After you take a hit, your next blow or shot deals 30% more |
| Guardian | Amulet | Once per floor, a hit worth over a third of your health is halved |
| Mending | Amulet | You recover health twice as fast over time |
| Overflowing | Amulet | A spell cast at full mana costs half. For a Blood Warlock: at full health |
| Thirsty | Amulet | Your crits heal 3% of your max health |
| Smoky | Cape | Once per floor, fog covers you when an enemy sees you below a third of your health |
| Fading | Cape | Suspicion fades twice as fast |
| Slippery | Cape | After you dodge, your next step is free |
| Windswept | Cape | 1 in 4 arrows that would hit you misses |
| Thrifty | Belt | 1 in 5 potions isn't used up |
| Cleansing | Belt | Every potion also cures poison and bleeding |
| Fortifying | Belt | Drinking a potion shields you for 10% of your max health, for 10 turns |
| Braced | Belt | After you wait a turn, the next melee hit deals 30% less |
| Festering | Ring | +20% damage to poisoned or bleeding enemies |
| Brittle | Ring | +25% crit chance against slowed or frozen enemies |
| Smouldering | Cape | Burning enemies hit you 20% weaker |
| Studious | Amulet | After a weapon hit, your next spell costs 30% less |

- **Opposed rings:** 1 in 3 Magic rings has twice the resistance to one element and a weakness of half that size to its opposite. Embers (fire) stands against Winter (frost), and Vipers (venom) against Storms (lightning).
- **Flawed Legendaries:** 1 in 3 Legendary items of any kind has one more good stat, and one bad one: a weakness or a lower attribute.

**Traits that help each other.** Champions look for these partners. Every trait on the left fits every trait on the right, as long as they sit on different kinds of items:

| Trait | Partners |
|---|---|
| Venomous, Twisting | Festering |
| Fiery | Smouldering |
| Frozen | Brittle |
| Answering, Rallying, Clingy | Ringing, Dueling |
| Slippery, Thin-skinned | Dueling |
| Silent, Twisting | Soft, Fading, Dramatic |
| Hungry, Sweeping, Reaping, Crowded | Crowded, Springing |
| Tipsy | Thrifty, Fortifying, Cleansing, Greedy |
| Proud, Thirsty | Crushing, Showy, Thirsty |
| Stubborn | Smoky |
| Studious | Kindled |
| Resonant, Restless, Fickle | Overflowing |
| Braced | Unmoving, Steady |

Wearing the same trait twice does nothing extra. The old named pieces no longer drop and return later as uniques.

### Bows and crossbows (wood, shot damage)

All need two hands. No material makes a shot quicker than 100%.

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Draw | Reach | Ignores Defense |
|---|---|---|---|---|---|---|---|---|---|
| Shortbow | 3 | 4 | 5 | 6 | 9 | 10 | 100% | 6 | – |
| Hunting Bow | 4 | 5 | 8 | 9 | 11 | 14 | 115% | 7 | – |
| Longbow | 6 | 9 | 13 | 16 | 19 | 25 | 160% | 8 | – |
| Repeating Crossbow | 4 | 5 | 8 | 9 | 11 | 14 | 100%, then a turn to reload | 6 | 10% |
| Light Crossbow | 5 | 6 | 9 | 11 | 14 | 18 | 165% | 7 | 25% |
| Heavy Crossbow | 8 | 10 | 14 | 18 | 23 | 28 | 210% | 8 | 40% |

### Ammunition

| Ammo | For | From floor | Power | Recovered | Effect |
|---|---|---|---|---|---|
| Arrows | bow | 1 | 0 | 60% | – |
| Broadhead Arrows | bow | 2 | 1 | 45% | bleed 1 |
| Poison Arrows | bow | 2 | 0 | 30% | poison 2 for 5 turns |
| Fire Arrows | bow | 3 | 1 | 0% | burn 3 for 3 turns |
| Frost Arrows | bow | 3 | 0 | 30% | frost 15 for 3 turns |
| Bodkin Arrows | bow | 4 | 2 | 55% | ignores 50% Defense |
| Needle Arrows | bow | 5 | 1 | 25% | passes through enemies |
| Blasting Arrows | bow | 6 | 2 | 0% | blast 6 |
| Soulthirst Arrows | bow | 8 | 2 | 20% | drain 10 |
| Bolts | crossbow | 1 | 0 | 65% | – |
| Barbed Bolts | crossbow | 2 | 1 | 50% | bleed 2 |
| Toxic Bolts | crossbow | 3 | 0 | 35% | poison 3 for 5 turns |
| Steel Bolts | crossbow | 3 | 3 | 60% | ignores 40% Defense |
| Incendiary Bolts | crossbow | 4 | 2 | 0% | burn 5 for 3 turns |
| Rime Bolts | crossbow | 4 | 1 | 30% | frost 25 for 4 turns |
| Thunder Bolts | crossbow | 7 | 3 | 0% | blast 9 |
| Starmetal Bolts | crossbow | 8 | 5 | 40% | ignores 100% Defense, passes through enemies |

For drain, the number is the percent of damage healed. For frost, it is the chance to freeze.

### Scrolls and potions

| Item | From floor | Rarity weight | Effect |
|---|---|---|---|
| Scroll of Enchant Weapon | 1 | 4 | Your main weapon gains +1 damage (up to +5, or +7 for T4). At +3 its habit gets better. With an orb in your other hand, you choose which of the two gets it. |
| Scroll of Enchant Armor | 1 | 4 | Your body armor gains +3 Defense (at most 5 times). |
| Scroll of Enchantment | 2 | 1 | Awakens a plain melee weapon with a random element: Fire, Frost, Venom or Storm. It isn't used up without one. |
| Scroll of Fear | 1 | 4 | Every enemy you can see runs from you for 6 turns. Bosses and Unshaken Champions recover in half the time. |
| Scroll of Poison | 1 | 5 | Poisons every enemy within 2 tiles for 6 turns: 2 damage a turn, +1 for every 4 floors. The undead resist it. |
| Scroll of Acquirement | – | – | One in the Dungeon and one in the Crypts, on a random floor. Offers an Awakened weapon, an Awakened piece of armour or shield, and an Awakened trinket, and you keep one. Always recognised, never misread. |
| Scroll of Transfer | 5 | 1 | Destroys an Awakened weapon, shield or piece of armour and moves its trait and affixes onto a plain one that could have had it. Worn items can be chosen too. Always recognised. |
| Scroll of Noise | 1 | 7 | A deafening shriek. Every monster on the floor comes looking for you. |
| Scroll of Fog | 1 | 7 | Thick fog fills the 3x3 area around you for 12 turns. Nothing sees in or out. |
| Scroll of Identify | 1 | 12 | Choose an unknown scroll or potion in your bag and learn what it is. |
| Scroll of Teleportation | 1 | 7 | Teleports you to a random spot on this floor. |
| Scroll of Blink | 1 | 3 | Teleport to any spot you can see. Click where to go. |
| Potion of Healing | 1 | 12 | Heals half your max HP and cures poison. |
| Potion of Purity | 1 | 7 | Cures poison and bleeding and heals a little. |
| Potion of Mana | 1 | 9 | Restores half your mana. Heals a Blood Warlock for a quarter instead. Everyone knows it from the start. |
| Potion of Magic | 1 | 6 | +30% spell power for 20 turns. It also helps abilities that grow with Intelligence. |
| Potion of Haste | 1 | 6 | +5 Speed for 15 turns. |
| Potion of Might | 1 | 6 | +3 weapon damage for 20 turns. |
| Potion of Stoneskin | 1 | 6 | +12 Defense for 20 turns. |
| Potion of Fortitude | 3 | 2 | Permanently +1 Vitality. |
| Potion of Poison | 1 | 5 | Bad! Poisons you (2 damage per turn for 5 turns). |
| Potion of Sloth | 1 | 4 | Bad! -4 Speed for 10 turns. |

Higher weight means more common. One in five scrolls and potions that would drop doesn't appear, but spell tomes always do. The same scrolls or potions share one bag slot, up to 99, and spell tomes don't. Healing restores 50% of max health, raised by potion perks and halved for Vampires. Purity restores 20%.

## 17. Spell list

Power is the base number before your spell percentage. `x3t` means each turn for 3 turns.

### Blood

| Spell | Tier | Int | Cost | Cooldown | Range | Effects | Description |
|---|---|---|---|---|---|---|---|
| Blood Lance | 1 | 8 | 8% health | 6 | 8 | 9 damage, heals 12% of damage | A lance of your own blood that heals you a little. |
| Blood Offering | 1 | 10 | 12% health | 20 | self | you: 15 mana | Turns your blood into mana. |
| Sanguine Siphon | 1 | 9 | 5% health | 10 | 6 | 8 damage, heals 25% of damage | Tears the life out of an enemy and drinks it. |
| Crimson Pact | 2 | 18 | 20% health | 30 | self | you: Blood-pacted 10t | Trades your blood for stronger blows and spells. |
| Exsanguinate | 2 | 16 | 14% health | 16 | self | 10 damage, heals 2 per target | Blood bursts from every enemy around you and heals you. |
| Hemorrhage | 2 | 15 | 7% health | 9 | 7 | blood 3 x6t, hex 6t | Opens an enemy's veins and makes it take more damage. |
| Blood Feast | 3 | 25 | 13% health | 20 | 7 | 12 damage, heals 12% of damage | Wrings a group of enemies dry and heals you. |

### Poison

| Spell | Tier | Int | Cost | Cooldown | Range | Effects | Description |
|---|---|---|---|---|---|---|---|
| Fetid Hands | 1 | 11 | 12 mana | 14 | 7 | ground 4t, each turn: 3 damage, each turn: slowed 2t | Hands crawl from the ground, grabbing and hurting everyone in the area. |
| Venom Bolt | 1 | 8 | 9 mana | 5 | 8 | 3 damage, venom 3 x5t stacking | A dart of venom that poisons more with every hit. |
| Wither | 1 | 9 | 8 mana | 8 | 7 | rot 2 x10t, slowed 3t | An enemy rots and slows down. |
| Contagion | 2 | 15 | 18 mana | 14 | 7 | venom 4 x6t | A lingering plague for an enemy and everything next to it. |
| Miasma | 2 | 18 | 24 mana | 20 | 7 | ground 5t, each turn: venom 2 x3t stacking | A toxic cloud that poisons more every turn. |
| Virulent Burst | 3 | 24 | 25 mana | 16 | 7 | 150% of remaining damage over time at once | All poison and burning on an enemy erupts at once. |

### Earth

| Spell | Tier | Int | Cost | Cooldown | Range | Effects | Description |
|---|---|---|---|---|---|---|---|
| Boulder | 1 | 10 | 11 mana | 10 | 7 | 18 damage, push 1 | A slow, heavy boulder that knocks its target back. |
| Earthen Might | 1 | 9 | 9 mana | 25 | self | you: Earth-strong 15t | Draws strength from the ground. |
| Stone Ward | 1 | 9 | 9 mana | 25 | self | you: Stone-warded 15t | Stone plates cover you. |
| Mountain Heart | 2 | 16 | 20 mana | 35 | self | you: Mountain-hearted 20t, you: shield 8 for 20t | The mountain guards you with armour and a shield. |
| Tremor | 2 | 16 | 18 mana | 16 | self | 5 damage, rooted 3t | The ground heaves and roots everyone around you. |
| Granite Form | 3 | 25 | 30 mana | 40 | self | you: Granite 10t | You become living granite, hard but slow. |

### Fire

| Spell | Tier | Int | Cost | Cooldown | Range | Effects | Description |
|---|---|---|---|---|---|---|---|
| Fire Arrow | 1 | 8 | 9 mana | 9 | 10 | 12 damage, burn 3 x3t | A burning arrow from your bow that hits the first enemy in its way. |
| Firebolt | 1 | 9 | 8 mana | 6 | 8 | 10 damage, burn 2 x3t | A bolt of flame that sets its target on fire. |
| Conflagrate | 2 | 17 | 20 mana | 18 | 7 | 16 damage, burn 4 x4t | Flames burst from the ground under an enemy. |
| Fireball | 2 | 18 | 24 mana | 22 | 8 | 14 damage, burn 2 x3t | A slow ball of fire that explodes where it lands. |
| Pyre | 2 | 17 | 20 mana | 20 | 7 | ground 5t, each turn: 4 damage, each turn: burn 2 x2t | Sets a patch of ground on fire. |
| Inferno | 3 | 30 | 50 mana | 45 | 7 | 22 damage, burn 5 x5t | A whole area erupts and keeps burning. |

### Lightning

| Spell | Tier | Int | Cost | Cooldown | Range | Effects | Description |
|---|---|---|---|---|---|---|---|
| Spark | 1 | 8 | 5 mana | 4 | 8 | 5 damage, jumps 1x, 4 damage, 80% each | A fast spark that jumps to another enemy. |
| Thunderclap | 1 | 12 | 12 mana | 14 | self | 7 damage, frozen 1t (30%), jumps 1x, 5 damage, 80% each | Shocks everyone next to you, sometimes stuns them, and jumps on. |
| Ball Lightning | 2 | 19 | 24 mana | 18 | 8 | 7 damage, jumps 1x, 5 damage, 80% each | A slow orb that drifts through every enemy in its way and shocks another beside each. |
| Chain Lightning | 2 | 17 | 20 mana | 14 | 7 | 11 damage, jumps 3x, 9 damage, 80% each | Lightning that jumps from enemy to enemy. |
| Disintegrate | 2 | 20 | 28 mana | 20 | 10 | 20 damage | A beam that hits every enemy in a line. |
| Call Lightning | 3 | 26 | 38 mana | 24 | 8 | 20 damage, jumps 2x, 12 damage, 80% each | A thunderbolt from above that forks to more enemies. |

### Frost

| Spell | Tier | Int | Cost | Cooldown | Range | Effects | Description |
|---|---|---|---|---|---|---|---|
| Frost Bolt | 1 | 8 | 6 mana | 5 | 8 | 7 damage, slow 3t, 15% freeze | A shard of ice that slows and sometimes freezes. |
| Rime Field | 1 | 11 | 12 mana | 16 | 7 | ground 5t, each turn: 2 damage, each turn: slow 2t, 15% freeze | A field of ice that slows and sometimes freezes everyone in it. |
| Frost Nova | 2 | 16 | 20 mana | 18 | self | 5 damage, slow 3t, 40% freeze | Frost explodes from you, slowing everyone around you and often freezing them. |
| Glacial Spike | 2 | 17 | 20 mana | 14 | 7 | 14 damage, slow 4t, 50% freeze | A spike of ice erupts under an enemy and often freezes it. |
| Blizzard | 3 | 27 | 40 mana | 28 | 7 | ground 4t, each turn: 4 damage, each turn: slow 2t, 10% freeze | A blizzard that slows and sometimes freezes everyone in it. |
| Shatter | 3 | 24 | 20 mana | 12 | 7 | 11 damage (+150% if chilled) | Cracks an enemy apart, much harder when it is cold. |

### Wind

| Spell | Tier | Int | Cost | Cooldown | Range | Effects | Description |
|---|---|---|---|---|---|---|---|
| Gust | 1 | 8 | 6 mana | 7 | 8 | 4 damage, push 3 | A fast blast of wind that throws an enemy back. |
| Tailwind | 1 | 9 | 9 mana | 25 | self | you: Hasted 12t | The wind at your back makes you faster. |
| Wind Step | 1 | 10 | 9 mana | 16 | 6 | you: teleport | Ride the wind to a free tile you can see. |
| Cyclone | 2 | 15 | 16 mana | 14 | self | 5 damage, push 3 | Hurls everyone next to you away. |
| Shifting Winds | 2 | 15 | 10 mana | 12 | 7 | swap, slowed 2t | Trade places with an enemy and slow it. |
| Vortex | 2 | 16 | 18 mana | 16 | 7 | 3 damage, pull 2 | Drags enemies toward its centre. |
| Hurricane | 3 | 27 | 40 mana | 26 | 7 | 10 damage, push 3 | Batters an area and flings everyone outward. |

### Two-school spells

| Spell | Schools | Tier | Int | Cost | Cooldown | Range | Effects | Description |
|---|---|---|---|---|---|---|---|---|
| Bloodstone Skin | Blood + Earth | 3 | 28 | 22% health | 30 | self | you: Bloodstone-skinned 12t | Your blood hardens into stone. |
| Crimson Storm | Blood + Lightning | 3 | 26 | 14% health | 12 | 7 | 12 damage, heals 1 per target, jumps 4x, 10 damage, 85% each, then heals 1 per target | Blood lightning that jumps from enemy to enemy and heals you. |
| Frozen Heart | Blood + Frost | 3 | 27 | 16% health | 18 | self | 10 damage, slow 3t, 60% freeze, heals 2 per target | Your blood turns to ice, freezes enemies around you and heals you. |
| Glacier Shell | Frost + Earth | 3 | 26 | 30 mana | 26 | self | slow 4t, 50% freeze, you: Glacier-shelled 14t | Glacier ice covers you and often freezes everyone next to you. |
| Hellblood | Blood + Fire | 3 | 27 | 16% health | 20 | 7 | 20 damage, burn 5 x4t, heals 8% of damage | Your blood ignites inside an enemy and heals you a little. |
| Magma Shell | Fire + Earth | 3 | 27 | 35 mana | 28 | self | burn 4 x4t, you: Magma-shelled 12t | Molten rock covers you and burns everyone next to you. |
| Noxious Gust | Poison + Wind | 3 | 26 | 25 mana | 10 | 8 | 3 damage, push 2, venom 3 x5t stacking | A toxic wind that pushes and poisons every enemy in a line. |
| Plague Blood | Blood + Poison | 3 | 26 | 11% health | 8 | 8 | 6 damage, venom 5 x6t stacking, heals 15% of damage | A bolt of tainted blood that poisons more with every hit and heals you a little. |
| Plasma Storm | Fire + Lightning | 3 | 30 | 45 mana | 24 | 7 | 14 damage, burn 3 x3t, jumps 1x, 8 damage, 80% each | Plasma that burns a group and jumps to one more enemy from each. |
| Polar Gale | Frost + Wind | 3 | 26 | 30 mana | 12 | 8 | 6 damage, push 2, slow 3t, 30% freeze | A freezing gale that pushes and slows every enemy in a line. |
| Rime Rot | Poison + Frost | 3 | 26 | 30 mana | 14 | 7 | venom 3 x8t, slow 4t, 20% freeze | Freezing rot that poisons a group for a long time. |
| Sandstorm | Earth + Wind | 3 | 27 | 35 mana | 26 | self | 4 damage, push 2, slowed 3t, you: Hasted 10t, you: Stone-warded 10t | Whirling sand scatters and slows enemies while it shields and speeds you. |
| Sanguine Gale | Blood + Wind | 3 | 26 | 11% health | 10 | 8 | 12 damage, push 2, heals 20% of damage | A red wind that throws back every enemy in a line and heals you. |
| Static Frost | Lightning + Frost | 3 | 27 | 33 mana | 12 | 7 | 10 damage, slow 2t, 25% freeze, jumps 3x, 8 damage, 80% each, then slow 2t, 25% freeze | Frozen lightning that jumps from enemy to enemy and slows each. |
| Tempest | Lightning + Wind | 3 | 28 | 40 mana | 22 | self | 6 damage, push 2, jumps 1x, 5 damage, 80% each, you: Hasted 8t | A storm bursts from you, blows enemies away and makes you faster. |
| Thermal Shock | Fire + Frost | 3 | 27 | 35 mana | 16 | 7 | 12 damage (+100% if chilled), burn 3 x3t, slow 3t, 30% freeze | Fire, then ice. Hits cold enemies much harder. |
| Thornrot Hide | Poison + Earth | 3 | 26 | 30 mana | 26 | self | venom 4 x5t, you: Thornrot-hided 12t | You grow a hide of rotten thorns and poison everyone next to you. |
| Thunder Ward | Lightning + Earth | 3 | 27 | 35 mana | 28 | self | 6 damage, jumps 1x, 5 damage, 80% each, you: Thunder-warded 12t | A ward of charged stone that strikes the enemies around you. |
| Toxic Pyre | Poison + Fire | 3 | 27 | 35 mana | 18 | 7 | ground 6t, each turn: burn 3 x2t, each turn: venom 3 x3t stacking | A pyre of poisoned flame that burns and poisons. |
| Venom Arc | Poison + Lightning | 3 | 26 | 30 mana | 10 | 7 | 8 damage, venom 3 x5t, jumps 3x, 6 damage, 80% each, then venom 3 x5t | Poisoned lightning that jumps from enemy to enemy. |
| Wildfire | Fire + Wind | 3 | 27 | 35 mana | 16 | 8 | 9 damage, push 1, burn 3 x4t | Wind-driven flame that burns and pushes every enemy in a line. |

## 18. Time magic

- **Time Sands** pay for rewinding. You start with 3. One takes back up to 3 turns, one per press. Your next action ends the rewind, and turns you didn't use are lost.
- **Dream Sands** pay for resting. You start with 1 and can hold 2. If you rewind past a rest, its Dream Sand comes back.
- Each new floor gives 2 Time Sands and 1 Dream Sand, up to your maximum, and only once.
- After a turn in which enemies took a quarter of your full health or more, the game reminds you that you can rewind. The settings can switch this off.
- A boss fight allows one Time Sand of rewinding. You can't go back to before the fight, or into it once it is over.
- Foresee is free and shows 3 turns ahead, assuming you wait.
- The game remembers the last 100 turns for rewinding.
- Rewinding also restores the dice, so repeating the same action gives the same result, unless your Echo changes the fight.

### Your Echo

After you rewind, your next action releases an Echo: a copy of you made of golden sand and the colors of your class. What it does depends on your class.

| Class | Your Echo |
|---|---|
| Warrior | The toughest enemy you killed in the erased turns is doomed. The Echo kills it on the same turn as before, wherever it is. If the Echo dies first, the enemy lives |
| Rogue | Click a tile up to 12 tiles away. The Echo runs there, everyone who saw you follows it, and it fights for 5 turns. You are hidden for 3 turns or until you attack, and your first stab is a backstab |
| Berserker | For 5 turns, Fury still counts the health you had at the end of the erased turns |
| Paladin | The Echo walks to where you pressed R, one step a turn, and Holy Ground walks with it. There it kneels. It lasts 5 turns, and enemies ignore it and can't hurt it. It works beside your own Holy Ground, and your Holy Ground talents count for it |
| Monk | One copy for each rewound turn. Each hits a different enemy for one full punch and kicks it to the same spot. There they hurt each other and lose a turn. A lone enemy takes all the hits instead |
| Ranger | The Echo fires four homing arrows at four different enemies and fades. Each is a full shot with your own bow and the full distance bonus. They never miss, and they find enemies you saw in the erased turns around corners. A lone enemy gets one arrow |
| Alchemist | A living flask, mixed from your erased turns. It walks to the enemies and bursts over 5x5 tiles like a bomb, without hurting you |
| Blood Warlock | The Echo bursts at its end. It hurts everyone within 2 tiles and heals you for half of that |
| Elementalist | At its end, the Echo casts the fusion spell of your first two elements at half strength. Shields and speed go to you |

**The Alchemist's recipe.** Each erased turn is an ingredient:

| You did | Ingredient | Effect of each |
|---|---|---|
| Hit something | Acid | No Defense for 2 turns |
| Moved | Tar | Slowed for 2 turns |
| Threw a bomb or cast a spell | Fire | +50% damage |
| Anything else | Stone | Can't act for 1 turn, at most 1 for bosses |

Your own bomb also sets the flask off, and a potion in that bomb joins the mix.

**Better Echoes.** At levels 8 and 18 you pick 1 of 2 upgrades for your Echo. All of them are in [SANDS_DESIGN.md](SANDS_DESIGN.md).

What all Echoes share:

- **Length:** one turn for each turn you rewound, unless your class says otherwise. Rewinds in a row add up to one Echo. A new rewind replaces the old Echo.
- **Repeated turns:** the Echoes of the Warrior, Berserker, Blood Warlock and Elementalist take the same steps and strike the same tiles. If the enemy has moved away, they miss.
- **What it repeats:** moves, attacks, abilities, spells and shots. Items, looting and waiting become a pause. Nothing it uses is taken from you, and its arrows can't be picked up.
- **Damage:** half of the final hit, after Defense and crits, but at least 1, unless your class says otherwise. Burning and other damage over time from spells and arrows is halved too.
- **Body:** half your maximum health, defense, dodge, block and stealth. Its speed is the same as yours.
- **Enemies:** they can notice it and attack it, except for the Paladin's. They go for whichever of you is nearer, or pick at random when you are equally near. It doesn't block tiles.
- **Kills** by your Echo give you the XP and loot.
- It can't follow you up or down stairs. Foresee includes it.

## 19. Things that don't work as described

Found in the code while writing this guide. None are fixed yet.

- **Some ranges are longer than your sight.** Thirteen bows and crossbows reach 9 to 13 tiles, and a few spells reach 10, but you see about 8.
- **Lifesteal texts say "melee damage"**, but arrows also heal you.

