"""
Classes or Structs:
    PathStep: One level at which a class learns something, with the options to pick from.
    ClassPath: All steps of one class, from the lowest level to the highest.

Purpose:
    This module answers what a hero of a class learns, and when.
    The next open pick follows from the level and the talents alone, so nothing has to be stored.
    A hero from an older save therefore gets every missed pick by itself, one after the other.

Description:
    Both are frozen slotted dataclasses built by the ClassPathLoader.
    A step is done as soon as the hero owns enough of its options, which is one unless it says so.
    A step that needs another talent never opens for a hero without it.
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass, replace

from aog.content.talent_template import TalentTemplate


@dataclass(frozen=True, slots=True)
class PathStep:
    level: int
    options: tuple[TalentTemplate, ...]
    title: str = ""
    picks: int = 1
    needs: str = ""
    echo: bool = False

    @property
    def teaches_ability(self) -> bool:
        """Whether this step fills a new place on the hotbar."""
        return all(option.ability for option in self.options)

    def option(self, key: str) -> TalentTemplate | None:
        return next((option for option in self.options if option.key == key), None)

    def done(self, owned: Collection[str]) -> bool:
        """Whether the hero has picked enough here, or never has to."""
        if self.needs and self.needs not in owned:
            return True
        return sum(option.key in owned for option in self.options) >= self.picks

    def without(self, owned: Collection[str]) -> PathStep:
        """The step with only those options that the hero does not have yet."""
        return replace(self, options=tuple(o for o in self.options if o.key not in owned))


@dataclass(frozen=True, slots=True)
class ClassPath:
    steps: tuple[PathStep, ...] = ()

    def pending(self, level: int, owned: Collection[str]) -> PathStep | None:
        """The lowest step the hero has reached without picking anything."""
        steps = (s for s in self.steps if s.level <= level and not s.done(owned))
        return next((step.without(owned) for step in steps), None)

    def learned(self, owned: Collection[str]) -> tuple[TalentTemplate, ...]:
        """The talents the hero has, in the order of the path."""
        found = {o.key: o for step in self.steps for o in step.options if o.key in owned}
        return tuple(found.values())

    def closed_places(self, owned: Collection[str]) -> tuple[PathStep, ...]:
        """Steps that will bring a new ability but have not been picked yet."""
        return tuple(s for s in self.steps if s.teaches_ability and not s.done(owned))


NO_PATH = ClassPath()
