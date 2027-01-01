"""
Classes or Structs:
    AuraRenderer: Draws the blessings that surround the hero for several turns.

Purpose:
    Aegis, Flowing Water and Rampage last longer than the moment they are used.
    A small looping aura reminds the player that they are still working.
    It disappears on the turn the blessing ends.

Description:
    AuraRenderer reads the hero's buffs and craft and never changes them.
    The floor part is drawn before the creatures and the other part after them.
    While the opening of the ability still plays, the aura waits for its turn.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.effects.divine_art import DIVINE_AURAS, LENT_ART
from aog.effects.vfx.constants import ART_FPS, AURA
from aog.rendering.constants import TILE
from aog.rendering.vfx.frame_book import FrameBook
from aog.rendering.vfx.wall_clipper import WallClipper
from aog.rendering.visual_tracker import VisualTracker

if TYPE_CHECKING:
    from aog.effects.vfx.effect_stage import EffectStage

AEGIS = "aegis"
AURA_BUFFS = ("rampage", "flowing_water", *DIVINE_AURAS)


class AuraRenderer:
    def __init__(self, frames: FrameBook, walls: WallClipper) -> None:
        self._frames = frames
        self._walls = walls

    @staticmethod
    def worn(hero: Entity) -> tuple[str, ...]:
        keys = [LENT_ART.get(key, key) for key in AURA_BUFFS if key in hero.status.buffs]
        if hero.craft is not None and hero.craft.aegis_up:
            keys.append(AEGIS)
        return tuple(keys)

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        stage: EffectStage,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
        layer: str,
    ) -> None:
        hero = world.player
        visual = visuals.get(hero.eid)
        if visual is None:
            return
        x = (visual.px + 0.5) * TILE + visual.ox
        y = (visual.py + 0.5) * TILE + visual.oy
        for key in self.worn(hero):
            sheet = stage.book.get(key)
            if sheet is None or stage.showing(key, (x, y), TILE * 2):
                continue
            for track in sheet.of(AURA):
                if track.layer == layer:
                    index = int(clock * ART_FPS) % track.frames
                    image, (ox, oy) = self._frames.frame(track, index)
                    corner, tile = (x + ox, y + oy), (int(x // TILE), int(y // TILE))
                    self._walls.blit(
                        screen, world.game_map, image, corner, (tile,), layer, offset
                    )
