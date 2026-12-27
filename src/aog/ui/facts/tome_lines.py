"""
Classes or Structs:
    TomeLines: Shows what a spell tome would teach the hero.

Purpose:
    This module adds the numbers of the spell to the tooltip of its tome.
    A tome is a choice, and nobody can choose without knowing damage and price.
    The lines are the same as on the hotbar, so tome and spell are easy to compare.

Description:
    TomeLines is a stateless helper for tooltips in the bag and on the floor.
    The numbers go between the description and the closing line about how to read it.
    An unknown item and an item that teaches nothing keep their lines.
"""

from __future__ import annotations

from aog.ecs.world import World
from aog.systems.game_rules import GameRules
from aog.ui.facts.skill_lines import SkillLines
from aog.ui.tooltip import Line


class TomeLines:
    @staticmethod
    def add(world: World, rules: GameRules, key: str, lines: list[Line]) -> list[Line]:
        spell = rules.content.item(key).teaches
        if not spell or not rules.naming.is_known(world, key):
            return lines
        return [*lines[:-1], *SkillLines.spell(world, rules, spell), lines[-1]]
