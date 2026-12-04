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
    MOB_TEXTURES, MOB_BIOMES, HOSTILE, HURT_COOLDOWN,
    KNOCKBACK, KNOCKBACK_UP, KNOCKBACK_FRICTION,
)
#

class Mob:
    num_Mobs = 0
    def __init__(self, x, y, world, hostile):
        # FRect is a Rect that keeps decimals, so slow speeds like 0.5 aren't lost
        table = HOSTILE if hostile else SPAWN_RATES   # evil mobs vs chill mobs
        Mob.num_Mobs += 1
        randy = random.randint(1, 100)
        for i in table:
            if randy <= table[i]:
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
        self.vel_x = 0

        self.hurt_timer = 0      # frames left of the red flash

        self.state = "idle"      # idle / wander / flee / chase
        self.timer = 0           # frames until we pick a new thing to do
        self.walk_dir = 1        # -1 = left, 1 = right

    def set_height(self, new_height):
        # Change how tall the hitbox is while keeping the feet in the same spot
        feet = self.rect.midbottom
        self.rect.height = new_height
        self.rect.midbottom = feet

    def can_spawn(self, world):
        # rect is in pixels, heights/grid are indexed by tile
        col = int(self.rect.centerx // TILE_SIZE)
        return world.grid[world.heights[col]][col] in MOB_BIOMES[self.type]

    def hurt(self, dmg, from_x=None):
        if self.hurt_timer > 0:
            return                  # still invincible from the last hit
        self.hurt_timer = HURT_COOLDOWN
        # from_x = x position of whatever hit us (None = unknown, e.g. falling)
        self.health -= dmg
        if from_x is not None:
            # push the mob away from whatever hit it
            direction = 1 if self.rect.centerx > from_x else -1
            self.vel_x = KNOCKBACK * direction
        if self.on_ground:
            self.vel_y = -4                                   # little hop when hit
        if not self.hostile:
            self.state = "flee"
            self.timer = random.randint(3 * FPS, 5 * FPS)     # panic for 3-5 seconds
            if from_x is None:
                self.walk_dir = random.choice([-1, 1])
            else:
                self.walk_dir = 1 if self.rect.centerx > from_x else -1   # away from attacker

    def update(self, world, player):
        speed = MOB_SPEEDS[self.type]
        self.timer -= 1
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
        to_player = player.rect.centerx - self.rect.centerx   # + means player is to the right

        # --- decide which way to walk ---
        if self.hostile and abs(to_player) < 10 * TILE_SIZE:
            self.state = "chase"
            dx = speed if to_player > 0 else -speed
        elif self.state == "flee":
            dx = -speed if to_player > 0 else speed           # opposite way from player
            if self.timer <= 0:
                self.state = "idle"
        else:
            if self.timer <= 0:                               # bored, pick something new
                self.state = random.choice(["idle", "wander"])
                self.walk_dir = random.choice([-1, 1])
                self.timer = random.randint(FPS, 4 * FPS)
            dx = self.walk_dir * speed * 0.5 if self.state == "wander" else 0

        # --- same physics as the player ---
        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)

        self.rect.x += dx
        blocked = False
        for tile in world.solid_tiles_touching(self.rect):
            blocked = True
            if dx > 0:
                self.rect.right = tile.left
            elif dx < 0:
                self.rect.left = tile.right
        if dx:
            self.facing_right = dx > 0
        if blocked and self.on_ground:
            self.vel_y = -JUMP_SPEED                          # auto-hop up 1-block steps

        self.rect.y += self.vel_y
        self.on_ground = False
        for tile in world.solid_tiles_touching(self.rect):
            if self.vel_y > 0:
                self.rect.bottom = tile.top
                self.on_ground = True
            elif self.vel_y < 0:
                self.rect.top = tile.bottom
            self.vel_y = 0

        # zombies hurt you on touch (player.hurt already has a cooldown)
        if self.hostile and self.rect.colliderect(player.rect):
            player.hurt(2, self.rect.centerx)

        col = int(self.rect.centerx // TILE_SIZE)
        row = int(self.rect.centery // TILE_SIZE)
        self.light_level = world.light_at(col, row)

        # Slide from knockback (move() already stops at walls)
        if self.vel_x:
            self.move(self.vel_x, world)
            self.vel_x *= KNOCKBACK_FRICTION
            if abs(self.vel_x) < 0.1:
                self.vel_x = 0
            self.x = self.rect.midbottom[0]   # keep self.x in sync if update uses it

    def move(self, distance, world):
        # walk `distance` pixels sideways (negative = left), stop at walls
        self.rect.x += distance
        if world.solid_tiles_touching(self.rect):
            self.rect.x -= distance     # blocked: stay put
        elif distance:
            self.facing_right = distance > 0

    def draw(self, screen, camera):
        image = self.image
        if not self.facing_right:
            image = pygame.transform.flip(image, True, False)
        if self.light_level < MAX_LIGHT:
            # Darken a copy of the sprite. Multiplying the colours by a grey
            # keeps the see-through pixels see-through, unlike a black square.
            shade = int(255 * self.light_level / MAX_LIGHT)
            image = image.copy()
            image.fill((shade, shade, shade, 255), special_flags=pygame.BLEND_RGBA_MULT)
        # Frames are wider than the hitbox (room for swinging arms), so
        # line up the feet instead of the top-left corner
        if self.hurt_timer > 0:
            # Flash red right after taking damage (same as the player)
            image = image.copy()
            image.fill((255, 120, 120, 255), special_flags=pygame.BLEND_RGBA_MULT)
        spot = image.get_rect(midbottom=self.rect.midbottom)
        screen.blit(image, spot.move(-camera.x, -camera.y))

    def draw_outline(self, screen, camera, color):
        # Trace the edge of the sprite's visible pixels instead of its whole box
        image = self.image
        if not self.facing_right:
            image = pygame.transform.flip(image, True, False)
        points = pygame.mask.from_surface(image).outline()
        if len(points) < 2:
            return
        spot = image.get_rect(midbottom=self.rect.midbottom)
        left, top = spot.x - camera.x, spot.y - camera.y
        pygame.draw.lines(screen, color, True, [(left + x, top + y) for x, y in points], 2)