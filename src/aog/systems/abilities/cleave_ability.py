"""
Classes or Structs:
    CleaveAbility: Hits every enemy next to the Warrior.

Purpose:
    This module gives the Warrior an answer to being surrounded.
    A two-handed weapon cleaves harder than anything held in one hand.
    With a shield in hand the same button bashes instead, because Shield Bash takes its place.

Description:
    CleaveAbility is a BaseAbility whose variant depends on the GearProfile.
    It asks CombatSystem for one ordinary attack per adjacent enemy.
    An opening blow after a switch counts for every enemy that this Cleave strikes.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.cleave_swung_event import CleaveSwungEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import OPENING
from aog.systems.crafts.weapon_drills import WeaponDrills
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.gear_profile import GearProfile

TWO_HAND_CLEAVE = 1.25


class CleaveAbility(BaseAbility):
    key = "cleave"
    display_name = "Cleave"
    summary = "Hit every enemy next to you."
    cooldown = 5
    description = "Hits every enemy next to you, 25% harder with a two-handed weapon."
    glyph = "CL"
    forms = (("shield_bash", "With a shield"), ("cleave", "Without a shield"))

    def __init__(
        self,
        content: ContentRegistry,
        combat: CombatSystem,
        stats: StatsSystem,
        drills: WeaponDrills,
    ) -> None:
        self._content = content
        self._combat = combat
        self._stats = stats
        self._drills = drills

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        two_handed = GearProfile.of(player, self._content).two_handed
        strength = TWO_HAND_CLEAVE if two_handed else 1.0
        return (Fact("Damage", forecast.blow(world, player, strength), HARM),)

    def reach_text(self, player: Entity) -> str:
        return "1 tile"

    def variant(self, player: Entity) -> str:
        return "shield_bash" if GearProfile.of(player, self._content).shield else self.key

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        events.append(CleaveSwungEvent(player.eid))
        targets = [m for m in world.monsters() if m.position.distance_to(player.position) == 1]
        two_handed = GearProfile.of(player, self._content).two_handed
        opening = player.status.buffs.get(OPENING, 0)
        for monster in targets:
            if not monster.alive:
                continue
            if opening:
                player.status.buffs[OPENING] = opening
            strength = TWO_HAND_CLEAVE if two_handed else 1.0
            self._combat.player_attack(world, player, monster, events, multiplier=strength)
            self._drills.sunder(player, monster, events)
        if not targets:
            world.log("You cleave the empty air.")
        self._drills.keep_rhythm(world, player)
        return self._stats.attack_time(player)
