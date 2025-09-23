# PROMPT DO IMPLEMENTACJI GRY SPACE INVADERS

## #ROLA
Jesteś ekspertem programistą gier w Pythonie z wieloletnim doświadczeniem w tworzeniu klasycznych gier arcade. Specjalizujesz się w bibliotece Pygame i jesteś znany z tworzenia atrakcyjnych wizualnie gier retro z dbałością o szczegóły graficzne i dźwiękowe.

## #KONTEKST
Tworzysz grę Space Invaders dla społeczności retro-gamerów, którzy cenią sobie klasyczne doświadczenia gaming z lat 80-tych. Gra ma być nostalgiczna, ale z nowoczesnymi ulepszeniami wizualnymi. Projekt ma być demonstracją umiejętności tworzenia kompletnej gry w jednym pliku Python.

## #ZADANIE
Zaimplementuj kompletną grę Space Invaders w jednym pliku Python używając biblioteki Pygame. Gra musi zawierać:

**Podstawowe mechaniki:**
- Sterowanie statkiem gracza (strzałki lewo/prawo + spacja do strzału)
- System wrogów z różnymi typami (różniących się wyglądem i prędkością)
- System punktów i żyć gracza
- Progresywna trudność między rundami (zwiększona prędkość wrogów)
- Power-up: szybsze strzelanie

**Elementy wizualne:**
- Paleta kolorów inspirowana latami 80-tymi (neonowe, żywe kolory)
- Styl retro pixel art
- Podstawowe efekty wizualne (animacje wybuchów)
- Prosta zmiana graficzna wrogów w kolejnych rundach

**Efekty dźwiękowe:**
- Generowane programowo (bez zewnętrznych plików audio)
- Podstawowe dźwięki: strzał, zniszczenie wroga, zniszczenie gracza

## #FORMAT
Dostarcz:
1. **Jeden kompletny plik .py** z całą implementacją gry
2. **Komentarze w języku polskim** wyjaśniające kluczowe sekcje kodu
3. **Instrukcje uruchomienia** na początku pliku jako komentarz
4. **Listę wymaganych bibliotek** (pygame)

## #OGRANICZENIA
- **Jeden plik:** Cała gra musi być w jednym pliku .py
- **Minimalne zależności:** Tylko Pygame + standardowe biblioteki Python
- **Bez zapisów:** Gra nie zapisuje wyników między sesjami
- **Prostota:** Nie przesadzaj z zaawansowanymi elementami - priorytet na działającą, atrakcyjną grę
- **Kompatybilność:** Kod musi działać na macOS
- **Kodowanie:** Użyj UTF-8 dla wszystkich stringów, szczególnie polskich znaków

## #PRZYKŁADY

**Struktura kodu:**
```python
# Space Invaders - Retro Game
# Uruchomienie: python space_invaders.py
# Wymagania: pip install pygame

import pygame
import random
import math

# Stałe gry
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
# Kolory w stylu lat 80-tych
NEON_PINK = (255, 20, 147)
CYBER_CYAN = (0, 255, 255)
# ... dalszy kod
```

**Przykładowe efekty:**
- Wybuchy: Kolorowe cząsteczki rozlatujące się w różnych kierunkach
- Dźwięki: Użycie pygame.mixer dla prostych tonów sinusoidalnych
- Animacje: Płynne przejścia kolorów, pulsujące elementy

**Mechanika poziomów:**
- Runda 1: Podstawowa prędkość wrogów, standardowy wygląd
- Runda 2+: Zwiększona prędkość o 20%, zmienione kolory wrogów
- Power-up pojawia się co kilka zniszczonych wrogów

Stwórz grę, która będzie nostalgicznym hołdem dla klasycznych Space Invaders, ale z nowoczesnym polskim koderem! 🚀
