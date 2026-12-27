# Build variety

**The full list to build is in [BUILD_CHANGES.md](BUILD_CHANGES.md).** Where the two differ, that one counts.

Notes from 2026-12-27, before drafts A and B of [LOOT_RESEARCH.md](LOOT_RESEARCH.md) are built.

- **Decided** by Kemal: real build variety is a goal, and **every weapon must feel different from the others**.
- Everything else here is a *proposal*. Nothing is built.

## 1. How others do it

| Method | Who | How it works |
|---|---|---|
| **Weapons are rules, not numbers** | Brogue | A rapier lunges for triple damage if you leave one tile of space. A flail hits for free while you walk past enemies. A mace costs a turn to recover, but pushes. You *move* differently with each one |
| **Commitment** | Brogue | One rare scroll improves almost any item. Whatever you put them into becomes your build |
| **Independent choices** | DCSS | Species, background, god and trained skills. Each changes how the others play |
| **Setup and reward** | Slay the Spire | Some cards create a state, others pay you for it. Alone they are fine, together they are a build |
| **Giving something up** | All of them | No build is good at everything, so different runs want different items |

Brogue and DCSS were checked in their source code and manual. Slay the Spire is from general knowledge.

**In short:** variety doesn't come from the number of items. It comes from items that change what you *want to do*, and that fit together with something else.

## 2. Where we stand

**What shapes a hero today:** race, class, four talents (pick 1 of 2 each time), attribute points and gear. Perks are switched off.

**What holds variety back**

1. **Most weapons ask for the same play.** Axes hit enemies beside the target, and crossbows ignore some Defense. The rest differ in damage, speed and reach. The planned habits in ITEM_DESIGN.md are not built, and all three two-handed weapons would stagger there.
2. **Matching traits fight over one slot.** Every reward for blocking sits on shields, and every reward for potions sits on belts. You can wear only one of each, so they never combine.
3. **Some states have no reward.** Fire, frost, venom and bleeding are easy to cause, but no trait cares whether an enemy suffers from them.
4. **Enchant scrolls are no decision.** One is for the weapon, one for body armour, and both only add a number.
5. **Weapon identity misses four classes.** Monks fight bare-handed. Alchemists, Blood Warlocks and Elementalists all start with a dagger they hardly want, because staves, wands and orbs don't exist yet.

## 3. Proposal: three layers

### Layer 1: every weapon has a habit

It belongs to the base, so even a plain Rusty Sword has it from floor 1. Each habit makes you want a different position.

| Weapon | Habit | You want to |
|---|---|---|
| **Dagger** | 50% more damage to an unaware enemy, for everyone. Rogues hit even harder | Stay unseen |
| **Sword** | After a dodge or block, your next hit is free | Stand and duel |
| **Axe** | Also hits enemies beside the target (built) | Be surrounded |
| **Mace** | Each hit in a row on the same enemy breaks more of its Defense | Stay on one target |
| **Spear** (new) | Hits two tiles in a line, so also from a tile away | Hold corridors, keep a gap |
| **Greatsword** | An enemy that steps next to you takes half a hit | Let them come to you |
| **Greataxe** | Damage left over from a kill carries on to the next enemy beside you | Finish off weak ones in a crowd |
| **Warhammer** | Pushes the enemy back a tile. If something is in the way, it loses a turn | Fight near walls |
| **Shortbow** | A step right after a shot takes half the time | Shoot and move |
| **Hunting Bow** | Effects of special arrows last twice as long | Collect special arrows |
| **Longbow** | 50% more damage to unhurt enemies | Open from far away |
| **Repeating Crossbow** | Three quick shots, then a turn to reload | Fight in bursts |
| **Light Crossbow** | No penalty up close, and the shot pushes the enemy back a tile | Shoot what reaches you |
| **Heavy Crossbow** | The bolt goes through every enemy in a line | Line them up |

The weapon-only traits of draft B then **bend the habit** instead of adding something unrelated. Looming and Quaking from that draft become habits, so those weapons need new traits. Examples:

- **Patient** Greatsword: the hit on an approaching enemy is a full one, but your own attacks deal 15% less.
- **Echoing** Warhammer: an enemy pushed into another one makes both lose a turn.
- **Vaulting** Spear: after a hit from a tile away, you may step back for free.

### Layer 2: setups and rewards in different slots

Each playstyle gets both halves, spread over slots that can be worn together. New traits are marked with \*.

| Playstyle | Creates it | Rewards it |
|---|---|---|
| **Wall** | Shields, Brace | Sword habit, Rallying (shield), \*Ringing (gauntlets): after a block, your next hit deals 40% more |
| **Plague** | Venomous, Poisoned Blade, poison arrows | \*Festering (ring): +20% damage to poisoned or bleeding enemies |
| **Pyre** | Fiery, fire spells, bombs | \*Smouldering (cape): burning enemies hit you 20% weaker |
| **Dancer** | Dodge, light armour | Sword habit, Slippery (cape), Springing (boots) |
| **Ghost** | Stealth gear | Dagger habit, Silent (dagger, bow), Fading (cape), Soft (boots) |
| **Butcher** | Axes, Blood Call | Hungry (weapon), Crowded (ring), Springing (boots) |
| **Drinker** | Potions | Belts, \*Tipsy (gloves): +25% damage for 5 turns after a potion |
| **Edge** | Low health, Berserker | Stubborn (body armour), Smoky (cape), Jealous or other difficult items |

**Rules**

- Every trait must be worth wearing without its partner.
- Two or three pieces make a build. Nothing counts up all your gear, as decided in CLASS_PROGRESSION.md.
- No trait copies a class ability.

### Layer 3: something to commit to

One change to Enchant Weapon: at **+3, the habit of the weapon gets stronger**. A +3 Mace breaks Defense twice as fast, a +3 Warhammer pushes two tiles.

So a Steel Mace with no scrolls is a real question for somebody with a +3 Iron one. This needs draft D sooner or later, because 17% of runs find no such scroll in the Dungeon.

## 4. How we know it works

**The test:** each class should have at least three builds that play differently, and finding a good item by floor 5 should be able to change your plan.

| Class | One way | Another | A third |
|---|---|---|---|
| **Warrior** | Sword and shield, block and strike back | Warhammer, throw enemies into walls | Axe, dive into groups |
| **Rogue** | Dagger, never seen | Poison and Festering, hit and run | Sword and dodge, stay in the fight |
| **Ranger** | Longbow, one perfect opening | Shortbow, always moving | Heavy Crossbow, line them up |
| **Monk** | Needs its own answer: wraps, gauntlets and gloves would have to play the part of the weapon | | |
| **Casters** | Need staves, wands and orbs with habits of their own | | |

## 5. Suggested order

1. **Weapon habits** for the 13 weapons in the game, plus the Spear
2. **Weapon-only and difficult traits** (drafts A and B)
3. **The missing setups and rewards** from layer 2
4. **Staves, wands and orbs**, and an answer for the Monk
5. **Resistances, flawed legendaries and less plain gear** (drafts E, F, G)

Habits come first because the traits build on them.
