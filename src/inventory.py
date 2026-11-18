import pygame
from settings import AIR, TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT, MAX_STACK, RECIPES

SCALE = 5
# inventory.png is 99x100. Slot insides are 9x9, 10px apart.
# Main grid starts at (5,50), hotbar row at (5,85).
MAIN_X, MAIN_Y, HOTBAR_Y = 5 * SCALE, 50 * SCALE, 85 * SCALE
PITCH = 10 * SCALE
INNER = 9 * SCALE
# Crafting: slots 36-39 are the 2x2 grid, slot 40 is the result (take only).
CRAFT_SLOTS = [(46, 10), (56, 10), (46, 20), (56, 20), (80, 15)]
RESULT = 40


def trim(rows):
    # cut empty rows off the top and bottom, then flip the grid sideways
    # and do it again, which cuts the empty columns and flips it back
    for _ in range(2):
        while rows and not any(rows[0]):
            rows = rows[1:]
        while rows and not any(rows[-1]):
            rows = rows[:-1]
        rows = list(zip(*rows))
    return tuple(rows)


class Inventory:
    def __init__(self, textures, hotbar):
        self.textures = textures
        self.hotbar = hotbar            # hotbar.slots is slots 0-8
        self.main = [AIR] * 27          # slots 9-35
        self.main_counts = [0] * 27
        self.held = AIR                 # block on the cursor
        self.main_counts = [0] * 27
        self.craft = [AIR] * 5          # slots 36-40
        self.craft_counts = [0] * 5
        self.held_count = 0
        self.open = False
        self.held = AIR                 # block on the cursor
        self.held_count = 0             # how many of the held block          <-- add (used in step 4)


        image = pygame.image.load("public/textures/ui/inventory.png").convert_alpha()
        w, h = image.get_size()
        self.image = pygame.transform.scale(image, (w * SCALE, h * SCALE))
        self.x = (SCREEN_WIDTH - self.image.get_width()) // 2
        self.y = (SCREEN_HEIGHT - self.image.get_height()) // 2

    def slot_rect(self, index):
        if index >= 36:
            x, y = CRAFT_SLOTS[index - 36]
            return pygame.Rect(self.x + x * SCALE, self.y + y * SCALE, INNER, INNER)
        if index < 9:
            return pygame.Rect(self.x + MAIN_X + index * PITCH, self.y + HOTBAR_Y, INNER, INNER)
        row, col = divmod(index - 9, 9)
        return pygame.Rect(self.x + MAIN_X + col * PITCH, self.y + MAIN_Y + row * PITCH, INNER, INNER)

    def get(self, index):
        if index >= 36:
            return self.craft[index - 36]
        return self.hotbar.slots[index] if index < 9 else self.main[index - 9]

    def get_count(self, index):
        if index >= 36:
            return self.craft_counts[index - 36]
        return self.hotbar.counts[index] if index < 9 else self.main_counts[index - 9]

    def set_count(self, index, count):
        if index >= 36:
            self.craft_counts[index - 36] = count
        elif index < 9:
            self.hotbar.counts[index] = count
        else:
            self.main_counts[index - 9] = count

    def set(self, index, block):
        if index >= 36:
            self.craft[index - 36] = block
        elif index < 9:
            self.hotbar.slots[index] = block
        else:
            self.main[index - 9] = block

    def click(self, pos, button=1):
        for i in range(36):
            if self.slot_rect(i).collidepoint(pos):
                self.held, block = self.get(i), self.held
                self.held_count, count = self.get_count(i), self.held_count
                self.set(i, block)
                self.set_count(i, count)
                return


    def update_result(self):
        # show what the grid makes (nothing if no recipe matches)
        grid = [self.craft[0:2], self.craft[2:4]]      # top row, bottom row
        self.craft[4], self.craft_counts[4] = RECIPES.get(trim(grid), (AIR, 0))

    def take_result(self):
        block, count = self.craft[4], self.craft_counts[4]
        if block == AIR:
            return
        # cursor must be empty, or the same block with room left
        if self.held != AIR and (self.held != block or self.held_count + count > MAX_STACK):
            return
        self.held = block
        self.held_count += count
        # crafting uses up one of each ingredient
        for i in range(36, 40):
            if self.get(i) != AIR:
                self.set_count(i, self.get_count(i) - 1)
                if self.get_count(i) == 0:
                    self.set(i, AIR)

    def left_click(self, i):
        block, count = self.get(i), self.get_count(i)
        if self.held != AIR and block == self.held:
            # same block: top the slot up, keep the leftovers on the cursor
            moved = min(self.held_count, MAX_STACK - count)
            self.set_count(i, count + moved)
            self.held_count -= moved
        else:
            # different block or empty: swap
            self.set(i, self.held)
            self.set_count(i, self.held_count)
            self.held, self.held_count = block, count
        if self.held_count == 0:
            self.held = AIR

    def right_click(self, i):
        block, count = self.get(i), self.get_count(i)
        if self.held == AIR:
            # empty cursor: pick up half (the bigger half)
            take = (count + 1) // 2
            self.held, self.held_count = block, take
            self.set_count(i, count - take)
            if count == take:
                self.set(i, AIR)
        elif block == AIR or (block == self.held and count < MAX_STACK):
            # full cursor: place one
            self.set(i, self.held)
            self.set_count(i, count + 1)
            self.held_count -= 1
            if self.held_count == 0:
                self.held = AIR

    def toggle(self):
        if self.open:
            # put whatever is on the cursor back so it isn't hidden
            while self.held_count and self.add(self.held):
                self.held_count -= 1
            if self.held_count == 0:
                self.held = AIR
            # same for anything left in the crafting grid
            for i in range(36, 40):
                while self.get_count(i) and self.add(self.get(i)):
                    self.set_count(i, self.get_count(i) - 1)
                if self.get_count(i) == 0:
                    self.set(i, AIR)
            self.update_result()
        self.open = not self.open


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
        for i in range(41):
            self.draw_icon(screen, self.get(i), self.slot_rect(i).center, self.get_count(i))
        self.draw_icon(screen, self.held, mouse_pos, self.held_count)

    def draw_icon(self, screen, block, center, count):
        if block != AIR:
            icon = pygame.transform.scale(self.textures[block], (TILE_SIZE, TILE_SIZE))
            icon_rect = icon.get_rect(center=center)
            screen.blit(icon, icon_rect)
            if count > 1:
                text = self.hotbar.font.render(str(count), True, (255, 255, 255))
                screen.blit(text, text.get_rect(bottomright=icon_rect.bottomright))
