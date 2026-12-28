"""
Classes or Structs:
    MissileStrike: Resolves a weapon that flies, such as an arrow, a bolt or a Kunai.

Purpose:
    This module decides how much a missile hurts when it finally arrives.
    Arrows and thrown knives share crits, backstabs, lifesteal, curses and the way they kill.
    Keeping it apart means that a new thrown weapon only has to bring its own power.

Description:
    MissileStrike uses the CombatSystem's trait boosts, like a swing of a sword.
    The caller gives the power, the share of armour ignored and the words for the log.
    It makes no noise, so a missile never wakes the other sleepers.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.systems.combat_system import CombatSystem
from aog.systems.death_system import DeathSystem
from aog.systems.defense_rules import DefenseRules
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.gear_traits.blow_traits import BlowTraits
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.stats_system import StatsSystem


class MissileStrike:
    def __init__(self, combat: CombatSystem, stats: StatsSystem, death: DeathSystem) -> None:
        self._combat = combat
        self._stats = stats
        self._death = death

    def hit(
        self,
        world: World,
        player: Entity,
        target: Entity,
        power: float,
        pierce: int,
        missile: str,
        events: list[BaseEvent],
        sure: bool = False,
    ) -> int:
        """Hurt the target and return the damage; the caller settles a death with finish."""
        stats, outgoing = self._stats.derive(player), self._combat.outgoing
        boost = outgoing.boost(world, player, target, stats, weapon=True)
        crit = outgoing.is_crit(world.rng, player, stats, target) or sure
        armour = self._stats.defense(target) * (100 - pierce) // 100
        damage = DefenseRules.hit(int(power * boost.factor), armour)
        if crit:
            damage = damage * boost.crit_mult(stats.crit_mult) // 100
        damage = max(1, round(damage * SetupTraits.show(stats.mods, crit)))
        damage = EchoRules.dealt(player, damage)
        damage = self._combat.guard.soften(world, player, target, damage, events)
        outgoing.spend(player, target)
        SetupTraits.landed(player, stats.mods)
        unseen = not target.awareness.aware
        target.health.hp -= damage
        target.awareness.notice(player.position.point)
        target.awareness.wary = target.awareness.wary or boost.backstab
        events.append(AttackHitEvent(player.eid, target.eid, damage, crit, 0))
        notes = "".join(f" {note}" for note in boost.notes)
        shot = f"{EchoRules.owner(player)} {missile} hits the {target.name} for {damage}"
        world.log(f"{shot}{' CRIT!' if crit else ''}{notes}.")
        self._combat.leech(player, stats, damage, events)
        self._combat.thirst(player, stats, crit, events)
        self._combat.curses.share(world, target, damage, events)
        BlowTraits.crush(self._stats, target, stats, crit, events)
        BlowTraits.vanish(player, target, stats, unseen)
        return damage

    def is_silent(self, player: Entity, target: Entity) -> bool:
        """Whether a hit now would be a backstab, which nobody around notices."""
        return self._combat.outgoing.is_backstab(player, target, self._stats.derive(player))

    def finish(
        self,
        world: World,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        silent: bool = False,
    ) -> None:
        if target.health.hp > 0 or not target.alive:
            return
        self._death.kill(world, target, events, silent)
        if not target.alive:
            self._combat.feed_rampage(player)
