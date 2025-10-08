# src/core/game.py

import pygame as pg
import sys
from src.core.settings import *
from src.entities.player import Player
from src.core.camera import Camera
import os # <-- Импортируем os для работы с путями

# --- Вспомогательные классы для объектов на карте ---
class Tile(pg.sprite.Sprite):
    def __init__(self, game, x, y, image):
        # ИЗМЕНЕНИЕ: Убрали группу из конструктора, будем добавлять вручную
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

class Wall(pg.sprite.Sprite):
    def __init__(self, game, x, y, image):
        # ИЗМЕНЕНИЕ: Убрали группу из конструктора
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

# --- Основной класс игры ---
class Game:
    def __init__(self):
        pg.init()
        display_flags = pg.FULLSCREEN if FULLSCREEN else 0
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), display_flags)
        pg.display.set_caption(TITLE)
        self.clock = pg.time.Clock()
        self.dt = 0
        self.load_data()

    def load_data(self):
        # Загрузка карты из файла
        self.map_data = []
        map_path = os.path.join('maps', 'level1.txt')
        with open(map_path, 'rt') as f:
            for line in f:
                self.map_data.append(line.strip())

        # Загрузка ассетов
        self.grass_img = pg.image.load('assets/graphics/tiles/tile_grass.png').convert_alpha()
        self.asphalt_img = pg.image.load('assets/graphics/tiles/tile_asphalt.png').convert_alpha()
        self.bench_img = pg.image.load('assets/graphics/objects/obj_bench.png').convert_alpha()
        self.mutant_plant_img = pg.image.load('assets/graphics/objects/obj_mutant_plant.png').convert_alpha()
        
        # Масштабирование
        self.grass_img = pg.transform.scale(self.grass_img, (TILE_SIZE, TILE_SIZE))
        self.asphalt_img = pg.transform.scale(self.asphalt_img, (TILE_SIZE, TILE_SIZE))
        self.bench_img = pg.transform.scale(self.bench_img, (TILE_SIZE * 2, TILE_SIZE))
        self.mutant_plant_img = pg.transform.scale(self.mutant_plant_img, (TILE_SIZE * 2, TILE_SIZE * 2))

        # Вычисляем размеры мира
        self.map_width = len(self.map_data[0]) * TILE_SIZE
        self.map_height = len(self.map_data) * TILE_SIZE

    def new(self):
        # --- ИЗМЕНЕНИЕ: Создаем группы-слои ---
        self.all_sprites = pg.sprite.Group() # Общая группа для обновления
        self.tiles = pg.sprite.Group()       # Слой пола
        self.walls = pg.sprite.Group()       # Группа для коллизий
        self.objects = pg.sprite.Group()     # Слой объектов
        self.player_group = pg.sprite.Group()# Слой игрока

        for row, tiles_row in enumerate(self.map_data):
            for col, tile_char in enumerate(tiles_row):
                x = col * TILE_SIZE
                y = row * TILE_SIZE
                
                # --- СЛОЙ 1: Пол (Всегда) ---
                tile = Tile(self, x, y, self.grass_img)
                self.tiles.add(tile)
                if tile_char == '1':
                    tile = Tile(self, x, y, self.asphalt_img)
                    self.tiles.add(tile)
                
                # --- СЛОЙ 2: Объекты и стены ---
                if tile_char == '#':
                    wall = Wall(self, x, y, self.grass_img) # Невидимая стена
                    self.walls.add(wall) # Только для коллизий, не рисуем
                elif tile_char == 'B':
                    bench = Wall(self, x, y, self.bench_img)
                    self.walls.add(bench)
                    self.objects.add(bench)
                elif tile_char == 'M':
                    plant = Wall(self, x, y, self.mutant_plant_img)
                    self.walls.add(plant)
                    self.objects.add(plant)
                elif tile_char == 'P':
                    # --- СЛОЙ 3: Игрок ---
                    self.player = Player(self, x + TILE_SIZE/2, y + TILE_SIZE/2)
                    self.player_group.add(self.player)
        
        # Добавляем все видимые спрайты в all_sprites для общего обновления
        self.all_sprites.add(self.objects, self.player_group)
                    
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
        self.camera.update(self.player)

    def draw(self):
        self.screen.fill(BLACK)
        
        # --- ИЗМЕНЕНИЕ: Рисуем все слои в правильном порядке ---
        # Слой 1: Пол
        for sprite in self.tiles:
            self.screen.blit(sprite.image, self.camera.apply(sprite))
        
        # Слой 2: Объекты
        for sprite in self.objects:
            self.screen.blit(sprite.image, self.camera.apply(sprite))
        
        # Слой 3: Игрок
        for sprite in self.player_group:
            self.screen.blit(sprite.image, self.camera.apply(sprite))

        pg.display.flip()

    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.quit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.quit()