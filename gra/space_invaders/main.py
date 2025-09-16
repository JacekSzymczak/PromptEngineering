import math
import random
import sys

import pygame

from . import settings as S


class ScreenShake:
    def __init__(self):
        self.magnitude = 0.0

    def add(self, amount: float) -> None:
        self.magnitude = min(S.SCREEN_SHAKE_MAX, self.magnitude + amount)

    def update(self) -> None:
        if self.magnitude > 0:
            self.magnitude = max(0.0, self.magnitude / S.SCREEN_SHAKE_DECAY)

    def get_offset(self) -> tuple[int, int]:
        if self.magnitude <= 0:
            return 0, 0
        return (
            int(random.uniform(-self.magnitude, self.magnitude)),
            int(random.uniform(-self.magnitude, self.magnitude)),
        )


class Starfield:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.stars = [
            [random.randint(0, width - 1), random.randint(0, height - 1), random.choice([1, 2, 3])]
            for _ in range(S.STAR_COUNT)
        ]

    def update(self):
        for star in self.stars:
            star[1] += star[2]
            if star[1] >= self.height:
                star[0] = random.randint(0, self.width - 1)
                star[1] = 0
                star[2] = random.choice([1, 2, 3])

    def draw(self, surf: pygame.Surface):
        for x, y, spd in self.stars:
            c = max(140, 220 - spd * 20)
            pygame.draw.circle(surf, (c, c, c), (x, y), spd // 2 + 1)


class Player:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.width = S.PLAYER_WIDTH
        self.height = S.PLAYER_HEIGHT
        self.speed = S.PLAYER_SPEED
        self.health = S.PLAYER_HEALTH
        self.cooldown = 0

    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self, dx: int):
        self.x = max(0, min(S.SCREEN_WIDTH - self.width, self.x + dx * self.speed))

    def update(self):
        if self.cooldown > 0:
            self.cooldown -= 1

    def can_shoot(self) -> bool:
        return self.cooldown == 0

    def shoot(self) -> "Bullet":
        self.cooldown = 10
        return Bullet(self.x + self.width // 2 - S.BULLET_WIDTH // 2, self.y - 4, -1, owner="player")

    def draw(self, surf: pygame.Surface):
        body = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surf, S.GREEN, body, border_radius=6)
        pygame.draw.polygon(
            surf,
            S.CYAN,
            [
                (self.x + self.width // 2, self.y - 8),
                (self.x + 8, self.y + 6),
                (self.x + self.width - 8, self.y + 6),
            ],
        )
        pygame.draw.rect(
            surf,
            (255, 255, 255),
            (self.x + self.width // 2 - 10, self.y + 8, 20, 6),
            border_radius=3,
        )


class Enemy:
    def __init__(self, x: int, y: int, speed_scale: float = 1.0):
        self.x = x
        self.y = y
        self.width = S.ENEMY_WIDTH
        self.height = S.ENEMY_HEIGHT
        self.direction = 1
        self.base_speed = S.ENEMY_BASE_SPEED * speed_scale

    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self):
        self.x += self.direction * self.base_speed

    def step_down(self):
        self.direction *= -1
        self.y += S.ENEMY_STEP_DOWN

    def draw(self, surf: pygame.Surface):
        r = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surf, S.PURPLE, r, border_radius=6)
        pygame.draw.circle(surf, S.RED, (self.x + 10, self.y + 10), 6)
        pygame.draw.circle(surf, S.RED, (self.x + self.width - 10, self.y + 10), 6)


class Bullet:
    def __init__(self, x: int, y: int, direction: int, owner: str):
        self.x = x
        self.y = y
        self.direction = direction  # -1 w górę, +1 w dół
        self.width = S.BULLET_WIDTH
        self.height = S.BULLET_HEIGHT
        self.owner = owner

    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self):
        self.y += S.BULLET_SPEED * (1 if self.direction > 0 else -1)

    def offscreen(self) -> bool:
        return self.y < -self.height or self.y > S.SCREEN_HEIGHT + self.height

    def draw(self, surf: pygame.Surface):
        color = S.YELLOW if self.owner == "player" else S.ORANGE
        pygame.draw.rect(surf, color, (self.x, self.y, self.width, self.height), border_radius=2)


class Game:
    def __init__(self):
        pygame.init()
        # Bezpieczna inicjalizacja audio (może się nie udać na niektórych systemach)
        self.audio_ok = True
        try:
            pygame.mixer.init()
        except Exception:
            self.audio_ok = False
        self.screen = pygame.display.set_mode((S.SCREEN_WIDTH, S.SCREEN_HEIGHT))
        pygame.display.set_caption("Space Invaders ✨")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(S.FONT_NAME, 32)
        self.small_font = pygame.font.Font(S.FONT_NAME, 22)

        self.starfield = Starfield(S.SCREEN_WIDTH, S.SCREEN_HEIGHT)
        self.shake = ScreenShake()

        self.reset()

        # Audio placeholders (syntetyczne tony, żeby nie wymagać plików)
        if self.audio_ok:
            try:
                self.snd_shoot = self._sine_sound(640, 0.06)
                self.snd_hit = self._sine_sound(220, 0.08)
                self.snd_lose = self._sine_sound(100, 0.25)
            except Exception:
                self.audio_ok = False
                self.snd_shoot = None
                self.snd_hit = None
                self.snd_lose = None
        else:
            self.snd_shoot = None
            self.snd_hit = None
            self.snd_lose = None

    def _sine_sound(self, freq: int, duration: float) -> pygame.mixer.Sound:
        sample_rate = 44100
        n_samples = int(duration * sample_rate)
        buf = bytearray()
        amp = 127
        for i in range(n_samples):
            t = i / sample_rate
            val = int(amp + amp * math.sin(2 * math.pi * freq * t))
            buf += bytes([val, val])
        snd = pygame.mixer.Sound(buffer=bytes(buf))
        snd.set_volume(S.SFX_VOLUME)
        return snd

    def reset(self):
        self.state = "menu"  # menu | playing | gameover
        self.score = 0
        self.level = 1
        self.player = Player(S.SCREEN_WIDTH // 2 - S.PLAYER_WIDTH // 2, S.SCREEN_HEIGHT - 80)
        self.bullets: list[Bullet] = []
        self.enemy_bullets: list[Bullet] = []
        self.enemies: list[Enemy] = []
        self.enemy_timer = 0
        self.spawn_wave()

    def spawn_wave(self):
        self.enemies.clear()
        rows = S.ENEMY_ROWS_START + self.level - 1
        for r in range(rows):
            for c in range(S.ENEMY_COLS):
                x = 40 + c * S.ENEMY_SPACING_X
                y = S.ENEMY_START_Y + r * S.ENEMY_SPACING_Y
                self.enemies.append(Enemy(x, y, speed_scale=1.0 + (self.level - 1) * 0.15))

    def run(self):
        while True:
            self.clock.tick(S.FPS)
            self.handle_events()
            self.update()
            self.draw()

    def handle_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if e.type == pygame.KEYDOWN:
                if self.state == "menu" and e.key == pygame.K_SPACE:
                    self.state = "playing"
                elif self.state == "gameover" and e.key == pygame.K_SPACE:
                    self.reset()

        keys = pygame.key.get_pressed()
        if self.state == "playing":
            dx = (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
            self.player.move(dx)
            if keys[pygame.K_SPACE] and self.player.can_shoot():
                self.bullets.append(self.player.shoot())
                if self.snd_shoot and self.audio_ok:
                    self.snd_shoot.play()

    def update(self):
        self.starfield.update()
        if self.state != "playing":
            return

        self.player.update()

        # Enemy movement sweeping and step down
        change_dir = False
        for enemy in self.enemies:
            enemy.move()
            if enemy.x <= 8 or enemy.x + enemy.width >= S.SCREEN_WIDTH - 8:
                change_dir = True
        if change_dir:
            for enemy in self.enemies:
                enemy.step_down()

        # Enemy shooting
        self.enemy_timer += 1
        if self.enemy_timer >= S.ENEMY_FIRE_INTERVAL_FRAMES:
            self.enemy_timer = 0
            if self.enemies:
                shooter = random.choice(self.enemies)
                self.enemy_bullets.append(
                    Bullet(shooter.x + shooter.width // 2 - S.BULLET_WIDTH // 2, shooter.y + shooter.height + 2, 1, owner="enemy")
                )

        # Bullets update
        for b in self.bullets[:]:
            b.update()
            if b.offscreen():
                self.bullets.remove(b)
        for b in self.enemy_bullets[:]:
            b.update()
            if b.offscreen():
                self.enemy_bullets.remove(b)

        # Collisions player bullets vs enemies
        for b in self.bullets[:]:
            for en in self.enemies[:]:
                if b.rect().colliderect(en.rect()):
                    self.bullets.remove(b)
                    self.enemies.remove(en)
                    self.score += 10
                    self.shake.add(4)
                    if self.snd_hit and self.audio_ok:
                        self.snd_hit.play()
                    break

        # Enemy bullets vs player
        for b in self.enemy_bullets[:]:
            if b.rect().colliderect(self.player.rect()):
                self.enemy_bullets.remove(b)
                self.player.health -= 1
                self.shake.add(6)
                if self.player.health <= 0:
                    self.state = "gameover"
                    if self.snd_lose and self.audio_ok:
                        self.snd_lose.play()

        # Lose if enemies reach player line
        for en in self.enemies:
            if en.y + en.height >= self.player.y - 10:
                self.state = "gameover"
                if self.snd_lose and self.audio_ok:
                    self.snd_lose.play()
                break

        # Next wave
        if not self.enemies:
            self.level += 1
            self.spawn_wave()

        # Update screenshake
        self.shake.update()

    def draw(self):
        self.screen.fill(S.BLACK)
        self.starfield.draw(self.screen)

        ox, oy = self.shake.get_offset()
        surface = self.screen

        if self.state == "menu":
            self._draw_title(surface)
        elif self.state == "playing":
            self._draw_play(surface, ox, oy)
        elif self.state == "gameover":
            self._draw_gameover(surface)

        pygame.display.flip()

    def _draw_title(self, surf: pygame.Surface):
        title = self.font.render("SPACE INVADERS", True, S.WHITE)
        rect = title.get_rect(center=(S.SCREEN_WIDTH // 2, S.SCREEN_HEIGHT // 2 - 60))
        surf.blit(title, rect)

        hint = self.small_font.render("Naciśnij SPACJĘ, aby rozpocząć", True, S.WHITE)
        hint_rect = hint.get_rect(center=(S.SCREEN_WIDTH // 2, S.SCREEN_HEIGHT // 2 + 10))
        surf.blit(hint, hint_rect)

        controls = self.small_font.render("Sterowanie: ← → (ruch), SPACJA (strzał)", True, S.WHITE)
        controls_rect = controls.get_rect(center=(S.SCREEN_WIDTH // 2, S.SCREEN_HEIGHT // 2 + 40))
        surf.blit(controls, controls_rect)

    def _draw_play(self, surf: pygame.Surface, ox: int, oy: int):
        # Entities
        for en in self.enemies:
            en.draw(surf)
        self.player.draw(surf)
        for b in self.bullets:
            b.draw(surf)
        for b in self.enemy_bullets:
            b.draw(surf)

        # UI
        self._draw_ui(surf)

    def _draw_gameover(self, surf: pygame.Surface):
        over = self.font.render("KONIEC GRY", True, S.RED)
        rect = over.get_rect(center=(S.SCREEN_WIDTH // 2, S.SCREEN_HEIGHT // 2 - 50))
        surf.blit(over, rect)

        score = self.font.render(f"Wynik: {self.score}", True, S.WHITE)
        score_rect = score.get_rect(center=(S.SCREEN_WIDTH // 2, S.SCREEN_HEIGHT // 2))
        surf.blit(score, score_rect)

        hint = self.small_font.render("Naciśnij SPACJĘ, aby wrócić do menu", True, S.WHITE)
        hint_rect = hint.get_rect(center=(S.SCREEN_WIDTH // 2, S.SCREEN_HEIGHT // 2 + 50))
        surf.blit(hint, hint_rect)

    def _draw_ui(self, surf: pygame.Surface):
        score = self.small_font.render(f"Punkty: {self.score}", True, S.WHITE)
        lvl = self.small_font.render(f"Poziom: {self.level}", True, S.WHITE)
        hp = self.small_font.render(f"Życia: {self.player.health}", True, S.WHITE)
        surf.blit(score, (12, 10))
        surf.blit(lvl, (12, 36))
        surf.blit(hp, (12, 62))


def main():
    Game().run()


if __name__ == "__main__":
    main()


