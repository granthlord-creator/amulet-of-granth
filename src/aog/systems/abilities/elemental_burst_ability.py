"""
Classes or Structs:
    ElementalBurstAbility: Hits everyone next to the hero with the next element.

Purpose:
    This module gives a frail caster a way out when enemies come close.
    The burst marks a whole group or makes a marked group react at once.
    Each element adds its own effect, such as a burn or a push.

Description:
    Every victim is hit once, even when it stands next to both the hero and the crystal.
    BurstEffects adds what the element does after the damage.
    The hero switches elements under the same rule as after a bolt.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.element_burst_event import ElementBurstEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.elements.burst_effects import BurstEffects
from aog.systems.elements.conduit import Conduit
from aog.systems.elements.constants import (
    BURST,
    BURST_POWER,
    EARTH,
    FIRE,
    FROST,
    LIGHTNING,
    WIND,
)
from aog.systems.elements.element_choice import ElementChoice
from aog.systems.elements.element_strike import ElementStrike
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact

EFFECTS = {
    FIRE: "burns for 3 turns",
    FROST: "slows for 3 turns",
    LIGHTNING: "costs them half a turn",
    EARTH: "roots for 2 turns",
    WIND: "pushes 2 tiles away",
}


class ElementalBurstAbility(BaseAbility):
    key = BURST
    magic = True
    display_name = "Elemental Burst"
    summary = "Hit everyone next to you."
    cooldown = 6
    description = "Hits every enemy next to you with your next element."
    glyph = "EX"
    icon_color = (200, 160, 220)

    def __init__(self, strike: ElementStrike, effects: BurstEffects) -> None:
        self._strike = strike
        self._effects = effects

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        element = self.element(player)
        return (
            Fact("Damage", str(forecast.magic(world, player, self.power(player))), HARM),
            Fact("Next element", f"{element}, {EFFECTS[element]}"),
        )

    def reach_text(self, player: Entity) -> str:
        return "1 tile"

    def power(self, player: Entity) -> int:
        return self._strike.stats.ability_damage(player, BURST_POWER)

    def element(self, player: Entity) -> str:
        return ElementChoice.next(player)

    @staticmethod
    def _centers(world: World, player: Entity) -> tuple[Point, ...]:
        crystal = Conduit.tile(world, player)
        here = player.position.point
        return (here,) if crystal in (None, here) else (here, crystal)

    @classmethod
    def _victims(cls, world: World, player: Entity) -> list[tuple[Entity, Point]]:
        """Every enemy in reach with the centre that hits it."""
        centers, found = cls._centers(world, player), []
        for monster in world.monsters():
            x, y = monster.position.point
            near = (c for c in centers if max(abs(x - c[0]), abs(y - c[1])) <= 1)
            center = next(near, None)
            if center is not None and world.spotted(monster):
                found.append((monster, center))
        return found

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._victims(world, player) else "No enemy next to you"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        element, damage = self.element(player), self.power(player)
        for center in self._centers(world, player):
            events.append(ElementBurstEvent(player.eid, element, center))
        touches = []
        for victim, center in self._victims(world, player):
            touches.append(
                self._strike.hit(
                    world, player, victim, element, damage, self.display_name, events
                )
            )
            self._effects.apply(world, player, victim, element, center, events)
        self._strike.settle(player, touches)
        return self._strike.stats.move_time(player)
