"""
Classes or Structs:
    FearEffect: Scroll of Fear, which sends every visible enemy running.

Purpose:
    This module gives a cornered hero a few turns to breathe.
    Every enemy in sight runs away, no matter how strong it is.
    Bosses and Unshaken Champions pull themselves together in half the time.

Description:
    FearEffect implements BaseItemEffect with the shared fear condition.
    Enemies notice the hero first, because a creature that sleeps on would not run.
    The AfflictionSystem shortens the fright where that applies.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.constants import FEAR_SCROLL_TURNS
from aog.systems.item_effects.base_item_effect import BaseItemEffect


class FearEffect(BaseItemEffect):
    def __init__(self, afflictions: AfflictionSystem) -> None:
        self._afflictions = afflictions

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        seen = [m for m in world.monsters() if world.is_visible(*m.position.point)]
        for monster in seen:
            monster.awareness.notice(player.position.point)
            self._afflictions.apply_condition(monster, "fear", FEAR_SCROLL_TURNS, events)
        world.log(
            "Terror takes everything that sees you!" if seen else "A cold dread fills the room."
        )
