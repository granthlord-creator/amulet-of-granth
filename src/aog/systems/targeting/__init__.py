"""
Classes or Structs:
    None

Purpose:
    This package holds the shared vocabulary for aiming spells and shots with the mouse.
    Spells and ranged weapons describe their aim the same way, so one overlay draws both.
    Nothing here changes the world.

Description:
    TargetPreview is the immutable value describing a path and an area.
    TargetingProviderProtocol is the interface each aimed system satisfies.
    Both are plain types with no threading concerns.
"""

from __future__ import annotations

from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.targeting.targeting_provider_protocol import TargetingProviderProtocol

__all__ = ["TargetPreview", "TargetingProviderProtocol"]
