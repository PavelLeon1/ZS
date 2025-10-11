# src/entities/item.py

import pygame as pg
from src.core.settings import *

class Item(pg.sprite.Sprite):
    def __init__(self, game, pos, item_type):
        super().__init__()
        self.game = game
        self.groups = game.all_sprites, game.items # Добавляем в общую группу и группу предметов
        pg.sprite.Sprite.__init__(self, self.groups)

        self.item_type = item_type
        self.image = game.item_images[self.item_type]
        self.rect = self.image.get_rect()
        self.pos = pos
        self.rect.center = self.pos