# Space Invaders (Python, Pygame)

Wersja konkursowa Space Invaders napisana w Pythonie z użyciem Pygame.

## Wymagania

- Python 3.10+
- macOS (działa też na Linux/Windows)

## Instalacja

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uruchomienie

Uruchom z katalogu głównego repozytorium:

```bash
python -m gra.space_invaders.main
```

Sterowanie: `←` `→` – ruch, `SPACJA` – strzał. `SPACJA` również startuje grę i wznawia po przegranej.

## Funkcje

- Dynamiczne fale przeciwników, rosnący poziom trudności
- Ekran tytułowy i ekran końca gry
- Efekty wizualne: pole gwiezdne, wstrząsy ekranu, cząstki trafień
- Efekty audio generowane syntezą (bez plików dźwiękowych)

## Struktura

- `settings.py` – stałe i parametry gry
- `main.py` – pętla gry, stany, rendering, logika
- `entities.py` – gracz, przeciwnicy, pociski, generowanie fal
- `effects.py` – gwiazdy, cząstki, wstrząsy ekranu
- `audio.py` – prosta synteza dźwięku (SFX)

## Uwagi

- Wszystkie nowe napisy i komunikaty są w UTF-8 (polskie znaki).
- Jeżeli dźwięk nie działa, upewnij się, że `pygame.mixer` może otworzyć urządzenie audio.
