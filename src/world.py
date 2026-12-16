import random
from collections import deque
import pygame

from settings import (
    TILE_SIZE, WORLD_COLS, WORLD_ROWS,
    AIR, GRASS, STONE, WOOD, BEDROCK, NON_SOLID, BLOCK_TEXTURES, BIOMES,
    WORLD_SEED, BIOME_MIN_LENGTH, BIOME_MAX_LENGTH, BIOME_BLEND, FILL_DEPTH, DIAMOND_MIN_ROW,
    CAVE_COUNT, CAVE_MIN_LENGTH, CAVE_MAX_LENGTH, CAVE_MIN_DEPTH, TREE_CHANCE, ITEM_TEXTURES, PLATFORM,
    BEDROCK_ROWS, BORDER_WALL, LEAVES, DIAMOND, WATER, WATER_FLOW_DELAY, WATER_SPREAD, SEA_LEVEL,
    MAX_LIGHT, SUNLIGHT, LIGHT_FALLOFF_AIR, LIGHT_FALLOFF_SOLID, LIGHT_SOURCES, ORES, IRON, COAL, 
    CHUNK_COLS, LOAD_SCREENS, WATER_MAX, GOAL, TRANSPARENT, REDSTONE_MIN_ROW, REDSTONE, NON_SOLID, DIRT,
    SAND, NEED_SUPPORT, TORCH, SAND_FALL_DELAY
)


def load_textures():
    textures = {}
    for block, name in BLOCK_TEXTURES.items():
        # convert_alpha keeps the see-through parts of the torch
        image = pygame.image.load(f"public/textures/blocks/{name}.png").convert_alpha()
        textures[block] = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))
    for item, name in ITEM_TEXTURES.items():                                             # NEW
        image = pygame.image.load(f"public/textures/items/{name}.png").convert_alpha()   # NEW
        textures[item] = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))           # NEW
    return textures


def make_shades():
    # One black square per light level. Level 0 is solid black,
    # level MAX_LIGHT is fully see-through. Made once, reused every frame.
    shades = []
    for level in range(MAX_LIGHT + 1):
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        alpha = int(255 * (1 - level / MAX_LIGHT))
        surface.fill((0, 0, 0, alpha))
        shades.append(surface)
    return shades

class World:
    def __init__(self, seed=WORLD_SEED):
        # Every random choice goes through self.rng, so the same seed
        # always builds the same world. Great for saving and for debugging.
        self.seed = seed if seed is not None else random.randrange(1 << 30)
        self.rng = random.Random(self.seed)

        self.goalx = 0
        self.goaly = 0
        self.cols = WORLD_COLS
        self.rows = WORLD_ROWS
        self.width = self.cols * TILE_SIZE
        self.height = self.rows * TILE_SIZE
        self.heights = []            # surface row per column, filled by generate()
        self.grid = self.generate()
        self.loaded_chunks = set()   # chunks that already have their ores
        self.setup_water()
        self.falling_sand = set()    # sand tiles with air under them
        self.sand_timer = 0
        self.textures = load_textures()
        self.shades = make_shades()
        self.light = []
        self.compute_light()
        self.sand_image = pygame.image.load("public/textures/blocks/sand.png").convert_alpha()

    # Updates the world in rendered chunks so that things like sand falls, torches break if not supported, and grass gets sufocated
    def update(self, first_col, last_col):
        for y in range(self.rows):
            for x in range(first_col, last_col):
                # same rule as set_block: grass under a solid block turns to dirt
                if self.block_at(x, y) == GRASS and self.is_solid(x, y - 1):
                    self.grid[y][x] = DIRT
                if self.block_at(x, y) in NEED_SUPPORT and (self.block_at(x, y + 1) in NON_SOLID or self.block_at(x, y + 1) == AIR):
                    self.grid[y][x] = AIR
                if self.block_at(x, y) == SAND and self.block_at(x, y + 1) == AIR:
                    self.grid[y][x] = AIR
                    self.grid[y + 1][x] = SAND

    # ---------- generation ----------

    def generate(self):
        grid = [[AIR] * self.cols for _ in range(self.rows)]
        self.column_biome = self.pick_biomes()
        self.heights = self.build_heightmap(self.column_biome)
        

        # Layers, top to bottom: top block, fill, optional sub layer, stone, bedrock
        for col in range(self.cols):
            biome = BIOMES[self.column_biome[col]]
            surface = self.heights[col]
            sub_end = surface + FILL_DEPTH + biome.get("sub_depth", 0)
            for row in range(surface, self.rows):
                if row >= self.rows - BEDROCK_ROWS:
                    grid[row][col] = BEDROCK
                elif row == surface:
                    grid[row][col] = biome["top"]
                elif row <= surface + FILL_DEPTH:
                    grid[row][col] = biome["fill"]
                elif row <= sub_end:
                    grid[row][col] = biome["sub"]
                else:
                    grid[row][col] = STONE

        self.fill_oceans(grid)
        self.carve_caves(grid)
        self.plant_trees(grid, self.column_biome)
        self.place_goal(grid)
        print(self.goalx, ", ", self.goaly)
        return grid


    def place_goal(self, grid):
        # Keep away from the world edges and bedrock so the 3x3 room always fits
        self.goalx = self.rng.randint(2, self.cols - 3)
        top = self.heights[self.goalx] + 3            # a few blocks below the surface
        bottom = self.rows - BEDROCK_ROWS - 2         # room's floor stays above bedrock
        self.goaly = self.rng.randint(min(top, bottom), bottom)
        # Hollow out a 3x3 room with the goal in the middle
        for row in range(self.goaly - 1, self.goaly + 2):
            for col in range(self.goalx - 1, self.goalx + 2):
                grid[row][col] = AIR
        grid[self.goaly][self.goalx] = GOAL
    
    
    def win(self):
        if self.grid[self.goaly][self.goalx] != 13:
            return True
        return False




    def pick_biomes(self):
        # One biome name per column. The world is a row of strips, each
        # a random length, and no two neighbouring strips are the same.
        names = list(BIOMES)
        column_biome = []
        current = self.rng.choice(names)
        while len(column_biome) < self.cols:
            length = self.rng.randint(BIOME_MIN_LENGTH, BIOME_MAX_LENGTH)
            column_biome.extend([current] * length)
            current = self.rng.choice([n for n in names if n != current])
        return column_biome[:self.cols]

    def noise1d(self, step, amplitude):
        # "Value noise": a random control point every `step` columns, with a
        # smooth curve between them. Layer a big slow one and a small fast one
        # and you get natural-looking terrain.
        points = [self.rng.uniform(-1, 1) for _ in range(self.cols // step + 2)]
        values = []
        for col in range(self.cols):
            i, t = divmod(col, step)
            t /= step
            t = t * t * (3 - 2 * t)          # smoothstep: no sharp corners
            values.append(amplitude * (points[i] * (1 - t) + points[i + 1] * t))
        return values

    def build_heightmap(self, column_biome):
        big = self.noise1d(step=16, amplitude=0.7)
        small = self.noise1d(step=5, amplitude=0.3)

        # 1. Each column wants to be at its biome's base, wobbled by its amp
        raw = []
        for col, name in enumerate(column_biome):
            biome = BIOMES[name]
            raw.append(biome["base"] + biome["amp"] * (big[col] + small[col]))

        # 2. Average over a window so biome boundaries ramp instead of cliff
        heights = []
        half = BIOME_BLEND // 2
        lowest_allowed = self.rows - BEDROCK_ROWS - FILL_DEPTH - 3
        for col in range(self.cols):
            lo = max(0, col - half)
            hi = min(self.cols, col + half + 1)
            avg = sum(raw[lo:hi]) / (hi - lo)
            heights.append(max(3, min(lowest_allowed, round(avg))))
        # Flat biomes
        for col, name in enumerate(column_biome):
            if BIOMES[name].get("flat"):
                heights[col] = BIOMES[name]["base"]
        return heights

    def fill_oceans(self, grid):
        # Pour water from sea level down to the sea floor. Columns just
        # outside the ocean (the blended beach slope) get water too, so
        # the edge of the sea doesn't stop in a flat wall.
        reach = BIOME_BLEND // 2 + 1
        for col in range(self.cols):
            lo = max(0, col - reach)
            hi = min(self.cols, col + reach + 1)
            near_ocean = any(BIOMES[self.column_biome[c]].get("water")
                             for c in range(lo, hi))
            if not near_ocean:
                continue
            for row in range(SEA_LEVEL, self.heights[col]):
                if grid[row][col] == AIR:
                    grid[row][col] = WATER



    def carve_caves(self, grid):
        # Each cave is a "worm": start underground, wander, clear a blob
        # around yourself each step. Never breaks through the surface.
        floor = self.rows - BEDROCK_ROWS
        for _ in range(CAVE_COUNT):
            col = self.rng.randrange(2, self.cols - 2)
            row = self.rng.randint(self.heights[col] + CAVE_MIN_DEPTH, floor - 2)
            dc, dr = self.rng.choice([-1, 1]), 0
            for _ in range(self.rng.randint(CAVE_MIN_LENGTH, CAVE_MAX_LENGTH)):
                for r in (row - 1, row, row + 1):
                    for c in (col, col + 1):
                        if 1 <= c < self.cols - 1 and self.heights[c] + 1 < r < floor:
                            grid[r][c] = AIR
                # Mostly keep going the same way, sometimes turn
                if self.rng.random() < 0.25:
                    dc = self.rng.choice([-1, 0, 1])
                if self.rng.random() < 0.35:
                    dr = self.rng.choice([-1, 0, 1])
                col += dc
                row += dr
                if not (1 <= col < self.cols - 1):
                    break
                if not (self.heights[col] + CAVE_MIN_DEPTH <= row < floor - 1):
                    break

    def plant_trees(self, grid, column_biome):
        spawn_col = self.cols // 2
        for col in range(2, self.cols - 2, 2):
            if BIOMES[column_biome[col]]["top"] != GRASS:
                continue
            if self.heights[col + 1] == WATER:
                continue
            if abs(col - spawn_col) < 3:          # keep the spawn clear
                continue
            if self.rng.random() > TREE_CHANCE:
                continue
            top = self.heights[col]
            height = self.rng.randint(3, 5)
            for row in range(top - height, top):
                if row >= 0:
                    grid[row][col] = WOOD
            randy = self.rng.randint(0,2)
            for j in range(1,3):    
                for i in range(-2,3):
                    grid[top - height - j + randy][col + i] = LEAVES
            for j in range(3,5):    
                for i in range(-1,2):
                    grid[top - height - j + randy][col + i] = LEAVES
    
    def population(self, grid, rng, first_col, last_col):
        def is_air(row, col):
            if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
                return False
            return grid[row][col] == AIR

        for row in range(self.rows):
            # Diamonds get a weight of 0 above the cutoff, so they are never picked there
            weights = [
                0 if ore == DIAMOND and row < DIAMOND_MIN_ROW  or ore == REDSTONE and row < REDSTONE_MIN_ROW else weight
                for ore, weight in ORES.items()
                ]
            for col in range(first_col, last_col):
                if grid[row][col] != STONE:
                    continue
                exposed = (is_air(row + 1, col) or is_air(row - 1, col)
                           or is_air(row, col + 1) or is_air(row, col - 1))
                chance = 5 if exposed else 2
                neighbours = {self.block(row + 1, col, grid), self.block(row - 1, col, grid),
                              self.block(row, col + 1, grid), self.block(row, col - 1, grid)}
                # an ore next door gets a huge weight, so ores grow into clusters
                # (but a weight of 0 stays 0, so diamonds still never appear too high up)
                tile_weights = [w + 100000 if w and ore in neighbours else w
                                for ore, w in zip(ORES, weights)]
                if tile_weights != weights:
                    chance = 20
                if rng.randint(0, 100) <= chance:
                    grid[row][col] = rng.choices(list(ORES), tile_weights)[0]

    def load_around(self, camera):
        # Add ores to every chunk within LOAD_SCREENS screen-widths of the camera
        extra = camera.width * (LOAD_SCREENS - 1) // 2
        first = max(0, camera.x - extra) // TILE_SIZE // CHUNK_COLS
        last = min(self.cols - 1, (camera.x + camera.width + extra) // TILE_SIZE) // CHUNK_COLS
        for chunk in range(first, last + 1):
            first_col = chunk * CHUNK_COLS
            last_col = min(self.cols, first_col + CHUNK_COLS)
            if chunk not in self.loaded_chunks:
                self.loaded_chunks.add(chunk)
                # each chunk gets its own rng, so the same seed always gives the same ores
                rng = random.Random(f"{self.seed}-{chunk}")
                self.population(self.grid, rng, first_col, last_col)
            #self.update(first_col, last_col)

    def add_border_walls(self, grid):
        if not BORDER_WALL:
            return
        for row in range(self.rows):
            grid[row][0] = BEDROCK
            grid[row][self.cols - 1] = BEDROCK

    # ---------- blocks ----------

    def block_at(self, col, row):
        if col < 0 or col >= self.cols or row < 0 or row >= self.rows:
            return AIR
        return self.grid[row][col]

    def block(self, row, col, grid):
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return AIR
        return grid[row][col]

    def surface_row(self, col):
        # Row of the highest solid block in this column
        for row in range(self.rows):
            if self.is_solid(col, row):
                return row
        return self.rows

    def is_solid(self, col, row):
        # Outside the grid: walls at the sides, a floor below, open sky above
        if col < 0 or col >= self.cols:
            return True
        if row < 0:
            return False
        if row >= self.rows:
            return True
        block = self.grid[row][col]
        return block != AIR and block not in NON_SOLID and block not in TRANSPARENT

    def set_block(self, col, row, block):
        if col < 0 or col >= self.cols:
            return
        if row < 0 or row >= self.rows:
            return
        self.grid[row][col] = block
        # Grass with a solid block placed on top turns into dirt
        if self.is_solid(col, row) and self.block_at(col, row + 1) == GRASS:
            self.grid[row + 1][col] = DIRT
        # Wake up any water next to (or above) the change so it can flow
        for c, r in ((col - 1, row), (col + 1, row), (col, row - 1)):
            if self.block_at(c, r) == WATER:
                self.active_water.add((c, r))
        # Sand here (just placed) or right above (just lost its support) starts falling
        for r in (row, row - 1):
            if self.block_at(col, r) == SAND and self.block_at(col, r + 1) == AIR:
                self.falling_sand.add((col, r))
        # Light only travels MAX_LIGHT tiles, so only nearby columns can change
        self.compute_light(col - MAX_LIGHT, col + MAX_LIGHT)


    # ---------- water ----------

    def setup_water(self):
        # water_level: 0 = no water, WATER_MAX = full source block.
        # Flowing water gets weaker by 1 for every tile it moves sideways.
        self.water_level = [[0] * self.cols for _ in range(self.rows)]
        self.active_water = set()        # water tiles that might still move
        self.water_timer = 0
        for row in range(self.rows):
            for col in range(self.cols):
                if self.grid[row][col] == WATER:
                    self.water_level[row][col] = WATER_MAX
                    self.active_water.add((col, row))

    def flow_into(self, col, row, level):
        # Try to put water of this level in a tile. Only air can be filled,
        # and existing water is only topped up if the new water is stronger.
        if col < 0 or col >= self.cols or row < 0 or row >= self.rows:
            return
        block = self.grid[row][col]
        if block != AIR and block != WATER:
            return
        if self.water_level[row][col] >= level:
            return
        self.grid[row][col] = WATER
        self.water_level[row][col] = level
        self.active_water.add((col, row))   # the new water flows next step

    def update_sand(self):
        # Call once per frame. Each falling sand drops one tile every SAND_FALL_DELAY frames.
        self.sand_timer += 1
        if self.sand_timer < SAND_FALL_DELAY or not self.falling_sand:
            return
        self.sand_timer = 0
        todo = self.falling_sand
        self.falling_sand = set()
        # bottom first, so a stack of sand falls together
        for col, row in sorted(todo, key=lambda t: -t[1]):
            if self.block_at(col, row) == SAND and row + 1 < self.rows and self.block_at(col, row + 1) == AIR:
                # set_block re-adds the sand (still falling) and any sand above it
                self.set_block(col, row, AIR)
                self.set_block(col, row + 1, SAND)

    def update_water(self):
        # Call once per frame. Water only moves every WATER_FLOW_DELAY frames.
        self.water_timer += 1
        if self.water_timer < WATER_FLOW_DELAY or not self.active_water:
            return
        self.water_timer = 0

        todo = self.active_water
        self.active_water = set()
        for col, row in todo:
            if self.grid[row][col] != WATER:
                continue
            level = self.water_level[row][col]
            below = self.grid[row + 1][col] if row + 1 < self.rows else BEDROCK

            # 1. Fall straight down if it can
            if below == AIR or below == WATER:
                self.flow_into(col, row + 1, WATER_MAX - 1)
                # Falling water doesn't spread, but a source sitting on
                # other water (the ocean) still spills out sideways
                if below == AIR or level < WATER_MAX:
                    continue

            # 2. Otherwise spread left and right, one level weaker
            if level > 1:
                self.flow_into(col - 1, row, level - 1)
                self.flow_into(col + 1, row, level - 1)

    def solid_tiles_touching(self, rect):
        tiles = []
        first_col = int(rect.left // TILE_SIZE)
        last_col = int(rect.right // TILE_SIZE)
        first_row = int(rect.top // TILE_SIZE)
        last_row = int(rect.bottom // TILE_SIZE)
        for row in range(first_row, last_row + 1):
            for col in range(first_col, last_col + 1):
                if not self.is_solid(col, row):
                    continue
                tile = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                if rect.colliderect(tile):
                    tiles.append(tile)
        return tiles
    
    def platform_tiles_touching(self, rect):
        tiles = []
        first_col = int(rect.left // TILE_SIZE)
        last_col = int(rect.right // TILE_SIZE)
        first_row = int(rect.top // TILE_SIZE)
        last_row = int(rect.bottom // TILE_SIZE)
        for row in range(first_row, last_row + 1):
            for col in range(first_col, last_col + 1):
                if self.block_at(col, row) != PLATFORM:
                    continue
                tile = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                if rect.colliderect(tile):
                    tiles.append(tile)
        return tiles

    # ---------- lighting ----------

    def blocks_light(self, col, row):
        # Solid blocks slow light down; air and torches let it through
        return self.is_solid(col, row)

    def compute_light(self, first=0, last=None):
        # Redo light for columns first..last (default: the whole world)
        first = max(0, first)
        last = self.cols - 1 if last is None else min(self.cols - 1, last)
        if first == 0 and last == self.cols - 1:
            self.light = [[0] * self.cols for _ in range(self.rows)]
        queue = deque()

        # Step 1: these columns start dark, but light from the columns
        # just outside the range can spill back in
        for row in range(self.rows):
            for col in range(first, last + 1):
                self.light[row][col] = 0
            for col in (first - 1, last + 1):
                if 0 <= col < self.cols and self.light[row][col] > 0:
                    queue.append((col, row))

        # Step 2: sunlight. Walk down each column from the sky until the
        # first solid block. Everything above it is fully lit.
        for col in range(first, last + 1):
            for row in range(self.rows):
                if self.blocks_light(col, row):
                    break
                self.light[row][col] = SUNLIGHT
                queue.append((col, row))

        # Step 3: light-giving blocks like torches
        for row in range(self.rows):
            for col in range(first, last + 1):
                level = LIGHT_SOURCES.get(self.grid[row][col], 0)
                if level > self.light[row][col]:
                    self.light[row][col] = level
                    queue.append((col, row))

        # Step 4: spread the light outwards (flood fill / BFS).
        # Each tile offers its neighbours a slightly dimmer light.
        while queue:
            col, row = queue.popleft()
            level = self.light[row][col]
            for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c, r = col + dc, row + dr
                if c < first or c > last or r < 0 or r >= self.rows:
                    continue
                if self.blocks_light(c, r):
                    new_level = level - LIGHT_FALLOFF_SOLID
                else:
                    new_level = level - LIGHT_FALLOFF_AIR
                if new_level > self.light[r][c]:
                    self.light[r][c] = new_level
                    queue.append((c, r))
    def light_at(self, x, y):
        if x < 0 or x >=  self.cols or y < 0 or y >= self.rows:
            return MAX_LIGHT
        return self.light[y][x]
 
    # ---------- drawing ----------

    def draw(self, screen, camera):
        # Only draw the tiles the camera can see.
        first_col = camera.x // TILE_SIZE
        last_col = min((camera.x + camera.width) // TILE_SIZE, self.cols - 1)
        first_row = camera.y // TILE_SIZE
        last_row = min((camera.y + camera.height) // TILE_SIZE, self.rows - 1)
        for row in range(first_row, last_row + 1):
            for col in range(first_col, last_col + 1):
                x = col * TILE_SIZE - camera.x
                y = row * TILE_SIZE - camera.y
                block = self.grid[row][col]
                if block != AIR:
                    screen.blit(self.textures[block], (x, y))
                # Darken the tile (air too, so caves don't show the sky)
                level = self.light[row][col]
                if level < MAX_LIGHT:
                    screen.blit(self.shades[level], (x, y))

    #  ---------- touching blocks ----------
    def touching_block(self, rect, block):
        first_col = int(rect.left // TILE_SIZE)
        last_col = int(rect.right // TILE_SIZE)
        first_row = int(rect.top // TILE_SIZE)
        last_row = int(rect.bottom // TILE_SIZE)
        for row in range(first_row, last_row + 1):
            for col in range(first_col, last_col + 1):
                if 0 <= row < self.rows and 0 <= col < self.cols and self.grid[row][col] == block:
                    tile = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if rect.colliderect(tile):
                        return True
        return False
