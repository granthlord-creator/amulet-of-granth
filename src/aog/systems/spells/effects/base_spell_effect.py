"""
Classes or Structs:
    BaseSpellEffect: Abstract Strategy for one kind of effect step, such as damage or push.

Purpose:
    This module defines the building block that every data-driven spell is made of.
    A spell is a list of steps, and each step is resolved by one of these Strategies.
    New mechanics, such as summons later on, plug in as a new step type.

Description:
    BaseSpellEffect is the Strategy interface with a key and an apply method.
    Apply receives the shared SpellContext, the victim or caster and the step's SpellEffectSpec.
    Concrete effects get their collaborators through the constructor and never use globals.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.spells.spell_context import SpellContext


class BaseSpellEffect(ABC):
    key: str = ""

    @abstractmethod
    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        """Resolve this step on target, which is the victim or, for self steps, the caster."""
