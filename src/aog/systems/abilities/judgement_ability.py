"""
Classes or Structs:
    JudgementAbility: Drags an enemy to the hero on a chain of light.

Purpose:
    This module lets the Paladin bring archers and casters onto the blessed ground.
    The chain needs a free line, so a wall or another enemy protects whoever is behind it.
    Trolls, Ogres and bosses are too heavy to come all the way.

Description:
    JudgementAbility traces the line with LineOfFire and pulls the enemy back along it.
    CombatSystem resolves a weak weapon hit once the enemy has arrived.
    It costs as much time as a normal attack with the weapon in hand.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import (
    HEAVY_PULL,
    HOLY_COLOR,
    JUDGEMENT_POWER,
    JUDGEMENT_RANGE,
)
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.line_of_fire import LineOfFire


class JudgementAbility(BaseTargetedAbility):
    key = "judgement"
    display_name = "Judgement"
    summary = "Drag an enemy to you."
    cooldown = 10
    description = "Drags an enemy to you. Trolls, Ogres and bosses move only 2 tiles."
    glyph = "JU"
    icon_color = HOLY_COLOR
    max_range = JUDGEMENT_RANGE

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", forecast.blow(world, player, JUDGEMENT_POWER), HARM),)

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        foes = AbilityTargeting.visible_within(world, player, self.max_range)
        foes.sort(key=lambda m: (m.position.distance_to(player.position), m.eid))
        tiles = (foe.position.point for foe in foes)
        return next((tile for tile in tiles if self.preview(world, player, tile).valid), None)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if not world.game_map.in_bounds(*tile):
            return TargetPreview(reason="Choose an enemy")
        target = world.blocker_at(*tile)
        if target is None or target.is_player or not world.spotted(target):
            return TargetPreview(reason="Choose an enemy")
        distance = target.position.distance_to(player.position)
        if distance <= 1:
            return TargetPreview(reason="Already next to you")
        if distance > self.max_range:
            return TargetPreview(reason="Too far away")
        path = LineOfFire.trace(world.game_map, player.position.point, tile, self.max_range)
        steps = LineOfFire.until(path, tile)[:-1]
        if tile not in path or not all(AbilityTargeting.is_free(world, p) for p in steps):
            return TargetPreview(reason="Something is in the way")
        return TargetPreview(path=(*steps, tile), area=(tile,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        way = self.preview(world, player, tile).path[-2::-1]
        target = world.blocker_at(*tile)
        assert target is not None
        if AbilityTargeting.is_heavy(world, target):
            way = way[:HEAVY_PULL]
        events.append(EntityMovedEvent(target.eid, *tile))
        target.position.move_to(*way[-1])
        world.log(f"A chain of light drags the {target.name} to you!")
        self._combat.player_attack(world, player, target, events, multiplier=JUDGEMENT_POWER)
        return self._stats.attack_time(player)
