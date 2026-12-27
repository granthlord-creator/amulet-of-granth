"""
Classes or Structs:
    TrickShot: Says how one ability's shot differs from a normal one.

Purpose:
    This module lets every shooting ability use the normal bow and arrows.
    The ability only names itself and the share of the damage it keeps.
    A trick always looses one missile, even from a crossbow that shoots several.

Description:
    TrickShot is an immutable value that RangedSystem writes into the flying Projectile.
    The handler with the same key does its work when the missile hits.
    A flat shot ignores the distance, so Disengage is always exactly half a shot.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World

TrickHandler = Callable[[World, Projectile, Entity, list[BaseEvent]], None]


@dataclass(frozen=True, slots=True)
class TrickShot:
    key: str
    share: int = 100
    flat: bool = False

    def data(self) -> dict[str, int | str]:
        return {"trick": self.key, "share": self.share, "flat": int(self.flat)}
