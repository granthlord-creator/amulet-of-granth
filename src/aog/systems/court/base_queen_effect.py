"""
Classes or Structs:
    BaseQueenEffect: Shared landing of the Queen's marked attacks.

Purpose:
    This module holds what all marked attacks of the Queen have in common.
    Each of them waits on the floor and then hits whoever still stands there.
    Only the damage and what follows it differ.

Description:
    BaseQueenEffect is a Template Method on top of BaseZoneEffect.
    Subclasses fill in the power, the aftermath and whether she has to finish it herself.
    A frozen Queen drops the attacks that she performs with her own body.
"""

from __future__ import annotations

from abc import abstractmethod
from typing import ClassVar

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.queen_acted_event import QueenActedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.crafts.shield_of_faith import ShieldOfFaith
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.noise_system import NoiseSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.wound_rules import PHYSICAL
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class BaseQueenEffect(BaseZoneEffect):
    by_hand: ClassVar[bool] = True
    magic: ClassVar[bool] = False
    title: ClassVar[str] = ""

    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The attack has not landed yet."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        queen = world.actor(zone.owner_eid)
        if queen is None or not queen.alive:
            return
        if self.by_hand and "frozen" in queen.status.buffs:
            return
        events.append(QueenActedEvent(queen.eid, zone.effect_key, zone.tiles))
        NoiseSystem.ring(world, queen.position.point, events)
        for victim in world.party():
            if not zone.covers(victim.position.point):
                continue
            if self.magic and ShieldOfFaith.holds_back(
                world, queen.position.point, queen, victim, self.title, events
            ):
                continue
            power = self._power(queen, zone, victim)
            kind = "magic" if self.magic else PHYSICAL
            dealt = self._afflictions.harm(
                world, queen, victim, power, events, self.title, kind
            )
            whom = EchoRules.victim(victim)
            world.log(f"{queen.name}'s {self.title} hits {whom} for {dealt}.", heard=True)
            self._after(victim, events)

    @abstractmethod
    def _power(self, queen: Entity, zone: GroundZone, victim: Entity) -> int:
        """The damage this victim takes."""

    def _after(self, victim: Entity, events: list[BaseEvent]) -> None:
        """What the attack leaves behind on a victim."""
