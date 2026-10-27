from settings import AIR, GRASS, TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT
import pygame

class Slot:
    def __init__(self, num):
        self.num = num
        self.empty == True
        self.itemId == -1

    def addItem(self, item):
        self.empty == False
        self.itemId == item
    def replaceItem(self, item):
        self.itemId == item
    def removoveItem(self):
        self.empty == True
        self.itemId == -1
    def draw(self):
        pygame.Rect(((SCREEN_WIDTH - 9) / 2 + self.num) * TILE_SIZE, 1 * TILE_SIZE, TILE_SIZE, TILE_SIZE)