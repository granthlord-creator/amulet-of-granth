"""
Classes or Structs:
    RangedHitResolver: Resolves one arrow or bolt striking a creature.

Purpose:
    This module decides how much a missile hurts when it finally arrives.
    Shots can crit, heal through lifesteal, earn experience and kill like any melee blow.
    Crossbow bolts and bodkin points ignore part of the target's armour.

Description:
    RangedHitResolver reads DerivedStats and the CombatSystem's outgoing trait boosts, like a swing.
    The projectile carries the shot's power and armour pierce, frozen at the moment it was loosed.
    Kills go through the DeathSystem, and AmmoEffects adds bleeding, burning or freezing.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.systems.combat_system import CombatSystem
from aog.systems.death_system import DeathSystem
from aog.systems.defense_rules import DefenseRules
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.ranged.ammo_effects import AmmoEffects
from aog.systems.stats_system import StatsSystem


class RangedHitResolver:
    def __init__(
        self,
        content: ContentRegistry,
        combat: CombatSystem,
        stats: StatsSystem,
        death: DeathSystem,
        effects: AmmoEffects,
    ) -> None:
        self._content = content
        self._combat = combat
        self._stats = stats
        self._death = death
        self._effects = effects

    def strike(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> int:
        """Hurt the target with the projectile's shot and return the damage dealt."""
        player = world.actor(projectile.owner_eid) or world.player
        if not world.hero.alive or not target.alive:
            return 0
        rng, stats = world.rng, self._stats.derive(player)
        ammo = self._content.item(str(projectile.data.get("ammo", "arrows")))
        boost = self._combat.outgoing.boost(player, target, stats, stats.max_hp, weapon=True)
        crit = rng.random() * 100 < stats.crit
        raw = (projectile.power + rng.randint(0, 2)) * boost.factor
        pierce = min(100, max(0, int(projectile.data.get("ap", 0))))
        armour = self._stats.defense(target) * (100 - pierce) // 100
        damage = DefenseRules.hit(int(raw), armour)
        if crit:
            damage = damage * boost.crit_mult(stats.crit_mult) // 100
        damage = EchoRules.dealt(player, damage)
        damage = self._combat.guard.soften(world, player, target, damage, events)
        player.status.buffs.pop("ambush", None)
        player.status.buffs.pop("hidden", None)
        target.health.hp -= damage
        target.awareness.notice(player.position.point)
        events.append(AttackHitEvent(player.eid, target.eid, damage, crit, 0))
        notes = "".join(f" {note}" for note in boost.notes)
        missile = "bolt" if ammo.launcher == "crossbow" else "arrow"
        shot = f"{EchoRules.owner(player)} {missile} hits the {target.name} for {damage}"
        world.log(f"{shot}{' CRIT!' if crit else ''}{notes}.")
        self._combat.leech(player, stats, damage, events)
        self._effects.on_hit(world, player, target, ammo, damage, events)
        if target.health.hp <= 0 and target.alive:
            self._death.kill(world, target, events)
            if not target.alive:
                self._combat.feed_bloodlust(player)
        return damage
