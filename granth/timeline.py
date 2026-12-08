"""Time manipulation.

A run is fully described by its seed plus the list of actions taken. The
timeline keeps a snapshot of the state before every action, so:

* **Rewind** pops snapshots off the end. It costs Sand, a limited resource
  that lives *outside* the game state, so rewinding never refunds itself.
* **Peek** runs the simulation forward on a throwaway copy. Because the game
  is deterministic, what you see is exactly what will happen if you wait.
* **Save/load** only needs the seed, the action list and the Sand left;
  loading replays the actions.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from .game import GameState, new_game, perform

MAX_SAND = 20
SAND_PER_KILL = 1


class Timeline:
    def __init__(self, seed: int):
        self.seed = seed
        self.state: GameState = new_game(seed)
        self.actions: list[list] = []
        self.snapshots: list[GameState] = []
        self.sand = MAX_SAND
        self._peek_cache: tuple[int, list] | None = None

    # ------------------------------------------------------------ playing
    def step(self, action) -> list | None:
        snapshot = self.state.clone()
        kills_before = self.state.kills
        events = perform(self.state, tuple(action))
        if events is None:
            return None
        self.snapshots.append(snapshot)
        self.actions.append(list(action))
        self.sand = min(MAX_SAND, self.sand + (self.state.kills - kills_before) * SAND_PER_KILL)
        self._peek_cache = None
        return events

    # ------------------------------------------------------------- rewind
    def can_rewind(self) -> bool:
        return self.sand > 0 and bool(self.snapshots)

    def rewind(self, turns: int = 1) -> bool:
        if not self.can_rewind():
            return False
        turns = min(turns, len(self.snapshots), self.sand)
        self.state = self.snapshots[-turns]
        del self.snapshots[-turns:]
        del self.actions[-turns:]
        self.sand -= turns
        self._peek_cache = None
        return True

    # --------------------------------------------------------------- peek
    def peek(self, turns: int = 3) -> list[dict]:
        """Simulate waiting ``turns`` times. Returns one frame per future turn."""
        key = len(self.actions)
        if self._peek_cache and self._peek_cache[0] == key:
            return self._peek_cache[1]
        sim = self.state.clone()
        frames = []
        for _ in range(turns):
            if perform(sim, ("wait",)) is None:
                break
            frames.append({
                "positions": {m.eid: (m.x, m.y) for m in sim.monsters()},
                "player_hp": sim.player.hp,
                "player_alive": sim.player.alive,
            })
        self._peek_cache = (key, frames)
        return frames

    # --------------------------------------------------------- save/load
    def to_json(self) -> str:
        return json.dumps({"version": 1, "seed": self.seed, "actions": self.actions, "sand": self.sand})

    @classmethod
    def from_json(cls, text: str) -> "Timeline":
        data = json.loads(text)
        tl = cls(data["seed"])
        for action in data["actions"]:
            tl.step(action)
        tl.sand = data["sand"]
        return tl


def save_path() -> Path:
    base = os.environ.get("GRANTH_SAVE_DIR")
    return Path(base) if base else Path.home() / ".amulet_of_granth" / "save.json"


def save(tl: Timeline) -> None:
    path = save_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(tl.to_json())
    tmp.replace(path)


def load() -> Timeline | None:
    path = save_path()
    if not path.exists():
        return None
    try:
        return Timeline.from_json(path.read_text())
    except (ValueError, KeyError):
        return None


def delete_save() -> None:
    save_path().unlink(missing_ok=True)
