"""
Classes or Structs:
    DeathSystem: Handles an entity dying, with experience and loot for monster kills.

Purpose:
    This module decides what happens when health runs out.
    A dead player ends the run unless time is rewound, and a dead monster gives experience and maybe
    loot.
    Keeping it in one place means poison, thorns and blows all kill the same way.

Description:
    DeathSystem marks the entity dead and records an EntityDiedEvent unless Relentless or god mode
    saves them.
    Monster kills grant fixed experience, raised by the player's bonus, through ExperienceSystem.
    Drops roll first for gear and then for a consumable, using the world's random stream.
"""

from __future__ import annotations

from aog.systems.faith.last_gifts import LastGifts
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.content import modifier_keys as mk
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.echo_faded_event import EchoFadedEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.events.loot_dropped_event import LootDroppedEvent
from aog.systems.bones.bone_rules import BoneRules
from aog.systems.champions.champion_endings import ChampionEndings
from aog.systems.champions.champion_spoils import ChampionSpoils
from aog.systems.constants import MONSTER_CONSUMABLE_CHANCE, MONSTER_DROP_CHANCE
from aog.systems.crafts.blade_venom import BladeVenom
from aog.systems.crafts.blood_debt import BloodDebt
from aog.systems.crafts.curse_heirs import CurseHeirs
from aog.systems.experience_system import ExperienceSystem
from aog.systems.faith.faith_system import FaithSystem
from aog.systems.gear_traits.kill_traits import KillTraits
from aog.systems.loot_system import LootSystem
from aog.systems.remains.remains_rules import RemainsRules
from aog.systems.stats_system import StatsSystem
from aog.systems.trade.gold_system import GoldSystem
from aog.systems.traits.modifier_system import ModifierSystem
from aog.systems.twins.twin_rules import TwinRules
from aog.systems.witness_system import WitnessSystem

RELENTLESS_COUNTER = "relentless"
SURE_REACH = 30


class DeathSystem(BaseSystem):
    def __init__(
        self,
        content: ContentRegistry,
        experience: ExperienceSystem,
        loot: LootSystem,
        modifiers: ModifierSystem,
        endings: ChampionEndings,
        bones: BoneRules,
        twins: TwinRules,
        faith: FaithSystem,
        spoils: ChampionSpoils,
    ) -> None:
        super().__init__(content)
        self._experience = experience
        self._loot = loot
        self._modifiers = modifiers
        self._endings = endings
        self._bones = bones
        self._twins = twins
        self._faith = faith
        self._spoils = spoils
        self._stats = StatsSystem(content, modifiers)
        self._kills = KillTraits(self._stats)

    def kill(
        self, world: World, victim: Entity, events: list[BaseEvent], silent: bool = False
    ) -> None:
        """End a life; a silent kill is not seen by the monsters around it."""
        if victim.is_echo:
            victim.health.hp, victim.alive = 0, False
            events.append(EchoFadedEvent(victim.eid))
            world.log("Your Echo is cut down.", heard=True)
            return
        if victim.is_player and world.debug is not None and world.debug.god_mode:
            victim.health.hp = max(1, victim.health.hp)
            world.wounds.survive(1)
            return
        if victim.is_player and self._refuses_to_die(world, victim):
            return
        if victim.is_player and LastGifts.one_more_scar(
            world, victim, self._modifiers.of(victim), events
        ):
            world.wounds.survive(1)
            return
        if victim.health.gate:
            victim.health.hp = victim.health.gate
            return
        if self._endings.takes_back(world, victim, events):
            return
        discreet = self._modifiers.of(world.hero).has(mk.DISCREET)
        if not victim.is_player and not silent and not discreet:
            WitnessSystem.alarm(world, victim, events)
        if self._bones.collapse(world, victim, events):
            return
        if self._twins.falls_for_now(world, victim, events):
            return
        victim.health.hp = 0
        victim.alive = False
        events.append(EntityDiedEvent(victim.eid))
        if victim.is_player:
            world.log("You have fallen...")
            return
        RemainsRules.leave(world, victim)
        BloodDebt.repay(world, victim, self._stats.max_hp(world.hero), events)
        CurseHeirs.pass_on(world, victim, self._modifiers.of(world.hero), events)
        BladeVenom.reap(world, victim, self._modifiers.of(world.hero), events)
        stand_in, world.stand_in = world.stand_in, None
        try:
            for fallen in self._twins.lost_with(world, victim):
                self._reward(world, fallen, events)
            self._reward(world, victim, events)
            self._endings.after(world, victim, events)
        finally:
            world.stand_in = stand_in

    def _reward(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        """Pay out a kill to the real player, even when their Echo landed the blow."""
        assert victim.monster is not None
        world.log(f"The {victim.name} is slain!")
        self._faith.encores.beaten(world, victim)
        if victim.monster.raised or victim.monster.summoned:
            return
        world.kills += 1
        self._faith.on_kill(world, victim, events)
        self._kills.reward(world.player, events)
        self._kills.boast(world, world.player, events)
        template = self._content.monsters[victim.monster.kind]
        xp = template.xp * self._modifiers.of(world.player).pct(mk.XP_PCT)
        champion = victim.monster.champion is not None
        xp *= self._content.champions.xp_mult if champion else 1
        self._experience.gain(world, round(xp), events)
        self._return_stolen(world, victim, events)
        if champion or template.hoard:
            self._drop_prize(world, victim, events)
        else:
            self._roll_drop(world, victim, events)

    def _refuses_to_die(self, world: World, player: Entity) -> bool:
        """Relentless: survive a killing blow at 1 HP a few times per floor."""
        charges = self._modifiers.of(player).get(mk.RELENTLESS)
        used = world.floor_counters.get(RELENTLESS_COUNTER, 0)
        if used >= charges:
            return False
        world.floor_counters[RELENTLESS_COUNTER] = used + 1
        player.health.hp = 1
        world.wounds.survive(1)
        world.log("You refuse to die! (Relentless)")
        return True

    def _return_stolen(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        """A dead thief always leaves what it took, however crowded the floor is."""
        assert victim.monster is not None
        GoldSystem.spill(world, victim, events)
        key, victim.monster.carried = victim.monster.carried, ""
        x, y = victim.position.point
        if key and self._loot.drop_near(world, x, y, key, SURE_REACH):
            world.log(f"The {victim.name} drops what it stole.")
            events.append(LootDroppedEvent(x, y))

    def _drop_prize(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        """A Champion always leaves better gear, and a grave robber what it dug up."""
        assert victim.monster is not None
        if victim.monster.champion is not None:
            key = self._spoils.pick(world.player, world.floor, world.rng)
        else:
            key = self._loot.factory.random_gear(world.floor, world.rng)
        x, y = victim.position.point
        if self._loot.drop_near(world, x, y, key, SURE_REACH):
            events.append(LootDroppedEvent(x, y))

    def _roll_drop(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        factory = self._loot.factory
        if world.rng.random() < MONSTER_DROP_CHANCE:
            key = factory.random_gear(world.floor, world.rng)
        elif world.rng.random() < MONSTER_CONSUMABLE_CHANCE:
            key = factory.random_consumable(world.floor, world.rng)
        else:
            return
        if key is None:
            return
        x, y = victim.position.point
        if self._loot.drop_near(world, x, y, key):
            events.append(LootDroppedEvent(x, y))
