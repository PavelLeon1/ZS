# src/core/game.py

import pygame as pg
import sys
from src.core.settings import *
from src.entities.player import Player
from src.core.camera import Camera
from src.ui.inventory_ui import InventoryUI
from src.ui.crafting_menu_ui import CraftingMenuUI
from src.sprites.world_sprites import *
from src.sprites.item import Item
import os 
import random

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
        self.game_state = 'playing' # <-- Новое состояние игры
        self.last_item_spawn_time = 0 # --- НОВОЕ: Таймер для спавна предметов ---
        self.load_data()

    def load_data(self):
        # Загрузка карты из файла
        self.map_data = []
        map_path = os.path.join('maps', 'level1.txt')
        with open(map_path, 'rt') as f:
            for line in f:
                self.map_data.append(line.strip())

        # --- НОВОЕ: Подготавливаем списки для random.choices ---
        # Мы делаем это один раз при загрузке для эффективности
        self.spawnable_item_types = list(WORLD_SPAWN_WEIGHTS.keys())
        self.spawnable_item_weights = list(WORLD_SPAWN_WEIGHTS.values())

        # Загрузка ассетов
        self.grass_img = pg.image.load('assets/graphics/tiles/tile_grass.png').convert_alpha()
        self.asphalt_img = pg.image.load('assets/graphics/tiles/tile_asphalt.png').convert_alpha()
        self.bench_img = pg.image.load('assets/graphics/objects/obj_bench.png').convert_alpha()
        self.mutant_plant_img = pg.image.load('assets/graphics/objects/obj_mutant_plant.png').convert_alpha()
        self.workbench_img = pg.image.load('assets/graphics/objects/obj_workbench.png').convert_alpha() 
        self.tree_img = pg.image.load('assets/graphics/objects/obj_tree.png').convert_alpha() # <-- Загружаем дерево
        self.bush_img = pg.image.load('assets/graphics/objects/obj_bush.png').convert_alpha() # <-- Загружаем куст
        
        # Загрузка изображений предметов
        self.item_images = {}
        for item_name, file_name in ITEM_IMAGES.items():
            path = os.path.join('assets', 'graphics', 'items', file_name)
            try:
                image = pg.image.load(path).convert_alpha()
                self.item_images[item_name] = pg.transform.scale(image, (TILE_SIZE // 2, TILE_SIZE // 2))
            except pg.error:
                print(f"Warning: Could not load image for item '{item_name}' at path: {path}")

        # Масштабирование
        self.grass_img = pg.transform.scale(self.grass_img, (TILE_SIZE, TILE_SIZE))
        self.asphalt_img = pg.transform.scale(self.asphalt_img, (TILE_SIZE, TILE_SIZE))
        self.bench_img = pg.transform.scale(self.bench_img, (TILE_SIZE * 2, TILE_SIZE))
        self.mutant_plant_img = pg.transform.scale(self.mutant_plant_img, (TILE_SIZE * 2, TILE_SIZE * 2))
        self.workbench_img = pg.transform.scale(self.workbench_img, (TILE_SIZE * 2, TILE_SIZE))
        self.tree_img = pg.transform.scale(self.tree_img, (TILE_SIZE * 2, TILE_SIZE * 2)) # Дерево будет большим
        self.bush_img = pg.transform.scale(self.bush_img, (TILE_SIZE, TILE_SIZE))

        # Вычисляем размеры мира
        self.map_width = len(self.map_data[0]) * TILE_SIZE
        self.map_height = len(self.map_data) * TILE_SIZE

    def new(self):
        # Создание групп
        self.all_sprites = pg.sprite.Group()
        self.tiles = pg.sprite.Group()
        self.walls = pg.sprite.Group()
        self.objects = pg.sprite.Group()
        self.player_group = pg.sprite.Group()
        self.items = pg.sprite.Group()
        self.resource_nodes = pg.sprite.Group() # <-- Новая группа для добываемых объектов
        self.crafting_stations = pg.sprite.Group()

        self.spawnable_tiles.clear()

        # Генерация мира
        for row, tiles_row in enumerate(self.map_data):
            for col, tile_char in enumerate(tiles_row):
                x = col * TILE_SIZE
                y = row * TILE_SIZE
                
                if tile_char in ['0', '1']:
                    self.spawnable_tiles.append((x, y))

                tile = Tile(self.grass_img, x, y)
                self.tiles.add(tile)
                if tile_char == '1':
                    tile = Tile(self.asphalt_img, x, y)
                    self.tiles.add(tile)
                
                if tile_char == '#':
                    wall = Wall(self.grass_img, x, y)
                    self.walls.add(wall)
                elif tile_char == 'B':
                    bench = Wall(self.bench_img, x, y)
                    self.walls.add(bench)
                    self.objects.add(bench)
                elif tile_char == 'M':
                    plant = Wall(self.mutant_plant_img, x, y)
                    self.walls.add(plant)
                    self.objects.add(plant)
                elif tile_char == 'W':
                    station = CraftingStation(self.workbench_img, x, y)
                    self.all_sprites.add(station) # Добавляем в общую группу для отрисовки
                    self.walls.add(station)      # Верстак тоже будет стеной
                    self.crafting_stations.add(station)
                elif tile_char == 'P':
                    self.player = Player(self, x + TILE_SIZE/2, y + TILE_SIZE/2)
                elif tile_char == 'T': # Дерево
                    tree = Tree(self.tree_img, x, y)
                    self.walls.add(tree) # Деревья тоже будут стенами
                    self.all_sprites.add(tree)
                    self.resource_nodes.add(tree)
                elif tile_char == 'S': # Куст (Shrub)
                    bush = Bush(self.bush_img, x, y)
                    self.all_sprites.add(bush)
                    self.resource_nodes.add(bush)

         # --- НОВОЕ: Вызываем спавн один раз в начале, чтобы карта не была пустой ---
        self.spawn_items(initial_spawn=True)

        self.all_sprites.add(self.objects)  
        self.camera = Camera(self.map_width, self.map_height)
        self.inventory_ui = InventoryUI(self)
        self.crafting_menu_ui = CraftingMenuUI(self)

    # --- НОВЫЙ МЕТОД: Логика спавна предметов ---
    def spawn_items(self, initial_spawn=False):
        now = pg.time.get_ticks()
        if not initial_spawn and now - self.last_item_spawn_time < ITEM_SPAWN_INTERVAL:
            return

        if len(self.items) >= MAX_ITEMS_ON_MAP:
            return

        count = MAX_ITEMS_ON_MAP // 2 if initial_spawn else ITEM_SPAWN_BATCH_SIZE

        for _ in range(count):
            if len(self.items) >= MAX_ITEMS_ON_MAP:
                break

            # --- ИЗМЕНЕНИЕ: Выбираем случайный тип предмета С УЧЕТОМ ВЕСА ---
            item_type = random.choices(self.spawnable_item_types, weights=self.spawnable_item_weights, k=1)[0]
            
            pos_tuple = random.choice(self.spawnable_tiles)
            item_pos = pg.math.Vector2(pos_tuple) + pg.math.Vector2(TILE_SIZE / 2, TILE_SIZE / 2)
            
            if item_type in self.item_images:
                item = Item(item_type, item_pos, self.item_images[item_type])
                self.all_sprites.add(item)
                self.items.add(item)
        
        self.last_item_spawn_time = now
        if initial_spawn:
            print(f"Initial spawn: {len(self.items)} items created.")
        else:
            print(f"Spawned a batch of items. Total items on map: {len(self.items)}")
        
        # Сбрасываем таймер
        self.last_item_spawn_time = now
        if initial_spawn:
            print(f"Initial spawn: {len(self.items)} items created.")
        else:
            print(f"Spawned a batch of items. Total items on map: {len(self.items)}")

    def toggle_crafting_menu(self, station_type=None):
        if self.game_state == 'playing':
            if station_type:
                self.game_state = 'crafting'
                self.crafting_menu_ui.show(station_type)
        elif self.game_state == 'crafting':
            self.game_state = 'playing'
            self.crafting_menu_ui.hide()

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
        # --- ИЗМЕНЕНИЕ: Обновляем мир, только если мы в режиме игры ---
        if self.game_state == 'playing':
            self.all_sprites.update()
            self.camera.update(self.player)
            self.spawn_items()  # --- НОВОЕ: Вызываем проверку спавна в каждом кадре ---

    def draw(self):
        self.screen.fill(BLACK)
        
        for sprite in self.tiles:
            self.screen.blit(sprite.image, self.camera.apply(sprite))
        
        for sprite in sorted(self.all_sprites, key=lambda s: s.rect.centery):
            self.screen.blit(sprite.image, self.camera.apply(sprite))

        # --- 3. Рисуем UI поверх всего остального ---
        self.inventory_ui.draw()

        # --- НОВОЕ: Рисуем меню крафта, если оно активно ---
        if self.game_state == 'crafting':
            self.crafting_menu_ui.draw()
        
        pg.display.flip()

    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.quit()  
            # --- ИЗМЕНЕНИЕ: Передаем управление вводом в меню крафта, если оно открыто ---
            if self.game_state == 'crafting':
                self.crafting_menu_ui.handle_input(event)
                continue # Не обрабатываем другие нажатия, пока открыто меню
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.quit()
                if event.key == pg.K_f:
                    self.player.try_pickup_item()
                if event.key == pg.K_e:
                    self.player.interact()
                if event.key == pg.K_c:
                    self.toggle_crafting_menu('hands') # Открываем меню "ручного" крафта