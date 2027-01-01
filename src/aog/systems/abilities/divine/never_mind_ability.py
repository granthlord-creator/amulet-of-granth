"""
Classes or Structs:
    NeverMindAbility: Ozmund's first gift, which makes everyone forget what they were doing.

Purpose:
    This module cancels everything that enemies have announced.
    Slams, calls and arrows that are about to fly never come.
    Reading the warnings on the floor becomes worth even more.

Description:
    NeverMindAbility removes the waiting zones and shots of enemies and interrupts their brains.
    Shots that already fly still land.
    A boss falls for it only once in a fight, which the FaithComponent remembers.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem


class NeverMindAbility(BaseAbility):
    key = c.NEVER_MIND
    display_name = "Never Mind"
    summary = "Enemies forget their plans."
    cooldown = 30
    description = (
        "Everyone in sight forgets the attack, call or spell they had begun. "
        "Bosses only once per fight."
    )
    glyph = "NM"
    icon_color = (197, 138, 255)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def reach_text(self, player: Entity) -> str:
        return "in sight"

    def _confused(self, world: World, player: Entity) -> list[Entity]:
        """Everyone in sight who is up to something and would fall for it."""
        faith = player.faith
        assert faith is not None
        busy = {z.owner_eid for z in world.zones if z.hurts_player}
        busy |= {p.owner_eid for p in world.projectiles if p.held}
        found = []
        for monster in filter(world.spotted, world.monsters()):
            assert monster.monster is not None
            brain = monster.monster.brain
            plans = brain.is_calling or brain.drumming or brain.ringing or monster.eid in busy
            wise = BossRules.is_boss(monster) and self._mark(monster) in faith.uses
            if plans and not wise:
                found.append(monster)
        return found

    @staticmethod
    def _mark(boss: Entity) -> str:
        return f"{c.NEVER_MIND}:{boss.eid}"

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._confused(world, player) else "Nobody is up to anything"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert player.faith is not None
        confused = self._confused(world, player)
        owners = {m.eid for m in confused}
        world.zones = [
            z for z in world.zones if not (z.hurts_player and z.owner_eid in owners)
        ]
        world.projectiles = [
            p for p in world.projectiles if not (p.held and p.owner_eid in owners)
        ]
        for monster in confused:
            assert monster.monster is not None
            monster.monster.brain.interrupt()
            if BossRules.is_boss(monster):
                player.faith.uses[self._mark(monster)] = 1
            events.append(StatusAppliedEvent(monster.eid, c.NEVER_MIND, 0))
        world.log("And then they all... wait. What was it?")
        return self._stats.move_time(player)
