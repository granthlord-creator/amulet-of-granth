"""
Classes or Structs:
    LungeAbility: Crosses a few tiles in a straight line and strikes.

Purpose:
    This module lets the Warrior reach an enemy that stands a few steps away.
    The steps and the blow together take no longer than one attack.
    The way has to be free, so a wall or another enemy stops the charge.

Description:
    LungeAbility traces the line with LineOfFire and stops on the tile before the enemy.
    CombatSystem resolves the blow like any other melee hit.
    A rooted Warrior can't lunge, just as it can't walk.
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
from aog.systems.crafts.constants import LUNGE_POWER, LUNGE_STEPS
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.line_of_fire import LineOfFire


class LungeAbility(BaseTargetedAbility):
    key = "lunge"
    display_name = "Lunge"
    summary = "Cross up to 3 tiles and strike."
    cooldown = 8
    description = "Cross a straight line and strike."
    glyph = "LU"
    icon_color = (220, 200, 160)
    max_range = LUNGE_STEPS + 1

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", forecast.blow(world, player, LUNGE_POWER), HARM),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        if "rooted" in player.status.buffs:
            return "You can't move"
        return super().unavailable(world, player)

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
        start = player.position.point
        if target.position.distance_to(player.position) > self.max_range:
            return TargetPreview(reason="Too far to lunge")
        path = LineOfFire.trace(world.game_map, start, tile, self.max_range)
        steps = LineOfFire.until(path, tile)[:-1]
        if tile not in path or not all(AbilityTargeting.is_free(world, p) for p in steps):
            return TargetPreview(reason="Something is in the way")
        return TargetPreview(path=(*steps, tile), area=(tile,), valid=True)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        steps = self.preview(world, player, tile).path[:-1]
        target = world.blocker_at(*tile)
        assert target is not None
        if steps:
            events.append(EntityMovedEvent(player.eid, *player.position.point))
            player.position.move_to(*steps[-1])
        world.log(f"You lunge at the {target.name}!")
        self._combat.player_attack(world, player, target, events, multiplier=LUNGE_POWER)
        return self._stats.attack_time(player)
