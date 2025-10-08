# src/core/game.py

import pygame as pg
import sys
from src.core.settings import *
from src.entities.player import Player
from src.core.camera import Camera # <-- Импортируем камеру

# --- Вспомогательные классы для объектов на карте ---
class Tile(pg.sprite.Sprite):
    def __init__(self, game, x, y, image):
        self.groups = game.tiles
        super().__init__(self.groups)
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

class Wall(pg.sprite.Sprite):
    def __init__(self, game, x, y, image):
        self.groups = game.all_sprites, game.walls
        super().__init__(self.groups)
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

# --- Основной класс игры ---
class Game:
    def __init__(self):
        pg.init()
        # --- ИЗМЕНЕНИЕ: Настройка полноэкранного режима ---
        display_flags = pg.FULLSCREEN if FULLSCREEN else 0
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), display_flags)
        
        pg.display.set_caption(TITLE)
        self.clock = pg.time.Clock()
        self.dt = 0
        self.load_data()

    def load_data(self):
        self.grass_img = pg.image.load('assets/graphics/tiles/tile_grass.png').convert_alpha()
        self.asphalt_img = pg.image.load('assets/graphics/tiles/tile_asphalt.png').convert_alpha()
        self.bench_img = pg.image.load('assets/graphics/objects/obj_bench.png').convert_alpha()
        
        self.grass_img = pg.transform.scale(self.grass_img, (TILE_SIZE, TILE_SIZE))
        self.asphalt_img = pg.transform.scale(self.asphalt_img, (TILE_SIZE, TILE_SIZE))
        self.bench_img = pg.transform.scale(self.bench_img, (TILE_SIZE * 2, TILE_SIZE)) 

        # --- ИЗМЕНЕНИЕ: Карта теперь загружается из settings.py ---
        self.map_data = MAP_DATA
        # --- ИЗМЕНЕНИЕ: Вычисляем размеры мира в пикселях ---
        self.map_width = len(self.map_data[0]) * TILE_SIZE
        self.map_height = len(self.map_data) * TILE_SIZE


    def new(self):
        self.all_sprites = pg.sprite.Group()
        self.walls = pg.sprite.Group()
        self.tiles = pg.sprite.Group()

        for row, tiles_row in enumerate(self.map_data):
            for col, tile_char in enumerate(tiles_row):
                # Сначала рисуем пол
                Tile(self, col * TILE_SIZE, row * TILE_SIZE, self.grass_img)
                if tile_char == '1':
                    Tile(self, col * TILE_SIZE, row * TILE_SIZE, self.asphalt_img)
                
                # Затем ставим объекты-стены
                if tile_char == '#':
                    # Для невидимой стены можно создать пустой спрайт или использовать тайл
                    Wall(self, col * TILE_SIZE, row * TILE_SIZE, self.grass_img)
                if tile_char == 'B':
                    # --- ИЗМЕНЕНИЕ: Теперь каждая 'B' это видимая лавочка-стена ---
                    Wall(self, col * TILE_SIZE, row * TILE_SIZE, self.bench_img)
                if tile_char == 'P':
                    self.player = Player(self, col * TILE_SIZE + TILE_SIZE/2, row * TILE_SIZE + TILE_SIZE/2)

        # --- ИЗМЕНЕНИЕ: Создаем экземпляр камеры ---
        self.camera = Camera(self.map_width, self.map_height)


    def run(self):
        self.playing = True
        while self.playing:
            self.dt = self.clock.tick(FPS) / 1000.0
            self.events()
            self.update()
            self.draw()

    def quit(self):
        pg.quit()
        sys.exit()

    def update(self):
        self.all_sprites.update()
        # --- ИЗМЕНЕНИЕ: Обновляем камеру, чтобы она следила за игроком ---
        self.camera.update(self.player)

    def draw(self):
        self.screen.fill(BLACK)
        
        # --- ИЗМЕНЕНИЕ: Рисуем все объекты со смещением камеры ---
        for sprite in self.tiles:
            self.screen.blit(sprite.image, self.camera.apply(sprite))
        for sprite in self.all_sprites:
            self.screen.blit(sprite.image, self.camera.apply(sprite))

        pg.display.flip()

    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.quit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.quit()