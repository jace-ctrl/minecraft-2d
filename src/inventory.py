import pygame
from settings import  (
    AIR, TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT, MAX_STACK, RECIPES, trim, 
    SMELTING, FUEL, SMELT_FRAMES, BLOCK_NAMES, ARMOR_SLOTS, ARMOR_TYPE 
)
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
# Furnace: 46 = input, 47 = fuel, 48 = output (take-only)
FURNACE_IN, FURNACE_FUEL, FURNACE_OUT = 46, 47, 48

ARMOR = 49
ARMOR_INDEXES = range(ARMOR, ARMOR + 4)
# armor boxes in inventory.png: 6x6 insides at x=5, starting y=5, 7px apart
ARMOR_X, ARMOR_Y, ARMOR_PITCH, ARMOR_INNER = 5, 5, 7, 6
# trash: drop the held item here to delete it. Drawn by code (not in the textures),
# in the empty bottom-right corner that all three windows share.
TRASH = pygame.Rect(85, 37, 9, 9)


# Where the flame and arrow icons sit in furnace.png (unscaled pixels)
FLAME = pygame.Rect(32, 18, 11, 10)
ARROW = pygame.Rect(48, 18, 11, 8)


def lit_copy(image, area):
    # the icon's grey pixels turned orange, everything else see-through
    icon = image.subsurface(area.x * SCALE, area.y * SCALE, area.w * SCALE, area.h * SCALE).copy()
    for x in range(icon.get_width()):
        for y in range(icon.get_height()):
            r, g, b, a = icon.get_at((x, y))
            icon.set_at((x, y), (255, 140, 0, 255) if r < 200 else (0, 0, 0, 0))
    return icon


def new_furnace():
    return {"slots": [AIR] * 3, "counts": [0] * 3, "burn": 0, "burn_max": 1, "progress": 0}


def tick_furnace(f):
    # runs every frame for every furnace, even when its window is closed
    slots, counts = f["slots"], f["counts"]

    def use_one(i):
        counts[i] -= 1
        if counts[i] == 0:
            slots[i] = AIR

    result = SMELTING.get(slots[0])
    room = result and (slots[2] == AIR or (slots[2] == result and counts[2] < MAX_STACK))
    if f["burn"] == 0 and room and slots[1] in FUEL:
        f["burn"] = f["burn_max"] = FUEL[slots[1]] * SMELT_FRAMES
        use_one(1)
    if f["burn"] > 0:
        f["burn"] -= 1
    if f["burn"] > 0 and room:
        f["progress"] += 1
        if f["progress"] >= SMELT_FRAMES:
            f["progress"] = 0
            use_one(0)
            slots[2] = result
            counts[2] += 1
    else:
        f["progress"] = 0


class Inventory:
    def __init__(self, textures, hotbar):
        self.textures = textures
        self.hotbar = hotbar            # hotbar.slots is slots 0-8
        self.main = [AIR] * 27         # slots 9-35
        self.main_counts = [0] * 27
        self.craft = [AIR] * 10         # slots 36-45
        self.craft_counts = [0] * 10
        self.held = AIR                 # block on the cursor
        self.held_count = 0             # how many of the held block
        self.open = False
        self.table = False              # True when opened from a crafting table (3x3)
        self.furnace = None             # the open furnace's dict, or None
        self.armor = [AIR] * 4
        self.armor_counts = [0] * 4

        image = pygame.image.load("public/textures/ui/inventory.png").convert_alpha()
        w, h = image.get_size()
        self.image = pygame.transform.scale(image, (w * SCALE, h * SCALE))
        # same size as inventory.png, with a 3x3 grid in place of the 2x2
        image = pygame.image.load("public/textures/ui/crafting_table.png").convert_alpha()
        self.table_image = pygame.transform.scale(image, (w * SCALE, h * SCALE))
        # same size again, with input/fuel/output slots in place of the crafting grid
        image = pygame.image.load("public/textures/ui/furnace.png").convert_alpha()
        self.furnace_image = pygame.transform.scale(image, (w * SCALE, h * SCALE))
        # Orange copies of the flame and arrow icons, revealed as the furnace burns/cooks
        self.flame_lit = lit_copy(self.furnace_image, FLAME)
        self.arrow_lit = lit_copy(self.furnace_image, ARROW)
        self.x = (SCREEN_WIDTH - self.image.get_width()) // 2
        self.y = (SCREEN_HEIGHT - self.image.get_height()) // 2

    def slots(self):
        # every slot you can see and click right now
        if self.furnace:
            return [*range(36), FURNACE_IN, FURNACE_FUEL, FURNACE_OUT]
        grid = range(GRID, RESULT) if self.table else SMALL_GRID
        extra = [] if self.table else list(ARMOR_INDEXES)
        return [*range(36), *grid, RESULT, *extra]

    def slot_rect(self, index):
        if index in ARMOR_INDEXES:
            row = index - ARMOR
            size = ARMOR_INNER * SCALE
            return pygame.Rect(self.x + ARMOR_X * SCALE, self.y + (ARMOR_Y + row * ARMOR_PITCH) * SCALE, size, size)
        if self.furnace and index >= FURNACE_IN:
            x, y = {FURNACE_IN: (32, 8), FURNACE_FUEL: (32, 31), FURNACE_OUT: (61, 18)}[index]
            return pygame.Rect(self.x + x * SCALE, self.y + y * SCALE, INNER, INNER)
        if self.table and index == RESULT:
            return pygame.Rect(self.x + 69 * SCALE, self.y + 18 * SCALE, INNER, INNER)
        if self.table and index >= GRID:
            row, col = divmod(index - GRID, 3)
            return pygame.Rect(self.x + (25 + col * 10) * SCALE, self.y + (8 + row * 10) * SCALE, INNER, INNER)
        if index == RESULT:
            return pygame.Rect(self.x + 80 * SCALE, self.y + 15 * SCALE, INNER, INNER)
        if index >= GRID:
            row, col = divmod(index - GRID, 3)
            return pygame.Rect(self.x + (46 + col * 10) * SCALE, self.y + (10 + row * 10) * SCALE, INNER, INNER)
        if index < 9:
            return pygame.Rect(self.x + MAIN_X + index * PITCH, self.y + HOTBAR_Y, INNER, INNER)
        row, col = divmod(index - 9, 9)
        return pygame.Rect(self.x + MAIN_X + col * PITCH, self.y + MAIN_Y + row * PITCH, INNER, INNER)

    def trash_rect(self):
        return pygame.Rect(self.x + TRASH.x * SCALE, self.y + TRASH.y * SCALE, TRASH.w * SCALE, TRASH.h * SCALE)

    def get(self, index):
        if index in ARMOR_INDEXES:
            return self.armor[index - ARMOR]
        if index >= FURNACE_IN:
            return self.furnace["slots"][index - FURNACE_IN]
        if index >= GRID:
            return self.craft[index - GRID]
        return self.hotbar.slots[index] if index < 9 else self.main[index - 9]

    def get_count(self, index):
        if index in ARMOR_INDEXES:
            return self.armor_counts[index - ARMOR]
        if index >= FURNACE_IN:
            return self.furnace["counts"][index - FURNACE_IN]
        if index >= GRID:
            return self.craft_counts[index - GRID]
        return self.hotbar.counts[index] if index < 9 else self.main_counts[index - 9]

    def set_count(self, index, count):
        if index in ARMOR_INDEXES:
            self.armor_counts[index - ARMOR] = count
            return
        if index >= FURNACE_IN:
            self.furnace["counts"][index - FURNACE_IN] = count
            return
        if index >= GRID:
            self.craft_counts[index - GRID] = count
        elif index < 9:
            self.hotbar.counts[index] = count
        else:
            self.main_counts[index - 9] = count

    def set(self, index, block):
        if index in ARMOR_INDEXES:
            self.armor[index - ARMOR] = block
            return
        if index >= FURNACE_IN:
            self.furnace["slots"][index - FURNACE_IN] = block
            return
        if index >= GRID:
            self.craft[index - GRID] = block
        elif index < 9:
            self.hotbar.slots[index] = block
        else:
            self.main[index - 9] = block

    def click(self, pos, button=1):
        shift = pygame.key.get_mods() & pygame.KMOD_SHIFT
        if self.trash_rect().collidepoint(pos):
            self.held, self.held_count = AIR, 0
            return
        for i in self.slots():
            if self.slot_rect(i).collidepoint(pos):
                if i in ARMOR_INDEXES and self.held != AIR:
                    if ARMOR_TYPE.get(self.held) != ARMOR_SLOTS[i - ARMOR]:
                        return          # wrong item for this slot, only armor that corresponds to its respective slot
                if i == RESULT:             # the result slot is take-only
                    self.craft_all() if shift else self.take_result()
                elif shift and button == 1:
                    self.quick_move(i)
                elif i == FURNACE_OUT:
                    self.take_furnace()     # so is the furnace output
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
        self.use_ingredients()

    def use_ingredients(self):
        # crafting uses up one of each ingredient
        for i in range(GRID, RESULT):
            if self.get(i) != AIR:
                self.set_count(i, self.get_count(i) - 1)
                if self.get_count(i) == 0:
                    self.set(i, AIR)

    def room_for(self, block):
        return sum(MAX_STACK - self.get_count(i) for i in range(36) if self.get(i) in (block, AIR))

    def move_into(self, block, count, targets):
        # top up matching stacks first, then fill empty slots; returns what didn't fit
        for want_empty in (False, True):
            for i in targets:
                if count and (self.get(i) == AIR) == want_empty and self.get(i) in (block, AIR):
                    moved = min(count, MAX_STACK - self.get_count(i))
                    self.set(i, block)
                    self.set_count(i, self.get_count(i) + moved)
                    count -= moved
        return count

    def quick_move(self, i):
        block, count = self.get(i), self.get_count(i)
        if block == AIR:
            return
        if i >= 36:                                   # crafting grid / furnace -> inventory
            targets = range(36)
        elif self.furnace and block in SMELTING:
            targets = [FURNACE_IN]
        elif self.furnace and block in FUEL:
            targets = [FURNACE_FUEL]
        elif i < 9:                                   # hotbar -> backpack
            targets = range(9, 36)
        else:                                         # backpack -> hotbar
            targets = range(9)
        left = self.move_into(block, count, targets)
        self.set_count(i, left)
        if left == 0:
            self.set(i, AIR)

    def craft_all(self):
        # shift-click the result: craft until ingredients or space run out
        block, count = self.craft[9], self.craft_counts[9]
        while block != AIR and self.craft[9] == block and self.room_for(block) >= count:
            self.move_into(block, count, range(36))
            self.use_ingredients()
            self.update_result()

    def swap_with_hotbar(self, pos, n):
        # hover a slot and press 1-9: swap it with that hotbar slot
        for i in self.slots():
            if self.slot_rect(i).collidepoint(pos) and i not in (RESULT, FURNACE_OUT) and i not in ARMOR_INDEXES:
                block, count = self.get(i), self.get_count(i)
                self.set(i, self.get(n))
                self.set_count(i, self.get_count(n))
                self.set(n, block)
                self.set_count(n, count)
                self.update_result()
                return

    def take_furnace(self):
        block, count = self.get(FURNACE_OUT), self.get_count(FURNACE_OUT)
        if block == AIR or self.held not in (AIR, block):
            return
        moved = min(count, MAX_STACK - self.held_count)
        self.held, self.held_count = block, self.held_count + moved
        self.set_count(FURNACE_OUT, count - moved)
        if count == moved:
            self.set(FURNACE_OUT, AIR)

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

    def toggle(self, table=False, furnace=None):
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
            # the furnace keeps its items when closed, so it keeps smelting
            self.table, self.furnace = table, furnace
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
        if self.furnace:
            screen.blit(self.furnace_image, (self.x, self.y))
            # flame fills from the bottom (fuel left), arrow from the left (cooking progress)
            f = self.furnace
            fw, fh = self.flame_lit.get_size()
            flame_h = int(fh * f["burn"] / f["burn_max"])
            screen.blit(self.flame_lit, (self.x + FLAME.x * SCALE, self.y + FLAME.y * SCALE + fh - flame_h),
                        (0, fh - flame_h, fw, flame_h))
            aw, ah = self.arrow_lit.get_size()
            screen.blit(self.arrow_lit, (self.x + ARROW.x * SCALE, self.y + ARROW.y * SCALE),
                        (0, 0, int(aw * f["progress"] / SMELT_FRAMES), ah))
        else:
            screen.blit(self.table_image if self.table else self.image, (self.x, self.y))
        trash = self.trash_rect()
        pygame.draw.rect(screen, (180, 180, 180), trash)
        pygame.draw.rect(screen, (70, 70, 70), trash.inflate(2 * SCALE, 2 * SCALE), SCALE)   # same 1px border as the other slots
        pad = 2 * SCALE
        pygame.draw.line(screen, (200, 40, 40), (trash.left + pad, trash.top + pad), (trash.right - pad, trash.bottom - pad), SCALE)
        pygame.draw.line(screen, (200, 40, 40), (trash.right - pad, trash.top + pad), (trash.left + pad, trash.bottom - pad), SCALE)
        for i in self.slots():
            self.draw_icon(screen, self.get(i), self.slot_rect(i).center, self.get_count(i))
        hovered = next((i for i in self.slots() if self.slot_rect(i).collidepoint(mouse_pos)), None)
        if self.held == AIR and hovered is not None and self.get(hovered) != AIR:
            name = BLOCK_NAMES.get(self.get(hovered), "?")
            text = self.hotbar.font.render(name, True, (255, 255, 255))
            box = text.get_rect(bottomleft=(mouse_pos[0] + 12, mouse_pos[1] - 4)).inflate(8, 6)
            pygame.draw.rect(screen, (30, 10, 40), box)
            screen.blit(text, text.get_rect(center=box.center))
        self.draw_icon(screen, self.held, mouse_pos, self.held_count)

    def draw_icon(self, screen, block, center, count):
        if block != AIR:
            icon = pygame.transform.scale(self.textures[block], (TILE_SIZE, TILE_SIZE))
            icon_rect = icon.get_rect(center=center)
            screen.blit(icon, icon_rect)
            if count > 1:
                text = self.hotbar.font.render(str(count), True, (255, 255, 255))
                screen.blit(text, text.get_rect(bottomright=icon_rect.bottomright))
