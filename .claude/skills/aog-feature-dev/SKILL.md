---
name: aog-feature-dev
description: House rules for writing code in The Amulet of Granth (W:\AoG), a Python turn-based roguelike built on tcod, pygame-ce and numpy. Use this skill for EVERY feature, system, mechanic, refactor or new file in this project — whenever the user asks to add, build, implement, change or extend anything in the game (e.g. "add an inventory", "make enemies flee", "time rewind ekle", "yeni bir silah sistemi yap"), even if they don't mention architecture, patterns, threading or style. It enforces design patterns, modularity, safe multi-threading, many small files, consistent naming, a clean folder tree and the mandatory 3-part file header comment.
---

# Amulet of Granth — Feature Development Rules

The owner of this project wants every feature built the same way: many small,
well-named modules wired together with recognizable design patterns, with
concurrency considered from the start, and a fixed header comment at the top of
every script. Consistency is the point — a file written today should look like
it was written by the same hand as a file written six months from now.

Follow the workflow below for each feature request.

## Workflow

1. **Survey first.** Look at the existing tree under `src/aog/` (and `tests/`)
   before creating anything. Reuse the existing package, base classes, event bus
   and naming; extend rather than duplicate.
2. **Check the request for conflicts and gaps.** Before designing, and again
   whenever something surfaces mid-task, apply the "Stop and ask" rule below.
   Do not continue until the owner has answered.
3. **Design before code.** Briefly state to the user (a few lines):
   - which folders/files you will add or change,
   - which design pattern(s) each piece uses and why,
   - what (if anything) runs off the main thread and how results come back.
4. **Implement** in small files following the rules below.
5. **Header check.** Run the header validator on every file you touched:
   ```powershell
   .\.venv\Scripts\python.exe .claude\skills\aog-feature-dev\scripts\check_headers.py src tests main.py
   ```
   Fix every reported problem before finishing.
6. **Test.** Add or update tests under `tests/` mirroring the source path, and
   run them with `.\.venv\Scripts\python.exe -m pytest -q` if pytest is set up.

## Stop and ask — logic conflicts and missing details

The owner wants to be asked, not guessed for. If what the owner described has a
**logical conflict** or is **missing something needed** to build it correctly,
stop the task and ask before writing (more) code.

Stop when, for example:

- two parts of the request contradict each other (e.g. "enemies can't see
  invisible players" and "the boss always targets the player"),
- the request contradicts existing game rules or code (rewind determinism,
  an existing mechanic, data already in `src/aog/data/`),
- a number, rule, edge case or behaviour the feature depends on is not specified
  and has no obvious answer in the code (damage values, what happens on death,
  stacking, interaction with rewind/peek, UI placement...),
- the request is ambiguous enough that two reasonable readings lead to
  different designs.

How to stop:

1. Halt the work at that point — do not implement a guessed version "for now".
2. Tell the owner, briefly and concretely, what the conflict or gap is and
   where it comes from (their words vs. other words or existing code).
3. Ask clear, numbered questions; where helpful, offer 2–3 options with your
   recommended one first.
4. Wait for the answers, then resume the task from where it stopped, applying
   them. If an answer creates a new conflict, stop and ask again.

Do not stop for things with a conventional default or that the code already
answers (naming, file placement, pattern choice) — decide those yourself and
mention them in the design summary.

## Rule 1 — Design patterns, generously

Reach for a named pattern whenever one fits; the owner prefers explicit,
recognizable structure over ad-hoc code. Name the pattern in the file's
Description so readers know what they are looking at. Don't invent a pattern
where a plain function is clearly enough — "generous" means "look for the fit
every time", not "wrap everything".

The patterns that fit this game best (details and sketches in
`references/patterns.md` — read it when designing a new system):

| Need | Pattern |
|---|---|
| Player/AI actions, **time rewind** | Command (with `execute`/`undo`) |
| Snapshots for rewind & "peek the future" | Memento |
| Game screens / modes (menu, play, inventory, targeting) | State |
| Decoupling systems (damage → UI log, sound, achievements) | Observer via `EventBus` |
| Creating monsters/items/tiles from data | Factory / Abstract Factory, Prototype |
| AI behaviours, damage formulas, map generators | Strategy |
| Entities | Entity–Component–System (data components, logic in systems) |
| Shared tile/glyph data | Flyweight |
| Bullets, particles, temporary effects | Object Pool |
| Access to shared services | Dependency injection through constructors (no global singletons) |

## Rule 2 — Modularity and multi-threading first

**Modularity.** Each module has one responsibility and depends on abstractions
(`BaseXxx` ABCs or `XxxProtocol` Protocols), not on concrete siblings. Systems
communicate through the event bus or injected interfaces, never by importing
each other's internals. No circular imports: if two modules need each other,
extract an interface into a lower layer.

**Multi-threading.** Design every feature asking "what here can run in the
background?" — but respect the constraints of this game, because getting them
wrong causes crashes or breaks time rewind:

- **The main thread owns the window, input, rendering and game state.**
  tcod/SDL and pygame event/render calls must stay on the main thread.
- **Workers compute, the main thread applies.** Background work (map/level
  generation, pathfinding fields, FOV pre-computation, future-peek simulation,
  save/load I/O, asset loading) runs on a worker and returns an immutable result
  (frozen dataclass or numpy array copy) through `concurrent.futures.Future` or a
  `queue.Queue` that the main loop drains each frame.
- **Determinism is sacred.** The rewind/peek mechanic relies on replayable
  turns. Worker results must not depend on scheduling order; give each job its
  own seeded `random.Random` / `numpy.random.Generator` derived from the game
  seed. Never mutate live game state from a worker.
- Prefer `ThreadPoolExecutor` (numpy and file I/O release the GIL). Use
  `ProcessPoolExecutor` only for pure-Python CPU-heavy jobs with picklable
  inputs.
- All concurrency helpers live in `src/aog/concurrency/` (task runner, result
  queue, cancellation tokens). Reuse them instead of creating raw `Thread`s.
- Shared mutable data across threads needs a lock, and the lock lives next to
  the data it protects, in the same class.

See `references/threading.md` for the task-runner design and examples.

## Rule 3 — Many small files, never one big script

- One primary class per file; small helper dataclasses/enums used only by that
  class may live with it.
- Aim for files under ~200 lines. When a file grows past that or gains a second
  responsibility, split it.
- `main.py` at the repository root only builds the app and calls `run()`;
  everything else lives in the `aog` package.
- Use package `__init__.py` files to re-export the public API of a package so
  callers write `from aog.combat import DamageSystem`.

## Rule 4 — Consistent syntax and naming

| Thing | Convention | Example |
|---|---|---|
| Packages / folders | `snake_case`, plural for collections | `components/`, `systems/` |
| Files | `snake_case.py`, named after the main class | `melee_attack_command.py` |
| Classes | `PascalCase` + role suffix | `MeleeAttackCommand`, `FovSystem`, `HealthComponent`, `GoblinFactory`, `PlayingState` |
| Abstract bases | `Base` prefix, in `base_*.py` | `BaseCommand` in `base_command.py` |
| Protocols | `Protocol` suffix | `RendererProtocol` |
| Functions / methods / variables | `snake_case`, verbs for functions | `compute_path()`, `turn_count` |
| Private members | single leading underscore | `_event_bus` |
| Constants | `UPPER_SNAKE` in a `constants.py` of the package | `MAX_REWIND_TURNS` |
| Events | past-tense `PascalCase` + `Event` | `EntityDiedEvent` |
| Enums | `PascalCase` class, `UPPER_SNAKE` members | `Direction.NORTH_EAST` |

Syntax rules, applied everywhere:

- `from __future__ import annotations` at the top of every module; full type
  hints on all signatures.
- Data-only "structs" are `@dataclass(slots=True)` (add `frozen=True` for values
  passed between threads or stored in snapshots).
- Imports: standard library, third-party, then `aog.*`, separated by blank
  lines; absolute imports only.
- `pathlib.Path` for paths, `logging` (one `logger = logging.getLogger(__name__)`
  per module) instead of `print`, f-strings for formatting.
- 4-space indent, max line length 100, double quotes.

## Rule 5 — Clean folder and file layout

More folders and files are fine; disorder is not. Put each file where its role
says it belongs, and mirror the source tree under `tests/`.

```
W:\AoG\
├── main.py                     # entry point only
├── requirements.txt
├── src/aog/
│   ├── app/                    # App bootstrap, main loop, dependency wiring
│   ├── core/                   # constants, shared types, base classes, event bus
│   ├── concurrency/            # task runner, result queues, cancellation
│   ├── ecs/                    # Entity, World/registry, base component & system
│   ├── components/             # pure data components
│   ├── systems/                # logic over components (movement, combat, fov, ai...)
│   ├── commands/               # Command objects (player & AI actions)
│   ├── timeline/               # rewind / peek-future: mementos, history, simulator
│   ├── world/                  # map, tiles, dungeon generators (Strategy)
│   ├── factories/              # entity/item/tile factories, data loaders
│   ├── ai/                     # AI behaviour strategies
│   ├── states/                 # game states (menu, playing, inventory, ...)
│   ├── input/                  # input mapping to commands
│   ├── rendering/              # renderers, consoles, camera
│   ├── ui/                     # widgets, panels, message log
│   ├── persistence/            # save/load, serialization
│   ├── achievements/           # achievement interface for store services
│   └── data/                   # JSON/TOML definitions (monsters, items, tiles)
└── tests/                      # mirrors src/aog/
```

Create a folder only when the first file for it arrives. If a feature needs a
new top-level area, add it here in this list's style and tell the user.

## Rule 6 — Mandatory header comment in every script

Every `.py` file (including `__init__.py`, tests and `main.py`) starts with a
module docstring with exactly these three headings, in this order:

```python
"""
Classes or Structs:
    MeleeAttackCommand: Command that resolves a melee hit and can undo it.
    MeleeAttackResult: Frozen dataclass describing the outcome of one attack.

Purpose:
    This module turns a melee attack into a reversible command object.
    It lets the timeline record, replay and rewind every attack exactly.
    It keeps combat rules out of input handling and AI code.

Description:
    MeleeAttackCommand implements the Command pattern on top of BaseCommand.
    Executing it asks the injected DamageStrategy for the damage and publishes an
    AttackResolvedEvent on the event bus. Undo restores the target's previous
    HealthComponent value from the memento captured during execution.
"""
from __future__ import annotations
```

- **Classes or Structs:** one line per class/dataclass/enum/Protocol in the
  file: `Name: short role.` If the file has none (e.g. a functions-only
  module or `__init__.py`), write `None` and name the module's role in Purpose.
- **Purpose:** exactly **3 sentences** — *why* this file exists and what problem
  it solves for the game.
- **Description:** exactly **3 sentences** — *how* it works: the pattern used,
  key collaborators, threading notes if any.
- Write the header in clear, simple English; each sentence ends with a period
  and stands on its own. Update the header whenever the file's contents change.

`scripts/check_headers.py` enforces the structure and sentence counts.

## Finishing a feature

In the reply to the user, list the files created/changed grouped by folder,
the patterns used, and what runs in the background — briefly.
