import math
from typing import Optional

import pygame

from . import settings as S


def init_mixer():
    if not pygame.mixer.get_init():
        pygame.mixer.init()


def generate_tone(freq: int, duration: float, volume: float = None) -> pygame.mixer.Sound:
    sample_rate = 44100
    n = int(duration * sample_rate)
    buf = bytearray()
    amp = 127
    for i in range(n):
        t = i / sample_rate
        val = int(amp + amp * math.sin(2 * math.pi * freq * t))
        buf += bytes([val, val])
    snd = pygame.mixer.Sound(buffer=bytes(buf))
    snd.set_volume(S.SFX_VOLUME if volume is None else volume)
    return snd


class Audio:
    def __init__(self):
        init_mixer()
        self.shoot = generate_tone(700, 0.06)
        self.hit = generate_tone(220, 0.08)
        self.lose = generate_tone(110, 0.25)
        self.step = generate_tone(160, 0.05, volume=0.25)

    def play(self, sound: Optional[pygame.mixer.Sound]):
        if sound:
            sound.play()


