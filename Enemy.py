import time
import numpy as np
import random
import pygame

health_bar_surface = pygame.Surface((100, 100))

class enemy:
    def __init__(self, damage, health, speed, size, x, y, animation_list, attack_rate, animation_rate, enemy_list, enemies_killed):
        self.damage = damage
        self.health = health
        self.max_health = health
        self.speed = speed
        self.size = size
        self.type = "enemy"
        self.x = x
        self.y= y
        self.on_screen_x, self.on_screen_x = -5, -5
        self.distance = 0
        self.animation_list = animation_list
        self.current_animation_index = 0
        self.last_animation_update = time.monotonic()
        self.animation_rate = animation_rate
        self.last_attack_time = time.monotonic()
        self.attack_rate = attack_rate
        self.texture = self.animation_list[self.current_animation_index]
        health_bar_surface = pygame.Surface((self.texture.shape[0], self.animation_list[self.current_animation_index].shape[1] // 2))
        pygame.draw.rect(health_bar_surface, (255, 0, 0), pygame.Rect(0, 0, self.texture.shape[0], self.animation_list[self.current_animation_index].shape[1] / 2))
        single_health_percent = self.texture.shape[0] / self.max_health
        pygame.draw.rect(health_bar_surface, (int(255 * (self.max_health / (150 + 2 * enemies_killed))), 255, 0), pygame.Rect(0, 0, single_health_percent * self.health, self.animation_list[self.current_animation_index].shape[1] / 2))
        self.health_bar_array = pygame.surfarray.array3d(health_bar_surface)
        self.texture = np.hstack((self.health_bar_array, self.animation_list[self.current_animation_index]))
        enemy_list.append(self)

    def update_animation(self):
        if time.monotonic() - self.animation_rate > self.last_animation_update:
            self.last_animation_update = time.monotonic()
            self.current_animation_index = (self.current_animation_index + 1) % len(self.animation_list)
            health_bar_height = self.animation_list[self.current_animation_index].shape[1] // 2
            self.texture[:, health_bar_height:] = self.animation_list[self.current_animation_index]

    def attack(self, player):
        if np.sqrt((self.x - player.xPos) ** 2 + (self.y - player.yPos) ** 2) < 0.5:
            if time.monotonic() > self.last_attack_time + self.attack_rate:
                self.last_attack_time = time.monotonic()
                player.take_damage(self.damage)

    def take_damage(self, damage, enemy_list, on_screen_objects, enemies_killed):
        self.health -= damage
        health_bar_surface = pygame.Surface((self.texture.shape[0], self.animation_list[self.current_animation_index].shape[1] // 2))
        pygame.draw.rect(health_bar_surface, (255, 0, 0), pygame.Rect(0, 0, self.texture.shape[0], self.animation_list[self.current_animation_index].shape[1] / 2))
        single_health_percent = self.texture.shape[0] / self.max_health
        pygame.draw.rect(health_bar_surface, (int(255 * (self.max_health / (150 + 2 * enemies_killed[0]))), 255, 0), pygame.Rect(0, 0, single_health_percent * self.health, self.animation_list[self.current_animation_index].shape[1] / 2))
        self.health_bar_array = pygame.surfarray.array3d(health_bar_surface)
        health_bar_height = self.animation_list[self.current_animation_index].shape[1] // 2
        self.texture[:, :health_bar_height] = self.health_bar_array
        if self.health <= 0:
            enemy_list.remove(self)
            on_screen_objects.remove(self)
            enemies_killed[0] += 1

    def move(self, player, world_map):
        player_distance = np.sqrt((self.x - player.xPos) ** 2 + (self.y - player.yPos) ** 2)
        ray_angle = np.arctan2(player.yPos - self.y, player.xPos - self.x)
        sin, cos = np.sin(ray_angle), np.cos(ray_angle) #saves the sin and cosine values of ray_angle so they dont have be constatnly recalculated
        if sin == 0:
            sin = 1e-6 #prevents any divisions by 0 that could occur
        elif cos == 0:
            cos = 1e-6 #prevents any divisions by 0 that could occur
        mapX, mapY = int(self.x), int(self.y) #saves the int of x and y to prevent recalculation, increasing efficiency
        tile_dist_x, tile_dist_y = abs(1 / cos), abs(1 / sin) #calculates how much distance a ray must cross to travel over one tile of space in x or y
        if cos > 0: #if ray is to the right
            step_x = 1 #step to the right
            side_dist_x = (mapX + 1 - self.x) * tile_dist_x #calculates distance of enemy from grid boundary
        else:
            step_x = -1 #step to the left
            side_dist_x = (self.x - mapX) * tile_dist_x #calculates distance of enemy from grid boundary
        if sin > 0: #if ray is pointing down the map
            step_y = 1 #step down
            side_dist_y = (mapY + 1 - self.y) * tile_dist_y #calculates distance of enemy from grid boundary
        else:
            step_y = -1 #step up
            side_dist_y = (self.y - mapY) * tile_dist_y #calculates distance of enemy form grid boundary
        clear_path = False
        side = 0
        while True: #repeats until a wall is found
            if side == 0: #if last step was x
               distance = abs((mapX - self.x + (1 - step_x) / 2) / cos) #calculates shortest distance from enemy to wall
            else:
               distance = abs((mapY - self.y + (1 - step_y) / 2) / sin) #calculates shortest distance from enemy to wall
            if distance >= player_distance:
                clear_path = True
                break
            if not world_map[mapX][mapY] == 0:
                break
            if side_dist_x < side_dist_y: #checks which grid boundary is closer
                side_dist_x += tile_dist_x #goes to next vertical boundary
                mapX += step_x #moves 1 tile left or right
                side = 0 #remebers last step was in x
            else: #if horizontal boundary is closer
                side_dist_y += tile_dist_y #goes to next horizontal boundary
                mapY += step_y #moves 1 tile up or down
                side = 1 #remebers last step was in y
        self.distance = np.sqrt((self.x - player.xPos) ** 2 + (self.y - player.yPos) ** 2)
        if clear_path and self.distance > 0.5:
            self.x += ((player.xPos - self.x) / player_distance) * self.speed
            self.y += ((player.yPos - self.y) / player_distance) * self.speed

def manage_enemy_count(enemy_list, enemies_killed, object_list, world_map, texture_dict):
    probability_of_spawn = np.exp(-2 * len(enemy_list))
    if random.random() <= probability_of_spawn:
        damage = 5 + random.randint(-3, 6 + enemies_killed)
        health = 100 + enemies_killed + random.randint(-50, 50 + enemies_killed)
        speed = 0.01 + (0.0001 * enemies_killed) + random.uniform(-0.0099, 0.01)
        size = random.uniform(0.1, 0.8)
        x, y = random.randint(1, len(world_map) - 2) + 0.5, random.randint(1, len(world_map[0]) - 2) + 0.5
        animation_list = texture_dict["Happy_guy"]
        attack_rate = 1 + random.randint(0, 2)
        animation_rate = size / 5
        object_list.append(enemy(damage, health, speed, size, x, y, animation_list, attack_rate, animation_rate, enemy_list, enemies_killed))