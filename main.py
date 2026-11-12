import math
import pygame
import random

from settings import (
    MOB_CAP, SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, SKY_COLOR, UNBREAKABLE,
    OUTLINE_COLOR, BAD_OUTLINE_COLOR, TILE_SIZE, AIR, REACH, SPAWN_CHANCE, WATER, 
    SAND, STONE, MOB_BIOMES, REPLACEABLE,
)
from src.inventory import Inventory
from src.hotbar import Hotbar
from src.world import World
from src.player import Player
from src.camera import Camera
from src.mob import Mob

def game_mouse_pos(scale, offset_x, offset_y):
    # Convert the real mouse position (window pixels) into game-surface
    # pixels, so clicks land on the right tile no matter the window size.
    mouse_x, mouse_y = pygame.mouse.get_pos()
    game_x = (mouse_x - offset_x) / scale
    game_y = (mouse_y - offset_y) / scale
    return int(game_x), int(game_y)


def hovered_tile(camera, mouse_pos):
    mouse_x, mouse_y = mouse_pos
    col = (mouse_x + camera.x) // TILE_SIZE
    row = (mouse_y + camera.y) // TILE_SIZE
    return col, row


def in_world(world, col, row):
    return 0 <= col < world.cols and 0 <= row < world.rows


def in_reach(player, col, row):
    tile_cx = col * TILE_SIZE + TILE_SIZE // 2
    tile_cy = row * TILE_SIZE + TILE_SIZE // 2
    px, py = player.rect.center
    return math.hypot(tile_cx - px, tile_cy - py) <= REACH


def can_break(world, player, col, row):
    block = world.block_at(col, row)
    return (in_world(world, col, row)
            and in_reach(player, col, row)
            and block != AIR
            and block not in UNBREAKABLE)


def can_place(world, player, col, row):
    tile = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    has_neighbour = (world.is_solid(col + 1, row) or world.is_solid(col - 1, row)
                     or world.is_solid(col, row + 1) or world.is_solid(col, row - 1))
    return (in_world(world, col, row)
            and has_neighbour
            and in_reach(player, col, row)
            and world.block_at(col, row) == AIR
            and not player.rect.colliderect(tile))


def draw_tile_outline(surface, camera, col, row, colour):
    x = col * TILE_SIZE - camera.x
    y = row * TILE_SIZE - camera.y
    rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
    pygame.draw.rect(surface, colour, rect, 2)


def draw_world_border(surface, camera, world):
    # Red tint over the edge columns so the end of the world is obvious
    edge = pygame.Surface((TILE_SIZE, SCREEN_HEIGHT), pygame.SRCALPHA)
    edge.fill((255, 40, 40, 70))
    for world_x in (0, world.width - TILE_SIZE):
        x = world_x - camera.x
        if -TILE_SIZE < x < SCREEN_WIDTH:
            surface.blit(edge, (x, 0))
            

def fit_to_window(window_width, window_height):
    # Work out how much to scale the 1280x720 game surface so it fits
    # inside the window without stretching, and where to put it so it
    # sits in the middle. Leftover space becomes black bars.
    scale = min(window_width / SCREEN_WIDTH, window_height / SCREEN_HEIGHT)
    scaled_width = int(SCREEN_WIDTH * scale)
    scaled_height = int(SCREEN_HEIGHT * scale)
    offset_x = (window_width - scaled_width) // 2
    offset_y = (window_height - scaled_height) // 2
    return scale, scaled_width, scaled_height, offset_x, offset_y


def main():
    pygame.init()

    window_width = SCREEN_WIDTH
    window_height = SCREEN_HEIGHT
    window = pygame.display.set_mode((window_width, window_height), pygame.RESIZABLE)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    # Everything is drawn onto this fixed-size surface. It never changes
    # size, so the game always looks the same no matter the window size.
    game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    world = World()
    hotbar = Hotbar(world.textures)
    inventory = Inventory(world.textures, hotbar)
    print("World seed:", world.seed)
    # Camera stays at SCREEN_WIDTH x SCREEN_HEIGHT because that is the
    # size of game_surface. Do NOT resize it when the window changes.
    camera = Camera(world.width, world.height)

    spawn_col = world.cols // 2
    spawn_x = spawn_col * TILE_SIZE + TILE_SIZE // 2
    spawn_y = world.surface_row(spawn_col) * TILE_SIZE
    player = Player(spawn_x, spawn_y)
    mobs = []
    scale, scaled_width, scaled_height, offset_x, offset_y = fit_to_window(
        window_width, window_height)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                window_width, window_height = event.size
                window = pygame.display.set_mode((window_width, window_height), pygame.RESIZABLE)
                scale, scaled_width, scaled_height, offset_x, offset_y = fit_to_window(
                    window_width, window_height)

            elif event.type == pygame.KEYDOWN:
                # Number keys 1-9 pick a hotbar slot (0-8)
                if pygame.K_1 <= event.key <= pygame.K_9:
                    hotbar.select(event.key - pygame.K_1)
                if event.key == pygame.K_e:
                    inventory.open = not inventory.open

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if inventory.open:
                    inventory.click(game_mouse_pos(scale, offset_x, offset_y))
                    continue
                mouse_pos = game_mouse_pos(scale, offset_x, offset_y)
                col, row = hovered_tile(camera, mouse_pos)
                tile_center_x = col * TILE_SIZE + TILE_SIZE // 2
                if event.button == 1:
                    # Left click always swings the arm: the mining swing if
                    # it breaks a block, otherwise a punch
                    if can_break(world, player, col, row):
                        inventory.add(world.block_at(col, row))
                        world.set_block(col, row, AIR)
                    else:
                        player.swing("attack", tile_center_x)
                elif event.button == 3 and can_place(world, player, col, row):
                    block = hotbar.selected_block()
                    if block != AIR:
                        world.set_block(col, row, block)
                        hotbar.slots[hotbar.selected] = AIR

        player.update(world, inventory.open)
        camera.update(player.rect)
        randy = random.randint(0,1000)
        if randy <= SPAWN_CHANCE and len(mobs) < MOB_CAP:
            dir = random.randint(0,1)
            randx = random.randint(10 ,20 )
            offset = randx if dir else -randx
            col = int(player.rect.centerx // TILE_SIZE) + offset
            col = max(0, min(len(world.heights) - 1, col))
            mobs.append(Mob(col * TILE_SIZE, world.heights[col] * TILE_SIZE, world))
            if not mobs[len(mobs) - 1].can_spawn(world):
                del mobs[len(mobs) - 1]
        for i in mobs:
            i.update(world)
             

        # 1. Draw the game at its normal size onto game_surface
        game_surface.fill(SKY_COLOR)
        world.draw(game_surface, camera)
        draw_world_border(game_surface, camera, world)
        player.draw(game_surface, camera)
        for mob in mobs:
            mob.draw(game_surface, camera)
        if inventory.open:
            inventory.draw(game_surface, game_mouse_pos(scale, offset_x, offset_y))
        else:
            hotbar.draw(game_surface)

        mouse_pos = game_mouse_pos(scale, offset_x, offset_y)
        col, row = hovered_tile(camera, mouse_pos)
        if can_break(world, player, col, row) or can_place(world, player, col, row):
            color = OUTLINE_COLOR
        else:
            color = BAD_OUTLINE_COLOR
        draw_tile_outline(game_surface, camera, col, row, color)

        # 2. Scale game_surface up (or down) to fit the window and show it.
        # pygame.transform.scale uses nearest-neighbour, so pixels stay crisp.
        window.fill((0, 0, 0))
        scaled = pygame.transform.scale(game_surface, (scaled_width, scaled_height))
        window.blit(scaled, (offset_x, offset_y))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
