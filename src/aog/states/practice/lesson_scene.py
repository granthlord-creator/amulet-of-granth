"""
Classes or Structs:
    LessonScene: The running practice game as the lessons see it.

Purpose:
    This module gives every lesson the same view of the game.
    Lessons watch what happens and never send commands themselves.
    Shortcuts for the hero and the room's monsters keep the lessons short.

Description:
    LessonScene is a slotted dataclass that bundles the session, the controls and the panels.
    The guide raises the room number when the hero walks into the next room.
    It lives on the main thread, like everything it refers to.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.practice_plan import PracticePlan
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.states.playing.game_session import GameSession
from aog.states.playing.player_controller import PlayerController
from aog.ui.hotbar import Hotbar
from aog.ui.inventory.inventory_controller import InventoryController


@dataclass(slots=True)
class LessonScene:
    session: GameSession
    controller: PlayerController
    inventory: InventoryController
    hotbar: Hotbar
    plan: PracticePlan
    room: int = -1

    @property
    def world(self) -> World:
        return self.session.world

    @property
    def here(self) -> Point:
        return self.world.hero.position.point

    def foes(self) -> list[Entity]:
        """The living monsters of this room, the nearest first."""
        eids, hero = self.plan.foes(self.room), self.world.hero.position
        foes = [m for m in self.world.monsters() if m.eid in eids]
        return sorted(foes, key=lambda m: (m.position.distance_to(hero), m.eid))

    @property
    def middle(self) -> Point:
        return self.plan.rooms[self.room].middle

    def nearest_seen(self) -> Entity | None:
        return next((m for m in self.foes() if self.world.spotted(m)), None)
