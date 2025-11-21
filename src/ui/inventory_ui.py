import pygame as pg
from src.core.settings import *
import os

class InventoryUI:
    def __init__(self, game):
        self.game = game
        self.player = game.player
        self.display_surface = pg.display.get_surface()

        font_path = os.path.join('assets', 'fonts', UI_FONT)
        self.font = pg.font.Font(font_path, UI_FONT_SIZE)
        self.small_font = pg.font.Font(font_path, 14)
        
        slot_path = os.path.join('assets', 'graphics', 'ui', 'ui_inventory_slot.png')
        self.slot_bg = pg.image.load(slot_path).convert_alpha()
        self.slot_bg = pg.transform.scale(self.slot_bg, (INVENTORY_SLOT_SIZE, INVENTORY_SLOT_SIZE))

        # Список rect-ов слотов для обработки кликов мышки
        self.active_slots = [] 

    def draw_bar(self, x, y, value, max_value, color, label):
        # Размеры полоски
        bar_width = 200
        bar_height = 15
        
        # Фон (серый)
        pg.draw.rect(self.display_surface, DARK_GREY, (x, y, bar_width, bar_height))
        
        # Текущее значение
        ratio = value / max_value
        current_width = bar_width * ratio
        # Защита от отрицательной ширины
        if current_width < 0: current_width = 0
        
        pg.draw.rect(self.display_surface, color, (x, y, current_width, bar_height))
        
        # Рамка
        pg.draw.rect(self.display_surface, WHITE, (x, y, bar_width, bar_height), 1)
        
        # Текст
        text_surf = self.small_font.render(f"{label}: {int(value)}", True, WHITE)
        self.display_surface.blit(text_surf, (x + 5, y - 1))

    def draw_interaction_hint(self):
        # Рисуем подсказку над объектом, если он есть
        if self.player.closest_interactable:
            obj, text = self.player.closest_interactable
            
            # Преобразуем координаты мира в координаты экрана через камеру
            # Мы создаем фиктивный спрайт или используем rect объекта для apply
            obj_rect_on_screen = self.game.camera.apply(obj)
            
            text_surf = self.font.render(text, True, YELLOW)
            bg_rect = text_surf.get_rect(center=(obj_rect_on_screen.centerx, obj_rect_on_screen.top - 20))
            
            # Рисуем подложку для читаемости
            pg.draw.rect(self.display_surface, BLACK, bg_rect.inflate(10, 6))
            self.display_surface.blit(text_surf, bg_rect)

    def draw(self):
        self.active_slots.clear() # Очищаем список активных слотов перед отрисовкой

        # 1. Полоски
        self.draw_bar(20, 20, self.player.health, PLAYER_MAX_HEALTH, RED, "HP")
        self.draw_bar(20, 45, self.player.hunger, PLAYER_MAX_HUNGER, GREEN, "EDA")
        self.draw_bar(20, 70, self.player.thirst, PLAYER_MAX_THIRST, BLUE, "VODA")

        # 2. Динамический инвентарь
        # Объединяем списки, чтобы пробежаться по всем возможным предметам
        all_possible_items = INVENTORY_RESOURCES + INVENTORY_TOOLS
        
        current_slot_index = 0 # Индекс для позиционирования (чтобы не было дырок)

        for item_name in all_possible_items:
            count = self.player.inventory.get(item_name, 0)
            
            # РИСУЕМ ТОЛЬКО ЕСЛИ ПРЕДМЕТ ЕСТЬ (> 0)
            if count > 0:
                x = WIDTH - INVENTORY_SLOT_SIZE - INVENTORY_PADDING
                y = INVENTORY_PADDING + current_slot_index * (INVENTORY_SLOT_SIZE + INVENTORY_PADDING)
                
                # Рисуем слот и запоминаем его Rect и Имя предмета
                slot_rect = self._draw_slot(x, y, item_name, count)
                self.active_slots.append((slot_rect, item_name))
                
                current_slot_index += 1

        # 3. Подсказки
        self.draw_interaction_hint()

    def _draw_slot(self, x, y, item_name, count):
        # Рисуем фон
        self.display_surface.blit(self.slot_bg, (x, y))
        slot_rect = pg.Rect(x, y, INVENTORY_SLOT_SIZE, INVENTORY_SLOT_SIZE)

        # Иконка
        if item_name in self.game.item_images:
            item_image = self.game.item_images[item_name]
            item_rect = item_image.get_rect(center=(x + INVENTORY_SLOT_SIZE / 2, y + INVENTORY_SLOT_SIZE / 2))
            self.display_surface.blit(item_image, item_rect)
        
        # Количество
        if count > 0:
            count_surf = self.font.render(str(count), True, WHITE)
            count_rect = count_surf.get_rect(bottomright=(x + INVENTORY_SLOT_SIZE - 5, y + INVENTORY_SLOT_SIZE - 5))
            self.display_surface.blit(count_surf, count_rect)
            
        return slot_rect

    # --- ОБРАБОТКА КЛИКА ---
    def handle_click(self, mouse_pos):
        for slot_rect, item_name in self.active_slots:
            if slot_rect.collidepoint(mouse_pos):
                # Если кликнули по слоту - пытаемся съесть/выпить
                self.player.consume_item(item_name)
                return