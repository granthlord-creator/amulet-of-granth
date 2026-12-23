"""
Classes or Structs:
    ThreatForecast: Frozen list of tiles a hostile missile reaches next turn and later.

Purpose:
    This module tells the player exactly where an arrow or spell in the air is going.
    Tiles it crosses during the next turn are told apart from tiles it needs longer for.
    Without it, stepping aside in time would be guesswork.

Description:
    The of method is a pure query over a Projectile, its speed and the player's move time.
    Exploding spells add their blast square to the turn in which the missile lands.
    The threat renderer and the auto-walk both read it, and nothing here changes the world.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.constants import TICK
from aog.core.types import Point
from aog.ecs.echo_state import ECHO_EID
from aog.ecs.projectile import Projectile
from aog.ecs.world import World


@dataclass(frozen=True, slots=True)
class ThreatForecast:
    soon: tuple[Point, ...] = ()
    later: tuple[Point, ...] = ()

    @classmethod
    def of(cls, world: World, projectile: Projectile, turn_time: int) -> ThreatForecast:
        """Tiles crossed within turn_time, then the rest of the path."""
        ahead = projectile.path[projectile.index + 1 :]
        steps = max(0, (projectile.budget + turn_time * projectile.speed) // TICK)
        soon, later = ahead[:steps], ahead[steps:]
        blast = cls._blast(world, projectile)
        return cls(soon, later + blast) if later else cls(soon + blast, ())

    @staticmethod
    def hostile(world: World) -> list[Projectile]:
        friendly = (world.hero.eid, ECHO_EID)
        return [p for p in world.projectiles if p.owner_eid not in friendly]

    @staticmethod
    def _blast(world: World, projectile: Projectile) -> tuple[Point, ...]:
        spell = world.content.spells.get(str(projectile.data.get("spell", "")))
        if spell is None or not spell.burst or not projectile.path:
            return ()
        x, y = projectile.path[-1]
        reach = range(-spell.burst, spell.burst + 1)
        return tuple((x + dx, y + dy) for dx in reach for dy in reach)
