"""
Classes or Structs:
    PaceTraits: Traits that depend on moving, standing still or changing weapons.

Purpose:
    This module covers the traits that are about time and footwork.
    Steady rewards an archer who holds still, and Quick-handed one who swaps weapons.
    Springing gives back the step after a kill.

Description:
    PaceTraits is a stateless rule Strategy called by the commands of the hero.
    The steady_aim buff is set after a turn without a step and removed by the next step.
    All of it lives in the buffs of the hero, so rewinding works by itself.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.crafts.constants import CRANE
from aog.systems.gear_traits.constants import SPRINGING, STEADY_AIM
from aog.systems.traits.modifiers import Modifiers
from aog.systems.trinkets.constants import SLIPPERY

HANDS = frozenset({"hand1", "hand2"})
FREE_STEPS = ("free_move", CRANE, SPRINGING, SLIPPERY)
FREE_HITS = ("free_move", CRANE)


class PaceTraits:
    @staticmethod
    def free_step(player: Entity) -> bool:
        """Spend one reason, and only one, why the next step takes no time."""
        return PaceTraits._spend(player, FREE_STEPS)

    @staticmethod
    def free_hit(player: Entity) -> bool:
        """Spend one reason why the next attack takes no time."""
        return PaceTraits._spend(player, FREE_HITS)

    @staticmethod
    def _spend(player: Entity, reasons: tuple[str, ...]) -> bool:
        ready = next((key for key in reasons if key in player.status.buffs), None)
        if ready is None:
            return False
        del player.status.buffs[ready]
        return True

    @staticmethod
    def settle(player: Entity, mods: Modifiers, moved: bool) -> None:
        """Note whether the hero stood still for this turn."""
        if moved or not mods.has(mk.STEADY):
            player.status.buffs.pop(STEADY_AIM, None)
        else:
            player.status.buffs[STEADY_AIM] = 1

    @staticmethod
    def shot_factor(player: Entity, mods: Modifiers) -> float:
        return 1 + mods.get(mk.STEADY) / 100 if STEADY_AIM in player.status.buffs else 1.0

    @staticmethod
    def swap_time(mods: Modifiers, slot: str, usual: int) -> int:
        return 0 if slot in HANDS and mods.has(mk.QUICK_HANDED) else usual
