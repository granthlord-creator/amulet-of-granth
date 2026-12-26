"""
Classes or Structs:
    ShieldBashAbility: Knocks one enemy back and takes its next turn.

Purpose:
    This module gives a Warrior behind a shield room to breathe.
    The enemy is hit, pushed back a tile and stunned for a turn.
    Bosses and very heavy enemies keep their ground, but still lose some time.

Description:
    ShieldBashAbility takes the button of Cleave while a shield is worn.
    The player aims it at an enemy in reach, and StunRules takes that enemy's turn away.
    AbilityTargeting finds out whether the tile behind the enemy is free.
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
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview

STUN_TURNS = 1


class ShieldBashAbility(BaseTargetedAbility):
    key = "shield_bash"
    display_name = "Shield Bash"
    summary = "Hit, push back and stun one enemy."
    cooldown = 5
    description = "Shield Bash: hit an enemy next to you, push it back and stun it"
    glyph = "SB"
    icon_color = (190, 200, 225)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if AbilityTargeting.adjacent(world, player) else "No enemy in reach"

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if self._foe_at(world, player, tile) is None:
            return TargetPreview(reason="Choose an enemy next to you")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    @staticmethod
    def _foe_at(world: World, player: Entity, tile: Point | None) -> Entity | None:
        foes = AbilityTargeting.adjacent(world, player)
        return next((m for m in foes if m.position.point == tile), None)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        target = self._foe_at(world, player, tile)
        assert target is not None
        self._combat.player_attack(world, player, target, events)
        if target.alive:
            self._push(world, player, target, events)
            StunRules.stun(self._stats, target, STUN_TURNS, events)
            world.log(f"You bash the {target.name} with your shield!")
        return self._stats.attack_time(player)

    @staticmethod
    def _push(world: World, player: Entity, target: Entity, events: list[BaseEvent]) -> None:
        if AbilityTargeting.is_heavy(world, target):
            return
        (px, py), (x, y) = player.position.point, target.position.point
        behind = (2 * x - px, 2 * y - py)
        if AbilityTargeting.is_free(world, behind):
            events.append(EntityMovedEvent(target.eid, x, y))
            target.position.move_to(*behind)
