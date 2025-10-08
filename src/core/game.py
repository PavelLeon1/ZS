import pygame as pg
import sys
# Абсолютные импорты от корня проекта
from src.core.settings import * 
from src.entities.player import Player # Теперь он найдет этот файл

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
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption(TITLE)
        self.clock = pg.time.Clock()
        self.dt = 0 # Delta time - время между кадрами
        self.load_data()

    def load_data(self):
        # Загрузка ассетов
        self.grass_img = pg.image.load('assets/graphics/tiles/tile_grass.png').convert_alpha()
        self.asphalt_img = pg.image.load('assets/graphics/tiles/tile_asphalt.png').convert_alpha()
        self.bench_img = pg.image.load('assets/graphics/objects/obj_bench.png').convert_alpha()
        
        # Масштабируем ассеты под размер тайла
        self.grass_img = pg.transform.scale(self.grass_img, (TILE_SIZE, TILE_SIZE))
        self.asphalt_img = pg.transform.scale(self.asphalt_img, (TILE_SIZE, TILE_SIZE))
        # Скамейка может быть больше тайла
        self.bench_img = pg.transform.scale(self.bench_img, (TILE_SIZE * 2, TILE_SIZE)) 

        # Карта мира (простой текстовый файл или матрица в коде)
        # 0 - трава, 1 - асфальт, P - игрок, B - скамейка
        self.map_data = [
            'BBBBBBBBBBBBBBBB',
            'B00011111110000B',
            'B00000010000000B',
            'B000000100B00B0B',
            'B00P00010000000B',
            'B00000010000000B',
            'B00B00011111000B',
            'B00000000000000B',
            'B00000000000000B',
            'B00001111110000B',
            'B00001000010000B',
            'BBBBBBBBBBBBBBBB',
        ]


    def new(self):
        # Инициализация для новой игры
        self.all_sprites = pg.sprite.Group()
        self.walls = pg.sprite.Group()
        self.tiles = pg.sprite.Group()

        # Генерация мира на основе карты
        for row, tiles_row in enumerate(self.map_data):
            for col, tile_char in enumerate(tiles_row):
                # Сначала рисуем пол
                Tile(self, col * TILE_SIZE, row * TILE_SIZE, self.grass_img)
                if tile_char == '1':
                    Tile(self, col * TILE_SIZE, row * TILE_SIZE, self.asphalt_img)
                # Затем ставим объекты
                if tile_char == 'B':
                    Wall(self, col * TILE_SIZE, row * TILE_SIZE, self.grass_img) # Стена-трава
                if tile_char == 'P':
                    self.player = Player(self, col * TILE_SIZE + TILE_SIZE/2, row * TILE_SIZE + TILE_SIZE/2)
                if tile_char == 'B' and (row==3 and col==10): # Пример размещения скамейки
                     Wall(self, col * TILE_SIZE, row * TILE_SIZE, self.bench_img)


    def run(self):
        # Игровой цикл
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
        # Обновление всех спрайтов
        self.all_sprites.update()

    def draw(self):
        # Отрисовка
        self.screen.fill(BLACK) # Черный фон за пределами карты
        self.tiles.draw(self.screen) # Рисуем пол
        self.all_sprites.draw(self.screen) # Рисуем игрока и стены
        pg.display.flip()

    def events(self):
        # Обработка событий
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.quit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.quit()