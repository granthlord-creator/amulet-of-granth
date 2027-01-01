"""
Classes or Structs:
    DivineAbilities: Builds every ability that a god can lend.

Purpose:
    This module keeps the long list of divine gifts out of the AbilityRegistry.
    Adding a power for a god means adding one line here.
    The registry doesn't need to know which ability belongs to which god.

Description:
    DivineAbilities is a Factory with a single method.
    The systems that the abilities need are handed in by the registry.
    Gods json decides who lends what, and at how much Favour.
"""

from __future__ import annotations

from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.abilities.divine.dawn_ability import DawnAbility
from aog.systems.abilities.divine.day_that_was_ability import DayThatWasAbility
from aog.systems.abilities.divine.encore_ability import EncoreAbility
from aog.systems.abilities.divine.first_spell_ability import FirstSpellAbility
from aog.systems.abilities.divine.flare_ability import FlareAbility
from aog.systems.abilities.divine.footnote_ability import FootnoteAbility
from aog.systems.abilities.divine.forget_ability import ForgetAbility
from aog.systems.abilities.divine.give_back_ability import GiveBackAbility
from aog.systems.abilities.divine.leave_light_ability import LeaveLightAbility
from aog.systems.abilities.divine.lend_tomorrow_ability import LendTomorrowAbility
from aog.systems.abilities.divine.never_mind_ability import NeverMindAbility
from aog.systems.abilities.divine.set_anvil_ability import SetAnvilAbility
from aog.systems.abilities.divine.supper_ability import SupperAbility
from aog.systems.abilities.divine.tell_story_ability import TellStoryAbility
from aog.systems.abilities.divine.temper_ability import TemperAbility
from aog.systems.abilities.divine.thicket_ability import ThicketAbility
from aog.systems.abilities.divine.walk_it_off_ability import WalkItOffAbility
from aog.systems.abilities.duel_ability import DuelAbility
from aog.systems.abilities.silence_ability import SilenceAbility
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem


class DivineAbilities:
    @staticmethod
    def build(
        stats: StatsSystem, zones: ZoneSystem, afflictions: AfflictionSystem
    ) -> list[BaseAbility]:
        return [
            SetAnvilAbility(stats, zones),
            TemperAbility(stats),
            SilenceAbility(stats, zones),
            ForgetAbility(stats),
            SupperAbility(stats),
            ThicketAbility(stats, zones),
            FlareAbility(stats),
            LeaveLightAbility(stats, zones),
            NeverMindAbility(stats),
            FootnoteAbility(stats),
            DuelAbility(stats),
            EncoreAbility(stats),
            WalkItOffAbility(stats),
            TellStoryAbility(stats),
            GiveBackAbility(stats, afflictions),
            LendTomorrowAbility(stats),
            DawnAbility(stats),
            FirstSpellAbility(stats),
            DayThatWasAbility(stats),
        ]
