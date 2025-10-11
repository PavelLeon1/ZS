# src/core/game.py

import pygame as pg
import sys
from src.core.settings import *
from src.entities.player import Player
from src.entities.item import Item
from src.core.camera import Camera
from src.ui.inventory_ui import InventoryUI
import os 
import random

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
        self.spawnable_tiles = []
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
        
        # --- НОВОЕ: Загрузка изображений предметов ---
        self.item_images = {}
        for item_name, file_name in ITEM_IMAGES.items():
            path = os.path.join('assets', 'graphics', 'items', file_name)
            image = pg.image.load(path).convert_alpha()
            self.item_images[item_name] = pg.transform.scale(image, (TILE_SIZE // 2, TILE_SIZE // 2))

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
        self.items = pg.sprite.Group() # <-- Новая группа для предметов

        self.spawnable_tiles.clear()
        for row, tiles_row in enumerate(self.map_data):
            for col, tile_char in enumerate(tiles_row):
                x = col * TILE_SIZE
                y = row * TILE_SIZE
                
                 # --- ИЗМЕНЕНИЕ: Запоминаем свободные тайлы ('0' и '1') ---
                if tile_char in ['0', '1']:
                    self.spawnable_tiles.append((x, y))

                # --- СЛОЙ 1: Пол ---
                tile = Tile(self, x, y, self.grass_img)
                self.tiles.add(tile)
                if tile_char == '1':
                    tile = Tile(self, x, y, self.asphalt_img)
                    self.tiles.add(tile)
                
                # --- СЛОЙ 2: Объекты и стены ---
                if tile_char == '#':
                    wall = Wall(self, x, y, self.grass_img)
                    self.walls.add(wall)
                elif tile_char == 'B':
                    bench = Wall(self, x, y, self.bench_img)
                    self.walls.add(bench)
                    self.objects.add(bench)
                elif tile_char == 'M':
                    plant = Wall(self, x, y, self.mutant_plant_img)
                    self.walls.add(plant)
                    self.objects.add(plant)
                elif tile_char == 'P':
                    self.player = Player(self, x + TILE_SIZE/2, y + TILE_SIZE/2)
         # --- НОВОЕ: Спавним предметы на случайных свободных тайлах ---
        for item_type in ITEM_IMAGES.keys():
            for _ in range(ITEM_SPAWN_COUNT):
                # Выбираем случайную позицию из списка свободных тайлов
                pos = random.choice(self.spawnable_tiles)
                # Создаем смещение, чтобы предмет был в центре тайла
                item_pos = pg.math.Vector2(pos) + pg.math.Vector2(TILE_SIZE / 2, TILE_SIZE / 2)
                Item(self, item_pos, item_type)
        # --- ИЗМЕНЕНИЕ: all_sprites теперь включает только объекты, игрок добавляется сам ---
        self.all_sprites.add(self.objects)  
        self.camera = Camera(self.map_width, self.map_height)
        # --- 2. Создаем экземпляр UI после создания игрока ---
        self.inventory_ui = InventoryUI(self)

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
        
        for sprite in self.tiles:
            self.screen.blit(sprite.image, self.camera.apply(sprite))
        
        # --- ИЗМЕНЕНИЕ: Рисуем все спрайты из all_sprites, включая игрока.
        # Для правильного наслоения, можно отсортировать спрайты по их Y-координате.
        for sprite in sorted(self.all_sprites, key=lambda s: s.rect.centery):
            self.screen.blit(sprite.image, self.camera.apply(sprite))

        # --- 3. Рисуем UI поверх всего остального ---
        self.inventory_ui.draw()
        
        pg.display.flip()

    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.quit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.quit()
                # --- НОВОЕ: Обработка нажатия клавиши F ---
                if event.key == pg.K_f:
                    self.player.try_pickup_item()