import math

import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, WORLD_COLS, WORLD_ROWS,
    AIR, GRASS, DIRT, STONE, BLOCK_COLORS,
)

# Average row of the surface (row 0 is the top of the world)
GRASS_ROW = 20
DIRT_DEPTH = 4

def load_textures():
    names = {GRASS: "grass", DIRT: "dirt", STONE: "stone"}
    textures = {}
    for block, name in names.items():
        image = pygame.image.load(f"public/textures/{name}.png").convert()
        textures[block] = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))
    return textures

class World:
    def __init__(self):
        self.cols = WORLD_COLS
        self.rows = WORLD_ROWS
        self.width = self.cols * TILE_SIZE
        self.height = self.rows * TILE_SIZE
        self.grid = self.generate()
        self.textures = load_textures()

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

    def surface_row(self, col):
        # Row of the highest solid block in this column
        for row in range(self.rows):
            if self.grid[row][col] != AIR:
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
        return self.grid[row][col] != AIR

    def set_block(self, col, row, block):
        if col < 0 or col >=self.cols:
            return
        if row < 0 or row >= self.rows:
            return
        self.grid[row][col] = block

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

    def draw(self, screen, camera):
        # Only draw the tiles the camera can see
        first_col = camera.x // TILE_SIZE
        last_col = min((camera.x + SCREEN_WIDTH) // TILE_SIZE, self.cols - 1)
        first_row = camera.y // TILE_SIZE
        last_row = min((camera.y + SCREEN_HEIGHT) // TILE_SIZE, self.rows - 1)
        for row in range(first_row, last_row + 1):
            for col in range(first_col, last_col + 1):
                block = self.grid[row][col]
                if block == AIR:
                    continue
                x = col * TILE_SIZE - camera.x
                y = row * TILE_SIZE - camera.y
                screen.blit(self.textures[block], (x, y))