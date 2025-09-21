# Space Invaders - Retro Game
# Uruchomienie: python space_invaders_retro.py
# Wymagania: pip install pygame
# Autor: AI Assistant - Nostalgiczny hołd dla klasycznych Space Invaders

import pygame
import random
import math
import numpy as np

# Inicjalizacja Pygame
pygame.init()

# Stałe gry
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Kolory w stylu lat 80-tych (neonowe)
NEON_PINK = (255, 20, 147)
CYBER_CYAN = (0, 255, 255)
ELECTRIC_BLUE = (0, 100, 255)
NEON_GREEN = (57, 255, 20)
HOT_PINK = (255, 105, 180)
ELECTRIC_PURPLE = (191, 0, 255)
NEON_YELLOW = (255, 255, 0)
DARK_BLUE = (0, 0, 50)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Rozmiary obiektów
PLAYER_WIDTH = 50
PLAYER_HEIGHT = 30
ENEMY_WIDTH = 40
ENEMY_HEIGHT = 30
BULLET_WIDTH = 4
BULLET_HEIGHT = 10
POWERUP_SIZE = 25

# Prędkości
PLAYER_SPEED = 5
BULLET_SPEED = 7
ENEMY_SPEED_BASE = 1
POWERUP_SPEED = 2

# Inicjalizacja ekranu
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Invaders - Retro Edition")
clock = pygame.time.Clock()

# Inicjalizacja dźwięków
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

def generate_tone(frequency, duration, volume=0.1):
    """Generuje prosty ton sinusoidalny"""
    sample_rate = 22050
    frames = int(duration * sample_rate)
    arr = np.zeros((frames, 2))
    
    for i in range(frames):
        wave = volume * np.sin(2 * np.pi * frequency * i / sample_rate)
        arr[i] = [wave, wave]
    
    sound = pygame.sndarray.make_sound((arr * 32767).astype(np.int16))
    return sound

# Generowanie dźwięków
shoot_sound = generate_tone(800, 0.1, 0.3)
explosion_sound = generate_tone(200, 0.3, 0.4)
powerup_sound = generate_tone(1000, 0.2, 0.3)
player_hit_sound = generate_tone(150, 0.5, 0.5)

class Particle:
    """Klasa reprezentująca cząsteczkę efektu wybuchu"""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-5, 5)
        self.color = color
        self.life = 30
        self.max_life = 30
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.vx *= 0.98
        self.vy *= 0.98
        
    def draw(self, screen):
        if self.life > 0:
            alpha = int(255 * (self.life / self.max_life))
            color = (*self.color, alpha)
            size = max(1, int(3 * (self.life / self.max_life)))
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)
            
    def is_alive(self):
        return self.life > 0

class Explosion:
    """Klasa reprezentująca efekt wybuchu"""
    def __init__(self, x, y, color):
        self.particles = []
        for _ in range(15):
            self.particles.append(Particle(x, y, color))
            
    def update(self):
        for particle in self.particles[:]:
            particle.update()
            if not particle.is_alive():
                self.particles.remove(particle)
                
    def draw(self, screen):
        for particle in self.particles:
            particle.draw(screen)
            
    def is_finished(self):
        return len(self.particles) == 0

class Player:
    """Klasa reprezentująca gracza"""
    def __init__(self):
        self.x = SCREEN_WIDTH // 2 - PLAYER_WIDTH // 2
        self.y = SCREEN_HEIGHT - PLAYER_HEIGHT - 20
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.speed = PLAYER_SPEED
        self.shoot_cooldown = 0
        self.rapid_fire_level = 0  # Poziom rapid fire (0-3)
        self.rapid_fire_timer = 0
        
    def update(self, keys):
        # Poruszanie się
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed
            
        # Aktualizacja cooldown strzału
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
            
        # Aktualizacja rapid fire
        if self.rapid_fire_level > 0:
            self.rapid_fire_timer -= 1
            if self.rapid_fire_timer <= 0:
                self.rapid_fire_level = 0
                
    def shoot(self):
        # Szybkość strzelania zależy od poziomu rapid fire
        base_cooldown = 20
        rapid_fire_bonus = self.rapid_fire_level * 5  # Każdy poziom zmniejsza cooldown o 5
        cooldown_time = max(5, base_cooldown - rapid_fire_bonus)
        
        if self.shoot_cooldown <= 0:
            self.shoot_cooldown = cooldown_time
            shoot_sound.play()
            return Bullet(self.x + self.width // 2, self.y, -BULLET_SPEED, NEON_GREEN)
        return None
        
    def draw(self, screen):
        # Rysowanie statku gracza w stylu retro
        points = [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width // 4, self.y + self.height - 5),
            (self.x + 3 * self.width // 4, self.y + self.height - 5),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(screen, CYBER_CYAN, points)
        pygame.draw.polygon(screen, WHITE, points, 2)
        
        # Dodatkowe detale
        pygame.draw.circle(screen, NEON_PINK, (self.x + self.width // 2, self.y + 5), 3)
        
    def activate_rapid_fire(self):
        if self.rapid_fire_level < 3:  # Maksymalnie 3 poziomy
            self.rapid_fire_level += 1
        self.rapid_fire_timer = 600  # 10 sekund przy 60 FPS

class Enemy:
    """Klasa reprezentująca wroga"""
    def __init__(self, x, y, enemy_type=0, level=1):
        self.x = x
        self.y = y
        self.width = ENEMY_WIDTH
        self.height = ENEMY_HEIGHT
        self.type = enemy_type
        self.level = level  # Poziom gry dla określenia wyglądu
        self.speed = ENEMY_SPEED_BASE
        self.direction = 1
        self.animation_frame = 0
        
        # Różne typy wrogów dla różnych poziomów
        self.colors = [
            (NEON_PINK, ELECTRIC_BLUE),
            (NEON_GREEN, NEON_YELLOW),
            (HOT_PINK, ELECTRIC_PURPLE),
            (CYBER_CYAN, NEON_PINK)
        ]
        
    def update(self, level):
        # Zwiększona prędkość z poziomem
        speed_multiplier = 1 + (level - 1) * 0.2
        self.speed = ENEMY_SPEED_BASE * speed_multiplier
        
        self.x += self.direction * self.speed
        self.animation_frame += 0.2
        
        # Sprawdzanie granic ekranu
        if self.x <= 0 or self.x >= SCREEN_WIDTH - self.width:
            self.direction *= -1
            self.y += 20
            
    def draw(self, screen):
        color1, color2 = self.colors[self.type % len(self.colors)]
        
        # Różne style w zależności od poziomu gry
        if self.level == 1:
            # Klasyczny styl Space Invaders - prostokąty
            pygame.draw.rect(screen, color1, (self.x, self.y, self.width, self.height))
            pygame.draw.rect(screen, color2, (self.x + 3, self.y + 3, self.width - 6, self.height - 6))
            # Proste oczy bez migania
            pygame.draw.circle(screen, WHITE, (self.x + 8, self.y + 8), 4)
            pygame.draw.circle(screen, WHITE, (self.x + self.width - 8, self.y + 8), 4)
            pygame.draw.circle(screen, BLACK, (self.x + 8, self.y + 8), 2)
            pygame.draw.circle(screen, BLACK, (self.x + self.width - 8, self.y + 8), 2)
        elif self.level == 2:
            # Styl latających spodków
            pygame.draw.ellipse(screen, color1, (self.x, self.y, self.width, self.height))
            pygame.draw.ellipse(screen, color2, (self.x + 2, self.y + 2, self.width - 4, self.height - 4))
            # Anteny
            pygame.draw.line(screen, color2, (self.x + 5, self.y), (self.x + 5, self.y - 5), 2)
            pygame.draw.line(screen, color2, (self.x + self.width - 5, self.y), (self.x + self.width - 5, self.y - 5), 2)
        elif self.level == 3:
            # Styl robotów
            pygame.draw.rect(screen, color1, (self.x, self.y, self.width, self.height))
            pygame.draw.rect(screen, color2, (self.x + 2, self.y + 2, self.width - 4, self.height - 4))
            # Ręce
            pygame.draw.rect(screen, color1, (self.x - 3, self.y + 5, 6, 15))
            pygame.draw.rect(screen, color1, (self.x + self.width - 3, self.y + 5, 6, 15))
            # Głowa
            pygame.draw.rect(screen, color2, (self.x + 5, self.y - 8, self.width - 10, 8))
        else:
            # Poziom 4+ - styl kosmicznych statków
            points = [
                (self.x + self.width // 2, self.y),
                (self.x, self.y + self.height // 2),
                (self.x + self.width // 4, self.y + self.height),
                (self.x + 3 * self.width // 4, self.y + self.height),
                (self.x + self.width, self.y + self.height // 2)
            ]
            pygame.draw.polygon(screen, color1, points)
            pygame.draw.polygon(screen, color2, points, 2)
        
    def shoot(self):
        if random.random() < 0.0005:  # Zmniejszona szansa na strzał
            return Bullet(self.x + self.width // 2, self.y + self.height, BULLET_SPEED, NEON_PINK)
        return None

class Bullet:
    """Klasa reprezentująca pocisk"""
    def __init__(self, x, y, speed, color):
        self.x = x
        self.y = y
        self.width = BULLET_WIDTH
        self.height = BULLET_HEIGHT
        self.speed = speed
        self.color = color
        
    def update(self):
        self.y += self.speed
        
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        # Efekt świecenia
        pygame.draw.rect(screen, WHITE, (self.x - 1, self.y - 1, self.width + 2, self.height + 2), 1)
        
    def is_off_screen(self):
        return self.y < 0 or self.y > SCREEN_HEIGHT

class PowerUp:
    """Klasa reprezentująca power-up"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = POWERUP_SIZE
        self.speed = POWERUP_SPEED
        self.animation_frame = 0
        
    def update(self):
        self.y += self.speed
        self.animation_frame += 0.3
        
    def draw(self, screen):
        # Animacja rotacji
        pulse = int(5 * math.sin(self.animation_frame))
        size = self.size + pulse
        
        # Rysowanie power-up w stylu retro
        pygame.draw.circle(screen, NEON_YELLOW, (int(self.x), int(self.y)), size)
        pygame.draw.circle(screen, ELECTRIC_PURPLE, (int(self.x), int(self.y)), size - 5)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), size - 10)
        
        # Symbol błyskawicy
        points = [
            (self.x - 3, self.y - 8),
            (self.x + 3, self.y - 2),
            (self.x - 1, self.y - 2),
            (self.x + 3, self.y + 8),
            (self.x - 3, self.y + 2),
            (self.x + 1, self.y + 2)
        ]
        pygame.draw.polygon(screen, NEON_PINK, points)
        
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT

class Game:
    """Główna klasa gry"""
    def __init__(self):
        self.player = Player()
        self.enemies = []
        self.bullets = []
        self.enemy_bullets = []
        self.powerups = []
        self.explosions = []
        self.score = 0
        self.lives = 3
        self.level = 1
        self.enemies_spawned = 0
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        self.game_over = False
        self.paused = False
        
        # Spawn początkowych wrogów
        self.spawn_enemies()
        
    def spawn_enemies(self):
        """Tworzy nowych wrogów"""
        self.enemies = []
        rows = 4
        cols = 10
        start_x = 100
        start_y = 50
        spacing_x = 60
        spacing_y = 50
        
        for row in range(rows):
            for col in range(cols):
                x = start_x + col * spacing_x
                y = start_y + row * spacing_y
                enemy_type = row  # Różne typy w zależności od rzędu
                self.enemies.append(Enemy(x, y, enemy_type, self.level))
                
    def spawn_powerup(self, x, y):
        """Tworzy power-up w określonym miejscu"""
        if random.random() < 0.3:  # 30% szansy na power-up
            self.powerups.append(PowerUp(x, y))
            
    def handle_collisions(self):
        """Obsługuje kolizje między obiektami"""
        # Kolizje pocisków gracza z wrogami
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if (bullet.x < enemy.x + enemy.width and
                    bullet.x + bullet.width > enemy.x and
                    bullet.y < enemy.y + enemy.height and
                    bullet.y + bullet.height > enemy.y):
                    
                    # Usuń pocisk i wroga
                    self.bullets.remove(bullet)
                    self.enemies.remove(enemy)
                    
                    # Dodaj punkty
                    self.score += 100
                    
                    # Stwórz wybuch
                    self.explosions.append(Explosion(enemy.x + enemy.width // 2, 
                                                   enemy.y + enemy.height // 2, 
                                                   NEON_PINK))
                    
                    # Sprawdź czy spawn power-up
                    self.spawn_powerup(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2)
                    
                    # Odtwórz dźwięk wybuchu
                    explosion_sound.play()
                    break
                    
        # Kolizje pocisków wrogów z graczem
        for bullet in self.enemy_bullets[:]:
            if (bullet.x < self.player.x + self.player.width and
                bullet.x + bullet.width > self.player.x and
                bullet.y < self.player.y + self.player.height and
                bullet.y + bullet.height > self.player.y):
                
                self.enemy_bullets.remove(bullet)
                self.lives -= 1
                
                # Stwórz wybuch gracza
                self.explosions.append(Explosion(self.player.x + self.player.width // 2,
                                               self.player.y + self.player.height // 2,
                                               CYBER_CYAN))
                
                player_hit_sound.play()
                
                if self.lives <= 0:
                    self.game_over = True
                    
        # Kolizje gracza z power-upami
        for powerup in self.powerups[:]:
            if (powerup.x - powerup.size < self.player.x + self.player.width and
                powerup.x + powerup.size > self.player.x and
                powerup.y - powerup.size < self.player.y + self.player.height and
                powerup.y + powerup.size > self.player.y):
                
                self.powerups.remove(powerup)
                self.player.activate_rapid_fire()
                powerup_sound.play()
                
    def update(self, keys):
        """Aktualizuje stan gry"""
        if self.game_over or self.paused:
            return
            
        # Aktualizacja gracza
        self.player.update(keys)
        
        # Strzelanie gracza
        if keys[pygame.K_SPACE]:
            bullet = self.player.shoot()
            if bullet:
                self.bullets.append(bullet)
                
        # Aktualizacja wrogów
        for enemy in self.enemies:
            enemy.update(self.level)
            
            # Strzelanie wrogów
            bullet = enemy.shoot()
            if bullet:
                self.enemy_bullets.append(bullet)
                
        # Aktualizacja pocisków
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
                
        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.enemy_bullets.remove(bullet)
                
        # Aktualizacja power-upów
        for powerup in self.powerups[:]:
            powerup.update()
            if powerup.is_off_screen():
                self.powerups.remove(powerup)
                
        # Aktualizacja wybuchów
        for explosion in self.explosions[:]:
            explosion.update()
            if explosion.is_finished():
                self.explosions.remove(explosion)
                
        # Sprawdzanie kolizji
        self.handle_collisions()
        
        # Sprawdzanie czy wszyscy wrogowie zniszczeni
        if len(self.enemies) == 0:
            self.level += 1
            self.spawn_enemies()
            
    def draw(self, screen):
        """Rysuje grę"""
        # Tło z gradientem
        for y in range(SCREEN_HEIGHT):
            color_ratio = y / SCREEN_HEIGHT
            r = int(DARK_BLUE[0] * (1 - color_ratio) + BLACK[0] * color_ratio)
            g = int(DARK_BLUE[1] * (1 - color_ratio) + BLACK[1] * color_ratio)
            b = int(DARK_BLUE[2] * (1 - color_ratio) + BLACK[2] * color_ratio)
            pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
            
        # Rysowanie obiektów gry
        if not self.game_over:
            self.player.draw(screen)
            
        for enemy in self.enemies:
            enemy.draw(screen)
            
        for bullet in self.bullets + self.enemy_bullets:
            bullet.draw(screen)
            
        for powerup in self.powerups:
            powerup.draw(screen)
            
        for explosion in self.explosions:
            explosion.draw(screen)
            
        # Rysowanie UI
        self.draw_ui(screen)
        
        # Ekran game over
        if self.game_over:
            self.draw_game_over(screen)
            
        # Ekran pauzy
        if self.paused:
            self.draw_pause(screen)
            
    def draw_ui(self, screen):
        """Rysuje interfejs użytkownika"""
        # Wynik
        score_text = self.font.render(f"Wynik: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        # Życia
        lives_text = self.font.render(f"Życia: {self.lives}", True, WHITE)
        screen.blit(lives_text, (10, 50))
        
        # Poziom
        level_text = self.font.render(f"Poziom: {self.level}", True, WHITE)
        screen.blit(level_text, (10, 90))
        
        # Rapid fire indicator
        if self.player.rapid_fire_level > 0:
            rapid_text = self.font.render(f"RAPID FIRE x{self.player.rapid_fire_level}!", True, NEON_YELLOW)
            screen.blit(rapid_text, (SCREEN_WIDTH - 200, 10))
            
    def draw_game_over(self, screen):
        """Rysuje ekran końca gry"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        game_over_text = self.big_font.render("GAME OVER", True, NEON_PINK)
        score_text = self.font.render(f"Końcowy wynik: {self.score}", True, WHITE)
        restart_text = self.font.render("Naciśnij R aby zrestartować", True, CYBER_CYAN)
        
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 200))
        screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 280))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 320))
        
    def draw_pause(self, screen):
        """Rysuje ekran pauzy"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        pause_text = self.big_font.render("PAUZA", True, NEON_YELLOW)
        continue_text = self.font.render("Naciśnij P aby kontynuować", True, WHITE)
        
        screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 250))
        screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, 320))
        
    def restart(self):
        """Restartuje grę"""
        self.__init__()

def main():
    """Główna pętla gry"""
    game = Game()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p and not game.game_over:
                    game.paused = not game.paused
                elif event.key == pygame.K_r and game.game_over:
                    game.restart()
                    
        keys = pygame.key.get_pressed()
        game.update(keys)
        game.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()

if __name__ == "__main__":
    main()
