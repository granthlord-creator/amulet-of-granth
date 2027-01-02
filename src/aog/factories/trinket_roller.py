"""
Classes or Structs:
    TrinketRoller: Rolls the rank, stats, resistances and traits of small gear.

Purpose:
    This module decides which ring, amulet, cape or belt a hero finds.
    Every one is made of a gem or a hide, and all of those are equally common.
    Legendary ones stay rare, because their many stats beat everything else.

Description:
    TrinketRoller is a Factory over the TrinketCatalog that returns finished item keys.
    The tier comes from the caller, which uses the same floor odds as for materials.
    Every roll takes an explicit random stream, which keeps generation deterministic.
"""

from __future__ import annotations

import random
from collections.abc import Mapping

from aog.content.constants import OPPOSITES, RESIST_NAMES, STATS
from aog.content.trinket_catalog import Span, TrinketCatalog, TrinketKind
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, PLAIN, TrinketKey
from aog.factories.legend_namer import LegendNamer
from aog.factories.trait_picker import TraitPicker

Roll = tuple[str, int]


class TrinketRoller:
    def __init__(self, catalog: TrinketCatalog) -> None:
        self._catalog = catalog
        self._kinds = tuple(catalog.kinds.values())

    def roll(self, branch: str, tier: int, rng: random.Random) -> str:
        """The key of a random piece; branches without odds of their own use the last ones."""
        tables = self._catalog.rank_odds
        odds = tables.get(branch) or list(tables.values())[-1]
        return self._of_odds(odds, branch, tier, rng)

    def champion(self, branch: str, tier: int, rng: random.Random) -> str:
        """What a Champion carries, which is never plain."""
        return self._of_odds(self._catalog.champion_odds, branch, tier, rng)

    def _of_odds(
        self, odds: Mapping[str, int], branch: str, tier: int, rng: random.Random
    ) -> str:
        kind = rng.choices(self._kinds, [k.weight for k in self._kinds])[0]
        rank = rng.choices(list(odds), list(odds.values()))[0]
        return self.of_rank(kind, rank, tier, rng, branch).text

    def element(self, branch: str, rng: random.Random) -> str:
        """The element of a Magic item; some branches favour one."""
        for name, pct in self._catalog.favoured.get(branch, {}).items():
            if rng.random() * 100 < pct:
                return name
            return rng.choice([other for other in RESIST_NAMES if other != name])
        return rng.choice(tuple(RESIST_NAMES))

    def of_rank(
        self, kind: TrinketKind, rank: str, tier: int, rng: random.Random, branch: str = ""
    ) -> TrinketKey:
        material = rng.choice(self._catalog.materials_of(kind.kind))
        made = f"{material.key}_{kind.kind}"
        if rank == PLAIN:
            return TrinketKey(made, PLAIN, tier)
        if rank == LEGENDARY:
            name = LegendNamer.name(rng)
            return TrinketKey(made, rank, tier, self.legend_rolls(kind.stats, tier, rng), name)
        if rank == AWAKENED:
            trait = TraitPicker.for_trinket(self._catalog.traits_of(kind.kind), rng)
            rolls = self.awakened_rolls(kind.stats, tier, rng, branch)
            return TrinketKey(made, rank, tier, rolls, trait.key)
        stat = self.stat(kind, tier, rng)
        element, size = self.element(branch, rng), self._catalog.resistance[tier - 1]
        resists: tuple[Roll, ...] = ((element, size),)
        if kind.kind == "ring" and rng.random() * 100 < self._catalog.opposed_pct:
            resists = ((element, 2 * size), (OPPOSITES[element], -size))
        return TrinketKey(made, MAGIC, tier, (*resists, stat))

    def with_trait(self, trait: str, tier: int, rng: random.Random, branch: str = "") -> str:
        """An Awakened piece with exactly this trait, and random stats as usual."""
        kind = self._catalog.kinds[self._catalog.traits[trait].kind]
        material = rng.choice(self._catalog.materials_of(kind.kind))
        rolls = self.awakened_rolls(kind.stats, tier, rng, branch)
        return TrinketKey(f"{material.key}_{kind.kind}", AWAKENED, tier, rolls, trait).text

    def stat(self, kind: TrinketKind, tier: int, rng: random.Random) -> Roll:
        """The one stat of a Magic piece."""
        return self._stat(self._draw(dict(kind.stats), rng), tier, self._catalog.attribute, rng)

    def awakened_rolls(
        self, pool: Mapping[str, int], tier: int, rng: random.Random, branch: str = ""
    ) -> tuple[Roll, ...]:
        """The random stats beside a trait; now and then the last one is a resistance."""
        table, stats = self._catalog.awakened, dict(pool)
        resisting = rng.random() * 100 < table.resistance_pct
        rolls = [
            self._stat(self._draw(stats, rng), tier, self._catalog.attribute, rng)
            for _ in range(table.rolls - resisting)
        ]
        if resisting:
            span = self._catalog.legendary.resistance[tier - 1]
            rolls.append((self.element(branch, rng), rng.randint(*span)))
        return tuple(rolls)

    @staticmethod
    def _draw(stats: dict[str, int], rng: random.Random) -> str:
        """Take one stat out of the pool; heavier ones come up more often."""
        name = rng.choices(list(stats), list(stats.values()))[0]
        del stats[name]
        return name

    def legend_rolls(
        self, pool: Mapping[str, int], tier: int, rng: random.Random
    ) -> tuple[Roll, ...]:
        """Several different stats, of which a good part are resistances."""
        table = self._catalog.legendary
        stats, resists = dict(pool), list(RESIST_NAMES)
        rolls: list[Roll] = []
        flawed = rng.random() * 100 < table.flawed_pct
        flaw = self._flaw(stats, resists, tier, rng) if flawed else None
        for _ in range(table.rolls[tier - 1] + flawed):
            resisting = rng.random() < table.resistance_share
            if resists and (resisting or not stats):
                element = resists.pop(rng.randrange(len(resists)))
                rolls.append((element, rng.randint(*table.resistance[tier - 1])))
            else:
                name = self._draw(stats, rng)
                rolls.append(self._stat(name, tier, table.attribute, rng))
        if flaw is not None:
            rolls.append(flaw)
        return tuple(sorted(rolls, key=lambda roll: roll[0] in RESIST_NAMES))

    def _flaw(
        self, stats: dict[str, int], resists: list[str], tier: int, rng: random.Random
    ) -> Roll:
        """The bad side of a flawed Legendary: a weakness or a lower attribute.

        It leaves the pools first, because the good rolls can use up everything else.
        """
        table = self._catalog.legendary
        name = rng.choice([*(stat for stat in stats if stat in STATS), *resists])
        if name in stats:
            del stats[name]
        else:
            resists.remove(name)
        spans = table.resistance if name in RESIST_NAMES else table.attribute
        return name, -rng.randint(*spans[tier - 1])

    def _stat(
        self, name: str, tier: int, attribute: tuple[Span, ...], rng: random.Random
    ) -> Roll:
        sizes = self._catalog.extras.get(name)
        return name, sizes[tier - 1] if sizes else rng.randint(*attribute[tier - 1])
