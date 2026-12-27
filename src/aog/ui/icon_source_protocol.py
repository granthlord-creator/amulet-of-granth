"""
Classes or Structs:
    IconSourceProtocol: Anything the hotbar can paint as a coloured seal with a glyph.

Purpose:
    This module lets the hotbar draw abilities and spells with the same painter.
    The painter only needs a name, a short glyph and a colour.
    New kinds of hotbar entries can join without the painter importing them.

Description:
    IconSourceProtocol is a typing Protocol with three read-only attributes.
    BaseAbility and BaseSpell both satisfy it through their class attributes.
    It is a pure type with no runtime cost.
"""

from __future__ import annotations

from typing import Protocol

from aog.core.types import Color


class IconSourceProtocol(Protocol):
    display_name: str
    glyph: str
    icon_color: Color
