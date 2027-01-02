"""
Classes or Structs:
    GameSettings: All choices on the settings screen.

Purpose:
    This module is the single list of everything the player can adjust.
    The defaults show the game the way it was designed.
    A damaged file can never stop the game, because bad values fall back to the defaults.

Description:
    GameSettings is a mutable dataclass that is owned by the SettingsStore.
    Volumes are whole steps from 0 to MAX_VOLUME, and 10 means the loudness the game was mixed at.
    It converts itself to and from a plain dictionary for the settings file.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from aog.input.key_bindings import KeyBindings
from aog.settings.animation_speed import AnimationSpeed
from aog.settings.lighting_mode import LightingMode
from aog.settings.pickup_group import PickupGroup
from aog.settings.travel_speed import TravelSpeed

MAX_VOLUME = 10
VOLUMES = ("music", "effects", "buttons")
TRAVELS = ("explore_speed", "walk_speed")
SWITCHES = ("moving_figures", "screen_shake", "large_text", "spells_first", "rewind_nudge")
# What the player has already seen, which "Back to defaults" must not forget.
MEMORIES = ("practice_offered",)
PLAIN = (*VOLUMES, *SWITCHES, *MEMORIES)


@dataclass(slots=True)
class GameSettings:
    music: int = MAX_VOLUME
    effects: int = MAX_VOLUME
    buttons: int = MAX_VOLUME
    animation: AnimationSpeed = AnimationSpeed.NORMAL
    explore_speed: TravelSpeed = TravelSpeed.FAST
    walk_speed: TravelSpeed = TravelSpeed.NORMAL
    lighting: LightingMode = LightingMode.FULL
    moving_figures: bool = True
    screen_shake: bool = True
    large_text: bool = False
    spells_first: bool = False
    rewind_nudge: bool = True
    practice_offered: bool = False
    pickup: set[PickupGroup] = field(default_factory=set)
    keys: KeyBindings = field(default_factory=KeyBindings)

    def to_record(self) -> dict[str, Any]:
        record: dict[str, Any] = {name: getattr(self, name) for name in PLAIN}
        record["animation"] = self.animation.value
        for name in TRAVELS:
            record[name] = getattr(self, name).value
        record["lighting"] = self.lighting.value
        record["pickup"] = sorted(group.value for group in self.pickup)
        record["keys"] = self.keys.to_record()
        return record

    @classmethod
    def from_record(cls, record: Any) -> GameSettings:
        settings = cls()
        if not isinstance(record, dict):
            return settings
        for name in VOLUMES:
            value = record.get(name)
            if type(value) is int:
                setattr(settings, name, max(0, min(MAX_VOLUME, value)))
        for name in (*SWITCHES, *MEMORIES):
            if isinstance(record.get(name), bool):
                setattr(settings, name, record[name])
        speeds = {speed.value: speed for speed in AnimationSpeed}
        saved_speed = record.get("animation")
        if isinstance(saved_speed, str):
            settings.animation = speeds.get(saved_speed, AnimationSpeed.NORMAL)
        settings._load_travel(record)
        modes = {mode.value: mode for mode in LightingMode}
        saved_mode = record.get("lighting")
        if isinstance(saved_mode, str):
            settings.lighting = modes.get(saved_mode, LightingMode.FULL)
        saved_groups = record.get("pickup")
        if isinstance(saved_groups, list):
            settings.pickup = {group for group in PickupGroup if group.value in saved_groups}
        settings.keys.load(record.get("keys"))
        return settings

    def _load_travel(self, record: dict[str, Any]) -> None:
        """Older files had one speed for everything, so a hurried player stays hurried."""
        speeds = {speed.value: speed for speed in TravelSpeed}
        hurried = self.animation is not AnimationSpeed.NORMAL
        for name in TRAVELS:
            saved = record.get(name)
            if isinstance(saved, str) and saved in speeds:
                setattr(self, name, speeds[saved])
            elif name not in record and hurried:
                setattr(self, name, speeds[self.animation.value])

    def restore_defaults(self, with_pickup: bool) -> None:
        """Back to the designed values; the keys have their own reset."""
        fresh = GameSettings()
        for name in (*VOLUMES, *SWITCHES, *TRAVELS, "animation", "lighting"):
            setattr(self, name, getattr(fresh, name))
        if with_pickup:
            self.pickup.clear()
