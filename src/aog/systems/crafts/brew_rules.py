"""
Classes or Structs:
    BrewRules: Potions poured into bombs, and what they do to the enemies hit.

Purpose:
    This module turns every bad or spare potion into a choice for the Alchemist.
    Pouring one changes the next few bombs, and drinking it would have used it up for good.
    Healing and Fortitude are too precious to throw, so they can only be drunk.

Description:
    BrewRules keeps the poured potion and the bombs left in the CraftComponent.
    The bomb asks it for the damage bonus first and lets it work on each survivor afterwards.
    Slowing and stunning go through the shared rules, so bosses shake them off sooner.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.crafts.constants import (
    BREW_BOMBS,
    BREW_MIGHT_PCT,
    BREW_POISON,
    BREW_POISON_TURNS,
    BREW_TURNS,
    BREWS,
)
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.stats_system import StatsSystem

BOMB_KEY = "bomb"


class BrewRules:
    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def can_pour(self, player: Entity, key: str | None) -> bool:
        known = key is not None and ItemKey.base_of(key) in BREWS
        return known and BOMB_KEY in self._stats.modifiers.ability_keys(player)

    def pour(self, player: Entity, key: str) -> None:
        """Load the next bombs with a potion; an older mix is lost."""
        assert player.craft is not None
        player.craft.brew, player.craft.brew_bombs = key, BREW_BOMBS

    @staticmethod
    def loaded(player: Entity) -> str:
        """The key of the potion in the next bomb, or an empty string."""
        craft = player.craft
        return craft.brew if craft is not None and craft.brew_bombs > 0 else ""

    @staticmethod
    def spend(player: Entity) -> None:
        craft = player.craft
        if craft is not None and craft.brew_bombs > 0:
            craft.brew_bombs -= 1
            if craft.brew_bombs == 0:
                craft.brew = ""

    @staticmethod
    def strengthen(brew: str, damage: int) -> int:
        return damage * BREW_MIGHT_PCT // 100 if brew == "potion_might" else damage

    def splash(
        self, player: Entity, target: Entity, brew: str, events: list[BaseEvent]
    ) -> None:
        """Let the potion work on an enemy that survived the blast."""
        if not brew or not target.alive:
            return
        if brew == "potion_poison":
            power = self._stats.ability_damage(player, BREW_POISON)
            self._afflictions.apply_dot(target, "venom", power, BREW_POISON_TURNS, events)
        elif brew == "potion_sloth":
            self._afflictions.apply_condition(target, "slowed", BREW_TURNS, events)
        elif brew == "potion_stoneskin":
            StunRules.stun(self._stats, target, 1, events, "petrified")
        elif brew == "potion_purity":
            turns = ChampionRules.control(target, BREW_TURNS)
            target.status.buffs["melted"] = turns
            events.append(StatusAppliedEvent(target.eid, "melted", turns))

    def bonus(self, player: Entity) -> int:
        return self._stats.modifiers.of(player).get(mk.BOMB_BONUS)
