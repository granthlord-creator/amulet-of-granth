"""
Classes or Structs:
    AlreadyDead: The Warrior's Echo, which kills again what died in the erased turns.

Purpose:
    This module makes a kill survive the rewind that erased it.
    The toughest enemy that died is doomed, and the Echo strikes it down once more for certain.
    If the Echo falls first, the enemy keeps its life, so the Warrior has to protect it.

Description:
    AlreadyDead is a class Echo Strategy that keeps the doomed enemies in the foes of EchoState.
    The kill comes on the turn it came before, wherever the enemy has gone in the meantime.
    It repeats the killing blow a few times, because bones and Timeworn Champions get up once.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import EchoState
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.echo_deed_event import EchoDeedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.echo.constants import DEAD_MAN, DOOMED, FINAL_TRIES, STAND_TURNS
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho


class AlreadyDead(BaseClassEcho):
    key = "warrior"

    def release(self, world: World, echo: EchoState) -> None:
        fallen = {eid for turn in echo.turns for eid in turn.slain}
        doomed = [m for m in world.monsters() if m.eid in fallen]
        doomed.sort(key=lambda m: (-m.health.base_max_hp, -m.combat.base_attack, m.eid))
        mods = self.mods(world)
        for foe in doomed[: 2 if mods.has(mk.TWO_GRAVES) else 1]:
            echo.foes.append(foe.eid)
            foe.status.buffs[DOOMED] = 2 * len(echo.turns) + 2
            if mods.has(mk.DEAD_MAN_WALKING):
                foe.status.buffs[DEAD_MAN] = 2 * len(echo.turns) + 2

    def greeting(self, world: World, echo: EchoState) -> str:
        names = [m.name for m in world.monsters() if m.eid in echo.foes]
        if not names:
            return super().greeting(world, echo)
        return f"Your Echo remembers killing the {' and the '.join(names)}."

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        if echo.replayed:
            with EchoScope(world, echo):
                cost = self.kit.steps.fight(world, events)
            echo.left -= 1
            return cost
        turn, swift = echo.turns[echo.next_turn], self.mods(world).has(mk.SWIFT_FATE)
        due = [eid for eid in echo.foes if swift or eid in turn.slain]
        if not due or swift:
            cost = self.relive(world, echo, events)
        else:
            echo.next_turn += 1
            cost = turn.cost
        for eid in due:
            self._finish(world, echo, world.entity(eid), events)
        if due and not echo.foes and self.mods(world).has(mk.STAND_IN):
            echo.next_turn, echo.left = len(echo.turns), STAND_TURNS
        return cost

    def _finish(
        self, world: World, echo: EchoState, foe: Entity, events: list[BaseEvent]
    ) -> None:
        """Appear beside a doomed enemy and end it."""
        echo.foes.remove(foe.eid)
        if not foe.alive:
            return
        with EchoScope(world, echo) as state:
            body = state.body
            beside = AbilityTargeting.landing_beside(world, body, foe, behind=False)
            if beside is not None and body.position.distance_to(foe.position) != 1:
                self.kit.steps.move(world, beside, events)
            world.log(f"Your Echo has already killed the {foe.name}.", heard=True)
            events.append(EchoDeedEvent(self.key, foe.position.point, body.position.point))
            events.append(AttackHitEvent(body.eid, foe.eid, foe.health.hp, True, 0))
            for _ in range(FINAL_TRIES):
                if foe.alive:
                    foe.health.gate = foe.health.hp = 0
                    self.kit.death.kill(world, foe, events)

    def end(self, world: World, echo: EchoState, events: list[BaseEvent], fell: bool) -> None:
        if fell and any(world.entity(eid).alive for eid in echo.foes):
            world.log("Death lets go of what your Echo had claimed.", heard=True)

    def dismiss(self, world: World, echo: EchoState) -> None:
        for monster in world.monsters():
            monster.status.buffs.pop(DOOMED, None)
            monster.status.buffs.pop(DEAD_MAN, None)
