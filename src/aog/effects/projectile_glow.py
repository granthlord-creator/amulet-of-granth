"""
Classes or Structs:
    None

Purpose:
    This module decides which missiles shine and which are only wood and steel.
    A plain arrow must stay dark, while a burning arrow should light its path.
    The light collector and the ambient emitter must agree, so they both ask here.

Description:
    The shines function treats every spell missile that is not an arrow as glowing.
    An arrow glows only when its spell belongs to a school that gives off light.
    It is a pure function that reads the projectile and the spell content.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.ecs.projectile import Projectile

BRIGHT_SCHOOLS = frozenset({"fire", "frost", "lightning"})


def shines(projectile: Projectile, content: ContentRegistry) -> bool:
    if projectile.style != "arrow":
        return True
    spell = content.spells.get(str(projectile.data.get("spell", "")))
    return spell is not None and not BRIGHT_SCHOOLS.isdisjoint(spell.schools)
