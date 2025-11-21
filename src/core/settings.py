import pygame as pg

# Настройки экрана
WIDTH = 1280
HEIGHT = 720
FPS = 240
TITLE = "Зелёный Саван"
FULLSCREEN = False 

# Цвета (R, G, B)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (200, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 50, 200)
YELLOW = (255, 255, 0)
DARK_GREY = (40, 40, 40)
LIGHT_GREY = (100, 100, 100)

# Настройки тайлов 
TILE_SIZE = 64

# Настройка графики
DEFAULT_SMOOTH_SCALING = True

# Настройки генерации карты 
MAP_WIDTH_TILES = 100  # ширина карты в клетках
MAP_HEIGHT_TILES = 100 # высота карты в клетках
# Шансы появления объектов (от 0.0 до 1.0) на клетках травы
CHANCE_TREE = 0.05    # 5% 
CHANCE_BUSH = 0.04    # 4%
CHANCE_BENCH = 0.005  # 0.5%
CHANCE_MUTANT = 0.01  # 1%

# Настройки игрока
PLAYER_SPEED = 200.0
PLAYER_IMG = 'player_spritesheet.png' 
DIAGONAL_SCALE_FACTOR = 1.35

# Настройки выживания
PLAYER_MAX_HEALTH = 100
PLAYER_MAX_HUNGER = 100
PLAYER_MAX_THIRST = 100

HUNGER_DECAY = 0.05 
THIRST_DECAY = 0.1 

# Настройки спавна
ITEM_SPAWN_INTERVAL = 20000 
MAX_ITEMS_ON_MAP = 100      
ITEM_SPAWN_BATCH_SIZE = 5  

# Настройки предметов 
ITEM_IMAGES = {
    'branch': 'item_branch.png',
    'can': 'item_can.png',
    'metal': 'item_metal.png',
    'cloth': 'item_cloth.png',
    'stone': 'item_stone.png',
    'fiber': 'item_fiber.png',
    'spear': 'item_spear.png',
    'torch': 'item_torch.png',
    'axe': 'item_axe.png',
    'shank': 'item_shank.png',
    'apple': 'item_apple.png',
    'water': 'item_water.png',
    'medkit': 'item_medkit.png' 
}

WORLD_SPAWN_WEIGHTS = {
    'branch': 10,
    'stone': 8,
    'apple': 6,   
    'cloth': 5,
    'fiber': 4,
    'water': 4,    
    'can': 3,
    'metal': 2
}

CRAFTING_RECIPES = {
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
    'axe': {
        'ingredients': {'branch': 2, 'stone': 1, 'fiber': 1},
        'station': 'workbench', 
        'result_count': 1
    },
    'shank': {
        'ingredients': {'metal': 1, 'cloth': 1},
        'station': 'workbench', 
        'result_count': 1
    },
    'medkit': {
        'ingredients': {'cloth': 3, 'fiber': 2},
        'station': 'workbench', 
        'result_count': 1
    }
}

INVENTORY_RESOURCES = ['branch', 'can', 'metal', 'cloth', 'stone', 'fiber', 'apple', 'water', 'medkit']
INVENTORY_TOOLS = ['spear', 'torch', 'axe', 'shank']

MAX_ITEM_STACK = 10 
INVENTORY_SLOT_SIZE = 60 
INVENTORY_PADDING = 10   
UI_FONT = 'gameUI.otf' 
UI_FONT_SIZE = 18

CRAFTING_MENU_WIDTH = 400
CRAFTING_MENU_HEIGHT = 500
CRAFTING_FONT_SIZE = 16
CRAFTING_TITLE_FONT_SIZE = 24

CONSUMABLES = {
    'apple': {'hunger': 20, 'health': 5, 'thirst': 5}, 
    'water': {'thirst': 40, 'health': 0, 'hunger': 0}, 
    'can': {'hunger': 15, 'health': -5, 'thirst': 0},
    'medkit': {'health': 50, 'hunger': 0, 'thirst': 0}
}

RESOURCE_NODES = {
    'tree': {
        'tool': 'axe', 
        'drops': {'branch': 4}, 
        'health': 100, 
        'damage_per_hit': 50 
    },
    'bush': {
        'tool': 'shank',
        'drops': {'fiber': 2},
        'health': 50,
        'damage_per_hit': 50
    }
}