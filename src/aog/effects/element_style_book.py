"""
Classes or Structs:
    ElementStyleBook: Finds the particle styles that belong to a colour of magic.

Purpose:
    This module tells a poison cloud from a wall of fire.
    Projectiles and ground zones only carry a colour, and every spell colour stands for its schools.
    Duo spells mix the particles of both of their schools.

Description:
    ElementStyleBook reads the spells and elements once and maps each colour to its styles.
    Colours it does not know, such as those of arrows, give an empty answer.
    It is an immutable lookup that is shared by the feedback classes and the ambient emitter.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.types import Color
from aog.effects.particle_style import ParticleStyle
from aog.effects.particle_styles import ELEMENT_STYLES, SCHOOL_STYLES


class ElementStyleBook:
    def __init__(self, content: ContentRegistry) -> None:
        self._styles: dict[Color, tuple[ParticleStyle, ...]] = {}
        for element in content.elements.values():
            if element.key in ELEMENT_STYLES:
                self._styles[element.color] = (ELEMENT_STYLES[element.key],)
        for spell in content.spells.values():
            styles = tuple(SCHOOL_STYLES[s] for s in spell.schools if s in SCHOOL_STYLES)
            if styles:
                self._styles[spell.color] = styles

    def of(self, color: Color) -> tuple[ParticleStyle, ...]:
        return self._styles.get(color, ())
