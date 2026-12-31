"""
Classes or Structs:
    HitGuard: Works out what is left of a hero's blow against a monster.

Purpose:
    This module gathers everything that protects a monster from a direct hit.
    Shields, wards, protective friends and shared pain all apply in one fixed order.
    Melee, arrows, spells and abilities therefore treat every monster the same way.

Description:
    HitGuard is a small service that CombatSystem owns and ranged hits borrow.
    Bonded Champions pass part of the blow on, so it needs the DeathSystem for their friends.
    It draws no random numbers, which keeps replays exact.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.champions.constants import AURA_PCT, AURA_RANGE, BOND_RANGE, WARDED_PCT
from aog.systems.constants import SPIRIT_WARD, SPIRIT_WARD_PCT
from aog.systems.court.court_rules import CourtRules
from aog.systems.death_system import DeathSystem
from aog.systems.faith.duel_rules import DuelRules
from aog.systems.shield_rules import ShieldRules


class HitGuard:
    def __init__(self, death: DeathSystem) -> None:
        self._death = death

    def soften(
        self,
        world: World,
        attacker: Entity,
        target: Entity,
        amount: int,
        events: list[BaseEvent],
        magic: bool = False,
    ) -> int:
        """The damage the target takes itself: at least one, unless a barrier stops it."""
        if DuelRules.watches(world, target):
            return 0
        if CourtRules.shielded(target):
            events.append(StatusAppliedEvent(target.eid, "shielded", 0))
            return 0
        amount = ShieldRules.soften(world, attacker, target, amount, events)
        if magic and ChampionRules.has(target, "warded"):
            amount = max(1, amount * (100 - WARDED_PCT) // 100)
        if self._sheltered(world, target):
            amount = max(1, amount * (100 - AURA_PCT) // 100)
            events.append(StatusAppliedEvent(target.eid, "sheltered", 0))
        if SPIRIT_WARD in target.status.buffs:
            amount = max(1, amount * (100 - SPIRIT_WARD_PCT) // 100)
        if ChampionRules.has(target, "bonded"):
            amount = self._share(world, attacker, target, amount, events)
        return min(amount, target.health.hp - target.health.gate) if target.health.gate else amount

    @staticmethod
    def _sheltered(world: World, target: Entity) -> bool:
        return any(
            m is not target
            and ChampionRules.has(m, "shielding")
            and m.position.distance_to(target.position) <= AURA_RANGE
            for m in world.monsters()
        )

    def _share(
        self,
        world: World,
        attacker: Entity,
        target: Entity,
        amount: int,
        events: list[BaseEvent],
    ) -> int:
        friends = [
            m
            for m in world.monsters()
            if m is not target and m.position.distance_to(target.position) <= BOND_RANGE
        ]
        passed = amount // 2
        if not friends or not passed:
            return amount
        friends.sort(key=lambda m: (m.position.distance_to(target.position), m.eid))
        each, extra = divmod(passed, len(friends))
        for index, friend in enumerate(friends):
            part = each + (index < extra)
            if not part:
                break
            friend.health.hp -= part
            friend.awareness.notice(attacker.position.point)
            events.append(DamageTickedEvent(friend.eid, part, "bonded"))
            if friend.health.hp <= 0:
                self._death.kill(world, friend, events)
        return amount - passed
