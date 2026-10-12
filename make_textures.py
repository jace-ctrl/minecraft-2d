import random
import pygame
from settings import GRASS, DIRT, WOOD, TORCH, BLOCK_COLORS, BLOCK_TEXTURES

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

def wood_square():
    surface = noisy_square(BLOCK_COLORS[WOOD])
    dark = shade(BLOCK_COLORS[WOOD], -40)
    for y in range(SIZE):
        for x in (3, 8, 13):
            surface.set_at((x, y), dark)
    return surface

def torch_square():
    # See-through background, a short stick, and a flame on top
    surface = pygame.Surface((SIZE, SIZE), pygame.SRCALPHA)
    stick = (110, 80, 45)
    flame = (255, 200, 60)
    hot = (255, 240, 160)
    for y in range(7, SIZE):
        for x in (7, 8):
            surface.set_at((x, y), stick)
    for y in range(4, 7):
        for x in range(6, 10):
            surface.set_at((x, y), flame)
    for x in (7, 8):
        surface.set_at((x, 3), flame)
        surface.set_at((x, 5), hot)
    return surface

# Blocks that need a custom look. Anything not listed here gets a plain noisy square.
SPECIAL = {
    GRASS: grass_square,
    WOOD: wood_square,
    TORCH: torch_square,
}

for block, name in BLOCK_TEXTURES.items():
    if block in SPECIAL:
        surface = SPECIAL[block]()
    else:
        surface = noisy_square(BLOCK_COLORS[block])
    pygame.image.save(surface, f"public/textures/{name}.png")
    print(f"saved {name}.png")

print("saved textures")
