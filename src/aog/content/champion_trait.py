"""
Classes or Structs:
    ChampionTrait: One modifier or power that a Champion can carry.

Purpose:
    This module describes the traits that turn a normal monster into a Champion.
    Names and short explanations live in data, so the player reads what the rules use.
    Limits on who may carry a trait keep pointless and unfair mixes out of the game.

Description:
    ChampionTrait is a frozen slotted dataclass, so it can be shared between threads.
    The fits method checks the floor, the pack, the way of fighting and barred monsters.
    Clashes name traits of the other list that never come together with this one.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.content.constants import HELPER, SHOOTER
from aog.content.monster_template import MonsterTemplate


@dataclass(frozen=True, slots=True)
class ChampionTrait:
    key: str
    name: str
    min_floor: int
    desc: str
    weight: int = 2
    melee_only: bool = False
    needs_pack: bool = False
    clashes: tuple[str, ...] = field(default=())
    barred: tuple[str, ...] = field(default=())

    def fits(self, monster: MonsterTemplate, floor: int, in_pack: bool) -> bool:
        distant = bool(monster.spells) or bool({SHOOTER, HELPER} & set(monster.behaviours))
        return (
            floor >= self.min_floor
            and monster.key not in self.barred
            and not (self.melee_only and distant)
            and not (self.needs_pack and not in_pack)
        )
