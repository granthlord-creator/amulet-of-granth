"""
Classes or Structs:
    None

Purpose:
    This package holds every spell of the seven schools and the duo spells between them.
    Spells are aimed with the mouse and either strike at once or fly as projectiles.
    Monsters cast through the same registry, so their spells follow the same rules.

Description:
    BaseSpell is the Strategy interface, DataSpell implements it from spells json data.
    SpellRegistry collects every spell and wires costs, learning, payloads and zone effects.
    Projectile spells use ProjectileSystem and lingering spells use ZoneSystem.
"""

from __future__ import annotations

from aog.systems.spells.base_spell import BaseSpell
from aog.systems.spells.spell_registry import SpellRegistry

__all__ = ["BaseSpell", "SpellRegistry"]
