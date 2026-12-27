"""
Classes or Structs:
    VeinRipAbility: Tears blood out of one cursed enemy.

Purpose:
    This module helps the Blood Warlock against a single big enemy.
    It hits hard and pays back some debt at once, without waiting for a kill.
    The other cursed enemies share the pain as usual.

Description:
    VeinRipAbility accepts any cursed enemy in sight within its range.
    The damage is in power, like that of a spell, and ignores Defense.
    BloodDebt never pays back more than the hero owes.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.blood_debt import BloodDebt
from aog.systems.crafts.constants import CURSE_RANGE, VEIN_POWER, VEIN_REFUND_PCT
from aog.systems.crafts.curse_rules import CurseRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, HELP, Fact
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class VeinRipAbility(BaseTargetedAbility):
    key = "vein_rip"
    magic = True
    display_name = "Vein Rip"
    summary = "Hit a cursed enemy and win back blood."
    cooldown = 8
    description = "Hits a cursed enemy and pays back blood you owe."
    glyph = "VR"
    icon_color = (230, 50, 60)
    max_range = CURSE_RANGE

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        power = self._stats.ability_damage(player, VEIN_POWER)
        most = max(1, self._stats.max_hp(player) * VEIN_REFUND_PCT // 100)
        return (
            Fact("Damage", str(forecast.magic(world, player, power)), HARM),
            Fact("Paid back", f"up to {most} HP", HELP),
        )

    def _targets(self, world: World, player: Entity) -> list[Entity]:
        return [
            m
            for m in CurseRules.cursed(world)
            if world.spotted(m) and m.position.distance_to(player.position) <= self.max_range
        ]

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._targets(world, player) else "No cursed enemy in reach"

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        near = [
            (m.position.distance_to(player.position), m.eid, m.position.point)
            for m in self._targets(world, player)
        ]
        return min(near)[2] if near else None

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if world.blocker_at(*tile) not in self._targets(world, player):
            return TargetPreview(reason="Choose a cursed enemy")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        target = world.blocker_at(*tile)
        assert target is not None
        world.log(f"You tear at the veins of the {target.name}!")
        power = self._stats.ability_damage(player, VEIN_POWER)
        self._combat.spell_hit(world, player, target, power, events)
        max_hp = self._stats.max_hp(player)
        most = max(1, max_hp * VEIN_REFUND_PCT // 100)
        won = BloodDebt.refund(player, most, max_hp, events)
        if won:
            world.log(f"You win back {won} of your blood.")
        return self._stats.attack_time(player)
