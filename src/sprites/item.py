# src/sprites/item.py

import pygame as pg

class Item(pg.sprite.Sprite):
    def __init__(self, item_type, pos, image):
        super().__init__()
        self.item_type = item_type
        self.image = image
        self.rect = self.image.get_rect()
        self.pos = pos
        self.rect.center = self.pos