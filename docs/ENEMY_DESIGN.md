# Enemy design

The plan for enemy variety and elites. Steps 1 to 4 and 6 are built: the behaviours, the life before the fight, the new Dungeon monsters and packs, and Champions (see section 14 of [GAME_GUIDE.md](GAME_GUIDE.md)). The rest is not in the game yet.

- **Decided** means Kemal chose it.
- *Proposal* means Claude suggested it. Change or cross out anything.

Every behaviour except Ambusher is in the game. **Decided:** the Deathadder no longer hides. Its hiding was built, tried and removed because it looked silly, so nothing in the game is an Ambusher now.

**Decided:** variety over numbers. Early Dungeon floors have many kinds of monsters but few of them, and packs count towards a floor's total. Overwhelming crowds belong to the late game. Until the 15-floor Dungeon exists, its new monsters live in today's 10 floors.

## 1. Behaviours

**Decided:** these eight. A monster has one, sometimes two.

| Behaviour | What it does | Your answer |
|---|---|---|
| **Rusher** | Comes straight at you | Use doorways |
| **Shooter** | Keeps its distance and backs away | Break its line of sight |
| **Ambusher** | Waits hidden and strikes first | Watch for hints |
| **Protector** | Stands between you and its friends | Go around it, or push it |
| **Helper** | Heals or strengthens others | Kill it first |
| **Coward** | Flees when hurt and returns with friends | Finish it quickly |
| **Thief** | Steals an item and runs | Chase it, or let it go |
| **Caller** | Wakes others or summons more | Stop it during its warning, or stay unseen |

*Proposals for fairness*

- **Ambushers always leave a hint**, such as bubbles, a crooked coffin lid or a tail behind a rock.
- **Shooters get cornered.** They back away, but slower than you walk.
- **Cowards run once.** After that they fight to the end.
- **Thieves** only take things from your bag, never worn gear. Killing one returns the item. If it escapes, you meet it on the next floor, still carrying it.
- **Summoned monsters** give no experience and no loot.

## 2. Life before the fight

**Decided:** monsters that haven't noticed you do something: sleep, patrol, eat or argue. What that means for stealth is decided too:

| State | Effect |
|---|---|
| **Sleeping** | Notices you half as easily, until a loud noise |
| **Patrolling** | Walks a route between rooms, so waiting in the dark pays off |
| **Eating or working** | Looks one way only. Its back is safe |
| **Arguing** | Two monsters watch each other instead of the room. You can read what they say. They notice you half as easily |

**Decided:** melee hits and damaging spells are loud and wake sleepers within 5 tiles. Bows and backstabs are quiet. A woken sleeper attacks at once. About 30% sleep, 25% patrol, 25% eat or work, 10% argue and 10% stand guard.

## 3. Packs

**Decided.** Packs are puzzles about whom to hit first.

| Pack | Members | The puzzle |
|---|---|---|
| **Goblin patrol** | Shieldbearer, 2 archers | The shield guards the archers |
| **Orc warband** | Drummer, 2-3 orcs | The drum speeds everyone up |
| **Dog pack** | 3 dogs | The first bark wakes the others |
| **The Hunter's party** | The Hunter, 2 dogs | The dogs hold you, the Hunter hits you |
| **Funeral** | Bone Priest, 3 skeletons | The dead stand up until the priest falls |
| **Coven** | Pyromancer, Frost Shaman, Storm Caller | Three elements, so no single resistance helps |

## 4. Who does what

**Decided.** "New" monsters don't exist yet. Side branches come later.

| Branch | Monster | Behaviour | Note |
|---|---|---|---|
| **Dungeon** | Giant Rat | Coward | Brave once three are together |
| | Goblin | Coward | |
| | Goblin Archer | Shooter | |
| | Goblin Shieldbearer | Protector | Carries a real shield |
| | Goblin Pickpocket | Thief | At most one per floor |
| | Skeleton | Rusher | Slow, never flees |
| | Hunting Dog | Rusher, Caller | Barks when it sees you |
| | Deathadder | Rusher | Fast, its poison stacks |
| | Bog Witch | Shooter | |
| | The Hunter | Rusher | |
| | Orc | Rusher | |
| | Orc Drummer | Helper | |
| | Troll | Rusher | Regenerates, fire stops it |
| **Crypts** | Skeleton Archer (new) | Shooter | |
| | Ghoul (new) | Ambusher | Hides in coffins |
| | Frost Wraith | Ambusher | Comes through walls |
| | Bone Priest (new) | Helper | Raises each corpse once |
| | Rime Wolf | Rusher, Caller | Howls |
| | Grave Robber (new) | Thief | Carries what it already stole |
| **Sewer** | Rat swarm | Rusher | |
| | Giant Slug (new) | Protector | Leaves slowing slime |
| | Crocodile (new) | Ambusher | Bubbles in the water |
| | Sewer Witch (new) | Caller | Calls snakes |
| | Bandit (new) | Coward, Thief | |
| **Depths** | Ash Cultist | Rusher | |
| | Cult Pyromancer | Shooter | |
| | Necromancer (new) | Caller | |
| | Ashen Knight (new) | Protector | Rises from its ash once |
| **Granth's Lair** | Monsters from every branch | Mixed | |
| | Hourglass Guard (new) | Helper | Undoes the last hit on a friend |

The Frost Shaman and Storm Caller appear with covens, from the lower Dungeon on.

## 5. Elites

**Decided:** Champions, Legends, the eight powers and everything below. The numbers are drafts until we can play them.

| | Champion | Legend |
|---|---|---|
| **Look** | Blue glow | Gold glow and a random name |
| **Powers** | 1 | 2 |
| **Modifiers** | 1 in the Dungeon, 2 from the Crypts, 3 in the late game | To be decided |
| **Health** | x1.3, or x1.7 when Hardy | x2.5 |
| **Damage** | Only through Brutal | +25% |
| **Experience** | x3 | x8 |
| **Pack** | Sometimes | Always |
| **Drops** | A Magic or Awakened item. Until those exist, enchanted or elemental gear | The Legendary item it wears |
| **How often** | About one per floor | About one every 3-4 floors, from danger 3 |

Beasts can't wear gear. They have swallowed it instead.

### Powers

| Power | Effect | Your answer | From danger |
|---|---|---|---|
| **Volatile** | Bursts two turns after death and weakens you. It deals no damage and ignores monsters | Step away | 1 |
| **Vampiric** | Heals 30% of the damage it deals to you | Dodge, block, keep away, or make it bleed | 1 |
| **Frenzied** | Gets faster each turn until it hits you | Let a weak hit through on purpose | 3 |
| **Shielding** | Nearby friends take half damage | Pull it away, or kill it first | 3 |
| **Bonded** | Shares the damage it takes with its pack | Hit many at once | 3 |
| **Sandthief** | A hit steals a Sand, returned when it dies | Rewind before it reaches you | 5 |
| **Echoing** | Every attack strikes the same tile again a turn later | Keep moving | 8 |
| **Timeworn** | When killed, it rewinds three turns, once | Save your strength for the second kill | 8 |

### Modifiers

**Decided:** simple bonuses that come on top of the power: Brutal, Hardy, Swift, Watchful, Armored, Precise, Warded and Unshaken. The exact numbers for modifiers and powers are in section 14 of the game guide.

### Rules

- **You see it coming.** Glow and powers show as soon as the monster is in sight.
- **Elites may block stairs.** Floors get several staircases, so you can fight, dance around them, or take another way. See the stairs in [BRANCH_DESIGN.md](BRANCH_DESIGN.md), section 2.
- **Shielding and Bonded** never come together, and neither appears without a pack.
- **An elite keeps its behaviour.** A Volatile Thief is as much trouble as it sounds.

## 6. Building order

*Proposal*

1. **Done.** Behaviours for today's monsters
2. **Done.** Life before the fight
3. **Done.** New Dungeon monsters (Shieldbearer, Pickpocket, Orc, Drummer, Troll) and packs
4. **Done.** Champions with modifiers and powers
5. New monsters for the other branches, together with their branch
6. **Done.** Cave Bat, Slime, Goblin Bomber, Goblin Shaman and Orc Chainman, for more variety in the Dungeon
7. Legends and the time powers, once legendary items and monsters with gear exist

**Decided:** all of it ships as one big enemy update.
