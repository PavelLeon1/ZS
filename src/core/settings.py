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

ITEM_SPAWN_INTERVAL = 20000  # Интервал спавна в миллисекундах (10000 = 10 секунд)
MAX_ITEMS_ON_MAP = 100      # Максимальное кол-во предметов на всей карте
ITEM_SPAWN_BATCH_SIZE = 5  # Сколько предметов спавнить за раз

# Настройки предметов 
ITEM_IMAGES = {
    # Ресурсы
    'branch': 'item_branch.png',
    'can': 'item_can.png',
    'metal': 'item_metal.png',
    'cloth': 'item_cloth.png',
    # Будущие ресурсы
    'stone': 'item_stone.png',
    'fiber': 'item_fiber.png',
    # Скрафченные предметы
    'spear': 'item_spear.png',
    'torch': 'item_torch.png',
    'axe': 'item_axe.png',
    'shank': 'item_shank.png'
}
# --- ИЗМЕНЕНИЕ: Группируем настройки спавна ---
# Предметы, которые могут спавниться в мире, и их веса (чем больше, тем чаще)
WORLD_SPAWN_WEIGHTS = {
    'branch': 10,
    'stone': 8,
    'cloth': 5,
    'can': 3,
    'metal': 2,
    'fiber': 4  # Добавим волокно с небольшим шансом
}
CRAFTING_RECIPES = {
    # --- Полевой крафт (руками) ---
    'spear': {
        'ingredients': {'branch': 2},
        'station': 'hands',
        'result_count': 1
    },
    'torch': {
        'ingredients': {'branch': 1, 'cloth': 1},
        'station': 'hands',
        'result_count': 1
    },
    # --- Крафт на верстаке ---
    'axe': {
        'ingredients': {'branch': 2, 'stone': 1, 'fiber': 1},
        'station': 'workbench', 
        'result_count': 1
    },
    'shank': {
        'ingredients': {'metal': 1, 'cloth': 1},
        'station': 'workbench', 
        'result_count': 1
    }
}
INVENTORY_RESOURCES = ['branch', 'can', 'metal', 'cloth', 'stone', 'fiber']
INVENTORY_TOOLS = ['spear', 'torch', 'axe', 'shank']

MAX_ITEM_STACK = 10 # Макс. кол-во одного типа предмета в инвентаре
INVENTORY_SLOT_SIZE = 60 # Размер одного слота в пикселях
INVENTORY_PADDING = 10   # Отступ между слотами и от края экрана
UI_FONT = 'VyazPixel.ttf' # Имя файла вашего шрифта в папке assets/fonts/
UI_FONT_SIZE = 18

# --- НОВОЕ: Настройки меню крафта ---
CRAFTING_MENU_WIDTH = 400
CRAFTING_MENU_HEIGHT = 500
CRAFTING_FONT_SIZE = 16
CRAFTING_TITLE_FONT_SIZE = 24

# --- НОВОЕ: Настройки добываемых ресурсов ---
RESOURCE_NODES = {
    'tree': {
        'tool': 'axe', # Необходимый инструмент
        'drops': {'branch': 4}, # Что выпадает и сколько
        'health': 100, # "Прочность" объекта
        'damage_per_hit': 50 # Урон от правильного инструмента
    },
    'bush': {
        'tool': 'shank',
        'drops': {'fiber': 2},
        'health': 50,
        'damage_per_hit': 50
    }
}