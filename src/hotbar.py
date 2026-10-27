from settings import AIR, GRASS
import pygame

class Hotbar:
    def __init__(self):
        self.hotbar = {Slot(0), Slot(1), Slot(2), Slot(3), Slot(4), Slot(5), Slot(6), Slot(7), Slot(8)}
        self.selected = 0
    def switch(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_1]:
            self.selected = 1
            print(1)
        elif keys[pygame.K_2]:
            self.selected = 2
        elif keys[pygame.K_3]:
            self.selected = 3
        elif keys[pygame.K_4]:
            self.selected = 4
        elif keys[pygame.K_5]:
            self.selected = 5
        elif keys[pygame.K_6]:
            self.selected = 6
        elif keys[pygame.K_7]:
            self.selected = 7
        elif keys[pygame.K_8]:
            self.selected = 8
        elif keys[pygame.K_9]:
            self.selected = 9
        