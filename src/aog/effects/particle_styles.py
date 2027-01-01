"""
Classes or Structs:
    None

Purpose:
    This module is the palette of everything that flies, drifts or glows.
    Each school of magic and each kind of air has one entry.
    Tuning how fire feels means changing numbers here and nowhere else.

Description:
    The constants are shared ParticleStyle Flyweights.
    SCHOOL_STYLES maps a school of magic to its style, and DRIFT_STYLES names the air of a biome.
    Negative gravity makes a particle rise, and veiled ones are hidden outside the hero's sight.
"""

from __future__ import annotations

from aog.effects.particle_style import ParticleShape, ParticleStyle

PLAIN = ParticleStyle()
MAGIC = ParticleStyle(gravity=60.0, drag=3.5, lift=20.0, glow=0.5)
SPARK_STREAK = ParticleStyle(ParticleShape.STREAK, gravity=260.0, lift=30.0, glow=0.4)
EMBER = ParticleStyle(
    ramp=((255, 232, 150), (255, 170, 56), (236, 92, 28), (110, 30, 20)),
    gravity=-110.0,
    drag=3.4,
    lift=30.0,
    sway=60.0,
    glow=0.7,
)
SHARD = ParticleStyle(
    ramp=((214, 240, 255), (130, 206, 255), (84, 134, 206)),
    gravity=190.0,
    drag=4.0,
    lift=40.0,
    glow=0.45,
    twinkle=True,
)
BOLT_SPARK = ParticleStyle(
    ParticleShape.STREAK,
    ramp=((255, 252, 200), (252, 236, 110), (150, 130, 240)),
    gravity=0.0,
    drag=5.0,
    lift=0.0,
    glow=0.8,
)
BUBBLE = ParticleStyle(
    ramp=((180, 250, 96), (108, 214, 60), (44, 96, 40)),
    gravity=-70.0,
    drag=3.6,
    lift=10.0,
    sway=70.0,
    glow=0.35,
)
GORE = ParticleStyle(
    ramp=((255, 90, 90), (200, 26, 44), (84, 8, 24)), gravity=460.0, drag=2.6, glow=0.15
)
GUST = ParticleStyle(
    ParticleShape.STREAK,
    ramp=((236, 255, 248), (170, 220, 204), (70, 100, 96)),
    gravity=0.0,
    drag=2.6,
    lift=0.0,
    glow=0.2,
)
CHIP = ParticleStyle(
    ramp=((206, 172, 118), (142, 108, 68), (74, 56, 40)), gravity=640.0, drag=1.8, lift=120.0
)
SMOKE = ParticleStyle(
    ParticleShape.PUFF,
    ramp=((92, 80, 78), (58, 52, 54), (22, 20, 24)),
    gravity=-46.0,
    drag=2.2,
    lift=10.0,
    sway=20.0,
)
DUST = ParticleStyle(
    ramp=((118, 106, 100), (84, 74, 72), (52, 46, 46)), gravity=-8.0, drag=5.0, lift=6.0
)

ASH_MOTE = ParticleStyle(
    ramp=((40, 36, 38), (128, 120, 118), (128, 120, 118), (40, 36, 38)),
    gravity=5.0,
    drag=0.4,
    lift=0.0,
    sway=16.0,
    veiled=True,
)
DUST_MOTE = ParticleStyle(
    ramp=((30, 32, 36), (118, 118, 112), (104, 106, 104), (30, 32, 36)),
    gravity=3.0,
    drag=0.4,
    lift=0.0,
    sway=12.0,
    veiled=True,
)
EMBER_MOTE = ParticleStyle(
    ramp=((150, 50, 16), (255, 160, 62), (230, 96, 30), (70, 20, 14)),
    gravity=-9.0,
    drag=0.6,
    lift=0.0,
    sway=26.0,
    glow=0.55,
    twinkle=True,
    veiled=True,
)
SPORE = ParticleStyle(
    ramp=((30, 50, 26), (176, 222, 110), (120, 190, 80), (20, 36, 20)),
    gravity=-4.0,
    drag=0.5,
    lift=0.0,
    sway=22.0,
    glow=0.45,
    veiled=True,
)
SNOW = ParticleStyle(
    ramp=((60, 80, 110), (226, 242, 255), (190, 220, 250), (50, 70, 100)),
    gravity=9.0,
    drag=0.5,
    lift=0.0,
    sway=14.0,
    glow=0.2,
    twinkle=True,
    veiled=True,
)

SCHOOL_STYLES: dict[str, ParticleStyle] = {
    "fire": EMBER,
    "frost": SHARD,
    "lightning": BOLT_SPARK,
    "poison": BUBBLE,
    "blood": GORE,
    "wind": GUST,
    "earth": CHIP,
}
ELEMENT_STYLES: dict[str, ParticleStyle] = {
    "fire": EMBER,
    "frost": SHARD,
    "venom": BUBBLE,
    "storm": BOLT_SPARK,
}
GOLD_MOTE = ParticleStyle(
    ramp=((255, 244, 190), (246, 206, 110), (206, 160, 70)),
    gravity=-7.0,
    drag=1.0,
    lift=4.0,
    sway=14.0,
    glow=0.5,
    twinkle=True,
)
SILVER_MOTE = ParticleStyle(
    ramp=((255, 255, 255), (216, 226, 246), (170, 184, 216)),
    gravity=-5.0,
    drag=1.0,
    lift=3.0,
    sway=12.0,
    glow=0.4,
    twinkle=True,
)
DRIFT_STYLES: dict[str, tuple[ParticleStyle, ParticleStyle]] = {
    "dust": (DUST_MOTE, DUST_MOTE),
    "ash": (ASH_MOTE, EMBER_MOTE),
    "spore": (SPORE, SPORE),
    "snow": (SNOW, SNOW),
    "motes": (SILVER_MOTE, GOLD_MOTE),
}
