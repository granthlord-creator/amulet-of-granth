# Loot in other roguelikes, and what it means for ours

Written on 2026-12-27. Nothing here is built, and [ITEM_DESIGN.md](ITEM_DESIGN.md) is unchanged.

**Decided by Kemal on the same day:** drafts A, B, E, F and G are good. C and D wait. The numbers and the exact traits are still *proposals*. How A and B fit into real build variety is in [BUILD_VARIETY.md](BUILD_VARIETY.md).

The numbers for other games come from their current source code, linked at the end. Percentages for DCSS are worked out from its formulas for dungeon floor 10. Ours come from 300 generated runs, described in section 2.

## 1. How the others do it

### Dungeon Crawl Stone Soup (DCSS)

DCSS has three layers, and no list of prefixes and suffixes that stack:

| Layer | What it is | How often on floor 10 |
|---|---|---|
| **Ego** (called "brand" on weapons) | One special property, like our Awakened or Magic | About 8% of weapons, 3% of body armour, over 20% of small pieces such as gloves and boots |
| **Randart** | A random name with several random properties, like our Legendary | About 3% of weapons and armour |
| **Unrandart** | Handmade, like our Unique | 1 in 20 of the randarts |

What makes it work:

- **Each weapon type has its own ego table.** Axes, maces and long blades favour different brands. Version 0.34 went further and gave weapon types an ego that only they can have: axes that strike every sixth attack for triple damage, maces that push enemies into walls.
- **Small pieces have short lists.** Boots can only roll 4 egos and gloves 7, so you know what to hope for.
- **Randarts often have a price.** About 38% roll at least one drawback, such as noise, no teleporting or a weakness. Each drawback adds one more good property.
- **Randarts stay readable.** They stop at about 4 properties. Extra quality makes a property bigger instead of adding another.
- **Some egos are a trade by themselves.** Heavy weapons hit harder but swing 50% slower. Ponderous armour gets extra enchantment but slows your steps.
- **Resistances are scarce on purpose.** The manual names them as an example of a real choice: few permanent sources, and most cost you something else.
- **Dull items are removed.** A weapon that rolls only +1 or +2 and no brand is turned back into a plain one.
- **They gave up on curses and guessing.** Sticky curses and plain items with a minus left in 0.27, and gear is identified as soon as you reach it.
- **Acquirement** offers up to 3 random items or gold, and you keep one.

### The other true roguelikes

| Game | Affixes | Best idea | Weak side |
|---|---|---|---|
| **Brogue** | One "runic" per weapon or armour. Half of all enchanted ones are bad | **Vaults:** several known items in cages, and you may take one. **Meters:** each floor without an Enchanting scroll makes the next more likely | Bad items mostly get left behind |
| **NetHack** | Almost none. Plus or minus numbers, blessed or cursed, and handmade artifacts | Each artifact exists once per game, and every one found makes the next rarer | Knowledge from a wiki matters more than choices |
| **Angband** | Fixed packages with a name, such as "Defender" or "of Westernesse" | Each package has a **depth range**, so weak ones stop appearing. Curses are drawbacks you can live with, and a cursed item rolls as if found deeper | Built on huge piles of loot |

### What they agree on

1. One strong property beats five small ones.
2. The base item decides which properties make sense.
3. The best finds ask for something in return.
4. Luck decides **what** you find, but the game makes sure you find **something**.

## 2. What our game gives today

300 runs were generated, floors 1 to 14 of the Dungeon, with every monster killed and every item picked up. Real runs find less.

| Per run | Average | Unlucky tenth | Lucky tenth |
|---|---|---|---|
| Gear without ammunition | 74 | 67 | 82 |
| Plain | 33 | 27 | 40 |
| Awakened | 16 | 12 | 20 |
| Magic | 25 | – | – |
| Legendary | 0.4 | 0 | 1 |
| Scrolls of Enchant Weapon | 1.8 | 0 | 4 |
| Scrolls of Enchant Armor | 1.8 | 0 | 3 |

- **17% of runs have no Enchant Weapon at all**, and 16% no Enchant Armor.
- **Over 40% of runs have no Awakened sword.** Daggers, axes and maces are the same.
- **69% of runs have no Legendary.**
- **Resistance reaches 53%** for an average element, if you wear the best piece for it in every slot. Our goal is fights balanced for 30% to 50%, and the Dungeon only uses the three weakest materials.

## 3. Comparison

**Already as good or better**

- One trait per item, in one line. DCSS and Brogue arrived at the same rule.
- Traits like Springing or Slippery change how you move. Many DCSS egos are only a number.
- Traits are limited by slot, as in DCSS.
- Loot lies off the direct path, as in Brogue.
- Gear is known on sight, which DCSS only reached after years.

**Where we fall behind**

| | They | We |
|---|---|---|
| **Price** | 38% of DCSS randarts have a drawback | Only 1 of our 42 traits has one: Reckless. A ranked item always beats its plain version, so there is little to decide |
| **Weapon identity** | Own tables and own egos for each weapon type | A dagger and a warhammer share the same 7 traits. The dagger adds one, Silent |
| **Choice** | Brogue's vaults show several items | One Acquirement scroll per branch |
| **Bad luck** | Brogue's meters even it out | Enchant scrolls are pure luck |
| **Resistances** | Scarce, and a sacrifice | A third of all gear is Magic, with nothing to give up |

## 4. Drafts

Sorted by how much they add for the work. All numbers are first guesses.

### Draft A: Difficult items

Awakened items woke up with a personality. Some of them woke up in a bad mood.

**The rule:** about 1 in 4 Awakened items rolls a *difficult* trait, which is clearly stronger but has a price. It is still one trait and one line, and you can always take the item off. They replace normal Awakened items, so there is no extra loot.

| Trait | Found on | Effect |
|---|---|---|
| **Boastful** | Melee weapons | +35% damage, but each kill can be heard across half the floor |
| **Jealous** | All weapons | +35% damage while nothing else you wear is Awakened |
| **Impatient** | Melee weapons | Swings 20% faster, but a turn spent waiting halves your next hit |
| **Sulking** | All weapons | +30% damage, but nothing extra for 10 turns after you put it on |
| **Fussy** | Staves, wands, orbs | Spells of the school you cast most deal 25% more, all others 25% less |
| **Heavy-hearted** | Chainmail, plate | 50% more Defense, but -2 Speed |
| **Clingy** | Shields | Blocks 10% more often, but you can't step away from an enemy next to you |
| **Proud** | Helmets | +12% crit chance, but potions heal you half as much |
| **Nervous** | Boots | +2 Speed while an enemy sees you, but monsters notice you sooner |
| **Greedy** | Belts | Potions are 50% stronger, but each has a 1 in 4 chance to use up a second one |

**Why it fits:** the names already sound like moods, and this follows your rule of real costs. Jealous alone creates a new way to build a hero.

### Draft B: Traits that belong to one weapon

Each weapon family gets one trait that only it can have. The shared traits stay.

| Trait | Only on | Effect |
|---|---|---|
| **Twisting** | Dagger | Hits on an unaware enemy also make it bleed |
| **Dueling** | Sword | +25% damage while only one enemy is next to you |
| **Sweeping** | Axe, Greataxe | Enemies beside your target take 30% more of the damage |
| **Tolling** | Mace | Every fifth hit stuns for a turn |
| **Looming** | Greatsword | An enemy that steps next to you takes half a hit |
| **Quaking** | Warhammer | Hits push the enemy back a tile. A wall behind it stuns it |
| **Far-sighted** | Bows | +8% damage for each tile beyond 4 |
| **Pinning** | Crossbows | The first shot at an unhurt enemy roots it for a turn |

Traits also get a **weight for each base**, as in DCSS. Eager would be common on slow, heavy weapons, and the four elements on fast ones. Today every allowed trait is equally likely.

**Watch out for:** Rangers already deal more damage at a distance, so Far-sighted needs a test with them. Tolling needs the same guard as Crushing, never twice in a row.

### Draft C: The Undecided Room

Our version of Brogue's vault, built on time magic.

Three items stand on pedestals and flicker, because time has not decided which one was left here. You can read all three. Touch one and it becomes real. The other two never existed.

- **Always three different kinds**, and all of them something your hero can wear.
- **One is always difficult** (Draft A), so there is a tempting risky choice.
- **How often:** one between floors 3 and 7, one between 9 and 13. Each replaces one normal piece of gear on its floor.
- **Rewinding** undoes the choice, so changing your mind costs Sand.
- **Other branches** get their own look, as with the special rooms. In the Crypts, three dead nobles each offer you what they were buried with.

Acquirement already rolls three wearable items and lets you keep one, so much of this exists. The room, the pedestals and the flicker are new.

### Draft D: Enchant scrolls that even out

As in Brogue, each floor without an Enchant scroll makes the next one more likely, and finding one makes it less likely again.

- **Goal:** the same average as today, about 2 of each in the Dungeon, but almost always between 1 and 3.
- **Nothing is shown.** The player never sees a promise.

This is a small change, and the only one that directly removes unlucky runs.

### Draft E: Resistances that cost something

- **Fewer Magic pieces:** armour and shields from 20% to 14% in the Dungeon. Rings, capes, belts and amulets from 76% to 60%, with the rest going to Awakened.
- **Opposed rings:** 1 in 3 Magic rings is an extreme one, such as *Ring of Embers*: double fire resistance, but a frost weakness of half that size. Fire stands against frost, and venom against lightning.
- **Match the branch:** half of all Magic items carry the resistance that the branch calls for. This is already in ITEM_DESIGN.md, but not built.

### Draft F: Legendaries with a flaw

Legendaries stay about stats and resistances, as you decided. 1 in 3 gets a **flaw**, for example -10% venom resistance or -2 Vitality, and one more good stat in return.

They are so rare that few players would notice, so this can wait.

### Draft G: Less to step over

More than 40% of the gear in a run is plain weapons and armour. Two ways to help:

- **Reroll once** when a plain piece has a worse material than the floor's usual one.
- **Build the Scroll of Transfer** from ITEM_DESIGN.md, so a good plain base stays worth keeping.

## 5. What we should not copy

- **Curses that stop you from taking an item off.** DCSS and Angband both removed them.
- **Gear you have to identify.** It adds steps, not decisions.
- **Items that are only bad.** They become litter.
- **Long lists of affixes.** They would break your rule of short, noticeable effects.
- **Gifts from gods.** They suit us, but should wait for your God system.

## 6. Suggested order

1. **Drafts A and B together.** Both are mostly new traits, and they answer the two biggest gaps.
2. **Draft D**, because it is small.
3. **Draft C**, which gets better once difficult items exist.
4. **Draft E**, after a playtest, because it moves the balance of every elemental fight.
5. **Drafts F and G** whenever they fit.

New time traits are left out on purpose, because you want to rebuild the time mechanic first.

## Sources

- DCSS: [item generation](https://github.com/crawl/crawl/blob/master/crawl-ref/source/makeitem.cc), [randart properties](https://github.com/crawl/crawl/blob/master/crawl-ref/source/artefact.cc), [ego tables](https://github.com/crawl/crawl/blob/master/crawl-ref/source/item-prop.cc), [acquirement](https://github.com/crawl/crawl/blob/master/crawl-ref/source/acquire.cc), [changelog](https://github.com/crawl/crawl/blob/master/crawl-ref/docs/changelog.txt), [manual with the design goals](https://github.com/crawl/crawl/blob/master/crawl-ref/docs/crawl_manual.rst)
- Brogue CE: [items](https://github.com/tmewett/BrogueCE/blob/master/src/brogue/Items.c), [vaults and meters](https://github.com/tmewett/BrogueCE/blob/master/src/variants/GlobalsBrogue.c)
- NetHack 3.7: [item creation](https://github.com/NetHack/NetHack/blob/NetHack-3.7/src/mkobj.c), [artifacts](https://github.com/NetHack/NetHack/blob/NetHack-3.7/src/artifact.c)
- Angband: [item creation](https://github.com/angband/angband/blob/master/src/obj-make.c), [ego items](https://github.com/angband/angband/blob/master/lib/gamedata/ego_item.txt), [curses](https://github.com/angband/angband/blob/master/lib/gamedata/curse.txt), [4.2.0 changes](https://games.softpedia.com/progChangelog/Angband-Changelog-120485.html)
