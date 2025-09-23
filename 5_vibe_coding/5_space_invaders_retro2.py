# Space Invaders - Retro Game
# Uruchomienie: python space_invaders_retro.py
# Wymagania: pip install pygame
# Autor: AI Assistant - Nostalgiczny hołd dla klasycznych Space Invaders

import math
import os
import random

import numpy as np
import pygame

# Inicjalizacja Pygame
pygame.init()

# Stałe gry
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Nowoczesne kolory - minimalistyczne
WHITE = (255, 255, 255)
LIGHT_GRAY = (200, 200, 200)
SILVER = (192, 192, 192)
DARK_GRAY = (64, 64, 64)
BLUE = (100, 150, 255)
LIGHT_BLUE = (150, 200, 255)
CYAN = (0, 255, 255)
GREEN = (100, 255, 100)
YELLOW = (255, 255, 100)
RED = (255, 100, 100)
DARK_BLUE = (0, 0, 50)
BLACK = (0, 0, 0)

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

# Mapowanie dźwięków gry do plików lokalnych
SOUND_FILES = {
    'shoot': './assets/sounds/player_shoot.ogg',
    'explosion': './assets/sounds/enemy_explotion.ogg',
    'player_hit': './assets/sounds/player_explotion.ogg',
    'enemy_shoot': './assets/sounds/enemy_shoot.ogg',
    'spawn': './assets/sounds/start.ogg',
    'background_music': './assets/sounds/main.ogg'
}

def load_local_sound(sound_path):
    """Ładuje dźwięk z lokalnego pliku"""
    try:
        print(f"Sprawdzanie pliku: {sound_path}")
        print(f"Aktualny katalog: {os.getcwd()}")
        print(f"Pełna ścieżka: {os.path.abspath(sound_path)}")
        if os.path.exists(sound_path):
            print(f"Plik istnieje, ładowanie: {sound_path}")
            sound = pygame.mixer.Sound(sound_path)
            return sound
        else:
            print(f"Plik nie istnieje: {sound_path}")
            return None
    except Exception as e:
        print(f"Nie udało się załadować dźwięku {sound_path}: {e}")
        return None

def load_sounds():
    """Ładuje wszystkie dźwięki z lokalnych plików"""
    sounds = {}
    
    # Załaduj dźwięki z lokalnych plików
    for sound_name, sound_path in SOUND_FILES.items():
        print(f"Ładowanie dźwięku: {sound_name}...")
        sound = load_local_sound(sound_path)
        if sound:
            sounds[sound_name] = sound
            print(f"✓ Załadowano {sound_name}")
        else:
            print(f"✗ Nie udało się załadować {sound_name}, zostanie wygenerowany")
    
    return sounds

def load_background_image():
    """Próbuje wczytać statyczne tło z dysku; jeśli brak, opcjonalnie pobiera sample z internetu."""
    rel_path = "./assets/backgrounds/space_bg.jpg"
    try:
        print(f"Sprawdzanie tła: {rel_path}")
        if os.path.exists(rel_path):
            print(f"Tło istnieje, ładowanie: {rel_path}")
            img = pygame.image.load(rel_path).convert()
            return pygame.transform.smoothscale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            print(f"Tło nie istnieje: {rel_path}")
    except Exception as e:
        print(f"Błąd ładowania tła: {e}")
   
    return None

background_image = load_background_image()

def generate_advanced_tone(frequency, duration, volume=0.1, wave_type='sine'):
    """Generuje zaawansowany ton z różnymi typami fal"""
    sample_rate = 22050
    frames = int(duration * sample_rate)
    arr = np.zeros((frames, 2))
    
    for i in range(frames):
        t = i / sample_rate
        
        if wave_type == 'sine':
            wave = volume * np.sin(2 * np.pi * frequency * t)
        elif wave_type == 'square':
            wave = volume * np.sign(np.sin(2 * np.pi * frequency * t))
        elif wave_type == 'sawtooth':
            wave = volume * (2 * (frequency * t - np.floor(frequency * t + 0.5)))
        elif wave_type == 'noise':
            wave = volume * (2 * np.random.random() - 1)
        else:  # complex
            wave = volume * (np.sin(2 * np.pi * frequency * t) + 
                           0.5 * np.sin(2 * np.pi * frequency * 2 * t) +
                           0.25 * np.sin(2 * np.pi * frequency * 3 * t))
        
        # Envelope - fade in/out
        envelope = 1.0
        if t < 0.01:  # Fade in
            envelope = t / 0.01
        elif t > duration - 0.01:  # Fade out
            envelope = (duration - t) / 0.01
        
        wave *= envelope
        arr[i] = [wave, wave]
    
    sound = pygame.sndarray.make_sound((arr * 32767).astype(np.int16))
    return sound

# Ładowanie dźwięków
print("Ładowanie dźwięków...")
local_sounds = load_sounds()

# Generowanie dźwięków zapasowych (jeśli ładowanie się nie udało)
def get_sound(sound_name, fallback_tone_params):
    """Zwraca załadowany dźwięk lub generuje zapasowy"""
    if sound_name in local_sounds:
        return local_sounds[sound_name]
    else:
        # Generuj zapasowy dźwięk
        if fallback_tone_params is not None:
            return generate_advanced_tone(*fallback_tone_params)
        else:
            # Domyślne parametry dla muzyki w tle
            return generate_advanced_tone(440, 0.5, 0.1, 'sine')

# Inicjalizacja dźwięków
shoot_sound = get_sound('shoot', (1200, 0.08, 0.4, 'square'))
explosion_sound = get_sound('explosion', (150, 0.4, 0.6, 'complex'))
player_hit_sound = get_sound('player_hit', (100, 0.6, 0.7, 'sawtooth'))
enemy_shoot_sound = get_sound('enemy_shoot', (800, 0.3, 0.5, 'sine'))
spawn_sound = get_sound('spawn', (200, 0.5, 0.4, 'complex'))
bomb_sound = generate_advanced_tone(80, 0.8, 0.8, 'noise')  # Zachowaj oryginalny dla bomb
powerup_sound = generate_advanced_tone(800, 0.3, 0.5, 'sine')  # Zachowaj oryginalny dla power-upów
ui_sound = generate_advanced_tone(1000, 0.1, 0.3, 'sine')  # Zachowaj oryginalny dla UI

def generate_background_music():
    """Generuje prostą muzykę w tle"""
    sample_rate = 22050
    duration = 4.0  # 4 sekundy loop
    frames = int(duration * sample_rate)
    arr = np.zeros((frames, 2))
    
    # Prosta melodia w stylu retro
    notes = [440, 523, 659, 523, 440, 349, 392, 440]  # A, C, E, C, A, F, G, A
    note_duration = frames // len(notes)
    
    for i, note_freq in enumerate(notes):
        start_frame = i * note_duration
        end_frame = min((i + 1) * note_duration, frames)
        
        for j in range(start_frame, end_frame):
            t = j / sample_rate
            
            # Główna melodia
            melody = 0.3 * np.sin(2 * np.pi * note_freq * t)
            
            # Bas
            bass_freq = note_freq / 2
            bass = 0.2 * np.sin(2 * np.pi * bass_freq * t)
            
            # Drum beat
            if int(t * 2) % 2 == 0:  # Kick drum
                drum = 0.3 * np.sin(2 * np.pi * 60 * t) * np.exp(-t * 10)
            else:
                drum = 0.2 * np.sin(2 * np.pi * 200 * t) * np.exp(-t * 5)
            
            # Envelope
            envelope = 1.0
            if j - start_frame < note_duration * 0.1:  # Attack
                envelope = (j - start_frame) / (note_duration * 0.1)
            elif j - start_frame > note_duration * 0.8:  # Release
                envelope = (note_duration - (j - start_frame)) / (note_duration * 0.2)
            
            wave = (melody + bass + drum) * envelope
            arr[j] = [wave, wave]
    
    return pygame.sndarray.make_sound((arr * 32767).astype(np.int16))

# Załaduj muzykę w tle
print("Inicjalizacja muzyki w tle...")
background_music = get_sound('background_music', None)
if background_music is None:
    # Jeśli nie ma lokalnej muzyki, wygeneruj własną
    print("Generowanie muzyki w tle...")
    background_music = generate_background_music()
    print("Muzyka w tle wygenerowana")
else:
    print("Muzyka w tle załadowana z pliku")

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
        self.y = SCREEN_HEIGHT - PLAYER_HEIGHT - 100  # Wyżej na ekranie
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
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < SCREEN_HEIGHT - self.height:
            self.y += self.speed
            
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

        if self.shoot_cooldown > 0:
            return None

        # Wyznacz liczbę dział zgodnie z poziomem boosta: 1 -> 1 działo, 2 -> 2 działa, 3+ -> 3 działa
        num_guns = 1 if self.rapid_fire_level <= 1 else (2 if self.rapid_fire_level == 2 else 3)

        # Skalowanie rozmiaru statku dla 2 i 3 poziomu (lekko większy)
        size_scale = 1.0 if self.rapid_fire_level <= 1 else (1.15 if self.rapid_fire_level == 2 else 1.3)
        # Zastosuj skalowanie tylko do logiki rozstawu dział (render pozostaje wizualnie dopasowany)
        effective_width = int(self.width * size_scale)

        # Pozycje dział równomiernie rozmieszczone w szerokości statku
        gun_offsets = []
        if num_guns == 1:
            gun_offsets = [effective_width // 2]
        elif num_guns == 2:
            gun_offsets = [effective_width // 3, 2 * effective_width // 3]
        else:  # 3 działa
            gun_offsets = [effective_width // 4, effective_width // 2, 3 * effective_width // 4]

        # Skoryguj względem aktualnego X statku, tak aby środkowanie uwzględniało skalę
        left_edge = self.x + (self.width - effective_width) // 2

        bullets = []
        for go in gun_offsets:
            bullets.append(Bullet(left_edge + go, self.y, -BULLET_SPEED, WHITE))

        if bullets:
            self.shoot_cooldown = cooldown_time
            shoot_sound.play()
            return bullets
        return None
        
    def draw(self, screen):
        # Nowoczesny, minimalistyczny statek gracza
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        
        # Skalowanie wizualne statku w zależności od poziomu boostera
        size_scale = 1.0 if self.rapid_fire_level <= 1 else (1.15 if self.rapid_fire_level == 2 else 1.3)
        
        # Oblicz skalowane wymiary dla wizualnego efektu
        scaled_width = int(self.width * size_scale)
        scaled_height = int(self.height * size_scale)
        
        # Skoryguj pozycję, aby statek był wycentrowany względem oryginalnej pozycji
        visual_x = self.x - (scaled_width - self.width) // 2
        visual_y = self.y - (scaled_height - self.height) // 2
        
        # Główny korpus - prosty trójkąt
        main_hull = [
            (center_x, visual_y),  # Górny wierzchołek
            (visual_x + 5, visual_y + scaled_height),  # Lewy dolny
            (visual_x + scaled_width - 5, visual_y + scaled_height)  # Prawy dolny
        ]
        
        # Subtelny efekt świecenia
        for i in range(3, 0, -1):
            glow_color = (max(0, min(255, WHITE[0] - i * 20)), 
                         max(0, min(255, WHITE[1] - i * 20)), 
                         max(0, min(255, WHITE[2] - i * 20)))
            glow_hull = [
                (center_x, visual_y - i),
                (visual_x + 5 - i, visual_y + scaled_height + i),
                (visual_x + scaled_width - 5 + i, visual_y + scaled_height + i)
            ]
            pygame.draw.polygon(screen, glow_color, glow_hull)
        
        # Główny korpus - biały
        pygame.draw.polygon(screen, WHITE, main_hull)
        
        # Minimalistyczne skrzydła
        wing_left = [
            (visual_x + 2, visual_y + scaled_height - 5),
            (visual_x - int(8 * size_scale), visual_y + scaled_height - 2),
            (visual_x - int(5 * size_scale), visual_y + scaled_height + 5),
            (visual_x + 3, visual_y + scaled_height + 2)
        ]
        wing_right = [
            (visual_x + scaled_width - 2, visual_y + scaled_height - 5),
            (visual_x + scaled_width + int(8 * size_scale), visual_y + scaled_height - 2),
            (visual_x + scaled_width + int(5 * size_scale), visual_y + scaled_height + 5),
            (visual_x + scaled_width - 3, visual_y + scaled_height + 2)
        ]
        
        pygame.draw.polygon(screen, LIGHT_GRAY, wing_left)
        pygame.draw.polygon(screen, LIGHT_GRAY, wing_right)
        
        # Nowoczesne silniki - niebieskie płomienie
        engine_left = (visual_x + scaled_width // 3, visual_y + scaled_height + 2)
        engine_right = (visual_x + 2 * scaled_width // 3, visual_y + scaled_height + 2)
        
        # Płomienie z animacją
        import time
        flame_length = int((6 + 3 * abs(math.sin(time.time() * 8))) * size_scale)
        
        # Lewy silnik
        flame_left = [
            (engine_left[0] - int(2 * size_scale), engine_left[1]),
            (engine_left[0] - int(1 * size_scale), engine_left[1] + flame_length),
            (engine_left[0] + int(1 * size_scale), engine_left[1] + flame_length),
            (engine_left[0] + int(2 * size_scale), engine_left[1])
        ]
        # Prawy silnik
        flame_right = [
            (engine_right[0] - int(2 * size_scale), engine_right[1]),
            (engine_right[0] - int(1 * size_scale), engine_right[1] + flame_length),
            (engine_right[0] + int(1 * size_scale), engine_right[1] + flame_length),
            (engine_right[0] + int(2 * size_scale), engine_right[1])
        ]
        
        pygame.draw.polygon(screen, BLUE, flame_left)
        pygame.draw.polygon(screen, BLUE, flame_right)
        
        # Centralny rdzeń - srebrny
        pygame.draw.circle(screen, SILVER, (center_x, center_y), int(6 * size_scale))
        pygame.draw.circle(screen, WHITE, (center_x, center_y), int(3 * size_scale))
        
        # Minimalistyczne linie
        pygame.draw.line(screen, LIGHT_GRAY, 
                        (visual_x + int(3 * size_scale), visual_y + int(5 * size_scale)), 
                        (visual_x + scaled_width - int(3 * size_scale), visual_y + int(5 * size_scale)), 
                        max(1, int(size_scale)))
        pygame.draw.line(screen, LIGHT_GRAY, 
                        (visual_x + int(3 * size_scale), visual_y + int(8 * size_scale)), 
                        (visual_x + scaled_width - int(3 * size_scale), visual_y + int(8 * size_scale)), 
                        max(1, int(size_scale)))
        
        # Dodatkowe wizualne oznaczenia poziomu boostera - małe światła na skrzydłach
        if self.rapid_fire_level >= 2:
            # Światła na lewym skrzydle
            pygame.draw.circle(screen, YELLOW, 
                             (visual_x - int(6 * size_scale), visual_y + scaled_height - 1), 
                             2)
            # Światła na prawym skrzydle
            pygame.draw.circle(screen, YELLOW, 
                             (visual_x + scaled_width + int(6 * size_scale), visual_y + scaled_height - 1), 
                             2)
        
        # Trzeci poziom - dodatkowe światła
        if self.rapid_fire_level >= 3:
            # Dodatkowe światła na skrzydłach
            pygame.draw.circle(screen, RED, 
                             (visual_x - int(3 * size_scale), visual_y + scaled_height + 3), 
                             2)
            pygame.draw.circle(screen, RED, 
                             (visual_x + scaled_width + int(3 * size_scale), visual_y + scaled_height + 3), 
                             2)
        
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
        
        # Nowoczesne kolory wrogów - stonowane
        self.colors = [
            (WHITE, LIGHT_GRAY),
            (SILVER, DARK_GRAY),
            (LIGHT_BLUE, BLUE),
            (CYAN, WHITE)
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
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        
        # Minimalistyczne statki wrogów
        if self.level == 1:
            # Prosty trójkąt
            main_body = [
                (center_x, self.y),  # Górny wierzchołek
                (self.x + 3, self.y + self.height),  # Lewy dolny
                (self.x + self.width - 3, self.y + self.height)  # Prawy dolny
            ]
            
            # Subtelny efekt świecenia
            for i in range(2, 0, -1):
                glow_color = (max(0, min(255, color1[0] - i * 10)), 
                             max(0, min(255, color1[1] - i * 10)), 
                             max(0, min(255, color1[2] - i * 10)))
                glow_body = [
                    (center_x, self.y - i),
                    (self.x + 3 - i, self.y + self.height + i),
                    (self.x + self.width - 3 + i, self.y + self.height + i)
                ]
                pygame.draw.polygon(screen, glow_color, glow_body)
            
            pygame.draw.polygon(screen, color1, main_body)
            
            # Minimalistyczne skrzydła
            wing_left = [
                (self.x + 1, self.y + self.height - 3),
                (self.x - 5, self.y + self.height - 1),
                (self.x - 3, self.y + self.height + 3),
                (self.x + 2, self.y + self.height + 1)
            ]
            wing_right = [
                (self.x + self.width - 1, self.y + self.height - 3),
                (self.x + self.width + 5, self.y + self.height - 1),
                (self.x + self.width + 3, self.y + self.height + 3),
                (self.x + self.width - 2, self.y + self.height + 1)
            ]
            pygame.draw.polygon(screen, color2, wing_left)
            pygame.draw.polygon(screen, color2, wing_right)
            
        elif self.level == 2:
            # Prosty sześciokąt
            hex_points = [
                (center_x, self.y),
                (self.x + self.width - 3, self.y + self.height // 3),
                (self.x + self.width - 3, self.y + 2 * self.height // 3),
                (center_x, self.y + self.height),
                (self.x + 3, self.y + 2 * self.height // 3),
                (self.x + 3, self.y + self.height // 3)
            ]
            
            pygame.draw.polygon(screen, color1, hex_points)
            pygame.draw.polygon(screen, color2, hex_points, 1)
            
            # Proste anteny
            pygame.draw.line(screen, LIGHT_GRAY, (self.x + 6, self.y), (self.x + 6, self.y - 4), 1)
            pygame.draw.line(screen, LIGHT_GRAY, (self.x + self.width - 6, self.y), (self.x + self.width - 6, self.y - 4), 1)
            
            # Centralny punkt
            pygame.draw.circle(screen, WHITE, (center_x, center_y), 2)
            
        elif self.level == 3:
            # Prosty prostokąt
            main_rect = (self.x, self.y, self.width, self.height)
            
            pygame.draw.rect(screen, color1, main_rect)
            pygame.draw.rect(screen, color2, (self.x + 1, self.y + 1, self.width - 2, self.height - 2))
            
            # Proste ramiona
            arm_left = [
                (self.x - 4, self.y + 6),
                (self.x - 6, self.y + 12),
                (self.x - 3, self.y + 15),
                (self.x - 1, self.y + 12)
            ]
            arm_right = [
                (self.x + self.width + 4, self.y + 6),
                (self.x + self.width + 6, self.y + 12),
                (self.x + self.width + 3, self.y + 15),
                (self.x + self.width + 1, self.y + 12)
            ]
            pygame.draw.polygon(screen, LIGHT_GRAY, arm_left)
            pygame.draw.polygon(screen, LIGHT_GRAY, arm_right)
            
            # Lufy
            pygame.draw.circle(screen, RED, (self.x - 6, self.y + 12), 1)
            pygame.draw.circle(screen, RED, (self.x + self.width + 6, self.y + 12), 1)
            
            # Głowa
            head_rect = (self.x + 2, self.y - 6, self.width - 4, 6)
            pygame.draw.rect(screen, color2, head_rect)
            pygame.draw.rect(screen, WHITE, (self.x + 3, self.y - 4, self.width - 6, 2))
            
        else:
            # Poziom 4+ - Prosty ośmiokąt
            oct_points = [
                (center_x, self.y),
                (self.x + self.width - 2, self.y + self.height // 4),
                (self.x + self.width - 2, self.y + 3 * self.height // 4),
                (center_x, self.y + self.height),
                (self.x + 2, self.y + 3 * self.height // 4),
                (self.x + 2, self.y + self.height // 4)
            ]
            
            pygame.draw.polygon(screen, color1, oct_points)
            pygame.draw.polygon(screen, color2, oct_points, 1)
            
            # Proste skrzydła
            wing_left = [
                (self.x - 2, self.y + 6),
                (self.x - 8, self.y + 12),
                (self.x - 5, self.y + 20),
                (self.x - 1, self.y + 18)
            ]
            wing_right = [
                (self.x + self.width + 2, self.y + 6),
                (self.x + self.width + 8, self.y + 12),
                (self.x + self.width + 5, self.y + 20),
                (self.x + self.width + 1, self.y + 18)
            ]
            pygame.draw.polygon(screen, LIGHT_GRAY, wing_left)
            pygame.draw.polygon(screen, LIGHT_GRAY, wing_right)
            
            # Centralny reaktor
            pygame.draw.circle(screen, WHITE, (center_x, center_y), 3)
            pygame.draw.circle(screen, SILVER, (center_x, center_y), 1)
        
    def shoot(self):
        if random.random() < 0.0005:  # Zmniejszona szansa na strzał
            enemy_shoot_sound.play()  # Odtwórz dźwięk strzału wroga
            return Bullet(self.x + self.width // 2, self.y + self.height, BULLET_SPEED, RED)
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
        # Minimalistyczny pocisk
        center_x = self.x + self.width // 2
        
        # Subtelny efekt świecenia
        for i in range(2, 0, -1):
            glow_color = (max(0, min(255, self.color[0] - i * 20)), 
                         max(0, min(255, self.color[1] - i * 20)), 
                         max(0, min(255, self.color[2] - i * 20)))
            pygame.draw.rect(screen, glow_color, 
                           (self.x - i, self.y - i, self.width + 2*i, self.height + 2*i))
        
        # Główny pocisk - prosty trójkąt
        bullet_points = [
            (center_x, self.y),
            (self.x + 1, self.y + self.height - 1),
            (self.x + self.width - 1, self.y + self.height - 1)
        ]
        pygame.draw.polygon(screen, self.color, bullet_points)
        
        # Biały rdzeń
        core_points = [
            (center_x, self.y + 1),
            (self.x + 1, self.y + self.height - 2),
            (self.x + self.width - 1, self.y + self.height - 2)
        ]
        pygame.draw.polygon(screen, WHITE, core_points)
        
        # Prosty trail
        if self.speed < 0:  # Pocisk gracza (idzie w górę)
            trail_start = (center_x, self.y + self.height)
            trail_end = (center_x, self.y + self.height + 8)
        else:  # Pocisk wroga (idzie w dół)
            trail_start = (center_x, self.y)
            trail_end = (center_x, self.y - 8)
        
        pygame.draw.line(screen, self.color, trail_start, trail_end, 2)
        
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
        # Minimalistyczny power-up
        pulse = int(3 * math.sin(self.animation_frame))
        size = self.size + pulse
        
        # Subtelny efekt świecenia
        for i in range(3, 0, -1):
            glow_size = size + i
            glow_color = (max(0, min(255, WHITE[0] - i * 20)), 
                         max(0, min(255, WHITE[1] - i * 20)), 
                         max(0, min(255, WHITE[2] - i * 20)))
            pygame.draw.circle(screen, glow_color, (int(self.x), int(self.y)), glow_size)
        
        # Główny korpus power-up
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), size)
        pygame.draw.circle(screen, LIGHT_GRAY, (int(self.x), int(self.y)), size - 3)
        pygame.draw.circle(screen, SILVER, (int(self.x), int(self.y)), size - 6)
        
        # Prosty symbol - krzyż
        center_x, center_y = int(self.x), int(self.y)
        pygame.draw.line(screen, WHITE, (center_x - 4, center_y), (center_x + 4, center_y), 2)
        pygame.draw.line(screen, WHITE, (center_x, center_y - 4), (center_x, center_y + 4), 2)
        
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT
        
class Bomb:
    """Klasa reprezentująca niebezpieczną bombę"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = POWERUP_SIZE - 5  # Mniejsze bomby
        self.speed = POWERUP_SPEED + 1
        self.animation_frame = 0
        self.explosion_radius = 50  # Mniejszy promień eksplozji
        self.exploded = False
        
    def update(self):
        self.y += self.speed
        self.animation_frame += 0.3
        
    def draw(self, screen):
        # Czerwona bomba z efektami
        pulse = int(5 * math.sin(self.animation_frame * 2))
        size = self.size + pulse
        
        # Efekt świecenia - czerwony
        for i in range(4, 0, -1):
            glow_size = size + i * 2
            glow_color = (min(255, RED[0] + i * 20), 
                         max(0, RED[1] - i * 10), 
                         max(0, RED[2] - i * 10))
            pygame.draw.circle(screen, glow_color, (int(self.x), int(self.y)), glow_size)
        
        # Główny korpus bomby
        pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), size)
        pygame.draw.circle(screen, (255, 50, 50), (int(self.x), int(self.y)), size - 3)
        pygame.draw.circle(screen, (200, 0, 0), (int(self.x), int(self.y)), size - 6)
        
        # Symbol bomby - czasomierz
        center_x, center_y = int(self.x), int(self.y)
        
        # Zewnętrzny pierścień
        pygame.draw.circle(screen, WHITE, (center_x, center_y), size - 2, 2)
        
        # Wskaźnik czasu
        import time
        time_angle = (time.time() * 3) % (2 * math.pi)
        end_x = center_x + int((size - 4) * math.cos(time_angle))
        end_y = center_y + int((size - 4) * math.sin(time_angle))
        pygame.draw.line(screen, WHITE, (center_x, center_y), (end_x, end_y), 2)
        
        # Centralny punkt
        pygame.draw.circle(screen, WHITE, (center_x, center_y), 2)
        
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT
        
    def explode(self):
        """Eksploduje bombę"""
        self.exploded = True
        bomb_sound.play()
        return self.explosion_radius


class Game:
    """Główna klasa gry"""
    def __init__(self):
        self.player = Player()
        self.enemies = []
        self.bullets = []
        self.enemy_bullets = []
        self.powerups = []
        self.bombs = []
        self.explosions = []
        self.score = 0
        self.lives = 3
        self.level = 1
        self.enemies_spawned = 0
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        self.game_over = False
        self.paused = False
        self.music_playing = False
        
        # Spawn początkowych wrogów
        self.spawn_enemies()
        
        # Uruchom muzykę w tle
        self.start_background_music()
        
    def start_background_music(self):
        """Uruchamia muzykę w tle"""
        if not self.music_playing:
            print("Uruchamianie muzyki w tle...")
            background_music.set_volume(0.3)  # Ustaw głośność na 30%
            background_music.play(-1)  # -1 oznacza nieskończoną pętlę
            self.music_playing = True
            print("Muzyka w tle uruchomiona")
            
    def stop_background_music(self):
        """Zatrzymuje muzykę w tle"""
        if self.music_playing:
            pygame.mixer.stop()
            self.music_playing = False
        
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
        
        # Odtwórz dźwięk pojawienia się wrogów
        spawn_sound.play()
                
    def spawn_powerup(self, x, y):
        """Tworzy power-up w określonym miejscu"""
        if random.random() < 0.3:  # 30% szansy na power-up
            self.powerups.append(PowerUp(x, y))
            
    def spawn_bomb(self, x, y):
        """Tworzy bombę w określonym miejscu"""
        if random.random() < 0.2:  # 20% szansy na bombę
            self.bombs.append(Bomb(x, y))
            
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
                                                   WHITE))
                    
                    # Sprawdź czy spawn power-up lub bombę
                    self.spawn_powerup(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2)
                    self.spawn_bomb(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2)
                    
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
                                               WHITE))
                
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
                
        # Kolizje gracza z bombami
        for bomb in self.bombs[:]:
            if (bomb.x - bomb.size < self.player.x + self.player.width and
                bomb.x + bomb.size > self.player.x and
                bomb.y - bomb.size < self.player.y + self.player.height and
                bomb.y + bomb.size > self.player.y):
                
                self.bombs.remove(bomb)
                # Bomba eksploduje i zabiera życie
                bomb.explode()
                self.lives -= 1
                
                # Stwórz duży wybuch
                self.explosions.append(Explosion(self.player.x + self.player.width // 2,
                                               self.player.y + self.player.height // 2,
                                               RED))
                
                if self.lives <= 0:
                    self.game_over = True
                
    def update(self, keys):
        """Aktualizuje stan gry"""
        if self.game_over:
            if self.music_playing:
                self.stop_background_music()
            return
            
        if self.paused:
            if self.music_playing:
                pygame.mixer.pause()
            return
        else:
            if self.music_playing:
                pygame.mixer.unpause()
            
        # Aktualizacja gracza
        self.player.update(keys)
        
        # Strzelanie gracza
        if keys[pygame.K_SPACE]:
            result = self.player.shoot()
            if result:
                if isinstance(result, list):
                    self.bullets.extend(result)
                else:
                    self.bullets.append(result)
                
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
                
        # Aktualizacja bomb
        for bomb in self.bombs[:]:
            bomb.update()
            if bomb.is_off_screen():
                self.bombs.remove(bomb)
                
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
        # Tło: jeśli dostępne statyczne zdjęcie nieba, rysuj je; inaczej gradient + proceduralne gwiazdy
        if background_image:
            screen.blit(background_image, (0, 0))
            render_procedural_sky = False
        else:
            render_procedural_sky = True
            for y in range(SCREEN_HEIGHT):
                color_ratio = y / SCREEN_HEIGHT
                r = int(DARK_BLUE[0] * (1 - color_ratio) + BLACK[0] * color_ratio)
                g = int(DARK_BLUE[1] * (1 - color_ratio) + BLACK[1] * color_ratio)
                b = int(DARK_BLUE[2] * (1 - color_ratio) + BLACK[2] * color_ratio)
                pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        # Rozgwieżdżone niebo (proceduralne tylko gdy brak statycznego tła)
        import time
        current_time = time.time()
        if render_procedural_sky:
            # Różne typy gwiazd
            for i in range(150):  # Więcej gwiazd
                star_x = (i * 37) % SCREEN_WIDTH
            star_y = (i * 23) % SCREEN_HEIGHT
            
            # Różne rozmiary gwiazd
            star_type = i % 4
            if star_type == 0:  # Małe gwiazdy
                star_size = 1
                star_brightness = int(80 + 120 * abs(math.sin(current_time + i * 0.1)))
                star_color = (max(0, min(255, star_brightness)), 
                             max(0, min(255, star_brightness)), 
                             max(0, min(255, star_brightness)))
            elif star_type == 1:  # Średnie gwiazdy
                star_size = 2
                star_brightness = int(100 + 140 * abs(math.sin(current_time + i * 0.15)))
                star_color = (max(0, min(255, star_brightness)), 
                             max(0, min(255, star_brightness + 20)), 
                             max(0, min(255, star_brightness)))
            elif star_type == 2:  # Duże gwiazdy
                star_size = 3
                star_brightness = int(120 + 100 * abs(math.sin(current_time + i * 0.2)))
                star_color = (max(0, min(255, star_brightness)), 
                             max(0, min(255, star_brightness)), 
                             max(0, min(255, star_brightness + 30)))
            else:  # Białe karły
                star_size = 1
                star_brightness = int(150 + 100 * abs(math.sin(current_time + i * 0.3)))
                star_color = (max(0, min(255, star_brightness)), 
                             max(0, min(255, star_brightness)), 
                             max(0, min(255, star_brightness)))
            
            pygame.draw.circle(screen, star_color, (star_x, star_y), star_size)
            
            # Efekt świecenia dla większych gwiazd
            if star_type >= 2:
                glow_color = (star_color[0] // 2, star_color[1] // 2, star_color[2] // 2)
                pygame.draw.circle(screen, glow_color, (star_x, star_y), star_size + 2)
        
        # Mgławice - kolorowe chmury (pomijamy gdy jest statyczne tło)
        if render_procedural_sky:
            for i in range(3):
                nebula_x = (i * 200 + int(50 * math.sin(current_time * 0.5 + i))) % SCREEN_WIDTH
            nebula_y = 100 + i * 150
            nebula_size = 80 + int(20 * math.sin(current_time * 0.3 + i))
            nebula_alpha = int(30 + 20 * abs(math.sin(current_time * 0.4 + i)))
            
            # Różne kolory mgławic
            if i == 0:
                nebula_color = (max(0, min(255, nebula_alpha)), 
                               max(0, min(255, nebula_alpha // 2)), 
                               max(0, min(255, nebula_alpha)))
            elif i == 1:
                nebula_color = (max(0, min(255, nebula_alpha // 2)), 
                               max(0, min(255, nebula_alpha)), 
                               max(0, min(255, nebula_alpha)))
            else:
                nebula_color = (max(0, min(255, nebula_alpha)), 
                               max(0, min(255, nebula_alpha)), 
                               max(0, min(255, nebula_alpha // 2)))
            
            # Rysuj mgławicę jako kilka nakładających się kół
            for j in range(5):
                offset_x = int(20 * math.sin(current_time * 0.2 + j))
                offset_y = int(20 * math.cos(current_time * 0.2 + j))
                pygame.draw.circle(screen, nebula_color, 
                                 (nebula_x + offset_x, nebula_y + offset_y), 
                                 nebula_size - j * 10)
        
        # Planety w tle (pomijamy gdy jest statyczne tło)
        if render_procedural_sky:
            for i in range(2):
                planet_x = 100 + i * 300
            planet_y = 200 + i * 100
            planet_size = 15 + i * 5
            planet_alpha = int(40 + 20 * abs(math.sin(current_time * 0.6 + i)))
            
            # Różne kolory planet
            if i == 0:
                planet_color = (max(0, min(255, planet_alpha)), 
                               max(0, min(255, planet_alpha // 2)), 
                               max(0, min(255, planet_alpha // 3)))
            else:
                planet_color = (max(0, min(255, planet_alpha // 2)), 
                               max(0, min(255, planet_alpha)), 
                               max(0, min(255, planet_alpha // 2)))
            
            pygame.draw.circle(screen, planet_color, (planet_x, planet_y), planet_size)
            
            # Pierścienie planet
            pygame.draw.circle(screen, planet_color, (planet_x, planet_y), planet_size + 5, 1)
            pygame.draw.circle(screen, planet_color, (planet_x, planet_y), planet_size + 10, 1)
        
        # Kometa (pomijamy gdy jest statyczne tło)
        if render_procedural_sky:
            comet_x = int(SCREEN_WIDTH * 0.8 + 100 * math.sin(current_time * 0.8))
            comet_y = int(100 + 50 * math.cos(current_time * 0.8))
            comet_tail_length = 20
            pygame.draw.circle(screen, WHITE, (comet_x, comet_y), 3)
            for i in range(comet_tail_length):
                tail_alpha = int(255 * (1 - i / comet_tail_length))
                tail_color = (max(0, min(255, tail_alpha)), 
                             max(0, min(255, tail_alpha)), 
                             max(0, min(255, tail_alpha // 2)))
                tail_x = comet_x - i * 2
                tail_y = comet_y + int(i * 0.5)
                pygame.draw.circle(screen, tail_color, (tail_x, tail_y), 1)
            
        # Rysowanie obiektów gry
        if not self.game_over:
            self.player.draw(screen)
            
        for enemy in self.enemies:
            enemy.draw(screen)
            
        for bullet in self.bullets + self.enemy_bullets:
            bullet.draw(screen)
            
        for powerup in self.powerups:
            powerup.draw(screen)
            
        for bomb in self.bombs:
            bomb.draw(screen)
            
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
        """Rysuje nowoczesny interfejs użytkownika"""
        # Tło dla UI z efektem świecenia
        ui_bg = pygame.Surface((SCREEN_WIDTH, 120))
        ui_bg.set_alpha(50)
        ui_bg.fill(BLACK)
        screen.blit(ui_bg, (0, 0))
        
        # Wynik
        score_text = self.font.render(f"SCORE: {self.score:06d}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        # Życia
        lives_text = self.font.render(f"LIVES: {self.lives}", True, WHITE)
        screen.blit(lives_text, (10, 50))
        
        # Poziom
        level_text = self.font.render(f"LEVEL: {self.level}", True, WHITE)
        screen.blit(level_text, (10, 90))
        
        # Rapid fire indicator
        if self.player.rapid_fire_level > 0:
            rapid_text = self.font.render(f"RAPID FIRE x{self.player.rapid_fire_level}", True, WHITE)
            screen.blit(rapid_text, (SCREEN_WIDTH - 200, 10))
            
            # Pasek czasu rapid fire
            timer_width = 200
            timer_height = 6
            remaining_time = self.player.rapid_fire_timer / 600.0  # Normalizacja do 0-1
            pygame.draw.rect(screen, DARK_GRAY, (SCREEN_WIDTH - 200, 40, timer_width, timer_height))
            pygame.draw.rect(screen, WHITE, (SCREEN_WIDTH - 200, 40, int(timer_width * remaining_time), timer_height))
            
    def draw_game_over(self, screen):
        """Rysuje ekran końca gry"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        game_over_text = self.big_font.render("GAME OVER", True, WHITE)
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        restart_text = self.font.render("Press R to restart", True, WHITE)
        
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 200))
        screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 280))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 320))
        
    def draw_pause(self, screen):
        """Rysuje ekran pauzy"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        pause_text = self.big_font.render("PAUSED", True, WHITE)
        continue_text = self.font.render("Press P to continue", True, WHITE)
        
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
                    ui_sound.play()  # Dźwięk pauzy
                elif event.key == pygame.K_r and game.game_over:
                    game.restart()
                    ui_sound.play()  # Dźwięk restartu
                    
        keys = pygame.key.get_pressed()
        game.update(keys)
        game.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()

if __name__ == "__main__":
    main()
