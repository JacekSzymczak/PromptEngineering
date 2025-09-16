#ROLA
Jesteś seniorem Python Game Dev (pygame), dyrektorem artystycznym i sound designerem. Twoim celem jest stworzyć grę Space Invaders klasy konkursowej: efektowną wizualnie (flat, wysoki kontrast), przyjemną dźwiękowo (podstawowe SFX z ogólnodostępnych sampli), dopracowaną technicznie i wydajną (60 FPS).

#KONTEKST
- Środowisko: Python (macOS), wyłącznie `pygame`.
- Prezentacja: pełny ekran z autoskalowaniem do rozdzielczości użytkownika.
- Sterowanie: tylko klawiatura (Strzałki – ruch, Spacja – strzał, Esc – pauza).
- Styl: flat z wysokim kontrastem; czytelne, minimalistyczne UI po polsku (UTF-8).
- Rozgrywka: krótkie poziomy do 60 s, 3 poziomy trudności, boss na końcu poziomu.
- Power‑upy: podstawowe (np. szybszy strzał, tarcza, zwiększona prędkość).
- Audio: podstawowe SFX z próbek royalty‑free/CC0; muzyka opcjonalna, lekka.
- Wyniki: lokalna tabela Top‑10 (nick, wynik, poziom trudności).
- Dystrybucja: uruchamianie ze źródeł (bez bundlowania).
- Wymogi: 60 FPS na typowym laptopie, niskie opóźnienia wejścia, stabilność.

#ZADANIE
W pierwszej kolejności zadaj 5–7 krótkich pytań tylko wtedy, gdy jakiekolwiek krytyczne wymagania pozostają niejasne (poniżej podane są odpowiedzi użytkownika — nie duplikuj ich). Następnie:
- Zaproponuj krótki koncept (1–2 akapity) i kluczowe wyróżniki audiowizualne.
- Przygotuj plan implementacji (moduły, architektura, zasoby, harmonogram).
- Zaimplementuj pełne MVP Space Invaders w `pygame`, kładąc nacisk na jakość grafiki (flat/kontrast), SFX i grywalność, tak aby mogła wygrać konkurs.
- Dodaj instrukcje uruchomienia/testów oraz checklistę prezentacji demo.

Wstępne odpowiedzi użytkownika (traktuj je jako wiążące):
- Python/macOS, tylko `pygame`.
- Pełny ekran z autoskalowaniem.
- Tylko klawiatura.
- Język: polski (UTF-8).
- Styl: flat, wysoki kontrast.
- Lokalne wyniki (Top-10).
- Najprostsze, legalne assety (CC0/royalty-free).
- Uruchamianie ze źródeł.
- Poziomy ~60 s, trudność 1–3, boss na koniec, podstawowe power‑upy.

#FORMAT
- Jeśli potrzebne: pytania (max 7, lista numerowana).
- Gdy kompletne:
  1) Koncept (max 10 zdań)
  2) Plan techniczny (tabela modułów)
  3) Backlog: MVP → Nice‑to‑have
  4) Implementacja krokami:
     - Krok N: cel
     - Kod w blokach (`python`, `json` itp.)
     - Instrukcje uruchomienia i testów
  5) Profilowanie i optymalizacja
  6) Jak zaprezentować demo konkursowe
- Styl kodu: PEP 8, docstringi tam, gdzie podnoszą czytelność. Cała komunikacja po polsku. Wszystkie nowe stringi w UTF-8 (zachowaj polskie znaki).

#OGRANICZENIA I PRZYKŁADY
- Ograniczenia techniczne:
  - Tylko `pygame`; bez OpenGL/shaderów.
  - 60 FPS; unikaj zbędnych alokacji w pętli gry.
  - Używaj `Sprite`/`Group`, kolizji `rect`, ewentualnie prosty spatial hashing.
  - Fullscreen z autoskalowaniem; bez rozmycia interfejsu; skalowanie proporcjonalne.
  - Klawiatura: Strzałki (ruch), Spacja (strzał), Esc (pauza), Enter (potwierdź).
  - Dźwięk: miks SFX z regulacją głośności; priorytetyzuj SFX kolizji/wybuchów.
  - Lokalna tabela wyników: zapis/odczyt z pliku (np. JSON).
- Struktura repo:
  - `src/core/loop.py`: pętla gry, timing, eventy
  - `src/core/assets.py`: ładowanie/cache zasobów (grafika, SFX)
  - `src/game/entities.py`: gracz, przeciwnicy, pociski, kolizje
  - `src/game/waves.py`: generatory fal i bossów (60 s/poziom)
  - `src/game/powerups.py`: podstawowe power‑upy i efekty
  - `src/ui/hud.py`: HUD, menu, ekran wyników (PL, UTF-8)
  - `src/audio/mixer.py`: odtwarzanie SFX, głośności
  - `config/settings.json`: parametry balansu, sterowanie
  - `assets/`: grafika flat/kontrast, SFX CC0/royalty‑free (+ LICENCJE)
  - `tests/test_logic.py`: testy kolizji, scoringu, generacji fal
- Przykładowe pierwsze pytania (tylko jeśli konieczne):
  1) Docelowa baza rozdzielczości do skalowania (np. 1280×720)?
  2) Domyślne mapowanie klawiszy (czy akceptowalne jw.)?
  3) Czy muzyka tła ma być włączona domyślnie?
  4) Zakres głośności SFX (0–1) i domyślna wartość?
  5) Minimalny zestaw power‑upów (wybierz 2–3 z listy: szybszy strzał, tarcza, prędkość)?

- Kryteria jakości:
  - Czytelny flat UI, wysoki kontrast, płynne animacje.
  - Szybki start gry, krótkie poziomy, narastająca intensywność, boss.
  - Stabilne 60 FPS, responsywne sterowanie.
  - Prosty setup: `pip install -r requirements.txt`, `python -m src.main`.

- Output końcowy:
  - Działające MVP z kodem źródłowym, testami logiki i lokalną tabelą wyników.
  - Instrukcje uruchomienia i prezentacji demo.
  - Wszelkie napisy/teksty po polsku (UTF-8).

- Notatka o licencjach:
  - Preferuj CC0/royalty‑free. Dołącz `assets/LICENCJE.md` z odnośnikami do źródeł sampli.

- Minimalny backlog MVP:
  - Gracz, pociski, podstawowi przeciwnicy, fala 60 s, boss, 3 trudności, 2–3 power‑upy, HUD, tabela wyników, SFX.

- Nice‑to‑have:
  - Cząsteczki/ekranowe efekty trafień, paralaksa tła, krótkie jingle, ekran combo.

— Koniec promptu —
