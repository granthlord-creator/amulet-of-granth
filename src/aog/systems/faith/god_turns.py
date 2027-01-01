"""
Classes or Structs:
    GodTurns: Ticks everything that a god does to the hero over several turns.

Purpose:
    This module heals the hero while a Supper lasts and lets a Dawn burn the undead.
    It also notices when a borrowed turn has to be paid back.
    Keeping it out of StatusSystem leaves that class free of gods.

Description:
    GodTurns is called by StatusSystem once per turn, before the buffs count down.
    It reads the buffs of the hero and writes into the FaithComponent.
    Healing and burning are announced with the same events as every other kind.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.faith import constants as c
from aog.systems.faith.last_gifts import LastGifts
from aog.systems.faith.relic_pace import RelicPace
from aog.systems.faith.undead import Undead
from aog.systems.stats_system import StatsSystem

BURN_TURNS = 2
HOLD = 2


class GodTurns:
    @classmethod
    def tick(cls, world: World, stats: StatsSystem, events: list[BaseEvent]) -> None:
        """One turn passes for the hero and their god."""
        hero, faith = world.hero, world.hero.faith
        if faith is None or hero.health.hp <= 0:
            return
        buffs, most, mods = hero.status.buffs, stats.max_hp(hero), stats.modifiers.of(hero)
        LastGifts.second_helping(world, mods, most, events)
        if c.SUPPER in buffs:
            cls._heal(hero, max(1, round(most * c.SUPPER_PCT / 100 / c.SUPPER_TURNS)), most, events)
        if buffs.get(c.APRON) == 1:
            cls._heal(hero, faith.apron, most, events)
        if buffs.get(c.OWED) == 1:
            faith.owes_turn = True
        if c.TEMPER in buffs and mods.has(mk.SOOTY_BELT) and faith.foes:
            buffs[c.TEMPER] = max(HOLD, buffs[c.TEMPER])
        if c.DAWN in buffs:
            cls._burn(world, max(1, c.DAWN_BURN * stats.ability_pct(hero) // 100), events)
        RelicPace.hurry(world, mods)
        cls._remember(world)

    @staticmethod
    def _heal(hero: Entity, amount: int, most: int, events: list[BaseEvent]) -> None:
        healed = min(amount, most - hero.health.hp)
        if healed > 0:
            hero.health.hp += healed
            events.append(EntityHealedEvent(hero.eid, healed))

    @staticmethod
    def _burn(world: World, power: int, events: list[BaseEvent]) -> None:
        """Daylight burns every undead that it reaches."""
        for monster in filter(world.spotted, world.monsters()):
            if Undead.is_one(world, monster):
                AfflictionSystem.apply_dot(monster, "burn", power, BURN_TURNS, events)

    @staticmethod
    def _remember(world: World) -> None:
        """Tamsin keeps the last days of her own people."""
        hero, faith = world.hero, world.hero.faith
        assert faith is not None
        if faith.god == c.TAMSIN and faith.favour >= c.LAST_FAVOUR:
            faith.days.append((hero.health.hp, *hero.position.point))
            del faith.days[: -c.DAYS_BACK - 1]
