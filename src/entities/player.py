import pygame as pg
from src.core.settings import *

class Player(pg.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.groups = self.game.all_sprites
        pg.sprite.Sprite.__init__(self, self.groups)

        # Загрузка спрайт-листа и настройка анимации
        # Для простоты, пока что используем один статичный спрайт
        # В будущем здесь будет логика нарезки спрайт-листа
        self.image = pg.image.load(f'assets/graphics/player/{PLAYER_IMG}').convert_alpha()
        # Предположим, что каждый кадр 64x64, и мы берем первый кадр
        self.image = pg.transform.scale(self.image.subsurface((0, 0, 64, 64)), (TILE_SIZE, TILE_SIZE))
        
        self.rect = self.image.get_rect()
        
        # Используем векторы для точной позиции и скорости
        self.pos = pg.math.Vector2(x, y)
        self.vel = pg.math.Vector2(0, 0)

    def get_keys(self):
        self.vel = pg.math.Vector2(0, 0)
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT] or keys[pg.K_a]:
            self.vel.x = -1
        if keys[pg.K_RIGHT] or keys[pg.K_d]:
            self.vel.x = 1
        if keys[pg.K_UP] or keys[pg.K_w]:
            self.vel.y = -1
        if keys[pg.K_DOWN] or keys[pg.K_s]:
            self.vel.y = 1
            
        # Нормализуем вектор, чтобы по диагонали скорость не была выше
        if self.vel.magnitude() > 0:
            self.vel = self.vel.normalize()

    def collide_with_walls(self, dir):
        if dir == 'x':
            hits = pg.sprite.spritecollide(self, self.game.walls, False)
            if hits:
                if self.vel.x > 0: # Двигаемся вправо
                    self.pos.x = hits[0].rect.left - self.rect.width / 2
                if self.vel.x < 0: # Двигаемся влево
                    self.pos.x = hits[0].rect.right + self.rect.width / 2
                self.vel.x = 0
                self.rect.centerx = self.pos.x
        if dir == 'y':
            hits = pg.sprite.spritecollide(self, self.game.walls, False)
            if hits:
                if self.vel.y > 0: # Двигаемся вниз
                    self.pos.y = hits[0].rect.top - self.rect.height / 2
                if self.vel.y < 0: # Двигаемся вверх
                    self.pos.y = hits[0].rect.bottom + self.rect.height / 2
                self.vel.y = 0
                self.rect.centery = self.pos.y

    def update(self):
        self.get_keys()
        # Движение с учетом времени (delta time) для независимости от FPS
        self.pos += self.vel * PLAYER_SPEED * self.game.dt
        
        self.rect.centerx = self.pos.x
        self.collide_with_walls('x')
        self.rect.centery = self.pos.y
        self.collide_with_walls('y')