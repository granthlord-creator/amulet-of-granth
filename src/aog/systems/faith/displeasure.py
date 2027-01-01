"""
Classes or Structs:
    Displeasure: Carries out what a god does to somebody who angered it.

Purpose:
    This module holds the small scolding after every hated deed and the wrath that follows too
    many.
    A punishment fits its god and is over soon, so one mistake never ruins a run.
    The wrath also falls once on those who leave a god.

Description:
    Displeasure keeps one handler for each god, which is a small Strategy table.
    Timed punishments are ordinary buffs, and the others are notes in the FaithComponent.
    Everything random comes from the world's own generator.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.faith.constants import (
    ALDREN,
    BELLED,
    BOO_REACH,
    DIMMED,
    GORRUM,
    HROTH,
    HUSH,
    MIXED_UP,
    OVERFED,
    OVERFED_TURNS,
    OZMUND,
    SCOLD_TURNS,
    SULKING,
    TAMSIN,
    ULLA,
    UNHEALED,
    VESHKA,
    WRATH_ROOT_TURNS,
)
from aog.systems.faith.wrath_guest import WrathGuest
from aog.systems.stats_system import StatsSystem

Handler = Callable[[World, list[BaseEvent]], None]
SCOLDED, WRATH = "scolded_", "wrath_"


class Displeasure:
    def __init__(self, stats: StatsSystem, guests: WrathGuest) -> None:
        self._stats = stats
        self._guests = guests
        self._scold: dict[str, Handler] = {
            GORRUM: lambda w, e: self._curse(w, SULKING, SCOLD_TURNS),
            HUSH: lambda w, e: self._curse(w, BELLED, SCOLD_TURNS),
            VESHKA: self._overfeed,
            ALDREN: lambda w, e: self._curse(w, DIMMED, SCOLD_TURNS),
            OZMUND: self._mix_up,
            HROTH: lambda w, e: self._wake(w, BOO_REACH, e),
            ULLA: lambda w, e: self._curse(w, UNHEALED, SCOLD_TURNS),
            TAMSIN: self._hold_sand,
        }
        self._wrath: dict[str, Handler] = {
            GORRUM: self._take_gear,
            HUSH: lambda w, e: self._wake(w, 10**6, e),
            VESHKA: self._root,
            ALDREN: self._darken,
            OZMUND: self._forget,
            HROTH: self._send_champion,
            ULLA: self._open_wounds,
            TAMSIN: self._return_dead,
        }

    def scold(self, world: World, god: str, events: list[BaseEvent]) -> None:
        self._scold[god](world, events)
        events.append(StatusAppliedEvent(world.hero.eid, SCOLDED + god, 0))

    def strike(self, world: World, god: str, events: list[BaseEvent]) -> None:
        """Let the wrath of a god fall; in the temple it waits outside."""
        faith = world.hero.faith
        if world.in_temple and faith is not None:
            faith.owed.append(god)
            world.log("Nobody makes a scene in here. It will wait for you outside.", heard=True)
            return
        events.append(StatusAppliedEvent(world.hero.eid, WRATH + god, 0))
        self._wrath[god](world, events)

    @staticmethod
    def _curse(world: World, key: str, turns: int) -> None:
        world.hero.status.buffs[key] = turns

    def _overfeed(self, world: World, events: list[BaseEvent]) -> None:
        buffs = world.hero.status.buffs
        buffs[OVERFED] = OVERFED_TURNS
        buffs["sloth"] = max(OVERFED_TURNS, buffs.get("sloth", 0))

    def _mix_up(self, world: World, events: list[BaseEvent]) -> None:
        keys = self._stats.modifiers.ability_keys(world.hero)
        if len(keys) > 1 and world.hero.faith is not None:
            one, other = world.rng.sample(keys, 2)
            world.hero.faith.swapped = (one, other)
            self._curse(world, MIXED_UP, SCOLD_TURNS)
            text = f"{self._title(one)} and {self._title(other)} have traded places."
            world.log(text, heard=True)

    @staticmethod
    def _hold_sand(world: World, events: list[BaseEvent]) -> None:
        assert world.hero.faith is not None
        world.hero.faith.stuck_floor = world.floor
        world.log("One of your Time Sands is stuck until the next floor.", heard=True)

    @staticmethod
    def _wake(world: World, reach: int, events: list[BaseEvent]) -> None:
        """Everybody in reach wakes up and knows where the hero is."""
        hero = world.hero
        for monster in world.monsters():
            assert monster.monster is not None
            if monster.awareness.aware or monster.monster.boss:
                continue
            if monster.position.distance_to(hero.position) > reach:
                continue
            monster.monster.pastime.settle()
            monster.awareness.notice(hero.position.point)
            events.append(MonsterNoticedEvent(monster.eid))
        world.log("Somewhere, everybody looks up.", heard=True)

    def _take_gear(self, world: World, events: list[BaseEvent]) -> None:
        hero = world.hero
        assert hero.faith is not None and hero.equipment is not None
        slots = hero.equipment.slots
        loot = [slot for slot in sorted(slots) if not world.content.item(slots[slot]).relic]
        if not loot or hero.faith.taken[0]:
            return
        slot = world.rng.choice(loot)
        key = slots.pop(slot)
        hero.faith.taken = (key, world.floor)
        self._stats.clamp_hp(hero)
        name = world.content.item(key).name
        world.log(f"Gorrum takes your {name} to have a look at it.", heard=True)

    @staticmethod
    def _root(world: World, events: list[BaseEvent]) -> None:
        hero = world.hero
        hero.status.buffs["rooted"] = WRATH_ROOT_TURNS
        world.log("Roots hold your feet. Veshka turns to her other children.", heard=True)
        for monster in filter(world.spotted, world.monsters()):
            healed = monster.health.base_max_hp - monster.health.hp
            if healed > 0:
                monster.health.hp += healed
                events.append(EntityHealedEvent(monster.eid, healed))

    @staticmethod
    def _darken(world: World, events: list[BaseEvent]) -> None:
        assert world.hero.faith is not None
        world.hero.faith.dark_floor = world.floor + 1
        world.log("Aldren has fallen asleep. The next floor will be dark.", heard=True)

    def _forget(self, world: World, events: list[BaseEvent]) -> None:
        assert world.hero.faith is not None
        keys = self._stats.modifiers.ability_keys(world.hero)
        if keys:
            key = world.rng.choice(keys)
            world.hero.faith.forgotten = key
            world.log(f"{self._title(key)}? Ozmund has never heard of it.", heard=True)

    def _send_champion(self, world: World, events: list[BaseEvent]) -> None:
        guest = self._guests.champion(world)
        if guest is not None:
            world.log(f"Hroth sends you a guest: the {guest.name}!", heard=True)

    @staticmethod
    def _open_wounds(world: World, events: list[BaseEvent]) -> None:
        health = world.hero.health
        health.hp = max(1, health.hp - health.hp // 2)
        world.log("All of your old wounds open at once.", heard=True)

    def _return_dead(self, world: World, events: list[BaseEvent]) -> None:
        assert world.hero.faith is not None
        guest = self._guests.returned(world, world.hero.faith.toughest[1])
        if guest is not None:
            world.log(f"Tamsin returns something you lost: the {guest.name}.", heard=True)

    @staticmethod
    def _title(key: str) -> str:
        return key.replace("_", " ").title()
