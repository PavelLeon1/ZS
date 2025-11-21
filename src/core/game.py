import pygame as pg
import sys
import os
import random
from src.core.settings import *
from src.entities.player import Player
from src.core.camera import Camera
from src.ui.inventory_ui import InventoryUI
from src.ui.crafting_menu_ui import CraftingMenuUI
from src.sprites.world_sprites import *
from src.sprites.item import Item

class Game:
    def __init__(self):
        pg.init()
        
        # --- НАСТРОЙКА ЭКРАНА ---
        # Используем SCALED один раз при запуске.
        # Это заставит Pygame самого следить за масштабом и черными полосами.
        # vsync=1 убирает разрывы картинки.
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), pg.SCALED, vsync=1)
        
        pg.display.set_caption(TITLE)
        self.clock = pg.time.Clock()
        self.dt = 0 
        
        self.game_state = 'menu'
        self.game_started = False
        
        # Загрузка шрифтов
        font_path = os.path.join('assets', 'fonts', UI_FONT)
        try:
            self.title_font = pg.font.Font(font_path, 60)
            self.menu_font = pg.font.Font(font_path, 30)
            # Шрифт для подсказки про F11
            self.small_font = pg.font.Font(font_path, 18)
        except:
            print(f"Warning: Font not found at {font_path}, using system default.")
            self.title_font = pg.font.SysFont("Arial", 60)
            self.menu_font = pg.font.SysFont("Arial", 30)
            self.small_font = pg.font.SysFont("Arial", 18)

        self.spawnable_tiles = []
        self.last_item_spawn_time = 0 
        self.load_data()

    def load_data(self):
        self.map_data = []
        map_path = os.path.join('maps', 'level1.txt')
        with open(map_path, 'rt') as f:
            for line in f:
                self.map_data.append(line.strip())

        self.spawnable_item_types = list(WORLD_SPAWN_WEIGHTS.keys())
        self.spawnable_item_weights = list(WORLD_SPAWN_WEIGHTS.values())

        # Загрузка ассетов
        self.grass_img = pg.image.load('assets/graphics/tiles/tile_grass.png').convert_alpha()
        self.asphalt_img = pg.image.load('assets/graphics/tiles/tile_asphalt.png').convert_alpha()
        self.bench_img = pg.image.load('assets/graphics/objects/obj_bench.png').convert_alpha()
        self.mutant_plant_img = pg.image.load('assets/graphics/objects/obj_mutant_plant.png').convert_alpha()
        self.workbench_img = pg.image.load('assets/graphics/objects/obj_workbench.png').convert_alpha() 
        self.tree_img = pg.image.load('assets/graphics/objects/obj_tree.png').convert_alpha()
        self.bush_img = pg.image.load('assets/graphics/objects/obj_bush.png').convert_alpha()
        
        self.item_images = {}
        for item_name, file_name in ITEM_IMAGES.items():
            path = os.path.join('assets', 'graphics', 'items', file_name)
            try:
                image = pg.image.load(path).convert_alpha()
                self.item_images[item_name] = pg.transform.scale(image, (TILE_SIZE // 2, TILE_SIZE // 2))
            except pg.error:
                print(f"Warning: Could not load {item_name}")

        # Масштабирование
        self.grass_img = pg.transform.scale(self.grass_img, (TILE_SIZE, TILE_SIZE))
        self.asphalt_img = pg.transform.scale(self.asphalt_img, (TILE_SIZE, TILE_SIZE))
        self.bench_img = pg.transform.scale(self.bench_img, (TILE_SIZE * 2, TILE_SIZE))
        self.mutant_plant_img = pg.transform.scale(self.mutant_plant_img, (TILE_SIZE * 2, TILE_SIZE * 2))
        self.workbench_img = pg.transform.scale(self.workbench_img, (TILE_SIZE * 2, TILE_SIZE))
        self.tree_img = pg.transform.scale(self.tree_img, (TILE_SIZE * 2, TILE_SIZE * 2)) 
        self.bush_img = pg.transform.scale(self.bush_img, (TILE_SIZE, TILE_SIZE))

        self.map_width = len(self.map_data[0]) * TILE_SIZE
        self.map_height = len(self.map_data) * TILE_SIZE

    def new(self):
        self.all_sprites = pg.sprite.Group()
        self.tiles = pg.sprite.Group()
        self.walls = pg.sprite.Group()
        self.objects = pg.sprite.Group()
        self.player_group = pg.sprite.Group()
        self.items = pg.sprite.Group()
        self.resource_nodes = pg.sprite.Group() 
        self.crafting_stations = pg.sprite.Group()

        self.spawnable_tiles.clear()

        for row, tiles_row in enumerate(self.map_data):
            for col, tile_char in enumerate(tiles_row):
                x = col * TILE_SIZE
                y = row * TILE_SIZE
                
                if tile_char in ['0', '1']: self.spawnable_tiles.append((x, y))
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
                    self.all_sprites.add(station) 
                    self.walls.add(station)      
                    self.crafting_stations.add(station)
                elif tile_char == 'P':
                    self.player = Player(self, x + TILE_SIZE/2, y + TILE_SIZE/2)
                elif tile_char == 'T': 
                    tree = Tree(self.tree_img, x, y)
                    self.walls.add(tree)
                    self.all_sprites.add(tree)
                    self.resource_nodes.add(tree)
                elif tile_char == 'S': 
                    bush = Bush(self.bush_img, x, y)
                    self.all_sprites.add(bush)
                    self.resource_nodes.add(bush)

        self.spawn_items(initial_spawn=True)
        self.all_sprites.add(self.objects)  
        self.camera = Camera(self.map_width, self.map_height)
        self.inventory_ui = InventoryUI(self)
        self.crafting_menu_ui = CraftingMenuUI(self)
        
        self.game_started = True
        self.game_state = 'playing'

    def spawn_items(self, initial_spawn=False):
        now = pg.time.get_ticks()
        if not initial_spawn and now - self.last_item_spawn_time < ITEM_SPAWN_INTERVAL:
            return
        if len(self.items) >= MAX_ITEMS_ON_MAP:
            return
        count = MAX_ITEMS_ON_MAP // 2 if initial_spawn else ITEM_SPAWN_BATCH_SIZE
        for _ in range(count):
            if len(self.items) >= MAX_ITEMS_ON_MAP: break
            item_type = random.choices(self.spawnable_item_types, weights=self.spawnable_item_weights, k=1)[0]
            pos_tuple = random.choice(self.spawnable_tiles)
            item_pos = pg.math.Vector2(pos_tuple) + pg.math.Vector2(TILE_SIZE / 2, TILE_SIZE / 2)
            if item_type in self.item_images:
                item = Item(item_type, item_pos, self.item_images[item_type])
                self.all_sprites.add(item)
                self.items.add(item)
        self.last_item_spawn_time = now

    def toggle_crafting_menu(self, station_type=None):
        if self.game_state == 'playing':
            if station_type:
                self.game_state = 'crafting'
                self.crafting_menu_ui.show(station_type)
        elif self.game_state == 'crafting':
            self.game_state = 'playing'
            self.crafting_menu_ui.hide()

    def game_over(self):
        self.game_state = 'game_over'
        self.game_started = False

    def draw_text_centered(self, text, font, color, y_offset=0):
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(WIDTH/2, HEIGHT/2 + y_offset))
        self.screen.blit(surf, rect)

    def draw_menu(self):
        self.screen.fill(BLACK)
        self.draw_text_centered("ЗЕЛЁНЫЙ САВАН", self.title_font, GREEN, -60)
        if self.game_started:
            self.draw_text_centered("Нажми ENTER чтобы ПРОДОЛЖИТЬ", self.menu_font, WHITE, 40)
            self.draw_text_centered("Нажми R чтобы НАЧАТЬ ЗАНОВО", self.menu_font, YELLOW, 90)
        else:
            self.draw_text_centered("Нажми ENTER для НОВОЙ ИГРЫ", self.menu_font, WHITE, 50)
        self.draw_text_centered("Нажми ESC чтобы выйти", self.menu_font, (150, 150, 150), 150)
        self.draw_text_centered("Нажми F11 для полного экрана", self.small_font, (100, 100, 100), 200)
        pg.display.flip()

    def draw_game_over(self):
        self.screen.fill((50, 0, 0))
        self.draw_text_centered("ВЫ ПОГИБЛИ", self.title_font, RED, -50)
        self.draw_text_centered("Нажми R для рестарта", self.menu_font, WHITE, 50)
        self.draw_text_centered("Нажми ESC для выхода в меню", self.menu_font, (200, 200, 200), 100)
        pg.display.flip()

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
        if self.game_state == 'playing' and not self.inventory_ui.active:
            self.all_sprites.update()
            self.camera.update(self.player)
            self.spawn_items()

    def draw(self):
        if self.game_state == 'menu':
            self.draw_menu()
            return
        if self.game_state == 'game_over':
            self.draw_game_over()
            return

        self.screen.fill(BLACK)
        for sprite in self.tiles:
            self.screen.blit(sprite.image, self.camera.apply(sprite))
        for sprite in sorted(self.all_sprites, key=lambda s: s.rect.centery):
            self.screen.blit(sprite.image, self.camera.apply(sprite))

        self.inventory_ui.draw()

        if self.game_state == 'crafting':
            self.crafting_menu_ui.draw()
        
        pg.display.flip()

    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.quit()  

            # --- БЕЗОПАСНОЕ ПЕРЕКЛЮЧЕНИЕ F11 ---
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_F11:
                    # Просто просим Pygame переключить режим.
                    # Благодаря pg.SCALED в __init__, пропорции сохранятся.
                    pg.display.toggle_fullscreen()

            # --- ОСТАЛЬНЫЕ СОБЫТИЯ ---
            if self.game_state == 'menu':
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_RETURN:
                        if self.game_started: self.game_state = 'playing'
                        else: self.new()
                    if event.key == pg.K_r and self.game_started: self.new()
                    if event.key == pg.K_ESCAPE: self.quit()
                return

            if self.game_state == 'game_over':
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_r: self.new() 
                    if event.key == pg.K_ESCAPE: self.game_state = 'menu'
                return

            if self.game_state == 'crafting':
                self.crafting_menu_ui.handle_input(event)
                continue 

            if self.inventory_ui.active:
                self.inventory_ui.handle_input(event)
                if event.type == pg.KEYDOWN and event.key in [pg.K_TAB, pg.K_ESCAPE]:
                    self.inventory_ui.toggle()
                continue

            if self.game_state == 'playing':
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_ESCAPE:
                        self.game_state = 'menu'
                    if event.key == pg.K_TAB: 
                        self.inventory_ui.toggle()
                    if event.key == pg.K_f:
                        self.player.try_pickup_item()
                    if event.key == pg.K_e:
                        self.player.interact()
                    if event.key == pg.K_c:
                        self.toggle_crafting_menu('hands')