import math
import random
import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, WORLD_COLS, WORLD_ROWS,
    AIR, GRASS, DIRT, STONE, BLOCK_COLORS, BLOCK_TEXTURES, BIOMES
)

def __init__(self):
    self.type = random.randint(1, len(BIOMES))
    self.size = random.randint(20, 100)
    self.top = BIOMES[self.type[0]] # type: ignore
    self.fill = BIOMES[self.type[1]] # type: ignore