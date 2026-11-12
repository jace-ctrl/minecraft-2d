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
    MOB_TEXTURES, MOB_BIOMES,
)
#

class Mob:
    num_Mobs = 0
    def __init__(self, x, y, world):
        # FRect is a Rect that keeps decimals, so slow speeds like 0.5 aren't lost
        Mob.num_Mobs += 1
        randy = random.randint(1,100)
        for i in SPAWN_RATES:
            if randy <= SPAWN_RATES[i]:
                self.type = i
        self.rect = pygame.FRect(0, 0, MOB_WIDTHS[self.type], MOB_LENGTHS[self.type])
        self.vel_y = 0
        self.rect.midbottom = (x, y)
        self.on_ground = False
        self.crouching = False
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
        return  world.grid[world.heights[col]][col] in MOB_BIOMES[self.type]

    def hurt(self, dmg):
        self.health -= dmg

    def update(self, world):
        speed = MOB_SPEEDS[self.type]
        dx = 0
        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)
        if random.randint(1,100) == 1:
            dx = random.randint(-5 * TILE_SIZE, 5 * TILE_SIZE)
            self.move(dx, world)
        # Remember how bright it is where the player is standing.
        # world.light is indexed by tile, so convert pixels -> tile first.
        col = int(self.rect.centerx // TILE_SIZE)
        row = int(self.rect.centery // TILE_SIZE)
        self.light_level = world.light_at(col, row)

    def move(self, distance, world):
        # Recursive function that moves the mob
        # Varying mob speeds
        dx = 0
        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)
        if math.fabs(distance) <= MOB_SPEEDS[self.type]:
            return
        if distance == 0:
            return
        dx = MOB_SPEEDS[self.type] * distance/math.fabs(distance)
        self.rect.x += dx
        for tile in world.solid_tiles_touching(self.rect):
            # Push out of anyblock that the pig ends up inside
            if dx > 0:
                self.rect.right = tile.left
                self.rect.y += self.vel_y
                self.on_ground = False
                for tile in world.solid_tiles_touching(self.rect):
                    if self.vel_y > 0:
                        self.rect.bottom = tile.top
                        self.on_ground = True
                    elif self.vel_y < 0:
                        self.rect.top = tile.bottom
                    self.vel_y = 0
            elif dx < 0:
                self.rect.left = tile.right
                self.rect.y += self.vel_y
                self.on_ground = False
                for tile in world.solid_tiles_touching(self.rect):
                    if self.vel_y > 0:
                        self.rect.bottom = tile.top
                        self.on_ground = True
                    elif self.vel_y < 0:
                        self.rect.top = tile.bottom
                    self.vel_y = 0
        if len(world.solid_tiles_touching(self.rect)) == 0:
            self.rect.y += self.vel_y
            self.on_ground = False
            for tile in world.solid_tiles_touching(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.top
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = tile.bottom
                self.vel_y = 0
        return self.move(distance - dx, world)  # dx carries the sign, so this shrinks toward 0 both ways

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