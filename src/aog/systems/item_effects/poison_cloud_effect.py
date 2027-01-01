"""
Classes or Structs:
    PoisonCloudEffect: Scroll of Poison, which poisons all enemies close to the reader.

Purpose:
    This module turns being surrounded into an advantage.
    Every visible enemy within two tiles is poisoned, and the hero is not.
    The poison grows with depth, so the scroll stays useful later on.

Description:
    PoisonCloudEffect implements BaseItemEffect with the shared venom affliction.
    The undead shrug off part of it, because PoisonRules reads their resistance every turn.
    Walls protect whoever stands behind them.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.constants import (
    POISON_SCROLL_DAMAGE,
    POISON_SCROLL_FLOORS,
    POISON_SCROLL_REACH,
    POISON_SCROLL_TURNS,
)
from aog.systems.item_effects.base_item_effect import BaseItemEffect


class PoisonCloudEffect(BaseItemEffect):
    def __init__(self, afflictions: AfflictionSystem) -> None:
        self._afflictions = afflictions

    @staticmethod
    def power(world: World) -> int:
        """Damage a turn; deeper floors make it stronger."""
        return POISON_SCROLL_DAMAGE + world.depth // POISON_SCROLL_FLOORS

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        power = self.power(world)
        caught = [
            m
            for m in world.monsters()
            if m.position.distance_to(player.position) <= POISON_SCROLL_REACH
            and world.is_visible(*m.position.point)
        ]
        for monster in caught:
            self._afflictions.apply_dot(monster, "venom", power, POISON_SCROLL_TURNS, events)
        world.log(
            "Green vapour seeps into everyone around you."
            if caught
            else "Green vapour rises around you and fades."
        )
