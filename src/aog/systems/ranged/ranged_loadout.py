"""
Classes or Structs:
    RangedLoadout: Frozen view of the worn launcher and the ammunition in the ammo slot.

Purpose:
    This module answers whether the player can shoot right now and with what.
    The hotbar, the targeting overlay and the shot itself all need the same answer.
    It also explains in plain words why a shot is not possible.

Description:
    RangedLoadout is a frozen slotted dataclass built by the of class method from worn gear.
    A launcher is any worn weapon with a launcher type, and ammo must name the same type.
    The problem property returns a reason string, or None when the launcher is ready to fire.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.constants import AMMO_NAMES, HAND_SLOTS, LAUNCHER_NAMES
from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.ecs.entity import Entity

AMMO_SLOT = "ammo"


@dataclass(frozen=True, slots=True)
class RangedLoadout:
    launcher_key: str | None = None
    launcher: ItemTemplate | None = None
    ammo_key: str | None = None
    ammo: ItemTemplate | None = None

    @classmethod
    def of(cls, player: Entity, content: ContentRegistry) -> RangedLoadout:
        worn = player.equipment.slots if player.equipment is not None else {}
        launcher_key = next(
            (worn[s] for s in HAND_SLOTS if s in worn and content.item(worn[s]).is_launcher), None
        )
        ammo_key = worn.get(AMMO_SLOT)
        return cls(
            launcher_key,
            content.item(launcher_key) if launcher_key else None,
            ammo_key,
            content.item(ammo_key) if ammo_key else None,
        )

    @property
    def problem(self) -> str | None:
        if self.launcher is None:
            return "No ranged weapon"
        wanted = AMMO_NAMES.get(self.launcher.launcher, "ammo")
        if self.ammo is None:
            return f"No {wanted} in the ammo slot"
        if self.ammo.launcher != self.launcher.launcher:
            name = LAUNCHER_NAMES.get(self.launcher.launcher, "launcher").lower()
            return f"{self.ammo.name} don't fit a {name}; it needs {wanted}"
        return None

    @property
    def ready(self) -> bool:
        return self.problem is None

    @property
    def label(self) -> str | None:
        if not self.ready or self.launcher is None:
            return None
        return f"Fire {LAUNCHER_NAMES.get(self.launcher.launcher, 'Bow')}"
