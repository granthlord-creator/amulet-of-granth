"""
Classes or Structs:
    MonsterComponent: Marks an entity as a monster and names its template.

Purpose:
    This module tags monsters and points them at their shared stat block.
    The template holds speed, swing time, poison and bleed for every monster of that kind.
    Storing only the key keeps monsters cheap to copy for rewind.

Description:
    MonsterComponent is a mutable slotted dataclass, and remains names what a body can rise as.
    Systems look up the MonsterTemplate in the ContentRegistry by this key.
    An entity without this component is the player.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.components.brain_component import BrainComponent
from aog.components.champion_component import ChampionComponent
from aog.components.court_component import CourtComponent
from aog.components.pastime_component import PastimeComponent


@dataclass(slots=True)
class MonsterComponent:
    kind: str
    brain: BrainComponent = field(default_factory=BrainComponent)
    pastime: PastimeComponent = field(default_factory=PastimeComponent)
    carried: str = ""
    purse: int = 0
    champion: ChampionComponent | None = None
    boss: bool = False
    remains: str = ""
    raised: bool = False
    fallen: bool = False
    summoned: bool = False
    court: CourtComponent | None = None
    poison_resist: int = 0

    @property
    def laden(self) -> bool:
        """It got away with something and only wants to run."""
        return bool(self.carried or self.purse)
