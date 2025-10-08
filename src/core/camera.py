import pygame as pg
from src.core.settings import *

class Camera:
    def __init__(self, width, height):
        self.camera = pg.Rect(0, 0, width, height)
        self.width = width
        self.height = height

    # Метод для смещения ректа объекта в соответствии с камерой
    def apply(self, entity):
        return entity.rect.move(self.camera.topleft)

    # Метод для обновления позиции камеры, чтобы она следила за целью (игроком)
    def update(self, target):
        x = -target.rect.centerx + int(WIDTH / 2)
        y = -target.rect.centery + int(HEIGHT / 2)

        # Ограничиваем скроллинг, чтобы камера не выходила за пределы карты
        x = min(0, x)  # Левый край
        y = min(0, y)  # Верхний край
        x = max(-(self.width - WIDTH), x)   # Правый край
        y = max(-(self.height - HEIGHT), y)  # Нижний край

        self.camera = pg.Rect(x, y, self.width, self.height)