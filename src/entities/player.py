# src/entities/player.py

import pygame as pg
from src.core.settings import *

class Player(pg.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.groups = self.game.all_sprites, self.game.player_group
        pg.sprite.Sprite.__init__(self, self.groups)

        # --- ИЗМЕНЕНИЕ: Расширяем инвентарь новыми предметами ---
        self.inventory = {
            'branch': 0, 'can': 0, 'metal': 0, 'cloth': 0,
            'spear': 0, 'torch': 0
        }

        self.animations = self._load_animations()
        
        self.status = 'idle'
        self.direction = 'up'
        self.frame_index = 0
        self.animation_speed = 8
        self.last_update_time = pg.time.get_ticks()

        self.image = self.animations[self.direction][self.status][self.frame_index]
        self.rect = self.image.get_rect()
        
        self.pos = pg.math.Vector2(x, y)
        self.vel = pg.math.Vector2(0, 0)
        
        self.hitbox = pg.Rect(0, 0, TILE_SIZE * 0.6, TILE_SIZE * 0.6) # Сделал хитбокс чуть меньше для удобства
        self.hitbox.center = self.pos
        self.rect.center = self.hitbox.center

        self.interaction_rect = self.hitbox.inflate(20, 20) 
        self.rect.center = self.hitbox.center

    def _load_animations(self):
        spritesheet = pg.image.load('assets/graphics/player/player_spritesheet.png').convert_alpha()
        frame_width = spritesheet.get_width() // 3
        frame_height = spritesheet.get_height()

        idle_up_frames = [spritesheet.subsurface((0, 0, frame_width, frame_height))]
        walk_up_frames = [
            spritesheet.subsurface((frame_width, 0, frame_width, frame_height)),
            spritesheet.subsurface((frame_width * 2, 0, frame_width, frame_height))
        ]

        animations = {}
        directions = {
            'up': 0, 'up-right': -45, 'right': -90, 'down-right': -135,
            'down': 180, 'down-left': 135, 'left': 90, 'up-left': 45
        }
        
        for direction, angle in directions.items():
            animations[direction] = {'idle': [], 'walk': []}
            is_diagonal = '-' in direction
            target_size = TILE_SIZE
            if is_diagonal:
                target_size = int(TILE_SIZE * DIAGONAL_SCALE_FACTOR)

            for frame in idle_up_frames:
                rotated_frame = pg.transform.rotate(frame, angle)
                scaled_frame = pg.transform.scale(rotated_frame, (target_size, target_size))
                animations[direction]['idle'].append(scaled_frame)
            
            for frame in walk_up_frames:
                rotated_frame = pg.transform.rotate(frame, angle)
                scaled_frame = pg.transform.scale(rotated_frame, (target_size, target_size))
                animations[direction]['walk'].append(scaled_frame)
        
        return animations

    def _get_status_and_direction(self):
        # Логика остается прежней
        if self.vel.magnitude() == 0:
            self.status = 'idle'
        else:
            self.status = 'walk'

        if self.vel.magnitude() > 0:
            # Сбрасываем направление, если нет движения по Y, чтобы 'right'/'left' работали
            if self.vel.y == 0:
                self.direction = ''

            if self.vel.y < 0:
                self.direction = 'up'
            elif self.vel.y > 0:
                self.direction = 'down'
            
            if self.vel.x > 0:
                if self.direction == 'up': self.direction = 'up-right'
                elif self.direction == 'down': self.direction = 'down-right'
                else: self.direction = 'right'
            elif self.vel.x < 0:
                if self.direction == 'up': self.direction = 'up-left'
                elif self.direction == 'down': self.direction = 'down-left'
                else: self.direction = 'left'

    def _animate(self):
        # Логика остается прежней
        animation_frames = self.animations[self.direction][self.status]
        
        now = pg.time.get_ticks()
        if now - self.last_update_time > 1000 / self.animation_speed:
            self.last_update_time = now
            self.frame_index = (self.frame_index + 1) % len(animation_frames)
            self.image = animation_frames[self.frame_index]
            self.rect = self.image.get_rect(center = self.hitbox.center)

    def get_keys(self):
        # Логика остается прежней
        self.vel = pg.math.Vector2(0, 0)
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT] or keys[pg.K_a]:
            self.vel.x = -1
        if keys[pg.K_RIGHT] or keys[pg.K_d]:
            self.vel.x = 1
        if keys[pg.K_UP] or keys[pg.K_w]:
            self.vel.y = -1
        if keys[pg.K_DOWN] or keys[pg.K_s]:
            self.vel.y = 1
            
        if self.vel.magnitude() > 0:
            self.vel = self.vel.normalize()

    # --- ЗНАЧИТЕЛЬНОЕ ИЗМЕНЕНИЕ: Новая функция коллизий ---
    def check_collisions(self):
        # Двигаем по X
        self.pos.x += self.vel.x * PLAYER_SPEED * self.game.dt
        self.hitbox.centerx = round(self.pos.x)
        
        # Проверяем столкновения по X
        colliding_walls = pg.sprite.spritecollide(self, self.game.walls, False, lambda player, wall: player.hitbox.colliderect(wall.rect))
        if colliding_walls:
            wall = colliding_walls[0] # Берем первую стену, с которой столкнулись
            if self.vel.x > 0: # Шли вправо
                self.hitbox.right = wall.rect.left
            if self.vel.x < 0: # Шли влево
                self.hitbox.left = wall.rect.right
            self.pos.x = self.hitbox.centerx # Синхронизируем pos после коррекции

        # Двигаем по Y
        self.pos.y += self.vel.y * PLAYER_SPEED * self.game.dt
        self.hitbox.centery = round(self.pos.y)

        # Проверяем столкновения по Y
        colliding_walls = pg.sprite.spritecollide(self, self.game.walls, False, lambda player, wall: player.hitbox.colliderect(wall.rect))
        if colliding_walls:
            wall = colliding_walls[0]
            if self.vel.y > 0: # Шли вниз
                self.hitbox.bottom = wall.rect.top
            if self.vel.y < 0: # Шли вверх
                self.hitbox.top = wall.rect.bottom
            self.pos.y = self.hitbox.centery # Синхронизируем pos после коррекции

    # --- НОВЫЙ МЕТОД: Попытка подобрать предмет ---
    def try_pickup_item(self):
        # Ищем все предметы, с которыми соприкасается хитбокс игрока
        hits = pg.sprite.spritecollide(self, self.game.items, False, lambda player, item: player.hitbox.colliderect(item.rect))
        if hits:
            # Берем первый предмет из списка столкновений
            closest_item = hits[0] 
            
            # Пытаемся добавить предмет в инвентарь
            if self.add_to_inventory(closest_item.item_type):
                # Если добавление прошло успешно, удаляем предмет с карты
                closest_item.kill()

    def update(self):
        self.get_keys()
        self._get_status_and_direction()
        
        self.check_collisions()
        
        # --- НОВОЕ: Обновляем позицию зоны взаимодействия вместе с игроком ---
        self.interaction_rect.center = self.hitbox.center

        self._animate()
        self.rect.center = self.hitbox.center
    
    # --- ИЗМЕНЕНИЕ: Метод теперь возвращает True/False и проверяет лимит ---
    def add_to_inventory(self, item_type):
        if item_type in self.inventory:
            # Проверяем, не переполнен ли стак
            if self.inventory[item_type] < MAX_ITEM_STACK:
                self.inventory[item_type] += 1
                print(f"Подобрано: {item_type}. Всего в инвентаре: {self.inventory}")
                return True # Предмет успешно подобран
            else:
                print(f"Не удалось подобрать {item_type}. Инвентарь полон.")
                return False # Не удалось подобрать
        else:
            print(f"Попытка подобрать неизвестный предмет: {item_type}")
            return False
        
    def interact(self):
        # --- ИЗМЕНЕНИЕ: Используем interaction_rect для проверки ---
        # Мы больше не используем spritecollide, а проверяем вручную для большей гибкости
        
        interaction_target = None
        for station in self.game.crafting_stations:
            if self.interaction_rect.colliderect(station.rect):
                interaction_target = station
                break # Нашли первый объект для взаимодействия

        if interaction_target:
            print(f"Взаимодействие с верстаком типа: {interaction_target.type}")
            self.craft_menu(interaction_target.type)
        else:
            print("Не с чем взаимодействовать.")
    # --- НОВЫЙ МЕТОД: Открытие меню крафта (пока в консоли) ---
    def craft_menu(self, station_type):
        print(f"\n--- Меню крафта ({station_type}) ---")
        available_recipes = []
        for recipe_name, recipe_data in CRAFTING_RECIPES.items():
            if recipe_data['station'] == station_type:
                # Проверяем, хватает ли ресурсов
                can_craft = True
                for item, count in recipe_data['ingredients'].items():
                    if self.inventory.get(item, 0) < count:
                        can_craft = False
                        break
                
                print(f"Рецепт: {recipe_name.upper()} | Можно скрафтить: {'Да' if can_craft else 'Нет (не хватает ресурсов)'}")
                if can_craft:
                    available_recipes.append(recipe_name)
        
        # --- ВРЕМЕННО: Автоматически крафтим первый доступный предмет ---
        if available_recipes:
            self.craft_item(available_recipes[0])

    # --- НОВЫЙ МЕТОД: Сам процесс крафта ---
    def craft_item(self, recipe_name):
        if recipe_name in CRAFTING_RECIPES:
            recipe = CRAFTING_RECIPES[recipe_name]
            
            # Проверяем ресурсы еще раз (на всякий случай)
            can_craft = True
            for item, count in recipe['ingredients'].items():
                if self.inventory.get(item, 0) < count:
                    can_craft = False
                    break
            
            if can_craft:
                # Забираем ингредиенты
                for item, count in recipe['ingredients'].items():
                    self.inventory[item] -= count
                
                # Добавляем результат
                self.inventory[recipe_name] += recipe['result_count']
                print(f"--- Создан предмет: {recipe_name.upper()} ---")
                print(f"Текущий инвентарь: {self.inventory}")
            else:
                print(f"Не удалось создать {recipe_name}: не хватает ресурсов.")
        else:
            print(f"Неизвестный рецепт: {recipe_name}")