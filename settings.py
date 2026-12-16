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
LADDER = 19
FURNACE = 20
PLATFORM = 21

# Blocks you can walk through (and that light passes through)
NON_SOLID = {TORCH, WOOD, LEAVES, WATER, GOAL, ARROW, LADDER, PLATFORM}

# Blocks you can see through but can't walk through
TRANSPARENT = {GLASS}

# Blocks that need a support block under them to exist
NEED_SUPPORT = {TORCH, LADDER}

# Ladders: pixels per frame climbing up (jump keys) or down (crouch keys)
CLIMB_SPEED = 3

SPEED_PER_LEVEL = 1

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
    FURNACE: "Furnace",
    PLATFORM: "Platform",
    LADDER: "Ladder",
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
    CRAFTING_TABLE: "crafting_table",
    FURNACE: "furnace/furnace_unlit",
    LADDER: "ladder",
    PLATFORM: "platform",
}

# List of ores to pull from for population
ORES = {
    IRON: 30,
    COAL: 50,
    DIAMOND: 10,
    REDSTONE: 20,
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
WORLD_COLS = 5000
WORLD_ROWS = 300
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
PORKCHOP = 113
IRON_INGOT = 114
COAL_ITEM = 115
COOKED_PORKCHOP = 116
DIAMOND_ITEM = 117
REDSTONE_ITEM = 118
JUMP_BERRY = 119
JUMP_BERRY2 = 120
SPEED_BERRY = 121
SPEED_BERRY2 = 122
IRON_HELMET = 123
IRON_CHESTPLATE = 124
IRON_LEGGINGS = 125
IRON_BOOTS = 126
DIAMOND_HELMET = 127
DIAMOND_CHESTPLATE = 128
DIAMOND_LEGGINGS = 129
DIAMOND_BOOTS = 130
WOOD_AXE = 131
STONE_AXE = 132
IRON_AXE = 133
DIAMOND_AXE = 134

# How much hunger each food gives back
FOOD_VALUES = {
    PORKCHOP: 3,
    COOKED_PORKCHOP: 8,
}

# public/textures/items/<name>.png
# item names (down here because the item ids above must exist first)
BLOCK_NAMES.update({
    STICK: "Stick",
    COAL_ITEM: "Coal",
    IRON_INGOT: "Iron Ingot",
    DIAMOND_ITEM: "Diamond",
    WOOD_PICKAXE: "Wooden Pickaxe",
    STONE_PICKAXE: "Stone Pickaxe",
    IRON_PICKAXE: "Iron Pickaxe",
    DIAMOND_PICKAXE: "Diamond Pickaxe",
    WOOD_AXE: "Wooden Axe",
    STONE_AXE: "Stone Axe",
    IRON_AXE: "Iron Axe",
    DIAMOND_AXE: "Diamond Axe",
    WOOD_SWORD: "Wooden Sword",
    STONE_SWORD: "Stone Sword",
    IRON_SWORD: "Iron Sword",
    DIAMOND_SWORD: "Diamond Sword",
    COMPASS: "Compass",
    COMPASS_ARROW: "Compass Needle",
    COMPASS_SHELL: "Compass Case",
    COMPASS_PANE: "Compass Lens",
    PORKCHOP: "Raw Porkchop",
    COOKED_PORKCHOP: "Cooked Porkchop",
    REDSTONE_ITEM: "Redstone",
    JUMP_BERRY: "Jump Berry I",
    JUMP_BERRY2: "Jump Berry II",
    SPEED_BERRY: "Speed Berry I",
    SPEED_BERRY2: "Speed Berry II",
    DIAMOND_HELMET: "Diamond Helmet",
    DIAMOND_CHESTPLATE: "Diamond Chestplate",
    DIAMOND_LEGGINGS: "Diamond Leggings",
    DIAMOND_BOOTS: "Diamond Boots",
    IRON_HELMET: "Iron Helmet",
    IRON_CHESTPLATE: "Iron Chestplate",
    IRON_LEGGINGS: "Iron Leggings",
    IRON_BOOTS: "Iron Boots",
    })

ITEM_TEXTURES = {
    WOOD_PICKAXE: "tools/pickaxe/wood_pickaxe",
    STONE_PICKAXE: "tools/pickaxe/stone_pickaxe",
    IRON_PICKAXE: "tools/pickaxe/iron_pickaxe",
    DIAMOND_PICKAXE: "tools/pickaxe/diamond_pickaxe",
    WOOD_AXE: "tools/axe/wood_axe",
    STONE_AXE: "tools/axe/stone_axe",
    IRON_AXE: "tools/axe/iron_axe",
    DIAMOND_AXE: "tools/axe/diamond_axe",
    COMPASS_ARROW: "other/arrow",
    COMPASS_SHELL: "other/case",
    COMPASS_PANE: "other/lens",
    COMPASS: "other/compass",
    STICK: "other/stick",
    WOOD_SWORD: "tools/sword/wood_sword",
    STONE_SWORD: "tools/sword/stone_sword",
    IRON_SWORD: "tools/sword/iron_sword",
    DIAMOND_SWORD: "tools/sword/diamond_sword",
    IRON_INGOT: "ores/iron/iron",
    PORKCHOP: "food/porkchop/uncooked_porkchop",
    COOKED_PORKCHOP: "food/porkchop/cooked_porkchop",
    COAL_ITEM: "ores/coal/coal",
    DIAMOND_ITEM: "ores/diamond/diamond",
    REDSTONE_ITEM: "ores/redstone/redstone",
    JUMP_BERRY: "food/berries/jump/jump1",
    JUMP_BERRY2: "food/berries/jump/jump2",
    SPEED_BERRY: "food/berries/speed/speed1",
    SPEED_BERRY2: "food/berries/speed/speed2",
    IRON_HELMET: "armor/iron_helm",
    IRON_CHESTPLATE: "armor/iron_chest",
    IRON_LEGGINGS: "armor/iron_pant",
    IRON_BOOTS: "armor/iron_boots",
    DIAMOND_HELMET: "armor/diamond_helm",
    DIAMOND_CHESTPLATE: "armor/diamond_chest",
    DIAMOND_LEGGINGS: "armor/diamond_pant",
    DIAMOND_BOOTS: "armor/diamond_boots",
}

# What a block gives you when mined, if not itself
BLOCK_DROPS = {
    COAL: COAL_ITEM,
    DIAMOND: DIAMOND_ITEM,
    REDSTONE: REDSTONE_ITEM,
}

# How strong each tool is. Your fist (anything not listed) is 0.
TOOL_LEVELS = {
    WOOD_PICKAXE: 1,
    STONE_PICKAXE: 2,
    IRON_PICKAXE: 3,
    DIAMOND_PICKAXE: 4,
}

ARMOR_SLOTS = ["helmet", "chestplate", "leggings", "boots"]
ARMOR_TYPE = {
    IRON_HELMET: "helmet",
    IRON_CHESTPLATE: "chestplate",
    IRON_LEGGINGS: "leggings",
    IRON_BOOTS: "boots",
    DIAMOND_HELMET: "helmet",
    DIAMOND_CHESTPLATE: "chestplate",
    DIAMOND_LEGGINGS: "leggings",
    DIAMOND_BOOTS: "boots",
}

ARMOR_LEVELS = {
    IRON_HELMET: 1,
    IRON_CHESTPLATE: 3,
    IRON_LEGGINGS: 2,
    IRON_BOOTS: 1,
    DIAMOND_HELMET: 2,
    DIAMOND_CHESTPLATE: 6,
    DIAMOND_LEGGINGS: 4,
    DIAMOND_BOOTS: 2,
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
    PLATFORM: 0.5,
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
# Blocks an axe speeds up
AXE_BLOCKS = {WOOD, PLANK}
# How many times faster each axe chops those blocks
AXE_SPEED = {
    WOOD_AXE: 2,
    STONE_AXE: 4,
    IRON_AXE: 6,
    DIAMOND_AXE: 8,
}

# How much damage each weapon does. Anything else (fist, blocks) does FIST_DAMAGE.
FIST_DAMAGE = 1
SWORD_DAMAGE = {
    WOOD_SWORD: 1.5,
    STONE_SWORD: 2.5,
    IRON_SWORD: 4,
    DIAMOND_SWORD: 6,
}

# Knockback when something gets hit
KNOCKBACK = 8               # sideways push, in pixels per frame, right after the hit
KNOCKBACK_UP = 4            # small hop upward when hit
KNOCKBACK_FRICTION = 0.8    # how fast the push dies off (closer to 1 = slides further)

# WATER FLOW
WATER_SPREAD = 5
WATER_MAX = 8          # level of a full "source" block (oceans)
WATER_FLOW_DELAY = 6   # frames between flow steps (lower = faster water)
SAND_FALL_DELAY = 3    # frames per tile a sand block falls (lower = faster)

# MUSIC (public/audio/<name>.ogg)
MUSIC_VOLUME = 0.5
MUSIC_FADE_SECONDS = 2      # how long a crossfade between moods takes
CAVE_DEPTH = 4              # tiles below the surface before cave music takes over
# Songs per mood, played in order and looped
MUSIC_MOODS = {
    "surface": ["menu", "gameplay"],
    "cave": ["cave"],
    # boss fight, one stage per third of its health; same tempo and length, so they stay in sync and crossfade on the beat
    "boss_1": ["boss_1"],
    "boss_2": ["boss_2"],
    "boss_3": ["boss_3"],
}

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
MAX_HUNGER = 20                 # 10 drumsticks, 2 hunger each
HUNGER_DRAIN = 30 * FPS         # lose 1 hunger every 30 seconds
HUNGER_TICK = 4 * FPS           # how often you heal (full) or starve (empty)

# Mobs
PIG = 0 
ZOMBIE = 1
BOSS = 2
MOB_CAP = 10
SPAWN_CHANCE = 1
MOB_WIDTHS = {
    PIG: 45,
    ZOMBIE: 32,
    BOSS: 32,
}
MOB_LENGTHS = {
    PIG: 32,
    ZOMBIE: 60,
    BOSS: 60,
}
MOB_SPEEDS = {
    PIG: 2,
    ZOMBIE: 2,
    BOSS: 3,
}
SPAWN_RATES = {
    PIG: 100,
}
MOB_HEALTHS = {
    PIG: 10,
    ZOMBIE: 20,
    BOSS: 150,
}
MOB_TEXTURES = {
    PIG: "pig",
    ZOMBIE: "zombie",
    BOSS: "zombieking"
}
MOB_BIOMES = {
    PIG: [GRASS],
    ZOMBIE: [GRASS, SAND, STONE],
}
HOSTILE = {
    ZOMBIE: 100,
}
# What each mob drops when it dies: (item, min count, max count)
MOB_DROPS = {
    PIG: (PORKCHOP, 1, 3),
}
MOB_SCALES = {
    BOSS: 1.5,
}
MOB_DAMAGE = {BOSS: 5}

# Boss attacks
BOSS_ATTACK_RANGE = 15 * TILE_SIZE       # only attacks when you're this close (sideways)
FIREBALL_SPEED = 0.9                       # pixels per frame
FIREBALL_SIZE = 16
FIREBALL_DAMAGE = 3
FIREBALL_LIFETIME = 50 * FPS              # disappears after 4 seconds
FIREBALL_COOLDOWN = 3 * FPS              # one fireball every 2 seconds
BOSS_JUMP_TIME = (3 * FPS, 6 * FPS)      # random wait between jumps
SLAM_CHANCE = 0.5                        # chance a jump becomes a ground slam
SLAM_RANGE = 8 * TILE_SIZE
SLAM_DAMAGE = 6
SUMMON_COOLDOWN = 10 * FPS               # tries to summon zombies every 10 seconds
MAX_MINIONS = 4

CRACK_TIME = 2 * FPS        # how long the cracks stay before fully fading
CRACK_SPREAD_SPEED = 0.5    # tiles per frame the crack travels outward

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
    "C": COAL_ITEM,
    "W": WOOD,
    "P": PLANK,
    "I": IRON_INGOT,
    "S": STONE,
    "s": SAND,
    "D": DIAMOND_ITEM,
    "A": ARROW,
    "r": REDSTONE_ITEM,
    "|": STICK,
    "G": GLASS,
    "a": COMPASS_ARROW,
    "c": COMPASS_SHELL,
    "p": COMPASS_PANE,
    "f": PORKCHOP,
    "L": LADDER,
    "l": LEAVES,
    "J": JUMP_BERRY,
    "Z": SPEED_BERRY,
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
       "PPP",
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

recipe(WOOD_AXE, 1,
       "PP",
       "P|",
       " |")

recipe(STONE_AXE, 1,
       "SS",
       "S|",
       " |")

recipe(IRON_AXE, 1,
       "II",
       "I|",
       " |")

recipe(DIAMOND_AXE, 1,
       "DD",
       "D|",
       " |")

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
       "|")

recipe(COMPASS_ARROW, 1,
       "DDD",
       " I ",
       " C ")

recipe(COMPASS_SHELL, 1,
        "DID",
        "IrI",
        "DID")

recipe(STICK, 4,
       "P",
       "P")

recipe(PLANK, 4,
       "W")

recipe(CRAFTING_TABLE, 1,
       "PP",
       "PP")

recipe(WOOD_SWORD, 1,
       "P",
       "P",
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

recipe(LADDER, 4,
         "| |",
         "|||",
         "| |")

recipe(FURNACE, 1,
       "SSS",
       "S S",
       "SSS")

recipe(PLATFORM, 2,
       "P")

recipe(JUMP_BERRY, 1,
       " l ",
       "lDl",
       " l ")

recipe(JUMP_BERRY2, 1,
       "DlD",
       "lJl",
       "DlD")

recipe(SPEED_BERRY, 1,
       " l ",
       "lrl",
       " l ")

recipe(SPEED_BERRY2, 1,
       "rlr",
       "lZl",
       "rlr")

# SMELTING: what each input turns into in a furnace
SMELTING = {
    IRON: IRON_INGOT,
    SAND: GLASS,
    WOOD: COAL_ITEM,   # charcoal
    PORKCHOP: COOKED_PORKCHOP,
}
# FUEL: how many items one piece of fuel can smelt
FUEL = {
    COAL_ITEM: 8,
    WOOD: 2,
    PLANK: 1,
}
SMELT_FRAMES = 3 * FPS   # 3 seconds per item

# CHUNK LOADING
CHUNK_COLS = 16          # ores get added 16 columns at a time
LOAD_SCREENS = 3         # keep 3 screen-widths around you loaded
MOB_SPAWN_SCREENS = 5    # mobs spawn and live within 5 screen-widths around you
