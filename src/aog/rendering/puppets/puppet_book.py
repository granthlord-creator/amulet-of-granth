"""
Classes or Structs:
    PuppetBook: Makes the puppets and keeps their finished pictures.

Purpose:
    A pose is drawn once and then used for every figure that looks the same.
    The hero's puppet is built from the gear that is worn, so every item moves without a new
    drawing.
    Old pictures are forgotten, so the memory stays small.

Description:
    PuppetBook is a Factory with two least-recently-used caches, one for heroes and one for
    pictures.
    Monsters are cut along their BodyPlan, and the hero along fixed boxes, because all heroes
    share one shape.
    It works on the main thread only, like everything that touches surfaces.
"""

from __future__ import annotations

from collections import OrderedDict


from aog.core.types import Color
from aog.rendering.puppets.bodies import BODIES, HERO
from aog.rendering.puppets.constants import (
    ARM_LEFT,
    ARM_RIGHT,
    CAPE,
    HAND,
    HEAD,
    LEG_LEFT,
    LEG_RIGHT,
    MAX_FRAMES,
    MAX_HEROES,
    SHIELD,
)
from aog.rendering.puppets.part_cutter import Cut, PartCutter
from aog.rendering.puppets.performance import Performance
from aog.rendering.puppets.plan_book import PlanBook
from aog.rendering.puppets.puppet import Puppet
from aog.rendering.puppets.puppet_pose import PuppetPose
from aog.rendering.puppets.sprite_look import SpriteLook
from aog.rendering.sprites.art_sheet import ArtSheet
from aog.rendering.sprites.hero_painter import HeroPainter

HERO_FOOT, MONSTER_FOOT = (8, 15), (16, 31)
HERO_CUTS: tuple[Cut, ...] = (
    (LEG_LEFT, ((3, 13, 7, 15),), None, False),
    (LEG_RIGHT, ((8, 13, 12, 15),), None, False),
    (ARM_LEFT, ((0, 10, 3, 12),), (3, 10), False),
    (ARM_RIGHT, ((12, 10, 15, 12),), (12, 10), False),
    (HEAD, ((0, 0, 15, 8),), (7, 8), False),
)
SWORD_HAND, SHIELD_HAND = (13, 12), (3, 11)
HeroKey = tuple[tuple[tuple[str, str], ...], Color, Color]


class PuppetBook:
    def __init__(self, heroes: HeroPainter, monsters: ArtSheet) -> None:
        self._heroes, self._sheet = heroes, monsters
        self._plans = PlanBook.shared()
        self._monsters: dict[str, Puppet] = {}
        self._dressed: OrderedDict[HeroKey, Puppet] = OrderedDict()
        self._frames: OrderedDict[tuple[Puppet, PuppetPose, int], SpriteLook] = OrderedDict()

    def monster(self, kind: str, act: Performance, clock: float) -> SpriteLook | None:
        """The monster as it looks right now, or nothing when it has no moving parts."""
        plan = self._plans.of(kind)
        if plan is None:
            return None
        if kind not in self._monsters:
            drawn = self._sheet.cell(kind)
            bare = PartCutter.without_outline(drawn)
            puppet = Puppet(PartCutter.cut(bare, MONSTER_FOOT, plan.cuts))
            puppet.ink(PartCutter.place(kind, drawn, MONSTER_FOOT, None).picture)
            self._monsters[kind] = puppet
        return self._frame(self._monsters[kind], plan.body.show(act, clock), act.facing)

    def hero(
        self,
        equipment: dict[str, str],
        tunic: Color,
        skin: Color,
        act: Performance,
        clock: float,
    ) -> SpriteLook:
        key = (tuple(sorted(equipment.items())), tunic, skin)
        if key not in self._dressed:
            self._dressed[key] = self._dress(equipment, tunic, skin)
            if len(self._dressed) > MAX_HEROES:
                self._dressed.popitem(last=False)
        self._dressed.move_to_end(key)
        return self._frame(self._dressed[key], BODIES[HERO].show(act, clock), act.facing)

    def _dress(self, equipment: dict[str, str], tunic: Color, skin: Color) -> Puppet:
        layers = self._heroes.layers(equipment, tunic, skin)
        parts = [*PartCutter.cut(layers.figure, HERO_FOOT, HERO_CUTS)]
        for name, picture, pivot in (
            (CAPE, layers.cape, None),
            (SHIELD, layers.off_hand, SHIELD_HAND),
            (HAND, layers.main_hand, SWORD_HAND),
        ):
            parts.append(PartCutter.place(name, picture, HERO_FOOT, pivot))
        return Puppet(parts)

    def _frame(self, puppet: Puppet, pose: PuppetPose, facing: int) -> SpriteLook:
        key = (puppet, pose, facing)
        look = self._frames.get(key)
        if look is None:
            look = self._frames[key] = puppet.draw(pose, facing)
            if len(self._frames) > MAX_FRAMES:
                self._frames.popitem(last=False)
        self._frames.move_to_end(key)
        return look
