"""
Classes or Structs:
    SettingRows: Builds the rows of the settings page.

Purpose:
    This module decides what the player can adjust and in which order.
    Every change is heard or seen at once, so the player can judge it.
    The auto-pickup rules only appear while a run is being played.

Description:
    SettingRows is a Factory that binds SettingRow functions to the live GameSettings.
    Each change ends with SettingsStore.changed, which informs all listeners.
    Volume rows play a sample of the sound they control.
"""

from __future__ import annotations

from collections.abc import Callable
from enum import Enum

from aog.audio.audio_protocol import AudioProtocol
from aog.audio.interface_sounds import InterfaceSounds
from aog.audio.sound_cue import SoundCue
from aog.settings.animation_speed import AnimationSpeed
from aog.settings.game_settings import MAX_VOLUME
from aog.settings.lighting_mode import LightingMode
from aog.settings.pickup_group import PickupGroup
from aog.settings.settings_store import SettingsStore
from aog.settings.travel_speed import TravelSpeed
from aog.ui.settings.base_settings_page import PageAction
from aog.ui.settings.setting_row import SettingRow


class SettingRows:
    def __init__(
        self, store: SettingsStore, sounds: InterfaceSounds, audio: AudioProtocol
    ) -> None:
        self._store = store
        self._settings = store.settings
        self._sounds = sounds
        self._audio = audio

    def build(self, in_run: bool) -> tuple[SettingRow, ...]:
        rows = [
            self._volume("Music", "music", lambda: None, header="Sound"),
            self._volume("Effects", "effects", lambda: self._audio.play(SoundCue.PICKUP)),
            self._volume("Buttons", "buttons", self._sounds.press),
            self._choice("Animation speed", "animation", tuple(AnimationSpeed), header="Screen"),
            self._switch("Character animations", "moving_figures", "On", "Off"),
            self._choice("Auto-explore speed", "explore_speed", tuple(TravelSpeed)),
            self._choice("Click-to-walk speed", "walk_speed", tuple(TravelSpeed)),
            self._choice("Lighting", "lighting", tuple(LightingMode)),
            self._switch("Screen shake", "screen_shake", "On", "Off"),
            self._switch("Reading text", "large_text", "Large", "Normal"),
            self._switch("Plain number keys", "spells_first", "Spells", "Abilities"),
            self._switch("Rewind reminder", "rewind_nudge", "On", "Off"),
        ]
        if in_run:
            rows += [
                self._pickup(group, "Pick up by walking over it" if i == 0 else "")
                for i, group in enumerate(PickupGroup)
            ]
        return (
            *rows,
            SettingRow("Change keys", action=PageAction.OPEN_KEYS),
            SettingRow("Back to defaults", change=lambda step: self._restore(in_run)),
            SettingRow("Done", action=PageAction.BACK),
        )

    def _volume(
        self, label: str, name: str, sample: Callable[[], None], header: str = ""
    ) -> SettingRow:
        settings = self._settings

        def put(value: int) -> None:
            value = max(0, min(MAX_VOLUME, value))
            if value != getattr(settings, name):
                setattr(settings, name, value)
                self._store.changed()
                sample()

        return SettingRow(
            label,
            value=lambda: f"{getattr(settings, name) * 100 // MAX_VOLUME}%",
            change=lambda step: put(getattr(settings, name) + step),
            fraction=lambda: getattr(settings, name) / MAX_VOLUME,
            pick=lambda part: put(round(part * MAX_VOLUME)),
            header=header,
        )

    def _choice(
        self, label: str, name: str, options: tuple[Enum, ...], header: str = ""
    ) -> SettingRow:
        settings = self._settings

        def change(step: int) -> None:
            index = (options.index(getattr(settings, name)) + step) % len(options)
            setattr(settings, name, options[index])
            self._announce()

        return SettingRow(
            label,
            value=lambda: getattr(settings, name).value.title(),
            change=change,
            header=header,
        )

    def _switch(self, label: str, name: str, on: str, off: str) -> SettingRow:
        settings = self._settings

        def change(step: int) -> None:
            setattr(settings, name, not getattr(settings, name))
            self._announce()

        return SettingRow(
            label, value=lambda: on if getattr(settings, name) else off, change=change
        )

    def _pickup(self, group: PickupGroup, header: str) -> SettingRow:
        chosen = self._settings.pickup

        def change(step: int) -> None:
            chosen.symmetric_difference_update({group})
            self._announce()

        return SettingRow(
            group.label,
            value=lambda: "Yes" if group in chosen else "No",
            change=change,
            header=header,
        )

    def _restore(self, in_run: bool) -> None:
        self._settings.restore_defaults(with_pickup=in_run)
        self._store.changed()
        self._sounds.press()

    def _announce(self) -> None:
        self._store.changed()
        self._sounds.move()
