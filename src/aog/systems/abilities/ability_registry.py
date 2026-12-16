"""
Classes or Structs:
    AbilityRegistry: Lookup from ability key to its Strategy, plus the shared usage rules.

Purpose:
    This module lists every class and racial ability in the game.
    Commands, the hotbar and the controller all ask it which abilities a player has.
    It also answers why an ability cannot be used, so the interface can say so.

Description:
    AbilityRegistry builds each BaseAbility with its systems, and buff abilities from data.
    The for_player method reads the race and class through ModifierSystem, in hotbar order.
    Unavailable checks cooldowns, uses per floor and blood costs before the ability's own check.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.abilities.blood_bolt_ability import BloodBoltAbility
from aog.systems.abilities.bomb_ability import BombAbility
from aog.systems.abilities.charge_ability import ChargeAbility
from aog.systems.abilities.cleave_ability import CleaveAbility
from aog.systems.abilities.distill_ability import DistillAbility
from aog.systems.abilities.flurry_ability import FlurryAbility
from aog.systems.abilities.hellfire_ability import HellfireAbility
from aog.systems.abilities.hex_ability import HexAbility
from aog.systems.abilities.lay_on_hands_ability import LayOnHandsAbility
from aog.systems.abilities.rally_ability import RallyAbility
from aog.systems.abilities.second_wind_ability import SecondWindAbility
from aog.systems.abilities.self_buff_ability import SelfBuffAbility
from aog.systems.abilities.self_buff_specs import SELF_BUFF_SPECS
from aog.systems.abilities.shadowstep_ability import ShadowstepAbility
from aog.systems.abilities.smite_ability import SmiteAbility
from aog.systems.abilities.stunning_palm_ability import StunningPalmAbility
from aog.systems.abilities.vanish_ability import VanishAbility
from aog.systems.abilities.war_cry_ability import WarCryAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem

FLOOR_USE_PREFIX = "uses:"


class AbilityRegistry:
    def __init__(
        self, content: ContentRegistry, combat: CombatSystem, stats: StatsSystem, fov: FovSystem
    ) -> None:
        self._stats = stats
        abilities: list[BaseAbility] = [
            CleaveAbility(combat, stats),
            SecondWindAbility(stats),
            ShadowstepAbility(fov, stats),
            WarCryAbility(stats),
            SmiteAbility(combat, stats),
            LayOnHandsAbility(combat, stats),
            FlurryAbility(combat, stats),
            StunningPalmAbility(combat, stats),
            BombAbility(combat, stats),
            DistillAbility(content, stats),
            BloodBoltAbility(combat, stats),
            HexAbility(stats),
            RallyAbility(combat, stats),
            VanishAbility(stats),
            ChargeAbility(combat, fov, stats),
            HellfireAbility(combat, stats),
        ]
        abilities += [SelfBuffAbility(spec, stats) for spec in SELF_BUFF_SPECS]
        self._by_key = {a.key: a for a in abilities}

    def get(self, key: str) -> BaseAbility | None:
        return self._by_key.get(key)

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._by_key)

    def for_player(self, player: Entity) -> tuple[str, ...]:
        return tuple(k for k in self._stats.modifiers.ability_keys(player) if k in self._by_key)

    def blood_cost(self, player: Entity, ability: BaseAbility) -> int:
        if not ability.hp_cost_pct:
            return 0
        stats = self._stats.derive(player)
        cost = stats.max_hp * ability.hp_cost_pct * stats.mods.pct(mk.BLOOD_COST_PCT) / 100
        return max(1, round(cost))

    @staticmethod
    def uses_left(world: World, ability: BaseAbility) -> int:
        used = world.floor_counters.get(FLOOR_USE_PREFIX + ability.key, 0)
        return max(0, ability.per_floor - used)

    def unavailable(self, world: World, player: Entity, key: str) -> str | None:
        ability = self.get(key)
        if ability is None or key not in self.for_player(player):
            return "Unknown ability"
        if world.cooldowns.get(key, 0) > 0:
            return "Not ready"
        if ability.per_floor and self.uses_left(world, ability) <= 0:
            return "Used up on this floor"
        if ability.hp_cost_pct and player.health.hp <= self.blood_cost(player, ability):
            return "Not enough blood"
        return ability.unavailable(world, player)

    def spend(self, world: World, player: Entity, ability: BaseAbility) -> int:
        """Pay the shared costs of an ability and return the blood spent."""
        world.cooldowns[ability.key] = ability.cooldown
        if ability.per_floor:
            counter = FLOOR_USE_PREFIX + ability.key
            world.floor_counters[counter] = world.floor_counters.get(counter, 0) + 1
        cost = self.blood_cost(player, ability)
        player.health.hp -= cost
        return cost
