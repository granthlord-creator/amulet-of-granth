# Class designs

Being designed with Kemal since 2026-12-24. **Built** on branch `fixed-monsters` on 2026-12-24, with two numbers changed after simulating whole floors: Blood Bolt costs 8% health instead of 4%, and Bomb recharges in 10 turns instead of 6. The rule that splits races and classes is in [RACE_DESIGN.md](RACE_DESIGN.md).

Every class should have something that no other class can get.

**After level 1:** how each class grows, and the new Elementalist and Ranger, are in [CLASS_PROGRESSION.md](CLASS_PROGRESSION.md) (approved 2026-12-26; all nine are built up to level 20).

**Few buttons at the start:** two abilities per class at level 1, because some classes also cast spells and more is too much to think about. The Warrior's Switch is allowed on top: it isn't a third skill, it changes what the other two do.

## Weaknesses

Decided by Kemal on 2026-12-24.

| Class | Weaknesses |
|---|---|
| Warrior | Inaccurate, Loud |
| Berserker | Inaccurate, Loud, can't use shields |
| Paladin | Inaccurate, Loud, can't use vampiric gear, can't use Demonic weapons, keeps the oath |
| Rogue | Frail, less damage with two-handed weapons |
| Monk | Unchanged: loses the fist bonuses when holding a weapon or wearing body armour |
| Alchemist | Frail, Loud (coughs from the potion fumes) |
| Blood Warlock | Frail, can't use Heavenly weapons |
| Ranger | Weak shots at enemies next to them, 25% less damage with melee weapons |
| Elementalist | Frail, can't learn blood or poison spells |

- **Inaccurate:** 25% of bow and crossbow shots miss.
- **Loud:** -10 Stealth, as today.
- **Frail:** 1.5 health per Vitality instead of 2, rounded down. It adds to races with less health, such as Elves.
- **Rogue with a two-hander:** 40% less damage. It replaces the dodge loss from heavy armour.
- **Halfling Rogue:** both two-hander penalties count, one after the other (60% of 60%, so 36% of normal damage). This is the price of that pair.
- **Vampiric:** anything that gives lifesteal, including the Amulet of Vampirism.
- **Oath:** poison potions and Venom weapons break Holy Ground for the floor. (It was Smite, which Paladins lose.)

## Heavy gear is loud for everyone

Decided: heavy armour and heavy weapons lower Stealth for every class.

- **Armour:** -8 Stealth per heavy piece, already in the game (half for Elven).
- **Weapons:** new. *Proposal:* -8 for a Greatsword, Greataxe, Warhammer or Heavy Crossbow in your hands. It doesn't make spells fail more often, as heavy armour does.

## Scaling: no ability has a fixed number

Approved 2026-12-24. Every ability grows from your gear or your class's main attribute, so new weapons make abilities better too.

| Class | Main attribute | How the abilities grow |
|---|---|---|
| Warrior | Strength | Cleave and Shield Bash use weapon damage and Strength |
| Berserker | Strength | Rampage raises weapon damage, so it grows by itself |
| Rogue | Dexterity | Kunai and poison use weapon damage and Dexterity |
| Ranger | Dexterity | Every ability is a shot with your bow or crossbow |
| Paladin | Vitality | Aegis is 30% of max health. Holy Ground burns for 7% of max health a turn, three times that for undead and cultists |
| Alchemist, Blood Warlock, Elementalist | Intelligence | Like spells, as today |
| Monk | Dexterity | Fists grow from wraps and Dexterity, and Throw is a full fist hit |

**Daggers use Dexterity** instead of Strength, for everyone. Daggers and fists get +1.5% damage per Dexterity, half the Strength rate, without Strength's flat bonus. At the full rate a floor 14 Rogue would deal more than double today's damage. At half it is about 20-30% more on the deeper floors. Kunai and poison keep +3%.

## What only they can do

| Class | Only they can | State |
|---|---|---|
| Warrior | Carry two weapon sets and switch in the middle of a fight | Approved 2026-12-24 |
| Paladin | Bless the floor and fight for that spot | Approved 2026-12-24 |
| Berserker | Chain kills with free moves, and get stronger by being hurt | Approved 2026-12-24 |
| Rogue | Win a fight by running away from it | Approved 2026-12-24 |
| Monk | Use enemies against each other | Approved 2026-12-24 |
| Alchemist | Drink, throw or distill every potion | Approved 2026-12-24 |
| Blood Warlock | Power every spell with borrowed health | Approved 2026-12-24, two prices are proposals |
| Ranger | Hurt enemies more the farther away they are | Approved 2026-12-26 |
| Elementalist | Make elements react with each other | Approved 2026-12-26 |

### Warrior: the Weapon Master

Everyone else picks one way to fight. The Warrior brings two and changes between them. Kemal loves this idea. The numbers are first guesses to test in fights.

- **Two sets:** each holds a main hand and an off hand, such as sword and shield in one and a greataxe in the other. The bag screen needs room for the second set.
- **Start:** Rusty Sword and Rusty Buckler, plus a Rusty Greatsword in the second set.
- **Switch (button 3):** takes no time, then recharges for 4 turns. For everyone else, changing weapons still costs turns.
- **Opening blow:** the first hit after switching deals 50% more. If that hit is a Cleave, every enemy it strikes takes the 50%.
- **Only the set in your hands counts** for damage, blocking and Stealth.
- **Shieldwall** (+15% block) stays, and only helps while a shield is out.

| Button | With a shield | With a two-hander | With anything else |
|---|---|---|---|
| 1 | **Shield Bash:** hit, push back 1 tile and stun for 1 turn | **Cleave:** hit everyone next to you for 125% | **Cleave** at 100% |
| 2 | **Brace:** 40% less damage for 5 turns | **Brace:** 20% less damage for 5 turns, and nothing can push, pull or stun you | Same as with a two-hander |

Rejected for the Warrior: Grit (too close to the Berserker) and counterattacks (too close to the Minotaur and the planned sword habit). Counterattacks came back on 2026-12-26 as Zwerchhau, a level 20 choice, because you choose the moment yourself.

To settle when building: whether switching to a bow set is allowed, and how Shield Bash treats bosses and Champions.

### Paladin: Holy Ground

The Warrior changes weapons, the Paladin chooses where the fight happens. Two buttons, no Smite. The numbers are first guesses to test in fights.

| Button | Ability | What it does | Recharge |
|---|---|---|---|
| 1 | **Holy Ground** | Blesses the 3x3 tiles around you for 8 turns. You take 25% less damage on it, and enemies burn for 7% of your max health a turn (twice that for undead and cultists) | 20 |
| 2 | **Aegis** | Absorbs damage worth 30% of your health for 8 turns, then strikes back with **Holy Retribution** | 25 |

- **Holy Retribution** (Kemal's idea; details are proposals): Aegis remembers all damage dealt to you while it is up, absorbed or not. When it breaks or runs out, it explodes for that much holy damage to every enemy next to you. If it broke, the blast reaches 2 tiles. No damage taken means no explosion.
- +25% damage to undead and cultists stays, and counts for the explosion.
- **Weak spot:** archers and casters stay outside the blessed tiles.
- **Gods:** a god could later change what Holy Ground does. See TO_ADD.md.
- **Smite** leaves the class and is saved for the mixed schools. See TO_ADD.md.

### Berserker: Rampage

The Warrior changes weapons, the Paladin holds a spot, the Berserker never stops. Both abilities work with Fury (+1% damage per 1% of missing health), which stays. The numbers are first guesses to test in fights.

| Button | Ability | What it does | Recharge |
|---|---|---|---|
| 1 | **Rampage** (replaces Rage) | For 10 turns, Fury counts double, and every kill makes your next step or attack free. -9 Defense, no scrolls and no healing over time while it lasts | 30, counted from its end |
| 2 | **Blood Call** (replaces War Cry) | Every enemy within 5 tiles must come and fight you up close for 4 turns. Archers put down their bows. Bosses ignore it, Champions shake it off sooner | 20 |

| Damage at | Fury alone | Old Rage | Rampage |
|---|---|---|---|
| Full health | 100% | 150% | 100% |
| Half health | 150% | 225% | 200% |
| 20% health | 180% | 270% | 260% |

- **Weak spot:** one big enemy, because without kills there are no free moves.
- **Rejected:** not dying for a few turns (too close to the Orc) and paying health for damage (too close to the Blood Warlock).

### Rogue: stab and run

Bursts one enemy, then gets away. Backstab (triple damage on enemies that haven't noticed you) stays. The numbers are first guesses to test in fights; Kemal likes them.

| Button | Ability | What it does | Recharge |
|---|---|---|---|
| 1 | **Kunai** (Kemal's idea) | You hold 3. Each flies up to 5 tiles, takes half a turn and deals half of your weapon damage, +3% per Dexterity. Triple damage from stealth. They are no items and need no bag space | One every 6 turns |
| 2 | **Poisoned Blade** | Only your next melee hit is poisoned; a miss keeps it ready. A quarter of your weapon damage, +3% per Dexterity, each turn for 12 turns, ignoring Defense. The same again for every step the enemy takes | 15 |

| | Level 1, Rusty Daggers | Floor 14, Steel Daggers +3, Dexterity 25 |
|---|---|---|
| Kunai (from stealth) | 2 (6) | 8 (about 25) |
| Poison per turn | 1 | 4 |
| Poison in total, standing still (a step every turn) | 12 (24) | 48 (96) |

- A backstab does not make the poison stronger.
- **Why it isn't a Venom weapon:** Venom rewards many hits, this rewards leaving.
- **Weak spots:** archers don't need to chase, dogs run you down, dead ends.
- **Shadowstep** leaves the class. It was too powerful for level 1. Since 2026-12-26 it is a level 15 choice, see [CLASS_PROGRESSION.md](CLASS_PROGRESSION.md).
- **Rejected:** poison doses that a backstab sets off, because they reward many hits.

### Monk: Throw and Flowing Water

Uses enemies against each other. Keeps the speed, the dodge, no weapons and no body armour. Flurry and Stunning Palm leave the class. The numbers are first guesses to test in fights.

| Button | Ability | What it does | Recharge |
|---|---|---|---|
| 1 | **Throw** | Throws an enemy next to you up to 3 tiles, to a tile you choose. It takes a full fist hit. If it lands on another enemy, both are hurt and lose a turn | 6 |
| 2 | **Flowing Water** | For 3 turns, the first attack against you each turn turns back: a blow hits another enemy next to you, or the attacker if there is none. An arrow flies back to the archer | 15 |

- **Too heavy to throw:** Trolls and bosses. You vault over them, land on the other side and hit once.
- **Bosses' blows** miss during Flowing Water, but don't turn back.
- **Weak spot:** one heavy enemy.

**Weaker fists.** Today they deal two to three times as much as any other class, because they grow with every level. New: fist weapon damage = 2 + wraps + enchantment, then +1.5% per Dexterity. No growth from levels. The 80% swing time stays.

Damage over time from ordinary hits, with swing time and Speed:

| | Warrior | Rogue today | Berserker | Paladin | Monk today | Monk new |
|---|---|---|---|---|---|---|
| Level 1 | 6.0 | 6.4 | 5.7 | 5.8 | 14.6 | 6.5 |
| Floor 8 | 8.6 | 9.6 | 11.3 | 8.3 | 27.6 | 11.4 |
| Floor 14, Iron +2 | 11.4 | 11.2 | 12.7 | 10.0 | 34.1 | 14.6 |

### Alchemist: drink it, throw it, or distill it

Every potion is a choice. Kemal: an Alchemist doesn't rely only on bombs, but grows into a melee fighter or a caster depending on the items found. The bombs must help both. The numbers are first guesses to test in fights.

| Button | Ability | What it does | Recharge |
|---|---|---|---|
| 1 | **Bomb** | Hits a 3x3 group up to 7 tiles away, power 8, grows with Intelligence. Works without potions. No longer poisons by itself | 6 |
| 2 | **Distill** | Turns two other potions into a Healing potion, as today | 5 |

**Pouring:** click a potion in the bag and choose *Pour*. It takes one turn, uses up the potion, and the next 3 bombs carry its effect. No extra button.

| Potion | Poured into bombs |
|---|---|
| Poison | Poisons the group: 3 damage a turn for 5 turns at level 1, grows with Intelligence |
| Sloth | -4 Speed for 5 turns |
| Might | Bombs deal 50% more |
| Stoneskin | The group turns to stone and can't act for 1 turn |
| Haste | Throwing takes no time |
| Purity | Melts armour: no Defense for 5 turns. Bombs and spells ignore Defense anyway, so this is for the melee Alchemist |
| Healing, Fortitude | Can't be poured, only drunk |

- Knowing every potion and 50% stronger potions when drinking both stay.
- **Weak spot:** the turns between bombs.
- To settle when building: how Stoneskin and Sloth treat bosses and Champions, and what happens when you pour a second potion before the 3 bombs are used.

### Blood Warlock: borrowed blood

Kemal: a Warlock can **only** use health to power spells. This defines the class. The numbers are first guesses to test in fights.

- **No mana at all.** Every spell costs health, also Fire, Frost and the other schools. *Proposal:* 1 mana becomes 1% of max health, so Firebolt costs 5% and Inferno 20%. A price can never kill you, as with Blood spells today.
- **Blood debt:** health you pay becomes a debt, shown as a dark part of the health bar. Each cursed enemy that dies pays back up to 10% of max health, but never more than you owe. After 10 turns without paying in blood, the debt is forgotten and that health is lost. It never heals wounds from enemies, because healing from blood belongs to the Vampire.

| Starts with | What it does | Cost | Recharge |
|---|---|---|---|
| **Blood Curse** (button 1) | Curses an enemy up to 7 tiles away for 8 turns, up to 3 at once. It bleeds for 1 a turn at level 1. Cursed enemies share pain: damage you deal to one hits the others for half. Bleeding and shared pain don't spread again | 5% health | 3 |
| **Blood Harvest** (button 2) | Ends all curses. Each cursed enemy takes 7, 10 or 13 damage at level 1 with 1, 2 or 3 cursed, plus all the health you owe | Free | 8 |

- Damage grows with Intelligence.
- Hex, Sanguine Siphon and Hemorrhage are no longer part of the start. The two spells can still be learned from tomes.
- **Weak spot:** one big enemy, because nothing pays the debt back until it falls.
- To settle when building: gear and spells that give mana are useless for this class.
