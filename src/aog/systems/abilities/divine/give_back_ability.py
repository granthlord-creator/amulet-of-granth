"""
Classes or Structs:
    GiveBackAbility: Tamsin's first gift, which hands undone pain to an enemy.

Purpose:
    This module makes the damage of rewound turns happen after all, to somebody else.
    A rewind that undid a lot of harm becomes a weapon.
    It gives the hero a reason to rewind before it is too late.

Description:
    GiveBackAbility spends the damage that Yesterdays kept in the FaithComponent.
    The harm is raw, so neither Defense nor bonuses change it.
    Each rewind can only be given back once.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class GiveBackAbility(BaseTargetedAbility):
    key = c.GIVE_IT_BACK
    display_name = "Give It Back"
    summary = "Undone damage hits an enemy."
    cooldown = 20
    description = "The damage that you took in your last rewound turns hits one enemy instead."
    glyph = "GB"
    icon_color = (190, 160, 225)
    max_range = c.GIVE_BACK_RANGE

    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def _kept(self, player: Entity) -> int:
        return player.faith.kept if player.faith is not None else 0

    def charges(self, player: Entity) -> int | None:
        return self._kept(player) or None

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", str(self._kept(player)), HARM),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        if not self._kept(player):
            return "No undone damage to give"
        return super().unavailable(world, player)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        near = AbilityTargeting.visible_within(world, player, self.max_range)
        if not any(m.position.point == tile for m in near):
            return TargetPreview(reason="Choose an enemy you can see")
        area = tuple(m.position.point for m in near) if self._everyone(player) else (tile,)
        return TargetPreview(area=area, valid=True, color=self.icon_color)

    def _everyone(self, player: Entity) -> bool:
        return self._stats.modifiers.of(player).has(mk.OLD_LOCKET)

    def _share(self, world: World, player: Entity, pain: int, events: list[BaseEvent]) -> int:
        """An Old Locket gives half of it to every enemy in sight."""
        half = max(1, pain // 2)
        for target in AbilityTargeting.visible_within(world, player, self.max_range):
            events.append(StatusAppliedEvent(target.eid, c.GIVE_IT_BACK, half))
            self._afflictions.harm(world, player, target, half, events, self.display_name)
        world.log(f"The locket opens. Everyone takes {half} that never happened.")
        return self._stats.move_time(player)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None and player.faith is not None
        target = world.blocker_at(*tile)
        assert target is not None
        pain, player.faith.kept = player.faith.kept, 0
        if self._everyone(player):
            return self._share(world, player, pain, events)
        events.append(StatusAppliedEvent(target.eid, c.GIVE_IT_BACK, pain))
        world.log(f"You dropped this, love. The {target.name} takes {pain} that never happened.")
        self._afflictions.harm(world, player, target, pain, events, self.display_name)
        return self._stats.move_time(player)
