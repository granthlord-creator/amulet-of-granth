# The Amulet of Granth

A high-fantasy, turn-based roguelike where you can rewind time and peek into the future.

## How to play (no coding needed)

1. Open the **[Latest build](https://github.com/granthlord-creator/amulet-of-granth/releases/latest)** page of this repo.
2. Under **Assets**, click **AmuletOfGranth-Windows.zip**.
3. Open the downloaded zip and drag **AmuletOfGranth.exe** onto your Desktop.
4. Double-click **AmuletOfGranth.exe** to play.

**The first time you open it**, Windows may show a blue "Windows protected your PC" box because the game isn't from an app store. Click **More info**, then **Run anyway**. You only have to do this once.

The game is Windows-only for now. Each time the game is updated, download the newest zip from the same page. What changed is in the [changelog](CHANGELOG.md).

> Want to try a version that's still being worked on? Open the **Actions** tab, click the newest run, scroll down to **Artifacts**, and download **AmuletOfGranth-Windows**.

### Play in your browser

**[Play it here](https://granthlord-creator.github.io/amulet-of-granth/)**, with nothing to install. You need a computer with a keyboard. It is the same game in the same Python code: [Pyodide](https://pyodide.org) runs Python inside the page.

To play without internet, make the web version yourself (see [Builds](#builds)), unzip **AmuletOfGranth-Web.zip** and double-click **play.py**. That needs [Python](https://www.python.org/downloads/).

Your run is saved in the browser every few seconds and when you close the tab. Another browser, or clearing the browser's data, means another set of saves. The Debug Arena opens without its tool window, because a page can't open a second one.

### Controls

| Do this | Keys | Mouse |
|---|---|---|
| Move | Arrow keys, WASD (Q E Z C diagonals), numpad, or vi keys | Click where you want to go |
| Attack | Walk into a monster | Click a monster next to you |
| **Auto-attack** the nearest enemy (walks to it, then hits); with a bow it aims | Space | |
| **Use your weapon**: strikes as far as it reaches without a step; with a bow it aims | F | |
| **Look around**: Tab jumps to the next thing, Enter walks there | X | Point at anything |
| **Auto-explore** (stops when it spots an enemy or reaches an item; skips items you dropped and known bad potions and scrolls) | O | |
| Wait a turn | . or numpad 5 | Click yourself |
| Pick up the item you're standing on | G or , | Click yourself |
| Character sheet and bag | I | Click the bag under the minimap |
| Read a scroll or drink a potion | Shift+R or Shift+Q | Double-click or right-click it |
| Take the stairs (up or down) | Enter (walks to the stairs down first, once you've seen them) | Click the stairs while standing on them |
| Travel across the floor | V opens the large map | Click a spot on the minimap or the large map |
| Travel to another floor | Shift+V, then the arrow keys and Enter | Click the boot under the minimap, then a floor |
| Wear or drop an item | Shift+W or Shift+D | Drag it in the bag |
| Name the items on the floor | Hold Alt | Point at one to see what it does |
| Use the bag | Arrow keys and Enter, or an item's letter | Double-click, right-click or drag |
| Sort the bag | Arrow keys to Sort, then Enter | Click Sort in the bag |
| Abilities of your class | 1 to 8 | Click the hotbar |
| Spells | Shift and 1 to 8 (Settings can swap them with the abilities) | Click the hotbar |
| Shoot a bow or crossbow | Space | Click a distant enemy |
| Aim a spell or shot | Space for the nearest target, or movement keys and Enter; Tab for the next one, Esc to cancel | Click the target, right-click to cancel |
| Spellbook (choose the spells on the hotbar) | M | Click the book under the minimap |
| **Rewind time** up to 3 turns per Time Sand, one per press | R | Click the button under the clock |
| **Foresee** the future | Hold Tab | Click the button under the clock to toggle |
| Save | Ctrl+S | |
| Help | F1 | |
| Pause menu (settings, help, save and leave) | Esc | |

**Practice.** The first time you choose New game, you can practise first: seven small rooms where short bubbles show you what to do. Nothing can go wrong there, and Practice stays in the title menu.

**Races and classes.** Start a New Game and build a hero from any of 9 races (Human, Elf, Dwarf, Orc, Halfling, Minotaur, Vampire, Ashborn, Gargoyle) and 9 classes (Warrior, Rogue, Berserker, Paladin, Monk, Ranger, Alchemist, Blood Warlock, Elementalist). Each has real strengths and real drawbacks. Your race gives passive powers, and your class gives two abilities that nobody else has, on keys 1 and 2 (the Warrior's weapon switch is on 3). Some abilities are aimed like spells: click a target or press Space.

**Growing.** Each level you choose which stat to raise. Perks are switched off for now and will come from bosses later. Ashborn grow a demonic mutation every 5 levels.

**Your character.** Press **I** to open your character sheet and bag. Drag items onto your character's slots to wear them, or double-click them. Everything you wear shows on your character. Drag an item onto the drop area under the bag to drop it. The table in the middle shows how much of each attribute comes from your race, your class, your levels, your perks, your gear and magic, each in its own column, and pointing at any number lists every single source. Pointing at your portrait explains your race and your class separately. Pointing at an item in the bag shows what would change if you wore it. Your attributes:

- **Strength** raises weapon damage.
- **Vitality** raises health.
- **Dexterity** raises dodge and critical hit chance.
- **Intelligence** adds elemental damage to every attack and gives you mana for spells.
- **Speed** lets you act more often. At speed 12 you get 6 moves for every 5 of a normal monster's. Daggers swing quickly, and two-handed weapons hit hard but swing slowly.

**Scrolls and potions.** You don't know what a scroll or potion does until you try it (a Potion of Mana is the exception): each run they have random labels and colours ("Scroll labelled ZELGO MER", "Murky Potion"). Once you use one, you know that kind for the rest of the run. A Scroll of Identify tells you what one item is without using it. Some potions are bad for you! Scrolls: Enchant Weapon, Enchant Armor, Enchantment (gives your weapon Fire, Frost, Venom or Storm), Noise, Fog, Fear, Poison, Acquirement, Transfer (moves the trait of one item to another), Identify, Teleportation and Blink. Potions: Healing, Purity, Mana, Magic, Haste, Might, Stoneskin, Fortitude, Poison and Sloth.

**Spells.** Read a tome to learn its spell. Most spells cost mana (the blue bar), blood spells cost health, a Blood Warlock pays for everything in health, and the price stands on each hotbar icon. Each spell needs some Intelligence (8 to 12 for tier 1, 15 to 20 for tier 2, 24 to 30 for tier 3): below that you can still try, but every missing point adds a chance that the spell fizzles and wastes the turn. Heavy armour and shields add to it as well, leather a little, and Strength makes up for the weight. You can know many spells and keep 8 on the hotbar.

**Every weapon fights its own way.** A sword answers a dodge with a free hit, a spear strikes from a tile away, a warhammer pushes enemies into walls, and a staff rewards standing still. Point at a weapon to read what it does. Enchanted to +3, it does it better.

**Bows and crossbows.** Wear one with arrows or bolts in the Ammo slot, then press Space to aim and again to shoot the nearest enemy.

**Damage.** Damage comes from gear and abilities. Strength raises melee damage by a share (plus a tiny flat amount), Dexterity raises bow damage, and Intelligence raises spell and ability damage.

**Sneaking.** Monsters start out unaware, shown by a closed eye. Each turn they may notice you, depending on your Stealth, how close you are, how alert that kind of monster is and how long it has been able to see you (dogs notice almost at once, only rats are oblivious). Rogues backstab unaware enemies, and heavy armour is loud.

**Sight and shots.** You see about 8 tiles. Enemy arrows and spells hang in the air for one action before they fly: red tiles are hit next turn, orange ones later, so step aside. The minimap shows explored ground, stairs you have found and enemies in sight.

**Levels.** Killing monsters gives experience. Each level gives you +2 Max HP and +1 to a stat you choose: Strength, Vitality, Dexterity or Intelligence. The cap is level 40. At levels 5, 10, 15 and 20 you also choose one of two new abilities or upgrades for your class, and at levels 8 and 18 one of two upgrades for your Echo.

**Time magic.** You have 3 *Time Sands* (golden hourglasses, bottom left). The watch in the top left steps once per turn and runs backwards when you rewind; while you foresee it shows extra hands for the turns ahead. One Time Sand takes back up to 3 turns, one per press of R, while sand swirls around the screen. Each new floor gives 2, and a boss fight allows only one. *Dream Sands* (violet) are separate and pay for resting with T: you start with 1, each new floor gives 1, and you can hold 2. Some rare late-game items give you more. After a rewind, your next action releases an *Echo*, a copy of you made of golden sand. Every class has its own: a Warrior's Echo kills the enemy you had already killed, a Rogue's leads the hunters away, and a Blood Warlock's bursts into gold-specked blood that heals. Foreseeing is free: hold Tab and ghostly outlines show where each monster will be, for the next 3 turns.

**The Dungeon.** Fight down 15 floors, with a few more monsters and new kinds as you go. Rats and goblins come first, then skeletons and orcs, and at last charging Reavers, Bone Knights and Ogres. Monsters never grow with depth, so the ones that scared you early fall quickly later. Special monsters follow no schedule, so no two runs are alike. Old Grumhold, the Troll King, waits on floor 15. Use his braziers: he heals unless he burns. The stairs behind him lead on. Most floors mix several styles, such as a cave that opens into a pillared hall or a court with a small maze inside. Floors stay exactly as you left them, so you can go back up.

**The Crypts.** Ten gothic floors of tombs, chapels and royal graves lie below the Dungeon. Here the dead leave their bodies behind, and a Bone Priest's bell wakes every body it can see. Break the bodies, or stop the priest while its bell is raised. Coffins may hold loot, but a crooked lid means a Ghoul. Beat Queen Ossaria on the tenth floor to win.

**Enemies think differently.** Archers and casters keep their distance, hurt goblins and rats run for help, and hunting dogs bark to wake the floor unless you stop them during their warning.

**Packs are puzzles.** Shieldbearers guard goblin archers, so step around the shield. Orc Drummers speed up their warband until you silence them. Pickpockets run off with your things, and trolls heal until you burn them. Slimes split under heavy blows, bombers blow up their own friends, and shamans keep goblins alive until you reach them. Step aside when an Orc Reaver charges, step back when an Ogre raises its fists, and break a Bone Knight's bones before it stands up again.

**Champions glow blue.** From floor 2, one monster per floor can carry a modifier and a power, such as an Armored Vampiric Orc. Some steal your Time Sands, and some take back their own death. They always leave better gear.

**They have lives too.** Until they notice you, monsters sleep, patrol, work or argue. Slip past sleepers, stay behind a busy one's back and wait for patrols to pass, but remember that a loud fight wakes anyone sleeping nearby.

**Watch out for:** the **Deathadder**, a fast snake whose poison stacks with every bite, and **The Hunter**, a slow giant whose serrated blade makes you bleed a share of your max health each turn. He brings fast hunting dogs.

**It's meant to be hard.** You have little health, and good armor makes a real difference. Items are scarce.

**Death is permanent.** The game saves by itself on every floor and when you leave, and dying deletes the save. If you start a run as **Merciful**, you can press **R** after falling to spend all your Time Sands and go back 3 turns for each. Boss fights are always final.

## What's in this prototype

- 9 races and 9 classes with Strength, Vitality, Dexterity and Intelligence, raised by your own choice on every level.
- 65 spells from tomes in seven schools, and bows and crossbows with many kinds of ammunition.
- 12 gear slots (helmet, amulet, cape, armour, gloves, belt, boots, two rings, two hands, ammo) and 33 kinds of weapons, shields and armour in rising materials, from rusty to steel in the Dungeon. Jewellery, belts and capes add lifesteal, thorns, regeneration and more. Gear shows on your character, and enchanted gear glows.
- 12 scrolls and 10 potions, unidentified until you use or identify them.
- Experience levels (cap 40), auto-explore and auto-attack.
- Inventory and character sheet with drag and drop and double-click.
- The Dungeon: 15 procedurally generated floors built from 8 layout styles and 7 kinds of region that mix on one floor, themed set-pieces, and up and down stairs. Floors persist.
- A Speed stat and weapon swing speeds, with an energy-based turn system.
- Poison and bleeding, the Deathadder, The Hunter and hunting dogs.
- Limited sight, stealth, a minimap and warnings for incoming shots.
- Random loot (better deeper down, sometimes dropped by monsters). Rings, amulets, capes and belts are always Magic, Awakened or Legendary, and their tables live in `src/aog/data/trinkets.json`. Weapons, shields and armour are mostly plain, and the odds and traits of the rest live in `src/aog/data/gear_ranks.json`.
- Lighting: torches with wall shadows, glowing spells, drifting dust and soft edges of sight, with a steady mode and an off switch
- Hit feedback: freeze-frames, screen shake, white flashes, knockback, blood and spark particles, pop-up damage numbers and crits.

## For developers

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python main.py            # title screen
python main.py --seed 42  # new run with a fixed map
SDL_VIDEODRIVER=dummy python -m pytest -q
```

**Explore the Crypts** in the title menu starts right after Grumhold with one of three ready-made heroes. They live in `src/aog/data/crypt_heroes.json`. Such a visit is never saved, and F12 opens the debug tools.

### Layout

All code lives in the `aog` package under `src/`; `main.py` only reads the command line and starts `GameApp`. Every module is small, has one main class and starts with a fixed header (classes, purpose, description).

| Folder | What it does |
|---|---|
| `src/aog/data/` | Classes, floors, biomes, vaults, monsters, items and progression as JSON. Add content here. The practice floor is drawn in `practice.json`. Special rooms are in `scenes.json` and everyday props in `furnishings.json`. |
| `src/aog/content/` | Frozen templates for that data and the `ContentRegistry` that holds them. |
| `src/aog/factories/` | Loading content, and building worlds, players, monsters, loot and floors from it. |
| `src/aog/world/` | The map, tile types and the level generator with its 8 layout strategies, mixed regions, vaults, obstacles and stairs. |
| `src/aog/ecs/`, `src/aog/components/` | Entities as plain data components, and the `World` that holds a run's state. |
| `src/aog/systems/` | Rules: stats, speed and time, combat, status effects, equipment, items, abilities, floors, FOV. No rendering. |
| `src/aog/commands/` | Every player action as a replayable, undoable command. |
| `src/aog/timeline/` | Rewind (mementos), peek (future simulation) and the world fingerprint. |
| `src/aog/persistence/` | Save records, the save file and background save/load jobs. |
| `src/aog/ai/` | Monster behaviours, pathfinding, auto-explore and auto-attack. |
| `src/aog/events/`, `src/aog/core/` | Game events and the event bus that carries them, plus shared types. |
| `src/aog/concurrency/` | The task runner that runs loading, saving and peeking on worker threads. |
| `src/aog/data/art/` | The hero's gear, the monsters and every spell and ability effect as PNG sheets with JSON lists. Edit the art here. |
| `src/aog/data/sounds/` | Recorded sound effects, three takes each, with their sources in `CREDITS.md`. |
| `src/aog/effects/vfx/` | What effect plays when: the parts of each effect and how they attach to casters, victims, missiles and lines. |
| `src/aog/rendering/` | The camera, the world renderers, the dungeon tiles and icons painted in code, and the pixel font. |
| `src/aog/effects/` | Particles, damage numbers, shake and hit-stop, driven by game events. |
| `src/aog/ui/` | HUD, hotbar, tooltips, menus, and the character sheet and bag screen. `ui/theme/` holds the hourglass look: colours, frames, clocks and icons. |
| `src/aog/input/` | Key bindings. |
| `src/aog/states/` | Screens: boot, title, character select, loading, playing and practice. Each practice lesson is a small class in `practice/lessons/`. |
| `src/aog/app/` | Window, main loop and service wiring. `WebGameApp` runs the loop in a browser. |
| `web/` | The web version: its build script, its page and its browser check. |
| `tests/` | Mirrors `src/aog/`. |

### How time manipulation works

The simulation is **deterministic**. All randomness comes from one seeded RNG inside the `World`, and the only way to change the world is to execute a command. So:

- A run is just `seed + list of actions`, and the save file stores both. It also holds a checkpoint: the world as it was at the oldest turn you can still rewind to. Loading starts there and replays only the turns after it. If the checkpoint doesn't fit or gives a different world, the whole run is replayed instead.
- The timeline keeps a memento before every turn. **Rewind** restores them. Sand lives outside the world, so rewinding can't refund itself. Free actions (sorting the bag) are recorded for replay but don't get a memento, so one rewind always steps back one whole turn.
- **Peek** clones the world on a worker thread and simulates "wait" for 3 turns. Because it's deterministic, the preview is exactly what will happen, including dice rolls.

The tests check these guarantees: replay equals the original, rewind restores the exact state, peek matches the real future (also when computed in the background), and every floor tile is reachable.

### Builds

**Web.** This makes `build/web` and `build/AmuletOfGranth-Web.zip`:

```bash
pip install -r requirements.txt -r web/requirements.txt
python web/build.py --zip
python build/web/play.py
```

`.github/workflows/pages.yml` publishes it to GitHub Pages on every push to `main` or the branch where the game is being made. It goes online only when the tests pass, the Windows game starts and the built page plays a short run in a real browser. To run that last check yourself after a build (use `--channel msedge` without Chrome):

```bash
pip install -r web/requirements-check.txt
python web/browser_check.py
```

The folder is a plain static site, so it also works on itch.io (choose "This file will be played in the browser") or any web host. `web/page/` holds the page itself. The first build downloads Python for the browser and renders the music, which a browser would need minutes for.

**Windows.** `.github/workflows/windows.yml` runs the tests, packages the game with PyInstaller for Windows, and smoke-tests the build. `build.yml` and `pages.yml` both call it. Pushes to `main` publish the zip on the `latest` release. Pushing a version tag such as `v0.1` publishes it as its own release, "AoG Version 0.1".
