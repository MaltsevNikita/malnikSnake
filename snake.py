import pygame
import random

pygame.init()

# --- Constants ---
WIDTH, HEIGHT = 600, 600
CELL_SIZE = 20
COLS = WIDTH // CELL_SIZE
ROWS = HEIGHT // CELL_SIZE
BASE_FPS = 5

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

def get_speed(score):
    return int(BASE_FPS * (1.01 ** score))


# --- Game Logic Functions ---

def random_food(snake):
    free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in snake]
    if not free:
        return None
    return random.choice(free)

def reset_game():
    snake = [(COLS // 2, ROWS // 2)]
    direction = RIGHT
    food = random_food(snake)
    score = 0
    return snake, direction, food, score

def move(snake, direction, food, score):
    head = snake[0]
    new_head = ((head[0] + direction[0]) % COLS, (head[1] + direction[1]) % ROWS)
    snake.insert(0, new_head)
    ate = False
    if new_head == food:
        score += 1
        food = random_food(snake)
        ate = True
    else:
        snake.pop()
    game_over = snake[0] in snake[1:]
    return snake, direction, food, score, game_over, ate

def handle_key(event_key, direction, game_over):
    """Return (new_direction, should_quit, should_restart, toggle_pause)."""
    if event_key == pygame.K_ESCAPE:
        return direction, True, False, False
    if game_over:
        if event_key == pygame.K_SPACE:
            return direction, False, True, False
        return direction, False, False, False
    if event_key == pygame.K_SPACE:
        return direction, False, False, True
    if event_key == pygame.K_UP and direction != DOWN:
        return UP, False, False, False
    if event_key == pygame.K_DOWN and direction != UP:
        return DOWN, False, False, False
    if event_key == pygame.K_LEFT and direction != RIGHT:
        return LEFT, False, False, False
    if event_key == pygame.K_RIGHT and direction != LEFT:
        return RIGHT, False, False, False
    return direction, False, False, False

# --- Main Game Loop ---

if __name__ == "__main__":
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 24)
    big_font = pygame.font.SysFont("Arial", 48)

    snake, direction, food, score = reset_game()
    running = True
    game_over = False
    paused = False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                new_dir, should_quit, should_restart, toggle_pause = handle_key(event.key, direction, game_over)
                direction = new_dir
                if should_quit:
                    running = False
                if should_restart:
                    snake, direction, food, score = reset_game()
                    game_over = False
                    paused = False
                if toggle_pause:
                    paused = not paused

        if not game_over and not paused:
            snake, direction, food, score, game_over, _ = move(snake, direction, food, score)

        screen.fill((0, 0, 0))
        for seg in snake:
            rect = (seg[0] * CELL_SIZE, seg[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, (0, 255, 0), rect)
        if food:
            rect = (food[0] * CELL_SIZE, food[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, (255, 0, 0), rect)
        score_text = font.render(f"Score: {score}  Speed: {get_speed(score)} FPS", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            text1 = big_font.render("Game Over!", True, (255, 255, 255))
            text2 = font.render("Press SPACE to restart or ESC to exit", True, (255, 255, 255))
            screen.blit(text1, (WIDTH // 2 - text1.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2 + 20))
        elif paused:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            text_pause = big_font.render("PAUSED", True, (255, 255, 255))
            screen.blit(text_pause, (WIDTH // 2 - text_pause.get_width() // 2, HEIGHT // 2 - 24))

        pygame.display.flip()
        clock.tick(get_speed(score))

    pygame.quit()
