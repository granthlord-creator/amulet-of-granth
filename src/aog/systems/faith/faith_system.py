"""
Classes or Structs:
    FaithSystem: Watches what the hero does and tells their god.

Purpose:
    This module recognises the deeds that gods care about.
    Commands, deaths and stairs report here, so no other rule needs to know any god.
    It also lets the hero join a god at an altar.

Description:
    FaithSystem is an Observer of the rules and hands every deed to the FavourLedger.
    Monsters remember whether they ever noticed the hero, which settle updates after each action.
    It holds no state of its own, so one instance serves the live world and every simulated copy.
"""

from __future__ import annotations

from aog.components.faith_component import FaithComponent
from aog.content.constants import SLEEPING
from aog.content.content_registry import ContentRegistry
from aog.content.god_template import GodTemplate
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.favour_changed_event import FavourChangedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.systems.faith.constants import (
    CHAMPION_BEATEN,
    CROWD,
    CROWD_BEATEN,
    CROWDED,
    CROWDED_KILL,
    FIGHT_OVER_TURNS,
    JOIN_FAVOUR,
    NOTICED_SHARE,
    SLEEPER_SPARED,
    UNNOTICED_KILL,
    UNSEEN_FLOOR,
)
from aog.systems.faith.duel_rules import DuelRules
from aog.systems.faith.favour_ledger import FavourLedger
from aog.systems.faith.foe_watch import FoeWatch


class FaithSystem:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self.ledger = FavourLedger(content)

    def altar_here(self, world: World) -> GodTemplate | None:
        """The god whose altar the hero stands on."""
        return self._content.gods.get(world.altars.get(world.hero.position.point, ""))

    def join(self, world: World, god: GodTemplate, events: list[BaseEvent]) -> bool:
        """Follow the god from now on; whatever another god thought of the hero is lost."""
        old = self.ledger.god_of(world.hero.faith)
        if old is god:
            return False
        DuelRules.end(world)
        world.hero.faith = FaithComponent(god.key, JOIN_FAVOUR)
        if old is not None:
            world.log(f"You turn your back on {old.name}.")
        world.log(f"You now follow {god.name}, {god.title}.")
        world.log(god.says(god.greeting))
        events.append(FavourChangedEvent(god.key, JOIN_FAVOUR))
        return True

    def hates(self, world: World, deed: str) -> str | None:
        """The name of the hero's god if this deed is the one it can't forgive."""
        god = self.ledger.god_of(world.hero.faith)
        return god.name if god is not None and deed and god.hate.deed == deed else None

    def on_kill(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        """Judge a kill while the others in the fight still stand as they did."""
        faith = world.hero.faith
        if faith is None or victim.monster is None:
            return
        woke = any(isinstance(e, MonsterNoticedEvent) and e.eid == victim.eid for e in events)
        if victim.awareness.met or woke:
            victim.awareness.met = True
            faith.foes.add(victim.eid)
            faith.foe_turn = world.turn
        else:
            self.ledger.judge(world, UNNOTICED_KILL, world.floor, events)
        if len(FoeWatch.after(world)) >= CROWDED:
            self.ledger.judge(world, CROWDED_KILL, world.floor, events)
        if victim.monster.champion is not None:
            self.ledger.judge(world, CHAMPION_BEATEN, world.floor, events)

    def settle(self, world: World, events: list[BaseEvent]) -> None:
        """After an action: let monsters remember the hero and see whether a fight is over."""
        for monster in world.monsters():
            if monster.awareness.aware:
                monster.awareness.met = True
            elif self._sleeps(monster) and world.spotted(monster):
                monster.awareness.seen_asleep = True
        faith = world.hero.faith
        if faith is None:
            return
        DuelRules.settle(world)
        foes = FoeWatch.after(world)
        if foes:
            faith.foes |= {m.eid for m in foes if FoeWatch.counts(m)}
            faith.foe_turn = world.turn
        elif world.turn - faith.foe_turn >= FIGHT_OVER_TURNS:
            self._end_fight(world, faith, events)

    def leave(self, world: World, down: bool, events: list[BaseEvent]) -> None:
        """Judge a whole floor at the moment the hero takes its stairs."""
        faith = world.hero.faith
        if faith is None:
            return
        if not FoeWatch.after(world):
            self._end_fight(world, faith, events)
        faith.foes.clear()
        DuelRules.end(world)
        mark = f"{world.floor}:left"
        if not down or mark in faith.tally:
            return
        faith.tally[mark] = 1
        if any(m.awareness.seen_asleep and self._sleeps(m) for m in world.monsters()):
            self.ledger.judge(world, SLEEPER_SPARED, world.floor, events)
        residents = [m for m in world.entities[1:] if FoeWatch.counts(m)]
        noticed = sum(m.awareness.met for m in residents)
        if residents and noticed * NOTICED_SHARE < len(residents):
            self.ledger.judge(world, UNSEEN_FLOOR, world.floor, events)

    def _end_fight(self, world: World, faith: FaithComponent, events: list[BaseEvent]) -> None:
        """A fight is won against everyone in it who is dead now."""
        if not faith.foes:
            return
        fallen = sum(not m.alive for m in world.entities[1:] if m.eid in faith.foes)
        faith.foes.clear()
        if fallen >= CROWD:
            self.ledger.judge(world, CROWD_BEATEN, world.floor, events)

    @staticmethod
    def _sleeps(monster: Entity) -> bool:
        assert monster.monster is not None
        return monster.monster.pastime.kind == SLEEPING and not monster.awareness.aware
