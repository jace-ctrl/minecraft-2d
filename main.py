import pygame

from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, SKY_COLOR, TILE_SIZE
from src.world import World
from src.player import Player
from src.camera import Camera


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
                mouse_x, mouse_y = event.pos
                world_x = mouse_x + camera.x
                world_y = mouse_y + camera.y
                col = world_x // TILE_SIZE
                row = world_y // TILE_SIZE
                print(col, row)

        # 2. Update game state
        player.update(world)
        camera.update(player.rect)

        # 3. Draw
        screen.fill(SKY_COLOR)
        world.draw(screen, camera)
        player.draw(screen, camera)
        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
