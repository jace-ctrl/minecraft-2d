import math

import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, SKY_COLOR,
    OUTLINE_COLOR, BAD_OUTLINE_COLOR, TILE_SIZE, AIR, GRASS, REACH,
)
from src.world import World
from src.player import Player
from src.camera import Camera


def hovered_tile(camera):
    # Which tile (col, row) is under the mouse right now?
    mouse_x, mouse_y = pygame.mouse.get_pos()
    col = (mouse_x + camera.x) // TILE_SIZE
    row = (mouse_y + camera.y) // TILE_SIZE
    return col, row


def in_world(world, col, row):
    return 0 <= col < world.cols and 0 <= row < world.rows


def in_reach(player, col, row):
    # Distance from the player's centre to the tile's centre, in pixels
    tile_cx = col * TILE_SIZE + TILE_SIZE // 2
    tile_cy = row * TILE_SIZE + TILE_SIZE // 2
    px, py = player.rect.center
    return math.hypot(tile_cx - px, tile_cy - py) <= REACH


def can_break(world, player, col, row):
    # Anything that isn't air can be broken (torches too, even though
    # you can walk through them)
    return (in_world(world, col, row)
            and in_reach(player, col, row)
            and world.block_at(col, row) != AIR)


def can_place(world, player, col, row):
    tile = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    has_neighbour = (world.is_solid(col + 1, row) or world.is_solid(col - 1, row)
                     or world.is_solid(col, row + 1) or world.is_solid(col, row - 1))
    return (in_world(world, col, row)
            and has_neighbour
            and in_reach(player, col, row)
            and world.block_at(col, row) == AIR
            and not player.rect.colliderect(tile))


def draw_tile_outline(screen, camera, col, row, colour):
    # Back from tile coords to screen coords, then draw just the border
    x = col * TILE_SIZE - camera.x
    y = row * TILE_SIZE - camera.y
    rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
    pygame.draw.rect(screen, colour, rect, 2)  # last arg = border width


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    world = World()
    camera = Camera(world.width, world.height)

    # Start in the middle of the world, standing on the surface
    spawn_col = world.cols // 2
    spawn_x = spawn_col * TILE_SIZE + TILE_SIZE // 2
    spawn_y = world.surface_row(spawn_col) * TILE_SIZE
    player = Player(spawn_x, spawn_y)

    running = True
    while running:
        # 1. Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                col, row = hovered_tile(camera)
                if event.button == 1 and can_break(world, player, col, row):
                    world.set_block(col, row, AIR)
                elif event.button == 3 and can_place(world, player, col, row):
                    world.set_block(col, row, GRASS)

        # 2. Update game state
        player.update(world)
        camera.update(player.rect)

        # 3. Draw
        screen.fill(SKY_COLOR)
        world.draw(screen, camera)
        player.draw(screen, camera)

        # Outline the tile under the mouse (drawn last so it sits on top).
        # Black if you can break or place here, red if you can't.
        col, row = hovered_tile(camera)
        if can_break(world, player, col, row) or can_place(world, player, col, row):
            color = OUTLINE_COLOR
        else:
            color = BAD_OUTLINE_COLOR
        draw_tile_outline(screen, camera, col, row, color)

        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
