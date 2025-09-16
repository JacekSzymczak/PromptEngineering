from __future__ import annotations

from dataclasses import dataclass
from typing import List

import pygame

from . import settings as S


@dataclass
class RectEntity:
    x: int
    y: int
    width: int
    height: int

    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Player(RectEntity):
    def __init__(self, x: int, y: int):
        super().__init__(x, y, S.PLAYER_WIDTH, S.PLAYER_HEIGHT)
        self.speed = S.PLAYER_SPEED
        self.health = S.PLAYER_HEALTH
        self.cooldown = 0

    def update(self):
        if self.cooldown > 0:
            self.cooldown -= 1

    def move(self, dx: int):
        self.x = max(0, min(S.SCREEN_WIDTH - self.width, self.x + dx * self.speed))

    def can_shoot(self) -> bool:
        return self.cooldown == 0

    def shoot(self) -> "Bullet":
        self.cooldown = 10
        return Bullet(self.x + self.width // 2 - S.BULLET_WIDTH // 2, self.y - 4, -1, owner="player")

    def draw(self, surf: pygame.Surface):
        pygame.draw.rect(surf, S.GREEN, (self.x, self.y, self.width, self.height), border_radius=6)


class Enemy(RectEntity):
    def __init__(self, x: int, y: int, speed_scale: float = 1.0):
        super().__init__(x, y, S.ENEMY_WIDTH, S.ENEMY_HEIGHT)
        self.direction = 1
        self.base_speed = S.ENEMY_BASE_SPEED * speed_scale

    def move(self):
        self.x += self.direction * self.base_speed

    def step_down(self):
        self.direction *= -1
        self.y += S.ENEMY_STEP_DOWN

    def draw(self, surf: pygame.Surface):
        pygame.draw.rect(surf, S.PURPLE, (self.x, self.y, self.width, self.height), border_radius=6)


class Bullet(RectEntity):
    def __init__(self, x: int, y: int, direction: int, owner: str):
        super().__init__(x, y, S.BULLET_WIDTH, S.BULLET_HEIGHT)
        self.direction = direction  # -1 w górę, +1 w dół
        self.owner = owner

    def update(self):
        self.y += S.BULLET_SPEED * (1 if self.direction > 0 else -1)

    def offscreen(self) -> bool:
        return self.y < -self.height or self.y > S.SCREEN_HEIGHT + self.height

    def draw(self, surf: pygame.Surface):
        color = S.YELLOW if self.owner == "player" else S.ORANGE
        pygame.draw.rect(surf, color, (self.x, self.y, self.width, self.height), border_radius=2)


def spawn_wave(level: int) -> List[Enemy]:
    enemies: List[Enemy] = []
    rows = S.ENEMY_ROWS_START + level - 1
    for r in range(rows):
        for c in range(S.ENEMY_COLS):
            x = 40 + c * S.ENEMY_SPACING_X
            y = S.ENEMY_START_Y + r * S.ENEMY_SPACING_Y
            enemies.append(Enemy(x, y, speed_scale=1.0 + (level - 1) * 0.15))
    return enemies


