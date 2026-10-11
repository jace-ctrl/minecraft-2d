import pygame

from settings import (
    PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_SPEED, PLAYER_COLOR,
    GRAVITY, JUMP_SPEED, MAX_FALL_SPEED,
)


class Player:
    def __init__(self, x, y):
        # (x, y) is where the player's feet go
        # FRect is a Rect that keeps decimals, so slow speeds like 0.5 aren't lost
        self.rect = pygame.FRect(0, 0, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.rect.midbottom = (x, y)
        self.vel_y = 0
        self.on_ground = False

    def update(self, world):
        keys = pygame.key.get_pressed()

        dx = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= PLAYER_SPEED
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += PLAYER_SPEED

        jump = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
        if jump and self.on_ground:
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

    def draw(self, screen, camera):
        pygame.draw.rect(screen, PLAYER_COLOR, self.rect.move(-camera.x, -camera.y))
