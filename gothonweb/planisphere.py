import os
import random


class Room(object):
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.paths = {}

    def go(self, action):
        # support wildcard (*)
        return self.paths.get(action, self.paths.get('*'))

    def add_paths(self, paths):
        self.paths.update(paths)

    def available_actions(self):
        """Return explicit actions (exclude wildcard)."""
        return [key for key in self.paths.keys() if key != '*']


# ====== DYNAMIC GAME VARIABLES ======
# Defaults are deterministic for testing; set env vars to override.
DEFAULT_BOMB_CODE = os.getenv("BOMB_CODE", "123")
DEFAULT_RIGHT_POD = os.getenv("RIGHT_POD", "2")

BOMB_CODE = DEFAULT_BOMB_CODE
RIGHT_POD = DEFAULT_RIGHT_POD


# ====== ROOMS ======
central_corridor = Room("Central Corridor",
"""You are running to the Weapons Armory when suddenly a Gothon jumps out.
He's blocking the door and about to pull a weapon!
""")

laser_weapon_armory = Room("Laser Weapon Armory",
f"""You roll into the armory and scan for more Gothons. It's quiet...
You find the neutron bomb in a container with a keypad lock.

You need the 3-digit code.
You only have 10 tries before it locks forever.

(HINT dev only: {BOMB_CODE})
""")

the_bridge = Room("The Bridge",
"""You reach the Bridge with the bomb under your arm.
Five Gothons stare at you in shock. They haven't drawn weapons yet.
If you do something stupid... you die.
""")

escape_pod = Room("Escape Pod",
f"""You arrive at the escape pods. There are 5.
Some may be damaged, you don't have time to check.

Which pod do you take?
(HINT dev only: {RIGHT_POD})
""")

# ====== ENDINGS ======
death_shot = Room("Death",
"You try to shoot but the Gothon blasts you to pieces.")

death_dodge = Room("Death",
"You dodge like a clown. The Gothon laughs then vaporizes you.")

death_wrong_code = Room("Death",
"The keypad buzzes, locks permanently, then explodes. You die.")

death_wrong_pod = Room("Death",
"You jump into a broken pod. It implodes. You are space jelly.")

the_end_winner = Room("The End",
"You pick the correct pod and escape just as the ship explodes. You win!")


# ====== PATHS ======
escape_pod.add_paths({
    RIGHT_POD: the_end_winner,
    '*': death_wrong_pod
})

the_bridge.add_paths({
    'throw the bomb': death_shot,
    'slowly place the bomb': escape_pod
})

laser_weapon_armory.add_paths({
    BOMB_CODE: the_bridge,
    '*': death_wrong_code
})

central_corridor.add_paths({
    'shoot!': death_shot,
    'dodge!': death_dodge,
    'tell a joke': laser_weapon_armory,
    'fight': central_corridor  # enters battle system handled in app
})


# ====== ROOM REGISTRY (SAFE, NO GLOBALS) ======
ROOMS = {
    'central_corridor': central_corridor,
    'laser_weapon_armory': laser_weapon_armory,
    'the_bridge': the_bridge,
    'escape_pod': escape_pod,
    'death_shot': death_shot,
    'death_dodge': death_dodge,
    'death_wrong_code': death_wrong_code,
    'death_wrong_pod': death_wrong_pod,
    'the_end_winner': the_end_winner
}


# ====== MAP REGISTRY ======
GAME_MAPS = {
    'default': {
        'start': 'central_corridor',
        'rooms': ROOMS
    }
}


def load_room(name, map_name='default'):
    """Load room from selected map registry."""
    selected = GAME_MAPS.get(map_name, GAME_MAPS['default'])
    return selected['rooms'].get(name)


def name_room(room, map_name='default'):
    """Find room key safely without globals."""
    selected = GAME_MAPS.get(map_name, GAME_MAPS['default'])
    for key, value in selected['rooms'].items():
        if value == room:
            return key


def get_start(map_name='default'):
    return GAME_MAPS.get(map_name, GAME_MAPS['default'])['start']


def available_maps():
    return list(GAME_MAPS.keys())


START = get_start()
