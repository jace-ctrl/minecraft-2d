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
GOAL = 13
GLASS = 14
REDSTONE = 15
ARROW = 16
PLANK = 17
CRAFTING_TABLE = 18

# Blocks you can walk through (and that light passes through)
NON_SOLID = {TORCH, WOOD, LEAVES, WATER, GOAL, ARROW}

TRANSPARENT = {GLASS}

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
    GOAL: "Goal",
    GLASS: "Glass",
    REDSTONE: "Redstone",
    ARROW: "Arrow",
    PLANK: "Plank",
    CRAFTING_TABLE: "Crafting Table",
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
    GOAL: "goal",
    GLASS: "glass",
    REDSTONE: "redstone",
    ARROW: "direction",
    PLANK: "woodplank",
    CRAFTING_TABLE: "craftingTable",
}

# List of ores to pull from for population
ORES = {
    IRON: 40,
    COAL: 60,
    DIAMOND: 10,
    REDSTONE: 25,
}
DIAMOND_MIN_ROW = 45
REDSTONE_MIN_ROW = 25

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
    GOAL: 5,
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
WORLD_COLS = 100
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

# ITEMS (not blocks; ids start at 100 so they never clash with block ids) 
WOOD_PICKAXE = 100
STONE_PICKAXE = 101
IRON_PICKAXE = 102
DIAMOND_PICKAXE = 103
COMPASS_ARROW = 104
COMPASS_SHELL = 105
COMPASS_PANE = 106
COMPASS = 107
STICK = 108
WOOD_SWORD = 109
STONE_SWORD = 110
IRON_SWORD = 111
DIAMOND_SWORD = 112

# public/textures/items/<name>.png
ITEM_TEXTURES = {
    WOOD_PICKAXE: "tools/pickaxe/wood_pickaxe",
    STONE_PICKAXE: "tools/pickaxe/stone_pickaxe",
    IRON_PICKAXE: "tools/pickaxe/iron_pickaxe",
    DIAMOND_PICKAXE: "tools/pickaxe/diamond_pickaxe",
    COMPASS_ARROW: "other/arrow",
    COMPASS_SHELL: "other/case",
    COMPASS_PANE: "other/lens",
    COMPASS: "other/compass",
    STICK: "other/stick",
    WOOD_SWORD: "tools/sword/wood_sword",
    STONE_SWORD: "tools/sword/stone_sword",
    IRON_SWORD: "tools/sword/iron_sword",
    DIAMOND_SWORD: "tools/sword/diamond_sword",
}

# How strong each tool is. Your fist (anything not listed) is 0.
TOOL_LEVELS = {
    WOOD_PICKAXE: 1,
    STONE_PICKAXE: 2,
    IRON_PICKAXE: 3,
    DIAMOND_PICKAXE: 4,
}

# The tool level a block needs. Anything not listed needs 0 (fist).
BLOCK_LEVELS = {
    STONE: 1,
    COAL: 1,
    IRON: 2,
    DIAMOND: 3,
}

# Seconds to break each block with your bare hand
BLOCK_HARDNESS = {
    LEAVES: 0.3, TORCH: 0, DIRT: 0.75, SAND: 0.75, GRASS: 0.9,
    WOOD: 2.0, STONE: 4.0, COAL: 4.5, IRON: 5.0, DIAMOND: 6.0,
}
DEFAULT_HARDNESS = 1.0
# Blocks a pickaxe speeds up (it won't help on dirt, wood, etc.)
PICKAXE_BLOCKS = {STONE, COAL, IRON, DIAMOND}
# How many times faster each pickaxe mines those blocks
PICKAXE_SPEED = {
    WOOD_PICKAXE: 2,
    STONE_PICKAXE: 4,
    IRON_PICKAXE: 6,
    DIAMOND_PICKAXE: 8,
    }

# WATER FLOW
WATER_SPREAD = 5
WATER_MAX = 8          # level of a full "source" block (oceans)
WATER_FLOW_DELAY = 6   # frames between flow steps (lower = faster water)

# PLAYER
PLAYER_WIDTH = 28
PLAYER_HEIGHT = 60
PLAYER_SPEED = 5
CROUCH_HEIGHT = PLAYER_HEIGHT // 2
CROUCH_SPEED = 2
WATER_GRAVITY = 0.25
WATER_JUMP = 3
PLAYER_COLOR = (60, 90, 200)
# Which set of player animations to use: "normal" or "goofy"
# (goofy = head-spin idle, wheel legs, fish slap, headbutt mining, submarine swim...)
ANIMATION_PACK = "normal"
GRAVITY = 0.5
JUMP_SPEED = 7
MAX_FALL_SPEED = 15
REACH = 5 * TILE_SIZE
MAX_STACK = 32
MAX_HEALTH = 20
MAX_AIR = 10 * FPS
SAFE_FALL_TILES = 3
HURT_COOLDOWN = FPS // 2

# Mobs
PIG = 0 
ZOMBIE = 1
MOB_CAP = 10
SPAWN_CHANCE = 1
MOB_WIDTHS = {
    PIG: 45,
    ZOMBIE: 32
}
MOB_LENGTHS = {
    PIG: 32,
    ZOMBIE: 60,
}
MOB_SPEEDS = {
    PIG: 4,
    ZOMBIE: 4,
}
SPAWN_RATES = {
    PIG: 100,
    ZOMBIE: 100,
}
MOB_HEALTHS = {
    PIG: 10,
    ZOMBIE: 20,
}
MOB_TEXTURES = {
    PIG: "pig",
    ZOMBIE: "pig",
}
MOB_BIOMES = {
    PIG: [GRASS],
    ZOMBIE: [GRASS, SAND, STONE],
}
HOSTILE = {
    ZOMBIE: 100,
}

# How many seconds each block takes to break
BREAK_TIMES = {
    LEAVES: 0.2,
    TORCH: 0.1,
    SAND: 0.5,
    DIRT: 0.6,
    GRASS: 0.7,
    WOOD: 1.5,
    STONE: 2.0,
    COAL: 2.5,
    IRON: 3.0,
    DIAMOND: 4.0,
}
DEFAULT_BREAK_TIME = 1.0   # anything not listed above

# CRAFTING
# One character per block, so every row lines up as a grid.
# A space means an empty slot.
KEY = {
    "C": COAL,
    "W": WOOD,
    "P": PLANK,
    "I": IRON,
    "S": STONE,
    "s": SAND,
    "D": DIAMOND,
    "A": ARROW,
    "R": REDSTONE,
    "|": STICK,
    "G": GLASS,
    "a": COMPASS_ARROW,
    "c": COMPASS_SHELL,
    "p": COMPASS_PANE,
}

RECIPES = {}


def trim(rows):
    # cut empty rows off the top and bottom, then flip the grid sideways
    # and do it again, which cuts the empty columns and flips it back
    for _ in range(2):
        while rows and not any(rows[0]):
            rows = rows[1:]
        while rows and not any(rows[-1]):
            rows = rows[:-1]
        rows = list(zip(*rows))
    return tuple(rows)


def recipe(result, count, *rows):
    RECIPES[trim([[KEY.get(letter, AIR) for letter in row] for row in rows])] = (result, count)

recipe(WOOD_PICKAXE, 1,
       "WWW",
       " | ",
       " | ")

recipe(STONE_PICKAXE, 1,
       "SSS",
       " | ",
       " | ")

recipe(IRON_PICKAXE, 1,
       "III",
       " | ",
       " | ")

recipe(DIAMOND_PICKAXE, 1,
       "DDD",
       " | ",
       " | ")

recipe(COMPASS_PANE, 1,
       "IGI",
       "GGG",
       "IGI")

recipe(COMPASS, 1,
       "p",
       "a",
       "c")

recipe(TORCH, 4,
       "C",
       "W")

recipe(COMPASS_ARROW, 1,
       "DDD",
       " I ",
       " C ")

recipe(COMPASS_SHELL, 1,
        "DID",
        "IRI",
        "DID")

recipe(STICK, 4,
       "P",
       "P")

recipe(PLANK, 4,
       "W")

recipe(GLASS, 2,
       "ss",
       "ss")

recipe(CRAFTING_TABLE, 1,
       "PP",
       "PP")

recipe(WOOD_SWORD, 1,
       "W",
       "W",
       "|")

recipe(STONE_SWORD, 1,
       "S",
       "S",
       "|")
       
recipe(IRON_SWORD, 1,
       "I",
       "I",
       "|")

recipe(DIAMOND_SWORD, 1,
        "D",
        "D",
        "|")

