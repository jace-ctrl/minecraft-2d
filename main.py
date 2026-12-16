import math
import os
import sys

# Run from this file's folder so relative asset paths ("public/...") and
# imports (settings, src) work no matter where the game is launched from.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())

import pygame
import random

from settings import (
    MOB_CAP, SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, SKY_COLOR, UNBREAKABLE, SPEED_BERRY, PLATFORM,
    OUTLINE_COLOR, BAD_OUTLINE_COLOR, TILE_SIZE, AIR, REACH, SPAWN_CHANCE, WATER, SPEED_BERRY2,
    REPLACEABLE, TOOL_LEVELS, MOB_HEALTHS,
    BLOCK_LEVELS, GOAL, COMPASS, BLOCK_HARDNESS, DEFAULT_HARDNESS, PICKAXE_BLOCKS, PICKAXE_SPEED,
    AXE_BLOCKS, AXE_SPEED,
    CRAFTING_TABLE, ITEM_TEXTURES, SWORD_DAMAGE, FIST_DAMAGE, JUMP_BERRY, BOSS,
    MOB_DROPS, MOB_SPAWN_SCREENS, FOOD_VALUES, CAVE_DEPTH, FURNACE, BLOCK_DROPS, JUMP_BERRY2,
)
from src.inventory import Inventory, new_furnace, tick_furnace
from src.hotbar import Hotbar
from src.world import World
from src.player import Player
from src.camera import Camera
from src.mob import Mob, Boss
from src.music import Music
from src.cheats import give_god_gear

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
    elif block in AXE_BLOCKS and item in AXE_SPEED:
        seconds /= AXE_SPEED[item]
    return max(1, int(seconds * FPS))

def supports(world, col, row):
    # Something you can build off of: solid blocks, plus platforms
    return world.is_solid(col, row) or world.block_at(col, row) == PLATFORM


def can_place(world, player, col, row, mobs):
    tile = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    has_neighbour = (supports(world, col + 1, row) or supports(world, col - 1, row)
                     or supports(world, col, row + 1) or supports(world, col, row - 1))
    block = world.block_at(col, row)
    return (in_world(world, col, row)
            and has_neighbour
            and in_reach(player, col, row)
            and (block == AIR or block in REPLACEABLE)
            and not player.rect.colliderect(tile)
            and not any(mob.rect.colliderect(tile) for mob in mobs))

def draw_tile_outline(surface, camera, col, row, colour):
    x = col * TILE_SIZE - camera.x
    y = row * TILE_SIZE - camera.y
    rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
    pygame.draw.rect(surface, colour, rect, 2)

def aimed_mob(player, mobs, camera, mouse_pos):
    # Line from the player toward the mouse, REACH pixels long.
    # The closest mob that line passes through is the one you hit.
    px, py = player.rect.center
    dx = mouse_pos[0] + camera.x - px
    dy = mouse_pos[1] + camera.y - py
    length = math.hypot(dx, dy)
    if length == 0:
        return None
    end = (px + dx / length * REACH, py + dy / length * REACH)
    hit = [m for m in mobs if m.rect.clipline((px, py), end)]
    return min(hit, key=lambda m: math.hypot(m.rect.centerx - px, m.rect.centery - py),
               default=None)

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
    if world.block_at(spawn_x // TILE_SIZE, spawn_y // TILE_SIZE - 1) != WATER:
        player = Player(spawn_x, spawn_y)
    else:
        mins = []
        for i in range(-1,2,2):
            temp = spawn_x // TILE_SIZE
            row = world.surface_row(temp)
            while world.block_at(temp, row - 1) == WATER:
                temp = temp + i
                row = world.surface_row(temp)
            mins.append((temp, row))
        left, right = mins
        if abs(spawn_col - left[0]) > abs(spawn_col - right[0]):
            best_col, best_row = right
        else:
            best_col, best_row = left
        player = Player(best_col * TILE_SIZE + TILE_SIZE // 2, best_row * TILE_SIZE)
    player.armor = inventory.armor    # same list, so armor put on in the inventory protects the player
    mobs = []
    fireballs = []
    cracks = []
    boss = None
    boss_spawned = False
    furnaces = {}   # (col, row) -> furnace dict
    furnace_lit = pygame.transform.scale(
        pygame.image.load("public/textures/blocks/furnace/furnace_lit.png").convert_alpha(),
        (TILE_SIZE, TILE_SIZE))
    scale, scaled_width, scaled_height, offset_x, offset_y = fit_to_window(
        window_width, window_height)
    
    mining_tile = None    # NEW: (col, row) being mined, or None
    mining_time = 0       # NEW: frames the mouse has been held on it

    music = Music()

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
                # Number keys 1-9 pick a hotbar slot, or swap the hovered slot when the inventory is open
                if pygame.K_1 <= event.key <= pygame.K_9:
                    if inventory.open:
                        inventory.swap_with_hotbar(game_mouse_pos(scale, offset_x, offset_y), event.key - pygame.K_1)
                    else:
                        hotbar.select(event.key - pygame.K_1)
                if event.key == pygame.K_e or (event.key == pygame.K_ESCAPE and inventory.open):
                    inventory.toggle()
                if event.key == pygame.K_SLASH:
                    give_god_gear(inventory)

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
                    mob = aimed_mob(player, mobs, camera, mouse_pos)
                    if mob:
                        damage = SWORD_DAMAGE.get(hotbar.selected_block(), FIST_DAMAGE)
                        mob.hurt(damage, player.rect.centerx)
                        player.swing("attack", mob.rect.centerx)
                    elif can_break(world, player, hotbar, col, row):
                        player.swing("mine", tile_center_x)
                    else:
                        player.swing("attack", tile_center_x)
                elif (event.button == 3 and world.block_at(col, row) == CRAFTING_TABLE
                        and in_reach(player, col, row)):
                    inventory.toggle(table=True)
                elif (event.button == 3 and world.block_at(col, row) == FURNACE
                        and in_reach(player, col, row)):
                    inventory.toggle(furnace=furnaces.setdefault((col, row), new_furnace()))
                elif event.button == 3 and hotbar.selected_block() in (JUMP_BERRY, JUMP_BERRY2):
                    level = 1 if hotbar.selected_block() == JUMP_BERRY else 2
                    if player.eat_jump_berry(level):
                        hotbar.counts[hotbar.selected] -= 1
                        if hotbar.counts[hotbar.selected] == 0:
                            hotbar.slots[hotbar.selected] = AIR    
                elif event.button == 3 and hotbar.selected_block() in (SPEED_BERRY, SPEED_BERRY2):
                    level = 1 if hotbar.selected_block() == SPEED_BERRY else 2
                    if player.eat_speed_berry(level):
                        hotbar.counts[hotbar.selected] -= 1
                        if hotbar.counts[hotbar.selected] == 0:
                            hotbar.slots[hotbar.selected] = AIR              
                elif event.button == 3 and hotbar.selected_block() in FOOD_VALUES:
                    if player.eat(hotbar.selected_block()):
                        hotbar.counts[hotbar.selected] -= 1
                        if hotbar.counts[hotbar.selected] == 0:
                            hotbar.slots[hotbar.selected] = AIR
                elif event.button == 3 and can_place(world, player, col, row, mobs):
                    block = hotbar.selected_block()
                    if block != AIR and block not in ITEM_TEXTURES:   # items (porkchop, tools) aren't blocks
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
                elif inventory.add(BLOCK_DROPS.get(block, block)):
                    # Right tool: block goes into the inventory
                    world.set_block(col, row, AIR)
                if world.block_at(col, row) == AIR:
                    # a broken furnace gives back what was inside it
                    f = furnaces.pop((col, row), None)
                    if f:
                        for item, count in zip(f["slots"], f["counts"]):
                            for _ in range(count):
                                inventory.add(item)
                mining_tile = None
        else:
            mining_tile = None
                # Goal block broken -> spawn the boss once, standing on the room's floor
        
        if not boss_spawned and world.win():
            boss_x = world.goalx * TILE_SIZE + TILE_SIZE // 2
            boss_y = (world.goaly + 2) * TILE_SIZE
            boss = Boss(boss_x, boss_y, world)
            mobs.append(boss)
            boss_spawned = True

        player.update(world, inventory.open)
        col = max(0, min(world.cols - 1, int(player.rect.centerx // TILE_SIZE)))
        depth_blocks = player.rect.bottom // TILE_SIZE - world.heights[col]
        world_depth = world.rows - world.heights[col]
        underground = depth_blocks > CAVE_DEPTH
        hotbar.update_vertical_position(depth_blocks, world_depth)
        if boss and boss.health > 0:  # boss music: stage 1 above 2/3 health, stage 2 above 1/3, then stage 3
            music.update(f"boss_{3 - min(2, int(3 * boss.health / MOB_HEALTHS[BOSS]))}")
        else:
            music.update("cave" if underground else "surface")
        camera.update(player.rect)
        world.load_around(camera)
        screen_tiles = camera.width // TILE_SIZE
        near = screen_tiles // 2 + 2                  # just past the edge of the screen
        far = screen_tiles * MOB_SPAWN_SCREENS // 2   # 5 screens wide, centred on you
        if random.randint(0, 1000) <= SPAWN_CHANCE and len(mobs) < MOB_CAP:
            offset = random.randint(near, far) * random.choice([-1, 1])
            col = int(player.rect.centerx // TILE_SIZE) + offset
            col = max(0, min(world.cols - 1, col))
            x = col * TILE_SIZE + TILE_SIZE // 2          # middle of the tile, not its edge
            hostile = random.random() < 0.5
            if hostile:
                # evil mobs: a dark cave spot (air, with ground right under it)
                spots = [r for r in range(world.heights[col] + 1, world.rows - 1)
                         if world.block_at(col, r) == AIR
                         and world.is_solid(col, r + 1)
                         and world.light_at(col, r) == 0]
                y = (random.choice(spots) + 1) * TILE_SIZE if spots else None
            else:
                # chill mobs: standing on top of the surface
                y = world.heights[col] * TILE_SIZE
            if y is not None:
                mob = Mob(x, y, world, hostile)
                # skip it if it would start inside a block (that's what caused the glitching)
                if mob.can_spawn(world) and not world.solid_tiles_touching(mob.rect):
                    mobs.append(mob)
        for mob in mobs:
            mob.update(world, player)
            if mob.health <= 0 and mob.type in MOB_DROPS:
                # loot goes straight into the inventory (lost if it's full)
                item, low, high = MOB_DROPS[mob.type]
                for _ in range(random.randint(low, high)):
                    inventory.add(item)
            if boss:
            # pick up whatever the boss made this frame
                fireballs.extend(boss.new_fireballs)
                boss.new_fireballs.clear()
                mobs.extend(boss.new_minions)
                boss.new_minions.clear()
                cracks.extend(boss.new_cracks)
                boss.new_cracks.clear()
            fireballs = [f for f in fireballs if f.update(world, player)]
        # remove dead mobs and ones past the spawn range, so MOB_CAP doesn't fill up with far-off mobs
            mobs = [m for m in mobs
                if (m.health > 0 or (m is boss and not boss.done_dying())) and (m is boss or abs(m.rect.centerx - player.rect.centerx) < far * TILE_SIZE)]
        cracks = [c for c in cracks if c.update()]
        world.update_water()
        world.update_sand()
        for f in furnaces.values():
            tick_furnace(f)
        # 1. Draw the game at its normal size onto game_surface
        game_surface.fill(SKY_COLOR)
        world.draw(game_surface, camera)
        for (f_col, f_row), f in furnaces.items():
            if f["burn"] > 0:
                game_surface.blit(furnace_lit, (f_col * TILE_SIZE - camera.x, f_row * TILE_SIZE - camera.y))
        draw_world_border(game_surface, camera, world)
        player.draw(game_surface, camera)
        if hotbar.selected_block() == COMPASS:
            player.compass(world, game_surface, camera)
        for mob in mobs:
            mob.draw(game_surface, camera)
        for f in fireballs:
            f.draw(game_surface, camera)
        for c in cracks:
            c.draw(game_surface, camera, world)

        # outlines go BEFORE the hotbar/inventory so they never draw on top of them
        if not inventory.open:
            mouse_pos = game_mouse_pos(scale, offset_x, offset_y)
            mob = aimed_mob(player, mobs, camera, mouse_pos)
            if mob:
                # outline the mob you'd hit if you clicked now
                mob.draw_outline(game_surface, camera, OUTLINE_COLOR)
            else:
                col, row = hovered_tile(camera, mouse_pos)
                if can_break(world, player, hotbar, col, row) or can_place(world, player, col, row, mobs):
                    color = OUTLINE_COLOR
                else:
                    color = BAD_OUTLINE_COLOR
                draw_tile_outline(game_surface, camera, col, row, color)

        if mining_tile:
            m_col, m_row = mining_tile
            block = world.block_at(m_col, m_row)
            fraction = mining_time / break_frames(block, hotbar.selected_block())
            x = m_col * TILE_SIZE - camera.x
            y = m_row * TILE_SIZE - camera.y
            pygame.draw.rect(game_surface, (255, 255, 255),
                             (x, y + TILE_SIZE - 6, int(TILE_SIZE * fraction), 4))
            
        if boss and boss.health > 0:
            bar_w = 400
            fraction = boss.health / MOB_HEALTHS[BOSS]
            bar_x = (SCREEN_WIDTH - bar_w) // 2
            pygame.draw.rect(game_surface, (60, 0, 0), (bar_x, 20, bar_w, 16))
            pygame.draw.rect(game_surface, (220, 30, 30), (bar_x, 20, int(bar_w * fraction), 16))

        if inventory.open:
            inventory.draw(game_surface, game_mouse_pos(scale, offset_x, offset_y))
        else:
            hotbar.draw(game_surface)
            player.draw_hud(game_surface, hotbar)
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
