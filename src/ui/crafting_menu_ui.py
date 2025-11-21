import pygame as pg
from src.core.settings import *
import os

class CraftingMenuUI:
    def __init__(self, game):
        self.game = game
        self.player = game.player
        self.display_surface = pg.display.get_surface()

        font_path = os.path.join('assets', 'fonts', UI_FONT)
        self.font = pg.font.Font(font_path, CRAFTING_FONT_SIZE)
        self.title_font = pg.font.Font(font_path, CRAFTING_TITLE_FONT_SIZE)

        bg_path = os.path.join('assets', 'graphics', 'ui', 'ui_crafting_bg.png')
        self.bg_surf = pg.image.load(bg_path).convert_alpha()
        self.bg_surf = pg.transform.scale(self.bg_surf, (CRAFTING_MENU_WIDTH, CRAFTING_MENU_HEIGHT))
        self.bg_rect = self.bg_surf.get_rect(center=(WIDTH / 2, HEIGHT / 2))

        selector_path = os.path.join('assets', 'graphics', 'ui', 'ui_crafting_selector.png')
        self.selector_surf = pg.image.load(selector_path).convert_alpha()
        self.selector_surf = pg.transform.scale(self.selector_surf, (20, CRAFTING_FONT_SIZE + 8))

        self.visible = False
        self.available_recipes = []
        self.selected_index = 0
        self.station_type = None

    def show(self, station_type):
        self.visible = True
        self.station_type = station_type
        self.selected_index = 0
        self._update_recipes()

    def hide(self):
        self.visible = False
        self.station_type = None

    def _update_recipes(self):
        self.available_recipes.clear()
        recipes_to_check = []
        
        if self.station_type == 'workbench':
            recipes_to_check = CRAFTING_RECIPES.items()
        elif self.station_type == 'hands':
            recipes_to_check = [ (name, data) for name, data in CRAFTING_RECIPES.items() if data['station'] == 'hands' ]
        
        for name, data in recipes_to_check:
            self.available_recipes.append({'name': name, 'data': data})
    
    def handle_input(self, event):
        if not self.visible:
            return

        # --- КЛАВИАТУРА ---
        if event.type == pg.KEYDOWN:
            if event.key in [pg.K_UP, pg.K_w]:
                self.selected_index = (self.selected_index - 1) % len(self.available_recipes)
            elif event.key in [pg.K_DOWN, pg.K_s]:
                self.selected_index = (self.selected_index + 1) % len(self.available_recipes)
            elif event.key in [pg.K_RETURN, pg.K_SPACE]:
                self.craft_selected()
            elif event.key in [pg.K_c, pg.K_e, pg.K_ESCAPE]:
                self.game.toggle_crafting_menu()

        # --- МЫШЬ ---
        # Проверяем наведение
        if event.type == pg.MOUSEMOTION:
            mouse_pos = pg.mouse.get_pos()
            y_offset = 80
            # Пробегаем по всем рецептам и смотрим, попала ли мышь
            for index, recipe in enumerate(self.available_recipes):
                # Примерные координаты строки рецепта
                item_y = self.bg_rect.top + y_offset
                rect = pg.Rect(self.bg_rect.left + 30, item_y, 300, 30) # Зона клика
                
                if rect.collidepoint(mouse_pos):
                    self.selected_index = index
                
                y_offset += 40

        # Проверяем клик
        if event.type == pg.MOUSEBUTTONDOWN:
            if event.button == 1: # ЛКМ
                # Если мы уже выбрали предмет наведением, клик просто крафтит
                # Можно добавить доп. проверку коллизии, но пока оставим так для отзывчивости
                self.craft_selected()

    def craft_selected(self):
        if self.available_recipes:
            recipe_name = self.available_recipes[self.selected_index]['name']
            self.player.craft_item(recipe_name)
    
    def draw(self):
        if not self.visible:
            return

        self.display_surface.blit(self.bg_surf, self.bg_rect)

        title_text = f"КРАФТ ({'Верстак' if self.station_type == 'workbench' else 'Руками'})"
        title_surf = self.title_font.render(title_text, True, WHITE)
        title_rect = title_surf.get_rect(midtop=self.bg_rect.midtop + pg.math.Vector2(0, 20))
        self.display_surface.blit(title_surf, title_rect)

        y_offset = 80
        for index, recipe in enumerate(self.available_recipes):
            recipe_name = recipe['name']
            recipe_data = recipe['data']
            
            can_craft = True
            for item, count in recipe_data['ingredients'].items():
                if self.player.inventory.get(item, 0) < count:
                    can_craft = False
                    break
            
            text_color = WHITE if can_craft else (150, 150, 150)
            
            item_surf = self.font.render(recipe_name.upper(), True, text_color)
            item_rect = item_surf.get_rect(topleft=self.bg_rect.topleft + pg.math.Vector2(30, y_offset))
            self.display_surface.blit(item_surf, item_rect)
            
            x_ingredient_offset = 150
            for item, count in recipe_data['ingredients'].items():
                ing_text = f"{item}: {count}"
                ing_surf = self.font.render(ing_text, True, text_color)
                ing_rect = ing_surf.get_rect(topleft=item_rect.topleft + pg.math.Vector2(x_ingredient_offset, 0))
                self.display_surface.blit(ing_surf, ing_rect)
                x_ingredient_offset += 100

            if index == self.selected_index:
                selector_rect = self.selector_surf.get_rect(centery=item_rect.centery, left=item_rect.left - 20)
                self.display_surface.blit(self.selector_surf, selector_rect)

            y_offset += 40