"""
Classes or Structs:
    EchoToolkit: The game systems a class Echo may use.

Purpose:
    This module hands every class Echo the same set of tools.
    Echoes strike, shoot, cast spells and lay zones, so they need many systems at once.
    One bundle keeps their constructors equal, which makes the registry simple.

Description:
    EchoToolkit is a frozen dataclass built once by GameRules, as plain dependency injection.
    It only holds references to stateless services and never any game state.
    Tests can replace single services with dataclasses.replace.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.systems.abilities.ability_registry import AbilityRegistry
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.brew_rules import BrewRules
from aog.systems.crafts.flask_rules import FlaskRules
from aog.systems.death_system import DeathSystem
from aog.systems.echo.echo_performer import EchoPerformer
from aog.systems.echo.echo_replayer import EchoReplayer
from aog.systems.echo.echo_steps import EchoSteps
from aog.systems.fov_system import FovSystem
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.spells.spell_registry import SpellRegistry
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.oath_rules import OathRules
from aog.systems.zones.zone_system import ZoneSystem


@dataclass(frozen=True, slots=True)
class EchoToolkit:
    stats: StatsSystem
    fov: FovSystem
    combat: CombatSystem
    death: DeathSystem
    afflictions: AfflictionSystem
    zones: ZoneSystem
    abilities: AbilityRegistry
    spells: SpellRegistry
    ranged: RangedSystem
    brews: BrewRules
    flasks: FlaskRules
    performer: EchoPerformer
    replayer: EchoReplayer
    steps: EchoSteps
    oath: OathRules
