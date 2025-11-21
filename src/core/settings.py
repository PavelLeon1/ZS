import pygame as pg

# Настройки экрана
WIDTH = 1024
HEIGHT = 768
FPS = 60
TITLE = "Зелёный Саван"
FULLSCREEN = False 

# Цвета (R, G, B)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
# --- НОВЫЕ ЦВЕТА ---
RED = (200, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 50, 200)
YELLOW = (255, 255, 0)
DARK_GREY = (40, 40, 40)

# Настройки тайлов 
TILE_SIZE = 64

# Настройки игрока
PLAYER_SPEED = 200.0
PLAYER_IMG = 'player_spritesheet.png' 
DIAGONAL_SCALE_FACTOR = 1.35

# --- НАСТРОЙКИ ВЫЖИВАНИЯ (НОВОЕ) ---
PLAYER_MAX_HEALTH = 100
PLAYER_MAX_HUNGER = 100
PLAYER_MAX_THIRST = 100

# Скорость убывания (ед. в секунду)
HUNGER_DECAY = 0.8 
THIRST_DECAY = 1.5 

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
    'shank': 'item_shank.png'
}

WORLD_SPAWN_WEIGHTS = {
    'branch': 10,
    'stone': 8,
    'cloth': 5,
    'can': 3,
    'metal': 2,
    'fiber': 4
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
    }
}

INVENTORY_RESOURCES = ['branch', 'can', 'metal', 'cloth', 'stone', 'fiber']
INVENTORY_TOOLS = ['spear', 'torch', 'axe', 'shank']

MAX_ITEM_STACK = 10 
INVENTORY_SLOT_SIZE = 60 
INVENTORY_PADDING = 10   
UI_FONT = 'VyazPixel.ttf' 
UI_FONT_SIZE = 18

CRAFTING_MENU_WIDTH = 400
CRAFTING_MENU_HEIGHT = 500
CRAFTING_FONT_SIZE = 16
CRAFTING_TITLE_FONT_SIZE = 24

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