"""
Classes or Structs:
    HudState: Frozen per-frame snapshot of what the interface panels need to know.

Purpose:
    This module decouples the interface panels from the game session.
    Panels read one small snapshot instead of reaching into timelines and controllers.
    It makes each panel easy to test with hand-made values.

Description:
    HudState is a frozen slotted dataclass built by the playing view once per frame.
    It holds the current world and rules plus flags such as exploring and peeking.
    It is created and read only on the main thread.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.ecs.world import World
from aog.systems.game_rules import GameRules


@dataclass(frozen=True, slots=True)
class HudState:
    world: World
    rules: GameRules
    sand: int
    max_sand: int
    can_rewind: bool
    exploring: bool = False
    blinking: bool = False
    peek_active: bool = False
    banner_text: str = ""
    banner_visible: bool = False
    hotbar_keys: tuple[str, ...] = ()
    aiming: str = ""
