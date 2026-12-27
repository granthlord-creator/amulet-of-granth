"""
Classes or Structs:
    FalconAbility: Sends a falcon to blind one enemy.

Purpose:
    This module gives the Ranger an answer to archers, casters and fast enemies.
    The falcon is not a pet: it can't be attacked and deals no damage.
    A Keen Falcon also marks its target, and the next shot at it is a sure crit.

Description:
    FalconAbility needs only sight, no bow and no clear line.
    The blinded condition keeps the enemy from shooting, casting and finding the hero.
    An enemy that hasn't noticed the hero yet still doesn't know anything afterwards.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.content import modifier_keys as mk
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.ranged.constants import (
    BLIND_BOSS_TURNS,
    BLIND_TURNS,
    BLINDED,
    FALCON_MARK,
    FALCON_MARK_TURNS,
)
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class FalconAbility(BaseTargetedAbility):
    key = "falcon"
    display_name = "Falcon"
    summary = "Blind an enemy in sight."
    cooldown = 15
    description = "The enemy can't shoot, cast or find you, but still hits you from the next tile."
    glyph = "FA"
    icon_color = (190, 160, 120)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(BLIND_TURNS, BLIND_BOSS_TURNS),)

    def reach_text(self, player: Entity) -> str:
        return "in sight"

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if any(map(world.spotted, world.monsters())) else "No enemy in sight"

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        """The nearest enemy that can still see, else the nearest one."""
        seen = [
            (BLINDED in m.status.buffs, m.position.distance_to(player.position), m.eid, m)
            for m in world.monsters()
            if world.spotted(m)
        ]
        return min(seen, key=lambda entry: entry[:3])[3].position.point if seen else None

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        target = world.blocker_at(*tile)
        if target is None or target.is_player or not world.spotted(target):
            return TargetPreview(reason="Choose an enemy")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        target = world.blocker_at(*tile)
        assert target is not None and target.monster is not None
        turns = BLIND_BOSS_TURNS if BossRules.is_boss(target) else BLIND_TURNS
        target.status.buffs[BLINDED] = turns
        target.awareness.blind_goal = target.awareness.last_seen
        target.monster.brain.interrupt()
        events.append(StatusAppliedEvent(target.eid, BLINDED, turns))
        if self._stats.modifiers.of(player).has(mk.KEEN_FALCON):
            target.status.buffs[FALCON_MARK] = FALCON_MARK_TURNS
        world.log(f"Your falcon dives at the eyes of the {target.name}!")
        return self._stats.move_time(player)
