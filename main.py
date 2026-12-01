import math
import os
import sys

# Run from this file's folder so relative asset paths ("public/...") and
# imports (settings, src) work no matter where the game is launched from.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())

import pygame
import random
from time import sleep

from settings import (
    MOB_CAP, SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, SKY_COLOR, UNBREAKABLE,
    OUTLINE_COLOR, BAD_OUTLINE_COLOR, TILE_SIZE, AIR, REACH, SPAWN_CHANCE, WATER, 
    SAND, STONE, MOB_BIOMES, REPLACEABLE, BREAK_TIMES, DEFAULT_BREAK_TIME, TOOL_LEVELS, 
    BLOCK_LEVELS, GOAL, COMPASS, BLOCK_HARDNESS, DEFAULT_HARDNESS, PICKAXE_BLOCKS, PICKAXE_SPEED,
    CRAFTING_TABLE, BLOCK_NAMES, ITEM_TEXTURES,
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


def can_break(world, player, hotbar, col, row):
    block = world.block_at(col, row)
    tool_level = TOOL_LEVELS.get(hotbar.selected_block(), 0)
    if block == GOAL:
        return (in_world(world, col, row)
                and in_reach(player, col, row)
                and tool_level >= 4)
    # Any other block can be broken, even with your fist. The tool
    # only changes how long it takes (see break_frames).
    return (in_world(world, col, row)
            and in_reach(player, col, row)
            and block != AIR
            and block not in UNBREAKABLE)

def break_frames(block, item):
    # How many frames you have to hold the mouse to break this block.
    # Start from the bare-hand time, then speed it up if you're holding
    # a pickaxe that is strong enough for this block.
    seconds = BLOCK_HARDNESS.get(block, DEFAULT_HARDNESS)
    strong_enough = TOOL_LEVELS.get(item, 0) >= BLOCK_LEVELS.get(block, 0)
    if block in PICKAXE_BLOCKS and item in PICKAXE_SPEED and strong_enough:
        seconds /= PICKAXE_SPEED[item]
    return max(1, int(seconds * FPS))


def can_place(world, player, col, row):
    tile = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    has_neighbour = (world.is_solid(col + 1, row) or world.is_solid(col - 1, row)
                     or world.is_solid(col, row + 1) or world.is_solid(col, row - 1))
    return (in_world(world, col, row)
            and has_neighbour
            and in_reach(player, col, row)
            and world.block_at(col, row) == AIR or world.block_at(col, row) in REPLACEABLE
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
    
    mining_tile = None    # NEW: (col, row) being mined, or None
    mining_time = 0       # NEW: frames the mouse has been held on it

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
                    inventory.toggle()

            elif event.type == pygame.MOUSEWHEEL:
                # scroll down = next slot, wraps around
                hotbar.select((hotbar.selected - event.y) % 9)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if inventory.open:
                    inventory.click(game_mouse_pos(scale, offset_x, offset_y), event.button)
                    continue
                
                mouse_pos = game_mouse_pos(scale, offset_x, offset_y)
                col, row = hovered_tile(camera, mouse_pos)
                tile_center_x = col * TILE_SIZE + TILE_SIZE // 2
                if event.button == 1:
                    # Left click only starts the swing. The actual breaking
                    # happens in the hold-to-mine code below the event loop.
                    if can_break(world, player, hotbar, col, row):
                        player.swing("mine", tile_center_x)
                    else:
                        player.swing("attack", tile_center_x)
                elif (event.button == 3 and world.block_at(col, row) == CRAFTING_TABLE
                        and in_reach(player, col, row)):
                    inventory.toggle(table=True)
                elif event.button == 3 and can_place(world, player, col, row):
                    block = hotbar.selected_block()
                    if block != AIR:
                        world.set_block(col, row, block)
                        hotbar.counts[hotbar.selected] -= 1
                        if hotbar.counts[hotbar.selected] == 0:
                            hotbar.slots[hotbar.selected] = AIR

        mouse_pos = game_mouse_pos(scale, offset_x, offset_y)
        col, row = hovered_tile(camera, mouse_pos)
        holding = pygame.mouse.get_pressed()[0] and not inventory.open

        if holding and can_break(world, player, hotbar, col, row):
            # Moved to a different tile? Start over.
            if mining_tile != (col, row):
                mining_tile = (col, row)
                mining_time = 0
            mining_time += 1

            # Keep the arm swinging for as long as we're mining
            if not player.swinging:
                player.swing("mine", col * TILE_SIZE + TILE_SIZE // 2)

            block = world.block_at(col, row)
            frames_needed = break_frames(block, hotbar.selected_block())
            if mining_time >= frames_needed:
                tool_level = TOOL_LEVELS.get(hotbar.selected_block(), 0)
                if tool_level < BLOCK_LEVELS.get(block, 0):
                    # Tool too weak: the block breaks but drops nothing
                    world.set_block(col, row, AIR)
                elif inventory.add(block):
                    # Right tool: you get the block
                    # (if the inventory is full, the block stays where it is)
                    world.set_block(col, row, AIR)
                mining_tile = None
        else:
            mining_tile = None

        player.update(world, inventory.open)
        camera.update(player.rect)
        randy = random.randint(0,1000)
        if randy <= SPAWN_CHANCE and len(mobs) < MOB_CAP:
            dir = random.randint(0,1)
            randx = random.randint(10 ,20 )
            offset = randx if dir == 1 else -randx
            col = int(player.rect.centerx // TILE_SIZE) + offset
            col = max(0, min(len(world.heights) - 1, col))
            dark = False
            row = world.heights[col]
            for i in world.grid:
                if world.light_at(col * TILE_SIZE, i) == 0:
                    dark = True
                    row = i
                    break
            if dark == True:
                mob = Mob(col * TILE_SIZE, row, world, True)
                if mob.can_spawn(world):
                    #mobs.append(mob)
                    del mob
                else:
                    del mob
            else:
                mob = Mob(col * TILE_SIZE, world.heights[col] * TILE_SIZE, world, False)
                if mob.can_spawn(world):
                    #mobs.append(mob)
                    del mob
                else:
                    del mob
        #for i in mobs:
            #i.update(world, clock.tick(60)/1000)
        world.update_water()
        # 1. Draw the game at its normal size onto game_surface
        game_surface.fill(SKY_COLOR)
        world.draw(game_surface, camera)
        draw_world_border(game_surface, camera, world)
        player.draw(game_surface, camera)
        if hotbar.selected_block() == COMPASS:
            player.compass(world, game_surface, camera)
        for mob in mobs:
            mob.draw(game_surface, camera)
        if inventory.open:
            inventory.draw(game_surface, game_mouse_pos(scale, offset_x, offset_y))
        else:
            hotbar.draw(game_surface)
            player.draw_hud(game_surface, hotbar)

        mouse_pos = game_mouse_pos(scale, offset_x, offset_y)
        col, row = hovered_tile(camera, mouse_pos)
        if can_break(world, player, hotbar, col, row) or can_place(world, player, col, row):
            color = OUTLINE_COLOR
        else:
            color = BAD_OUTLINE_COLOR
        draw_tile_outline(game_surface, camera, col, row, color)

        if mining_tile:                                             # NEW (this whole block)
            m_col, m_row = mining_tile
            block = world.block_at(m_col, m_row)
            fraction = mining_time / break_frames(block, hotbar.selected_block())
            x = m_col * TILE_SIZE - camera.x
            y = m_row * TILE_SIZE - camera.y
            pygame.draw.rect(game_surface, (255, 255, 255),
                             (x, y + TILE_SIZE - 6, int(TILE_SIZE * fraction), 4))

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
