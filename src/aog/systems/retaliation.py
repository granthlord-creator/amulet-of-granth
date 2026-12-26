"""
Classes or Structs:
    Retaliation: What an enemy suffers for landing a melee blow on the hero.

Purpose:
    This module answers a blow with thorns, horns or burning blood.
    These powers come from races, spells and gear, and share the same moment.
    It keeps CombatSystem small enough to read in one go.

Description:
    Retaliation is owned by CombatSystem and called after a monster's blow has landed.
    Thorns and headbutts add up to one hit, while burning blood starts damage over time.
    Only heroes with a chance-based power use a dice roll, so other runs keep their luck.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import FIRE_SKIN_POWER, FIRE_SKIN_TURNS, HEADBUTT_BASE
from aog.systems.damage_scaling import DamageScaling
from aog.systems.death_system import DeathSystem
from aog.systems.derived_stats import DerivedStats
from aog.systems.echo.echo_rules import EchoRules

BURN = "burn"


class Retaliation:
    def __init__(self, death: DeathSystem) -> None:
        self._death = death

    def answer(
        self,
        world: World,
        monster: Entity,
        player: Entity,
        stats: DerivedStats,
        events: list[BaseEvent],
        headbutt: bool = True,
    ) -> None:
        """Hurt an attacker; one that was struck back already isn't headbutted as well."""
        if not monster.alive:
            return
        self._burn(world, monster, player, stats, events)
        damage = stats.thorns
        if headbutt and self._rolls(world, stats, mk.HEADBUTT):
            damage += DamageScaling.melee(HEADBUTT_BASE, stats.strength)
            world.log(f"You headbutt the {monster.name}!")
        if not damage:
            return
        damage = EchoRules.dealt(player, damage)
        monster.health.hp -= damage
        events.append(DamageTickedEvent(monster.eid, damage, "thorns"))
        if monster.health.hp <= 0:
            world.log(f"The {monster.name} is torn apart.")
            self._death.kill(world, monster, events)

    @staticmethod
    def _rolls(world: World, stats: DerivedStats, key: str) -> bool:
        return stats.mods.has(key) and world.rng.random() * 100 < stats.mods.get(key)

    def _burn(
        self,
        world: World,
        monster: Entity,
        player: Entity,
        stats: DerivedStats,
        events: list[BaseEvent],
    ) -> None:
        """Burning blood sets the attacker on fire, hotter at higher levels."""
        if not self._rolls(world, stats, mk.FIRE_SKIN) or player.progression is None:
            return
        power = EchoRules.dealt(player, FIRE_SKIN_POWER + player.progression.level // 3)
        old = monster.status.dots.get(BURN, [0, 0])
        monster.status.dots[BURN] = [max(old[0], power), max(old[1], FIRE_SKIN_TURNS)]
        events.append(StatusAppliedEvent(monster.eid, BURN, FIRE_SKIN_TURNS))
        world.log(f"Your burning blood sets the {monster.name} on fire!")
