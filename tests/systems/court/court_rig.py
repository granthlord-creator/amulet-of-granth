"""
Classes or Structs:
    CourtRig: A finished fight setup with the Queen, the hero and the rules.

Purpose:
    This module saves the tests of the last fight from repeating the same setup.
    It puts a sturdy hero into the real Hall of the Unburied Queen.
    Small helpers hurt the Queen and break her coffins.

Description:
    CourtRig is a small test helper dataclass around the GameKit.
    It drives the same systems as the game and never fakes a rule.
    Nothing in it is random beyond the seeded world.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.court.court_rules import CourtRules
from aog.timeline.timeline import Timeline


@dataclass(slots=True)
class CourtRig:
    kit: object
    timeline: Timeline

    @classmethod
    def create(cls, kit, seed: int = 3) -> CourtRig:
        timeline = kit.timeline(seed)
        kit.rules.floors.enter(timeline.world, kit.content.last_floor)
        rig = cls(kit, timeline)
        rig.heal()
        return rig

    @property
    def world(self) -> World:
        return self.timeline.world

    @property
    def queen(self) -> Entity:
        queen = CourtRules.queen(self.world)
        assert queen is not None
        return queen

    @property
    def court(self):
        return CourtRules.court(self.queen)

    def heal(self) -> None:
        self.world.player.health.base_max_hp = self.world.player.health.hp = 5000

    def army(self) -> list[Entity]:
        return [m for m in self.world.monsters() if m is not self.queen]

    def place_hero(self, point: Point) -> None:
        self.world.player.position.move_to(*point)
        self.kit.rules.fov.update(self.world)
        self.queen.awareness.notice(point)

    def settle(self) -> list[BaseEvent]:
        events: list[BaseEvent] = []
        self.kit.rules.court.settle(self.world, events)
        return events

    def hurt(self, amount: int) -> list[BaseEvent]:
        """One blow of the hero against the Queen, followed by her answer."""
        events: list[BaseEvent] = []
        self.kit.rules.combat.spell_hit(
            self.world, self.world.player, self.queen, amount, events
        )
        return events + self.settle()

    def slay(self, monster: Entity) -> None:
        self.kit.rules.combat.spell_hit(self.world, self.world.player, monster, 9999, [])

    def break_coffin(self) -> list[BaseEvent]:
        events: list[BaseEvent] = []
        tile = sorted(self.court.coffins)[0]
        for _ in range(self.court.coffins[tile]):
            assert self.kit.rules.court.strike(self.world, tile, events)
        return events
