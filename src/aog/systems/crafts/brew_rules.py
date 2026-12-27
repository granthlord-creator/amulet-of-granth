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
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.crafts.constants import (
    BREW_BOMBS,
    BREW_MIGHT_PCT,
    BREW_POISON,
    BREW_POISON_TURNS,
    BREW_TURNS,
    BREWS,
    CLOUDS,
    STONE_BOSS_TURNS,
    STONE_PROOF,
    STONE_PROOF_TURNS,
    STRONG_BREW_BOMBS,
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
        player.craft.brew, player.craft.brew_bombs = key, self.bombs(player)

    def bombs(self, player: Entity) -> int:
        """How many bombs one potion changes."""
        strong = self._stats.modifiers.of(player).has(mk.STRONG_MIXTURE)
        return STRONG_BREW_BOMBS if strong else BREW_BOMBS

    def leaves_cloud(self, player: Entity, brew: str) -> bool:
        return brew in CLOUDS and self._stats.modifiers.of(player).has(mk.TOXIC_CLOUDS)

    def describe(self, player: Entity, brew: str) -> str:
        """What a potion does in this hero's bombs."""
        return BREWS[brew] + (", and leaves a cloud" if self.leaves_cloud(player, brew) else "")

    def poison_power(self, player: Entity) -> int:
        return self._stats.ability_damage(player, BREW_POISON)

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
        self, target: Entity, brew: str, poison: int, events: list[BaseEvent]
    ) -> None:
        """Let the potion work on an enemy; a second dose only renews the first one."""
        if not brew or not target.alive:
            return
        if brew == "potion_poison":
            self._afflictions.apply_dot(target, "venom", poison, BREW_POISON_TURNS, events)
        elif brew == "potion_sloth":
            self._afflictions.apply_condition(target, "slowed", BREW_TURNS, events)
        elif brew == "potion_stoneskin":
            self._petrify(target, events)
        elif brew == "potion_purity":
            turns = ChampionRules.control(target, BREW_TURNS)
            target.status.buffs["melted"] = turns
            events.append(StatusAppliedEvent(target.eid, "melted", turns))

    def _petrify(self, target: Entity, events: list[BaseEvent]) -> None:
        """Stone holds an enemy for a turn, but not again right afterwards; it slows a boss."""
        if BossRules.is_boss(target):
            self._afflictions.apply_condition(target, "slowed", STONE_BOSS_TURNS, events)
        elif STONE_PROOF not in target.status.buffs:
            target.status.buffs[STONE_PROOF] = STONE_PROOF_TURNS
            StunRules.stun(self._stats, target, 1, events, "petrified")

    def bonus(self, player: Entity) -> int:
        return self._stats.modifiers.of(player).get(mk.BOMB_BONUS)
