"""
Classes or Structs:
    JealousyLines: Says when a Jealous weapon gives nothing, and which item is to blame.

Purpose:
    This module explains the one trait that other gear can switch off.
    Players wore a Jealous weapon with other Awakened gear and thought that it was broken.
    The tooltip now names the rival, so the choice between the two is clear.

Description:
    JealousyLines looks at the worn gear, or at the gear the hero would wear with the item.
    WornModifiers decides what counts as Awakened, so this text always follows the real rule.
    It returns tooltip lines and never draws or changes anything.
"""

from __future__ import annotations

from aog.content.modifier_keys import JEALOUS
from aog.ecs.world import World
from aog.systems.game_rules import GameRules
from aog.systems.traits.worn_modifiers import WornModifiers
from aog.ui.theme.constants import LOSS
from aog.ui.tooltip import Line


class JealousyLines:
    @staticmethod
    def of(world: World, rules: GameRules, key: str, worn: bool = False) -> list[Line]:
        """A warning for a Jealous item, or nothing when its bonus counts."""
        if JEALOUS not in rules.content.item(key).mods:
            return []
        wearer = world.player
        worn = worn and key in wearer.equipment.slots.values()
        if not worn:
            wearer = rules.preview.wearing(*rules.preview.carrying(world.player, key))
        if wearer is None or wearer.equipment is None:
            return []
        rivals = WornModifiers(rules.content).awakened(wearer.equipment.slots)
        rivals.remove(key)
        if not rivals:
            return []
        names = " and ".join(rules.naming.name(world, rival) for rival in rivals)
        verb = "are" if len(rivals) > 1 else "is"
        start = "Its bonus is off" if worn else "Its bonus would be off"
        return [(f"{start}: {names} {verb} Awakened too.", LOSS)]
