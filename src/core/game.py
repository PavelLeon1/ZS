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
        
        # Настройки экрана
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), pg.SCALED, vsync=1)
        pg.display.set_caption(TITLE)
        self.clock = pg.time.Clock()
        self.dt = 0 
        
        self.game_state = 'menu'
        self.game_started = False
        self.smooth_scaling = DEFAULT_SMOOTH_SCALING 
        
        font_path = os.path.join('assets', 'fonts', UI_FONT)
        try:
            self.title_font = pg.font.Font(font_path, 60)
            self.menu_font = pg.font.Font(font_path, 30)
            self.small_font = pg.font.Font(font_path, 18)
        except:
            print(f"Warning: Font not found at {font_path}, using system default.")
            self.title_font = pg.font.SysFont("Arial", 60)
            self.menu_font = pg.font.SysFont("Arial", 30)
            self.small_font = pg.font.SysFont("Arial", 18)

        self.spawnable_tiles = []
        self.last_item_spawn_time = 0 
        
        # Данные карты теперь храним здесь, чтобы не терять при перерисовке
        self.map_data = []
        
        self.load_data()

    def scale_image(self, image, size):
        if self.smooth_scaling:
            return pg.transform.smoothscale(image, size)
        else:
            return pg.transform.scale(image, size)

    def load_data(self):
        self.spawnable_item_types = list(WORLD_SPAWN_WEIGHTS.keys())
        self.spawnable_item_weights = list(WORLD_SPAWN_WEIGHTS.values())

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
                self.item_images[item_name] = self.scale_image(image, (TILE_SIZE // 2, TILE_SIZE // 2))
            except pg.error:
                print(f"Warning: Could not load {item_name}")

        self.grass_img = self.scale_image(self.grass_img, (TILE_SIZE, TILE_SIZE))
        self.asphalt_img = self.scale_image(self.asphalt_img, (TILE_SIZE, TILE_SIZE))
        self.bench_img = self.scale_image(self.bench_img, (TILE_SIZE * 2, TILE_SIZE))
        self.mutant_plant_img = self.scale_image(self.mutant_plant_img, (TILE_SIZE * 2, TILE_SIZE * 2))
        self.workbench_img = self.scale_image(self.workbench_img, (TILE_SIZE * 2, TILE_SIZE))
        self.tree_img = self.scale_image(self.tree_img, (TILE_SIZE * 2, TILE_SIZE * 2)) 
        self.bush_img = self.scale_image(self.bush_img, (TILE_SIZE, TILE_SIZE))

    def generate_procedural_map(self):
        width = MAP_WIDTH_TILES
        height = MAP_HEIGHT_TILES
        grid = [['0' for _ in range(width)] for _ in range(height)]
        for x in range(width):
            grid[0][x] = '#'
            grid[height-1][x] = '#'
        for y in range(height):
            grid[y][0] = '#'
            grid[y][width-1] = '#'
        num_walkers = 5 
        for _ in range(num_walkers):
            cx, cy = random.randint(2, width-3), random.randint(2, height-3)
            steps = 300 
            for _ in range(steps):
                grid[cy][cx] = '1'
                direction = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
                nx, ny = cx + direction[0], cy + direction[1]
                if 1 < nx < width-1 and 1 < ny < height-1:
                    cx, cy = nx, ny
        valid_spots = []
        for y in range(1, height-1):
            for x in range(1, width-1):
                if grid[y][x] in ['0', '1']:
                    valid_spots.append((x, y))
        start_pos = random.choice(valid_spots)
        grid[start_pos[1]][start_pos[0]] = 'P'
        wb_pos = random.choice(valid_spots)
        while wb_pos == start_pos: 
            wb_pos = random.choice(valid_spots)
        grid[wb_pos[1]][wb_pos[0]] = 'W'
        for y in range(1, height-1):
            for x in range(1, width-1):
                if grid[y][x] == '0': 
                    roll = random.random()
                    if roll < CHANCE_TREE: grid[y][x] = 'T'
                    elif roll < CHANCE_TREE + CHANCE_BUSH: grid[y][x] = 'S'
                    elif roll < CHANCE_TREE + CHANCE_BUSH + CHANCE_BENCH: grid[y][x] = 'B'
                    elif roll < CHANCE_TREE + CHANCE_BUSH + CHANCE_BENCH + CHANCE_MUTANT: grid[y][x] = 'M'
        return grid

    def rebuild_sprites(self, preserve_player=False):
        """Создает спрайты на основе self.map_data. Если preserve_player=True, сохраняет статы игрока."""
        
        # 1. Сохраняем данные игрока, если нужно
        saved_stats = None
        if preserve_player and hasattr(self, 'player'):
            saved_stats = {
                'inventory': self.player.inventory,
                'health': self.player.health,
                'hunger': self.player.hunger,
                'thirst': self.player.thirst,
                'pos': self.player.pos, # Позиция
                'items': [] # Сохраним предметы, лежащие на земле
            }
            # Сохраняем предметы на земле, чтобы они не исчезли при перерисовке
            for item in self.items:
                saved_stats['items'].append((item.item_type, item.pos))

        # 2. Очищаем группы
        self.all_sprites = pg.sprite.Group()
        self.tiles = pg.sprite.Group()
        self.walls = pg.sprite.Group()
        self.objects = pg.sprite.Group()
        self.player_group = pg.sprite.Group()
        self.items = pg.sprite.Group()
        self.resource_nodes = pg.sprite.Group() 
        self.crafting_stations = pg.sprite.Group()
        self.spawnable_tiles.clear()

        # 3. Строим мир заново
        self.map_width = len(self.map_data[0]) * TILE_SIZE
        self.map_height = len(self.map_data) * TILE_SIZE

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
                    tile = Tile(self.asphalt_img, x, y)
                    self.tiles.add(tile)
                    station = CraftingStation(self.workbench_img, x, y)
                    self.all_sprites.add(station) 
                    self.walls.add(station)      
                    self.crafting_stations.add(station)
                elif tile_char == 'P':
                    # Создаем игрока. Если это восстановление, позиция перезапишется ниже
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

        # 4. Восстанавливаем состояние
        if saved_stats:
            self.player.inventory = saved_stats['inventory']
            self.player.health = saved_stats['health']
            self.player.hunger = saved_stats['hunger']
            self.player.thirst = saved_stats['thirst']
            
            # Восстанавливаем позицию (важно обновить и rect, и hitbox)
            self.player.pos = saved_stats['pos']
            self.player.hitbox.center = self.player.pos
            self.player.rect.center = self.player.hitbox.center

            # Восстанавливаем предметы на земле
            for item_type, pos in saved_stats['items']:
                if item_type in self.item_images:
                    item = Item(item_type, pos, self.item_images[item_type])
                    self.all_sprites.add(item)
                    self.items.add(item)
        else:
            # Если это новая игра, спавним стартовые предметы
            self.spawn_items(initial_spawn=True)

        self.all_sprites.add(self.objects)  
        self.camera = Camera(self.map_width, self.map_height)
        
        # UI пересоздавать не обязательно, но можно передать новую ссылку на игру
        self.inventory_ui = InventoryUI(self)
        self.crafting_menu_ui = CraftingMenuUI(self)


    def new(self):
        # Генерируем НОВУЮ карту
        self.map_data = self.generate_procedural_map()
        # Строим мир с нуля (без сохранения игрока, так как это New Game)
        self.rebuild_sprites(preserve_player=False)
        
        self.game_started = True
        self.game_state = 'playing'

    def spawn_items(self, initial_spawn=False):
        now = pg.time.get_ticks()
        if not initial_spawn and now - self.last_item_spawn_time < ITEM_SPAWN_INTERVAL: return
        if len(self.items) >= MAX_ITEMS_ON_MAP: return
        count = MAX_ITEMS_ON_MAP // 2 if initial_spawn else ITEM_SPAWN_BATCH_SIZE
        for _ in range(count):
            if len(self.items) >= MAX_ITEMS_ON_MAP: break
            item_type = random.choices(self.spawnable_item_types, weights=self.spawnable_item_weights, k=1)[0]
            if not self.spawnable_tiles: break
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
        self.draw_text_centered("F11: Полный экран | F10: Качество графики", self.small_font, (100, 100, 100), 220)
        
        quality_text = "ГРАФИКА: " + ("ВЫСОКАЯ (Сглаживание)" if self.smooth_scaling else "ПИКСЕЛЬНАЯ (Резкая)")
        self.draw_text_centered(quality_text, self.small_font, GREEN if self.smooth_scaling else RED, 250)
        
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

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_F11:
                    pg.display.toggle_fullscreen()
                
                # --- ОБРАБОТКА F10 ---
                if event.key == pg.K_F10:
                    self.smooth_scaling = not self.smooth_scaling
                    # 1. Перезагружаем картинки в памяти
                    self.load_data()
                    # 2. Если мы в игре, пересоздаем все спрайты с новыми картинками
                    #    но сохраняем прогресс игрока
                    if self.game_started:
                        self.rebuild_sprites(preserve_player=True)
                        print("Графика обновлена в реальном времени!")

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