"""
Classes or Structs:
    ShrugOff: Frees a hero from slows, roots and poison, and keeps new ones away.

Purpose:
    This module says what a Berserker can shake off and what they can't.
    Slows, stuns, roots and every kind of poison are on the list, but fire and bleeding are not.
    One list for both halves means that nothing removed can come straight back.

Description:
    ShrugOff is stateless and works on the StatusComponent of the hero.
    The ability calls free once, and the rules that harm the hero ask ignores before they do.
    While the shrug_off buff lasts, everything on the list has no effect.
"""

from __future__ import annotations

from aog.systems.faith.constants import OVATION
from aog.ecs.entity import Entity
from aog.systems.afflictions.poison_rules import POISONS

SHRUG_OFF = "shrug_off"
HELD_BUFFS = frozenset({"sloth", "rooted"})
HOLDS = HELD_BUFFS | {"slowed", "frozen", "grasped"}
SHRUGGED = HELD_BUFFS | POISONS | {"slowed", "frozen", "grasped"}


class ShrugOff:
    @staticmethod
    def free(player: Entity) -> None:
        status = player.status
        status.clear_poison()
        for key in HELD_BUFFS:
            status.buffs.pop(key, None)
        for kind in POISONS:
            status.dots.pop(kind, None)

    @staticmethod
    def ignores(player: Entity, key: str) -> bool:
        buffs = player.status.buffs
        return (SHRUG_OFF in buffs and key in SHRUGGED) or (OVATION in buffs and key in HOLDS)
