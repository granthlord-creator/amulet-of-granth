"""
Classes or Structs:
    FloorTheme: Frozen choice of a full theme or a themed area for one floor.
    ThemePlanner: Decides which floors of a run are themed and which hold a themed area.

Purpose:
    This module makes about one floor in five a place of its own.
    About a third of the other floors get a small themed part instead.
    No theme fills two floors of a run, and themed floors never lie next to each other.

Description:
    ThemePlanner is a Strategy like ScenePlanner and plans a whole branch at once.
    It uses its own derived random stream, so the plan is the same whenever it is asked for.
    Boss floors and the very first floor of a run always stay plain.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry
from aog.content.floor_spec import WeightedKey
from aog.content.theme_template import ThemeMember, ThemeTemplate

FULL_SHARE, AREA_SHARE = 5, 3
PACKS = (1, 2)
TRIES = 40


@dataclass(frozen=True, slots=True)
class FloorTheme:
    full: ThemeTemplate | None = None
    area: ThemeTemplate | None = None


class ThemePlanner:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def plan(self, seed: int, floor: int) -> dict[int, FloorTheme]:
        """The themes of the branch that holds this floor; floors without one are left out."""
        content = self._content
        branch = content.biome_of(floor).branch
        numbers = content.branch_floors(floor)
        plain = [n for n in numbers if not content.floors[n - 1].boss]
        rng = derive_rng(seed, f"themes:{branch}")
        full = self._full_floors(branch, numbers.start, plain, rng)
        rest = [n for n in plain if n not in full and n > 1]
        goal = round((len(plain) - len(full)) / AREA_SHARE)
        areas: dict[int, ThemeTemplate] = {}
        seen = [theme.key for theme in full.values()]
        rng.shuffle(rest)
        for number in rest:
            place = number - numbers.start + 1
            pool = [t for t in content.themes.values() if t.fits(branch, place)]
            if len(areas) == goal:
                break
            if pool:
                # A theme the hero hasn't met on this way yet comes first.
                least = min(seen.count(t.key) for t in pool)
                areas[number] = rng.choice([t for t in pool if seen.count(t.key) == least])
                seen.append(areas[number].key)
        return {n: FloorTheme(full.get(n), areas.get(n)) for n in sorted({*full, *areas})}

    def _full_floors(
        self, branch: str, first: int, plain: list[int], rng: random.Random
    ) -> dict[int, ThemeTemplate]:
        """Draw floors and themes together, and start again when the draw runs dry."""
        goal, best = round(len(plain) / FULL_SHARE), {}
        for _ in range(TRIES):
            chosen: dict[int, ThemeTemplate] = {}
            themes = [t for t in self._content.themes.values() if t.branch == branch]
            rng.shuffle(themes)
            for theme in themes[:goal]:
                pool = [
                    n
                    for n in plain
                    if n > 1
                    and theme.fits(branch, n - first + 1)
                    and not {n - 1, n, n + 1} & chosen.keys()
                ]
                if pool:
                    chosen[rng.choice(pool)] = theme
            if len(chosen) > len(best):
                best = chosen
            if len(best) == goal:
                break
        return best

    def monsters(self, theme: ThemeTemplate, floor: int) -> tuple[WeightedKey, ...]:
        """The ordinary inhabitants of a fully themed floor."""
        met = self._met(theme.monsters, floor)
        return tuple(WeightedKey(m.key, m.weight) for m in met)

    def packs(self, theme: ThemeTemplate, floor: int, rng: random.Random) -> list[str]:
        """One or two special groups for a fully themed floor."""
        keys = [m.key for m in self._met(theme.packs, floor)]
        return rng.sample(keys, min(rng.randint(*PACKS), len(keys)))

    def area_group(
        self, theme: ThemeTemplate, floor: int, rng: random.Random
    ) -> tuple[str, ...]:
        """The monsters that hold a themed area."""
        key = rng.choice(self._met(theme.area, floor)).key
        return self._content.group_members(key)

    def kinds(self, theme: ThemeTemplate) -> frozenset[str]:
        """Every kind of monster that belongs to the theme."""
        members = (*theme.monsters, *theme.packs, *theme.area)
        return frozenset(k for m in members for k in self._content.group_members(m.key))

    def _met(self, members: tuple[ThemeMember, ...], floor: int) -> list[ThemeMember]:
        number = floor - self._content.branch_floors(floor).start + 1
        return [m for m in members if m.min_floor <= number]
