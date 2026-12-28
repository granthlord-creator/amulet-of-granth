"""
Classes or Structs:
    WitnessSystem: Alerts busy monsters that see another monster die.

Purpose:
    This module stops monsters from chatting on beside a fresh corpse.
    Whoever works, argues, patrols or stands guard in sight of a kill comes for the player.
    Silent kills stay unseen, because they are what a Rogue lives on.

Description:
    WitnessSystem is a stateless helper that DeathSystem calls when a monster falls.
    Sleepers are left to NoiseSystem, and a hidden player gives nobody a place to run to.
    Monsters are visited in world order and no dice are rolled, so replays stay exact.
"""

from __future__ import annotations

from aog.content.constants import SLEEPING
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.systems.constants import WITNESS_RANGE
from aog.world.line_of_fire import LineOfFire


class WitnessSystem:
    @classmethod
    def alarm(cls, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        """Every busy monster that sees the victim fall attacks."""
        if "hidden" in world.player.status.buffs:
            return
        for monster in world.monsters():
            assert monster.monster is not None
            pastime = monster.monster.pastime
            if monster.awareness.aware or pastime.kind == SLEEPING or monster is victim:
                continue
            if not cls._sees(world, monster, victim):
                continue
            pastime.settle()
            monster.awareness.notice(world.player.position.point)
            events.append(MonsterNoticedEvent(monster.eid))
            if world.is_visible(*monster.position.point):
                world.log(f"The {monster.name} sees the {victim.name} fall!", heard=True)

    @staticmethod
    def _sees(world: World, monster: Entity, victim: Entity) -> bool:
        here, there = monster.position.point, victim.position.point
        if here in world.fog.tiles or there in world.fog.tiles:
            return False
        return LineOfFire.clear_shot(world.game_map, here, there, WITNESS_RANGE)
