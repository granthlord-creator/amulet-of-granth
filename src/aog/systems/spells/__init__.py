"""
Classes or Structs:
    None

Purpose:
    This package holds every spell of the seven schools and the duo spells between them.
    Spells are aimed with the mouse and either strike at once or fly as projectiles.
    Monsters cast through the same registry, so their spells follow the same rules.

Description:
    BaseSpell is the Strategy interface and SpellRegistry collects every concrete spell.
    CastSpellCommand looks a spell up by key and pays its cooldown through the registry.
    Projectile spells use ProjectileSystem and lingering spells use ZoneSystem.
"""

from __future__ import annotations

from aog.systems.spells.base_spell import BaseSpell
from aog.systems.spells.spell_registry import SpellRegistry

__all__ = ["BaseSpell", "SpellRegistry"]
