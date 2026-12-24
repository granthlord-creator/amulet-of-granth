"""
Classes or Structs:
    SpellLearning: Teaches spells, checks duo prerequisites and unlocks duo spells by mastery.

Purpose:
    This module decides when a character may learn a spell and what learning it leads to.
    Duo tomes need a known spell of each of their two schools before they can be read.
    Knowing enough spells of two schools also lets the character comprehend their duo unaided.

Description:
    SpellLearning reads spell templates from the ContentRegistry and writes the SpellbookComponent.
    After every lesson it checks each duo in spells json order against DUO_UNLOCK_KNOWN.
    The check is pure and ordered, so replays unlock the same duos on the same turn.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.spells.constants import DUO_UNLOCK_KNOWN, SCHOOL_NAMES


class SpellLearning:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def problem(self, player: Entity, key: str) -> str | None:
        """Why the player cannot learn this spell now, or None when they can."""
        template = self._content.spells.get(key)
        book = player.spellbook
        if template is None or book is None or template.monster_only or template.class_only:
            return "The writing makes no sense to you."
        if book.knows(key):
            return f"You already know {template.name}."
        missing = [s for s in template.schools if not self._knows_school(player, s)]
        if template.is_duo and missing:
            names = " and ".join(SCHOOL_NAMES[s] for s in template.schools)
            return f"You need to know a {names} spell to grasp {template.name}."
        return None

    def learn(self, world: World, player: Entity, key: str) -> bool:
        book = player.spellbook
        if book is None or not book.learn(key):
            return False
        world.log(f"You learn {self._content.spells[key].name}!")
        self.unlock_duos(world, player)
        return True

    def unlock_duos(self, world: World, player: Entity) -> list[str]:
        """Learn every duo whose two schools the player has mastered; returns the new keys."""
        book = player.spellbook
        if book is None:
            return []
        counts = self.school_counts(player)
        unlocked: list[str] = []
        for key, template in self._content.spells.items():
            if not template.is_duo or template.monster_only or book.knows(key):
                continue
            if all(counts.get(s, 0) >= DUO_UNLOCK_KNOWN for s in template.schools):
                book.learn(key)
                unlocked.append(key)
                world.log(f"You comprehend {template.name}!")
        return unlocked

    def school_counts(self, player: Entity) -> dict[str, int]:
        """How many single-school spells the player knows in each school."""
        counts: dict[str, int] = {}
        book = player.spellbook
        for key in book.known if book is not None else ():
            template = self._content.spells.get(key)
            if template is not None and not template.is_duo:
                for school in template.schools:
                    counts[school] = counts.get(school, 0) + 1
        return counts

    def _knows_school(self, player: Entity, school: str) -> bool:
        book = player.spellbook
        spells = self._content.spells
        return book is not None and any(
            school in spells[k].schools for k in book.known if k in spells
        )
