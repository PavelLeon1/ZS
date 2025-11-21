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

        # Логика выделения
        self.active = False # Открыт ли инвентарь на весь экран (на TAB)
        self.selected_index = 0 # Индекс выбранного ресурса (только справа)
        self.visible_resources = [] # Список отображаемых ресурсов для навигации

        # Затемнение фона
        self.dim_surf = pg.Surface((WIDTH, HEIGHT))
        self.dim_surf.set_alpha(150)
        self.dim_surf.fill(BLACK)

    def toggle(self):
        self.active = not self.active
        if self.active:
            self.selected_index = 0
            # При открытии обновляем список
            self._update_visible_resources()

    def _update_visible_resources(self):
        """Составляет список ресурсов, которые сейчас есть у игрока (для навигации)"""
        self.visible_resources = []
        for item_name in INVENTORY_RESOURCES:
            count = self.player.inventory.get(item_name, 0)
            if count > 0:
                self.visible_resources.append(item_name)

    def handle_input(self, event):
        # Если инвентарь закрыт, мы не обрабатываем ввод (ни мышь, ни клаву)
        if not self.active:
            return

        self._update_visible_resources() 
        
        # --- УПРАВЛЕНИЕ КЛАВИАТУРОЙ (WASD / Стрелки) ---
        if event.type == pg.KEYDOWN:
            if not self.visible_resources: return

            if event.key in [pg.K_UP, pg.K_w]:
                self.selected_index = (self.selected_index - 1) % len(self.visible_resources)
            
            elif event.key in [pg.K_DOWN, pg.K_s]:
                self.selected_index = (self.selected_index + 1) % len(self.visible_resources)
            
            elif event.key in [pg.K_RETURN, pg.K_SPACE, pg.K_e]:
                # Использовать предмет
                item_name = self.visible_resources[self.selected_index]
                self.player.consume_item(item_name)
                self._update_visible_resources()
                if self.selected_index >= len(self.visible_resources):
                    self.selected_index = max(0, len(self.visible_resources) - 1)

        # --- УПРАВЛЕНИЕ МЫШЬЮ ---
        if event.type == pg.MOUSEMOTION:
            mouse_pos = pg.mouse.get_pos()
            # Проверяем, навели ли мы на какой-то слот из правой колонки
            for i, item_name in enumerate(self.visible_resources):
                x = WIDTH - INVENTORY_SLOT_SIZE - INVENTORY_PADDING
                y = INVENTORY_PADDING + i * (INVENTORY_SLOT_SIZE + INVENTORY_PADDING)
                rect = pg.Rect(x, y, INVENTORY_SLOT_SIZE, INVENTORY_SLOT_SIZE)
                
                if rect.collidepoint(mouse_pos):
                    self.selected_index = i

        if event.type == pg.MOUSEBUTTONDOWN:
            if event.button == 1: # ЛКМ
                if self.visible_resources:
                    # Проверяем клик по выбранному слоту
                    x = WIDTH - INVENTORY_SLOT_SIZE - INVENTORY_PADDING
                    y = INVENTORY_PADDING + self.selected_index * (INVENTORY_SLOT_SIZE + INVENTORY_PADDING)
                    rect = pg.Rect(x, y, INVENTORY_SLOT_SIZE, INVENTORY_SLOT_SIZE)
                    if rect.collidepoint(event.pos):
                        item_name = self.visible_resources[self.selected_index]
                        self.player.consume_item(item_name)
                        self._update_visible_resources()
                        if self.selected_index >= len(self.visible_resources):
                            self.selected_index = max(0, len(self.visible_resources) - 1)


    def draw_bar(self, x, y, value, max_value, color, label):
        bar_width = 200
        bar_height = 15
        pg.draw.rect(self.display_surface, DARK_GREY, (x, y, bar_width, bar_height))
        ratio = value / max_value
        current_width = bar_width * ratio
        if current_width < 0: current_width = 0
        pg.draw.rect(self.display_surface, color, (x, y, current_width, bar_height))
        pg.draw.rect(self.display_surface, WHITE, (x, y, bar_width, bar_height), 1)
        text_surf = self.small_font.render(f"{label}: {int(value)}", True, WHITE)
        self.display_surface.blit(text_surf, (x + 5, y - 1))

    def draw(self):
        self._update_visible_resources()

        # --- 1. HUD (ВИДНО ВСЕГДА) ---
        
        # Полоски статов (Сдвинуты, чтобы не мешать инструментам)
        self.draw_bar(INVENTORY_SLOT_SIZE + INVENTORY_PADDING * 2, 20, self.player.health, PLAYER_MAX_HEALTH, RED, "HP")
        self.draw_bar(INVENTORY_SLOT_SIZE + INVENTORY_PADDING * 2, 45, self.player.hunger, PLAYER_MAX_HUNGER, GREEN, "EDA")
        self.draw_bar(INVENTORY_SLOT_SIZE + INVENTORY_PADDING * 2, 70, self.player.thirst, PLAYER_MAX_THIRST, BLUE, "VODA")

        # Инструменты (Слева)
        for index, item_name in enumerate(INVENTORY_TOOLS):
            x = INVENTORY_PADDING
            y = INVENTORY_PADDING + index * (INVENTORY_SLOT_SIZE + INVENTORY_PADDING)
            self._draw_slot(x, y, item_name, self.player.inventory.get(item_name, 0), selected=False)

        # --- 2. ОКНО ИНВЕНТАРЯ (ВИДНО ТОЛЬКО НА TAB) ---
        if self.active:
            # Затемнение
            self.display_surface.blit(self.dim_surf, (0,0))
            
            # Заголовок
            title = self.font.render("ИНВЕНТАРЬ (Используй / WASD / ENTER)", True, WHITE)
            self.display_surface.blit(title, (WIDTH//2 - title.get_width()//2, 20))

            # Ресурсы (Справа)
            for index, item_name in enumerate(self.visible_resources):
                x = WIDTH - INVENTORY_SLOT_SIZE - INVENTORY_PADDING
                y = INVENTORY_PADDING + index * (INVENTORY_SLOT_SIZE + INVENTORY_PADDING)
                
                # Проверяем, выбран ли этот слот
                is_selected = (index == self.selected_index)
                self._draw_slot(x, y, item_name, self.player.inventory.get(item_name, 0), selected=is_selected)

        # --- 3. Подсказки (Только когда инвентарь закрыт) ---
        if not self.active:
            self.draw_interaction_hint()

    def draw_interaction_hint(self):
        if self.player.closest_interactable:
            obj, text = self.player.closest_interactable
            obj_rect_on_screen = self.game.camera.apply(obj)
            text_surf = self.font.render(text, True, YELLOW)
            bg_rect = text_surf.get_rect(center=(obj_rect_on_screen.centerx, obj_rect_on_screen.top - 20))
            pg.draw.rect(self.display_surface, BLACK, bg_rect.inflate(10, 6))
            self.display_surface.blit(text_surf, bg_rect)

    def _draw_slot(self, x, y, item_name, count, selected=False):
        # Рисуем фон
        self.display_surface.blit(self.slot_bg, (x, y))
        
        # Если слот выбран - рисуем рамку
        if selected:
            pg.draw.rect(self.display_surface, YELLOW, (x, y, INVENTORY_SLOT_SIZE, INVENTORY_SLOT_SIZE), 3)

        # Рисуем иконку
        if (count > 0 or item_name in INVENTORY_TOOLS) and item_name in self.game.item_images:
             # Инструменты рисуем всегда, ресурсы только если count > 0
             if count > 0 or item_name in INVENTORY_TOOLS:
                item_image = self.game.item_images[item_name]
                item_rect = item_image.get_rect(center=(x + INVENTORY_SLOT_SIZE / 2, y + INVENTORY_SLOT_SIZE / 2))
                self.display_surface.blit(item_image, item_rect)

        # Рисуем количество (только если больше 0)
        if count > 0:
            count_surf = self.font.render(str(count), True, WHITE)
            count_rect = count_surf.get_rect(bottomright=(x + INVENTORY_SLOT_SIZE - 5, y + INVENTORY_SLOT_SIZE - 5))
            self.display_surface.blit(count_surf, count_rect)