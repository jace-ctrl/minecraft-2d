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
    KNOCKBACK, KNOCKBACK_UP, KNOCKBACK_FRICTION, ANIMATION_PACK,
    MOB_SCALES, MOB_DAMAGE, BOSS, ZOMBIE, BOSS_ATTACK_RANGE, FIREBALL_SPEED, 
    FIREBALL_SIZE, FIREBALL_DAMAGE, FIREBALL_LIFETIME, FIREBALL_COOLDOWN, 
    BOSS_JUMP_TIME, SLAM_CHANCE, SLAM_RANGE, SLAM_DAMAGE, SUMMON_COOLDOWN, MAX_MINIONS,
    CRACK_TIME, CRACK_SPREAD_SPEED,
)
#

def load_mob_anims(name, scale: float = 1.0):
    # Sheets rendered from art/mobs.blend (see art/render_mobs.py), same format
    # as the player's: one row of right-facing frames, described by anims.json.
    folder = f"public/textures/mobs/{name}/"
    with open(folder + "anims.json") as f:
        all_anims = json.load(f)
    suffix = "_goofy" if ANIMATION_PACK == "goofy" else ""
    info, frames = {}, {}
    for anim in all_anims:
        if anim.endswith("_goofy"):
            continue
        sheet_name = anim + suffix if anim + suffix in all_anims else anim
        info[anim] = all_anims[sheet_name]
        sheet = pygame.image.load(f"{folder}{sheet_name}_right.png").convert_alpha()
        w, h = info[anim]["frame_width"], info[anim]["frame_height"]
        right = [sheet.subsurface((i * w, 0, w, h)) for i in range(info[anim]["frames"])]
        if scale != 1:
            right = [pygame.transform.scale(f, (int(w * scale), int(h * scale))) for f in right]
        frames[anim] = {True: right, False: [pygame.transform.flip(f, True, False) for f in right]}
    return info, frames


class Mob:
    num_Mobs = 0
    anims = {}   # mob type -> (anim info, frames); loaded once, shared by every mob
    def __init__(self, x, y, world, hostile, mob_type=None):
        # FRect is a Rect that keeps decimals, so slow speeds like 0.5 aren't lost
        table = HOSTILE if hostile else SPAWN_RATES
        Mob.num_Mobs += 1
        if mob_type is not None:
            self.type = mob_type
        else:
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

        if self.type not in Mob.anims:
            Mob.anims[self.type] = load_mob_anims(MOB_TEXTURES[self.type], MOB_SCALES.get(self.type, 1))
        self.anim_info, self.frames = Mob.anims[self.type]
        self.anim = "idle"
        self.anim_time = 0       # game frames since the current animation started
        self.action = None       # one-shot animation (boss attacks) that beats walk/idle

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
            player.hurt(MOB_DAMAGE.get(self.type, 2), self.rect.centerx)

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

        # walk while going somewhere (chasing / fleeing / wandering / knocked back)
        self.moving = bool(dx or self.vel_x)
        if self.action and self.anim_frame() >= self.anim_info[self.action]["frames"]:
            self.action = None
        name = self.action or ("walk" if self.moving else "idle")
        if name != self.anim:
            self.anim, self.anim_time = name, 0
        else:
            self.anim_time += 1

    def play(self, name):
        # Start a one-shot animation, if this mob has one by that name
        if name in self.anim_info:
            self.action = self.anim = name
            self.anim_time = 0

    def anim_frame(self):
        # How many animation frames have gone by (each animation has its own fps)
        return self.anim_time * self.anim_info[self.anim]["fps"] // FPS

    def current_frame(self):
        info = self.anim_info[self.anim]
        index = self.anim_frame()
        index = index % info["frames"] if info["loop"] else min(index, info["frames"] - 1)
        return self.frames[self.anim][self.facing_right][index]

    def move(self, distance, world):
        # walk `distance` pixels sideways (negative = left), stop at walls
        self.rect.x += distance
        if world.solid_tiles_touching(self.rect):
            self.rect.x -= distance     # blocked: stay put
        elif distance:
            self.facing_right = distance > 0

    def draw(self, screen, camera):
        image = self.current_frame()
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
        image = self.current_frame()
        points = pygame.mask.from_surface(image).outline()
        if len(points) < 2:
            return
        spot = image.get_rect(midbottom=self.rect.midbottom)
        left, top = spot.x - camera.x, spot.y - camera.y
        pygame.draw.lines(screen, color, True, [(left + x, top + y) for x, y in points], 2)

def make_crack_image(self):
# A few jagged dark lines running down from the top edge of a tile
    surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    for _ in range(random.randint(2, 3)):                # 2-3 branches
        px, py = random.randint(6, TILE_SIZE - 6), 0
        while py < TILE_SIZE * 0.8:
            nx = px + random.randint(-6, 6)
            ny = py + random.randint(4, 9)
            pygame.draw.line(surf, (25, 20, 20, 230), (px, py), (nx, ny), 2)
            px, py = nx, ny
    return surf


class SlamCrack:
    def __init__(self, world, center_x, floor_row):
        self.age = 0
        self.center_col = int(center_x // TILE_SIZE)
        reach = SLAM_RANGE // TILE_SIZE
        self.tiles = []   # (col, row, image)
        for col in range(self.center_col - reach, self.center_col + reach + 1):
            if 0 <= col < world.cols and world.is_solid(col, floor_row):
                self.tiles.append((col, floor_row, make_crack_image(self)))

    def update(self):
        # Returns False once the cracks have fully faded
        self.age += 1
        return self.age < CRACK_TIME

    def draw(self, screen, camera, world):
        spread = self.age * CRACK_SPREAD_SPEED            # how far out the crack has reached
        alpha = int(255 * (1 - self.age / CRACK_TIME))    # fades out over time
        for col, row, image in self.tiles:
            if abs(col - self.center_col) > spread:
                continue                                  # crack hasn't reached this tile yet
            if not world.is_solid(col, row):
                continue                                  # block was mined, nothing to crack
            image.set_alpha(alpha)
            screen.blit(image, (col * TILE_SIZE - camera.x, row * TILE_SIZE - camera.y))

class Fireball:
    def __init__(self, x, y, target_x, target_y):
        self.rect = pygame.FRect(0, 0, FIREBALL_SIZE, FIREBALL_SIZE)
        self.rect.center = (x, y)
        # Aim straight at the target: turn the direction into a length-1 arrow, then speed it up
        dx, dy = target_x - x, target_y - y
        length = math.hypot(dx, dy) or 1
        self.vel_x = dx / length * FIREBALL_SPEED
        self.vel_y = dy / length * FIREBALL_SPEED
        self.life = FIREBALL_LIFETIME

    def update(self, world, player):
        # Returns False when the fireball should disappear
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.life -= 1
        if self.rect.colliderect(player.rect):
            player.hurt(FIREBALL_DAMAGE, self.rect.centerx)
            return False
        return self.life > 0

    def draw(self, screen, camera):
        # No texture needed: an orange ball with a yellow middle
        center = (self.rect.centerx - camera.x, self.rect.centery - camera.y)
        r = FIREBALL_SIZE // 2
        pygame.draw.circle(screen, (255, 90, 0), center, r)
        pygame.draw.circle(screen, (255, 220, 60), center, r // 2)


class Boss(Mob):
    def __init__(self, x, y, world):
        super().__init__(x, y, world, True, mob_type=BOSS)
        self.new_fireballs = []   # main.py moves these into its own lists every frame
        self.new_cracks = []
        self.new_minions = []
        self.minions = []         # zombies this boss summoned that are still alive
        self.fireball_timer = FIREBALL_COOLDOWN
        self.jump_timer = random.randint(*BOSS_JUMP_TIME)
        self.summon_timer = SUMMON_COOLDOWN
        self.slamming = False
        self.fireball_ready = False   # cast started, fireball leaves his hand mid-throw
        self.play("roar")

    def done_dying(self):
        # main.py keeps a dead boss around until the death animation (+1s) has played
        info = self.anim_info["death"]
        return self.health <= 0 and self.anim_time >= info["frames"] * FPS // info["fps"] + FPS

    def update(self, world, player):
        if self.health <= 0:
            # shortcut: no physics while dying, so a boss killed mid-jump dies in the air
            if self.action != "death":
                self.play("death")
            self.anim_time += 1
            return
        was_in_air = not self.on_ground
        super().update(world, player)               # normal chasing + physics
        landed = was_in_air and self.on_ground      # True only on the frame we touch down
        near = abs(player.rect.centerx - self.rect.centerx) < BOSS_ATTACK_RANGE

        # --- fireball ---
        self.fireball_timer -= 1
        if self.fireball_timer <= 0 and near and not self.action:   # wait for the last move to finish
            self.play("cast")
            self.fireball_ready = True
            self.fireball_timer = FIREBALL_COOLDOWN
        # throw on frame 5 of the cast (or right away if another attack cut it short)
        if self.fireball_ready and (self.action != "cast" or self.anim_frame() >= 5):
            self.fireball_ready = False
            self.new_fireballs.append(
                Fireball(self.rect.centerx, self.rect.centery - 20, *player.rect.center))

        # --- random jump (sometimes a slam) ---
        self.jump_timer -= 1
        if self.jump_timer <= 0 and self.on_ground and not self.action:
            self.slamming = random.random() < SLAM_CHANCE
            self.vel_y = -JUMP_SPEED * (1.6 if self.slamming else 1.2)   # slams jump higher
            self.jump_timer = random.randint(*BOSS_JUMP_TIME)
            if self.slamming:
                self.play("slam")     # its smash frame lines up with the landing

        # --- ground slam: cracks the floor, hurts you only if you're on the same floor ---
        if landed and self.slamming:
            self.slamming = False
            # the block under the boss's feet is the floor row
            self.new_cracks.append(SlamCrack(world, self.rect.centerx, int(self.rect.bottom // TILE_SIZE)))
            same_floor = (player.on_ground
                          and abs(player.rect.bottom - self.rect.bottom) < TILE_SIZE // 2)
            close = abs(player.rect.centerx - self.rect.centerx) < SLAM_RANGE
            if same_floor and close:
                player.hurt(SLAM_DAMAGE, self.rect.centerx)

        # --- summon zombies ---
        self.minions = [m for m in self.minions if m.health > 0]
        self.summon_timer -= 1
        if self.summon_timer <= 0 and near and not self.action and len(self.minions) < MAX_MINIONS:
            for side in (-1, 1):                     # one on each side of the boss
                x = self.rect.centerx + side * 2 * TILE_SIZE
                zombie = Mob(x, self.rect.bottom, world, True, mob_type=ZOMBIE)
                if not world.solid_tiles_touching(zombie.rect):   # don't spawn inside walls
                    self.new_minions.append(zombie)
                    self.minions.append(zombie)
            self.play("summon")
            self.summon_timer = SUMMON_COOLDOWN