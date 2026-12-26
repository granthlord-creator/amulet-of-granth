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

MAX_VOLUME = 10
VOLUMES = ("music", "effects", "buttons")
SWITCHES = ("screen_shake", "large_text", "spells_first")


@dataclass(slots=True)
class GameSettings:
    music: int = MAX_VOLUME
    effects: int = MAX_VOLUME
    buttons: int = MAX_VOLUME
    animation: AnimationSpeed = AnimationSpeed.NORMAL
    lighting: LightingMode = LightingMode.FULL
    screen_shake: bool = True
    large_text: bool = False
    spells_first: bool = False
    pickup: set[PickupGroup] = field(default_factory=set)
    keys: KeyBindings = field(default_factory=KeyBindings)

    def to_record(self) -> dict[str, Any]:
        record: dict[str, Any] = {name: getattr(self, name) for name in (*VOLUMES, *SWITCHES)}
        record["animation"] = self.animation.value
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
        for name in SWITCHES:
            if isinstance(record.get(name), bool):
                setattr(settings, name, record[name])
        speeds = {speed.value: speed for speed in AnimationSpeed}
        saved_speed = record.get("animation")
        if isinstance(saved_speed, str):
            settings.animation = speeds.get(saved_speed, AnimationSpeed.NORMAL)
        modes = {mode.value: mode for mode in LightingMode}
        saved_mode = record.get("lighting")
        if isinstance(saved_mode, str):
            settings.lighting = modes.get(saved_mode, LightingMode.FULL)
        saved_groups = record.get("pickup")
        if isinstance(saved_groups, list):
            settings.pickup = {group for group in PickupGroup if group.value in saved_groups}
        settings.keys.load(record.get("keys"))
        return settings

    def restore_defaults(self, with_pickup: bool) -> None:
        """Back to the designed values; the keys have their own reset."""
        fresh = GameSettings()
        for name in (*VOLUMES, *SWITCHES, "animation", "lighting"):
            setattr(self, name, getattr(fresh, name))
        if with_pickup:
            self.pickup.clear()
