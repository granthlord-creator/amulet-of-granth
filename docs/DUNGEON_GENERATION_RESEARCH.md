# Dungeon generation: true roguelikes compared with our game

Research from 27 December 2026. Nothing here is built. The suggestions in section 5 are proposals.

**How to read the evidence.** *Code* means the game's own source was read. *Author* means the developer wrote it. *Secondary* means somebody else described it. Our own numbers come from 420 generated floors: 60 seeds on each of Dungeon 2, 6, 10 and 14 and Crypts 2, 5 and 8.

## 1. The short version

- **Our shapes are strong.** Eight general layouts, seven kinds of region mixed on one floor, and two layouts made for the Crypts. That is more variety of shape than Rogue, NetHack or Brogue have on ordinary floors.
- **Our routes are weak.** On 75% of Dungeon floors, at least one single tile must be crossed to reach the stairs down. Half of the extra links we add to prevent this save two steps or less.
- **Our places have little meaning.** Loot is scattered evenly, so a dead end is worth no more than a corridor. There are no doors, keys, water, chasms, traps or secrets. The classics get most of their decisions from these.
- **Best first step:** choose links the way Brogue does. In a test it raised Dungeon floors with two separate routes to the stairs from 25% to 65%.

## 2. How the classics do it

### Rogue: a grid of nine rooms (code)

- The map is a 3x3 grid with one room per cell. Up to three cells become plain corridor junctions.
- Every room is joined to the rest, then 0 to 4 extra passages are tried. Those are the only loops.
- Darkness, mazes and secret doors grow with depth. The same layout gets harder to read as you go down.

Our `roguey` layout is a direct descendant.

### NetHack: ordinary floors, memorable landmarks (code and wiki)

- Rooms are joined in order, then at least 4 extra corridors are tried. Those extra ones may be dead ends.
- **Special rooms** give a floor its identity: shops, zoos, temples, barracks, beehives. Each has a first depth and a chance. A shop needs a room with exactly one door and no stairs, so the *shape* decides what goes there.
- Newer versions add **themed rooms**. Shape and contents are separate lists, so one can combine with the other.
- Fixed places such as Sokoban and the Oracle turn up in every run, and players plan around them.

### Angband: a profile for the whole floor (code and manual)

- Each floor picks one of several profiles: classic, modified, cavern, labyrinth, lair and others.
- Unusual profiles are kept rare on purpose. *Lair* has weight 1, against 90 and 97 for the two normal ones.
- The game gives a **level feeling** for danger on arrival, and one for loot after some exploring. The player can then decide to stay or leave.

### Brogue: one floor as a set of decisions (code)

The closest match to what we want, since it also has one compact map per floor.

1. **Rooms grow outwards** from the first one, so everything is connected from the start.
2. **Loops go where they matter.** It looks for a wall with floor on both sides, where walking around takes more than 20 steps, and opens a door there. It checks every wall in random order.
3. **Lakes** of water, lava or chasm are placed last, and only where they cut nothing off. You can see across them, so you see a danger or a prize before you can reach it.
4. **Bridges** are built only where they save a long walk.
5. **Reward rooms** sit behind a single entrance, found by measuring what each narrow point cuts off. There is one roughly every four floors, plus random extras.
6. **Locks and keys.** The entrance gets an obstacle: a locked door, a wooden barricade to burn, a guardian. The key waits elsewhere in its own challenge. There are about 30 of those: a room that floods, a floor that collapses, a thief that runs off with it.
7. **Loot likes hidden places.** A spot behind one door is 3 times as likely as open ground, and behind a secret door about 600 times. Corridors, loops and narrow points get none of this loot.
8. **Secret doors** start at 0% on floor 1 and rise to 67% on floor 26.

### Dungeon Crawl Stone Soup: hand-made pieces, random details (code and manual)

- Whole-floor layouts plus a very large library of hand-made **vaults**. The manual says vaults offer challenges that random generation can hardly produce, and their loot makes players choose between safety and greed.
- One vault appears in many forms. Its walls, monsters and loot are shuffled, so veterans can't memorise it.
- Rules for makers: keep it small, give it a theme, be fair, don't hand out too much loot, and never let monsters be killed safely from behind a barrier.
- **Three stairs up and three down** on a normal floor. This is what our branch design already decided.
- Some layouts are built only from interlocking loops.

### Shattered Pixel Dungeon: the loop comes first (code)

- Half of its regular floors are one big loop and half are a figure of eight. The entrance and exit sit on opposite sides, and other rooms branch off.
- Special rooms come from a shuffled list that is used up before it repeats. Secret rooms are budgeted per chapter, so luck can't give you none.

### Cogmind: measure, then reject (author)

- The number of loops is the main thing its developer tunes. Too few means forced backtracking, which they call not fun. A long dead end should hold treasure or a new area.
- Finished maps are checked for open space, room count and distance between exits, and bad ones are thrown away.
- Each room is rated by how far it lies from the fastest route. That helps decide what belongs in it.
- 148 kinds of encounter: 46% rewards, 25% decoration, 15% risk against reward, 14% danger.

### Unexplored: a floor designed as a loop (secondary)

- It starts from a small plan of loops, not from rooms. A typical loop has a short dangerous side and a long safe side, or a lock on one side and its key on the other.
- It has 24 kinds of loop and about 5,000 rules. The writer who studied it calls it one of the most complicated systems they have seen.

## 3. What the research says

- **Control matters more than speed.** The best known [survey of dungeon generation](https://repository.tudelft.nl/record/uuid:981613c5-2b2b-4a48-bf05-4c86298d7ba7) concludes that methods lack good control over the result, not performance. Only its abstract was available to me.
- **Each method has a known weakness.** The [textbook chapter on dungeons](https://www.pcgbook.com/chapter03.pdf) says splitting the map into boxes looks neatly ordered, digging agents are unpredictable, and cave rules can't promise a number of rooms or connections. We use all three.
- **Judge the generator, not one map.** The [chapter on evaluation](https://www.pcgbook.com/chapter12.pdf) advises generating many levels, measuring them and looking for bias. Section 4 does this for our game.
- **Different is not the same as interesting.** Kate Compton's "10,000 bowls of oatmeal": every bowl is unique, and nobody cares. A [recent article](https://www.boristhebrave.com/2026/07/05/oatmeal-spice/) suggests fewer, bigger choices per map and rare variants.
- **Numbers don't prove fun.** A [study with 143 players](https://pcgworkshop.com/archive/biemer2024solution.pdf) could predict how *hard* roguelike levels felt, but did not beat a simple baseline at predicting *enjoyment*. Playtests still decide.

## 4. Our game, measured

| | Dungeon | Crypts |
|---|---|---|
| Floors with two separate routes to the stairs down | **25%** | 67% |
| Floor that one blocked tile can cut off from you | **56%** | 27% |
| Average walk to the stairs down | 68 steps | 50 steps |

"Two separate routes" means no single tile must be crossed. Two-tile gaps are not counted as narrow, so the real picture is slightly worse.

**By layout.** Mosaic floors, the most common kind, do worst: only 12% have two routes. Great halls (86%), towns (77%) and catacombs (73%) do best.

### Why our extra links often fail

[RegionConnector](../src/aog/world/generators/region_connector.py) joins every area by the shortest gap, which makes a tree. It then adds 2 to 5 links between **random** places 8 to 20 tiles apart. Of 1,448 such links:

- 51% shortened the walk by two steps or less
- 25% saved ten steps or more
- 12% dug nothing at all

The links are not useless. Without them only 10% of Dungeon floors would have two routes. They are just badly aimed.

### What the Brogue rule would do

Tested in a throwaway script, not in the game. Links open only where the walk around is longer than 20 steps.

| Dungeon floors | Two routes | Cut off by one tile | Walk to stairs |
|---|---|---|---|
| No extra links | 10% | 75% | 74 |
| Today | 25% | 56% | 68 |
| Brogue rule, same number of links | 35% | 48% | 63 |
| Brogue rule, up to 12 links | **65%** | **26%** | 57 |

The amount of open floor stays the same. The price is a shorter walk to the stairs, about 11 steps less.

![The same floor today and with the Brogue rule](images/loops_before_after.png)

*Left: today. Right: Brogue rule. White is where you arrive and green is the stairs down; they moved because the random numbers shifted. Orange can be cut off from you by one tile. Red marks those tiles.*

It is not perfect. The test only opened straight gaps of up to five tiles, so areas further apart stay on a single path:

![A floor where the rule helps little](images/loops_limit.png)

### Set pieces are rare in the Dungeon

We ask for 1 to 3 per floor, but they need a completely open rectangle and are tried at random places. Only about a third find room: roughly 10 in the 14 floors, from 6 designs. The Crypts get about 55 in 9 floors, from 14 designs. This is much of why the Crypts feel richer.

### Side by side

| | Classics | Ours |
|---|---|---|
| Variety of shape | One main method, or rare special floors | **Better than most** |
| Everything reachable | Always checked | Same, and tested |
| Useful loops | Brogue, Shattered and Cogmind aim them | Random |
| Dead ends | Hold loot, or are removed | Hold nothing special |
| Loot placement | Brogue favours hidden, out-of-the-way spots | Even, at least 10 steps from the start |
| Set pieces | Hundreds in Crawl and Cogmind, partly random | 22, always the same inside |
| Locks, keys, choice rooms | Brogue, NetHack, Shattered | None |
| Water, lava, chasms, traps | All of them, in some form | None |
| Doors and secrets | All of them | Open gaps only |
| Stairs | Crawl: three each way | One each way, three decided |
| Hint about the floor | Angband, Shattered | A name only |
| What monsters are doing | Mostly asleep or wandering | **Better:** they patrol, argue, work and guard |

## 5. What I suggest

Ordered by value for the effort. **Steps 1 to 3 are built** (27 December 2026): in 420 Dungeon floors, one tile could cut off the stairs on 25%, down from 68% with the same test on 210 old floors. Every planned set piece found a place.

1. **Aim the links.** Use the Brogue rule in `RegionConnector`, and let links bend so distant areas join too. Keep some dead ends on purpose. *Small.*
2. **Make dead ends pay.** Give loot more weight in places far from the direct route. Put none in corridors. *Small.*
3. **Fix and grow Dungeon set pieces.** Look for places that fit instead of guessing, or carve the room. Let each design vary its loot, monsters and walls. *Small to start, then steady content work.*
4. **Three stairs each way**, as already decided. Better after step 1, because three stairs matter little if one tile leads to all of them. *Medium.*
5. **Water and chasms** that block walking but not sight or arrows. This suits our archers and casters, and shows prizes before you can reach them. *Medium.*
6. **Reward rooms with a choice**, such as "take one of three", behind an obstacle whose key is elsewhere on the floor. *Large, and the biggest gain for decisions.*
7. **Floor feelings and rare floors.** One line on arrival, and about one floor in ten that breaks the rules. *Small.*

**Skip for now**

- **A full Unexplored-style planner.** Steps 1, 2 and 6 give much of the benefit for far less work.
- **Wave function collapse**, the method Caves of Qud uses for ruins. It mostly adds variety of shape, which we already have.
- **Secret doors on the way to the stairs.** Searching costs turns without a real decision. Secrets are fine for bonus rooms.

### Things to watch

- **Rewinding.** A player can take a key, see the trap and rewind it. Trap rooms need a rule, perhaps like the one for bosses, or the trap must stay a problem even when you know about it.
- **Saves.** A save replays your turns on floors rebuilt from the seed, so any change to the generator breaks old saves. `SAVE_VERSION` must go up, and it is best to ship several changes together.
- **A test for quality.** Today's tests check that floors are connected. Add one for the share of floors with two routes, so later changes can't quietly undo it.
- **A guide error (now fixed).** The game guide said monsters start at least 12 steps away. In the code it is 10, and 6 for group members and set-piece guards, because the code counts two per step.

## 6. Sources

**Read directly**

- Rogue 5.4: [rooms.c](https://raw.githubusercontent.com/Davidslv/rogue/master/rooms.c), [passages.c](https://raw.githubusercontent.com/Davidslv/rogue/master/passages.c)
- NetHack: [mklev.c](https://raw.githubusercontent.com/NetHack/NetHack/NetHack-3.7/src/mklev.c), [themed rooms](https://nethackwiki.com/wiki/Themed_room), [special rooms](https://nethackwiki.com/wiki/Special_room), [Sokoban](https://nethackwiki.com/wiki/Sokoban)
- Angband: [level profiles](https://raw.githubusercontent.com/angband/angband/master/lib/gamedata/dungeon_profile.txt), [manual](https://angband.readthedocs.io/en/latest/dungeon.html)
- Brogue CE: [Architect.c](https://raw.githubusercontent.com/tmewett/BrogueCE/master/src/brogue/Architect.c), [Items.c](https://raw.githubusercontent.com/tmewett/BrogueCE/master/src/brogue/Items.c), [room catalogue](https://raw.githubusercontent.com/tmewett/BrogueCE/master/src/variants/GlobalsBrogue.c), and two articles rebuilding it: [part 1](https://anderoonies.github.io/2020/03/17/brogue-generation.html), [part 2](https://anderoonies.github.io/2020/04/07/brogue-generation-2.html)
- Crawl: [vault guide](https://raw.githubusercontent.com/crawl/crawl/master/crawl-ref/docs/develop/levels/introduction.txt), [layouts](https://raw.githubusercontent.com/crawl/crawl/master/crawl-ref/source/dat/des/builder/layout.des), [manual with design philosophy](https://raw.githubusercontent.com/crawl/crawl/master/crawl-ref/docs/crawl_manual.rst), [dungeon.cc](https://raw.githubusercontent.com/crawl/crawl/master/crawl-ref/source/dungeon.cc)
- Shattered Pixel Dungeon: [source code](https://github.com/00-Evan/shattered-pixel-dungeon/tree/master/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels)
- Cogmind: [map generation](https://www.gridsagegames.com/blog/2014/06/procedural-map-generation/), [tunnelling](https://www.gridsagegames.com/blog/2014/06/mapgen-tunneling-algorithm/), [metrics](https://www.gridsagegames.com/blog/2014/07/dungeon-metrics/), [composition](https://www.gridsagegames.com/blog/2015/05/map-composition/), [prefabs](https://www.gridsagegames.com/blog/2017/01/map-prefabs-in-depth/)
- Unexplored: [technical study](https://www.boristhebrave.com/2021/04/10/dungeon-generation-in-unexplored/), [Game Developer article](https://www.gamedeveloper.com/design/unexplored-s-secret-cyclic-dungeon-generation-)
- The two textbook chapters, the player study (abstract and introduction) and the oatmeal article linked in section 3

**Not read directly**

- The 2014 survey beyond its abstract, Joris Dormans' own chapter on loops, Brian Walker's talk on Brogue, Kate Compton's original essay, and the Caves of Qud talk. What is said about them comes from search summaries or other writers.
- The games themselves were studied through their code and documents. I did not play them.
