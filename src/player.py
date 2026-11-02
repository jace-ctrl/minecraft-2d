import pygame


from settings import (
    PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_SPEED,
    CROUCH_HEIGHT, CROUCH_SPEED,
    GRAVITY, JUMP_SPEED, MAX_FALL_SPEED, MAX_LIGHT, TILE_SIZE,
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

        # convert_alpha keeps the see-through pixels around the player
        image = pygame.image.load("public/textures/player.png").convert_alpha()

        # Normal (standing) sprite, drawn facing right; flip it once now so
        # we don't flip every frame
        standing = pygame.transform.scale(image, (PLAYER_WIDTH, PLAYER_HEIGHT))
        self.stand_right = standing
        self.stand_left = pygame.transform.flip(standing, True, False)

        # Crouching sprite: same width, squished down to CROUCH_HEIGHT
        crouched = pygame.transform.scale(image, (PLAYER_WIDTH, CROUCH_HEIGHT))
        self.crouch_right = crouched
        self.crouch_left = pygame.transform.flip(crouched, True, False)

        self.facing_right = True
        self.health = 20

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

    def hurt(self, dmg):
        self.health -= dmg

    def update(self, world):
        keys = pygame.key.get_pressed()

        # --- Crouching ---
        want_crouch = (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
                       or keys[pygame.K_s] or keys[pygame.K_DOWN])

        if want_crouch and not self.crouching:
            self.crouching = True
            self.set_height(CROUCH_HEIGHT)
        elif not want_crouch and self.crouching and self.can_stand_up(world):
            self.crouching = False
            self.set_height(PLAYER_HEIGHT)

        speed = CROUCH_SPEED if self.crouching else PLAYER_SPEED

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

        # No jumping while crouched
        jump = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
        if jump and self.on_ground and not self.crouching:
            self.vel_y = -JUMP_SPEED

        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)

        # Move sideways, then push back out of any block we ended up inside
        self.rect.x += dx
        for tile in world.solid_tiles_touching(self.rect):
            if dx > 0:
                self.rect.right = tile.left
            elif dx < 0:
                self.rect.left = tile.right

        # Move up/down, then do the same
        self.rect.y += self.vel_y
        self.on_ground = False
        for tile in world.solid_tiles_touching(self.rect):
            if self.vel_y > 0:
                self.rect.bottom = tile.top
                self.on_ground = True
            elif self.vel_y < 0:
                self.rect.top = tile.bottom
            self.vel_y = 0

        # Remember how bright it is where the player is standing.
        # world.light is indexed by tile, so convert pixels -> tile first.
        col = int(self.rect.centerx // TILE_SIZE)
        row = int(self.rect.centery // TILE_SIZE)
        self.light_level = world.light_at(col, row)

    def draw(self, screen, camera):
        if self.crouching:
            image = self.crouch_right if self.facing_right else self.crouch_left
        else:
            image = self.stand_right if self.facing_right else self.stand_left
        if self.light_level < MAX_LIGHT:
            # Darken a copy of the sprite. Multiplying the colours by a grey
            # keeps the see-through pixels see-through, unlike a black square.
            shade = int(255 * self.light_level / MAX_LIGHT)
            image = image.copy()
            image.fill((shade, shade, shade, 255), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(image, self.rect.move(-camera.x, -camera.y))
