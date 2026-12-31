"""
Classes or Structs:
    HudState: Frozen snapshot of everything the interface shows besides the world.

Purpose:
    This module gathers the numbers and flags the interface needs in one value.
    Panels should not reach into the timeline or the controller themselves.
    A snapshot per frame keeps every panel showing the same moment.

Description:
    HudState is a frozen slotted dataclass built by the playing view each frame.
    It carries the world, the rules, the sand counts, screen flags and an animation clock.
    Panels receive it as an argument and never change it.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.character_choice import CharacterChoice
from aog.ecs.world import World
from aog.systems.game_rules import GameRules
from aog.timeline.future_preview import FuturePreview
from aog.ui.hotbar_powers import HotbarPowers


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
    powers: HotbarPowers = HotbarPowers()
    aiming: str = ""
    aiming_label: str = ""
    aiming_hint: str = ""
    preview: FuturePreview | None = None
    rewinding: bool = False
    clock: float = 0.0
    hero_name: str = ""
    sands_revive: bool = False
    grains: int = 0
    boss_sand_spent: bool = False
    revive_turns: int = 0
    new_items: bool = False
    looking: bool = False
    dreams: int = 0
    max_dreams: int = 0
    nudge_rewind: bool = False

    @property
    def hero(self) -> CharacterChoice:
        """Name, race and class of the hero, for the panels that introduce them."""
        progress = self.world.hero.progression
        return CharacterChoice(progress.class_key, progress.race_key, name=self.hero_name)

    @property
    def peek_turns(self) -> int:
        """How many future turns are being shown right now."""
        return len(self.preview.frames) if self.preview is not None else 0
