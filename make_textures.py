import random
import pygame
from settings import GRASS, DIRT, STONE, BLOCK_COLORS

SIZE = 16

pygame.init()

def shade(color, amount):
    r, g, b = color
    r = max(0, min(255, r + amount))
    g = max(0, min(255, g + amount))
    b = max(0, min(255, b + amount))
    return (r, g, b)

def noisy_square(base):
    surface = pygame.Surface((SIZE, SIZE))
    for y in range(SIZE):
        for x in range(SIZE):
            roll = random.random()
            if roll < 0.15:
                color = shade(base, -25)
            elif roll < 0.30:
                color = shade(base, 25)
            else:
                color = base
            surface.set_at((x, y), color)
    return surface

def grass_square():
    surface = noisy_square(BLOCK_COLORS[DIRT])
    green = noisy_square(BLOCK_COLORS[GRASS])
    for y in range(4):
        for x in range(SIZE):
            surface.set_at((x, y), green.get_at((x, y)))
    return surface

pygame.image.save(noisy_square(BLOCK_COLORS[DIRT]), "public/textures/dirt.png")
pygame.image.save(noisy_square(BLOCK_COLORS[STONE]), "public/textures/stone.png")
pygame.image.save(grass_square(), "public/textures/grass.png")
print("saved textures")