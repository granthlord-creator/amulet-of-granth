"""
Classes or Structs:
    ContextPrompt: Hint above the hotbar for the tile the player stands on.

Purpose:
    This module tells the player what they can do right here and which key does it.
    New players could stand on an item or on stairs and not know what to press.
    The hint only appears when there is something to do.

Description:
    The prompt method returns a key and a sentence, or nothing on an ordinary tile.
    Items come before stairs because they are easier to miss.
    Drawing uses the shared key cap so keys look the same everywhere.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_WIDTH
from aog.ui.constants import PROMPT_RISE
from aog.ui.hud_state import HudState
from aog.ui.portal_names import PortalNames
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY
from aog.world.tile_type import TileType

STAIR_PROMPTS = {
    TileType.STAIRS_DOWN: "Go down",
    TileType.STAIRS_UP: "Go up",
}


class ContextPrompt:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    @staticmethod
    def prompt(hud: HudState) -> tuple[str, str] | None:
        world = hud.world
        if not world.player.alive or world.won or hud.blinking or hud.aiming or hud.looking:
            return None
        here = world.player.position.point
        if here in world.floor_items:
            name = hud.rules.naming.name(world, world.floor_items[here])
            return "pick_up", f"Pick up {name}"
        portal = PortalNames.goal(world, here)
        if portal is not None:
            return "stairs", f"Step through to {portal}"
        god = hud.rules.faith.altar_here(world)
        own = hud.rules.faith.ledger.god_of(world.hero.faith)
        if god is not None:
            verb = "Read" if own is god else "Pray at"
            return "stairs", f"{verb} the altar of {god.name}"
        merchant = hud.rules.trade.merchant_near(world)
        if merchant is not None and not world.game_map.is_stairs(*here):
            kind = hud.rules.content.shops.kinds[world.shops[merchant].kind]
            return "stairs", f"Look at the {kind.name.lower()}"
        stairs = STAIR_PROMPTS.get(world.game_map.tile_at(*here))
        return ("stairs", stairs) if stairs else None

    def draw(self, screen: pygame.Surface, hud: HudState, hotbar_top: int) -> None:
        prompt = self.prompt(hud)
        if prompt is None:
            return
        key, sentence = prompt
        keys, text = self._theme.keys, self._theme.text
        width = (keys.width(key) + text.fonts.width(sentence, 22) + 34) // 2 * 2
        plate = pygame.Rect(SCREEN_WIDTH // 2 - width // 2, hotbar_top - PROMPT_RISE, width, 36)
        self._theme.frames.plate(screen, plate)
        used = keys.draw(screen, key, (plate.x + 12, plate.y + 6))
        text.draw(screen, sentence, (plate.x + used + 20, plate.y + 11), BODY)
