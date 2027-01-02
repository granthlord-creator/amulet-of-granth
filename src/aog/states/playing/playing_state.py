"""
Classes or Structs:
    PlayingState: The screen where a run is played.

Purpose:
    This module runs a game in progress from input to drawing.
    It wires the session, the controls, the autopilot, the feedback effects and the view together.
    It also saves or deletes the run when the player quits, dies or wins.

Description:
    PlayingState is a concrete State of the GameStateMachine and picks an input mode per event.
    Visual and sound feedback Observers subscribe to the EventBus and unsubscribe on leave.
    Saving, deleting and future peeking run on worker threads through the TaskRunner.
"""

from __future__ import annotations

import pygame

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.app.app_services import AppServices
from aog.audio.feedback import (
    SOUND_FEEDBACK,
    FloorMusicSelector,
    ItemSoundFeedback,
    MusicDirector,
    SoundContext,
)
from aog.commands.base_command import BaseCommand
from aog.commands.choose_item_command import ChooseItemCommand
from aog.commands.choose_perk_command import ChoosePerkCommand
from aog.commands.choose_stat_command import ChooseStatCommand
from aog.commands.choose_talent_command import ChooseTalentCommand
from aog.concurrency.task_handle import TaskHandle
from aog.content.constants import LEVEL_UP_STATS
from aog.ecs.world import World
from aog.effects.ability_feedback import AbilityFeedback
from aog.effects.echo_feedback import EchoFeedback
from aog.effects.element_feedback import ElementFeedback
from aog.effects.ambient_emitter import AmbientEmitter
from aog.effects.combat_feedback import CombatFeedback
from aog.effects.crypt_feedback import CryptFeedback
from aog.effects.faith_feedback import FaithFeedback
from aog.effects.queen_feedback import QueenFeedback
from aog.effects.effects_layer import EffectsLayer
from aog.effects.element_style_book import ElementStyleBook
from aog.effects.feedback_context import FeedbackContext
from aog.effects.impact_tracker import ImpactTracker
from aog.effects.item_feedback import ItemFeedback
from aog.effects.magic_feedback import MagicFeedback
from aog.effects.projectile_feedback import ProjectileFeedback
from aog.effects.spell_feedback import SpellFeedback
from aog.effects.status_feedback import StatusFeedback
from aog.effects.time_feedback import TimeFeedback
from aog.effects.trade_feedback import TradeFeedback
from aog.input.constants import REWIND_REPEAT
from aog.input.key_mapper import KeyMapper
from aog.rendering.constants import GREY
from aog.states.base_game_state import BaseGameState
from aog.states.game_state_machine import GameStateMachine
from aog.states.playing.auto_pickup import AutoPickup
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.modes.altar_mode import AltarMode
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.modes.blink_mode import BlinkMode
from aog.states.playing.modes.brew_pick_mode import BrewPickMode
from aog.states.playing.modes.card_pick_mode import CardPickMode
from aog.states.playing.modes.field_mode import FieldMode
from aog.states.playing.modes.help_mode import HelpMode
from aog.states.playing.modes.inventory_mode import InventoryMode
from aog.states.playing.modes.look_mode import LookMode
from aog.states.playing.modes.map_mode import MapMode
from aog.states.playing.modes.pause_mode import PauseMode
from aog.states.playing.modes.settings_mode import SettingsMode
from aog.states.playing.modes.shop_mode import ShopMode
from aog.states.playing.modes.spellbook_mode import SpellbookMode
from aog.states.playing.modes.targeting_mode import TargetingMode
from aog.states.playing.modes.travel_mode import TravelMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.states.playing.playing_view import PlayingView
from aog.states.playing.run_saver import RunSaver
from aog.states.playing.screen_sounds import ScreenSounds
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.peek_service import PeekService
from aog.timeline.timeline import Timeline
from aog.ui.constants import HUD_PLATES, MINIMAP_PLATE
from aog.ui.hotbar import Hotbar
from aog.ui.inventory.bag_prompt import BagPrompt
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_layout import InventoryLayout
from aog.ui.inventory.new_item_marks import NewItemMarks
from aog.ui.item_pick_overlay import ItemPickOverlay
from aog.ui.pause_menu import PauseMenu
from aog.ui.perk_pick_overlay import PerkPickOverlay
from aog.ui.save_sign import SaveSign
from aog.ui.settings.settings_screen import SettingsScreen
from aog.ui.spellbook.spellbook_view import SpellbookView
from aog.ui.stat_pick_overlay import StatPickOverlay
from aog.ui.talent_pick_overlay import TalentPickOverlay
from aog.ui.theme.close_button import CloseButton
from aog.world.exploration_memory import ExplorationMemory


class PlayingState(BaseGameState):
    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        timeline: Timeline,
        exploration: ExplorationMemory | None = None,
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        rng, bus, settings = services.cosmetic_rng, services.bus, services.settings.settings
        self.session = GameSession(
            timeline, bus, EffectsLayer(rng), ImpactTracker(rng), settings, exploration
        )
        self._saver = RunSaver(services, self.session)
        self._save_sign = SaveSign(services.theme)
        context = FeedbackContext(
            self.session,
            self.session.effects,
            self.session.impact,
            self.session.visuals,
            self.session.banner,
            self.session.notice,
            ElementStyleBook(timeline.rules.content),
            self.session.stage,
            self.session.shots,
        )
        self._air = AmbientEmitter(self.session.effects, context.styles)
        self._feedback = [
            kind(bus, context)
            for kind in (
                CombatFeedback,
                StatusFeedback,
                CryptFeedback,
                QueenFeedback,
                ItemFeedback,
                MagicFeedback,
                TimeFeedback,
                EchoFeedback,
                ProjectileFeedback,
                SpellFeedback,
                AbilityFeedback,
                ElementFeedback,
                FaithFeedback,
                TradeFeedback,
            )
        ]
        sounds = SoundContext(self.session, services.audio, self.session.in_step)
        voices = [kind(bus, sounds) for kind in SOUND_FEEDBACK]
        self._feedback += voices
        item_voice = next(v for v in voices if isinstance(v, ItemSoundFeedback))
        self._marks = NewItemMarks(bus, lambda: self.session.world.player.inventory.cells)
        self._feedback.append(self._marks)
        pickup = AutoPickup(self.session, settings)
        self.session.arrival_listeners.append(pickup.on_arrival)
        self._music = MusicDirector(services.audio, FloorMusicSelector(timeline.rules.content))
        autopilot = AutoPilot(self.session, AutoExploreStrategy())
        self.session.floor_listeners += [autopilot.reset, self.autosave]
        self.controller = PlayerController(self.session, autopilot, AutoAttackStrategy())
        self.controller.voyage.halt_listeners.append(self.autosave)
        bag_size = timeline.rules.content.progression.inventory_size
        self.inventory = InventoryController(
            self.controller,
            InventoryLayout(bag_size),
            item_voice.on_grab,
            services.sounds.press,
            settings.keys,
            self._marks,
        )
        self.hotbar = Hotbar(services.theme)
        peek = PeekService(services.runner, FutureSimulator(timeline.rules))
        pause = PauseMenu(services.theme, services.sounds)
        self.perk_overlay = PerkPickOverlay(services.theme)
        self.stat_overlay = StatPickOverlay(services.theme)
        self.talent_overlay = TalentPickOverlay(services.theme)
        assets = services.assets
        self.item_overlay = ItemPickOverlay(services.theme, assets.icons, assets.describer)
        self.spellbook = SpellbookView(services.theme)
        self.settings = SettingsScreen(
            services.theme, services.sounds, services.audio, services.settings, in_run=True
        )
        self.view = PlayingView(
            services,
            self.hotbar,
            pause,
            peek,
            (self.stat_overlay, self.talent_overlay, self.perk_overlay, self.item_overlay),
            self.spellbook,
            self.settings,
        )
        mapper = KeyMapper(settings.keys)
        self._field = FieldMode(self.controller, mapper, self.click, self.save, self.ask_bag)
        self._bag = InventoryMode(self.controller, self.inventory)
        self._pause = PauseMode(self.controller, pause)
        self._help = HelpMode(self.controller)
        self._map = MapMode(self.controller, settings.keys)
        self._settings = SettingsMode(self.controller, self.settings)
        self._leaving: TaskHandle[bool] | None = None
        self._restarting = False
        self._blink = BlinkMode(self.controller, self.session.camera, settings.keys)
        self._look = LookMode(self.controller, settings.keys)
        self._perks = CardPickMode(
            self.controller, self.perk_overlay, self._perk_command, services.sounds
        )
        self._stats = CardPickMode(
            self.controller, self.stat_overlay, self._stat_command, services.sounds
        )
        self._talents = CardPickMode(
            self.controller, self.talent_overlay, self._talent_command, services.sounds
        )
        self._gifts = CardPickMode(
            self.controller,
            self.item_overlay,
            lambda world, index: ChooseItemCommand(index),
            services.sounds,
        )
        self._book = SpellbookMode(
            self.controller, self.spellbook, services.sounds, settings.keys
        )
        self._travel = TravelMode(self.controller, self.view.travel, settings.keys)
        self._shop = ShopMode(
            self.controller, self.view.shop, services.sounds, settings.keys
        )
        self._altar = AltarMode(self.controller, services.sounds)
        self._brew = BrewPickMode(self.controller, self.view.brews, settings.keys)
        self._aim = TargetingMode(
            self.controller.aim,
            self.session.camera,
            self.click_hotbar,
            self.controller.use_number,
            settings.keys,
            self.controller.hold_rewind,
        )
        self._screens = ScreenSounds(
            services.sounds,
            panels=(
                self._bag,
                self._pause,
                self._help,
                self._book,
                self._map,
                self._settings,
                self._brew,
                self._altar,
                self._travel,
                self._shop,
            ),
            aiming=(self._blink, self._aim, self._look),
        )
        self.clock = 0.0

    def leave(self) -> None:
        self._music.stop()
        for feedback in self._feedback:
            for subscription in feedback.subscriptions:
                subscription.close()

    @property
    def mode(self) -> BasePlayMode:
        if self.controller.settings_open:
            return self._settings
        if self.controller.show_help:
            return self._help
        if self.controller.paused:
            return self._pause
        if self.choosing:
            return self._choice_mode(self.session.world)
        if self.controller.inventory_open:
            return self._bag
        if self.controller.spellbook_open:
            return self._book
        if self.controller.map_open:
            return self._map
        if self.controller.travel_open:
            return self._travel
        if self.controller.shop.spot is not None:
            return self._shop
        if self.controller.altar_open:
            return self._altar
        if self.controller.looking:
            return self._look
        if self.controller.blink_for is not None:
            return self._blink
        if self.controller.brew_options:
            return self._brew
        if self.controller.targeting is not None:
            return self._aim
        return self._field

    def _choice_mode(self, world: World) -> BasePlayMode:
        """Stats come first, then talents, perks and offered items, as in the view."""
        if world.stat_points:
            return self._stats
        if world.open_step is not None:
            return self._talents
        return self._perks if world.perk_offers else self._gifts

    @property
    def choosing(self) -> bool:
        """A level-up point, a talent, a perk or an offered item waits for the player's choice."""
        return self.session.world.choice_waiting

    @staticmethod
    def _perk_command(world: World, index: int) -> BaseCommand | None:
        offer = world.perk_offers[0]
        return ChoosePerkCommand(offer[index]) if index < len(offer) else None

    @staticmethod
    def _talent_command(world: World, index: int) -> BaseCommand | None:
        options = world.open_step.options if world.open_step is not None else ()
        return ChooseTalentCommand(options[index].key) if index < len(options) else None

    @staticmethod
    def _stat_command(world: World, index: int) -> BaseCommand | None:
        return ChooseStatCommand(LEVEL_UP_STATS[index]) if index < len(LEVEL_UP_STATS) else None

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.finish(PlayOutcome.QUIT)
            return
        if self._leaving is not None:
            return
        before, count = self.mode, self._services.sounds.count
        event = CloseButton.as_escape(event, before.window)
        outcome = before.handle_event(event)
        self._screens.react(event, before, self.mode, count)
        if before is self._bag and self.mode is not self._bag:
            self.inventory.on_closed()
        if outcome is not None:
            self.finish(outcome)

    def click(self, pos: tuple[int, int]) -> None:
        if self.controller.blink_for is not None:
            self.controller.blink_at(self.session.camera.screen_to_tile(*pos))
            return
        if self.click_hotbar(pos) or self._click_minimap(pos):
            return
        if any(plate.collidepoint(pos) for plate in HUD_PLATES):
            return
        if self.session.world.player.alive:
            self.controller.click_tile(self.session.camera.screen_to_tile(*pos))

    def ask_bag(self, prompt: BagPrompt, key: int) -> None:
        """Open the bag with a question, unless nothing in it could be the answer."""
        if self.inventory.keyboard.ask(prompt, key):
            self.controller.release_keys()
            self.controller.inventory_open = True
        else:
            self.controller.flash(prompt.refusal, GREY)

    def _click_minimap(self, pos: tuple[int, int]) -> bool:
        if not MINIMAP_PLATE.collidepoint(pos):
            return False
        tile = self.view.minimap.layout(self.session.world).tile_at(pos)
        if tile is not None:
            self._services.sounds.press()
            self.controller.travel_to(tile)
        return True

    def click_hotbar(self, pos: tuple[int, int]) -> bool:
        slot = self.hotbar.slot_at(pos)
        if slot is None:
            return False
        self._services.sounds.press()
        self.controller.aim.cancel()
        self.controller.use_slot(slot)
        return True

    def save(self) -> TaskHandle[bool]:
        return self._saver.save_now()

    def autosave(self) -> None:
        """Floors that a trip only passes through are not worth a save of their own."""
        if not self.controller.voyage.passing:
            self._saver.autosave()

    def suspend(self) -> None:
        """Store what closing the window would store, but keep playing."""
        if self._leaving is None:
            self._store(PlayOutcome.QUIT)

    def _store(self, outcome: PlayOutcome) -> TaskHandle[bool]:
        """Save a living run and delete one that is over."""
        over = outcome in (PlayOutcome.FINISHED, PlayOutcome.RESTART)
        keep = not over and self.session.world.player.alive
        return self._saver.save() if keep else self._saver.delete()

    def finish(self, outcome: PlayOutcome) -> None:
        job = self._store(outcome)
        if outcome is PlayOutcome.QUIT:
            self._machine.quit()
        else:
            self._leaving, self._restarting = job, outcome is PlayOutcome.RESTART

    def _next_state(self) -> BaseGameState:
        """The title, or a new dungeon for the same hero; its seed is always a fresh one."""
        if self._restarting:
            return self._states.new_game(None, self.session.timeline.choice)
        return self._states.title()

    def update(self, dt: float) -> None:
        self.clock += dt
        if self._leaving is not None:
            # The title looks for a save, so wait until the file is really up to date.
            if not self._leaving.is_done():
                return
            saved, self._leaving = self._leaving.result(), None
            if saved:
                self._machine.change(self._next_state())
                return
            self._saver.warn()
        self._saver.update(dt)
        session, controller = self.session, self.controller
        self._music.update(session.world.floor)
        session.impact.update(dt)
        session.banner.update(dt)
        session.notice.update(dt)
        if controller.rewind_held:
            controller.rewind_timer -= dt
            # Holding the key never breaks another Sand; that takes a new press.
            if controller.rewind_timer <= 0 and session.timeline.grains:
                controller.rewind()
                controller.rewind_timer = REWIND_REPEAT
        if session.impact.consume_hitstop(dt * session.settings.animation.rate):
            return
        if self.choosing:
            controller.voyage.cancel()
            controller.shop.give_up()
            controller.autopilot.exploring = False
            controller.autopilot.path.clear()
        else:
            controller.voyage.update()
            controller.autopilot.update(dt)
            controller.shop.update()
        session.update(dt)
        if session.settings.lighting.lit:
            self._air.update(
                dt,
                session.world,
                session.visuals,
                session.shots,
                session.fixtures,
                session.mood,
            )

    def draw(self, screen: pygame.Surface) -> None:
        self.view.draw(screen, self.session, self.controller, self.inventory, self.clock)
        if self.mode is self._field:
            self._save_sign.draw(screen, self._saver.sign_left)
