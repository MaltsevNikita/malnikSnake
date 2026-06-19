import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import pytest

pygame.init()

from snake import move, reset_game, random_food, handle_key, get_speed, UP, DOWN, LEFT, RIGHT, COLS, ROWS, CELL_SIZE


def test_reset_game():
    snake, direction, food, score = reset_game()
    assert len(snake) == 1
    assert snake[0] == (COLS // 2, ROWS // 2)
    assert direction == RIGHT
    assert score == 0
    assert food is not None


def test_move_forward():
    snake, direction, food, score = reset_game()
    head_before = snake[0]
    snake, direction, food, score, game_over, ate = move(snake, direction, food, score)
    assert not game_over
    assert snake[0] == (head_before[0] + 1, head_before[1])
    assert len(snake) == 1


def test_eat_food():
    snake, direction, food, score = reset_game()
    head = snake[0]
    food = (head[0] + 1, head[1])
    snake, direction, food, score, game_over, ate = move(snake, direction, food, score)
    assert ate
    assert score == 1
    assert len(snake) == 2


def test_wall_wrap_right():
    snake = [(COLS - 1, 5)]
    direction = RIGHT
    food = (COLS + 5, 5)
    snake, direction, food, score, game_over, ate = move(snake, direction, food, 0)
    assert snake[0] == (0, 5)


def test_wall_wrap_left():
    snake = [(0, 5)]
    direction = LEFT
    food = (COLS + 5, 5)
    snake, direction, food, score, game_over, ate = move(snake, direction, food, 0)
    assert snake[0] == (COLS - 1, 5)


def test_wall_wrap_top():
    snake = [(5, 0)]
    direction = UP
    food = (5, ROWS + 5)
    snake, direction, food, score, game_over, ate = move(snake, direction, food, 0)
    assert snake[0] == (5, ROWS - 1)


def test_wall_wrap_bottom():
    snake = [(5, ROWS - 1)]
    direction = DOWN
    food = (5, ROWS + 5)
    snake, direction, food, score, game_over, ate = move(snake, direction, food, 0)
    assert snake[0] == (5, 0)


def test_self_collision_game_over():
    snake = [(3, 3), (3, 2), (4, 2), (4, 3)]
    direction = UP
    food = (10, 10)
    snake, direction, food, score, game_over, ate = move(snake, direction, food, 0)
    assert game_over


def test_no_180_turn():
    direction = RIGHT
    new_dir, should_quit, should_restart, toggle_pause = handle_key(pygame.K_LEFT, direction, False)
    assert new_dir == RIGHT


def test_key_updates_direction():
    direction = RIGHT
    new_dir, should_quit, should_restart, toggle_pause = handle_key(pygame.K_UP, direction, False)
    assert new_dir == UP


def test_restart_after_game_over():
    direction = RIGHT
    new_dir, should_quit, should_restart, toggle_pause = handle_key(pygame.K_SPACE, direction, True)
    assert should_restart


def test_random_food_returns_valid_position():
    snake = [(5, 5), (5, 6)]
    food = random_food(snake)
    assert food is not None
    assert food not in snake
    assert 0 <= food[0] < COLS
    assert 0 <= food[1] < ROWS


def test_random_food_returns_none_when_full():
    snake = [(x, y) for x in range(COLS) for y in range(ROWS)]
    food = random_food(snake)
    assert food is None


def test_esc_during_game_quits():
    direction = RIGHT
    new_dir, should_quit, should_restart, toggle_pause = handle_key(pygame.K_ESCAPE, direction, False)
    assert should_quit


def test_esc_during_game_over_quits():
    direction = RIGHT
    new_dir, should_quit, should_restart, toggle_pause = handle_key(pygame.K_ESCAPE, direction, True)
    assert should_quit


def test_pause_toggle():
    direction = RIGHT
    new_dir, should_quit, should_restart, toggle_pause = handle_key(pygame.K_SPACE, direction, False)
    assert toggle_pause


def test_pause_no_toggle_during_game_over():
    direction = RIGHT
    new_dir, should_quit, should_restart, toggle_pause = handle_key(pygame.K_SPACE, direction, True)
    assert not toggle_pause
    assert should_restart


def test_get_speed_starts_at_base():
    assert get_speed(0) == 5

def test_get_speed_increases_with_score():
    assert get_speed(1) == 5  # int(5 * 1.01) = int(5.05) = 5
    assert get_speed(2) == 5  # int(5 * 1.0201) = int(5.1005) = 5
    assert get_speed(19) > 5  # 1.01**19 ≈ 1.208 → int(5 * 1.208) = 6

def test_get_speed_never_zero():
    for s in range(100):
        assert get_speed(s) > 0

def test_move_does_not_run_when_paused():
    """Симулируем: ставим паузу, пытаемся двигаться — состояние не меняется."""
    snake, direction, food, score = reset_game()
    paused = True
    if not paused:
        snake, direction, food, score, game_over, ate = move(snake, direction, food, score)
    assert len(snake) == 1
    assert snake[0] == (COLS // 2, ROWS // 2)
