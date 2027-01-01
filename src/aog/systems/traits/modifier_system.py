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
from aog.content.god_template import GodTemplate
from aog.content.perk_template import PerkTemplate
from aog.content.player_class_template import PlayerClassTemplate
from aog.content.race_template import RaceTemplate
from aog.content.talent_template import TalentTemplate
from aog.ecs.entity import Entity
from aog.systems.faith.constants import LAST_FAVOUR, PASSIVE_FAVOUR
from aog.systems.faith.power_muddle import PowerMuddle
from aog.systems.traits.modifiers import Modifiers
from aog.systems.traits.worn_modifiers import WornModifiers

NO_MODIFIERS = Modifiers()


class ModifierSystem:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self._gear = WornModifiers(content)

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
        god = self.blessing(entity)
        if god is not None:
            sources.append(god.mods)
            if god.last is not None and entity.faith.favour >= LAST_FAVOUR:
                sources.append(god.last.mods)
        sources.append(self._gear.of(entity))
        return Modifiers.sum_of(sources)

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
        """The abilities of the class, those learned later and a god's, in hotbar order."""
        if entity.progression is None:
            return ()
        return PowerMuddle.apply(entity, self.class_ability_keys(entity) + self.divine(entity))

    def class_ability_keys(self, entity: Entity) -> tuple[str, ...]:
        """The abilities that the hero owes to nobody."""
        learned = tuple(talent.key for talent in self.talents(entity) if talent.ability)
        return self.player_class(entity).abilities + learned

    def blessing(self, entity: Entity) -> GodTemplate | None:
        """The god whose passive gift the hero has right now."""
        faith = entity.faith
        if faith is None or faith.favour < PASSIVE_FAVOUR:
            return None
        return self._content.gods.get(faith.god)

    def divine(self, entity: Entity) -> tuple[str, ...]:
        """The abilities that the hero's god lends them at their Favour."""
        faith = entity.faith
        god = self._content.gods.get(faith.god) if faith is not None else None
        powers = god.powers if god is not None else ()
        return tuple(p.ability for p in powers if faith.favour >= p.favour)

    def talents(self, entity: Entity) -> tuple[TalentTemplate, ...]:
        """What the hero has picked on the class path so far."""
        progression = entity.progression
        if progression is None or not progression.talents:
            return ()
        return self._content.path(progression.class_key).learned(progression.talents)
