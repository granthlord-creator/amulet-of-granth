"""
Classes or Structs:
    None

Purpose:
    This package holds all the ways in which a body can move.
    The names in BODIES are the ones that the puppet data file uses.
    A new kind of body is added here and nowhere else.

Description:
    BODIES is a Flyweight table, because bodies have no state and one of each is enough.
    The abstract parent is exported for type hints.
    Everything else of this package stays internal.
"""

from __future__ import annotations

from aog.rendering.puppets.bodies.base_body import BaseBody
from aog.rendering.puppets.bodies.bat_body import BatBody
from aog.rendering.puppets.bodies.beast_body import BeastBody
from aog.rendering.puppets.bodies.blob_body import BlobBody
from aog.rendering.puppets.bodies.floating_body import FloatingBody
from aog.rendering.puppets.bodies.giant_body import GiantBody
from aog.rendering.puppets.bodies.hero_body import HeroBody
from aog.rendering.puppets.bodies.robed_body import RobedBody
from aog.rendering.puppets.bodies.snake_body import SnakeBody
from aog.rendering.puppets.bodies.spider_body import SpiderBody
from aog.rendering.puppets.bodies.upright_body import UprightBody

UPRIGHT, HERO = "upright", "hero"
BODIES: dict[str, BaseBody] = {
    UPRIGHT: UprightBody(),
    HERO: HeroBody(),
    "giant": GiantBody(),
    "robed": RobedBody(),
    "floating": FloatingBody(),
    "beast": BeastBody(),
    "blob": BlobBody(),
    "snake": SnakeBody(),
    "bat": BatBody(),
    "spider": SpiderBody(),
}

__all__ = ["BODIES", "HERO", "BaseBody"]
