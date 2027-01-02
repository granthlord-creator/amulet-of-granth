"""
Classes or Structs:
    ChampionSpoils: Chooses the gear that a beaten Champion leaves for this hero.

Purpose:
    This module helps heroes find gear that belongs together.
    Gear on the ground is made before anyone knows what the hero will wear.
    A Champion's gear is rolled at its death, so it can answer what the hero wears by then.

Description:
    ChampionSpoils is a Strategy that asks the LootFactory for gear, sometimes with one exact trait.
    An injected taste says what suits the hero, and TraitPairs says which traits belong together.
    Only the world's random stream is used, so a replayed or rewound fight drops the same piece.
"""

from __future__ import annotations

import random

from aog.content.content_registry import ContentRegistry
from aog.core.trinket_key import AWAKENED
from aog.ecs.entity import Entity
from aog.factories.loot_factory import LootFactory
from aog.systems.champions.constants import PARTNER_PCT, PARTNER_TRIES, SPOILS_TRIES, SUITING_PCT
from aog.systems.champions.hero_taste_protocol import HeroTasteProtocol
from aog.systems.gear_traits.trait_reader import TraitReader


class ChampionSpoils:
    def __init__(
        self, content: ContentRegistry, loot: LootFactory, taste: HeroTasteProtocol
    ) -> None:
        self._content = content
        self._loot = loot
        self._taste = taste
        self._traits = TraitReader(content)

    def pick(self, hero: Entity, floor: int, rng: random.Random) -> str:
        """Usually something for the hero's class, and often a partner of what they wear."""
        suiting = rng.random() * 100 < SUITING_PCT
        pairing = rng.random() * 100 < PARTNER_PCT
        key = (
            self._suiting(hero, floor, rng) if suiting else self._loot.champion_gear(floor, rng)
        )
        if not pairing or not self._is_awakened(key):
            return key
        return self._partner(hero, floor, rng) or key

    def _suiting(self, hero: Entity, floor: int, rng: random.Random) -> str:
        """Gear for the hero's class; the last try is taken as it is."""
        key = ""
        for _ in range(SPOILS_TRIES):
            key = self._loot.champion_gear(floor, rng)
            if self._taste.suits(hero, key):
                break
        return key

    def _partner(self, hero: Entity, floor: int, rng: random.Random) -> str:
        """A piece whose trait fits something worn, or an empty text when nothing does."""
        worn = self._worn(hero)
        wanted = sorted({p for trait in worn for p in self._content.pairs.of(trait)} - worn.keys())
        rng.shuffle(wanted)
        for trait in wanted:
            for _ in range(PARTNER_TRIES):
                key = self._loot.with_trait(floor, trait, rng)
                if self._completes(hero, worn, key):
                    return key
        return ""

    def _completes(self, hero: Entity, worn: dict[str, set[str]], key: str) -> bool:
        """Whether the piece adds a new partner that can be worn beside the other one."""
        trait = self._traits.of(key)
        if not trait or trait in worn:
            return False
        kind = self._content.item(key).kind
        partners = self._content.pairs.of(trait) & worn.keys()
        beside = any(worn[partner] - {kind} for partner in partners)
        return beside and self._taste.suits(hero, key)

    def _worn(self, hero: Entity) -> dict[str, set[str]]:
        """Every trait the hero wears or keeps on the back, with the kinds of items it sits on."""
        gear = hero.equipment
        found: dict[str, set[str]] = {}
        for key in (*gear.slots.values(), *gear.spare.values()) if gear else ():
            if trait := self._traits.of(key):
                found.setdefault(trait, set()).add(self._content.item(key).kind)
        return found

    def _is_awakened(self, key: str) -> bool:
        return self._content.item(key).rank == AWAKENED or bool(self._traits.of(key))
