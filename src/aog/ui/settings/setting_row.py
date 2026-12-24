"""
Classes or Structs:
    SettingRow: One line of the settings page with its value and its actions.

Purpose:
    This module lets the page show volumes, choices, switches and buttons in the same way.
    The page never needs to know what a row changes.
    Adding a setting means adding one row and no drawing code.

Description:
    SettingRow is a frozen dataclass that holds small functions (Strategy pattern).
    The value function gives the text, change moves one step, and pick sets a bar directly.
    A row without a value function is a button that returns its PageAction.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from aog.ui.settings.base_settings_page import PageAction


@dataclass(frozen=True, slots=True)
class SettingRow:
    label: str
    value: Callable[[], str] | None = None
    change: Callable[[int], None] = lambda step: None
    fraction: Callable[[], float] | None = None
    pick: Callable[[float], None] | None = None
    header: str = ""
    action: PageAction = PageAction.STAY

    @property
    def is_button(self) -> bool:
        return self.value is None
