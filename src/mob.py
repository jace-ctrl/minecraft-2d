import json
import pygame
import random
import math
from time import sleep
from src.world import World

from settings import (
    GRAVITY, JUMP_SPEED, MAX_FALL_SPEED, MAX_LIGHT, 
    TILE_SIZE, FPS, PIG, MOB_WIDTHS, MOB_LENGTHS, 
    MOB_SPEEDS, SPAWN_CHANCE, SPAWN_RATES, MOB_HEALTHS, 
    MOB_TEXTURES, MOB_BIOMES, HOSTILE,
)
#

class Mob:
    num_Mobs = 0
    def __init__(self, x, y, world, hostile):
        # FRect is a Rect that keeps decimals, so slow speeds like 0.5 aren't lost
        if hostile:
            Mob.num_Mobs += 1
            randy = random.randint(1,100)
            for i in HOSTILE:
                if randy <= HOSTILE[i]:
                    self.type = i
        else:
            Mob.num_Mobs += 1
            randy = random.randint(1,100)
            for i in SPAWN_RATES:
                if randy <= SPAWN_RATES[i]:
                    self.type = i
        self.rect = pygame.FRect(0, 0, MOB_WIDTHS[self.type], MOB_LENGTHS[self.type])
        self.vel_y = 0
        self.x = x
        self.y = y
        self.rect.midbottom = (x, y)
        self.on_ground = False
        self.crouching = False
        self.hostile = hostile
        # How bright the tile the mob stands in is (0..MAX_LIGHT).
        # update() refreshes it from the world; draw() uses it to darken the sprite.
        self.light_level = MAX_LIGHT
        self.moving = False

        # load img
        name = MOB_TEXTURES[self.type]
        self.image = pygame.image.load(f"public/textures/mobs/{name}/{name}.png").convert_alpha()

        self.facing_right = True
        self.health = MOB_HEALTHS[self.type]

    def set_height(self, new_height):
        # Change how tall the hitbox is while keeping the feet in the same spot
        feet = self.rect.midbottom
        self.rect.height = new_height
        self.rect.midbottom = feet

    def can_spawn(self, world):
        # rect is in pixels, heights/grid are indexed by tile
        col = int(self.rect.centerx // TILE_SIZE)
        return world.grid[world.heights[col]][col] in MOB_BIOMES[self.type]

    def hurt(self, dmg):
        self.health -= dmg

    def update(self, world, dt):
        speed = MOB_SPEEDS[self.type]
        x = random.randint(-8 * TILE_SIZE,8 * TILE_SIZE)
        y = world.heights[max(min(self.x + (x / TILE_SIZE), 499), 0)]
        dx = x
        dy = y - self.y
        dist = math.hypot(dx, dy)
        step = speed * dt
        if dist <= step:
            self.x, self.y = x, y
        else:
            self.x += dx / dist * step
            self.y += dy / dist * step
        self.rect.midbottom = self.x,self.y

    def move(self, distance, world):
        # walk `distance` pixels sideways (negative = left), stop at walls
        self.rect.x += distance
        if world.solid_tiles_touching(self.rect):
            self.rect.x -= distance     # blocked: stay put
        elif distance:
            self.facing_right = distance > 0

    def draw(self, screen, camera):
        image = self.image
        if self.light_level < MAX_LIGHT:
            # Darken a copy of the sprite. Multiplying the colours by a grey
            # keeps the see-through pixels see-through, unlike a black square.
            shade = int(255 * self.light_level / MAX_LIGHT)
            image = image.copy()
            image.fill((shade, shade, shade, 255), special_flags=pygame.BLEND_RGBA_MULT)
        # Frames are wider than the hitbox (room for swinging arms), so
        # line up the feet instead of the top-left corner
        spot = image.get_rect(midbottom=self.rect.midbottom)
        screen.blit(image, spot.move(-camera.x, -camera.y))