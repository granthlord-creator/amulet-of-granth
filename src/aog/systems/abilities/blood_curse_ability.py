"""
Classes or Structs:
    BloodCurseAbility: Binds an enemy to the others by a curse.

Purpose:
    This module starts everything a Blood Warlock does.
    A cursed enemy bleeds and shares its pain with the other cursed ones.
    Its death pays back some of the health that the Warlock spent.

Description:
    BloodCurseAbility aims at one visible enemy and lays the curse through CurseRules.
    Up to three enemies carry it, and cursing one again renews its turns.
    The most that a victim repays is worked out from the hero's health and stored in the curse.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.crafts.constants import (
    CURSE_BLEED,
    CURSE_LIMIT,
    CURSE_RANGE,
    CURSE_TURNS,
    REFUND_PCT,
)
from aog.systems.crafts.curse_rules import CurseRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class BloodCurseAbility(BaseTargetedAbility):
    key = "blood_curse"
    magic = True
    display_name = "Blood Curse"
    summary = "Up to 3 enemies share their pain."
    cooldown = 3
    hp_cost_pct = 5
    description = (
        "The enemy bleeds, and all cursed enemies share half of the damage you deal to one. When "
        "one dies, it pays back health you spent."
    )
    glyph = "CU"
    icon_color = (190, 40, 80)
    max_range = CURSE_RANGE

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        power = self._stats.ability_damage(player, CURSE_BLEED)
        return (
            FactText.lingering("Bleed", power, CURSE_TURNS),
            Fact("Limit", f"{CURSE_LIMIT} enemies"),
        )

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        """The nearest enemy that isn't cursed yet, else the nearest one."""
        seen = [m for m in world.monsters() if world.spotted(m)]
        near = [m for m in seen if m.position.distance_to(player.position) <= self.max_range]
        near.sort(
            key=lambda m: (
                CurseRules.is_cursed(m),
                m.position.distance_to(player.position),
                m.eid,
            )
        )
        return near[0].position.point if near else None

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        target = world.blocker_at(*tile)
        if target is None or target.is_player or not world.spotted(target):
            return TargetPreview(reason="Choose an enemy")
        if target.position.distance_to(player.position) > self.max_range:
            return TargetPreview(reason="Too far away")
        if not CurseRules.is_cursed(target) and len(CurseRules.cursed(world)) >= CURSE_LIMIT:
            return TargetPreview(reason="Three enemies are cursed already")
        other = self._neighbour(world, player, target)
        area = (tile,) if other is None else (tile, other.position.point)
        return TargetPreview(area=area, valid=True, color=self.icon_color)

    def _neighbour(self, world: World, player: Entity, target: Entity) -> Entity | None:
        """The enemy beside the target that a Shared Curse also takes, if there is room."""
        if not self._stats.modifiers.of(player).has(mk.SHARED_CURSE):
            return None
        taken = {m.eid for m in CurseRules.cursed(world)} | {target.eid}
        if len(taken) >= CURSE_LIMIT:
            return None
        beside = [
            m
            for m in world.monsters()
            if m.eid not in taken
            and m.position.distance_to(target.position) <= 1
            and world.spotted(m)
        ]
        return min(beside, key=lambda m: m.eid, default=None)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        target = world.blocker_at(*tile)
        assert target is not None
        power = self._stats.ability_damage(player, CURSE_BLEED)
        repays = max(1, self._stats.max_hp(player) * REFUND_PCT // 100)
        for cursed in filter(None, (target, self._neighbour(world, player, target))):
            CurseRules.lay(cursed, power, repays, events)
            cursed.awareness.notice(player.position.point)
        world.log(f"You curse the {target.name}'s blood.")
        return self._stats.move_time(player)
