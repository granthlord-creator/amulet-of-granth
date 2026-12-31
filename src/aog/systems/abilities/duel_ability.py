"""
Classes or Structs:
    DuelAbility: Makes everyone but one enemy stand back for a few turns.

Purpose:
    This module lets a follower of Hroth pick one enemy out of a crowd.
    Nobody else attacks meanwhile, and nobody else can be hit.
    A boss never stands aside, so it has to be the opponent itself.

Description:
    DuelAbility is a targeted ability Strategy that starts the duel through DuelRules.
    The MonsterBrain and the HitGuard keep the others out of it.
    The duel ends early when the opponent dies.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith.constants import DUEL, DUEL_RANGE, DUEL_TURNS
from aog.systems.faith.duel_rules import DuelRules
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class DuelAbility(BaseTargetedAbility):
    key = DUEL
    display_name = "Duel"
    summary = "Fight one enemy while the others watch."
    cooldown = 25
    description = "Only you and one enemy fight. The others watch, and you can't hit them."
    glyph = "DU"
    icon_color = (255, 150, 70)
    max_range = DUEL_RANGE

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(DUEL_TURNS),)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        near = AbilityTargeting.visible_within(world, player, self.max_range)
        target = next((m for m in near if m.position.point == tile), None)
        if target is None:
            return TargetPreview(reason="Choose an enemy you can see")
        if any(BossRules.is_boss(m) and m is not target for m in near):
            return TargetPreview(reason="A boss never stands aside")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        opponent = world.blocker_at(*tile)
        assert opponent is not None
        DuelRules.begin(world, opponent)
        opponent.awareness.notice(player.position.point)
        world.log(f"You challenge the {opponent.name}! The others step back to watch.")
        events.append(StatusAppliedEvent(opponent.eid, DUEL, DUEL_TURNS))
        return self._stats.move_time(player)
