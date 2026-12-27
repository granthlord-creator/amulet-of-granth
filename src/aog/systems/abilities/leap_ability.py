"""
Classes or Structs:
    LeapAbility: Jumps over enemies and hurts everyone at the landing.

Purpose:
    This module lets the Berserker reach the archers behind the front line.
    The jump goes over enemies but not through walls, and it needs a free tile to land on.
    It also works without a target, because getting out of a corner is worth a jump.

Description:
    LeapAbility is a BaseGroundAbility whose area is everything next to the landing tile.
    CombatSystem resolves one ordinary attack for each enemy there.
    The quick key lands where the most enemies are in reach, and as near as possible.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import LEAP_POWER, LEAP_RANGE
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.blast_area import BlastArea


class LeapAbility(BaseGroundAbility):
    key = "leap"
    display_name = "Leap"
    summary = "Jump over enemies and hurt all around you."
    cooldown = 10
    description = "Jump, even over enemies, and hit everyone next to where you land."
    glyph = "LE"
    icon_color = (235, 140, 70)
    max_range = LEAP_RANGE

    def __init__(self, combat: CombatSystem, stats: StatsSystem, fov: FovSystem) -> None:
        self._combat = combat
        self._stats = stats
        self._fov = fov

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", forecast.blow(world, player, LEAP_POWER), HARM),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return "You can't move" if "rooted" in player.status.buffs else None

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        look = super().preview(world, player, tile)
        if not look.valid:
            return look
        if not AbilityTargeting.is_free(world, tile):
            return TargetPreview(reason="You need a free tile to land on")
        if tile not in look.path:
            return TargetPreview(reason="A wall is in the way")
        return look

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        foes = AbilityTargeting.visible_within(world, player, self.max_range + 1)
        best: tuple[int, int, Point] | None = None
        for tile in BlastArea.square(world.game_map, player.position.point, self.max_range):
            near = sum(1 for foe in foes if self._reaches(tile, foe))
            if not near or not self.preview(world, player, tile).valid:
                continue
            x, y = player.position.point
            rank = (-near, max(abs(tile[0] - x), abs(tile[1] - y)), tile)
            best = rank if best is None else min(best, rank)
        return None if best is None else best[2]

    @staticmethod
    def _reaches(tile: Point, foe: Entity) -> bool:
        x, y = foe.position.point
        return max(abs(tile[0] - x), abs(tile[1] - y)) == 1

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        events.append(EntityMovedEvent(player.eid, *player.position.point))
        player.position.move_to(*tile)
        self._fov.update(world)
        world.log("You leap into the fight!")
        for monster in [m for m in world.monsters() if self._reaches(tile, m)]:
            if monster.alive:
                self._combat.player_attack(
                    world, player, monster, events, multiplier=LEAP_POWER
                )
        return self._stats.attack_time(player)
