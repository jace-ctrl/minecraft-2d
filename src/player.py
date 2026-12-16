from collections import defaultdict
import json
import pygame
import math


from settings import (
    PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_SPEED,
    CROUCH_HEIGHT, CROUCH_SPEED, WATER, WATER_JUMP, WATER_GRAVITY,
    GRAVITY, JUMP_SPEED, MAX_FALL_SPEED, MAX_LIGHT, TILE_SIZE, FPS,
    ANIMATION_PACK, ARROW, COMPASS, MAX_HEALTH, MAX_AIR, SAFE_FALL_TILES, HURT_COOLDOWN,
    BLOCK_TEXTURES, MAX_HUNGER, HUNGER_DRAIN, HUNGER_TICK, FOOD_VALUES, KNOCKBACK, KNOCKBACK_UP, KNOCKBACK_FRICTION,
    LADDER, CLIMB_SPEED, SPEED_PER_LEVEL, ARMOR_LEVELS,
)


class Player:
    def __init__(self, x, y):
        # (x, y) is where the player's feet go
        # FRect is a Rect that keeps decimals, so slow speeds like 0.5 aren't lost
        self.rect = pygame.FRect(0, 0, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.rect.midbottom = (x, y)
        self.vel_y = 0
        self.on_ground = False
        self.crouching = False
        # How bright the tile the player stands in is (0..MAX_LIGHT).
        # update() refreshes it from the world; draw() uses it to darken the sprite.
        self.light_level = MAX_LIGHT
        self.arrow = None

        # Animations made in Blender (art/player.blend). Each sheet is one row
        # of frames facing right; anims.json says how many frames, how fast,
        # and whether it loops.
        with open("public/textures/player/anims.json") as f:
            all_anims = json.load(f)
        # The goofy pack has "<name>_goofy" sheets. Load them under the normal
        # names ("walk", "swim", ...) so the rest of the code doesn't care.
        suffix = "_goofy" if ANIMATION_PACK == "goofy" else ""
        self.anim_info = {}
        # self.frames["walk"][True] = right-facing walk frames, [False] = left
        self.frames = {}
        for name in all_anims:
            if name.endswith("_goofy"):
                continue
            # Use the pack's version if it has one, otherwise the normal one
            sheet_name = name + suffix if name + suffix in all_anims else name
            info = self.anim_info[name] = all_anims[sheet_name]
            # convert_alpha keeps the see-through pixels around the player
            sheet = pygame.image.load(f"public/textures/player/{sheet_name}_right.png").convert_alpha()
            w, h = info["frame_width"], info["frame_height"]
            right = [sheet.subsurface((i * w, 0, w, h)) for i in range(info["frames"])]
            # Flip each frame on its own (flipping the whole sheet would play it backwards)
            left = [pygame.transform.flip(frame, True, False) for frame in right]
            self.frames[name] = {True: right, False: left}
        self.anim = "idle"
        self.anim_time = 0       # game frames since the current animation started
        self.swinging = None     # "attack" or "mine" while an arm swing is playing
        self.moving = False
        self.in_water = False

        self.facing_right = True
        self.health = MAX_HEALTH
        self.armor = []          # main.py points this at inventory.armor
        self.vel_x = 0
        self.air = MAX_AIR
        self.hunger = MAX_HUNGER
        self.hunger_timer = 0      # frames counted for hunger drain / heal / starve
        # Hunger icon for the hunger bar, plus a dark copy for empty spots
        self.hunger_image = pygame.transform.scale(
            pygame.image.load("public/textures/ui/hunger.png").convert_alpha(), (18, 18))
        self.hunger_empty = self.hunger_image.copy()
        self.hunger_empty.fill((60, 60, 60, 255), special_flags=pygame.BLEND_RGBA_MULT)
        self.hurt_timer = 0        # frames of invincibility left after a hit
        self.fall_start_y = None   # highest point since leaving the ground
        self.spawn = (x, y)
        self.arrow_image = pygame.image.load("public/textures/blocks/direction.png").convert_alpha()
        # Heart pictures for the health bar (15x15, scaled to 18x18)
        self.heart_images = {
            name: pygame.transform.scale(pygame.image.load(f"public/textures/ui/{name}.png").convert_alpha(), (18, 18))
            for name in ("heart", "half_heart", "empty_heart")
        }
        self.bubble_image = pygame.transform.scale(
            pygame.image.load("public/textures/ui/bubble.png").convert_alpha(), (16, 15))
        self.jump_bonus = 0
        self.speed_bonus = 0       # 0, 1 or 2 depending on speed berries eaten
        

    def set_height(self, new_height):
        # Change how tall the hitbox is while keeping the feet in the same spot
        feet = self.rect.midbottom
        self.rect.height = new_height
        self.rect.midbottom = feet

    def can_stand_up(self, world):
        # Pretend we're full height and see if anything is in the way.
        # If a block is over our head we have to stay crouched.
        test = self.rect.copy()
        test.height = PLAYER_HEIGHT
        test.midbottom = self.rect.midbottom
        return len(world.solid_tiles_touching(test)) == 0

    def hurt(self, dmg, from_x=None):
        # from_x = the x position of whatever hit us, so we fly away from it
        if from_x is not None:
            # only attacks have a from_x; armor doesn't help with falling, hunger or drowning.
            # each armor point blocks 4%, so full diamond (14) blocks 56%
            points = sum(ARMOR_LEVELS.get(piece, 0) for piece in self.armor)
            dmg = max(1, round(dmg * (1 - 0.04 * points)))
        self.health -= dmg
        if self.health <= 0:
            self.respawn()
            return               # skip knockback, we've already been moved to spawn
        if from_x is not None:
            self.knockback(from_x)
    
    def land(self):
        # Called when our feet touch something: a block or a platform
        self.on_ground = True
        if self.fall_start_y is not None:
            tiles = (self.rect.bottom - self.fall_start_y) / TILE_SIZE
            if tiles > SAFE_FALL_TILES:
                self.hurt(int(tiles - SAFE_FALL_TILES))
            self.fall_start_y = None

    def knockback(self, from_x):
        direction = 1 if self.rect.centerx >= from_x else -1
        self.vel_x = KNOCKBACK * direction
        self.vel_y = -KNOCKBACK_UP

    def eat(self, food):
        # Returns True if we actually ate (so the item gets used up)
        if self.hunger >= MAX_HUNGER:
            return False                  # not hungry, don't waste food
        self.hunger = min(MAX_HUNGER, self.hunger + FOOD_VALUES[food])
        return True

    def respawn(self):
        self.rect.midbottom = self.spawn
        self.vel_y = 0
        self.health = MAX_HEALTH
        self.air = MAX_AIR
        self.hunger = MAX_HUNGER
        self.fall_start_y = None

    def compass(self, world, screen, camera):
        rect = pygame.FRect(0, 0, TILE_SIZE, TILE_SIZE)
        x = world.goalx * TILE_SIZE < self.rect.x
        if x:
            x = False
        else:
            x = True
        rect.y = self.rect.y + 2 * TILE_SIZE
        rect.x = self.rect.midbottom[0]
        self.arrow = pygame.transform.scale(self.arrow_image,(rect.width, rect.height))
        self.arrow = pygame.transform.flip(self.arrow, x, False)
        screen.blit(self.arrow, rect.move(-camera.x, -camera.y - 3 * TILE_SIZE))

    def eat_jump_berry(self, level):
        # Berries have to be eaten in order: level 1 first, then level 2.
        # Each one only works once. Returns True if it was eaten.
        if self.jump_bonus != level - 1:
            return False
        self.jump_bonus = level
        return True

    def eat_speed_berry(self, level):
        # Level 1 first, then level 2. Each works once. Returns True if eaten.
        if self.speed_bonus != level - 1:
            return False
        self.speed_bonus = level
        return True
    
    def update(self, world, frozen=False):
        keys = pygame.key.get_pressed()
        if frozen:
            keys = defaultdict(bool)
        if self.hurt_timer > 0:
            self.hurt_timer -= 1

        # --- Hunger ---
        self.hunger_timer += 1
        if self.hunger_timer % HUNGER_DRAIN == 0:
            self.hunger = max(0, self.hunger - 1)
        if self.hunger_timer % HUNGER_TICK == 0:
            if self.hunger >= MAX_HUNGER - 2 and self.health < MAX_HEALTH:
                self.health += 1          # well fed: slowly heal
            elif self.hunger == 0:
                self.hurt(1)              # starving: slowly lose health

        # --- Crouching ---
        want_crouch = (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
                       or keys[pygame.K_s] or keys[pygame.K_DOWN])

        show_coords = (keys[pygame.K_p])



        if show_coords:
            print(self.rect.midbottom[0] // TILE_SIZE, ", ", -1 * self.rect.midbottom[1] // TILE_SIZE)

        if want_crouch and not self.crouching:
            self.crouching = True
            self.set_height(CROUCH_HEIGHT)
        elif not want_crouch and self.crouching and self.can_stand_up(world):
            self.crouching = False
            self.set_height(PLAYER_HEIGHT)

            
        in_water = world.touching_block(self.rect, WATER)
        self.in_water = in_water
        land_jump = math.sqrt(7 ** 2 + 2 * 0.5 * TILE_SIZE * self.jump_bonus)   # NEW
        JUMP_SPEED = WATER_JUMP if in_water else land_jump                        # CHANGED (was "else 7")
        GRAVITY = WATER_GRAVITY if in_water else 0.5
        


        # --- Drowning ---
        head = pygame.FRect(self.rect.x, self.rect.y, self.rect.width, 8)
        if world.touching_block(head, WATER):
            self.air -= 1
            if self.air <= 0 and self.air % FPS == 0:
                self.hurt(2)     # out of air: hurt now, then once every second
        else:
            self.air = MAX_AIR
        if in_water:
            self.fall_start_y = None

        GRAVITY = WATER_GRAVITY if in_water else 0.5
        speed = CROUCH_SPEED if (self.crouching or in_water) else PLAYER_SPEED + SPEED_PER_LEVEL * self.speed_bonus



        dx = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += speed

        # Remember which way we last moved so the sprite faces that way
        if dx > 0:
            self.facing_right = True
        elif dx < 0:
            self.facing_right = False
        self.moving = dx != 0

        # Knockback pushes us on top of normal walking, then fades out
        dx += self.vel_x
        self.vel_x *= KNOCKBACK_FRICTION
        if abs(self.vel_x) < 0.1:
            self.vel_x = 0

        # No jumping while crouched
        jump = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
        if jump and self.on_ground and not self.crouching and not in_water: 
            self.vel_y = -JUMP_SPEED
        if in_water and jump and not self.crouching: 
                    self.vel_y = -WATER_JUMP

        # On a ladder: jump keys climb, crouch keys go down, otherwise hang still
        if world.touching_block(self.rect, LADDER):
            self.fall_start_y = None
            self.vel_y = -CLIMB_SPEED if jump else (CLIMB_SPEED if want_crouch else 0)
        else:
            self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)
        # Move sideways, then push back out of any block we ended up inside
        self.rect.x += dx
        for tile in world.solid_tiles_touching(self.rect):
            if dx > 0:
                self.rect.right = tile.left
            elif dx < 0:
                self.rect.left = tile.right

        # --- Fall Damage ---
        if not self.on_ground:
            if self.fall_start_y is None or self.rect.bottom < self.fall_start_y:
                self.fall_start_y = self.rect.bottom

        # Move up/down, then do the same
        old_bottom = self.rect.bottom          # where our feet were before moving
        self.rect.y += self.vel_y
        self.on_ground = False
        for tile in world.solid_tiles_touching(self.rect):
            if self.vel_y > 0:
                self.rect.bottom = tile.top
                self.land()
            elif self.vel_y < 0:
                self.rect.top = tile.bottom
            self.vel_y = 0

        # One-way platforms: only catch us if we're falling AND our feet
        # were above the platform last frame. Holding down drops through.
        if self.vel_y > 0 and not want_crouch:
            for tile in world.platform_tiles_touching(self.rect):
                if old_bottom <= tile.top:
                    self.rect.bottom = tile.top
                    self.land()
                    self.vel_y = 0
                    break

        # Remember how bright it is where the player is standing.
        # world.light is indexed by tile, so convert pixels -> tile first.
        col = int(self.rect.centerx // TILE_SIZE)
        row = int(self.rect.centery // TILE_SIZE)
        self.light_level = world.light_at(col, row)

        self.update_animation()

    def swing(self, name, target_x):
        # Play the punch ("attack") or block-breaking ("mine") swing once,
        # turned toward the x position that was clicked
        self.facing_right = target_x >= self.rect.centerx
        self.swinging = name
        self.anim = name
        self.anim_time = 0

    def anim_frame_number(self):
        # How many animation frames have gone by (the game runs at FPS,
        # each animation has its own slower fps)
        return self.anim_time * self.anim_info[self.anim]["fps"] // FPS

    def update_animation(self):
        # A swing that has shown all its frames is finished
        if self.swinging and self.anim_frame_number() >= self.anim_info[self.swinging]["frames"]:
            self.swinging = None

        # Pick which animation should be playing right now
        if self.swinging:
            name = self.swinging
        elif self.in_water:
            name = "swim"
        elif not self.on_ground:
            name = "jump" if self.vel_y < 0 else "fall"
        elif self.moving:
            name = "walk"
        else:
            name = "idle"

        # Start a new animation from its first frame, otherwise keep going
        if name != self.anim:
            self.anim = name
            self.anim_time = 0
        else:
            self.anim_time += 1

    def current_frame(self):
        info = self.anim_info[self.anim]
        index = self.anim_frame_number()
        if info["loop"]:
            index %= info["frames"]
        else:
            # Animations that don't loop (like jump) stay on their last frame
            index = min(index, info["frames"] - 1)
        return self.frames[self.anim][self.facing_right][index]

    def draw(self, screen, camera):
        image = self.current_frame()
        if self.crouching:
            # There's no crouch animation, so squish the frame down to crouch height
            w, h = image.get_size()
            image = pygame.transform.scale(image, (w, h * CROUCH_HEIGHT // PLAYER_HEIGHT))
        if self.light_level < MAX_LIGHT:
            # Darken a copy of the sprite. Multiplying the colours by a grey
            # keeps the see-through pixels see-through, unlike a black square.
            shade = int(255 * self.light_level / MAX_LIGHT)
            image = image.copy()
            image.fill((shade, shade, shade, 255), special_flags=pygame.BLEND_RGBA_MULT)
        if self.hurt_timer > 0:
            # Flash red right after taking damage
            image = image.copy()
            image.fill((255, 120, 120, 255), special_flags=pygame.BLEND_RGBA_MULT)
        # Frames are wider than the hitbox (room for swinging arms), so
        # line up the feet instead of the top-left corner
        spot = image.get_rect(midbottom=self.rect.midbottom)
        screen.blit(image, spot.move(-camera.x, -camera.y))


    def draw_hud(self, screen, hotbar):
        # Hearts sit beside the hotbar: above it at the bottom, below it at the top.
        at_top = hotbar.y < screen.get_height() // 2
        y = (hotbar.y + hotbar.image.get_height() + 34) if at_top else (hotbar.y - 24)
        for i in range(MAX_HEALTH // 2):
            x = hotbar.x + i * 22
            hp = self.health - i * 2     # how much of this heart is left
            if hp >= 2:
                name = "heart"
            elif hp == 1:
                name = "half_heart"
            else:
                name = "empty_heart"
            screen.blit(self.heart_images[name], (x, y))
        # Keep air bubbles beside the hearts, only while underwater.
        if self.air < MAX_AIR:
            for i in range(math.ceil(10 * self.air / MAX_AIR)):
                bubble_y = y + 22 if at_top else y - 22
                screen.blit(self.bubble_image, (hotbar.x + 1 + i * 22, bubble_y))
        # Hunger bar: right end of the hotbar, filling from right to left
        right = hotbar.x + hotbar.image.get_width()
        for i in range(MAX_HUNGER // 2):
            x = right - (i + 1) * 22
            food = self.hunger - i * 2    # how much of this drumstick is left
            screen.blit(self.hunger_empty, (x, y))
            if food >= 2:
                screen.blit(self.hunger_image, (x, y))
            elif food == 1:
                # half: only draw the right half of the icon
                screen.blit(self.hunger_image, (x + 9, y), pygame.Rect(9, 0, 9, 18))