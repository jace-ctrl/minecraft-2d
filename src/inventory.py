import pygame
from settings import AIR, TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT, MAX_STACK, RECIPES, trim

SCALE = 5
# inventory.png is 99x100. Slot insides are 9x9, 10px apart.
# Main grid starts at (5,50), hotbar row at (5,85).
MAIN_X, MAIN_Y, HOTBAR_Y = 5 * SCALE, 50 * SCALE, 85 * SCALE
PITCH = 10 * SCALE
INNER = 9 * SCALE
# Crafting: slots 36-44 are a 3x3 grid (row by row), slot 45 is the result.
# Without a crafting table only the top-left 2x2 of the grid is used.
GRID = 36
RESULT = 45
SMALL_GRID = [36, 37, 39, 40]


class Inventory:
    def __init__(self, textures, hotbar):
        self.textures = textures
        self.hotbar = hotbar            # hotbar.slots is slots 0-8
        self.main = [AIR] * 27          # slots 9-35
        self.main_counts = [0] * 27
        self.craft = [AIR] * 10         # slots 36-45
        self.craft_counts = [0] * 10
        self.held = AIR                 # block on the cursor
        self.held_count = 0             # how many of the held block
        self.open = False
        self.table = False              # True when opened from a crafting table (3x3)

        image = pygame.image.load("public/textures/ui/inventory.png").convert_alpha()
        w, h = image.get_size()
        self.image = pygame.transform.scale(image, (w * SCALE, h * SCALE))
        self.x = (SCREEN_WIDTH - self.image.get_width()) // 2
        self.y = (SCREEN_HEIGHT - self.image.get_height()) // 2
        # The 3x3 table grid is drawn in its own panel left of the inventory
        self.table_x = self.x - 5 * PITCH - 20
        self.table_y = self.y + 10 * SCALE

    def slots(self):
        # every slot you can see and click right now
        grid = range(GRID, RESULT) if self.table else SMALL_GRID
        return [*range(36), *grid, RESULT]

    def slot_rect(self, index):
        if self.table and index >= GRID:
            row, col = divmod(index - GRID, 3)
            if index == RESULT:
                row, col = 1, 4
            return pygame.Rect(self.table_x + col * PITCH, self.table_y + row * PITCH, INNER, INNER)
        if index == RESULT:
            return pygame.Rect(self.x + 80 * SCALE, self.y + 15 * SCALE, INNER, INNER)
        if index >= GRID:
            row, col = divmod(index - GRID, 3)
            return pygame.Rect(self.x + (46 + col * 10) * SCALE, self.y + (10 + row * 10) * SCALE, INNER, INNER)
        if index < 9:
            return pygame.Rect(self.x + MAIN_X + index * PITCH, self.y + HOTBAR_Y, INNER, INNER)
        row, col = divmod(index - 9, 9)
        return pygame.Rect(self.x + MAIN_X + col * PITCH, self.y + MAIN_Y + row * PITCH, INNER, INNER)

    def get(self, index):
        if index >= GRID:
            return self.craft[index - GRID]
        return self.hotbar.slots[index] if index < 9 else self.main[index - 9]

    def get_count(self, index):
        if index >= GRID:
            return self.craft_counts[index - GRID]
        return self.hotbar.counts[index] if index < 9 else self.main_counts[index - 9]

    def set_count(self, index, count):
        if index >= GRID:
            self.craft_counts[index - GRID] = count
        elif index < 9:
            self.hotbar.counts[index] = count
        else:
            self.main_counts[index - 9] = count

    def set(self, index, block):
        if index >= GRID:
            self.craft[index - GRID] = block
        elif index < 9:
            self.hotbar.slots[index] = block
        else:
            self.main[index - 9] = block

    def click(self, pos, button=1):
        for i in self.slots():
            if self.slot_rect(i).collidepoint(pos):
                if i == RESULT:
                    self.take_result()      # the result slot is take-only
                elif button == 1:
                    self.left_click(i)
                elif button == 3:
                    self.right_click(i)
                self.update_result()
                return

    def update_result(self):
        # show what the grid makes (nothing if no recipe matches)
        grid = [self.craft[0:3], self.craft[3:6], self.craft[6:9]]
        self.craft[9], self.craft_counts[9] = RECIPES.get(trim(grid), (AIR, 0))

    def take_result(self):
        block, count = self.craft[9], self.craft_counts[9]
        if block == AIR:
            return
        # cursor must be empty, or the same block with room left
        if self.held != AIR and (self.held != block or self.held_count + count > MAX_STACK):
            return
        self.held = block
        self.held_count += count
        # crafting uses up one of each ingredient
        for i in range(GRID, RESULT):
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

    def toggle(self, table=False):
        if self.open:
            # put whatever is on the cursor back so it isn't hidden
            while self.held_count and self.add(self.held):
                self.held_count -= 1
            if self.held_count == 0:
                self.held = AIR
            # same for anything left in the crafting grid
            for i in range(GRID, RESULT):
                while self.get_count(i) and self.add(self.get(i)):
                    self.set_count(i, self.get_count(i) - 1)
                if self.get_count(i) == 0:
                    self.set(i, AIR)
            self.update_result()
        else:
            self.table = table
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
        if self.table:
            # no art for the table yet, so draw a grey panel with slot squares
            panel = pygame.Rect(self.table_x - 10, self.table_y - 10, 5 * PITCH + 10, 3 * PITCH + 10)
            pygame.draw.rect(screen, (198, 198, 198), panel)
            for i in range(GRID, RESULT + 1):
                pygame.draw.rect(screen, (139, 139, 139), self.slot_rect(i))
        for i in self.slots():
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
