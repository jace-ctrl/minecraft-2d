from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Camera:
    def __init__(self, world_width, world_height):
        # (x, y) is the world position of the top-left corner of the screen
        self.x = 0
        self.y = 0
        self.max_x = world_width - SCREEN_WIDTH
        self.max_y = world_height - SCREEN_HEIGHT

    def update(self, target):
        # Centre on the target, but never show past the edges of the world
        x = target.centerx - SCREEN_WIDTH // 2
        y = target.centery - SCREEN_HEIGHT // 2
        self.x = int(max(0, min(x, self.max_x)))
        self.y = int(max(0, min(y, self.max_y)))
