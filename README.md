# The Amulet of Granth

A high-fantasy, turn-based roguelike where you can rewind time and peek into the future.

## How to play (no coding needed)

1. Open the **[Latest build](https://github.com/granthlord-creator/amulet-of-granth/releases/latest)** page of this repo.
2. Under **Assets**, click **AmuletOfGranth-Windows.zip** if you're on Windows, or **AmuletOfGranth-Mac.zip** if you're on a Mac.
3. Open the downloaded zip and drag what's inside onto your Desktop.
4. Double-click **AmuletOfGranth** to play.

**The first time you open it**, your computer may warn you because the game isn't from an app store:

- **Windows:** if a blue "Windows protected your PC" box appears, click **More info**, then **Run anyway**.
- **Mac:** if it says the app "can't be opened", open **System Settings → Privacy & Security**, scroll down, and click **Open Anyway** next to AmuletOfGranth.

You only have to do this once. Each time the game is updated, download the newest zip from the same page.

> Want to try a version that's still being worked on? Open the **Actions** tab, click the newest run, scroll down to **Artifacts**, and download the zip for your computer.

### Controls

| Do this | Keys | Mouse |
|---|---|---|
| Move | Arrow keys, WASD (Q E Z C diagonals), numpad, or vi keys | Click where you want to go |
| Attack | Walk into a monster | Click a monster next to you |
| Wait a turn | Space | Click yourself |
| Equip the item you're standing on | G | Click yourself |
| Cleave (hit everything around you) | 1 | Click the hotbar |
| Second Wind (heal) | 2 | Click the hotbar |
| **Rewind time** one turn (hold to keep going) | R | Click the hotbar |
| **Peek** at the next 3 turns | Hold Tab | Click the hotbar to toggle |
| Save | Ctrl+S | |
| Help | F1 | |
| Save and quit | Esc | |

**Time magic.** Rewinding costs *Sands of Time* (bar at the bottom left). Every kill gives a grain back. Peeking is free: hold Tab and ghostly outlines show where each monster will be if you wait, and how much health you'll have.

**Death is permanent.** You can save and quit at any time, but dying deletes your save. If you fall and still have sand left, hold **R** to rewind and undo your mistake.

## What's in this prototype

- Procedurally generated levels with three biomes (Mossy Barrows, Ashen Halls, Frost Hollow), each with its own monsters and obstacles.
- You see everything except what's behind walls, trees, pillars and crystals.
- Gear shows on your character. Pick up a helmet, shield, armour or weapon and your sprite changes.
- Random loot plus a fixed unique item (the Warden's Horned Helm) in every level.
- Hit feedback: freeze-frames, screen shake, white flashes, knockback, blood and spark particles, pop-up damage numbers and crits.

## For developers

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python main.py            # title screen
python main.py --seed 42  # new run with a fixed map
SDL_VIDEODRIVER=dummy python -m pytest -q tests
```

### Layout

| File | What it does |
|---|---|
| `granth/data.py` | Biomes, monsters and items as plain data. Add content here. |
| `granth/mapgen.py` | Level generation: rooms, caverns, corridors, Voronoi biome regions, obstacles. |
| `granth/game.py` | Turn rules: movement, combat, abilities, monster AI, FOV. No rendering. |
| `granth/timeline.py` | Rewind, peek and save/load. |
| `granth/sprites.py` | Placeholder pixel art generated in code, with gear drawn as layers. |
| `granth/app.py` | pygame-ce rendering, input, effects and HUD. |

### How time manipulation works

The simulation is **deterministic**. All randomness comes from one seeded RNG inside the game state, and the only way to change the world is `perform(state, action)`. So:

- A run is just `seed + list of actions`. That's what the save file stores, and loading replays it.
- The timeline keeps a snapshot before every action. **Rewind** pops snapshots. Sand lives outside the game state, so rewinding can't refund itself.
- **Peek** clones the state and simulates "wait" a few turns. Because it's deterministic, the preview is exactly what will happen, including dice rolls.

`tests/test_core.py` checks these guarantees: replay equals the original, rewind restores the exact state, peek matches the real future, and every floor tile is reachable.

### Builds

`.github/workflows/build.yml` runs the tests, packages the game with PyInstaller for Windows and macOS, and smoke-tests each build. Pushes to `main` publish the zips on the `latest` release.
