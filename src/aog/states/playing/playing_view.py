"""
Classes or Structs:
    PlayingView: Draws one frame of the playing screen in the right layer order.

Purpose:
    This module decides what is drawn on top of what while playing.
    The world comes first, then targeting and peek overlays, the fog of war and the effects.
    The HUD, the inventory, end screens and help are drawn last.

Description:
    PlayingView composes the world renderers and interface panels built from the shared services.
    It reads the GameSession and PlayerController and asks the PeekService for a ready preview.
    It runs on the main thread and never waits for background work.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.core.types import Point
from aog.rendering.constants import BACKGROUND, CYAN, GOLD, RED, TILE
from aog.rendering.effects_renderer import EffectsRenderer
from aog.rendering.entity_renderer import EntityRenderer
from aog.rendering.floor_item_renderer import FloorItemRenderer
from aog.rendering.map_surface_builder import MapSurfaceBuilder
from aog.rendering.monster_places import MonsterPlaces
from aog.rendering.peek_renderer import PeekRenderer
from aog.rendering.scene import Scene
from aog.rendering.sand_swirl_renderer import SandSwirlRenderer
from aog.rendering.screen_overlay_renderer import ScreenOverlayRenderer
from aog.rendering.target_preview_renderer import TargetPreviewRenderer
from aog.rendering.world_renderer import WorldRenderer
from aog.states.playing.game_session import GameSession
from aog.states.playing.player_controller import PlayerController
from aog.timeline.future_preview import FuturePreview
from aog.timeline.peek_service import PeekService
from aog.ui.base_card_overlay import BaseCardOverlay
from aog.ui.boss_bar_panel import BossBarPanel
from aog.ui.brew_picker_panel import BrewPickerPanel
from aog.ui.character_summary_panel import CharacterSummaryPanel
from aog.ui.constants import HUD_PLATES, MINIMAP_PLATE
from aog.ui.context_prompt import ContextPrompt
from aog.ui.end_screen_overlay import EndScreenOverlay
from aog.ui.faith.altar_view import AltarView
from aog.ui.gold_counter import GoldCounter
from aog.ui.help_overlay import HelpOverlay
from aog.ui.hotbar import Hotbar
from aog.ui.hover_inspector import HoverInspector
from aog.ui.hud_panel import HudPanel
from aog.ui.hud_state import HudState
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_view import InventoryView
from aog.ui.item_label_layer import ItemLabelLayer
from aog.ui.item_notice_panel import ItemNoticePanel
from aog.ui.keywords import ExplainedTooltip
from aog.ui.large_map_overlay import LargeMapOverlay
from aog.ui.map_hover_panel import MapHoverPanel
from aog.ui.map_layout import MapLayout
from aog.ui.message_log_panel import MessageLogPanel
from aog.ui.minimap_panel import MinimapPanel
from aog.ui.notice_stack import NoticeStack
from aog.ui.pause_menu import PauseMenu
from aog.ui.settings.settings_screen import SettingsScreen
from aog.ui.shop import ShopView
from aog.ui.spellbook.spellbook_view import SpellbookView
from aog.ui.travel import TravelView
from aog.ui.turn_clock import TurnClock


class PlayingView:
    def __init__(
        self,
        services: AppServices,
        hotbar: Hotbar,
        pause: PauseMenu,
        peek: PeekService,
        choices: tuple[BaseCardOverlay, ...],
        spellbook: SpellbookView,
        settings: SettingsScreen,
    ) -> None:
        assets, theme = services.assets, services.theme
        self._hotbar = hotbar
        self.brews = BrewPickerPanel(theme, assets.icons, hotbar)
        self.pause = pause
        self._choices = choices
        self._spellbook = spellbook
        self._settings = settings
        self._peek = peek
        self._world = WorldRenderer(
            MapSurfaceBuilder(assets.atlas),
            FloorItemRenderer(assets.icons),
            EntityRenderer(assets.atlas, assets.rules.stats),
            EffectsRenderer(services.fonts, theme.reading),
            assets.rules.stats,
            assets.atlas,
            theme.powers.icon,
        )
        self._peek_ghosts = PeekRenderer(assets.atlas, theme.text)
        self._overlay = ScreenOverlayRenderer(services.cosmetic_rng)
        self._swirl = SandSwirlRenderer()
        self._aim = TargetPreviewRenderer(theme.text)
        tooltip = self._tooltip = ExplainedTooltip(theme)
        self._labels = ItemLabelLayer(theme, assets.describer)
        self._notice = ItemNoticePanel(theme, assets.icons)
        self._hover = HoverInspector(tooltip, assets.describer)
        self._hud = HudPanel(theme)
        self._summary = CharacterSummaryPanel(theme)
        self._log = MessageLogPanel(theme)
        self.minimap = MinimapPanel(theme)
        self._large_map = LargeMapOverlay(theme)
        self._map_hover = MapHoverPanel(tooltip)
        self._turns = TurnClock(theme)
        self._boss_bar = BossBarPanel(theme)
        self._notices = NoticeStack(theme)
        self._prompt = ContextPrompt(theme)
        self.prompts = True
        self._end = EndScreenOverlay(theme, assets.atlas)
        self._help = HelpOverlay(theme)
        self._altar = AltarView(theme)
        self.travel = TravelView(theme)
        self.shop = ShopView(theme, assets.icons, assets.describer)
        self._gold = GoldCounter(theme)
        self._inventory = InventoryView(
            theme, assets.atlas, assets.icons, tooltip, assets.describer
        )

    def hud_state(
        self,
        session: GameSession,
        controller: PlayerController,
        preview: FuturePreview | None,
        clock: float,
        new_items: bool = False,
    ) -> HudState:
        timeline, aim = session.timeline, controller.targeting
        return HudState(
            world=session.world,
            rules=session.rules,
            sand=timeline.sand,
            max_sand=timeline.max_sand,
            can_rewind=timeline.can_rewind(),
            hero_name=timeline.choice.name,
            sands_revive=timeline.choice.sands_revive,
            grains=timeline.grains,
            boss_sand_spent=timeline.boss_sand_spent,
            revive_turns=timeline.revive_turns,
            exploring=controller.autopilot.exploring,
            blinking=controller.blink_for is not None,
            looking=controller.looking,
            peek_active=controller.peek_active,
            banner_text=session.banner.text,
            banner_visible=session.banner.visible,
            powers=controller.hotbar_powers(),
            aiming=aim.key if aim is not None else "",
            aiming_label=aim.label if aim is not None else "",
            aiming_hint=aim.hint if aim is not None else "",
            preview=preview,
            rewinding=session.impact.rewind_fx > 0,
            clock=clock,
            new_items=new_items,
            dreams=timeline.dreams,
            max_dreams=timeline.max_dreams,
            nudge_rewind=self.prompts and session.nudges_rewind,
        )

    @staticmethod
    def scene(session: GameSession) -> Scene:
        return Scene(
            world=session.world,
            explored=session.explored,
            revision=session.timeline.revision,
            visuals=session.visuals,
            shots=session.shots,
            effects=session.effects,
            stage=session.stage,
            fixtures=session.fixtures,
            mood=session.mood,
            lighting=session.settings.lighting,
        )

    def draw(
        self,
        screen: pygame.Surface,
        session: GameSession,
        controller: PlayerController,
        inventory: InventoryController,
        clock: float,
    ) -> None:
        world, mouse = session.world, pygame.mouse.get_pos()
        screen.fill(BACKGROUND)
        shake = session.impact.shake_offset() if session.settings.screen_shake else (0.0, 0.0)
        offset = session.camera.offset(*shake)
        scene = self.scene(session)
        self._world.draw_world(screen, scene, offset, clock)
        cursor = controller.aim.cursor.tile
        pointed = self._on_screen(cursor, offset) if cursor is not None else mouse
        if controller.blink_for is not None:
            self._draw_blink_target(screen, session, offset, pointed)
        request = controller.targeting
        if request is not None:
            tile = session.camera.screen_to_tile(*pointed)
            aim = controller.aim.target_preview(tile)
            if aim is not None:
                self._aim.draw(screen, aim, tile, offset, request.label)
            if request.source is not None:
                x, y = request.source
                chosen = (x * TILE + offset[0], y * TILE + offset[1], TILE, TILE)
                pygame.draw.rect(screen, GOLD, chosen, 2)
        preview = self._peek.latest(session.timeline) if controller.peek_active else None
        if preview is not None:
            self._peek_ghosts.draw(screen, world, session.visuals, preview, offset)
        for x, y in controller.autopilot.path:
            pygame.draw.circle(
                screen,
                GOLD,
                (x * TILE + offset[0] + TILE // 2, y * TILE + offset[1] + TILE // 2),
                3,
            )
        aiming = controller.blink_for is not None or request is not None
        overlays = aiming or preview is not None or bool(controller.autopilot.path)
        self._world.draw_fog(screen, scene, offset, overlays)
        self._world.draw_effects(screen, scene, offset)
        if controller.labels_held:
            self._labels.draw(screen, world, session.explored, offset)
        covered = (
            controller.inventory_open
            or controller.spellbook_open
            or controller.map_open
            or controller.altar_open
            or controller.travel_open
            or controller.shop.spot is not None
            or controller.paused
            or controller.show_help
            or world.choice_waiting
            or bool(controller.brew_options)
        )
        status = None if covered else self._hud.chips.hint_at(mouse)
        on_panel = status or any(plate.collidepoint(mouse) for plate in HUD_PLATES)
        self._overlay.draw(screen, session.impact)
        x, y = world.player.position.point
        hero = (x * TILE + offset[0] + TILE // 2, y * TILE + offset[1] + TILE // 2)
        self._swirl.draw(screen, session.timeline.grains, hero, clock)
        senses, revision = controller.travel.senses_items, session.timeline.revision
        self.minimap.draw(screen, world, session.explored, revision, senses)
        news = inventory.marks is not None and inventory.marks.waiting
        hud = self.hud_state(session, controller, preview, clock, news)
        bodies = MonsterPlaces.on_screen(world, session.visuals, offset)
        self._draw_interface(screen, hud, controller, inventory, mouse, bodies)
        clear = not on_panel and self._hotbar.slot_at(mouse) is None
        free = not covered and (clear or cursor is not None)
        if free and world.player.alive and not world.won:
            # Drawn over the panels, so a long description is never cut off.
            self._hover.draw(
                screen, world, session.rules, session.explored, session.camera, offset, pointed
            )
        if controller.map_open:
            self._large_map.draw(screen, world, session.explored, revision, senses)
            layout, spot = self._large_map.layout(world), controller.map_spot
            if spot is not None:
                mouse = layout.center(spot)
                self._large_map.draw_cursor(screen, layout, spot)
            self._draw_map_hover(screen, layout, controller, mouse)
        elif not covered and MINIMAP_PLATE.collidepoint(mouse) and world.player.alive:
            self._draw_map_hover(screen, self.minimap.layout(world), controller, mouse)
        elif status is not None:
            lines, label = status
            self._tooltip.draw(screen, lines, (label.right + 6, label.y))
        self._notice.draw(screen, world, session.notice)

    @staticmethod
    def _on_screen(tile: Point, offset: tuple[int, int]) -> tuple[int, int]:
        """The middle of a tile in pixels, where the mouse would be."""
        half = TILE // 2
        return tile[0] * TILE + offset[0] + half, tile[1] * TILE + offset[1] + half

    def _draw_map_hover(
        self,
        screen: pygame.Surface,
        layout: MapLayout,
        controller: PlayerController,
        mouse: tuple[int, int],
    ) -> None:
        tile = layout.tile_at(mouse)
        if tile is not None:
            travel = controller.travel
            self._map_hover.draw(
                screen, layout, travel.route_near(tile), travel.name_near(tile), mouse
            )

    def _draw_interface(
        self,
        screen: pygame.Surface,
        hud: HudState,
        controller: PlayerController,
        inventory: InventoryController,
        mouse: tuple[int, int],
        bodies: list[pygame.Rect],
    ) -> None:
        self._turns.draw(screen, hud)
        self._summary.draw(screen, hud)
        self._hud.draw(screen, hud)
        self._gold.draw(screen, hud)
        self._log.draw(screen, hud.world)
        self._hotbar.draw(screen, hud, mouse, bodies)
        if self.prompts:
            self._prompt.draw(screen, hud, self._hotbar.top)
        self._boss_bar.draw(screen, hud)
        self._notices.draw(screen, hud)
        if controller.brew_options:
            self.brews.draw(screen, hud.world, controller.brew_options, mouse)
        else:
            self._hotbar.draw_hint(screen, hud, mouse)
        if controller.inventory_open:
            self._inventory.draw(screen, hud, inventory, mouse)
        if controller.spellbook_open:
            self._spellbook.draw(screen, hud, mouse)
        if controller.altar_open:
            self._altar.draw(screen, hud)
        if controller.shop.spot is not None:
            refusal = controller.shop.refusal(self.shop.chosen)
            self.shop.draw(screen, hud, controller.shop.spot, refusal)
        if controller.travel_open:
            self.travel.draw(
                screen,
                controller.known_floors,
                controller.way_back,
                controller.travel_refusal(),
                mouse,
            )
        if hud.world.choice_waiting:
            waiting = next(overlay for overlay in self._choices if overlay.count(hud))
            waiting.draw(screen, hud)
        if not controller.session.visuals.hero_falling(hud.world):
            self._end.draw(screen, hud)
        if controller.paused:
            self.pause.draw(screen, hud)
        if controller.show_help:
            self._help.draw(screen)
        if controller.settings_open:
            self._settings.draw(screen)

    @staticmethod
    def _draw_blink_target(
        screen: pygame.Surface,
        session: GameSession,
        offset: tuple[int, int],
        mouse: tuple[int, int],
    ) -> None:
        world = session.world
        tx, ty = session.camera.screen_to_tile(*mouse)
        game_map = world.game_map
        ok = (
            game_map.in_bounds(tx, ty)
            and world.visible[tx, ty]
            and game_map.walkable[tx, ty]
            and world.blocker_at(tx, ty) is None
        )
        rect = (tx * TILE + offset[0], ty * TILE + offset[1], TILE, TILE)
        pygame.draw.rect(screen, CYAN if ok else RED, rect, 3)
