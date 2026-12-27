"""
Classes or Structs:
    MaceHabit: Breaks the Defense of an enemy a little more with each hit.

Purpose:
    This module makes a mace the weapon against heavy armour.
    Every hit breaks a share of the Defense up to a limit, for everybody who hits that enemy.
    The enemy finds its guard again after two turns without another hit.

Description:
    MaceHabit is stateless and stores the broken share in the stamps of the enemy.
    A buff on the enemy counts the turns, and StatsSystem reads the share while it lasts.
    The time of the hero's own swing comes on top, so a slow mace keeps what it broke.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.habits.constants import BATTER_MEMORY, BATTERED, BROKEN_STAMP
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.modifiers import Modifiers

TOLLED = "tolled"


class MaceHabit:
    @staticmethod
    def batter(
        rules: StatsSystem,
        world: World,
        player: Entity,
        target: Entity,
        mods: Modifiers,
        events: list[BaseEvent],
    ) -> None:
        if not mods.has(mk.BATTER) or not target.alive:
            return
        status = target.status
        old = status.stamps.get(BROKEN_STAMP, 0) if BATTERED in status.buffs else 0
        limit = mods.get(mk.BATTER_CAP)
        broken = max(old, min(limit, old + mods.get(mk.BATTER)))
        status.stamps[BROKEN_STAMP] = broken
        status.buffs[BATTERED] = BATTER_MEMORY - (-rules.attack_time(player) // TICK)
        events.append(StatusAppliedEvent(target.eid, BATTERED, broken))
        if broken >= limit and mods.has(mk.TOLLING) and TOLLED not in status.spent:
            status.spent.add(TOLLED)
            StunRules.stun(rules, target, 1, events)
            world.log(f"The {target.name}'s armour rings like a bell!")
