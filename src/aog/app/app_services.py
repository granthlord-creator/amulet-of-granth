"""
Classes or Structs:
    AppServices: Shared services handed to every screen through its constructor.

Purpose:
    This module replaces global singletons with one explicit bundle of services.
    Screens need the task runner, event bus, fonts, saves, audio, achievements and launch options.
    Game assets join the bundle once the boot screen has loaded the content.

Description:
    AppServices is a slotted dataclass built once by GameApp and passed by Dependency Injection.
    The assets property fails loudly if used before content is loaded.
    It is only touched on the main thread; workers receive plain values, never this bundle.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from aog.achievements import AchievementProtocol, ConsoleAchievementService
from aog.app.app_config import LaunchOptions
from aog.app.game_assets import GameAssets
from aog.audio.audio_protocol import AudioProtocol
from aog.audio.interface_sounds import InterfaceSounds
from aog.audio.null_audio_service import NullAudioService
from aog.concurrency.task_runner import TaskRunner
from aog.core.event_bus import EventBus
from aog.persistence.save_repository import SaveRepository
from aog.rendering.font_book import FontBook
from aog.rendering.text_renderer import TextRenderer
from aog.settings.game_settings import MAX_VOLUME, GameSettings
from aog.settings.settings_store import SettingsStore
from aog.ui.theme import UiTheme


@dataclass(slots=True)
class AppServices:
    runner: TaskRunner
    bus: EventBus
    fonts: FontBook
    theme: UiTheme
    saves: SaveRepository
    options: LaunchOptions
    audio: AudioProtocol = field(default_factory=NullAudioService)
    settings: SettingsStore = field(default_factory=SettingsStore)
    achievements: AchievementProtocol = field(default_factory=ConsoleAchievementService)
    cosmetic_rng: random.Random = field(default_factory=random.Random)
    sounds: InterfaceSounds = field(init=False)
    _assets: GameAssets | None = None

    def __post_init__(self) -> None:
        self.sounds = InterfaceSounds(self.audio)
        self.settings.listen(self._apply_settings)

    def _apply_settings(self, settings: GameSettings) -> None:
        """Observer of the settings: sound, text and key labels follow every change."""
        levels = (settings.music, settings.effects, settings.buttons)
        self.audio.set_volumes(*(level / MAX_VOLUME for level in levels))
        self.theme.reading.large = settings.large_text
        self.theme.keys.bindings = settings.keys

    @property
    def text(self) -> TextRenderer:
        return self.theme.text

    @property
    def assets(self) -> GameAssets:
        if self._assets is None:
            raise RuntimeError("game assets are not loaded yet")
        return self._assets

    def install_assets(self, assets: GameAssets) -> None:
        self._assets = assets
