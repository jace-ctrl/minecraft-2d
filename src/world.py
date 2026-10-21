import math
from collections import deque
import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, WORLD_COLS, WORLD_ROWS,
    AIR, GRASS, DIRT, STONE, NON_SOLID, BLOCK_TEXTURES,
    MAX_LIGHT, SUNLIGHT, LIGHT_FALLOFF_AIR, LIGHT_FALLOFF_SOLID, LIGHT_SOURCES,
)

# Average row of the surface (row 0 is the top of the world)
GRASS_ROW = 20
DIRT_DEPTH = 4


def load_textures():
    textures = {}
    for block, name in BLOCK_TEXTURES.items():
        # convert_alpha keeps the see-through parts of the torch
        image = pygame.image.load(f"public/textures/{name}.png").convert_alpha()
        textures[block] = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))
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
    def __init__(self):
        self.cols = WORLD_COLS
        self.rows = WORLD_ROWS
        self.width = self.cols * TILE_SIZE
        self.height = self.rows * TILE_SIZE
        self.grid = self.generate()
        self.textures = load_textures()
        self.shades = make_shades()
        self.light = []
        self.compute_light()

    def generate(self):
        grid = [[AIR] * self.cols for _ in range(self.rows)]
        for col in range(self.cols):
            # Gentle hills: never more than one block of change per column
            surface = GRASS_ROW + round(4 * math.sin(col / 10) + 2 * math.sin(col / 23))
            for row in range(surface, self.rows):
                if row == surface:
                    grid[row][col] = GRASS
                elif row <= surface + DIRT_DEPTH:
                    grid[row][col] = DIRT
                else:
                    grid[row][col] = STONE
        return grid

    # ---------- blocks ----------

    def block_at(self, col, row):
        if col < 0 or col >= self.cols or row < 0 or row >= self.rows:
            return AIR
        return self.grid[row][col]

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
        return block != AIR and block not in NON_SOLID

    def set_block(self, col, row, block):
        if col < 0 or col >= self.cols:
            return
        if row < 0 or row >= self.rows:
            return
        self.grid[row][col] = block
        # Any change can move shadows around, so redo the light
        self.compute_light()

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

    # ---------- lighting ----------

    def blocks_light(self, col, row):
        # Solid blocks slow light down; air and torches let it through
        return self.is_solid(col, row)

    def compute_light(self):
        # Step 1: start with everything dark
        self.light = [[0] * self.cols for _ in range(self.rows)]
        queue = deque()

        # Step 2: sunlight. Walk down each column from the sky until the
        # first solid block. Everything above it is fully lit.
        for col in range(self.cols):
            for row in range(self.rows):
                if self.blocks_light(col, row):
                    break
                self.light[row][col] = SUNLIGHT
                queue.append((col, row))

        # Step 3: light-giving blocks like torches
        for row in range(self.rows):
            for col in range(self.cols):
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
                if c < 0 or c >= self.cols or r < 0 or r >= self.rows:
                    continue
                if self.blocks_light(c, r):
                    new_level = level - LIGHT_FALLOFF_SOLID
                else:
                    new_level = level - LIGHT_FALLOFF_AIR
                if new_level > self.light[r][c]:
                    self.light[r][c] = new_level
                    queue.append((c, r))

    # ---------- drawing ----------

    def draw(self, screen, camera):
        # Only draw the tiles the camera can see.
        # Use the camera's CURRENT size, not the SCREEN_WIDTH/SCREEN_HEIGHT
        # constants, so a resized window still fills with tiles.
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
