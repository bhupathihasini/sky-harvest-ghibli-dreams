# 🌸 Sky Harvest: Ghibli Dreams

> A magical basket-catching arcade game built with **Python & Pygame**, inspired by Studio Ghibli aesthetics — pastel skies, animated clouds, glowing particles, and a cozy harvest vibe.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![Pygame](https://img.shields.io/badge/Pygame-2.6%2B-green?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Mac%20%7C%20Linux-lightgrey?style=flat-square)
![Status](https://img.shields.io/badge/Status-Playable-brightgreen?style=flat-square)
![Lines](https://img.shields.io/badge/Code-2300%2B%20lines-orange?style=flat-square)

---

## 📸 About

**Sky Harvest: Ghibli Dreams** is a single-file Python arcade game where you control a magical basket and catch colorful falling items from the sky. Inspired by the warmth and beauty of Studio Ghibli films, the game features smooth animations, a full particle system, persistent saves, a coin shop, and 5 hand-crafted levels.

Built as a college mini-project showcase — designed to look and feel like a real indie game.

> **Zero external assets** — all graphics are drawn procedurally with Pygame primitives. No image or audio files needed. Just install pygame and run.

---

## 🎮 Gameplay

| Action | Key |
|--------|-----|
| Move Left | `←` Arrow or `A` |
| Move Right | `→` Arrow or `D` |
| Pause / Resume | `P` or `ESC` |

### Catch good items to score points:
`Apple` `Strawberry` `Magic Flower` `Star` `Golden Fruit` `Crystal Gem`

### Avoid bad items or lose a life:
`Rock` `Thorn` `Dark Spirit` `Poison Mushroom`

### Grab power-ups for big advantages:
`Magnet` `Time Slow` `Double Score` `Shield` `Rainbow Frenzy`

---

## 🌟 Features

### 5 Hand-Crafted Levels
| Level | Name | Theme | Special |
|-------|------|-------|---------|
| 1 | Meadow Morning | Bright blue sky | Slow and easy, intro |
| 2 | Garden Afternoon | Spring green | More bad items |
| 3 | Sunset Harvest | Golden hour | Rare bonus objects |
| 4 | Twilight Storm | Twilight blue | Rain + wind mechanics |
| 5 | Starfall Frenzy | Mystical night | Boss Rain + starfield |

### Progression Systems
- **Combo multiplier** — x2 at 5, x3 at 10, x5 at 20 consecutive catches
- **Coin economy** — earn coins on every catch, spend in the shop
- **5 unlockable basket skins** — Willow, Crystal, Golden, Shadow, Rose
- **7 achievements** with persistent tracking
- **Daily reward** — +30 coins once per calendar day
- **High score saving** — persists across sessions

### Visual Effects
- Per-level gradient sky backgrounds (dawn to night)
- Animated sinusoidal hills with parallax layers
- Puffy cloud system with natural drift
- Particle explosions, sparkles, and basket catch trails
- Floating score text with scale and fade animation
- Expanding combo ring around basket at high combos
- Screen shake on bad catches
- Rain + lightning flash on levels 4 & 5
- Twinkling procedural starfield on level 5
- Boss Rain warning banner on level 5
- Wind direction indicator on levels 4 & 5

### UI Screens
- Main Menu · Level Select · Shop · High Scores · Statistics · Achievements · Settings
- Pause Menu · Game Over screen · Victory screen with confetti

---

## 🚀 Installation & Running

### Requirements
- Python 3.8 or higher
- pygame 2.0+

```bash
# Install pygame
pip install pygame

# Optional — enables richer synthesised sounds
pip install numpy

# Run the game
python sky_harvest_ghibli.py
```

### Windows
```
pip install pygame
python sky_harvest_ghibli.py
```

> **Save file** is stored in your home directory:
> `C:\Users\YourName\sky_harvest_save.json`

---

## 📁 Project Structure

```
sky-harvest-ghibli-dreams/
│
├── sky_harvest_ghibli.py   ← Entire game (2300+ lines, single file)
├── README.md               ← This file
├── .gitignore              ← Ignores save files and cache
└── LICENSE                 ← MIT License
```

---

## 🏗️ Architecture & Technical Details

Clean OOP design with these main classes:

| Class | Responsibility |
|-------|---------------|
| `Game` | Main loop, state machine, all screen rendering |
| `Basket` | Player controller with 5 skin variants |
| `FallingObject` | All falling items with procedural per-type drawing |
| `ParticleManager` | Full particle system — bursts, sparkles, trails |
| `LevelManager` | Level configs, object spawning, wind gusts |
| `SoundManager` | Synthesised audio via numpy + pygame mixer |
| `Button` | Animated UI buttons with smooth hover scaling |
| `Transition` | Screen fade in/out |
| `Cloud` | Drifting background clouds |
| `FloatText` | Animated floating score popups |
| `ActivePowerUp` | Timed power-up state tracking |

### Key techniques:
- **Delta-time movement** — frame-rate independent, runs the same on any machine
- **State machine** — `LOADING → MENU → PLAYING → PAUSED → GAME_OVER → VICTORY`
- **Procedural rendering** — every object drawn with pygame shapes, zero image files
- **JSON persistence** — scores, coins, skins, achievements saved across sessions
- **Stereo-aware audio** — detects mixer channel count, builds mono or stereo numpy arrays accordingly
- **Cross-platform save path** — uses `os.path.expanduser("~")` so saves never hit permission errors

---

## 🐛 Known Issues Fixed

| Version | Fix |
|---------|-----|
| v1.1 | `ValueError: Array must be 2-dimensional` — stereo mixer fix on Windows |
| v1.2 | Emoji characters in `pygame.font.SysFont` causing silent crash on Windows |
| v1.2 | Font fallback chain added (`comicsansms → segoeui → arial → default`) |
| v1.3 | `PermissionError` on save file — save now writes to home directory with fallback paths |
| v1.3 | Crash catcher added — fatal errors now show full traceback instead of silently closing |

---

## 🎯 Learning Outcomes (College Project)

This project demonstrates:
- Object-Oriented Programming with composition and single responsibility
- Game loop architecture and delta-time physics
- Event-driven programming and finite state machines
- Procedural asset generation (no external dependencies)
- File I/O and JSON data persistence
- Audio synthesis with numpy
- Cross-platform path handling for Windows/Mac/Linux

---

## 🛣️ Roadmap / Future Ideas

- [ ] Online high score leaderboard
- [ ] More level themes (underwater, space, winter)
- [ ] Animated sprite sheet support
- [ ] Mobile touch controls
- [ ] Two-player local co-op

---

## 📄 License

This project is licensed under the **MIT License** — free to use, modify, and distribute.

---

## 🙏 Credits

- Built with [Python](https://python.org) and [Pygame](https://pygame.org)
- Aesthetic inspiration: [Studio Ghibli](https://www.ghibli.jp/)
- Made with love as a college mini-project ✨

---

*If you liked this project, drop a ⭐ on GitHub!*
