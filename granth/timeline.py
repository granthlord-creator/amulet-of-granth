"""Time manipulation.

A run is fully described by its seed, class and the list of actions taken.
The timeline keeps a snapshot of the state before every turn, so:

* **Rewind** goes back one turn at a time. Each turn costs one Sand of Time,
  a scarce resource (3 to start, more from rare gear) that lives *outside*
  the game state, so rewinding never refunds itself. Sands refill the first
  time you reach each floor.
* **Peek** runs the simulation forward on a throwaway copy, one future turn
  per Sand you hold. Because the game is deterministic, what you see is
  exactly what will happen if you wait.
* **Save/load** only needs the seed, class, action list and Sand left;
  loading replays the actions.

Free actions (sorting your bag) are recorded for replay but don't create a
snapshot, so a rewind always steps back a whole turn.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from .game import FREE_ACTIONS, GameState, new_game, perform

SAVE_VERSION = 4


class Timeline:
    def __init__(self, seed: int, cls: str = "warrior"):
        self.seed = seed
        self.cls = cls
        self.state: GameState = new_game(seed, cls)
        self.actions: list[list] = []
        self.snapshots: list[tuple[GameState, int]] = []  # (state before turn, len(actions) then)
        self.sand = self.state.max_sand
        self._peek_cache: tuple | None = None

    @property
    def max_sand(self) -> int:
        return self.state.max_sand

    # ------------------------------------------------------------ playing
    def step(self, action) -> list | None:
        action = tuple(action)
        if action[0] in FREE_ACTIONS:
            events = perform(self.state, action)
            if events is not None:
                self.actions.append(list(action))
                self._peek_cache = None
            return events
        snapshot = self.state.clone()
        events = perform(self.state, action)
        if events is None:
            return None
        self.snapshots.append((snapshot, len(self.actions)))
        self.actions.append(list(action))
        if any(ev[0] == "floor" and ev[2] for ev in events):  # first visit to a floor
            self.sand = self.max_sand
        self.sand = min(self.sand, self.max_sand)
        self._peek_cache = None
        return events

    # ------------------------------------------------------------- rewind
    def can_rewind(self) -> bool:
        return self.sand > 0 and bool(self.snapshots)

    def rewind(self, turns: int = 1) -> bool:
        if not self.can_rewind():
            return False
        turns = min(turns, len(self.snapshots), self.sand)
        state, n_actions = self.snapshots[-turns]
        self.state = state
        del self.snapshots[-turns:]
        del self.actions[n_actions:]
        self.sand -= turns
        self._peek_cache = None
        return True

    # --------------------------------------------------------------- peek
    def peek(self, turns: int | None = None) -> list[dict]:
        """Simulate waiting. One frame per future turn; defaults to one per Sand held."""
        if turns is None:
            turns = self.sand
        key = (len(self.actions), turns, id(self.state))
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
        return json.dumps({"version": SAVE_VERSION, "seed": self.seed, "cls": self.cls,
                           "actions": self.actions, "sand": self.sand})

    @classmethod
    def from_json(cls, text: str) -> "Timeline":
        data = json.loads(text)
        if data.get("version") != SAVE_VERSION:
            raise ValueError("old save format")
        tl = cls(data["seed"], data["cls"])
        for action in data["actions"]:
            tl.step(action)
        tl.sand = data["sand"]
        return tl


def save_path() -> Path:
    base = os.environ.get("GRANTH_SAVE_DIR")
    return Path(base) / "save.json" if base else Path.home() / ".amulet_of_granth" / "save.json"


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
    except (ValueError, KeyError, TypeError):
        return None


def has_save() -> bool:
    return load_ok(save_path())


def load_ok(path: Path) -> bool:
    if not path.exists():
        return False
    try:
        return json.loads(path.read_text()).get("version") == SAVE_VERSION
    except ValueError:
        return False


def delete_save() -> None:
    save_path().unlink(missing_ok=True)
