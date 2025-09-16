#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Neon Invaders - Cyberpunk Space Invaders Game

Cyberpunkowa gra typu Space Invaders z neonowym stylem wizualnym,
reaktywnym systemem audio i progresją między rundami.

Wymagania:
- Python 3.11+
- pygame

Instalacja i uruchomienie:
1. pip install pygame
2. python neon_invaders.py

Sterowanie:
- Strzałki/A,D: ruch w poziomie
- Spacja: strzał
- Shift: tryb focus (precyzyjny ruch)
- P: pauza
- Esc: wyjście z gry

Struktura assets/ (opcjonalna, gra generuje proceduralne placeholdery):
assets/
├── gfx/
│   ├── player.png
│   ├── enemy1.png, enemy2.png, enemy3.png
│   └── boss.png
└── sfx/
    ├── music_base.wav, music_layer.wav
    ├── shoot.wav, hit.wav, explosion.wav
    └── powerup.wav

Jeśli pliki nie istnieją, gra automatycznie generuje neonowe kształty i syntezowane dźwięki.
"""

import pygame
import pygame.sndarray
import math
import random
import json
import os
import array
from typing import List, Tuple, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum

# ==================== KONFIGURACJA ====================

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Neon Invaders"

# Kolory (neonowe)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
NEON_BLUE = (0, 255, 255)
NEON_PINK = (255, 0, 255)
NEON_GREEN = (0, 255, 0)
NEON_ORANGE = (255, 165, 0)
NEON_PURPLE = (138, 43, 226)
NEON_RED = (255, 0, 0)
NEON_YELLOW = (255, 255, 0)

# Ścieżki zasobów
ASSETS_DIR = "assets"
GFX_DIR = os.path.join(ASSETS_DIR, "gfx")
SFX_DIR = os.path.join(ASSETS_DIR, "sfx")

# Stany gry
class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    UPGRADE = "upgrade"
    PAUSED = "paused"
    GAME_OVER = "game_over"

# ==================== SYSTEM AUDIO ====================

def generate_synth_sound(frequency: float, duration: float, sample_rate: int = 22050) -> pygame.mixer.Sound:
    """Generuje syntetyczny dźwięk o podanej częstotliwości"""
    frames = int(duration * sample_rate)
    
    # Proste podejście - generujemy basic wave i konwertujemy na bytes
    wave_data = []
    for i in range(frames):
        time = float(i) / sample_rate
        # Generujemy sinusoidę z envelope (zanikanie)
        envelope = max(0, 1 - time / duration)
        wave = int(16384 * envelope * math.sin(frequency * 2 * math.pi * time))
        
        # Dodajemy dla stereo (16-bit signed)
        wave_bytes = wave.to_bytes(2, byteorder='little', signed=True)
        wave_data.extend(wave_bytes)  # Lewy kanał
        wave_data.extend(wave_bytes)  # Prawy kanał
    
    # Tworzymy Sound z raw bytes
    sound = pygame.mixer.Sound(buffer=bytes(wave_data))
    return sound

class AudioManager:
    def __init__(self):
        self.sounds = {}
        self.music_layers = []
        self.music_volume = 0.7
        self.sfx_volume = 0.8
        self.load_audio()
    
    def load_audio(self):
        """Ładuje pliki audio lub generuje syntetyczne"""
        sound_files = {
            'shoot': ('shoot.wav', 440, 0.1),
            'hit': ('hit.wav', 220, 0.15),
            'explosion': ('explosion.wav', 110, 0.3),
            'powerup': ('powerup.wav', 660, 0.2),
        }
        
        for name, (filename, freq, duration) in sound_files.items():
            path = os.path.join(SFX_DIR, filename)
            try:
                self.sounds[name] = pygame.mixer.Sound(path)
            except:
                self.sounds[name] = generate_synth_sound(freq, duration)
        
        # Muzyka w warstwach
        music_files = ['music_base.wav', 'music_layer.wav']
        for music_file in music_files:
            path = os.path.join(SFX_DIR, music_file)
            if os.path.exists(path):
                self.music_layers.append(path)
    
    def play_sound(self, name: str, volume: float = 1.0):
        """Odtwarza efekt dźwiękowy"""
        if name in self.sounds:
            sound = self.sounds[name]
            sound.set_volume(self.sfx_volume * volume)
            sound.play()
    
    def start_music(self):
        """Rozpoczyna odtwarzanie muzyki"""
        if self.music_layers:
            pygame.mixer.music.load(self.music_layers[0])
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(-1)
    
    def stop_music(self):
        """Zatrzymuje muzykę"""
        pygame.mixer.music.stop()

# ==================== SYSTEM CZĄSTECZEK ====================

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: Tuple[int, int, int]
    size: float

class ParticleSystem:
    def __init__(self):
        self.particles: List[Particle] = []
    
    def add_explosion(self, x: float, y: float, color: Tuple[int, int, int], count: int = 20):
        """Dodaje eksplozję cząsteczek"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 150)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = random.uniform(0.5, 1.5)
            size = random.uniform(2, 6)
            
            particle = Particle(x, y, vx, vy, life, life, color, size)
            self.particles.append(particle)
    
    def add_trail(self, x: float, y: float, vx: float, vy: float, color: Tuple[int, int, int]):
        """Dodaje smugę za pociskiem"""
        particle = Particle(x, y, vx * 0.5, vy * 0.5, 0.3, 0.3, color, 3)
        self.particles.append(particle)
    
    def update(self, dt: float):
        """Aktualizuje cząsteczki"""
        for particle in self.particles[:]:
            particle.x += particle.vx * dt
            particle.y += particle.vy * dt
            particle.life -= dt
            particle.vy += 200 * dt  # Grawitacja
            
            if particle.life <= 0:
                self.particles.remove(particle)
    
    def draw(self, surface: pygame.Surface):
        """Rysuje cząsteczki z efektem glow"""
        for particle in self.particles:
            alpha = int(255 * (particle.life / particle.max_life))
            color = (*particle.color, alpha)
            size = particle.size * (particle.life / particle.max_life)
            
            if size > 0:
                # Główna cząsteczka
                pygame.draw.circle(surface, particle.color, 
                                 (int(particle.x), int(particle.y)), int(size))
                
                # Efekt glow
                for i in range(3):
                    glow_alpha = alpha // (i + 2)
                    glow_size = size + i * 2
                    glow_color = (*particle.color, glow_alpha)
                    if glow_alpha > 0:
                        glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
                        pygame.draw.circle(glow_surf, glow_color, 
                                         (int(glow_size), int(glow_size)), int(glow_size))
                        surface.blit(glow_surf, (particle.x - glow_size, particle.y - glow_size),
                                   special_flags=pygame.BLEND_PREMULTIPLIED)

# ==================== GENERATORY GRAFIKI ====================

def make_neon_blob(size: int, color: Tuple[int, int, int]) -> pygame.Surface:
    """Tworzy neonowy kształt z efektem glow"""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    
    # Główny kształt
    pygame.draw.circle(surf, color, (center, center), center // 2)
    
    # Efekt glow
    for r, alpha in [(0, 60), (3, 40), (6, 25), (9, 15)]:
        glow = pygame.Surface((size, size), pygame.SRCALPHA)
        glow_color = (*color, alpha)
        pygame.draw.circle(glow, glow_color, (center, center), center // 2 + r)
        surf.blit(glow, (0, 0), special_flags=pygame.BLEND_PREMULTIPLIED)
    
    return surf

def make_neon_ship(size: int, color: Tuple[int, int, int]) -> pygame.Surface:
    """Tworzy neonowy statek gracza"""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    
    # Kształt statku
    points = [
        (center, center // 4),
        (center - center // 2, center + center // 2),
        (center, center + center // 4),
        (center + center // 2, center + center // 2)
    ]
    pygame.draw.polygon(surf, color, points)
    
    # Efekt glow
    for i in range(4):
        glow = pygame.Surface((size + i * 4, size + i * 4), pygame.SRCALPHA)
        glow_color = (*color, 30 - i * 5)
        glow_points = [(x + i * 2, y + i * 2) for x, y in points]
        pygame.draw.polygon(glow, glow_color, glow_points)
        surf.blit(glow, (-i * 2, -i * 2), special_flags=pygame.BLEND_PREMULTIPLIED)
    
    return surf

def make_neon_enemy(size: int, color: Tuple[int, int, int], variant: int = 0) -> pygame.Surface:
    """Tworzy różne warianty neonowych wrogów"""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    
    if variant == 0:  # Kształt diamentu
        points = [
            (center, center // 4),
            (center + center // 2, center),
            (center, center + center // 2),
            (center - center // 2, center)
        ]
        pygame.draw.polygon(surf, color, points)
    elif variant == 1:  # Kształt kwadratu z nacięciami
        pygame.draw.rect(surf, color, (center // 2, center // 2, center, center))
        pygame.draw.rect(surf, BLACK, (center // 4, center // 4, center // 2, center // 2))
    else:  # Kształt hexagonu
        points = []
        for i in range(6):
            angle = i * math.pi / 3
            x = center + (center // 2) * math.cos(angle)
            y = center + (center // 2) * math.sin(angle)
            points.append((x, y))
        pygame.draw.polygon(surf, color, points)
    
    # Efekt glow
    for i in range(3):
        glow = pygame.Surface((size + i * 3, size + i * 3), pygame.SRCALPHA)
        glow_color = (*color, 40 - i * 10)
        if variant == 0:
            glow_points = [(x + i * 1.5, y + i * 1.5) for x, y in points]
            pygame.draw.polygon(glow, glow_color, glow_points)
        else:
            pygame.draw.rect(glow, glow_color, 
                           (center // 2 - i, center // 2 - i, center + i * 2, center + i * 2))
        surf.blit(glow, (-i * 1.5, -i * 1.5), special_flags=pygame.BLEND_PREMULTIPLIED)
    
    return surf

def load_image(path: str, fallback_fn) -> pygame.Surface:
    """Ładuje obrazek z fallbackiem proceduralnym"""
    try:
        return pygame.image.load(path).convert_alpha()
    except:
        return fallback_fn()

# ==================== OBIEKTY GRY ====================

class GameObject:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = 32
        self.height = 32
        self.active = True
        self.sprite = None
    
    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2, 
                          self.width, self.height)
    
    def update(self, dt: float):
        pass
    
    def draw(self, surface: pygame.Surface, offset: Tuple[int, int] = (0, 0)):
        if self.sprite and self.active:
            rect = self.get_rect()
            surface.blit(self.sprite, (rect.x + offset[0], rect.y + offset[1]))

class Bullet(GameObject):
    def __init__(self, x: float, y: float, velocity: Tuple[float, float], 
                 color: Tuple[int, int, int], is_player: bool = True):
        super().__init__(x, y)
        self.vx, self.vy = velocity
        self.color = color
        self.is_player = is_player
        self.width = 8
        self.height = 16
        self.sprite = make_neon_blob(16, color)
        self.trail_timer = 0
    
    def update(self, dt: float):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.trail_timer += dt
        
        # Usuń pocisk poza ekranem
        if (self.y < -50 or self.y > SCREEN_HEIGHT + 50 or 
            self.x < -50 or self.x > SCREEN_WIDTH + 50):
            self.active = False

class Player(GameObject):
    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.width = 48
        self.height = 48
        self.speed = 300
        self.health = 100
        self.max_health = 100
        self.shield = 0
        self.max_shield = 50
        self.shoot_cooldown = 0
        self.shoot_rate = 0.2
        self.focus_mode = False
        self.invulnerable_time = 0
        
        # Ulepszenia
        self.rapid_fire = False
        self.wide_shot = False
        self.piercing_shot = False
        self.shield_boost = False
        
        # Załaduj sprite
        self.sprite = load_image(os.path.join(GFX_DIR, "player.png"),
                               lambda: make_neon_ship(48, NEON_BLUE))
    
    def update(self, dt: float):
        # Cooldowny
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= dt
        if self.invulnerable_time > 0:
            self.invulnerable_time -= dt
        
        # Regeneracja tarczy
        if self.shield < self.max_shield:
            self.shield += 20 * dt
            self.shield = min(self.shield, self.max_shield)
    
    def move(self, dx: float, dt: float):
        """Ruch gracza w poziomie"""
        speed = self.speed
        if self.focus_mode:
            speed *= 0.5  # Tryb focus - wolniejszy, precyzyjny ruch
        
        self.x += dx * speed * dt
        self.x = max(self.width // 2, min(SCREEN_WIDTH - self.width // 2, self.x))
    
    def shoot(self) -> List[Bullet]:
        """Strzał gracza"""
        if self.shoot_cooldown > 0:
            return []
        
        bullets = []
        shoot_rate = self.shoot_rate
        if self.rapid_fire:
            shoot_rate *= 0.5
        
        self.shoot_cooldown = shoot_rate
        
        if self.wide_shot:
            # Potrójny strzał
            for angle in [-0.3, 0, 0.3]:
                vx = 400 * math.sin(angle)
                vy = -400 * math.cos(angle)
                bullet = Bullet(self.x, self.y - 20, (vx, vy), NEON_BLUE, True)
                bullets.append(bullet)
        else:
            # Pojedynczy strzał
            bullet = Bullet(self.x, self.y - 20, (0, -400), NEON_BLUE, True)
            bullets.append(bullet)
        
        return bullets
    
    def take_damage(self, damage: int) -> bool:
        """Otrzymuje obrażenia, zwraca True jeśli gracz został zniszczony"""
        if self.invulnerable_time > 0:
            return False
        
        if self.shield > 0:
            self.shield -= damage
            if self.shield < 0:
                self.health += self.shield  # Przenos pozostałe obrażenia na życie
                self.shield = 0
        else:
            self.health -= damage
        
        self.invulnerable_time = 1.0  # 1 sekunda niewrażliwości
        return self.health <= 0
    
    def heal(self, amount: int):
        """Leczy gracza"""
        self.health = min(self.max_health, self.health + amount)
    
    def add_shield(self, amount: int):
        """Dodaje tarczę"""
        self.shield = min(self.max_shield, self.shield + amount)

class Enemy(GameObject):
    def __init__(self, x: float, y: float, enemy_type: int = 0, round_num: int = 1):
        super().__init__(x, y)
        self.enemy_type = enemy_type
        self.health = 1 + round_num // 3
        self.speed = 50 + round_num * 5
        self.shoot_cooldown = 0
        self.shoot_rate = 2.0 + random.uniform(-0.5, 0.5)
        self.move_pattern = random.choice(['straight', 'zigzag', 'dive'])
        self.pattern_timer = 0
        self.original_x = x
        
        # Kolor zależny od rundy
        colors = [NEON_PINK, NEON_GREEN, NEON_ORANGE, NEON_PURPLE, NEON_RED, NEON_YELLOW]
        color = colors[round_num % len(colors)]
        
        # Załaduj sprite
        sprite_path = os.path.join(GFX_DIR, f"enemy{enemy_type + 1}.png")
        self.sprite = load_image(sprite_path,
                               lambda: make_neon_enemy(32, color, round_num % 3))
    
    def update(self, dt: float):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= dt
        
        self.pattern_timer += dt
        
        # Ruch według wzorca
        if self.move_pattern == 'straight':
            self.y += self.speed * dt
        elif self.move_pattern == 'zigzag':
            self.y += self.speed * dt
            self.x = self.original_x + 50 * math.sin(self.pattern_timer * 3)
        elif self.move_pattern == 'dive':
            if self.pattern_timer < 2:
                self.y += self.speed * 0.5 * dt
            else:
                self.y += self.speed * 2 * dt
        
        # Usuń wroga poza ekranem
        if self.y > SCREEN_HEIGHT + 50:
            self.active = False
    
    def shoot(self) -> Optional[Bullet]:
        """Strzał wroga"""
        if self.shoot_cooldown > 0:
            return None
        
        if random.random() < 0.3:  # 30% szansy na strzał co cykl
            self.shoot_cooldown = self.shoot_rate
            return Bullet(self.x, self.y + 20, (0, 200), NEON_RED, False)
        
        return None
    
    def take_damage(self, damage: int) -> bool:
        """Otrzymuje obrażenia, zwraca True jeśli wróg został zniszczony"""
        self.health -= damage
        return self.health <= 0

# ==================== SYSTEM ULEPSZEŃ ====================

@dataclass
class Upgrade:
    name: str
    description: str
    effect: str
    icon_color: Tuple[int, int, int]

class UpgradeSystem:
    def __init__(self):
        self.available_upgrades = [
            Upgrade("Szybkostrzelność", "Podwaja szybkość strzału", "rapid_fire", NEON_ORANGE),
            Upgrade("Potrójny Strzał", "Strzela trzema pociskami", "wide_shot", NEON_GREEN),
            Upgrade("Wzmocniona Tarcza", "Zwiększa maksymalną tarczę", "shield_boost", NEON_BLUE),
            Upgrade("Regeneracja", "Przywraca 30 punktów życia", "heal", NEON_PINK),
            Upgrade("Przebijający Strzał", "Pociski przebijają wrogów", "piercing_shot", NEON_PURPLE),
        ]
    
    def get_random_upgrades(self, count: int = 3) -> List[Upgrade]:
        """Zwraca losowe ulepszenia"""
        return random.sample(self.available_upgrades, min(count, len(self.available_upgrades)))
    
    def apply_upgrade(self, player: Player, upgrade: Upgrade):
        """Aplikuje ulepszenie do gracza"""
        if upgrade.effect == "rapid_fire":
            player.rapid_fire = True
        elif upgrade.effect == "wide_shot":
            player.wide_shot = True
        elif upgrade.effect == "shield_boost":
            player.max_shield += 25
            player.add_shield(25)
        elif upgrade.effect == "heal":
            player.heal(30)
        elif upgrade.effect == "piercing_shot":
            player.piercing_shot = True

# ==================== GŁÓWNA KLASA GRY ====================

class NeonInvaders:
    def __init__(self):
        pygame.init()
        pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)  # macOS optymalizacja
        pygame.mixer.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Managery systemów
        self.audio = AudioManager()
        self.particles = ParticleSystem()
        self.upgrades = UpgradeSystem()
        
        # Stan gry
        self.state = GameState.MENU
        self.round_num = 1
        self.score = 0
        self.combo = 0
        self.combo_timer = 0
        
        # Obiekty gry
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.enemies: List[Enemy] = []
        self.bullets: List[Bullet] = []
        self.enemy_bullets: List[Bullet] = []
        
        # Screen shake
        self.shake_intensity = 0
        
        # UI
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Menu ulepszeń
        self.available_upgrades = []
        self.selected_upgrade = 0
        
        self.audio.start_music()
    
    def screenshake_offset(self) -> Tuple[int, int]:
        """Oblicza offset dla screen shake"""
        if self.shake_intensity <= 0:
            return (0, 0)
        
        offset_x = random.randint(-self.shake_intensity, self.shake_intensity)
        offset_y = random.randint(-self.shake_intensity, self.shake_intensity)
        self.shake_intensity = max(0, self.shake_intensity - 1)
        return (offset_x, offset_y)
    
    def add_screenshake(self, intensity: int):
        """Dodaje screen shake"""
        self.shake_intensity = max(self.shake_intensity, intensity)
    
    def spawn_enemy_wave(self):
        """Generuje falę wrogów"""
        self.enemies.clear()
        
        # Liczba wrogów zależy od rundy
        enemy_count = 5 + self.round_num * 2
        rows = min(3 + self.round_num // 3, 5)
        cols = enemy_count // rows
        
        for row in range(rows):
            for col in range(cols):
                x = 100 + col * 80
                y = 50 + row * 60
                enemy_type = row % 3
                enemy = Enemy(x, y, enemy_type, self.round_num)
                self.enemies.append(enemy)
    
    def handle_input(self):
        """Obsługuje input z klawiatury"""
        keys = pygame.key.get_pressed()
        dt = self.clock.get_time() / 1000.0
        
        if self.state == GameState.PLAYING:
            # Ruch gracza
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.player.move(-1, dt)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.player.move(1, dt)
            
            # Tryb focus
            self.player.focus_mode = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
            
            # Strzał
            if keys[pygame.K_SPACE]:
                new_bullets = self.player.shoot()
                self.bullets.extend(new_bullets)
                if new_bullets:
                    self.audio.play_sound('shoot', 0.5)
        
        elif self.state == GameState.UPGRADE:
            # Nawigacja w menu ulepszeń
            pass  # Obsługiwane w handle_events
    
    def handle_events(self):
        """Obsługuje eventy pygame"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                    elif self.state == GameState.MENU:
                        self.running = False
                
                elif event.key == pygame.K_p and self.state == GameState.PLAYING:
                    self.state = GameState.PAUSED
                
                elif event.key == pygame.K_RETURN:
                    if self.state == GameState.MENU:
                        self.start_new_game()
                    elif self.state == GameState.GAME_OVER:
                        self.state = GameState.MENU
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                
                elif self.state == GameState.UPGRADE:
                    if event.key == pygame.K_UP:
                        self.selected_upgrade = (self.selected_upgrade - 1) % len(self.available_upgrades)
                    elif event.key == pygame.K_DOWN:
                        self.selected_upgrade = (self.selected_upgrade + 1) % len(self.available_upgrades)
                    elif event.key == pygame.K_RETURN:
                        self.apply_selected_upgrade()
    
    def start_new_game(self):
        """Rozpoczyna nową grę"""
        self.state = GameState.PLAYING
        self.round_num = 1
        self.score = 0
        self.combo = 0
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.bullets.clear()
        self.enemy_bullets.clear()
        self.spawn_enemy_wave()
    
    def apply_selected_upgrade(self):
        """Aplikuje wybrane ulepszenie"""
        if self.available_upgrades:
            upgrade = self.available_upgrades[self.selected_upgrade]
            self.upgrades.apply_upgrade(self.player, upgrade)
            self.audio.play_sound('powerup')
            self.round_num += 1
            self.spawn_enemy_wave()
            self.state = GameState.PLAYING
    
    def update_game(self, dt: float):
        """Aktualizuje logikę gry"""
        if self.state != GameState.PLAYING:
            return
        
        # Aktualizuj combo timer
        if self.combo_timer > 0:
            self.combo_timer -= dt
        else:
            self.combo = 0
        
        # Aktualizuj gracza
        self.player.update(dt)
        
        # Aktualizuj pociski gracza
        for bullet in self.bullets[:]:
            bullet.update(dt)
            if not bullet.active:
                self.bullets.remove(bullet)
            elif bullet.trail_timer >= 0.05:
                self.particles.add_trail(bullet.x, bullet.y, 0, bullet.vy, NEON_BLUE)
                bullet.trail_timer = 0
        
        # Aktualizuj wrogów
        for enemy in self.enemies[:]:
            enemy.update(dt)
            if not enemy.active:
                self.enemies.remove(enemy)
            else:
                # Strzał wroga
                enemy_bullet = enemy.shoot()
                if enemy_bullet:
                    self.enemy_bullets.append(enemy_bullet)
        
        # Aktualizuj pociski wrogów
        for bullet in self.enemy_bullets[:]:
            bullet.update(dt)
            if not bullet.active:
                self.enemy_bullets.remove(bullet)
            elif bullet.trail_timer >= 0.1:
                self.particles.add_trail(bullet.x, bullet.y, 0, bullet.vy, NEON_RED)
                bullet.trail_timer = 0
        
        # Kolizje pociski gracza vs wrogowie
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if bullet.get_rect().colliderect(enemy.get_rect()):
                    if enemy.take_damage(1):
                        # Wróg zniszczony
                        self.score += 10 * (1 + self.combo)
                        self.combo += 1
                        self.combo_timer = 3.0
                        self.particles.add_explosion(enemy.x, enemy.y, NEON_ORANGE, 15)
                        self.audio.play_sound('explosion', 0.7)
                        self.add_screenshake(3)
                        self.enemies.remove(enemy)
                    else:
                        # Wróg trafiony
                        self.particles.add_explosion(enemy.x, enemy.y, NEON_YELLOW, 5)
                        self.audio.play_sound('hit', 0.5)
                    
                    if not self.player.piercing_shot:
                        self.bullets.remove(bullet)
                        break
        
        # Kolizje pociski wrogów vs gracz
        for bullet in self.enemy_bullets[:]:
            if bullet.get_rect().colliderect(self.player.get_rect()):
                if self.player.take_damage(10):
                    # Gracz zniszczony
                    self.state = GameState.GAME_OVER
                    self.particles.add_explosion(self.player.x, self.player.y, NEON_BLUE, 30)
                    self.audio.play_sound('explosion')
                    self.add_screenshake(10)
                else:
                    self.particles.add_explosion(self.player.x, self.player.y, NEON_PINK, 8)
                    self.audio.play_sound('hit')
                    self.add_screenshake(5)
                
                self.enemy_bullets.remove(bullet)
        
        # Kolizje wrogowie vs gracz
        for enemy in self.enemies[:]:
            if enemy.get_rect().colliderect(self.player.get_rect()):
                if self.player.take_damage(20):
                    self.state = GameState.GAME_OVER
                    self.particles.add_explosion(self.player.x, self.player.y, NEON_BLUE, 30)
                    self.audio.play_sound('explosion')
                    self.add_screenshake(10)
                else:
                    self.particles.add_explosion(enemy.x, enemy.y, NEON_ORANGE, 10)
                    self.audio.play_sound('hit')
                    self.add_screenshake(8)
                
                self.enemies.remove(enemy)
        
        # Sprawdź koniec rundy
        if not self.enemies:
            self.state = GameState.UPGRADE
            self.available_upgrades = self.upgrades.get_random_upgrades()
            self.selected_upgrade = 0
        
        # Aktualizuj cząsteczki
        self.particles.update(dt)
    
    def draw_hud(self):
        """Rysuje interfejs użytkownika"""
        # Pasek życia
        health_width = 200
        health_height = 20
        health_x = 20
        health_y = 20
        
        # Tło paska życia
        pygame.draw.rect(self.screen, WHITE, 
                        (health_x - 2, health_y - 2, health_width + 4, health_height + 4))
        pygame.draw.rect(self.screen, BLACK, 
                        (health_x, health_y, health_width, health_height))
        
        # Pasek życia
        health_fill = (self.player.health / self.player.max_health) * health_width
        pygame.draw.rect(self.screen, NEON_GREEN, 
                        (health_x, health_y, health_fill, health_height))
        
        # Pasek tarczy
        if self.player.max_shield > 0:
            shield_y = health_y + health_height + 5
            shield_fill = (self.player.shield / self.player.max_shield) * health_width
            pygame.draw.rect(self.screen, BLACK, 
                            (health_x, shield_y, health_width, health_height // 2))
            pygame.draw.rect(self.screen, NEON_BLUE, 
                            (health_x, shield_y, shield_fill, health_height // 2))
        
        # Punkty
        score_text = self.font.render(f"Punkty: {self.score}", True, WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH - 250, 20))
        
        # Combo
        if self.combo > 1:
            combo_text = self.font.render(f"Combo x{self.combo}", True, NEON_YELLOW)
            self.screen.blit(combo_text, (SCREEN_WIDTH - 250, 60))
        
        # Runda
        round_text = self.font.render(f"Runda: {self.round_num}", True, WHITE)
        self.screen.blit(round_text, (SCREEN_WIDTH // 2 - 50, 20))
    
    def draw_menu(self):
        """Rysuje menu główne"""
        self.screen.fill(BLACK)
        
        title = self.font.render("NEON INVADERS", True, NEON_PINK)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)
        
        subtitle = self.small_font.render("Naciśnij ENTER aby rozpocząć", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(subtitle, subtitle_rect)
        
        controls = [
            "Sterowanie:",
            "Strzałki/A,D - ruch",
            "Spacja - strzał",
            "Shift - tryb focus",
            "P - pauza",
            "Esc - wyjście"
        ]
        
        y_offset = SCREEN_HEIGHT // 2 + 100
        for line in controls:
            text = self.small_font.render(line, True, NEON_BLUE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 30
    
    def draw_upgrade_menu(self):
        """Rysuje menu ulepszeń"""
        self.screen.fill(BLACK)
        
        title = self.font.render(f"Runda {self.round_num} zakończona!", True, NEON_GREEN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        subtitle = self.small_font.render("Wybierz ulepszenie:", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Lista ulepszeń
        y_start = 200
        for i, upgrade in enumerate(self.available_upgrades):
            color = NEON_YELLOW if i == self.selected_upgrade else WHITE
            
            # Nazwa ulepszenia
            name_text = self.font.render(upgrade.name, True, color)
            name_rect = name_text.get_rect(center=(SCREEN_WIDTH // 2, y_start + i * 80))
            self.screen.blit(name_text, name_rect)
            
            # Opis ulepszenia
            desc_text = self.small_font.render(upgrade.description, True, color)
            desc_rect = desc_text.get_rect(center=(SCREEN_WIDTH // 2, y_start + i * 80 + 30))
            self.screen.blit(desc_text, desc_rect)
            
            # Ikona ulepszenia
            icon = make_neon_blob(32, upgrade.icon_color)
            icon_rect = icon.get_rect(center=(SCREEN_WIDTH // 2 - 150, y_start + i * 80 + 15))
            self.screen.blit(icon, icon_rect)
        
        # Instrukcja
        instruction = self.small_font.render("Strzałki - wybór, ENTER - potwierdź", True, NEON_BLUE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(instruction, instruction_rect)
    
    def draw_pause_menu(self):
        """Rysuje menu pauzy"""
        # Półprzezroczyste tło
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.font.render("PAUZA", True, NEON_YELLOW)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(pause_text, pause_rect)
        
        instruction = self.small_font.render("Naciśnij P lub ENTER aby kontynuować", True, WHITE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(instruction, instruction_rect)
    
    def draw_game_over(self):
        """Rysuje ekran końca gry"""
        self.screen.fill(BLACK)
        
        game_over_text = self.font.render("KONIEC GRY", True, NEON_RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(game_over_text, game_over_rect)
        
        score_text = self.font.render(f"Wynik: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(score_text, score_rect)
        
        round_text = self.font.render(f"Osiągnięto rundę: {self.round_num}", True, WHITE)
        round_rect = round_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(round_text, round_rect)
        
        instruction = self.small_font.render("Naciśnij ENTER aby wrócić do menu", True, NEON_BLUE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(instruction, instruction_rect)
    
    def draw(self):
        """Główna funkcja rysowania"""
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.UPGRADE:
            self.draw_upgrade_menu()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        else:
            # Gra lub pauza
            self.screen.fill(BLACK)
            
            # Oblicz offset dla screen shake
            shake_offset = self.screenshake_offset()
            
            # Rysuj obiekty gry
            self.player.draw(self.screen, shake_offset)
            
            for enemy in self.enemies:
                enemy.draw(self.screen, shake_offset)
            
            for bullet in self.bullets:
                bullet.draw(self.screen, shake_offset)
            
            for bullet in self.enemy_bullets:
                bullet.draw(self.screen, shake_offset)
            
            # Rysuj cząsteczki
            self.particles.draw(self.screen)
            
            # Rysuj HUD
            self.draw_hud()
            
            # Rysuj menu pauzy na wierzchu
            if self.state == GameState.PAUSED:
                self.draw_pause_menu()
        
        pygame.display.flip()
    
    def run(self):
        """Główna pętla gry"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            self.handle_events()
            self.handle_input()
            self.update_game(dt)
            self.draw()
        
        pygame.quit()

# ==================== URUCHOMIENIE GRY ====================

if __name__ == "__main__":
    game = NeonInvaders()
    game.run()
