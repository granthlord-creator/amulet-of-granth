# Taken out for now

Things Kemal took out of the game on 28 December 2026, during the Sands rework. They can come back later, but need a new design first, because they were made for the old Sands. The data below is exactly what was in the game.

## Chronari (race)

From `src/aog/data/races.json`. The rules behind its mods (haste after a rewind, free rewinds, longer peeks, smaller refills) are still in the code, but nothing uses them.

```json
{
    "key": "chronari",
    "name": "Chronari",
    "blurb": "Born outside of time. Rewinds more, lives less.",
    "skin": [170, 200, 230],
    "stats": {"str": -2, "int": 2, "dex": 1},
    "mods": {"rewind_haste": 3, "sand": 2, "peek_bonus": 1, "free_rewind_every": 4, "sand_refill_penalty": 1, "max_hp_pct": -20},
    "pros": ["+2 Sands of Time", "Peeks one turn further", "Every 4th rewind is free", "Hasted for 3 turns after every rewind"],
    "cons": ["20% less health and -2 Strength", "Unmoored: Sands refill one short on each new floor"]
  }
```

Its own perk, from `src/aog/data/perks.json`:

```json
{"key": "temporal_echo", "name": "Temporal Echo", "desc": "+1 Sand, peek one more turn", "tags": ["chronari"], "mods": {"sand": 1, "peek_bonus": 1}}
```

Its titles for each class, from `src/aog/data/titles.json`:

```json
  "chronari": {
    "warrior": "Veteran of Tomorrow",
    "rogue": "Second Thief",
    "berserker": "Endless Rage",
    "paladin": "Hourkeeper",
    "ranger": "Foreseer",
    "monk": "Timeless",
    "alchemist": "Hourbrewer",
    "blood_warlock": "Borrowed Blood",
    "elementalist": "Sandshaper"
  }
```

## Chronomancer's Hourglass (amulet)

From `src/aog/data/items.json`. It always lay on floor 8, through `"fixed_loot": {"chrono_hourglass": 8}` in `src/aog/data/floors.json`.

```json
{
    "key": "chrono_hourglass",
    "name": "Chronomancer's Hourglass",
    "kind": "amulet",
    "style": "hourglass",
    "color": [240, 200, 90],
    "sand": 2,
    "stats": {"int": 2},
    "min_floor": 8,
    "unique": true
  }
```
