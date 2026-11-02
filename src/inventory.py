from settings import AIR, GRASS
from src.slot import Slot
class Inventory:
    def __init__(self):
        self.inventory = [
                    {Slot(0), Slot(1), Slot(2), Slot(3), Slot(4), Slot(5), Slot(6), Slot(7), Slot(8)},
                    {Slot(0), Slot(1), Slot(2), Slot(3), Slot(4), Slot(5), Slot(6), Slot(7), Slot(8)},
                    {Slot(0), Slot(1), Slot(2), Slot(3), Slot(4), Slot(5), Slot(6), Slot(7), Slot(8)},
                ]
        self.hide == True