from gothonweb.planisphere import *


def test_room():
    gold = Room(
        "GoldRoom",
        """This room has gold in it you can grab. There's a
                door to the north.""",
    )
    assert gold.name == "GoldRoom"
    assert gold.paths == {}


def test_room_paths():
    center = Room("Center", "Test room in the center.")
    north = Room("North", "Test room in the north.")
    south = Room("South", "Test room in the south.")

    center.add_paths({"north": north, "south": south})

    assert center.go("north") == north
    assert center.go("south") == south


def test_map():
    start = Room("Start", "You can go west and down a hole.")
    west = Room("West", "There are trees here, you can go east.")
    down = Room("Dungeon", "It's dark down here, you can go up.")

    start.add_paths({"west": west, "down": down})
    west.add_paths({"east": start})
    down.add_paths({"up": start})

    assert start.go("west") == west
    assert start.go("west").go("east") == start
    assert start.go("down").go("up") == start


def test_gothon_game_map():
    # Start Room
    start_room = load_room(START)

    # bad choices lead to right deaths
    assert start_room.go('shoot!') == death_shot
    assert start_room.go('dodge!') == death_dodge

    # correct move leads to weapon armory
    room = start_room.go('tell a joke')
    assert room == laser_weapon_armory


def test_laser_weapon_armory():
    """Test bomb logic including random bomb code"""
    assert laser_weapon_armory is not None

    # correct code -> bridge
    assert laser_weapon_armory.go(BOMB_CODE) == the_bridge

    # wrong code -> death
    assert laser_weapon_armory.go("9999") == death_wrong_code
    assert laser_weapon_armory.go("*") == death_wrong_code  # wildcard fallback


def test_the_bridge():
    assert the_bridge.go("throw the bomb") == death_shot
    assert the_bridge.go("slowly place the bomb") == escape_pod


def test_escape_pod():
    """Ensure correct pod wins, wrong pod dies"""
    assert escape_pod.go(RIGHT_POD) == the_end_winner
    assert escape_pod.go("1") == death_wrong_pod if RIGHT_POD != "1" else True
    assert escape_pod.go("*") == death_wrong_pod


def test_available_actions_and_start():
    assert set(central_corridor.available_actions()) == {"shoot!", "dodge!", "tell a joke", "fight"}
    assert get_start() == START == 'central_corridor'
    assert 'default' in available_maps()
