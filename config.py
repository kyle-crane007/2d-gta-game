from __future__ import annotations

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

WORLD_WIDTH = 4000
WORLD_HEIGHT = 4000

PLAYER_SIZE = 28
PLAYER_SPEED = 230.0
PLAYER_HEALTH = 100

NPC_SIZE = 22
NPC_WALK_SPEED = 90.0
NPC_PANIC_SPEED = 180.0

VEHICLE_SIZE = (54, 30)
VEHICLE_MAX_SPEED = 380.0
VEHICLE_ACCEL = 420.0
VEHICLE_FRICTION = 0.96
VEHICLE_TURN_RATE = 2.7

POLICE_SIZE = 24
POLICE_SPEED = 210.0

BULLET_RADIUS = 4

MAX_NPC_NEAR_CAMERA = 40
MIN_NPC_NEAR_CAMERA = 25
MAX_VEHICLES = 12

WANTED_HIDE_SECONDS = 25.0

GRID_CELL_SIZE = 120

COLORS = {
    "grass": (63, 156, 86),
    "road": (65, 65, 70),
    "sidewalk": (150, 150, 150),
    "building": (198, 142, 102),
    "player": (75, 170, 255),
    "player_alt": (110, 210, 255),
    "npc": (235, 222, 115),
    "npc_panic": (255, 140, 85),
    "police": (70, 95, 230),
    "bullet": (255, 245, 185),
    "ui_bg": (25, 25, 25),
    "ui_hp": (60, 220, 80),
    "ui_hp_back": (140, 45, 50),
    "white": (240, 240, 240),
    "star": (255, 220, 70),
}
