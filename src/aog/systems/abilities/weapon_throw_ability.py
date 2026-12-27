"""
Classes or Structs:
    WeaponThrowAbility: Hurls the weapon in hand and draws the other set.

Purpose:
    This module gives the Warrior an answer to an enemy that keeps its distance.
    The weapon hits harder than a swing, and the other set is in hand at once.
    The weapon lies on the floor afterwards, until the Warrior walks over it.

Description:
    WeaponThrowAbility traces its line with LineOfFire, and the first enemy on it is hit.
    CombatSystem resolves the hit with the hurled weapon, before the sets change.
    ThrownWeapons then drops the weapon and remembers where it lies.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import THROW_POWER, THROW_RANGE
from aog.systems.crafts.thrown_weapons import ThrownWeapons
from aog.systems.crafts.weapon_sets import WeaponSets
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.line_of_fire import LineOfFire


class WeaponThrowAbility(BaseTargetedAbility):
    key = "weapon_throw"
    display_name = "Weapon Throw"
    summary = "Hurl your weapon and draw the other set."
    cooldown = 8
    description = "Hurls your weapon and draws your other set. Walk over the weapon to get it back."
    glyph = "WT"
    icon_color = (210, 170, 120)
    max_range = THROW_RANGE

    def __init__(
        self, combat: CombatSystem, stats: StatsSystem, sets: WeaponSets, thrown: ThrownWeapons
    ) -> None:
        self._combat = combat
        self._stats = stats
        self._sets = sets
        self._thrown = thrown

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", forecast.blow(world, player, THROW_POWER), HARM),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        assert player.equipment is not None
        if self._thrown.hand(player.equipment.slots) is None:
            return "You need a melee weapon in hand"
        if not self._sets.spare_weapon(player):
            return "Your second set has no weapon"
        return super().unavailable(world, player)

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        foes = AbilityTargeting.visible_within(world, player, self.max_range)
        foes.sort(key=lambda m: (m.position.distance_to(player.position), m.eid))
        tiles = (foe.position.point for foe in foes)
        return next((tile for tile in tiles if self.preview(world, player, tile).valid), None)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        start = player.position.point
        if tile == start or not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return TargetPreview(reason="You can't throw there")
        path = LineOfFire.trace(world.game_map, start, tile, self.max_range)
        if tile not in path:
            far = max(abs(tile[0] - start[0]), abs(tile[1] - start[1])) > self.max_range
            return TargetPreview(reason="Too far to throw" if far else "No clear throw")
        aimed = world.blocker_at(*tile)
        if aimed is None or not world.spotted(aimed):
            return TargetPreview(reason="Choose an enemy")
        path = LineOfFire.until(path, tile)
        hit = next(i for i, point in enumerate(path) if world.blocker_at(*point) is not None)
        return TargetPreview(path=path[: hit + 1], area=(path[hit],), valid=True)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        landing = self.preview(world, player, tile).path[-1]
        target = world.blocker_at(*landing)
        assert target is not None
        cost = self._stats.attack_time(player)
        world.log("You hurl your weapon!")
        self._combat.player_attack(world, player, target, events, multiplier=THROW_POWER)
        self._thrown.draw_other(world, player, landing)
        return cost
