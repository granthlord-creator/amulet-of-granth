"""
Classes or Structs:
    SpellLearning: Teaches spells and checks what a duo spell needs first.

Purpose:
    This module decides when a character may learn a spell.
    Duo tomes need a known spell of each of their two schools before they can be read.
    Nothing teaches a duo for free, because these spells are meant to be rare finds.

Description:
    SpellLearning reads spell templates from the ContentRegistry and writes the SpellbookComponent.
    A problem comes back as a sentence for the player, and None means the way is free.
    Every check is pure, so replays teach the same spells on the same turn.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.elements.constants import FORBIDDEN_SCHOOLS
from aog.systems.spells.constants import SCHOOL_NAMES
from aog.systems.traits.modifier_system import ModifierSystem


class SpellLearning:
    def __init__(self, content: ContentRegistry, modifiers: ModifierSystem) -> None:
        self._content = content
        self._modifiers = modifiers

    def problem(self, player: Entity, key: str) -> str | None:
        """Why the player cannot learn this spell now, or None when they can."""
        template = self._content.spells.get(key)
        book = player.spellbook
        if template is None or book is None or template.monster_only:
            return "The writing makes no sense to you."
        if book.knows(key):
            return f"You already know {template.name}."
        dark = FORBIDDEN_SCHOOLS & set(template.schools)
        if dark and self._modifiers.of(player).has(mk.NO_DARK_SPELLS):
            return "Blood and poison would spoil your elements."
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
        return True

    def _knows_school(self, player: Entity, school: str) -> bool:
        book = player.spellbook
        spells = self._content.spells
        return book is not None and any(
            school in spells[k].schools for k in book.known if k in spells
        )
