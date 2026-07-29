import pygame
import random
import math

pygame.init()

# --- Constants ---
WIDTH, HEIGHT = 600, 600
CELL_SIZE = 20
COLS = WIDTH // CELL_SIZE
ROWS = HEIGHT // CELL_SIZE
BASE_FPS = 5
MATH_INTERVAL = 40000
MIN_SPEED = 1

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

def get_speed(score, slowdown_multiplier=1.0):
    speed = int(BASE_FPS * (1.1 ** (score / 5)) * slowdown_multiplier)
    return max(MIN_SPEED, speed)


def generate_math_problem():
    a = random.randint(1, 10)
    b = random.randint(1, 10)
    if random.choice([True, False]):
        answer = a + b
        question = f"{a} + {b} = ?"
    else:
        if a < b:
            a, b = b, a
        answer = a - b
        question = f"{a} - {b} = ?"
    return question, answer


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
    if event_key in (pygame.K_SPACE, pygame.K_p):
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
    pygame.display.set_caption("Змейка")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 24)
    big_font = pygame.font.SysFont("Arial", 48)
    math_font = pygame.font.SysFont("Arial", 36)

    snake, direction, food, score = reset_game()
    running = True
    game_state = "playing"
    last_math_time = 0
    math_question = ""
    math_answer = 0
    user_input = ""
    slowdown_multiplier = 1.0

    while running:
        now = pygame.time.get_ticks()
        if game_state == "playing" and now - last_math_time >= MATH_INTERVAL:
            math_question, math_answer = generate_math_problem()
            user_input = ""
            game_state = "math_puzzle"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if game_state == "game_over":
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        snake, direction, food, score = reset_game()
                        game_state = "playing"
                        last_math_time = now
                        slowdown_multiplier = 1.0
                elif game_state == "paused":
                    new_dir, should_quit, should_restart, toggle_pause = handle_key(event.key, direction, False)
                    if should_quit:
                        running = False
                    if toggle_pause:
                        game_state = "playing"
                elif game_state == "math_puzzle":
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_BACKSPACE:
                        user_input = user_input[:-1]
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                        if user_input and user_input.lstrip('-').isdigit():
                            if int(user_input) == math_answer:
                                slowdown_multiplier /= 1.01
                                if slowdown_multiplier < (MIN_SPEED / BASE_FPS):
                                    slowdown_multiplier = MIN_SPEED / BASE_FPS
                                game_state = "playing"
                                last_math_time = now
                        user_input = ""
                    elif event.unicode.isdigit() or (event.unicode == '-' and user_input == ""):
                        user_input += event.unicode
                elif game_state == "playing":
                    new_dir, should_quit, should_restart, toggle_pause = handle_key(event.key, direction, False)
                    direction = new_dir
                    if should_quit:
                        running = False
                    if toggle_pause:
                        game_state = "paused"

        if game_state == "playing":
            snake, direction, food, score, game_over_flag, _ = move(snake, direction, food, score)
            if game_over_flag:
                game_state = "game_over"

        screen.fill((0, 0, 0))

        for seg in snake:
            rect = (seg[0] * CELL_SIZE, seg[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, (0, 255, 0), rect)
        if food:
            rect = (food[0] * CELL_SIZE, food[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, (255, 0, 0), rect)

        speed_now = get_speed(score, slowdown_multiplier)
        score_text = font.render(f"Счёт: {score}  Скорость: {speed_now} FPS", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))

        # --- Таймер обратного отсчёта до математической паузы ---
        if game_state == "playing":
            remaining = max(0, MATH_INTERVAL - (now - last_math_time))
            seconds = remaining // 1000
            timer_text = font.render(f"Пример через: {seconds}с", True, (200, 200, 200))
        elif game_state == "math_puzzle":
            timer_text = font.render("Пример через: --с", True, (200, 200, 200))
        else:
            timer_text = font.render("", True, (200, 200, 200))
        timer_x = WIDTH - timer_text.get_width() - 10
        screen.blit(timer_text, (timer_x, 10))

        if game_state == "game_over":
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            text1 = big_font.render("Игра окончена!", True, (255, 255, 255))
            text2 = font.render("Нажмите ПРОБЕЛ чтобы начать заново или ESC для выхода", True, (255, 255, 255))
            screen.blit(text1, (WIDTH // 2 - text1.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2 + 20))
        elif game_state == "paused":
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            text_pause = big_font.render("ПАУЗА", True, (255, 255, 255))
            screen.blit(text_pause, (WIDTH // 2 - text_pause.get_width() // 2, HEIGHT // 2 - 24))
        elif game_state == "math_puzzle":
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((30, 30, 30))
            screen.blit(overlay, (0, 0))
            q_text = math_font.render(math_question, True, (255, 255, 100))
            ans_display = user_input if user_input else "_"
            a_text = math_font.render(f"Ответ: {ans_display}", True, (255, 255, 255))
            hint = font.render("Введите ответ и нажмите Enter", True, (200, 200, 200))
            screen.blit(q_text, (WIDTH // 2 - q_text.get_width() // 2, HEIGHT // 2 - 60))
            screen.blit(a_text, (WIDTH // 2 - a_text.get_width() // 2, HEIGHT // 2))
            screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT // 2 + 50))

        pygame.display.flip()
        clock.tick(get_speed(score, slowdown_multiplier))

    pygame.quit()
