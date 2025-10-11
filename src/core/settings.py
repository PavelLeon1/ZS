import pygame as pg

# Настройки экрана
WIDTH = 1024
HEIGHT = 768
FPS = 60
TITLE = "Зелёный Саван"
FULLSCREEN = False # Установите True для игры на весь экран

# Цвета (R, G, B)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Настройки тайлов 
TILE_SIZE = 64

# Настройки игрока
PLAYER_SPEED = 200.0
PLAYER_IMG = 'player_spritesheet.png' 
DIAGONAL_SCALE_FACTOR = 1.35

# Настройки предметов 
ITEM_IMAGES = {
    'branch': 'item_branch.png',
    'can': 'item_can.png',
    'metal': 'item_metal.png'
}
ITEM_SPAWN_COUNT = 20 # Сколько предметов каждого типа сгенерировать
MAX_ITEM_STACK = 10 # Макс. кол-во одного типа предмета в инвентаре
INVENTORY_SLOT_SIZE = 60 # Размер одного слота в пикселях
INVENTORY_PADDING = 10   # Отступ между слотами и от края экрана
UI_FONT = 'VyazPixel.ttf' # Имя файла вашего шрифта в папке assets/fonts/
UI_FONT_SIZE = 18