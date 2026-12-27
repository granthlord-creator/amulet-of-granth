"""
Classes or Structs:
    TalentSystem: Teaches heroes what they pick on their class path.

Purpose:
    This module is the one place that adds a talent to a hero.
    It also tells the interface which places on the hotbar are still closed.
    Every class uses the same rules, and only the data file differs.

Description:
    TalentSystem reads the ClassPath of the hero from the ContentRegistry.
    The open step is worked out from the level, so this system keeps no state.
    Talents take effect through the ModifierSystem and the AbilityRegistry.
"""

from __future__ import annotations

from aog.content.class_path import ClassPath, PathStep
from aog.content.content_registry import ContentRegistry
from aog.content.talent_template import TalentTemplate
from aog.ecs.entity import Entity
from aog.ecs.world import World


class TalentSystem:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def choose(self, world: World, key: str) -> bool:
        """Learn one option of the open step; False when it isn't on offer."""
        step, progression = world.open_step, world.hero.progression
        talent = step.option(key) if step is not None else None
        if talent is None or progression is None:
            return False
        progression.talents.append(key)
        world.log(f"You learn {talent.name}!")
        return True

    def closed_places(self, player: Entity) -> tuple[PathStep, ...]:
        """The places on the hotbar that a later level will fill."""
        progression = player.progression
        if progression is None:
            return ()
        return self._path(player).closed_places(progression.talents)

    def upgrades_of(self, player: Entity, ability: str) -> tuple[TalentTemplate, ...]:
        """The learned talents that make this ability better."""
        progression = player.progression
        if progression is None:
            return ()
        learned = self._path(player).learned(progression.talents)
        return tuple(talent for talent in learned if ability in talent.upgrades)

    def _path(self, player: Entity) -> ClassPath:
        assert player.progression is not None
        return self._content.path(player.progression.class_key)
