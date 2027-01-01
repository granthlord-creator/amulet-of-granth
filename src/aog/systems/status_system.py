"""
Classes or Structs:
    StatusSystem: Ticks cooldowns, buffs, fog, poison, bleeding and regeneration once per turn.

Purpose:
    This module runs everything that happens slowly, once every hundred time units.
    Poison and bleeding hurt, buffs and fog wear off and the player slowly regenerates.
    Ability and spell cooldowns count down and mana flows back here too.

Description:
    StatusSystem is called by TimeSystem for every full tick that passes.
    Poison, bleeding and AfflictionSystem damage over time can kill, and timed buffs wear off.
    Health regenerates up to REGEN_LIMIT_PCT when nothing lingers, while mana always does.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.afflictions.poison_rules import PoisonRules
from aog.systems.champions.champion_turns import ChampionTurns
from aog.systems.constants import (
    BUFFS,
    LATE_RECHARGE,
    MONSTER_BLEED_DAMAGE,
    REGEN_LIMIT_PCT,
    WAITING_BUFFS,
)
from aog.systems.crafts.constants import FADED_REACH
from aog.systems.crafts.craft_clock import CraftClock
from aog.systems.crafts.holy_ground_rules import HolyGroundRules
from aog.systems.death_system import DeathSystem
from aog.systems.faith.god_turns import GodTurns
from aog.systems.faith.relic_guard import RelicGuard
from aog.systems.fov_system import FovSystem
from aog.systems.gear_traits.armour_traits import ArmourTraits
from aog.systems.gear_traits.pace_traits import PaceTraits
from aog.systems.item_effects.fog_effect import FogEffect
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.trinkets.guard_traits import GuardTraits
from aog.systems.wound_rules import WoundRules


class StatusSystem(BaseSystem):
    def __init__(
        self,
        content: ContentRegistry,
        stats: StatsSystem,
        death: DeathSystem,
        fov: FovSystem,
        afflictions: AfflictionSystem,
        mana: ManaSystem | None = None,
    ) -> None:
        super().__init__(content)
        self._stats = stats
        self._death = death
        self._fov = fov
        self._afflictions = afflictions
        self._mana = mana
        self._smoke = FogEffect(fov)

    def tick(self, world: World, events: list[BaseEvent]) -> None:
        player = world.player
        world.ticks += 1
        for key in world.cooldowns:
            active = key in LATE_RECHARGE and key in player.status.buffs
            if not active and not HolyGroundRules.holds_recharge(world, player, key):
                world.cooldowns[key] = max(0, world.cooldowns[key] - 1)
        GodTurns.tick(world, self._stats, events)
        self._tick_buffs(world, player)
        self._tick_ward(world, player)
        CraftClock.tick(player, self._stats.modifiers.of(player))
        self._tick_fog(world)
        for monster in world.monsters():
            self._tick_monster_buffs(monster)
            self._tick_monster_poison(world, monster, events)
            self._tick_monster_bleed(world, monster, events)
            ChampionTurns.tick(world, monster)
            if monster.alive:
                self._afflictions.tick_dots(world, monster, events)
                self._regrow(world, monster, events)
        self._tick_player_poison(
            world, player, self._bandaged(player, player.status.poison), events
        )
        self._afflictions.tick_dots(world, player, events)
        self._tick_player_bleed(world, player, events)
        if player.health.hp <= 0:
            self._death.kill(world, player, events)
            if not player.alive:
                world.log("You succumb to your wounds.")
                return
        self._regenerate(world, player)
        stats = self._stats.derive(player)
        ArmourTraits.look_around(world, player, stats.mods)
        PaceTraits.shake(world, player, stats.mods)
        if GuardTraits.smoke_rises(world, player, stats):
            self._smoke.apply(world, player, (), events)
        if self._mana is not None:
            self._mana.tick(world)

    @staticmethod
    def _tick_buffs(world: World, player: Entity) -> None:
        buffs = player.status.buffs
        if "rampage" not in buffs:
            buffs.pop("free_move", None)
        for key in list(buffs):
            if key in WAITING_BUFFS:
                continue
            buffs[key] -= 1
            if buffs[key] <= 0:
                del buffs[key]
                world.log(f"You are no longer {BUFFS[key].display_name.lower()}.")

    @staticmethod
    def _tick_ward(world: World, player: Entity) -> None:
        status = player.status
        if status.ward_turns <= 0:
            return
        status.ward_turns -= 1
        if status.ward_turns == 0:
            status.clear_ward()
            if player.craft is not None:
                player.craft.end_aegis(FADED_REACH)
            world.log("Your shield fades.")

    @staticmethod
    def _tick_monster_buffs(monster: Entity) -> None:
        buffs = monster.status.buffs
        for key in list(buffs):
            buffs[key] -= 1
            if buffs[key] <= 0:
                del buffs[key]

    def _tick_monster_bleed(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        status = monster.status
        if status.bleed_turns <= 0 or not monster.alive:
            return
        damage = status.bleed * MONSTER_BLEED_DAMAGE
        monster.health.hp -= damage
        status.bleed_turns -= 1
        events.append(DamageTickedEvent(monster.eid, damage, "bleed"))
        if status.bleed_turns == 0:
            status.bleed = 0
        if monster.health.hp <= 0:
            self._death.kill(world, monster, events)

    def _regrow(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        """Trolls heal every turn; fire stops it, and poison or bleeding slows it down."""
        assert monster.monster is not None
        amount = self._content.monsters[monster.monster.kind].regeneration
        status, health = monster.status, monster.health
        if not amount or not monster.alive or "burn" in status.dots or "scorched" in status.buffs:
            return
        if status.poison or status.bleed or status.dots:
            amount //= 2
        healed = min(amount, health.base_max_hp - health.hp)
        if healed <= 0:
            return
        health.hp += healed
        if world.spotted(monster):
            events.append(EntityHealedEvent(monster.eid, healed))

    def _tick_fog(self, world: World) -> None:
        if not world.fog:
            return
        if world.fog.tick():
            world.log("The fog clears.")
        self._fov.update(world)

    def _tick_monster_poison(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        status = monster.status
        if status.poison_turns <= 0:
            return
        power = PoisonRules.felt(monster, "poison", status.poison)
        monster.health.hp -= power
        status.poison_turns -= 1
        events.append(DamageTickedEvent(monster.eid, power, "poison"))
        if status.poison_turns == 0:
            status.poison = 0
        if monster.health.hp <= 0:
            self._death.kill(world, monster, events)

    @staticmethod
    def _tick_player_poison(
        world: World, player: Entity, power: int, events: list[BaseEvent]
    ) -> None:
        status = player.status
        if status.poison_turns <= 0:
            return
        player.health.hp -= power
        WoundRules.tick(world, player, power, "poison")
        status.poison_turns -= 1
        events.append(DamageTickedEvent(player.eid, power, "poison"))
        if status.poison_turns == 0:
            status.poison = 0
            world.log("The poison wears off.")

    def _tick_player_bleed(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        status = player.status
        if status.bleed_turns <= 0 or player.health.hp <= 0:
            return
        damage = self._bandaged(player, self._stats.bleed_damage(player))
        player.health.hp -= damage
        WoundRules.tick(world, player, damage, "bleed")
        status.bleed_turns -= 1
        events.append(DamageTickedEvent(player.eid, damage, "bleed"))
        if status.bleed_turns == 0:
            status.bleed = 0
            world.log("Your wounds close.")

    def _bandaged(self, player: Entity, power: int) -> int:
        mods = self._stats.modifiers.of(player)
        return RelicGuard.bandaged(player, power, mods, self._stats.max_hp(player))

    def _regenerate(self, world: World, player: Entity) -> None:
        status = player.status
        stats = self._stats.derive(player)
        if (
            world.ticks % stats.regen_every == 0
            and player.health.hp < stats.max_hp * REGEN_LIMIT_PCT // 100
            and not status.poison_turns
            and not status.bleed_turns
            and not status.dots
            and "rampage" not in status.buffs
        ):
            player.health.hp += 1
