"""
Classes or Structs:
    None

Purpose:
    This module tests travelling between floors.
    Floors must stay exactly as you left them, wounded monsters included.
    Going back to an old floor must not refill the Sands of Time.

Description:
    Tests move the player onto stairs and send TakeStairsCommand records through a Timeline.
    The floor's GameMap object must be the very same one after returning.
    Monster health is set by hand before leaving so it can be recognised later.
"""

from __future__ import annotations


def test_floors_persist_when_you_go_back_up(kit):
    tl = kit.timeline(8)
    world = tl.world
    floor1 = world.game_map
    world.monsters()[0].health.hp = 1
    world.player.position.move_to(*floor1.stairs_down)
    kit.step(tl, "stairs")
    assert tl.world.floor == 2
    floor2 = tl.world.game_map
    tl.world.player.position.move_to(*floor2.stairs_up)
    tl.sand = 0
    kit.step(tl, "stairs")
    world = tl.world
    assert world.floor == 1 and world.game_map is floor1
    assert world.player.position.point == floor1.stairs_down
    assert any(m.health.hp == 1 for m in world.monsters())
    assert tl.sand == 0
