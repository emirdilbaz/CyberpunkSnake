import os
import pygame
import random
import math
import sys

pygame.init()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
GRID = 30
COLS = WIDTH // GRID
ROWS = HEIGHT // GRID

pygame.display.set_caption("SNAKE // CYBERPUNK")
clock = pygame.time.Clock()

BLACK      = (0, 0, 0)
BG         = (5, 5, 15)
GRID_COLOR = (15, 15, 35)
CYAN       = (0, 220, 255)
MAGENTA    = (200, 0, 255)
NEON_GREEN = (0, 255, 100)
NEON_RED   = (255, 50, 80)
WHITE      = (220, 220, 255)
YELLOW     = (255, 220, 0)
DARK_CYAN  = (0, 80, 100)

font_big   = pygame.font.SysFont("Consolas", 48, bold=True)
font_med   = pygame.font.SysFont("Consolas", 28, bold=True)
font_small = pygame.font.SysFont("Consolas", 18)


def create_grid_surface():
    gs = pygame.Surface((WIDTH, HEIGHT))
    gs.fill(BG)
    for x in range(0, WIDTH, GRID):
        pygame.draw.line(gs, GRID_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, GRID):
        pygame.draw.line(gs, GRID_COLOR, (0, y), (WIDTH, y))
    return gs

GRID_SURF = create_grid_surface()


def draw_glow(surface, color, rect, radius=8):
    glow_surf = pygame.Surface((rect.width + radius*4, rect.height + radius*4), pygame.SRCALPHA)
    for i in range(radius, 0, -1):
        alpha = int(80 * (i / radius))
        c = (*color[:3], alpha)
        pygame.draw.rect(glow_surf, c,
                         (radius*2 - i, radius*2 - i,
                          rect.width + i*2, rect.height + i*2),
                         border_radius=4)
    surface.blit(glow_surf, (rect.x - radius*2, rect.y - radius*2))


def draw_text_glow(surface, text, font, color, x, y, center=True):
    glow_colors = [(*color[:3], 40), (*color[:3], 70)]
    for i, gc in enumerate(glow_colors):
        gs = font.render(text, True, gc)
        off = (i + 1) * 2
        if center:
            surface.blit(gs, (x - gs.get_width()//2 + off, y - gs.get_height()//2 + off))
        else:
            surface.blit(gs, (x + off, y + off))
    txt = font.render(text, True, color)
    if center:
        surface.blit(txt, (x - txt.get_width()//2, y - txt.get_height()//2))
    else:
        surface.blit(txt, (x, y))


class Food:
    def __init__(self, snake_body):
        self.pos = self.random_pos(snake_body)
        self.pulse = 0
        self.special = random.random() < 0.15

    def random_pos(self, snake_body):
        while True:
            pos = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            if pos not in snake_body:
                return pos

    def update(self):
        self.pulse = (self.pulse + 0.1) % (2 * math.pi)

    def draw(self, surface):
        px = self.pos[0] * GRID + GRID // 2
        py = self.pos[1] * GRID + GRID // 2
        scale = 1 + 0.2 * math.sin(self.pulse)
        r = int((GRID // 2 - 2) * scale)
        color = YELLOW if self.special else NEON_RED

        for i in range(6, 0, -1):
            alpha = 30 * i
            gs = pygame.Surface((r*4, r*4), pygame.SRCALPHA)
            pygame.draw.circle(gs, (*color, alpha), (r*2, r*2), r + i*2)
            surface.blit(gs, (px - r*2, py - r*2))

        pygame.draw.circle(surface, color, (px, py), r)
        pygame.draw.circle(surface, WHITE, (px - r//3, py - r//3), max(2, r//4))


class LaserObstacle:
    def __init__(self, x, y, length, horizontal=True):
        self.x = x
        self.y = y
        self.length = length
        self.horizontal = horizontal
        self.active = False
        self.timer = random.randint(0, 100)
        self.cycle = 150

    def update(self):
        self.timer = (self.timer + 1) % self.cycle
        self.active = self.timer < (self.cycle * 0.6)

    def draw(self, surface):
        color = NEON_RED if self.active else (40, 5, 10)

        if self.horizontal:
            rect = pygame.Rect(self.x * GRID, self.y * GRID + GRID//2 - 2, self.length * GRID, 4)
        else:
            rect = pygame.Rect(self.x * GRID + GRID//2 - 2, self.y * GRID, 4, self.length * GRID)

        if self.active:
            draw_glow(surface, color, rect, radius=10)

        pygame.draw.rect(surface, color, rect, border_radius=2)

    def check_collision(self, head_pos):
        if not self.active:
            return False
        hx, hy = head_pos
        if self.horizontal:
            return hy == self.y and self.x <= hx < self.x + self.length
        else:
            return hx == self.x and self.y <= hy < self.y + self.length


class Snake:
    def __init__(self):
        self.body = [(COLS//2, ROWS//2), (COLS//2 - 1, ROWS//2), (COLS//2 - 2, ROWS//2)]
        self.dir = (1, 0)
        self.next_dir = (1, 0)
        self.trail = []
        self.grow = 0

    def change_dir(self, new_dir):
        if not (new_dir[0] == -self.dir[0] and new_dir[1] == -self.dir[1]):
            self.next_dir = new_dir

    def update(self):
        self.dir = self.next_dir
        head = self.body[0]
        new_head = ((head[0] + self.dir[0]) % COLS,
                    (head[1] + self.dir[1]) % ROWS)

        if new_head in self.body[1:]:
            return False

        self.trail.append((*self.body[-1], 200))
        self.body.insert(0, new_head)

        if self.grow > 0:
            self.grow -= 1
        else:
            self.body.pop()

        self.trail = [(x, y, max(0, a - 25)) for x, y, a in self.trail if a > 0]
        return True

    def draw(self, surface):
        for tx, ty, alpha in self.trail:
            ts = pygame.Surface((GRID-2, GRID-2), pygame.SRCALPHA)
            ts.fill((*MAGENTA[:3], alpha // 3))
            surface.blit(ts, (tx * GRID + 1, ty * GRID + 1))

        for i, (bx, by) in enumerate(self.body):
            rect = pygame.Rect(bx * GRID + 1, by * GRID + 1, GRID - 2, GRID - 2)
            t = i / max(len(self.body), 1)
            r = int(CYAN[0] * (1-t) + MAGENTA[0] * t)
            g = int(CYAN[1] * (1-t) + MAGENTA[1] * t)
            b = int(CYAN[2] * (1-t) + MAGENTA[2] * t)
            color = (r, g, b)

            if i == 0:
                draw_glow(surface, CYAN, rect, radius=6)
                pygame.draw.rect(surface, CYAN, rect, border_radius=4)
                hx = bx * GRID + GRID // 2
                hy = by * GRID + GRID // 2
                ox = self.dir[0] * (GRID//4)
                oy = self.dir[1] * (GRID//4)
                perp = (-self.dir[1], self.dir[0])
                ex1 = hx + ox + perp[0]*3
                ey1 = hy + oy + perp[1]*3
                ex2 = hx + ox - perp[0]*3
                ey2 = hy + oy - perp[1]*3
                pygame.draw.circle(surface, WHITE, (int(ex1), int(ey1)), 3)
                pygame.draw.circle(surface, WHITE, (int(ex2), int(ey2)), 3)
            else:
                pygame.draw.rect(surface, color, rect, border_radius=3)


class Particle:
    def __init__(self, x, y, color):
        self.x = x + random.randint(-5, 5)
        self.y = y + random.randint(-5, 5)
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-4, 0)
        self.color = color
        self.life = 255
        self.size = random.randint(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2
        self.life -= 12

    def draw(self, surface):
        if self.life > 0:
            s = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, max(0, self.life)), (self.size, self.size), self.size)
            surface.blit(s, (int(self.x) - self.size, int(self.y) - self.size))


def draw_hud(score, level, high_score):
    pygame.draw.line(screen, DARK_CYAN, (0, 0), (WIDTH, 0), 2)
    pygame.draw.line(screen, DARK_CYAN, (0, HEIGHT-1), (WIDTH, HEIGHT-1), 2)
    draw_text_glow(screen, f"SCORE: {score}", font_med, CYAN, 10, 15, center=False)
    draw_text_glow(screen, f"LEVEL: {level}", font_med, MAGENTA, WIDTH//2, 15, center=True)
    best_txt = font_med.render(f"BEST: {high_score}", True, NEON_GREEN)
    screen.blit(best_txt, (WIDTH - best_txt.get_width() - 10, 10))


def draw_menu(high_score, selected_index=0):
    screen.blit(GRID_SURF, (0, 0))
    draw_text_glow(screen, "// SNAKE //", font_big, CYAN, WIDTH//2, HEIGHT//3 - 40, center=True)
    draw_text_glow(screen, "CYBERPUNK EDITION", font_med, MAGENTA, WIDTH//2, HEIGHT//3 + 20, center=True)

    options = ["START MISSION", "EXIT SYSTEM"]
    for i, opt in enumerate(options):
        color = NEON_GREEN if i == selected_index else WHITE
        prefix = "> " if i == selected_index else "  "
        y_pos = HEIGHT//2 + 60 + (i * 50)
        if i == selected_index:
            draw_text_glow(screen, prefix + opt, font_med, color, WIDTH//2, y_pos, center=True)
        else:
            txt = font_med.render(prefix + opt, True, color)
            screen.blit(txt, (WIDTH//2 - txt.get_width()//2, y_pos - txt.get_height()//2))

    draw_text_glow(screen, "USE W/S OR ARROWS TO SELECT - SPACE TO CONFIRM", font_small, DARK_CYAN, WIDTH//2, HEIGHT - 40, center=True)

    if high_score > 0:
        draw_text_glow(screen, f"TOP SCORE: {high_score}", font_small, YELLOW, WIDTH//2, HEIGHT//2, center=True)

    pygame.display.flip()


def draw_game_over(surface, score, high_score, selected_index=0):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surface.blit(overlay, (0, 0))

    draw_text_glow(surface, "GAME  OVER", font_big, NEON_RED, WIDTH//2, HEIGHT//2 - 100, center=True)
    draw_text_glow(surface, f"SCORE: {score}", font_med, CYAN, WIDTH//2, HEIGHT//2 - 40, center=True)

    if score >= high_score and score > 0:
        draw_text_glow(surface, "NEW HIGH SCORE!", font_med, YELLOW, WIDTH//2, HEIGHT//2 + 5, center=True)

    options = ["RESTART", "MAIN MENU"]
    for i, opt in enumerate(options):
        color = NEON_GREEN if i == selected_index else WHITE
        prefix = "> " if i == selected_index else "  "
        y_pos = HEIGHT//2 + 70 + (i * 50)
        if i == selected_index:
            draw_text_glow(surface, prefix + opt, font_med, color, WIDTH//2, y_pos, center=True)
        else:
            txt = font_med.render(prefix + opt, True, color)
            surface.blit(txt, (WIDTH//2 - txt.get_width()//2, y_pos - txt.get_height()//2))

    draw_text_glow(surface, "USE W/S OR ARROWS TO SELECT - SPACE TO CONFIRM", font_small, DARK_CYAN, WIDTH//2, HEIGHT - 40, center=True)
    pygame.display.flip()


HS_FILE = "highscore.dat"


def load_high_score():
    try:
        if os.path.exists(HS_FILE):
            with open(HS_FILE, "r") as f:
                return int(f.read().strip() or 0)
    except Exception:
        pass
    return 0


def save_high_score(value):
    try:
        with open(HS_FILE, "w") as f:
            f.write(str(int(value)))
    except Exception:
        pass


def game_over_screen(score, high_score):
    selected_index = 0
    new_hs = max(score, high_score)
    if new_hs > high_score:
        save_high_score(new_hs)

    draw_game_over(screen, score, new_hs, selected_index)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected_index = (selected_index - 1) % 2
                    draw_game_over(screen, score, new_hs, selected_index)

                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected_index = (selected_index + 1) % 2
                    draw_game_over(screen, score, new_hs, selected_index)

                elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if selected_index == 0:
                        return "RESTART"
                    else:
                        return new_hs

        clock.tick(30)


def game_loop(high_score):
    snake = Snake()
    food = Food(snake.body)
    obstacles = []
    particles = []
    score = 0
    level = 1
    speed = 8
    frame = 0
    alive = True
    paused = False
    MAX_PARTICLES = 300

    while True:
        clock.tick(speed)
        frame += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                    if alive:
                        paused = not paused

                if alive and not paused:
                    if event.key in (pygame.K_UP, pygame.K_w):    snake.change_dir((0, -1))
                    elif event.key in (pygame.K_DOWN, pygame.K_s):  snake.change_dir((0, 1))
                    elif event.key in (pygame.K_LEFT, pygame.K_a):  snake.change_dir((-1, 0))
                    elif event.key in (pygame.K_RIGHT, pygame.K_d): snake.change_dir((1, 0))

        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            draw_text_glow(screen, "SYSTEM PAUSED", font_big, NEON_GREEN, WIDTH//2, HEIGHT//2 - 80)
            draw_text_glow(screen, "[P] RESUME", font_med, WHITE, WIDTH//2, HEIGHT//2 + 10)
            draw_text_glow(screen, "[M] MAIN MENU", font_med, CYAN, WIDTH//2, HEIGHT//2 + 60)
            draw_text_glow(screen, "[Q] QUIT GAME", font_med, NEON_RED, WIDTH//2, HEIGHT//2 + 110)
            pygame.display.flip()

            while paused:
                for ev in pygame.event.get():
                    if ev.type == pygame.QUIT:
                        pygame.quit(); sys.exit()
                    if ev.type == pygame.KEYDOWN:
                        if ev.key == pygame.K_p or ev.key == pygame.K_ESCAPE:
                            paused = False
                        elif ev.key == pygame.K_m:
                            return "MENU"
                        elif ev.key == pygame.K_q:
                            pygame.quit(); sys.exit()
                clock.tick(15)
            continue

        if alive:
            alive = snake.update()

            for obs in obstacles:
                obs.update()
                if obs.check_collision(snake.body[0]):
                    alive = False

            if snake.body[0] == food.pos:
                pts = 30 if food.special else 10
                score += pts * level
                grow_amt = 3 if food.special else 1
                snake.grow += grow_amt

                fx = food.pos[0] * GRID + GRID//2
                fy = food.pos[1] * GRID + GRID//2
                col = YELLOW if food.special else NEON_RED
                for _ in range(20):
                    if len(particles) < MAX_PARTICLES:
                        particles.append(Particle(fx, fy, col))

                food = Food(snake.body)

                new_level = 1 + score // 100
                if new_level != level:
                    level = new_level
                    speed = min(8 + level * 2, 60)

                    if level == 2:
                        obstacles.append(LaserObstacle(COLS//4, ROWS//4, 12, horizontal=True))
                    elif level == 3:
                        obstacles.append(LaserObstacle(COLS//2, 10, 15, horizontal=False))
                    elif level == 4:
                        obstacles.append(LaserObstacle(10, ROWS//2, 20, horizontal=True))

            food.update()

            particles = [p for p in particles if p.life > 0]
            for p in particles:
                p.update()

        screen.blit(GRID_SURF, (0, 0))

        for p in particles:
            p.draw(screen)

        food.draw(screen)

        for obs in obstacles:
            obs.draw(screen)

        snake.draw(screen)
        draw_hud(score, level, max(score, high_score))

        if not alive:
            pygame.display.flip()
            result = game_over_screen(score, high_score)
            return result

        pygame.display.flip()

    return max(score, high_score)


# === MAIN ===
def main():
    try:
        if not pygame.get_init():
            pygame.init()
    except Exception:
        print("Pygame not found. Please run: pip install pygame")
        return

    high_score = load_high_score()
    in_menu = True
    selected_index = 0

    while True:
        if in_menu:
            draw_menu(high_score, selected_index)

            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit(); sys.exit()

                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_UP, pygame.K_w):
                            selected_index = (selected_index - 1) % 2
                            waiting = False

                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            selected_index = (selected_index + 1) % 2
                            waiting = False

                        elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                            if selected_index == 0:
                                waiting = False
                                in_menu = False
                            else:
                                pygame.quit(); sys.exit()

                        elif event.key == pygame.K_ESCAPE:
                            pygame.quit(); sys.exit()

                pygame.display.flip()
                clock.tick(30)
        else:
            result = game_loop(high_score)

            if result == "RESTART":
                in_menu = False
            elif result == "MENU":
                in_menu = True
                high_score = load_high_score()
            else:
                high_score = result
                in_menu = True

            selected_index = 0


if __name__ == "__main__":
    main()
