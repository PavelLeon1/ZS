import pygame as pg
import math

class Item(pg.sprite.Sprite):
    def __init__(self, item_type, pos, image):
        super().__init__()
        self.item_type = item_type
        self.image = image
        self.rect = self.image.get_rect()
        
        self.pos = pos
        self.rect.center = self.pos
        
        self.start_y = self.pos.y
        self.bob_speed = 0.005
        self.bob_height = 5
        self.spawn_time = pg.time.get_ticks()

    def update(self):
        # Легкое движение вверх-вниз по синусоиде
        now = pg.time.get_ticks()
        offset = math.sin((now - self.spawn_time) * self.bob_speed) * self.bob_height
        self.rect.centery = self.start_y + offset