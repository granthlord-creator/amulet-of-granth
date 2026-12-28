"""
Classes or Structs:
    ClassEchoRegistry: Finds the Echo rules of a class.

Purpose:
    This module is the list of all class Echoes.
    EchoSystem only knows this list and never a single class.
    A class without rules of its own gets the plain Echo that repeats the erased turns.

Description:
    ClassEchoRegistry is a registry of Strategies, built once with a shared EchoToolkit.
    The keys are those of classes json, and EchoState stores the key of its rules.
    The Strategies hold no state, so one of each serves every world and every peek.
"""

from __future__ import annotations

from aog.systems.echo.kinds.already_dead import AlreadyDead
from aog.systems.echo.kinds.arrows_from_tomorrow import ArrowsFromTomorrow
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.systems.echo.kinds.blood_burst import BloodBurst
from aog.systems.echo.kinds.bridge_of_light import BridgeOfLight
from aog.systems.echo.kinds.echo_toolkit import EchoToolkit
from aog.systems.echo.kinds.erased_wounds import ErasedWounds
from aog.systems.echo.kinds.fall_guy import FallGuy
from aog.systems.echo.kinds.fusion import Fusion
from aog.systems.echo.kinds.living_flask import LivingFlask
from aog.systems.echo.kinds.thousand_fists import ThousandFists

CLASS_ECHOES: tuple[type[BaseClassEcho], ...] = (
    AlreadyDead,
    FallGuy,
    ErasedWounds,
    BridgeOfLight,
    ThousandFists,
    ArrowsFromTomorrow,
    LivingFlask,
    BloodBurst,
    Fusion,
)


class ClassEchoRegistry:
    def __init__(self, kit: EchoToolkit) -> None:
        self._plain = BaseClassEcho(kit)
        self._by_key = {kind.key: kind(kit) for kind in CLASS_ECHOES}

    def of(self, key: str) -> BaseClassEcho:
        return self._by_key.get(key, self._plain)
