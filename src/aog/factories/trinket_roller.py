"""
Classes or Structs:
    TrinketRoller: Rolls the rank, stats, resistances and traits of small gear.

Purpose:
    This module decides which ring, amulet, cape or belt a hero finds.
    None of them is ever plain, so each find is at least Magic.
    Legendary ones stay rare, because their many stats beat everything else.

Description:
    TrinketRoller is a Factory over the TrinketCatalog that returns finished item keys.
    The tier comes from the caller, which uses the same floor odds as for materials.
    Every roll takes an explicit random stream, which keeps generation deterministic.
"""

from __future__ import annotations

import random

from aog.content.constants import OPPOSITES, RESIST_NAMES, STATS
from aog.content.trinket_catalog import Span, TrinketCatalog, TrinketKind
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, TrinketKey
from aog.factories.legend_namer import LegendNamer
from aog.factories.trait_picker import TraitPicker

Roll = tuple[str, int]


class TrinketRoller:
    def __init__(self, catalog: TrinketCatalog) -> None:
        self._catalog = catalog
        self._kinds = tuple(catalog.kinds.values())

    def roll(self, branch: str, tier: int, rng: random.Random) -> str:
        """The key of a random piece; branches without odds of their own use the last ones."""
        kind = rng.choices(self._kinds, [k.weight for k in self._kinds])[0]
        tables = self._catalog.rank_odds
        odds = tables.get(branch) or list(tables.values())[-1]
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
        if rank == LEGENDARY:
            name = LegendNamer.name(rng)
            return TrinketKey(kind.kind, rank, tier, self.legend_rolls(kind.stats, tier, rng), name)
        stat = self.stat(kind, tier, rng)
        if rank == AWAKENED:
            trait = TraitPicker.for_trinket(self._catalog.traits_of(kind.kind), rng)
            return TrinketKey(kind.kind, rank, tier, (stat,), trait.key)
        element, size = self.element(branch, rng), self._catalog.resistance[tier - 1]
        resists: tuple[Roll, ...] = ((element, size),)
        if kind.kind == "ring" and rng.random() * 100 < self._catalog.opposed_pct:
            resists = ((element, 2 * size), (OPPOSITES[element], -size))
        return TrinketKey(kind.kind, MAGIC, tier, (*resists, stat))

    def stat(self, kind: TrinketKind, tier: int, rng: random.Random) -> Roll:
        """The one stat of a Magic or Awakened piece."""
        return self._stat(rng.choice(kind.stats), tier, self._catalog.attribute, rng)

    def legend_rolls(
        self, pool: tuple[str, ...], tier: int, rng: random.Random
    ) -> tuple[Roll, ...]:
        """Several different stats, of which a good part are resistances."""
        table = self._catalog.legendary
        stats, resists = list(pool), list(RESIST_NAMES)
        rolls: list[Roll] = []
        flawed = rng.random() * 100 < table.flawed_pct
        for _ in range(table.rolls[tier - 1] + flawed):
            resisting = rng.random() < table.resistance_share
            if resists and (resisting or not stats):
                element = resists.pop(rng.randrange(len(resists)))
                rolls.append((element, rng.randint(*table.resistance[tier - 1])))
            else:
                name = stats.pop(rng.randrange(len(stats)))
                rolls.append(self._stat(name, tier, table.attribute, rng))
        if flawed:
            rolls.append(self._flaw([s for s in stats if s in STATS], resists, tier, rng))
        return tuple(sorted(rolls, key=lambda roll: roll[0] in RESIST_NAMES))

    def _flaw(
        self, stats: list[str], resists: list[str], tier: int, rng: random.Random
    ) -> Roll:
        """The bad side of a flawed Legendary: a weakness or a lower attribute."""
        table, name = self._catalog.legendary, rng.choice([*stats, *resists])
        spans = table.resistance if name in RESIST_NAMES else table.attribute
        return name, -rng.randint(*spans[tier - 1])

    def _stat(
        self, name: str, tier: int, attribute: tuple[Span, ...], rng: random.Random
    ) -> Roll:
        sizes = self._catalog.extras.get(name)
        return name, sizes[tier - 1] if sizes else rng.randint(*attribute[tier - 1])
