import random

import pygame

# Inicjalizacja Pygame
pygame.init()

# Stałe gry
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Kolory
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 30
        self.speed = 5
        self.health = 3
        
    def move_left(self):
        if self.x > 0:
            self.x -= self.speed
            
    def move_right(self):
        if self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed
            
    def draw(self, screen):
        # Rysowanie statku gracza
        pygame.draw.rect(screen, GREEN, (self.x, self.y, self.width, self.height))
        pygame.draw.polygon(screen, GREEN, [(self.x + self.width//2, self.y - 10), 
                                          (self.x + 5, self.y), 
                                          (self.x + self.width - 5, self.y)])
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 30
        self.speed = 1
        self.direction = 1
        
    def move(self):
        self.x += self.speed * self.direction
        
    def change_direction(self):
        self.direction *= -1
        self.y += 20
        
    def draw(self, screen):
        # Rysowanie wroga
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))
        pygame.draw.polygon(screen, RED, [(self.x + self.width//2, self.y + self.height), 
                                        (self.x + 5, self.y + self.height - 10), 
                                        (self.x + self.width - 5, self.y + self.height - 10)])
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Bullet:
    def __init__(self, x, y, direction):
        self.x = x
        self.y = y
        self.width = 4
        self.height = 10
        self.speed = 7
        self.direction = direction  # 1 dla gracza, -1 dla wrogów
        
    def move(self):
        self.y -= self.speed * self.direction
        
    def draw(self, screen):
        color = YELLOW if self.direction == 1 else RED
        pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height))
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
        
    def is_off_screen(self):
        return self.y < 0 or self.y > SCREEN_HEIGHT

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Invaders")
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_state = "menu"  # menu, playing, game_over
        
        # Gracz
        self.player = Player(SCREEN_WIDTH // 2 - 25, SCREEN_HEIGHT - 50)
        
        # Wrogowie
        self.enemies = []
        self.create_enemies()
        
        # Pociski
        self.player_bullets = []
        self.enemy_bullets = []
        
        # Stan gry
        self.score = 0
        self.level = 1
        self.enemy_move_timer = 0
        self.enemy_shoot_timer = 0
        
        # Font
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
    def create_enemies(self):
        self.enemies = []
        rows = 5
        cols = 10
        start_x = 50
        start_y = 50
        spacing_x = 70
        spacing_y = 50
        
        for row in range(rows):
            for col in range(cols):
                x = start_x + col * spacing_x
                y = start_y + row * spacing_y
                self.enemies.append(Enemy(x, y))
                
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if self.game_state == "menu":
                    if event.key == pygame.K_SPACE:
                        self.game_state = "playing"
                        self.reset_game()
                elif self.game_state == "game_over":
                    if event.key == pygame.K_SPACE:
                        self.game_state = "menu"
                elif self.game_state == "playing":
                    if event.key == pygame.K_SPACE:
                        # Strzał gracza
                        bullet = Bullet(self.player.x + self.player.width//2 - 2, 
                                      self.player.y, 1)
                        self.player_bullets.append(bullet)
                        
    def update(self):
        if self.game_state != "playing":
            return
            
        keys = pygame.key.get_pressed()
        
        # Ruch gracza
        if keys[pygame.K_LEFT]:
            self.player.move_left()
        if keys[pygame.K_RIGHT]:
            self.player.move_right()
            
        # Ruch wrogów
        self.enemy_move_timer += 1
        if self.enemy_move_timer >= 30:  # Ruch co 30 klatek
            self.enemy_move_timer = 0
            should_change_direction = False
            
            for enemy in self.enemies:
                enemy.move()
                if enemy.x <= 0 or enemy.x >= SCREEN_WIDTH - enemy.width:
                    should_change_direction = True
                    
            if should_change_direction:
                for enemy in self.enemies:
                    enemy.change_direction()
                    
        # Strzały wrogów
        self.enemy_shoot_timer += 1
        if self.enemy_shoot_timer >= 60:  # Strzał co 60 klatek
            self.enemy_shoot_timer = 0
            if self.enemies:
                shooting_enemy = random.choice(self.enemies)
                bullet = Bullet(shooting_enemy.x + shooting_enemy.width//2 - 2,
                              shooting_enemy.y + shooting_enemy.height, -1)
                self.enemy_bullets.append(bullet)
                
        # Ruch pocisków gracza
        for bullet in self.player_bullets[:]:
            bullet.move()
            if bullet.is_off_screen():
                self.player_bullets.remove(bullet)
                
        # Ruch pocisków wrogów
        for bullet in self.enemy_bullets[:]:
            bullet.move()
            if bullet.is_off_screen():
                self.enemy_bullets.remove(bullet)
                
        # Kolizje pocisków gracza z wrogami
        for bullet in self.player_bullets[:]:
            for enemy in self.enemies[:]:
                if bullet.get_rect().colliderect(enemy.get_rect()):
                    self.player_bullets.remove(bullet)
                    self.enemies.remove(enemy)
                    self.score += 10
                    break
                    
        # Kolizje pocisków wrogów z graczem
        for bullet in self.enemy_bullets[:]:
            if bullet.get_rect().colliderect(self.player.get_rect()):
                self.enemy_bullets.remove(bullet)
                self.player.health -= 1
                if self.player.health <= 0:
                    self.game_state = "game_over"
                    
        # Sprawdzenie wygranej
        if not self.enemies:
            self.level += 1
            self.create_enemies()
            # Zwiększenie prędkości wrogów
            for enemy in self.enemies:
                enemy.speed += 0.5
                
        # Sprawdzenie przegranej (wrogowie dotarli do gracza)
        for enemy in self.enemies:
            if enemy.y >= self.player.y - 20:
                self.game_state = "game_over"
                
    def draw(self):
        self.screen.fill(BLACK)
        
        if self.game_state == "menu":
            self.draw_menu()
        elif self.game_state == "playing":
            self.draw_game()
        elif self.game_state == "game_over":
            self.draw_game_over()
            
        pygame.display.flip()
        
    def draw_menu(self):
        title = self.font.render("SPACE INVADERS", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        self.screen.blit(title, title_rect)
        
        instruction = self.small_font.render("Naciśnij SPACJĘ aby rozpocząć", True, WHITE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))
        self.screen.blit(instruction, instruction_rect)
        
        controls = self.small_font.render("Sterowanie: ← → (ruch), SPACJA (strzał)", True, WHITE)
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50))
        self.screen.blit(controls, controls_rect)
        
    def draw_game(self):
        # Rysowanie gracza
        self.player.draw(self.screen)
        
        # Rysowanie wrogów
        for enemy in self.enemies:
            enemy.draw(self.screen)
            
        # Rysowanie pocisków
        for bullet in self.player_bullets:
            bullet.draw(self.screen)
        for bullet in self.enemy_bullets:
            bullet.draw(self.screen)
            
        # Rysowanie UI
        score_text = self.small_font.render(f"Punkty: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        level_text = self.small_font.render(f"Poziom: {self.level}", True, WHITE)
        self.screen.blit(level_text, (10, 35))
        
        health_text = self.small_font.render(f"Życie: {self.player.health}", True, WHITE)
        self.screen.blit(health_text, (10, 60))
        
    def draw_game_over(self):
        game_over_text = self.font.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        self.screen.blit(game_over_text, game_over_rect)
        
        score_text = self.font.render(f"Wynik: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(score_text, score_rect)
        
        instruction = self.small_font.render("Naciśnij SPACJĘ aby wrócić do menu", True, WHITE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50))
        self.screen.blit(instruction, instruction_rect)
        
    def reset_game(self):
        self.player = Player(SCREEN_WIDTH // 2 - 25, SCREEN_HEIGHT - 50)
        self.create_enemies()
        self.player_bullets = []
        self.enemy_bullets = []
        self.score = 0
        self.level = 1
        self.enemy_move_timer = 0
        self.enemy_shoot_timer = 0
        
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
