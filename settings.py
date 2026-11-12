# WINDOW SETTINGS
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Jaycraft"

# TILES
TILE_SIZE = 32

# BLOCK IDS
AIR = 0
GRASS = 1
DIRT = 2
STONE = 3
SAND = 4
WOOD = 5
TORCH = 6
BEDROCK = 7
IRON = 8
COAL = 9
DIAMOND = 10
LEAVES = 11
WATER = 12


# Blocks you can walk through (and that light passes through)
NON_SOLID = {TORCH, WOOD, LEAVES, WATER}

# Blocks you can pick with the number keys (1 = first, 2 = second, ...)
PLACEABLE = [GRASS, DIRT, STONE, SAND, WOOD, TORCH, BEDROCK, IRON, COAL]
BLOCK_NAMES = {
    GRASS: "Grass",
    DIRT: "Dirt",
    STONE: "Stone",
    SAND: "Sand",
    WOOD: "Wood",
    TORCH: "Torch",
    BEDROCK: "Bedrock",
    IRON: "Iron",
    COAL: "Coal",
    DIAMOND: "Diamond",
    LEAVES: "Leaves",
}

# TEXTURE FILE NAMES (public/textures/<name>.png)
BLOCK_TEXTURES = {
    GRASS: "grass",
    DIRT: "dirt",
    STONE: "stone",
    SAND: "sand",
    WOOD: "wood",
    TORCH: "torch",
    BEDROCK: "bedrock",
    IRON: "iron",
    COAL: "coal",
    DIAMOND: "diamond",
    LEAVES: "leaves",
    WATER: "water",
}

# List of ores to pull from for population
ORES = {
    IRON: 40,
    COAL: 60,
    DIAMOND: 20,
}

# LIGHTING
# Light levels go from 0 (pitch black) to MAX_LIGHT (fully bright)
MAX_LIGHT = 15
SUNLIGHT = 15
# How much light is lost moving one tile through air, and through a solid block
LIGHT_FALLOFF_AIR = 1
LIGHT_FALLOFF_SOLID = 3
# Blocks that give off light, and how bright they are
LIGHT_SOURCES = {
    TORCH: 14,
}

# COLORS
SKY_COLOR = (198, 252, 255)
OUTLINE_COLOR = (0, 0, 0)
BAD_OUTLINE_COLOR = (200, 40, 40)
BLOCK_COLORS = {
    GRASS: (95, 159, 53),
    DIRT: (134, 96, 67),
    STONE: (125, 125, 125),
    SAND: (237, 216, 179),
    WOOD: (110, 80, 45),
    TORCH: (255, 200, 60),
    BEDROCK: (0, 0, 0),
}

# BIOME SETTINGS
BIOMES = {
    "hills": {"top": GRASS, "fill": DIRT, "base": 18, "amp": 6},
    "plains": {"top": GRASS, "fill": DIRT,  "base": 20, "amp": 4},
    "desert": {"top": SAND,  "fill": SAND,  "base": 22, "amp": 1},
    "mountains": {"top": STONE, "fill": STONE, "base": 10, "amp": 9},
        "ocean": {"top": SAND, "fill": SAND, "sub": DIRT, "sub_depth": 3,
              "base": 32, "amp": 3, "water": True},
}

# WORLD GENERATION
SEA_LEVEL = 22
WORLD_COLS = 500
WORLD_ROWS = 60
WORLD_SEED = None
BIOME_MIN_LENGTH = 30
BIOME_MAX_LENGTH = 100
BIOME_BLEND = 12
FILL_DEPTH = 4
CAVE_COUNT = 40
CAVE_MIN_LENGTH = 20
CAVE_MAX_LENGTH = 80
CAVE_MIN_DEPTH = 6
TREE_CHANCE = 0.08

# WORLD BORDER
BEDROCK_ROWS = 2
BORDER_WALL = True
UNBREAKABLE = {BEDROCK, WATER}
REPLACEABLE = {WATER}

# WATER FLOW
WATER_SPREAD = 5
WATER_FLOW_DELAY = 7

# PLAYER
PLAYER_WIDTH = 32
PLAYER_HEIGHT = 60
PLAYER_SPEED = 5
CROUCH_HEIGHT = PLAYER_HEIGHT // 2
CROUCH_SPEED = 2
WATER_GRAVITY = 0.25
WATER_JUMP = 3
PLAYER_COLOR = (60, 90, 200)
# Which set of player animations to use: "normal" or "goofy"
# (goofy = head-spin idle, wheel legs, fish slap, headbutt mining, submarine swim...)
ANIMATION_PACK = "goofy"
GRAVITY = 0.5
JUMP_SPEED = 7
MAX_FALL_SPEED = 15
REACH = 5 * TILE_SIZE
MAX_STACK = 32

# Mobs
PIG = 0 
MOB_CAP = 10
SPAWN_CHANCE = 1
MOB_WIDTHS = {
    PIG: 60,
}
MOB_LENGTHS = {
    PIG: 32,
}
MOB_SPEEDS = {
    PIG: 4,
}
SPAWN_RATES = {
    PIG: 100,
}
MOB_HEALTHS = {
    PIG: 10,
}
MOB_TEXTURES = {
    PIG: "pig",
}
MOB_BIOMES = {
    PIG: [GRASS],
}