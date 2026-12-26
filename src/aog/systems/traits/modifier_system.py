"""
Classes or Structs:
    ModifierSystem: Gathers a character's race, class, talent and perk modifiers into one table.

Purpose:
    This module is the single place that knows where a character's modifiers come from.
    Stats, combat, items, time and floors all ask it instead of reading templates themselves.
    Adding a new modifier source later only changes this file.

Description:
    ModifierSystem implements the Composite pattern over the race, class, talent and perk sources.
    It reads the ContentRegistry and the player's ProgressionComponent and sums their tables.
    Monsters have no progression, so they get an empty Modifiers table.
"""

from __future__ import annotations

from collections.abc import Mapping

from aog.content.content_registry import ContentRegistry
from aog.content.perk_template import PerkTemplate
from aog.content.player_class_template import PlayerClassTemplate
from aog.content.race_template import RaceTemplate
from aog.content.talent_template import TalentTemplate
from aog.ecs.entity import Entity
from aog.systems.traits.modifiers import Modifiers

NO_MODIFIERS = Modifiers()


class ModifierSystem:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def of(self, entity: Entity) -> Modifiers:
        progression = entity.progression
        if progression is None:
            return NO_MODIFIERS
        sources: list[Mapping[str, int]] = [
            self.race(entity).mods,
            self.player_class(entity).mods,
        ]
        sources += [self._content.perks[key].mods for key in progression.perks]
        sources += [talent.mods for talent in self.talents(entity)]
        sources.append(self._worn(entity))
        return Modifiers.sum_of(sources)

    def _worn(self, entity: Entity) -> dict[str, int]:
        """Traits of worn items; wearing the same trait twice does nothing extra."""
        worn: dict[str, int] = {}
        slots = entity.equipment.slots.values() if entity.equipment is not None else ()
        for key in slots:
            for name, value in self._content.item(key).mods.items():
                worn[name] = max(value, worn.get(name, 0))
        return worn

    def race(self, entity: Entity) -> RaceTemplate:
        assert entity.progression is not None
        return self._content.races[entity.progression.race_key]

    def player_class(self, entity: Entity) -> PlayerClassTemplate:
        assert entity.progression is not None
        return self._content.classes[entity.progression.class_key]

    def perks(self, entity: Entity) -> list[PerkTemplate]:
        assert entity.progression is not None
        return [self._content.perks[key] for key in entity.progression.perks]

    def ability_keys(self, entity: Entity) -> tuple[str, ...]:
        """The abilities of the class and those learned later, in hotbar order."""
        if entity.progression is None:
            return ()
        learned = tuple(talent.key for talent in self.talents(entity) if talent.ability)
        return self.player_class(entity).abilities + learned

    def talents(self, entity: Entity) -> tuple[TalentTemplate, ...]:
        """What the hero has picked on the class path so far."""
        progression = entity.progression
        if progression is None or not progression.talents:
            return ()
        return self._content.path(progression.class_key).learned(progression.talents)
