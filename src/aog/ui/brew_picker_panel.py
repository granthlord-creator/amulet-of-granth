"""
Classes or Structs:
    BrewOption: Frozen dataclass with one choice of the picker: a bomb, or a potion to make.
    BrewPickerPanel: The small list above a button where a potion is chosen.

Purpose:
    This module puts the Alchemist's potions right where the bomb is thrown.
    Every line says what the potion does in a bomb, so nobody has to remember it.
    Choosing with the mouse and choosing with the number keys work equally well.

Description:
    BrewPickerPanel turns BrewRules and the bag into BrewOption values and lays them out in rows.
    It is drawn above the hotbar slot by PlayingView and hit-tested by BrewPickMode.
    Distill and Field Brew use the same list for the potions they can make.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.core.item_key import ItemKey
from aog.ecs.world import World
from aog.rendering.constants import SCREEN_WIDTH
from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.systems.abilities.base_recipe_ability import BaseRecipeAbility
from aog.systems.crafts.brew_rules import BOMB_KEY
from aog.systems.game_rules import GameRules
from aog.ui.hotbar import Hotbar
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, GLASS_EDGE, MUTED

WIDTH, ROW, PAD, RISE = 500, 40, 10, 16
TITLE_HEIGHT = 26
LEFT_EDGE = 354  # stays clear of the health panel
ICON = 32
QUESTIONS = {
    BOMB_KEY: "What goes in the bomb?",
    "distill": "What do you distill?",
    "field_brew": "What do you brew?",
}


@dataclass(frozen=True, slots=True)
class BrewOption:
    name: str
    effect: str
    icon: str = ""
    count: int = 0
    bag_index: int | None = None
    ability: str = BOMB_KEY


class BrewPickerPanel:
    def __init__(self, theme: UiTheme, icons: ItemIconResolver, hotbar: Hotbar) -> None:
        self._theme = theme
        self._icons = icons
        self._hotbar = hotbar

    @staticmethod
    def options(world: World, rules: GameRules) -> tuple[BrewOption, ...]:
        """What the next bomb can hold; empty when the bag has nothing to pour."""
        player = world.player
        assert player.inventory is not None and player.craft is not None
        cells = player.inventory.cells
        stacks = rules.ranged.stacks
        found: dict[str, tuple[int, int]] = {}
        for index, cell in enumerate(cells):
            if cell and rules.brews.can_pour(player, cell):
                first_at, count = found.get(ItemKey.base_of(cell), (index, 0))
                found[ItemKey.base_of(cell)] = first_at, count + stacks.count(cell)
        if not found:
            return ()
        content, loaded = rules.content, rules.brews.loaded(player)
        first = BrewOption("Plain bomb", "Damage only")
        if loaded:
            left = player.craft.brew_bombs
            name = content.item(loaded).name.removeprefix("Potion of ")
            effect = rules.brews.describe(player, loaded)
            first = BrewOption(f"{name} bomb, {left} left", effect, loaded)
        return first, *(
            BrewOption(
                content.item(key).name, rules.brews.describe(player, key), key, count, index
            )
            for key, (index, count) in found.items()
        )

    @staticmethod
    def recipes(world: World, rules: GameRules, key: str) -> tuple[BrewOption, ...]:
        """The potions that an ability can make; empty when there is nothing to choose."""
        ability, player = rules.abilities.get(key), world.player
        found = ability.recipes(world, player) if isinstance(ability, BaseRecipeAbility) else ()
        if len(found) < 2:
            return ()
        items = [rules.content.item(potion) for potion in found]
        return tuple(BrewOption(i.name, i.desc, i.key, ability=key) for i in items)

    def _rows(self, count: int, key: str) -> tuple[pygame.Rect, tuple[pygame.Rect, ...]]:
        slot = next((s.rect for s in self._hotbar.slots if s.slot_id == key), None)
        center = slot.centerx if slot is not None else SCREEN_WIDTH // 2
        height = TITLE_HEIGHT + count * ROW + PAD * 2
        left = max(LEFT_EDGE, min(SCREEN_WIDTH - WIDTH - PAD, center - WIDTH // 2))
        plate = pygame.Rect(left, self._hotbar.top - RISE - height, WIDTH, height)
        top = plate.y + PAD + TITLE_HEIGHT
        return plate, tuple(
            pygame.Rect(plate.x + PAD, top + i * ROW, WIDTH - PAD * 2, ROW - 4)
            for i in range(count)
        )

    def hit(self, options: tuple[BrewOption, ...], pos: tuple[int, int]) -> int | None:
        _, rows = self._rows(len(options), options[0].ability)
        return next((i for i, row in enumerate(rows) if row.collidepoint(pos)), None)

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        options: tuple[BrewOption, ...],
        mouse: tuple[int, int],
    ) -> None:
        key = options[0].ability
        plate, rows = self._rows(len(options), key)
        frames, text = self._theme.frames, self._theme.text
        frames.window(screen, plate)
        text.draw(screen, QUESTIONS[key], (plate.x + PAD + 4, plate.y + PAD), BRASS_LIGHT)
        for i, (row, option) in enumerate(zip(rows, options)):
            hover = bool(row.collidepoint(mouse))
            frames.slot(screen, row, BRASS_LIGHT if hover else GLASS_EDGE, hover)
            self._theme.keys.draw(screen, f"slot_{i + 1}", (row.x + 6, row.y + 6))
            if option.icon:
                screen.blit(self._icons.icon(world, option.icon, ICON), (row.x + 34, row.y + 2))
            many = f" x{option.count}" if option.count > 1 else ""
            text.draw(screen, option.name + many, (row.x + 72, row.y + 3), BODY)
            effect = option.effect[:1].upper() + option.effect[1:]
            text.draw(screen, effect, (row.x + 72, row.y + 19), MUTED)
