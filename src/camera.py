from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Camera:
    def __init__(self, world_width, world_height):
        # Store the overall world bounds
        self.world_width = world_width
        self.world_height = world_height
        
        # Start with the default screen dimensions
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT

        # (x, y) is the world position of the top-left corner of the screen
        self.x = 0
        self.y = 0
        
        # Calculate initial movement constraints
        self.recalculate_bounds()

    def resize(self, new_width, new_height):
        """Call this function from main.py when a pygame.VIDEORESIZE event occurs."""
        self.width = new_width
        self.height = new_height
        self.recalculate_bounds()

    def recalculate_bounds(self):
        """Updates the maximum bounds so the camera never scrolls into empty space."""
        # Ensure max bounds never drop below 0 if the window becomes larger than the world
        self.max_x = max(0, self.world_width - self.width)
        self.max_y = max(0, self.world_height - self.height)

    def update(self, target):
        # Centre on the target using our current screen width and height
        x = target.centerx - self.width // 2
        y = target.centery - self.height // 2
        
        # Clamp the position within the bounds of the world
        self.x = int(max(0, min(x, self.max_x)))
        self.y = int(max(0, min(y, self.max_y)))
