"""
Classes or Structs:
    HitNotes: What the observers tell each other about the action being shown.

Purpose:
    One action sends many events at once, and several observers draw parts of it.
    The one that shows a missile knows when it lands, and the one that shows numbers needs that.
    These notes carry such facts for a single action and are then thrown away.

Description:
    HitNotes is a mutable slotted dataclass that the EffectStage clears on every update.
    Arrivals and hues are kept by creature, travels by spell or bomb, and wounds by both fighters.
    The act fields remember which ability is running, so that its victims can be shown.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.core.types import Color
from aog.effects.vfx.anchor import NOBODY, Anchor


@dataclass(slots=True)
class HitNotes:
    arrivals: dict[int, float] = field(default_factory=dict)
    hues: dict[int, Color] = field(default_factory=dict)
    travels: dict[str, float] = field(default_factory=dict)
    wounds: set[tuple[int, int]] = field(default_factory=set)
    shown: set[tuple[str, int]] = field(default_factory=set)
    act: str = ""
    actor: int = -1
    order: int = 0
    previous: Anchor | None = None

    def begin(self, act: str, actor: int, previous: Anchor) -> None:
        self.act, self.actor, self.order, self.previous = act, actor, 0, previous

    def wounded(self, eid: int, attacker: int) -> bool:
        """Whether this attacker, or anyone when nobody is known, drew blood from the creature."""
        return any(
            victim == eid and attacker in (striker, NOBODY) for striker, victim in self.wounds
        )

    def wait(self, eid: int, attacker: int = -1) -> float:
        """Seconds until the blow on this creature is seen to land."""
        running = self.travels.get(self.act, 0.0) if attacker == self.actor else 0.0
        return self.arrivals.get(eid, running)
