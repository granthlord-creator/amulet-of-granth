"""
Classes or Structs:
    BaseShotAbility: The common part of abilities that shoot the hero's own bow.

Purpose:
    This module makes a special shot work exactly like a normal one, apart from its trick.
    It needs a bow or crossbow and one fitting missile, and it uses up that missile.
    Range, walls and the distance bonus are the same as for a plain shot.

Description:
    Subclasses name their TrickShot, and ShotTricks does the rest when the missile hits.
    The quick choice is the nearest enemy that can really be hit.
    RangedSystem also decides how long the shot takes.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.ranged.trick_shot import TrickShot
from aog.systems.targeting.target_preview import TargetPreview


class BaseShotAbility(BaseTargetedAbility):
    trick: TrickShot

    def __init__(self, ranged: RangedSystem) -> None:
        self._ranged = ranged

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return self._damage(world, player, forecast)

    def _damage(
        self,
        world: World,
        player: Entity,
        forecast: DamageForecast,
        label: str = "Damage",
        share: int = 100,
    ) -> tuple[Fact, ...]:
        """The damage of the shot, or nothing without a bow that is ready to shoot."""
        loadout = self._ranged.loadout(player)
        if not loadout.ready:
            return ()
        power = self._ranged.shot_power(player, loadout)
        damage = forecast.missile(world, player, power, self.trick.share * share / 10000)
        return (Fact(label, damage, HARM),)

    def reach_text(self, player: Entity) -> str:
        reach = self._ranged.reach(player)
        return FactText.tiles(reach) if reach else ""

    def _targets(self, world: World, player: Entity) -> list[Entity]:
        """Every enemy that a shot can reach now, the nearest one first."""
        seen = [
            m
            for m in world.monsters()
            if world.spotted(m) and self.preview(world, player, m.position.point).valid
        ]
        return sorted(seen, key=lambda m: (m.position.distance_to(player.position), m.eid))

    def unavailable(self, world: World, player: Entity) -> str | None:
        problem = self._ranged.unavailable(world, player)
        if problem is not None:
            return problem
        return None if self._targets(world, player) else "No enemy to shoot at"

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        targets = self._targets(world, player)
        return targets[0].position.point if targets else None

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        return self._ranged.preview(world, player, self.key, tile)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        cost = self._ranged.fire(world, player, tile, events, self.trick)
        assert cost is not None
        return cost
