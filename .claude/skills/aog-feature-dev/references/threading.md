# Concurrency Design for Amulet of Granth

How background work fits into a turn-based game whose window, input and
rendering must stay on the main thread, and whose rewind mechanic needs
deterministic turns.

## The model: workers compute, main thread applies

```
main thread (game loop)                   worker pool
────────────────────────                  ───────────
poll input → command                      
submit job ─────────────────────────────▶ pure function(seeded inputs)
render frame                                     │
drain ResultQueue ◀───────────────────────────── immutable result
apply result to world, publish events
```

- Workers receive immutable inputs (frozen dataclasses, numpy copies, seeds).
- Workers return immutable results; they never touch `World`, the renderer or
  the event bus directly.
- The main loop drains completed results once per frame and applies them.

## Package layout: `src/aog/concurrency/`

| File | Class | Role |
|---|---|---|
| `task_runner.py` | `TaskRunner` | Wraps a `ThreadPoolExecutor` (optional process pool); `submit(job) -> TaskHandle`; shutdown on app exit. |
| `task_handle.py` | `TaskHandle` | Wraps a `Future`; `is_done()`, `result()`, `cancel()`. |
| `result_queue.py` | `ResultQueue` | Thread-safe queue the main loop drains with `drain(max_items)`. |
| `cancellation_token.py` | `CancellationToken` | Cooperative cancellation checked inside long jobs (e.g. a future-peek replay made stale by a new player move). |
| `base_job.py` | `BaseJob` | Abstract job: `run(token) -> result`; each job carries its own seed. |
| `seeded_rng.py` | `derive_rng()` | Derives a per-job `numpy.random.Generator` from the game seed + job key. |

## Good candidates for background jobs

- Level/map generation for the next floor while the player is on the current one.
- `FutureSimulator` peeks (replaying N turns from a memento copy).
- Dijkstra/pathfinding fields via `tcod.path` / numpy over a map copy.
- Save/load and serialization (file I/O).
- Loading/parsing data files and tilesets at startup.

## Keep on the main thread

- tcod context / SDL / pygame window, event polling and drawing.
- Applying commands and mutating `World`.
- `EventBus.publish` (workers use `publish_threadsafe`, which enqueues).

## Determinism checklist

- Each job gets its RNG from `derive_rng(game_seed, job_key)`; never use the
  global `random` module.
- Results are applied in a deterministic order (by turn/job key), not in
  completion order, when order affects game state.
- A stale result (its turn was rewound) is discarded: tag results with the
  turn number / timeline branch id and compare before applying.

## Choosing executors

- `ThreadPoolExecutor`: default. numpy, tcod pathfinding and file I/O release
  the GIL, so threads parallelize well here.
- `ProcessPoolExecutor`: only for pure-Python CPU-heavy jobs; inputs and outputs
  must be picklable and small.
- Shared mutable objects need a `threading.Lock` owned by the class that owns
  the data; prefer avoiding shared mutation entirely.
