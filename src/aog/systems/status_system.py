"""
Classes or Structs:
    StatusSystem: Ticks cooldowns, buffs, fog, poison, bleeding and regeneration once per turn.

Purpose:
    This module runs everything that happens slowly, once every hundred time units.
    Poison and bleeding hurt, buffs and fog wear off and the player slowly regenerates.
    Ability cooldowns count down here too.

Description:
    StatusSystem is called by TimeSystem for every full tick that passes.
    Poison on monsters can kill them, and the DeathSystem handles any death that results.
    Regeneration only happens when the player is neither poisoned nor bleeding.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.systems.constants import BUFFS
from aog.systems.death_system import DeathSystem
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem


class StatusSystem(BaseSystem):
    def __init__(
        self, content: ContentRegistry, stats: StatsSystem, death: DeathSystem, fov: FovSystem
    ) -> None:
        super().__init__(content)
        self._stats = stats
        self._death = death
        self._fov = fov

    def tick(self, world: World, events: list[BaseEvent]) -> None:
        player = world.player
        world.ticks += 1
        for key in world.cooldowns:
            world.cooldowns[key] = max(0, world.cooldowns[key] - 1)
        self._tick_buffs(world, player)
        self._tick_fog(world)
        for monster in world.monsters():
            self._tick_monster_poison(world, monster, events)
        self._tick_player_poison(world, player, events)
        self._tick_player_bleed(world, player, events)
        if player.health.hp <= 0:
            world.log("You succumb to your wounds.")
            self._death.kill(world, player, events)
            return
        self._regenerate(world, player)

    @staticmethod
    def _tick_buffs(world: World, player: Entity) -> None:
        buffs = player.status.buffs
        for key in list(buffs):
            buffs[key] -= 1
            if buffs[key] <= 0:
                del buffs[key]
                world.log(f"You are no longer {BUFFS[key].display_name.lower()}.")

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
        monster.health.hp -= status.poison
        status.poison_turns -= 1
        events.append(DamageTickedEvent(monster.eid, status.poison, "poison"))
        if status.poison_turns == 0:
            status.poison = 0
        if monster.health.hp <= 0:
            self._death.kill(world, monster, events)

    @staticmethod
    def _tick_player_poison(world: World, player: Entity, events: list[BaseEvent]) -> None:
        status = player.status
        if status.poison_turns <= 0:
            return
        player.health.hp -= status.poison
        status.poison_turns -= 1
        events.append(DamageTickedEvent(player.eid, status.poison, "poison"))
        if status.poison_turns == 0:
            status.poison = 0
            world.log("The poison wears off.")

    def _tick_player_bleed(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        status = player.status
        if status.bleed_turns <= 0 or player.health.hp <= 0:
            return
        damage = self._stats.bleed_damage(player)
        player.health.hp -= damage
        status.bleed_turns -= 1
        events.append(DamageTickedEvent(player.eid, damage, "bleed"))
        if status.bleed_turns == 0:
            status.bleed = 0
            world.log("Your wounds close.")

    def _regenerate(self, world: World, player: Entity) -> None:
        status = player.status
        stats = self._stats.derive(player)
        if (
            world.ticks % stats.regen_every == 0
            and player.health.hp < stats.max_hp
            and not status.poison_turns
            and not status.bleed_turns
        ):
            player.health.hp += 1
