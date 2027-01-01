"""
Classes or Structs:
    World: Every piece of game state that a turn can change.

Purpose:
    This module is the single owner of the simulation's state.
    Rewind, peek and replay all work by copying or rebuilding this one object.
    It holds entities, the Echo, projectiles, zones, floors, items, time and randomness.

Description:
    World is a plain container with simple queries such as player, monsters and blocker_at.
    All randomness that affects play comes from its own seeded random stream.
    The clone method copies live state but shares maps, content and stored floors, which are
    replaced instead of changed.
"""

from __future__ import annotations

import random

import numpy as np

from aog.content.class_path import PathStep
from aog.content.constants import SLEEPING
from aog.content.content_registry import ContentRegistry
from aog.content.proper_names import ProperNames
from aog.core.constants import TICK
from aog.content.places import TEMPLE
from aog.core.types import Point
from aog.ecs.debug_flags import DebugFlags
from aog.ecs.echo_state import ECHO_EID, EchoState
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.ecs.fog_field import FogField
from aog.ecs.ground_zone import GroundZone
from aog.ecs.identification_book import IdentificationBook
from aog.ecs.message_log import MessageLog
from aog.ecs.projectile import Projectile
from aog.ecs.shop import Shop
from aog.ecs.state_copier import StateCopier
from aog.ecs.wound_book import WoundBook
from aog.world.game_map import GameMap


class World:
    """The whole mutable game state."""

    def __init__(self, content: ContentRegistry, seed: int, player: Entity) -> None:
        self.content = content
        self.seed = seed
        self.rng = random.Random(seed)
        self.time = 0
        self.tick_accumulator = 0
        self.ticks = 0
        self.kills = 0
        self.floor = 0
        self.won = False
        self.visited: set[int] = set()
        self.cooldowns: dict[str, int] = {}
        self.floor_counters: dict[str, int] = {}
        self.perk_offers: list[tuple[str, ...]] = []
        self.item_offers: list[tuple[str, ...]] = []
        self.stat_points = 0
        self.messages = MessageLog()
        self.wounds = WoundBook()
        self.identification = IdentificationBook()
        self.fog = FogField()
        self.entities: list[Entity] = [player]
        self.floor_items: dict[Point, str] = {}
        self.left_behind: set[tuple[int, Point]] = set()
        self.projectiles: list[Projectile] = []
        self.zones: list[GroundZone] = []
        self.next_effect_id = 1
        self.braziers: set[Point] = set()
        self.coffins: dict[Point, str] = {}
        self.altars: dict[Point, str] = {}
        self.shops: dict[Point, Shop] = {}
        self.portals: dict[Point, int] = {}
        self.gold = 0
        self.gold_piles: dict[Point, int] = {}
        self.floors: dict[int, FloorState] = {}
        self.game_map = GameMap(1, 1)
        self.visible = np.zeros((1, 1), dtype=bool)
        self.debug: DebugFlags | None = None
        self.echo: EchoState | None = None
        self.echo_aim: Point | None = None
        self.stand_in: Entity | None = None

    @property
    def turn(self) -> int:
        return self.time // TICK

    @property
    def hero(self) -> Entity:
        """The real player, even while their Echo stands in for them."""
        return self.entities[0]

    @property
    def player(self) -> Entity:
        """Whoever acts as the player right now: the hero, or the Echo inside an EchoScope."""
        return self.stand_in or self.entities[0]

    @property
    def depth(self) -> int:
        """The number of the floor, or of the one that a place outside hangs on."""
        outside = self.floor > self.content.last_floor
        return next(iter(self.portals.values()), 1) if outside else self.floor

    @property
    def in_temple(self) -> bool:
        return self.floor == TEMPLE

    @property
    def floor_state(self) -> FloorState:
        return self.floors[self.floor]

    @property
    def open_step(self) -> PathStep | None:
        """The step of the class path that waits for the hero's pick."""
        progression = self.hero.progression
        if progression is None:
            return None
        path = self.content.path(progression.class_key)
        return path.pending(progression.level, progression.talents)

    @property
    def choice_waiting(self) -> bool:
        """The player must raise a stat or pick a talent, perk or item before playing on."""
        waiting = self.stat_points > 0 or bool(self.perk_offers or self.item_offers)
        waiting = waiting or self.open_step is not None
        return waiting and self.player.alive and not self.won

    def monsters(self) -> list[Entity]:
        return [e for e in self.entities[1:] if e.alive]

    def party(self) -> list[Entity]:
        """Everyone alive that monsters fight: the hero and an active Echo."""
        shown = self.echo is not None and not self.echo.untouchable
        echo = [self.echo.body] if self.echo is not None and shown else []
        return [e for e in (self.hero, *echo) if e.alive]

    def actor(self, eid: int) -> Entity | None:
        """The owner of a projectile or zone; a faded Echo still counts."""
        if eid == ECHO_EID:
            return self.echo.body if self.echo is not None else None
        return next((e for e in self.entities if e.eid == eid), None)

    def entity(self, eid: int) -> Entity:
        if eid == ECHO_EID and self.echo is not None:
            return self.echo.body
        if 0 <= eid < len(self.entities) and self.entities[eid].eid == eid:
            return self.entities[eid]
        return next(e for e in self.entities if e.eid == eid)

    def blocker_at(self, x: int, y: int) -> Entity | None:
        for e in self.entities:
            if e.alive and e.position.x == x and e.position.y == y:
                return e
        return None

    def is_visible(self, x: int, y: int) -> bool:
        return bool(self.visible[x, y])

    def redcaps(self) -> tuple[Point, ...]:
        """The mushrooms of Veshka on this floor."""
        faith = self.hero.faith
        found = faith.redcaps if faith is not None else ()
        return tuple((x, y) for floor, x, y in sorted(found) if floor == self.floor)

    def spotted(self, monster: Entity) -> bool:
        """The monster stands where the player can see it, and not inside a coffin."""
        return self.is_visible(*monster.position.point) and not self.lurking(monster)

    def lurking(self, monster: Entity) -> bool:
        """The monster still sleeps in its coffin, so only the crooked lid gives it away."""
        if monster.monster is None or monster.awareness.aware:
            return False
        lair = self.content.monsters[monster.monster.kind].lair
        return lair and monster.monster.pastime.kind == SLEEPING

    def remains(self) -> list[Entity]:
        """The bodies on this floor that could still get up."""
        return [e for e in self.entities[1:] if self._is_body(e)]

    def remains_at(self, point: Point) -> Entity | None:
        return next((e for e in self.remains() if e.position.point == point), None)

    @staticmethod
    def _is_body(entity: Entity) -> bool:
        return not entity.alive and entity.monster is not None and bool(entity.monster.remains)

    def new_effect_id(self) -> int:
        """A fresh id for a projectile or ground zone, stable across replays."""
        self.next_effect_id += 1
        return self.next_effect_id - 1

    def log(self, text: str, heard: bool = False) -> None:
        """Tell the player something; an Echo's own lines stay silent unless meant to be heard."""
        if heard or self.stand_in is None:
            bosses = tuple(m.name for m in self.content.monsters.values() if m.boss)
            self.messages.add(ProperNames.tidy(text, bosses))

    def clone(self) -> World:
        """Copy of all live state; maps, content and the stored floors are shared."""
        twin = World.__new__(World)
        for name, value in vars(self).items():
            copied = dict(value) if name == "floors" else StateCopier.copy(value)
            setattr(twin, name, copied)
        return twin
