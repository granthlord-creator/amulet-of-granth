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
from aog.rendering.constants import BACKGROUND, CYAN, GOLD, RED, TILE
from aog.rendering.effects_renderer import EffectsRenderer
from aog.rendering.entity_renderer import EntityRenderer
from aog.rendering.floor_item_renderer import FloorItemRenderer
from aog.rendering.map_surface_builder import MapSurfaceBuilder
from aog.rendering.peek_renderer import PeekRenderer
from aog.rendering.screen_overlay_renderer import ScreenOverlayRenderer
from aog.rendering.target_preview_renderer import TargetPreviewRenderer
from aog.rendering.world_renderer import WorldRenderer
from aog.states.playing.game_session import GameSession
from aog.states.playing.player_controller import PlayerController
from aog.timeline.future_preview import FuturePreview
from aog.timeline.peek_service import PeekService
from aog.ui.character_summary_panel import CharacterSummaryPanel
from aog.ui.end_screen_overlay import EndScreenOverlay
from aog.ui.help_overlay import HelpOverlay
from aog.ui.hotbar import Hotbar
from aog.ui.hover_inspector import HoverInspector
from aog.ui.hud_panel import HudPanel
from aog.ui.hud_state import HudState
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_view import InventoryView
from aog.ui.message_log_panel import MessageLogPanel
from aog.ui.peek_banner import PeekBanner
from aog.ui.perk_pick_overlay import PerkPickOverlay
from aog.ui.spellbook.spellbook_view import SpellbookView
from aog.ui.tooltip import Tooltip


class PlayingView:
    def __init__(
        self,
        services: AppServices,
        hotbar: Hotbar,
        peek: PeekService,
        perks: PerkPickOverlay,
        spellbook: SpellbookView | None = None,
    ) -> None:
        assets, text = services.assets, services.text
        self._hotbar = hotbar
        self._perks = perks
        self._spellbook = spellbook
        self._peek = peek
        self._text = text
        self._world = WorldRenderer(
            MapSurfaceBuilder(assets.atlas),
            FloorItemRenderer(assets.icons),
            EntityRenderer(assets.atlas, assets.rules.stats),
            EffectsRenderer(services.fonts),
        )
        self._peek_ghosts = PeekRenderer(assets.atlas, text)
        self._overlay = ScreenOverlayRenderer(text, services.cosmetic_rng)
        self._aim = TargetPreviewRenderer(text)
        tooltip = Tooltip(services.fonts)
        self._hover = HoverInspector(text, tooltip, assets.describer)
        self._hud = HudPanel(text)
        self._summary = CharacterSummaryPanel(text)
        self._log = MessageLogPanel(text)
        self._peek_banner = PeekBanner(text)
        self._end = EndScreenOverlay(text)
        self._help = HelpOverlay(text)
        self._inventory = InventoryView(text, assets.atlas, assets.icons, tooltip, assets.describer)

    def hud_state(self, session: GameSession, controller: PlayerController) -> HudState:
        timeline = session.timeline
        return HudState(
            world=session.world,
            rules=session.rules,
            sand=timeline.sand,
            max_sand=timeline.max_sand,
            can_rewind=timeline.can_rewind(),
            exploring=controller.autopilot.exploring,
            blinking=controller.blink_for is not None,
            peek_active=controller.peek_active,
            banner_text=session.banner.text,
            banner_visible=session.banner.visible,
            hotbar_keys=controller.hotbar_keys(),
            aiming=controller.targeting.key if controller.targeting is not None else "",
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
        offset = session.camera.offset(*session.impact.shake_offset())
        self._world.draw_world(
            screen, world, session.explored, session.visuals, session.effects, offset, clock
        )
        if controller.blink_for is not None:
            self._draw_blink_target(screen, session, offset, mouse)
        request = controller.targeting
        if request is not None:
            tile = session.camera.screen_to_tile(*mouse)
            aim = controller.aim.target_preview(tile)
            if aim is not None:
                self._aim.draw(screen, aim, tile, offset, request.label)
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
        self._world.draw_fog(screen, world, session.explored, session.timeline.revision, offset)
        self._world.draw_effects(screen, session.effects, offset)
        overlay_open = controller.inventory_open or controller.spellbook_open
        if not overlay_open and self._hotbar.slot_at(mouse) is None:
            self._hover.draw(
                screen, world, session.rules, session.explored, session.camera, offset, mouse
            )
        self._overlay.draw(screen, session.impact)
        self._draw_interface(screen, session, controller, inventory, preview, mouse)

    def _draw_interface(
        self,
        screen: pygame.Surface,
        session: GameSession,
        controller: PlayerController,
        inventory: InventoryController,
        preview: FuturePreview | None,
        mouse: tuple[int, int],
    ) -> None:
        hud = self.hud_state(session, controller)
        self._hud.draw(screen, hud)
        self._hotbar.draw(screen, hud, mouse)
        self._summary.draw(screen, hud)
        self._log.draw(screen, session.world)
        self._hud.draw_banners(screen, hud)
        if controller.peek_active:
            self._peek_banner.draw(screen, session.world, preview)
        if controller.inventory_open:
            self._inventory.draw(
                screen, session.world, session.rules, session.timeline.sand, inventory, mouse
            )
        if controller.spellbook_open and self._spellbook is not None:
            self._spellbook.draw(screen, session.world, session.rules, mouse)
        if session.world.player.alive:
            self._perks.draw(screen, session.world, session.rules)
        self._end.draw(screen, hud)
        if controller.show_help:
            self._help.draw(screen)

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
