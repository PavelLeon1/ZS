# src/ui/inventory_ui.py

import pygame as pg
from src.core.settings import *
import os

class InventoryUI:
    def __init__(self, game):
        self.game = game
        self.player = game.player
        self.display_surface = pg.display.get_surface()

        # Загрузка ассетов для UI
        font_path = os.path.join('assets', 'fonts', UI_FONT)
        self.font = pg.font.Font(font_path, UI_FONT_SIZE)
        
        slot_path = os.path.join('assets', 'graphics', 'ui', 'ui_inventory_slot.png')
        self.slot_bg = pg.image.load(slot_path).convert_alpha()
        self.slot_bg = pg.transform.scale(self.slot_bg, (INVENTORY_SLOT_SIZE, INVENTORY_SLOT_SIZE))

        # Определяем, какие предметы будут отображаться и в каком порядке
        self.visible_items = ['branch', 'can', 'metal']

    def draw(self):
        # --- ИЗМЕНЕНИЕ: Рисуем две колонки ---
        # 1. Колонка ресурсов (справа)
        for index, item_name in enumerate(INVENTORY_RESOURCES):
            x = WIDTH - INVENTORY_SLOT_SIZE - INVENTORY_PADDING
            y = INVENTORY_PADDING + index * (INVENTORY_SLOT_SIZE + INVENTORY_PADDING)
            self._draw_slot(x, y, item_name)

        # 2. Колонка созданных предметов (слева)
        for index, item_name in enumerate(INVENTORY_TOOLS):
            x = INVENTORY_PADDING
            y = INVENTORY_PADDING + index * (INVENTORY_SLOT_SIZE + INVENTORY_PADDING)
            self._draw_slot(x, y, item_name)

     # --- НОВЫЙ ВСПОМОГАТЕЛЬНЫЙ МЕТОД, чтобы не дублировать код ---
    def _draw_slot(self, x, y, item_name):
        # Рисуем фон слота
        self.display_surface.blit(self.slot_bg, (x, y))

        # Рисуем иконку предмета, если она есть
        if item_name in self.game.item_images:
            item_image = self.game.item_images[item_name]
            item_rect = item_image.get_rect(center=(x + INVENTORY_SLOT_SIZE / 2, y + INVENTORY_SLOT_SIZE / 2))
            self.display_surface.blit(item_image, item_rect)
        
        # Рисуем количество
        item_count = self.player.inventory.get(item_name, 0)
        if item_count > 0:
            count_surf = self.font.render(str(item_count), True, WHITE)
            count_rect = count_surf.get_rect(bottomright=(x + INVENTORY_SLOT_SIZE - 5, y + INVENTORY_SLOT_SIZE - 5))
            self.display_surface.blit(count_surf, count_rect)