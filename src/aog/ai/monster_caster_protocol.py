"""
Classes or Structs:
    MonsterCasterProtocol: What the monster brain needs from whoever runs monster spells.

Purpose:
    This module lets monster AI cast spells and shoot without importing the spell system.
    The AI layer sits below the spell layer, so it only knows this small interface.
    A null caster keeps every monster a plain melee brawler.

Description:
    MonsterCasterProtocol is a typing Protocol with a single try_cast method.
    SpellRegistry satisfies it, and NullMonsterCaster is the do-nothing default.
    Try_cast returns True when the monster used its action on a spell or shot.
"""

from __future__ import annotations

from typing import Protocol

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class MonsterCasterProtocol(Protocol):
    def try_cast(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """Cast or shoot if this monster wants to and can; True when it did."""
        ...


class NullMonsterCaster:
    def try_cast(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        return False
