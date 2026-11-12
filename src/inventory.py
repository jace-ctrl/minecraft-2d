import pygame
from settings import AIR, TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT, MAX_STACK

SCALE = 5
# inventory.png is 99x100. Slot insides are 9x9, 10px apart.
# Main grid starts at (5,50), hotbar row at (5,85).
MAIN_X, MAIN_Y, HOTBAR_Y = 5 * SCALE, 50 * SCALE, 85 * SCALE
PITCH = 10 * SCALE
INNER = 9 * SCALE


class Inventory:
    def __init__(self, textures, hotbar):
        self.textures = textures
        self.hotbar = hotbar            # hotbar.slots is slots 0-8
        self.main = [AIR] * 27          # slots 9-35
        self.held = AIR                 # block on the cursor
        self.open = False

        image = pygame.image.load("public/textures/ui/inventory.png").convert_alpha()
        w, h = image.get_size()
        self.image = pygame.transform.scale(image, (w * SCALE, h * SCALE))
        self.x = (SCREEN_WIDTH - self.image.get_width()) // 2
        self.y = (SCREEN_HEIGHT - self.image.get_height()) // 2

    def slot_rect(self, index):
        if index < 9:
            return pygame.Rect(self.x + MAIN_X + index * PITCH, self.y + HOTBAR_Y, INNER, INNER)
        row, col = divmod(index - 9, 9)
        return pygame.Rect(self.x + MAIN_X + col * PITCH, self.y + MAIN_Y + row * PITCH, INNER, INNER)

    def get(self, index):
        return self.hotbar.slots[index] if index < 9 else self.main[index - 9]

    def get_count(self, index):
        return self.hotbar.counts[index] if index < 9 else self.main_counts[index - 9]

    def set_count(self, index, count):
        if index < 9:
            self.hotbar.counts[index] = count
        else:
            self.main_counts[index - 9] = count

    def set(self, index, block):
        if index < 9:
            self.hotbar.slots[index] = block
        else:
            self.main[index - 9] = block

    def click(self, pos):
        for i in range(36):
            if self.slot_rect(i).collidepoint(pos):
                self.held, block = self.get(i), self.held
                self.set(i, block)
                return

    def add(self, block):
        # 1. Top up a stack of the same block that isn't full yet
        for i in range(36):
            if self.get(i) == block and self.get_count(i) < MAX_STACK:
                self.set_count(i, self.get_count(i) + 1)
                return True
        # 2. Otherwise start a new stack in the first empty slot
        for i in range(36):
            if self.get(i) == AIR:
                self.set(i, block)
                self.set_count(i, 1)
                return True
        return False    #inventory full

    def draw(self, screen, mouse_pos):
        screen.blit(self.image, (self.x, self.y))
        for i in range(36):
            self.draw_icon(screen, self.get(i), self.slot_rect(i).center)
        self.draw_icon(screen, self.held, mouse_pos)

    def draw_icon(self, screen, block, center):
        if block != AIR:
            icon = pygame.transform.scale(self.textures[block], (TILE_SIZE, TILE_SIZE))
            screen.blit(icon, icon.get_rect(center=center))