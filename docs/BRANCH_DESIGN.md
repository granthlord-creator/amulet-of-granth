# Branch design

The plan for the full dungeon, written before building. None of it is in the game yet.

- **Decided** means Kemal chose it.
- *Proposal* means Claude suggested it. Change or cross out anything.

[BRANCH_IDEAS.md](BRANCH_IDEAS.md) has the first ideas for the four side branches. Where the two files differ, this one is right.

## 1. The map

**Decided.** The main line has 45 floors and the side branches have 35, so 80 in total.

```
Dungeon 15
  floors 12-14 ---> Strandhold 5
Crypts 10
  floors 7-9 -----> Khaki Fields 5
  floors 7-9 -----> Lunar Temple 5
Sewer 10
  floors 7-9 -----> Arocha's Prison 5
Depths 5
  floors 2-4 -----> The Pact Halls 5 (demonic)
  floors 2-4 -----> The Void 5
Granth's Lair 5
  floors 2-4 -----> The High Court 5 (heavenly)
  floor 5: Granth and the Amulet
```

## 2. Rules for every branch

**Decided**

- You can enter and leave side branches freely, and come back later if one is too strong.
- Each side branch has one staircase, placed at random on one of the last 3 floors before the main line's boss floor.
- The last floor of each main line branch is its boss floor. Its only way down leads to the next main line branch.
- Side branches are short and packed with treasure and enemies. No branch is longer than 15 floors.
- Main line bosses give a perk. Side bosses don't.
- Side bosses give a lot of experience and a choice of 1 of 3 unique items.
- A boss fight allows one Sand of rewinding, since the Sands rework. See [SANDS_DESIGN.md](SANDS_DESIGN.md).
- You win by beating Granth and taking the Amulet.

*Proposals*

- The way down on a boss floor stays sealed until the boss is dead.
- You can walk back upstairs during a boss fight, but the boss heals fully. **Decided.**
- When a boss notices you, the turns before the fight can no longer be rewound. Otherwise you could undo the fight from outside it.
- When a branch has two side staircases, as in the Crypts and the Depths, they are always on different floors.
- The screen shows "Crypts 4" instead of one floor number. The map marks side stairs you have found.

### Stairs

**Decided:** every normal floor gets more than one staircase up and down, so that stair dancing is a real tactic. Elites may stand on them.

- **Three down and three up** on a normal floor, spread far apart. Each one leads to its own staircase on the other floor, and back.
- **Monsters next to you follow you.** Everyone else stays behind. That is the dance: pull one enemy out of a pack and fight it alone.
- **Shooters and casters** only follow when they are next to you, so stairs are a good answer to them.
- **Monsters left behind heal** while you are away, so you can't wear down an elite for free.
- **Boss floors** have one way in and one way out.
- *Proposal:* side branches still have a single entrance. Inside them, normal floors have three staircases each way as well.

Today each floor has one staircase each way, and nothing ever follows you.

### How dangerous each branch is

*Proposal.* Each floor gets a danger number, which sets how strong monsters and loot are. A side branch starts harder than the floor you left, so coming back later is a real choice.

| Branch | Danger | You find it at |
|---|---|---|
| Dungeon | 1-15 | – |
| Strandhold | 16-20 | 12-14 |
| Crypts | 16-25 | – |
| Khaki Fields, Lunar Temple | 26-30 | 22-24 |
| Sewer | 26-35 | – |
| Arocha's Prison | 36-40 | 32-34 |
| Depths | 36-40 | – |
| The Pact Halls | 41-45 | 37-39 |
| Granth's Lair | 41-45 | – |
| The Void | 43-47 | 37-39 |
| The High Court | 46-50 | 42-44 |

## 3. Main line

### Dungeon (15 floors)

**Decided:** a normal, classic dungeon. Weak rats, skeletons and low-level orcs, with regenerating trolls on the final floors.

*Proposals*

- **Look:** grey stone, wooden doors, torches, moss.
- **Monsters (decided):** no schedule. Ordinary kinds arrive a floor earlier or later each run. Special monsters can appear on any floor, but the Deathadder, orc warbands, The Hunter and trolls stay off floors 1-4.
- **Troll:** heals every turn. Fire stops the healing for a few turns.
- **Boss: Old Grumhold, the Troll King.** Heals fast and hits slowly. His hall has braziers you can kick over to burn him, so every class has a source of fire.

### Crypts (10 floors)

**Built.** The rules and numbers are in sections 14 and 15 of [GAME_GUIDE.md](GAME_GUIDE.md).

**Decided:** as gothic as possible, and a funeral that never ended. Queen Ossaria refused to be buried. Nobody may be buried before the Queen, so the dead keep standing up.

- **No lines.** The game never tells this story: no speeches, notes or entry texts. The player finds it out by looking.
- **Look:** pale stone, black iron, pointed arches, candles, stained glass, weeping statues, dead roses and torn velvet. Bone white, black and cold blue. Deep red belongs to the Queen alone.
- **Sound:** a slow organ, a distant choir and one funeral bell.
- **Three stages and a hall:**

| Floors | Place | What it shows |
|---|---|---|
| 1-3 | Guests' tombs | The guests were buried around the feast they came for |
| 4-6 | Chapels | The same Queen in every window, with her face scratched out |
| 7-9 | Royal tombs | Her family, in coffins chained from the outside |
| 10 | The Queen's hall | Her throne, four coffins and an open grave that is still empty |

- **Rooms that tell something:** a set table with one chair pulled out, the tombs of the royal hounds, a dug-up grave with a shovel and a lantern, and an unfinished statue of the Queen.
- **Twist:** bodies stay on the floor and a Bone Priest's bell wakes them once. Some coffins hold loot and some hold a Ghoul.
- **From the Dungeon:** Skeletons and Bone Knights. A troll or an orc warband wanders in now and then, and can be raised too.

#### Boss: Queen Ossaria, the Unburied

**Built,** except her perk. The exact numbers are in section 14 of [GAME_GUIDE.md](GAME_GUIDE.md).

- **Look:** tall and thin, in a black burial dress with a torn train and a veil. Her crown has grown into her skull, and she carries red roses.
- **Her army:** the four coffins slowly let out undead, up to a limit. A magical barrier protects the coffins.
- **The waves:** at 80%, 60%, 40% and 20% of her health the barrier leaves the coffins and closes around her, and a bigger wave comes. Break one coffin, before or after the wave is dead. Then the barrier goes back to the coffins that are left, and she can be hurt again.

| Her health | Wave |
|---|---|
| 80% | Skeletons |
| 60% | Skeleton Archers and Undead Wolves |
| 40% | Ghouls and Bone Knights |
| 20% | A Crypt Guardian leading a mix of them all |

- **The last bell:** after the fourth coffin the great bell tolls once, and every body still whole in the hall stands up.
- **The Queen herself** walks slowly towards you, hits very hard and never stops, not even behind the barrier. So every turn spent breaking a body brings her closer. How many you leave behind is your choice.
- **Her attacks:** Burial Sweep, Grave Hands, Lifted Veil, Thorned Roses and Funeral Flame.
- **She never heals** and never speaks.
- **Her end:** she falls into the empty grave. The bell stops and the candles go out one by one. No words.

### Sewer (10 floors)

*Proposals*

- **Look:** green brick, channels of dirty water, pipes, bridges.
- **Enemies:** rat swarms, giant slugs, snakes, sewer witches, bandits, crocodiles that wait under water.
- **Twist:** water slows you but hides your smell from dogs and rats. Poison gas burns when lit.
- **Boss: Mother Gutter.** A giant thing living in the pipes. She comes up through one of six drains, and the water bubbles there one turn before.

### Depths (5 floors)

**Decided:** this is where today's Ashen Halls move. Real ashes, necromancers, ashen knights and fiery sorcerers.

*Proposals*

- **Look:** the current Ashen Halls graphics and layouts, with drifting ash.
- **Enemies:** Ash Cultists and Cult Pyromancers (already made, need raising to danger 36), plus new Necromancers and Ashen Knights.
- **Ashen Knight:** heavy armour. Falls into a pile of ash and rises again once, unless you step on the pile.
- **Boss: Ser Cindral, the Last Ashen Knight.** Fights beside a necromancer who keeps raising him. Kill the necromancer first, or beat Cindral quickly several times.

### Granth's Lair (5 floors)

**Decided**

- Granth is the last boss, on floor 5. Take the Amulet and you win.
- Granth is an old chrono-lich. They keep rewinding time so that you come back again and again, only to make you suffer. That is why every death leads to a new run.

*Proposals*

- **Look:** black marble, gold, stopped clocks.
- **Enemies:** the strongest versions of monsters from every main line branch, plus Granth's own guards.
- **Story:** Granth's power over time comes from the Amulet, so taking it ends the loop. Your own Sands of Time are grains you stole from Granth.
- **After a death,** Granth comments on it: "Again."
- **Granth remembers** your earlier runs, such as how often you died and to what.
- **Boss: Granth, Keeper of the Amulet.** Three stages. Granth uses one attack from each main line boss you beat, then the Amulet's own power.

## 4. Side branches

Places, enemies, attacks and voices for the first four are in [BRANCH_IDEAS.md](BRANCH_IDEAS.md). Only the rewards change, because side bosses no longer give perks.

**Decided:** every side boss offers 1 of 3 uniques. The full list is in [ITEM_DESIGN.md](ITEM_DESIGN.md), section 10. Luna also paints one item you own.

**Arocha's Prison:** the peaceful way gives the same reward. The hidden hatch to Kapra fits even better now, because the prison hangs off the real Sewer.

### The Void (5 floors)

*Proposals*

- **Look:** broken pieces of earlier floors floating in darkness. Falling off drops you somewhere else on the floor, hurt.
- **Enemies:** shades of monsters you have met, and things that blink from place to place.
- **Boss: The Echo.** Looks like you and has your gear. It repeats what you did three turns ago, so you lead it into its own traps.
- **Reward:** 1 of 3 uniques, see [ITEM_DESIGN.md](ITEM_DESIGN.md), section 10.

This is one of the two hardest places in the game and is never needed to win.

### The Pact Halls (5 floors)

**Decided:** a demonic side branch, the home of demonic gear, with everything below. Exact numbers come later.

- **Idea:** hell as an office. The Depths are already fire and ash, so demons here win with contracts instead of flames.
- **Look:** dark red carpets, black marble, brass lamps, towers of paper, endless waiting rooms.
- **Entry line:** "Please take a number. Yours is 4,000,017."
- **Enemies:** imps who steal an item and run, clerks who curse you with stamps, collectors in demonic armour who get stronger the more health you are missing.
- **Twist:** contracts lie on some desks. Each offers power for a price until you leave the branch, both written openly. For example: +30% damage, but potions don't work.
- **Boss: Vexil, the Fine Print.** Offers you a contract at the start and again at half health. Signing gives you a real advantage and gives Vexil one too. You can always refuse.
- **Signature attack: Final Notice.** Marks three tiles. Stand on one to pay a little health, or ignore them all and take a heavy blow.
- **Voice:** "You did read page nine, didn't you?"
- **Reward:** 1 of 3 uniques, see [ITEM_DESIGN.md](ITEM_DESIGN.md), section 10.

### The High Court (5 floors)

**Decided:** a heavenly side branch, the home of heavenly gear, with everything below. Exact numbers come later.

- **Idea:** a beautiful place where you are the intruder. Nobody here is evil, but everyone has decided you are guilty.
- **Look:** white stone, gold, open sky, stairs that climb instead of going down. Bright, so there are few places to hide.
- **Entry line:** "It is very quiet here. You are the loudest thing that has ever happened."
- **Enemies:** choir singers who shield everyone while they sing, statues that only move when you don't look at them, winged guards in heavenly armour with spears.
- **Twist:** beams of light cross the floors. Standing in one heals you slowly, but every enemy can see you.
- **Boss: Aurelith, the Last Judge.** A great pair of scales hangs over the room. Every hit you land tips it towards you, and every calm turn tips it back.
- **Signature attack: Judgement.** When the scales tip all the way, a huge beam falls on you. You have to choose when to strike and when to wait.
- **Voice:** "I saw every time you rewound. All of them."
- **Reward:** 1 of 3 uniques, see [ITEM_DESIGN.md](ITEM_DESIGN.md), section 10.


## 5. Boss perks

**Decided:** 3 perks to pick from, taken from the current list, but only ones with real impact.

Four bosses give one: Grumhold, Ossaria, Mother Gutter and Cindral. So a full run has **4 perks**, and each has to matter.

*Proposals*

**Too small, take out of the offers:** Brute, Hardy, Nimble, Scholar, Versatile, Fleet Foot, Keen Edge, Iron Skin, Evasion, Heavy Hands, Quick Study, Thick Blood, Fire Ward, Frost Ward, Spiked Hide, Eagle Eye, Granite Body.

**Good idea, make stronger:** Toughness, Regenerator, Vampiric Touch, Elemental Attunement, Deadly Crits, Pocket Hourglass, Lucky Charm, Iron Fist, Shield Master, Potent Brews.

**Fine as they are:** Assassin, Unstoppable, Mountain Heart, Infernal Core, and the secret race and class pairs.

**New ones, open to everyone:**

| Perk | Effect |
|---|---|
| Second Wind | The first deadly hit on each floor leaves you at 1 health |
| Momentum | Every kill makes your next attack free |
| Giant Slayer | +50% damage to anything with more health than you |
| Glass Soul | +60% damage, but 30% less health |
| Echoing Magic | Every third spell is cast twice |
| Patient Hunter | Waiting a turn makes your next hit a sure crit |

Humans see 4 choices again. Rogue crits on backstabs stay at +25%, also with Assassin.

## 6. What needs care

- **Leveling:** the cap is 40, with a new curve (see [CLASS_PROGRESSION.md](CLASS_PROGRESSION.md)). Monsters in new branches have to give enough experience to follow it.
- **Monster growth:** today a monster gains 10% health per floor. Attack and Defense grow too, and all of it needs checking up to danger 50.
- **Items:** there is loot for about 10 floors. Deeper branches need their own.
- **Total size:** this plan has 80 floors. The earlier goal was more than 150, so there is room for more branches later.
- **Old saves** stop working when the branch structure arrives.

## 7. Building order

*Proposal.* Each step can be played before the next one starts.

1. **Branch structure:** branches, side stairs, and the way back. Tested with the current monsters.
2. **The Dungeon:** new look, orcs and trolls, 15 floors. The Ashen Halls move to the Depths.
3. **Boss basics and Grumhold:** boss room, health bar, warnings before big attacks, no rewinding, perk choice.
4. **Strandhold:** the first side branch, with the 1 of 3 item reward.
5. **Crypts** (built), then **Khaki Fields** and **Lunar Temple**.
6. **Sewer**, then **Arocha's Prison**.
7. **Depths**, then **The Pact Halls** and **The Void**.
8. **Granth's Lair** and the ending.
9. **The High Court.**

Balance is checked after each branch, not only at the end.

## 8. Still open

1. ~~Can you still peek at the future in a boss fight?~~ **Decided:** no.
2. Do you like the other proposed **bosses and names**? Vexil and Aurelith are decided.
3. ~~Do goblins stay in the Dungeon?~~ **Decided:** yes.
4. Is the **danger table** right, with side branches harder than the floor you left?
5. ~~Is a boss that heals when you walk away fair?~~ **Decided:** yes.
