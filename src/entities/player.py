import pygame as pg
from src.core.settings import *

class Player(pg.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game # доступ к self.game.smooth_scaling
        self.groups = self.game.all_sprites, self.game.player_group
        pg.sprite.Sprite.__init__(self, self.groups)

        self.inventory = {
            'branch': 0, 'can': 0, 'metal': 0, 'cloth': 0,
            'stone': 0, 'fiber': 0, 'apple': 0, 'water': 0, 
            'medkit': 0,
            'spear': 0, 'torch': 0, 'axe': 0, 'shank': 0
        }

        self.health = PLAYER_MAX_HEALTH
        self.hunger = PLAYER_MAX_HUNGER
        self.thirst = PLAYER_MAX_THIRST
        self.alive = True
        self.closest_interactable = None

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
        
        self.hitbox = pg.Rect(0, 0, TILE_SIZE * 0.6, TILE_SIZE * 0.6) 
        self.hitbox.center = self.pos
        self.rect.center = self.hitbox.center
        self.interaction_rect = self.hitbox.inflate(20, 20) 
        self.rect.center = self.hitbox.center

    def _load_animations(self):
        path = 'assets/graphics/player/player_spritesheet.png'
        try:
            spritesheet = pg.image.load(path).convert_alpha()
        except pg.error:
            spritesheet = pg.Surface((192, 64))
            spritesheet.fill(RED)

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
                
                if self.game.smooth_scaling:
                    scaled_frame = pg.transform.smoothscale(rotated_frame, (target_size, target_size))
                else:
                    scaled_frame = pg.transform.scale(rotated_frame, (target_size, target_size))
                    
                animations[direction]['idle'].append(scaled_frame)
            
            for frame in walk_up_frames:
                rotated_frame = pg.transform.rotate(frame, angle)
                
                if self.game.smooth_scaling:
                    scaled_frame = pg.transform.smoothscale(rotated_frame, (target_size, target_size))
                else:
                    scaled_frame = pg.transform.scale(rotated_frame, (target_size, target_size))
                    
                animations[direction]['walk'].append(scaled_frame)
        
        return animations

    def _get_status_and_direction(self):
        if self.vel.magnitude() == 0:
            self.status = 'idle'
        else:
            self.status = 'walk'

        if self.vel.magnitude() > 0:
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
        animation_frames = self.animations[self.direction][self.status]
        
        now = pg.time.get_ticks()
        if now - self.last_update_time > 1000 / self.animation_speed:
            self.last_update_time = now
            self.frame_index = (self.frame_index + 1) % len(animation_frames)
            self.image = animation_frames[self.frame_index]
            self.rect = self.image.get_rect(center = self.hitbox.center)

    def get_keys(self):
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

    def check_collisions(self):
        self.pos.x += self.vel.x * PLAYER_SPEED * self.game.dt
        self.hitbox.centerx = round(self.pos.x)
        
        colliding_walls = pg.sprite.spritecollide(self, self.game.walls, False, lambda player, wall: player.hitbox.colliderect(wall.rect))
        if colliding_walls:
            wall = colliding_walls[0] 
            if self.vel.x > 0: 
                self.hitbox.right = wall.rect.left
            if self.vel.x < 0: 
                self.hitbox.left = wall.rect.right
            self.pos.x = self.hitbox.centerx 

        self.pos.y += self.vel.y * PLAYER_SPEED * self.game.dt
        self.hitbox.centery = round(self.pos.y)

        colliding_walls = pg.sprite.spritecollide(self, self.game.walls, False, lambda player, wall: player.hitbox.colliderect(wall.rect))
        if colliding_walls:
            wall = colliding_walls[0]
            if self.vel.y > 0: 
                self.hitbox.bottom = wall.rect.top
            if self.vel.y < 0: 
                self.hitbox.top = wall.rect.bottom
            self.pos.y = self.hitbox.centery 

    def try_pickup_item(self):
        hits = pg.sprite.spritecollide(self, self.game.items, False, lambda player, item: player.hitbox.colliderect(item.rect))
        if hits:
            closest_item = hits[0] 
            if self.add_to_inventory(closest_item.item_type):
                closest_item.kill()

    def add_to_inventory(self, item_type):
        if item_type in self.inventory:
            if self.inventory[item_type] < MAX_ITEM_STACK:
                self.inventory[item_type] += 1
                print(f"Подобрано: {item_type}. Инвентарь: {self.inventory}")
                return True 
            else:
                print(f"Инвентарь полон для {item_type}.")
                return False 
        else:
            return False
        
    def interact(self):
        station_hits = pg.sprite.spritecollide(self, self.game.crafting_stations, False, lambda p, s: p.interaction_rect.colliderect(s.rect))
        if station_hits:
            self.game.toggle_crafting_menu(station_hits[0].type)
            return 

        node_hits = pg.sprite.spritecollide(self, self.game.resource_nodes, False, lambda p, n: p.interaction_rect.colliderect(n.rect))
        if node_hits:
            node = node_hits[0]
            node_info = RESOURCE_NODES[node.obj_type]
            required_tool = node_info['tool']

            if self.inventory.get(required_tool, 0) > 0:
                damage = node_info['damage_per_hit']
                if node.take_damage(damage):
                    for item_name, count in node_info['drops'].items():
                        for _ in range(count):
                            self.add_to_inventory(item_name)
            else:
                print(f"Нужен инструмент: {required_tool}")
            return

    def craft_item(self, recipe_name):
        if recipe_name in CRAFTING_RECIPES:
            recipe = CRAFTING_RECIPES[recipe_name]
            can_craft = all(self.inventory.get(item, 0) >= count for item, count in recipe['ingredients'].items())
            
            if can_craft:
                if self.inventory[recipe_name] + recipe['result_count'] <= MAX_ITEM_STACK:
                    for item, count in recipe['ingredients'].items():
                        self.inventory[item] -= count
                    
                    self.inventory[recipe_name] += recipe['result_count']
                    print(f"Создан: {recipe_name}")
                else:
                    print(f"Нет места для {recipe_name}.")

    # --- НОВАЯ ЛОГИКА ВЫЖИВАНИЯ ---
    def update_survival(self):
        if not self.alive: return

        self.hunger -= HUNGER_DECAY * self.game.dt
        self.thirst -= THIRST_DECAY * self.game.dt

        # Урон от голода/жажды
        if self.hunger <= 0 or self.thirst <= 0:
            self.health -= 5 * self.game.dt
            self.hunger = max(0, self.hunger)
            self.thirst = max(0, self.thirst)

        # Смерть
        if self.health <= 0:
            self.health = 0
            self.alive = False
            self.game.game_over()

    # --- НОВАЯ ЛОГИКА ПОДСКАЗОК ---
    def check_interaction_hints(self):
        self.closest_interactable = None
        
        # 1. Предметы
        item_hits = pg.sprite.spritecollide(self, self.game.items, False, lambda p, i: p.interaction_rect.colliderect(i.rect))
        if item_hits:
            self.closest_interactable = (item_hits[0], "F: Подобрать")
            return

        # 2. Верстаки
        station_hits = pg.sprite.spritecollide(self, self.game.crafting_stations, False, lambda p, s: p.interaction_rect.colliderect(s.rect))
        if station_hits:
            self.closest_interactable = (station_hits[0], "E: Верстак")
            return

        # 3. Ресурсы (деревья и т.д.)
        node_hits = pg.sprite.spritecollide(self, self.game.resource_nodes, False, lambda p, n: p.interaction_rect.colliderect(n.rect))
        if node_hits:
            node = node_hits[0]
            required_tool = RESOURCE_NODES[node.obj_type]['tool']
            
            # Если есть инструмент - подсказка добыть, если нет - что нужно
            if self.inventory.get(required_tool, 0) > 0:
                self.closest_interactable = (node, f"E: Добыть ({required_tool})")
            else:
                self.closest_interactable = (node, f"Нужен: {required_tool}")
            return

    def update(self):
        if not self.alive: return
        
        self.get_keys()
        self._get_status_and_direction()
        self.check_collisions()
        
        self.interaction_rect.center = self.hitbox.center

        # Обновляем выживание и ищем подсказки
        self.update_survival()
        self.check_interaction_hints()

        self._animate()
        self.rect.center = self.hitbox.center

    def consume_item(self, item_name):
        # Проверяем, съедобен ли предмет и есть ли он
        if item_name in CONSUMABLES and self.inventory.get(item_name, 0) > 0:
            effects = CONSUMABLES[item_name]
            
            # Применяем эффекты
            self.health = min(PLAYER_MAX_HEALTH, self.health + effects.get('health', 0))
            self.hunger = min(PLAYER_MAX_HUNGER, self.hunger + effects.get('hunger', 0))
            self.thirst = min(PLAYER_MAX_THIRST, self.thirst + effects.get('thirst', 0))
            
            # Убираем 1 предмет
            self.inventory[item_name] -= 1
            print(f"Скушано: {item_name}. Эффекты: {effects}")
            return True
        return False