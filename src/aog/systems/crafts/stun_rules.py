"""
Classes or Structs:
    StunRules: Makes a creature lose its next turns.

Purpose:
    This module takes turns away from an enemy that was bashed, thrown or turned to stone.
    It is one place for the rule, so every stun treats bosses and Champions the same way.
    It also stops whatever the enemy was preparing.

Description:
    StunRules is stateless and removes energy, which the TimeSystem spends on actions.
    ChampionRules halves the loss for bosses and Unshaken Champions.
    A StatusAppliedEvent lets the interface write STUNNED over the enemy.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.stats_system import StatsSystem


class StunRules:
    @staticmethod
    def stun(
        stats: StatsSystem,
        target: Entity,
        turns: int,
        events: list[BaseEvent],
        label: str = "stunned",
    ) -> None:
        if not target.alive or target.monster is None:
            return
        target.energy.energy -= ChampionRules.control(target, stats.move_time(target) * turns)
        target.monster.brain.interrupt()
        events.append(StatusAppliedEvent(target.eid, label, turns))
