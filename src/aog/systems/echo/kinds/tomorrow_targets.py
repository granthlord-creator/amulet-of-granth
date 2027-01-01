"""
Classes or Structs:
    TomorrowTargets: Chooses whom the arrows of a Ranger's Echo will hit.

Purpose:
    This module decides which enemies the Echo knows about and in which order it shoots.
    It knows everyone in sight now and everyone the Ranger saw in the erased turns.
    The enemy marked by the falcon always comes first.

Description:
    TomorrowTargets is stateless and reads the recorded turns in EchoState.
    Enemies whom no arrow could reach, such as behind a closed wall, are left out.
    Ties are broken by the enemy's number, so a replay always picks the same ones.
"""

from __future__ import annotations

from aog.ecs.echo_state import EchoState
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.ranged.constants import FALCON_MARK
from aog.systems.ranged.seeking_flight import SeekingFlight


class TomorrowTargets:
    @staticmethod
    def seen(world: World, echo: EchoState) -> list[Entity]:
        """Everyone an arrow can find, in the order the Echo shoots them."""
        known = {eid for turn in echo.turns for eid in turn.seen}
        here = echo.body.position
        foes = [
            m
            for m in world.monsters()
            if (m.eid in known or world.spotted(m))
            and not world.lurking(m)
            and SeekingFlight.path(world, here.point, m.position.point)
        ]
        return sorted(
            foes,
            key=lambda m: (
                FALCON_MARK not in m.status.buffs,
                m.position.distance_to(here),
                m.eid,
            ),
        )

    @staticmethod
    def toughest(foes: list[Entity]) -> list[Entity]:
        """The falcon's target first, and then whoever has the most health."""
        return sorted(
            foes, key=lambda m: (FALCON_MARK not in m.status.buffs, -m.health.hp, m.eid)
        )
