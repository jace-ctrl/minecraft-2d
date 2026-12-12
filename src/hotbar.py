import pygame
from settings import AIR, DIAMOND_SWORD, PLACEABLE, TILE_SIZE, SCREEN_HEIGHT, SCREEN_WIDTH, DIAMOND_PICKAXE, COMPASS, SPEED_BERRY, SPEED_BERRY2, BLOCK_NAMES, DIAMOND_HELMET

# hotbar.png is 93x14. 9 slots, 10px apart; slot i's inside
# starts at x=2 + 10*i, y=2 and its 9 wide 10 tall.
SCALE = 5                       # scale texture up by 5
SLOT_PITCH = 10 * SCALE         # distance from oen slot to next
SLOT_INNER_W = 9 * SCALE
SLOT_INNER_H = 10 * SCALE
FIRST_SLOT_X = 2 * SCALE
FIRST_SLOT_Y = 2 * SCALE
ICON_SIZE = TILE_SIZE           # 32, smaller than 45x50 slot
BOTTOM_MARGIN = 10
TOP_MARGIN = 10

class Hotbar:
    def __init__(self, textures):
        self.textures = textures

        # 9 slots holding block ids. empty slots with air so there is always 9.
        self.slots = [AIR] * 8 + [DIAMOND_PICKAXE]
        self.counts = [0] * 8 + [1] * 1    # number of blocks in slot
        self.font = pygame.font.Font(None, 24)         # drawing numbers
        self.selected = 0
        self.name_timer = 0             # frames left to show the selected item's name

        image = pygame.image.load("public/textures/ui/hotbar.png").convert_alpha()
        w, h = image.get_size()
        self.image = pygame.transform.scale(image, (w * SCALE, h * SCALE))

        # center it at bottom of game surface
        self.x = (SCREEN_WIDTH - self.image.get_width()) // 2
        self.y = SCREEN_HEIGHT - self.image.get_height() - BOTTOM_MARGIN

    def update_vertical_position(self, depth_blocks, world_depth):
        if depth_blocks * 2 >= world_depth:
            self.y = TOP_MARGIN
        else:
            self.y = SCREEN_HEIGHT - self.image.get_height() - BOTTOM_MARGIN

    def select(self, index):
        if 0 <= index < 9:
            self.selected = index
            self.name_timer = 90

    def selected_block(self):
        return self.slots[self.selected]

    def slot_rect(self, index):
        # screen rect of the inside of slot 'index'
        return pygame.Rect(
            self.x + FIRST_SLOT_X + index * SLOT_PITCH,
            self.y + FIRST_SLOT_Y,
            SLOT_INNER_W, SLOT_INNER_H,
        )

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

        for i, block in enumerate(self.slots):
            if block == AIR:
                continue
            icon = pygame.transform.scale(self.textures[block], (ICON_SIZE, ICON_SIZE))
            icon_rect = icon.get_rect(center=self.slot_rect(i).center)
            screen.blit(icon, icon_rect)
            if self.counts[i] > 1:
                text = self.font.render(str(self.counts[i]), True, (255, 255, 255))
                screen.blit(text, text.get_rect(bottomright=icon_rect.bottomright))

        # highlight selected slot
        pygame.draw.rect(screen, (255, 255, 255), self.slot_rect(self.selected), 3)

        if self.name_timer:
            self.name_timer -= 1
            name = BLOCK_NAMES.get(self.selected_block())
            if name:
                text = self.font.render(name, True, (255, 255, 255))
                if self.y < SCREEN_HEIGHT // 2:
                    rect = text.get_rect(midtop=(SCREEN_WIDTH // 2, self.y + self.image.get_height() + 3))
                else:
                    rect = text.get_rect(midbottom=(SCREEN_WIDTH // 2, self.y - 30))
                screen.blit(text, rect)
