"""
Classes or Structs:
    PastimeSystem: Moves patrols along and lets arguing monsters talk.

Purpose:
    This module keeps unaware monsters busy, so floors feel lived in.
    Patrols walk slowly between two places, which rewards a player who waits in the dark.
    Arguments can be overheard line by line while the player sneaks closer.

Description:
    TimeSystem calls walk when an unaware monster can afford a step, and tick once per turn.
    Routes were found when the floor was built, so a patrol step never searches for a path.
    Nothing here rolls dice, and all progress lives in the PastimeComponent for exact rewinds.
"""

from __future__ import annotations

from aog.content.constants import ARGUING, PATROLLING, SLEEPING
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.monster_spoke_event import MonsterSpokeEvent
from aog.systems.constants import PATROL_PATIENCE, PATROL_REST, TURNS_PER_LINE

HELD: frozenset[str] = frozenset({"frozen", "rooted"})


class PastimeSystem:
    @staticmethod
    def walk(world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """Spend one patrol action; False when the monster is not on patrol or cannot move."""
        assert monster.monster is not None
        pastime, position = monster.monster.pastime, monster.position
        if pastime.kind != PATROLLING or HELD & monster.status.buffs.keys():
            return False
        if pastime.route[pastime.step] != position.point:
            pastime.settle()
            return False
        if pastime.quiet > 0:
            pastime.quiet -= 1
            return True
        ahead = pastime.step + pastime.heading
        if not 0 <= ahead < len(pastime.route):
            pastime.heading, pastime.quiet = -pastime.heading, PATROL_REST
            return True
        if world.blocker_at(*pastime.route[ahead]) is not None:
            pastime.waits += 1
            if pastime.waits >= PATROL_PATIENCE:
                pastime.heading, pastime.waits = -pastime.heading, 0
            return True
        pastime.waits, pastime.step = 0, ahead
        events.append(EntityMovedEvent(monster.eid, *position.point))
        position.move_to(*pastime.route[ahead])
        return True

    def tick(self, world: World, events: list[BaseEvent]) -> None:
        """Wake sleepers that are hurting and carry every argument on."""
        if world.debug is not None and world.debug.frozen_ai:
            return
        for monster in world.monsters():
            assert monster.monster is not None
            pastime, status = monster.monster.pastime, monster.status
            if monster.awareness.aware:
                continue
            if pastime.kind == SLEEPING and (status.dots or status.poison or status.bleed):
                pastime.settle()
            elif pastime.kind == ARGUING:
                self._argue(world, monster, events)

    def _argue(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        assert monster.monster is not None
        pastime = monster.monster.pastime
        partner = world.actor(pastime.partner)
        if partner is None or not self._still_there(monster, partner):
            pastime.settle()
            return
        lines = world.content.arguments[pastime.script].lines
        if monster.eid > partner.eid or pastime.line >= len(lines):
            return
        if not (world.spotted(monster) or world.spotted(partner)):
            return
        if pastime.quiet > 0:
            pastime.quiet -= 1
            return
        speaker = (monster, partner)[pastime.line % 2]
        text = lines[pastime.line]
        pastime.line, pastime.quiet = pastime.line + 1, TURNS_PER_LINE - 1
        events.append(MonsterSpokeEvent(speaker.eid, text))
        world.log(f'{speaker.name}: "{text}"')

    @staticmethod
    def _still_there(monster: Entity, partner: Entity) -> bool:
        return (
            partner.alive
            and partner.monster is not None
            and partner.monster.pastime.kind == ARGUING
            and not partner.awareness.aware
            and monster.position.distance_to(partner.position) <= 1
        )
