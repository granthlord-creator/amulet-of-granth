# Item design

The plan for items. Step 1 and step 2 of the building order are in the game, the rest is not.

- **Decided** means Kemal chose it.
- *Proposal* means Claude suggested it. Change or cross out anything.

## 1. The five ranks

**Decided:** the five ranks, their names and what each is for. *Proposals:* the shares and the colours.

| Rank | What it is | Example | Share of gear | Colour |
|---|---|---|---|---|
| **Plain** | A base in a material | Steel Gauntlets | Weapons 88%, later 82%. Armour 70%, later 62% | White |
| **Magic** | A plain item with one resistance | Steel Gauntlets of Frost Resistance | Armour 20%, later 24% | Blue |
| **Awakened** | A plain item with one trait and two affixes | Crushing Steel Gauntlets | Weapons 12%, later 17%. Armour 10%, later 13% | Purple |
| **Legendary** | A random name with random stats, for resistances and stats and not for new mechanics | Steel Gauntlets of Crotux | 0.3%, later 0.6% | Gold |
| **Unique** | Handmade and always the same | The Quill, Vexil's dagger | Side bosses, and 0.1% of random drops | Orange |

Why "Awakened": the traits sound like personalities. Hungry, Stubborn, Watchful and Regretful items feel like they woke up.

**Also decided**

- Items about time magic are a big part of the loot.
- Monsters fight with the habit of the weapon they hold.
- A dead hero's weapon can come back in a later run. This needs hero names first, see [TO_ADD.md](TO_ADD.md).
- Item bases are settled before anything is built.
- All 40 bases in this file stay. Their numbers are still drafts.
- Late in the game there are more materials next to void: heavenly and demonic.

## 2. Materials

**Decided:** weapons climb a ladder: rusty, iron, steel, orichalcum, elven, void.

*Proposals:* the danger ranges and the character of each tier. The wood, leather and cloth ladders stay as drafted. Danger is the number from [BRANCH_DESIGN.md](BRANCH_DESIGN.md).

| Tier | Danger | Metal | Wood | Leather | Cloth | Strength | Character |
|---|---|---|---|---|---|---|---|
| T1 | 1-5 | Rusty | Cracked | Worn | Ragged | 70% | Weak |
| T2 | 4-14 | Iron | Oak | Hide | Linen | 100% | Plain |
| T3 | 12-24 | Steel | Yew | Hardened | Silk | 140% | Stronger |
| T4 | 22-33 | Orichalcum | Ironwood | Wyvern | Runewoven | 180% | Enchants up to +7 instead of +5 |
| T5 | 30-40 | Elven | Elven | Elven | Elven | 220% | Weapons swing 10% faster. Heavy armour costs half the Stealth |
| T6 | 38+ | Void, Heavenly or Demonic | the same | the same | the same | 280% | Three materials to choose from, see below |

An item's name is its material plus its base: Steel Mace, Yew Longbow, Wyvern Hood, Silk Robe.

### The last three materials

**Decided:** heavenly and demonic stand beside void. *Proposals:* everything in the table, and the name "demonic" instead of "demonized" because it is shorter.

All three are tier 6 and equally strong, so none of them replaces another. The base numbers are the same and only the character differs.

| | Void | Heavenly | Demonic |
|---|---|---|---|
| **Idea** | Nothing stops it | Protects you | Power at a price |
| **Weapons** | Ignore 25% of Defense | +25% damage to undead and demons, and each kill heals you a little | +20% damage, but each hit costs you 1 health |
| **Staves, wands, orbs** | Every tenth spell is free | Healing and shield spells are 25% stronger | +15% spell damage, but spells also cost a little health |
| **Each armour piece or shield** | +4% to every resistance | 4% less damage from melee and arrows | +3% damage dealt, but 4% less healing |
| **Look** | Black with drifting purple edges | White and gold, softly glowing | Dark red with burning cracks |
| **Found in** | The Void, Granth's Lair | The High Court, rarely in Granth's Lair | The Pact Halls, rarely in the Depths and Granth's Lair |

- **Mixing is allowed.** There is no bonus for wearing a full set.
- **Paladins** can't use Demonic weapons, and **Blood Warlocks** can't use Heavenly weapons (decided, see [CLASS_DESIGN.md](CLASS_DESIGN.md)).
- **Vampires** can use heavenly gear, but lose a little health when they put it on.
- **Each has its own side branch:** The Void, The High Court and The Pact Halls, all in [BRANCH_DESIGN.md](BRANCH_DESIGN.md).

## 3. Melee and magic weapons

*Proposal.* The T columns show damage. A swing time of 75% is fast and 170% is slow. The habits are ideas Kemal likes; their exact numbers come later.

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Swing | Hands | Habit |
|---|---|---|---|---|---|---|---|---|---|
| **Dagger** | 2 | 3 | 4 | 5 | 7 | 8 | 75% | 1 | Anyone can backstab for x1.5. Rogues, who already can, hit even harder |
| **Sword** | 3 | 4 | 6 | 7 | 9 | 11 | 100% | 1 | After a dodge or block, your next hit is free |
| **Axe** | 3 | 4 | 6 | 7 | 9 | 11 | 105% | 1 | Also hits enemies beside the target |
| **Mace** | 4 | 5 | 7 | 9 | 11 | 14 | 120% | 1 | Each hit cracks the target's Defense |
| **Spear** | 3 | 4 | 6 | 7 | 9 | 11 | 110% | 1 | Hits two tiles in a line |
| **Greatsword** | 6 | 8 | 11 | 14 | 18 | 22 | 150% | 2 | Staggers. The fastest of the three |
| **Greataxe** | 6 | 8 | 11 | 14 | 18 | 22 | 165% | 2 | Staggers, also beside the target, but briefly |
| **Warhammer** | 7 | 10 | 14 | 18 | 22 | 28 | 170% | 2 | Staggers the longest |
| **Staff** | 2 | 3 | 4 | 5 | 7 | 8 | 110% | 2 | Strong spell boost |
| **Wand** | 2 | 3 | 4 | 5 | 6 | 7 | 100% | 1 | Small spell boost, leaves a hand free |

- **Built on 2026-12-27:** all habits, the Spear, staves, wands, orbs and the traits around them. The list with the final numbers is [BUILD_CHANGES.md](BUILD_CHANGES.md), and it counts where it differs from this page.
- **Built after the playtest:** normal attacks with axes also hit enemies beside the target, 30% with an Axe and 50% with a Greataxe. The Greataxe was slower than the Greatsword with nothing to show for it, so now it has the same damage and hits the group.
- **Metal:** everything except the staff and wand, which are wood.
- **Two weapons:** works as today. The off hand adds half its damage.

Spell boost of the two magic weapons:

| Base | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| **Staff** | 5% | 10% | 18% | 26% | 34% | 45% |
| **Wand** | 3% | 5% | 9% | 13% | 17% | 22% |

## 4. Bows and crossbows

*Proposal.* All are wood and need two hands.

**Changed after the playtest:** shooting was too quick, so enemies died before they arrived. Now 100%, 115% and 160% for the bows, and 130%, 165% and 210% for the crossbows. The Repeating Crossbow got the damage of a Hunting Bow in return. The current numbers are in [GAME_GUIDE.md](GAME_GUIDE.md).

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Draw time | Reach | Ignores Defense | Feel |
|---|---|---|---|---|---|---|---|---|---|---|
| **Shortbow** | 2 | 3 | 4 | 5 | 7 | 8 | 85% | 6 | – | Quick |
| **Hunting Bow** | 3 | 4 | 6 | 7 | 9 | 11 | 100% | 7 | – | Balanced |
| **Longbow** | 5 | 7 | 10 | 13 | 15 | 20 | 150% | 8 | – | Slow and strong |
| **Repeating Crossbow** | 2 | 3 | 4 | 5 | 7 | 8 | 80% | 6 | 10% | Quick |
| **Light Crossbow** | 4 | 5 | 7 | 9 | 11 | 14 | 130% | 7 | 25% | Balanced |
| **Heavy Crossbow** | 6 | 8 | 11 | 14 | 18 | 22 | 175% | 8 | 40% | Slow, best against armour |

- **Reach** stops at 8, because you can't see much further. Some of today's bows reach 13.
- **Arrows and bolts** have no materials. Today's kinds stay and add their own effect.
- **Extra shots and piercing** become traits or uniques instead of bases.
- The open idea of wearing a melee and a ranged weapon together fits this table, but isn't decided.

## 5. Off hand

**Decided:** everyone can block with a shield. Warriors and Paladins add their class bonus on top, and Berserkers still refuse shields. *Proposal:* the numbers. The T columns show Defense.

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Block | Weight |
|---|---|---|---|---|---|---|---|---|
| **Buckler** (metal) | 2 | 3 | 4 | 5 | 7 | 8 | 5% | Light |
| **Kite Shield** (metal) | 4 | 6 | 8 | 11 | 13 | 17 | 10% | Medium |
| **Tower Shield** (metal) | 8 | 12 | 17 | 22 | 26 | 34 | 15% | Heavy, costs 1 Speed |

**Orb** (wood names) is the caster's off hand. It has no Defense and boosts spells instead:

| Base | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| **Orb** | 3% | 5% | 9% | 13% | 17% | 22% |

A wand with an orb is about as strong as a staff. Wand and buckler is the safer choice.

## 6. Armour

*Proposal.* The T columns show Defense. Defense is about three times today's scale, so that every material is a real step up. It only works with the new Defense formula, so expect these numbers to move.

**Body**

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Extra |
|---|---|---|---|---|---|---|---|
| **Robe** (cloth) | 2 | 3 | 4 | 5 | 7 | 8 | Spell boost, see below |
| **Jerkin** (leather) | 4 | 6 | 8 | 11 | 13 | 17 | +6 Stealth |
| **Chainmail** (metal) | 8 | 12 | 17 | 22 | 26 | 34 | Heavy: -8 Stealth |
| **Plate** (metal) | 13 | 18 | 25 | 32 | 40 | 50 | Heavy: -8 Stealth and -1 Speed |

**Helmet, gloves and boots**

| Base | T1 | T2 | T3 | T4 | T5 | T6 | Slot | Extra |
|---|---|---|---|---|---|---|---|---|
| **Cowl** (cloth) | 2 | 3 | 4 | 5 | 7 | 8 | Helmet | Spell boost, see below |
| **Hood** (leather) | 2 | 3 | 4 | 5 | 7 | 8 | Helmet | +3 Stealth |
| **Helm** (metal) | 4 | 6 | 8 | 11 | 13 | 17 | Helmet | Heavy: -8 Stealth |
| **Wraps** (cloth) | 2 | 3 | 4 | 5 | 7 | 8 | Gloves | Bare-fist damage, so Monks can grow too, see below |
| **Gloves** (leather) | 2 | 3 | 4 | 5 | 7 | 8 | Gloves | +3% crit chance |
| **Gauntlets** (metal) | 4 | 6 | 8 | 11 | 13 | 17 | Gloves | Heavy: -8 Stealth |
| **Sandals** (cloth) | 2 | 3 | 4 | 5 | 7 | 8 | Boots | Mana, see below |
| **Boots** (leather) | 2 | 3 | 4 | 5 | 7 | 8 | Boots | +3 Stealth |
| **Greaves** (metal) | 4 | 6 | 8 | 11 | 13 | 17 | Boots | Heavy: -8 Stealth |

**What cloth gives**

| Base | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| **Robe**, spell boost | 3% | 5% | 9% | 13% | 17% | 22% |
| **Cowl**, spell boost | 1% | 2% | 3% | 4% | 6% | 7% |
| **Wraps**, fist damage | +1 | +2 | +3 | +4 | +5 | +6 |
| **Sandals**, mana | +2 | +4 | +6 | +8 | +10 | +12 |

**Stealth and crit don't grow with materials.** Full leather gives +12 Stealth on every tier. Otherwise a late Rogue would never be noticed. The -8 per heavy piece is today's rule.

**Defense of a full outfit** (body, helmet, gloves, boots, no shield)

| Outfit | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| **Cloth** | 8 | 12 | 16 | 20 | 28 | 32 |
| **Leather** | 10 | 15 | 20 | 26 | 34 | 41 |
| **Chainmail** | 20 | 30 | 41 | 55 | 65 | 85 |
| **Plate** | 25 | 36 | 49 | 65 | 79 | 101 |

## 7. Pieces without materials

**Decided and built instead:** rings and amulets are made of Ruby, Sapphire, Topaz or Emerald, and capes and belts of Salamander, Winterwolf, Thunderbird or Basilisk. Each gives half a Magic resistance, all are equally common, and they can be plain. The numbers are in [GAME_GUIDE.md](GAME_GUIDE.md), section 16.

*Older proposal, not built.* These have no tiers. Each gives one small fixed bonus, and their traits get stronger with danger.

| Base | Slot | Gives |
|---|---|---|
| **Cloak** | Cape | Stealth |
| **Mantle** | Cape | A resistance |
| **Belt** | Belt | Stronger potions |
| **Girdle** | Belt | Health |
| **Ring** | Ring | Nothing by itself, so it is never plain |
| **Amulet** | Amulet | Nothing by itself, so it is never plain |
| **Hourglass** | Amulet | +1 Time Sand, and only gets time traits |

## 8. Defense and resistances

**Decided:** resistances are part of the item system, and random legendaries are a main source of them.

**Built and playtested:** the formula, the 75% limit, split hits, enemy arrows meeting Defense and shields, and four resistances (not Void). Today's items use about three times their old Defense, and monsters hit 20% softer. Until Magic items exist, eight normal items carry a small resistance.

*Proposal:* everything else below, except the rules marked as decided.

### One rule

**Decided:** **Defense stops physical damage. Resistances stop elemental damage.** Neither helps against the other.

| Damage | Stopped by | Comes from |
|---|---|---|
| Physical | Defense | Weapons, claws, arrows, boulders |
| Fire | Fire resistance | Cultists, burning, the Depths |
| Frost | Frost resistance | Wraiths and shamans, the Crypts |
| Lightning | Lightning resistance | Storm Callers, the High Court |
| Venom | Venom resistance | Snakes, witches, all poison, the Sewer |
| Void | Void resistance | The Void and Granth's Lair. Rare and late |

- **Mixed hits are split.** An Ash Cultist's blow is half physical and half fire, and each half meets its own protection.
- **Bleeding** ignores Defense. That is what makes it dangerous.
- **Poison and venom resistance** are two separate stats today. They become one.

### The formulas

```
physical damage blocked  = Defense / (Defense + 50)
elemental damage blocked = resistance
both stop at 75%
```

| Defense | 10 | 25 | 50 | 100 | 150 and more |
|---|---|---|---|---|---|
| Blocked | 17% | 33% | 50% | 67% | 75% |

- **Monsters use the same Defense formula**, so fast, light weapons still hurt armoured enemies.
- **Weaknesses** are negative resistances. At -50% you take half again as much.
- **Immunity** from a race, such as a Gargoyle's to poison, ignores the 75% limit. Items can never give it.
- **Enchanting armour** gives +3 Defense instead of +1, to match the new scale.

### Order of protection

1. Step out of the way of arrows and spells, as today
2. Dodge against melee, block against melee and arrows
3. Defense or resistance
4. Brace and other guards
5. Shield points
6. Health

### Magic items

**Decided:** Magic items are plain items with one resistance. They fill gaps when legendaries don't bring the resistance you need. *Proposals:* the details.

| | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| Resistance | 8% | 12% | 16% | 20% | 24% | 30% |

- **Always the same size**, equal to the best single roll of a legendary. So Magic is the reliable choice, and a legendary is the richer one.
- **Found on** armour, shields, capes, belts, rings and amulets. Not on weapons.
- **Half of them match the branch.** The Crypts drop more Frost Resistance, the Sewer more Venom Resistance.
- **Void Resistance** starts at tier 5.

### Legendary names

**Decided:** names are completely random, and you should never meet the same one in another run.

- The game builds each name from random sounds. There is no list of names or titles. Examples from a test: Zukethneir, Vrety, Kajastot, Prambrybho.
- Chance alone isn't enough: in a test, about 1 in 4,000 names came up twice. So the game remembers used names on your computer and rolls again if one returns.
- A name is saved with its run, so loading a game never changes it.
- Rude words are filtered out.

### Random legendaries

Each has 5 random stats, or 6 from tier 5. (The simulation below still used 4 and 5.) No stat appears twice. About 45% of them are resistances, and the rest are attributes, health, mana, Defense, crit, Stealth and similar. The base keeps its normal numbers and weapon habit.

| Roll | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| One resistance | 5-8% | 8-12% | 11-16% | 15-20% | 18-24% | 22-30% |
| One attribute | 1-2 | 2-3 | 2-4 | 3-5 | 4-6 | 5-8 |

The gem or hide of rings, amulets, capes and belts has no tier, so danger decides the tier of their rolls.

Average resistance to each element, and to your best one, in a simulation with legendaries only:

| Legendaries worn | T2 | T4 | T6 |
|---|---|---|---|
| 2 | 7%, best 15% | 12%, best 27% | 22%, best 44% |
| 4 | 14%, best 26% | 24%, best 45% | 43%, best 69% |
| 6 | 21%, best 36% | 36%, best 61% | 58%, best 75% |

### Balance goals

- **Never require 75%.** Loot is random and there is no trading, so fights are balanced for about 30% to 50%. The limit is a reward.
- **Swap for the branch.** A spare venom ring is worth its bag space because the Sewer is coming.
- **Every branch has a theme**, but no branch uses only one kind of damage.

### Average hits you survive

A rough model: an average monster, 1/3 of level-up points in Vitality, no dodge, block or healing. Monster attack starts at 3 and grows by 0.6 per danger.

| Danger | Cloth | Leather | Chainmail | Plate | Plate and tower shield | Elemental hits at 0% / 50% / 75% |
|---|---|---|---|---|---|---|
| 1 | 11 | 11 | 13 | 14 | 16 | 9 / 19 / 38 |
| 10 | 7 | 8 | 9 | 10 | 12 | 6 / 12 / 24 |
| 30 | 7 | 7 | 10 | 11 | 13 | 5 / 10 / 19 |
| 50 | 7 | 8 | 12 | 13 | 16 | 4 / 9 / 18 |

The model stays steady for all 50 danger levels, which today's formula can't do.

**Warning:** this makes early fights deadlier, because armour no longer cancels whole hits. In the model, a floor 1 hit on a Warrior goes from about 1 damage to 3 or 4. Monster numbers have to be tuned in the same step.

## 9. Traits

**Decided:** the traits below, for Awakened items. Their numbers are still drafts. *Proposals:* the rules and the spare gear part.

A trait is one special effect on an Awakened item. It changes **what you do**, while a legendary changes **your numbers**.

### Rules

- **One trait per item**, one line of text.
- **The trait comes first in the name:** Merciless Steel Axe. Legendaries end with a name instead: Steel Axe of Crotux.
- **Each trait belongs to certain slots**, so you learn where to look for it.
- **Wearing the same trait twice does nothing extra.**
- **Traits don't grow with material.** A Springing pair of Hide Boots stays worth a thought next to plain Steel Greaves.
- **Monsters use the traits of the gear they wear**, where that makes sense.

**Decided and built:** rings, amulets, capes and belts have no fixed names. A Magic one also rolls one stat, and an Awakened one two affixes. The old named pieces come back later as uniques. The numbers and the new traits Vengeful, Overflowing, Thirsty, Slippery, Windswept, Fortifying and Braced are in [GAME_GUIDE.md](GAME_GUIDE.md), section 16.

**Decided and built:** weapons, shields and armour have ranks too. Magic is for armour and shields only, and Magic gear rolls no extra stat. Awakened gear rolls two affixes. In 1 of 4 items one of them is a resistance, and stats that fit the base are more likely. The odds are flat for each branch and are in [GAME_GUIDE.md](GAME_GUIDE.md), section 16. New traits came with it: Steady, Rallying, Feathered, Thoughtful, Flurrying and Soft. Monsters don't use traits yet.

### General traits

| Trait | Found on | Effect |
|---|---|---|
| **Fiery, Frozen, Venomous, Stormy** | Melee weapons | Today's four elements |
| **Eager** | Melee weapons | +40% damage to enemies at full health |
| **Merciless** | Melee weapons | +40% damage to enemies below a third of their health |
| **Hungry** | Melee weapons | Each kill heals 5% of your maximum health |
| **Silent** | Daggers, bows | Killing an enemy that hasn't noticed you hides you for 3 turns |
| **Piercing** | Bows, crossbows | Shots also hit the enemy behind the first |
| **Returning** | Bows, crossbows | Every shot that isn't burned up can be picked up again |
| **Resonant** | Staves, wands, orbs | Every third spell costs half its mana. On a staff, a quarter |
| **Restless** | Staves, wands, orbs | Killing with a spell shortens your other waiting times by 2 turns |
| **Steady** | Bows, crossbows | +30% damage if you didn't move last turn |
| **Answering** | Shields | A melee attacker you block loses its next turn |
| **Mirrored** | Shields | Blocked arrows fly back |
| **Rallying** | Shields | Each block heals 3% of your maximum health |
| **Thorned** | Body armour | Melee attackers take 4 damage |
| **Feathered** | Chainmail, plate | Half the Stealth loss and half the weight for spells, and no Speed loss |
| **Stubborn** | Body armour | Half again as much Defense while below a third of your health |
| **Watchful** | Helmets | The first hit from an enemy you hadn't seen is halved |
| **Clear-headed** | Helmets | Stuns, slows and freezes last half as long |
| **Thoughtful** | Helmets | A spell that fails costs nothing |
| **Quick-handed** | Gloves | Changing weapons takes no time |
| **Crushing** | Gloves | Your crits stun for a turn, but never twice in a row |
| **Flurrying** | Gloves | Every fourth melee hit lands twice |
| **Springing** | Boots | Your first step after a kill is free |
| **Sure-footed** | Boots | You can't be pushed, rooted or slowed by the ground |
| **Soft** | Boots | Monsters that can see you grow suspicious half as fast |
| **Smoky** | Capes | Once per floor, fog covers you when you drop below a third of your health |
| **Fading** | Capes | Suspicion fades twice as fast |
| **Thrifty** | Belts | 1 in 5 potions isn't used up |
| **Cleansing** | Belts | Every potion also cures poison and bleeding |
| **Reckless** | Rings | You deal 20% more and take 15% more damage |
| **Crowded** | Rings | +8% damage for each enemy next to you |
| **Lonely** | Rings | 15% less damage taken while only one enemy is in sight |
| **Guardian** | Amulets | Once per floor, a hit worth more than a third of your health is halved |
| **Mending** | Amulets | You recover health twice as fast over time |

### Time traits

**Decided:** time gear is a big part of the loot, with these traits.

| Trait | Found on | Effect |
|---|---|---|
| **Regretful** | Melee weapons, rings | Your first hit after a rewind is a sure crit |
| **Twin's** | Melee weapons, bows | Your Echo hits at full strength, but you deal 20% less |
| **Borrowed** | Boots | Your first two steps after a rewind are free |
| **Paradox** | Body armour | Your Echo bursts when it dies or fades, hurting enemies around it |
| **Lingering** | Capes | Your Echo stays 3 turns longer, standing still as bait |
| **Prophetic** | Helmets | You can peek one turn further |
| **Miserly** | Hourglasses, amulets | +6% damage for each Time Sand you hold |
| **Grateful** | Hourglasses, rings | The first kill by your Echo on each floor gives back 1 Time Sand |

- **They work together.** Regretful, Twin's and Paradox make one build around planned rewinds. Miserly is the opposite build: never rewind.
- **You can't cheat with them.** Rewinding also undoes putting an item on, so it must already be worn.
- **Boss fights** allow one Time Sand of rewinding and no peeking, since the [Sands rework](SANDS_DESIGN.md).
- **Build them last.** Kemal will rebuild the time mechanic first.

### Spare gear

- **Scroll of Transfer:** destroys an item and moves its trait and affixes onto a plain item, which becomes Awakened. The item must be allowed to have that trait.
- **Scroll of Enchantment** gives an element to a plain melee weapon only, which becomes Awakened. (built)

## 10. Uniques

**Decided:** the boss rewards, and that zany finds are insanely rare. *Proposals:* the rules.

### Rules

- **One effect that breaks a rule**, explained in one sentence. A price is allowed.
- **No resistances.** Wearing a unique leaves a gap for Magic and Legendary items to fill.

### Boss rewards: pick 1 of 3

| Boss | First | Second | Third |
|---|---|---|---|
| **Strandberg** | **Forge Hammer** (warhammer): hits shake the ground around the target | **The Gate** (tower shield): while you stand still, nothing gets through from the front | **Strandberg's Temper** (gauntlets): every hit you take adds damage until you calm down |
| **Khaki** | **The Deck** (orb): each spell draws a card you can see coming: double, free, or it burns you | **Oil Flask** (belt): once per fight, throw oil that can be lit | **Loaded Coin** (amulet): once per floor, bad luck becomes good luck |
| **Luna** | **Moon Brush** (wand): you leave a trail of paint that slows enemies | **Moon Cloak** (cloak): standing still makes you invisible | **Bubbling Jar** (belt): brews a random potion on each new floor |
| **Arocha** | **Broken Chains** (gauntlets): pull an enemy to you | **The Barbell** (warhammer): absurd damage, but you rest a turn after each swing | **Warden's Keys** (belt): open sealed treasure rooms |
| **The Echo** | **Torn Cloak** (cloak): blink once per floor | **Edge of Nothing** (sword): ignores all Defense | **Hollow Ring** (ring): half of all damage reaches you three turns later |
| **Vexil** | **The Quill** (dagger): damage becomes debt, collected all at once after five turns | **Vexil's Seal** (ring): use abilities before they are ready, for health | **Life Insurance** (amulet): saves you from death once, then takes a worn item |
| **Aurelith** | **Dawn Spear** (spear): hits everything in a line | **Halo** (helm): see enemies through walls, and they see you | **The Scales** (amulet): every fifth hit you take heals you |

### Zany finds

**Decided:** goofy items with a 0.1% chance on a random gear drop, at any depth. *Proposal:* 0.1% is the chance for any of them together, not for each one.

| Item | Effect |
|---|---|
| **The Loaf** (kite shield) | Escaped sourdough. It grows back whenever it blocks, and you can eat it once |
| **Pacifist's Knuckles** (wraps) | Enemies you beat surrender instead of dying. Full experience, no loot |
| **Crown of the Rat King** (helm) | Rats fight for you. Only rats |
| **The Door** (tower shield) | It's a door. Set it down in any corridor and close it behind you |
| **Spoon of Destiny** (dagger) | Always deals exactly 1 damage. The 100th hit on any enemy kills it, even a boss |
| **Emotional Support Skeleton** (cape) | Rides on your back and complains. Sometimes it blocks a hit with its face |
| **Boots of Dramatic Entrance** (boots) | Every door you open bursts apart and stuns whoever is near. There is no quiet option |

## 11. What happens to today's items

**Decided**

| What happens | Items |
|---|---|
| **Now a trait** | Ember Blade is Fiery, Viper Fang is Venomous, Frostbite is Frozen, Stormcaller is Stormy, Thornmail is Thorned |
| **Now a base** | War Axe, Hatchet, Greatsword, Warhammer, Chainmail, Plate, Buckler, Kite Shield, Tower Shield |
| **Returns later as a unique** | Heartseeker, Horned Helm, Ashbringer, Windrunner |
| **Dropped** | Plain stat items, such as Copper Ring or Skull Helm. Magic and Legendary items do that job |

- The four returning uniques get a stronger effect. Each hides in a hard, optional treasure room on the main line.
- *Proposal:* starting gear becomes tier 1, such as Rusty Sword and Worn Jerkin. Blood Warlocks start with a Cracked Wand.

## 12. Building order

*Proposal*

1. New Defense formula and resistances (done)
2. Item system, bases and materials (built: 33 bases, the effects of Void, Heavenly and Demonic come with their branches)
3. Weapon habits, staves, wands and orbs (built)
4. Monsters wearing gear
5. Magic items and legendaries, then Awakened items with general traits (built)
6. Time traits, after the time mechanic is rebuilt
7. Uniques, added with their bosses

## 13. Still open

Nothing big. Numbers marked as drafts or proposals are settled by playing.
