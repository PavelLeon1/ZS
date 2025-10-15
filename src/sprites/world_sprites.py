# src/sprites/world_sprites.py

import pygame as pg
from src.core.settings import *

# --- Классы для статических объектов мира ---

class Tile(pg.sprite.Sprite):
    def __init__(self, image, x, y):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

class Wall(pg.sprite.Sprite):
    def __init__(self, image, x, y):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

class CraftingStation(pg.sprite.Sprite):
    def __init__(self, image, x, y):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.type = 'workbench' 

class ResourceNode(pg.sprite.Sprite):
    def __init__(self, obj_type, image, x, y):
        super().__init__()
        self.obj_type = obj_type
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        
        # Загружаем "прочность" из настроек
        self.health = RESOURCE_NODES[self.obj_type]['health']
    
    def take_damage(self, amount):
        self.health -= amount
        print(f"{self.obj_type} health: {self.health}")
        if self.health <= 0:
            self.kill() # Объект уничтожен
            return True # Возвращаем True, чтобы игрок мог получить ресурсы
        return False


class Tree(ResourceNode):
    def __init__(self, image, x, y):
        super().__init__('tree', image, x, y)


class Bush(ResourceNode):
    def __init__(self, image, x, y):
        super().__init__('bush', image, x, y)