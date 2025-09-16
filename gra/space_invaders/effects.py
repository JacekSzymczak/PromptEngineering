import random
from dataclasses import dataclass
from typing import List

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


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: int
    color: tuple

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1

    def draw(self, surf: pygame.Surface):
        if self.life > 0:
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), max(1, self.life // 6))


class ParticleSystem:
    def __init__(self):
        self.particles: List[Particle] = []

    def spawn_hit(self, x: int, y: int, color: tuple):
        for _ in range(S.PARTICLE_COUNT_HIT):
            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=random.uniform(-2.2, 2.2),
                    vy=random.uniform(-3.2, -0.2),
                    life=random.randint(12, 22),
                    color=color,
                )
            )

    def update(self):
        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

    def draw(self, surf: pygame.Surface):
        for p in self.particles:
            p.draw(surf)


