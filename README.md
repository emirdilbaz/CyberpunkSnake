# 🐍 SNAKE // CYBERPUNK EDITION

A neon-soaked, cyberpunk-themed Snake game built with Python and Pygame. Features glowing visuals, laser obstacles, particle effects, and a persistent high score system.

---

## Requirements

- Python 3.7+
- Pygame

Install Pygame with:

```bash
pip install pygame
```

---

## How to Run

```bash
python snake_cyberpunk.py
```

The game launches in **fullscreen** automatically.

---

## Controls

### Menu & Navigation

| Key | Action |
|-----|--------|
| `W` / `↑` | Move selection up |
| `S` / `↓` | Move selection down |
| `Space` / `Enter` | Confirm selection |
| `Esc` | Exit game |

### In-Game

| Key | Action |
|-----|--------|
| `W` / `↑` | Move up |
| `S` / `↓` | Move down |
| `A` / `←` | Move left |
| `D` / `→` | Move right |
| `P` / `Esc` | Pause / Resume |

### Pause Menu

| Key | Action |
|-----|--------|
| `P` / `Esc` | Resume game |
| `M` | Return to main menu |
| `Q` | Quit game |

### Game Over Screen

| Key | Action |
|-----|--------|
| `W` / `S` or `↑` / `↓` | Select Restart or Main Menu |
| `Space` / `Enter` | Confirm selection |

---

## Gameplay

### Scoring

| Event | Points |
|-------|--------|
| Regular food | 10 × current level |
| Special food (yellow) | 30 × current level |

Special food has a **15% spawn chance** and grows the snake by 3 segments instead of 1.

### Levels & Speed

Every **100 points** advances you to the next level. Speed increases with each level (capped at 60 FPS tick rate). New laser obstacles are introduced at levels 2, 3, and 4.

### Laser Obstacles

Lasers appear on the grid starting from level 2. They pulse on and off on a timed cycle — passing through an **active** laser ends the game. Plan your route around their rhythm.

---

## Features

- Fullscreen neon grid with cyan/magenta snake gradient
- Glowing food with pulse animation
- Motion trail effect behind the snake
- Particle explosion on food pickup
- Flickering laser obstacles with glow rendering
- Pause menu with resume, menu, and quit options
- Game over screen with Restart / Main Menu selection
- High score saved locally to `highscore.dat`

---

## File Structure

```
snake_cyberpunk.py   # Main game file
highscore.dat        # Auto-created on first playthrough
README.md            # This file
```

---

## Notes

- The game wraps around screen edges — the snake reappears on the opposite side.
- Colliding with your own body or an active laser ends the run immediately.
- High score persists between sessions via `highscore.dat` in the same directory.
