"""
Classes or Structs:
    EchoPalette: The colors and the matter that a class mixes into the golden sand.

Purpose:
    This module gives every class Echo a look of its own that still belongs to the Sands.
    Gold is always half of the mixture, and the other half tells the class.
    The ghost of the Echo is tinted with the same colors as its effects.

Description:
    EchoPalette is a frozen Flyweight, and PALETTES holds one for each class key.
    The matter is a ParticleStyle, so blood drips, steel sparks and smoke drifts.
    An unknown class gets the pure sand of the plain Echo.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color
from aog.effects.particle_style import ParticleShape, ParticleStyle
from aog.effects.particle_styles import BUBBLE, GORE, GUST, SMOKE

SAND_GOLD: Color = (255, 206, 92)
SAND_LIGHT: Color = (255, 240, 176)
GRAIN = ParticleStyle(
    ramp=((255, 248, 208), (255, 212, 98), (214, 146, 48), (96, 60, 22)),
    gravity=70.0,
    drag=3.0,
    lift=24.0,
    sway=26.0,
    glow=0.65,
    twinkle=True,
)
STEEL = ParticleStyle(
    ParticleShape.STREAK,
    ramp=((255, 255, 255), (196, 214, 236), (120, 138, 168)),
    gravity=120.0,
    drag=3.4,
    lift=20.0,
    glow=0.55,
)
RAGE = ParticleStyle(
    ramp=((255, 214, 120), (255, 92, 40), (190, 26, 26), (70, 8, 12)),
    gravity=-60.0,
    drag=3.0,
    lift=30.0,
    sway=30.0,
    glow=0.6,
)
RADIANCE = ParticleStyle(
    ramp=((255, 255, 255), (255, 246, 206), (255, 220, 130)),
    gravity=-90.0,
    drag=2.6,
    lift=20.0,
    glow=0.8,
    twinkle=True,
)
LEAF = ParticleStyle(
    ParticleShape.STREAK,
    ramp=((222, 255, 170), (128, 214, 96), (46, 110, 58)),
    gravity=40.0,
    drag=3.2,
    lift=16.0,
    sway=40.0,
    glow=0.4,
)
SPIRIT = ParticleStyle(
    ParticleShape.STREAK,
    ramp=((236, 255, 246), (104, 236, 196), (34, 130, 118)),
    gravity=0.0,
    drag=3.6,
    lift=0.0,
    glow=0.6,
)
SHADE = ParticleStyle(
    ramp=((220, 176, 255), (142, 84, 214), (54, 30, 96)),
    gravity=-30.0,
    drag=2.8,
    lift=14.0,
    sway=40.0,
    glow=0.35,
)


@dataclass(frozen=True, slots=True)
class EchoPalette:
    color: Color
    matter: ParticleStyle
    haze: ParticleStyle | None = None

    @property
    def shine(self) -> Color:
        """The color halfway between the class and the sand, for rings and lights."""
        red, green, blue = ((a + b) // 2 for a, b in zip(self.color, SAND_GOLD, strict=True))
        return red, green, blue


PLAIN_SAND = EchoPalette(SAND_GOLD, GRAIN)
PALETTES: dict[str, EchoPalette] = {
    "warrior": EchoPalette((196, 214, 236), STEEL),
    "rogue": EchoPalette((142, 84, 214), SHADE, SMOKE),
    "berserker": EchoPalette((236, 60, 36), RAGE),
    "paladin": EchoPalette((255, 250, 226), RADIANCE),
    "ranger": EchoPalette((128, 214, 96), LEAF),
    "monk": EchoPalette((104, 236, 196), SPIRIT),
    "alchemist": EchoPalette((140, 230, 80), BUBBLE),
    "blood_warlock": EchoPalette((214, 28, 52), GORE),
    "elementalist": EchoPalette((120, 170, 255), GUST),
}


def palette_of(kind: str) -> EchoPalette:
    return PALETTES.get(kind, PLAIN_SAND)
