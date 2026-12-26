const WIDTH = 600, HEIGHT = 600;
const CELL_SIZE = 20;
const COLS = WIDTH / CELL_SIZE;
const ROWS = HEIGHT / CELL_SIZE;
const BASE_FPS = 5;
const MATH_INTERVAL = 40000;
const MIN_SPEED = 1;

// Система лимитов времени для ребёнка 7 лет
const TIME_LIMITS = {
  'dima': 20 * 60 * 1000, // 20 минут для Димы
  'papa': null // Без ограничений для папы
};

// Текущий режим (по умолчанию детский)
let gameMode = 'dima';
let gameStartTime = 0;
let remainingTime = TIME_LIMITS.dima;
let passwordInput = '';
let passwordMode = false;

const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const UP = { x: 0, y: -1 };
const DOWN = { x: 0, y: 1 };
const LEFT = { x: -1, y: 0 };
const RIGHT = { x: 1, y: 0 };

let snake = [];
let direction = RIGHT;
let food = null;
let score = 0;
let gameState = 'playing';
let lastMathTime = 0;
let mathQuestion = '';
let mathAnswer = 0;
let userInput = '';
let slowdownMultiplier = 1.0;
let gameLoopId = null;

function randomFood(snake) {
  const free = [];
  for (let x = 0; x < COLS; x++) {
    for (let y = 0; y < ROWS; y++) {
      if (!snake.some(seg => seg.x === x && seg.y === y)) {
        free.push({ x, y });
      }
    }
  }
  if (free.length === 0) return null;
  return free[Math.floor(Math.random() * free.length)];
}

function resetGame() {
  snake = [{ x: Math.floor(COLS / 2), y: Math.floor(ROWS / 2) }];
  direction = { ...RIGHT };
  food = randomFood(snake);
  score = 0;
  gameState = 'playing';
  lastMathTime = Date.now();
  mathQuestion = '';
  mathAnswer = 0;
  userInput = '';
  slowdownMultiplier = 1.0;
  gameStartTime = Date.now();
  remainingTime = TIME_LIMITS[gameMode];
}

function switchGameMode(mode) {
  gameMode = mode;
  remainingTime = TIME_LIMITS[mode];
  resetGame();
  updateUIindicators();
}

function checkTimeLimit() {
  if (gameMode === 'papa' || remainingTime === null) return true;
  
  const elapsed = Date.now() - gameStartTime;
  remainingTime = Math.max(0, TIME_LIMITS[gameMode] - elapsed);
  
  if (remainingTime <= 0) {
    gameState = 'time_limit';
    return false;
  }
  return true;
}

function formatTime(ms) {
  const minutes = Math.floor(ms / 60000);
  const seconds = Math.floor((ms % 60000) / 1000);
  return `${minutes}:${seconds.toString().padStart(2, '0')}`;
}

function updateUIindicators() {
  const modeElement = document.getElementById('modeIndicator');
  const timeElement = document.getElementById('timeIndicator');
  
  if (modeElement) {
    modeElement.textContent = gameMode === 'dima' ? 'Дима 👶 (20 мин)' : 'Папа 👨 (без ограничений)';
  }
  
  if (timeElement && gameMode === 'dima' && remainingTime !== null) {
    timeElement.textContent = `Осталось: ${formatTime(remainingTime)}`;
  } else if (timeElement) {
    timeElement.textContent = '';
  }
}

function getSpeed(score, slowdownMultiplier) {
  return Math.max(MIN_SPEED, Math.floor(BASE_FPS * Math.pow(1.1, score / 5) * slowdownMultiplier));
}

function generateMathProblem() {
  const a = Math.floor(Math.random() * 10) + 1;
  const b = Math.floor(Math.random() * 10) + 1;
  if (Math.random() < 0.5) {
    return { question: `${a} + ${b} = ?`, answer: a + b };
  }
  if (a < b) {
    return { question: `${b} - ${a} = ?`, answer: b - a };
  }
  return { question: `${a} - ${b} = ?`, answer: a - b };
}

function move() {
  const head = snake[0];
  const newHead = {
    x: (head.x + direction.x + COLS) % COLS,
    y: (head.y + direction.y + ROWS) % ROWS,
  };
  snake.unshift(newHead);
  if (food && newHead.x === food.x && newHead.y === food.y) {
    score++;
    food = randomFood(snake);
  } else {
    snake.pop();
  }
  if (snake.some((seg, i) => i > 0 && seg.x === snake[0].x && seg.y === snake[0].y)) {
    gameState = 'game_over';
  }
}

function handleKey(e) {
  if (e.code === 'Escape') {
    if (gameLoopId) {
      clearTimeout(gameLoopId);
      gameLoopId = null;
    }
    return;
  }

  // Переключение в режим ввода пароля
  if (e.code === 'KeyP' && e.ctrlKey && e.shiftKey) {
    e.preventDefault();
    passwordMode = true;
    passwordInput = '';
    gameState = 'password';
    return;
  }
  
  // Ввод пароля
  if (passwordMode) {
    if (e.code === 'Enter') {
      if (passwordInput === '123') {
        switchGameMode('papa');
        passwordMode = false;
      } else {
        passwordInput = '';
      }
      gameState = 'playing';
      return;
    }
    if (e.code === 'Escape') {
      passwordMode = false;
      gameState = 'playing';
      return;
    }
    if (/^[0-9]$/.test(e.key)) {
      passwordInput += e.key;
      return;
    }
    if (e.code === 'Backspace') {
      passwordInput = passwordInput.slice(0, -1);
      return;
    }
  }

  if (gameState === 'game_over' || gameState === 'time_limit') {
    if (e.code === 'Space' && gameState === 'game_over') {
      e.preventDefault();
      resetGame();
      if (!gameLoopId) gameTick();
    }
    return;
  }

  if (gameState === 'paused') {
    if (e.code === 'Space' || e.code === 'KeyP') {
      e.preventDefault();
      gameState = 'playing';
      lastMathTime = Date.now();
    }
    return;
  }

  if (gameState === 'math_puzzle') {
    if (e.code === 'Backspace') {
      userInput = userInput.slice(0, -1);
      e.preventDefault();
      return;
    }
    if (e.code === 'Enter') {
      if (userInput !== '' && /^-?\d+$/.test(userInput)) {
        if (parseInt(userInput, 10) === mathAnswer) {
          slowdownMultiplier /= 1.01;
          if (slowdownMultiplier < MIN_SPEED / BASE_FPS) {
            slowdownMultiplier = MIN_SPEED / BASE_FPS;
          }
          gameState = 'playing';
          lastMathTime = Date.now();
        }
      }
      userInput = '';
      e.preventDefault();
      return;
    }
    if (/^[0-9]$/.test(e.key)) {
      userInput += e.key;
      return;
    }
    if (e.key === '-' && userInput === '') {
      userInput += '-';
      return;
    }
    return;
  }

  if (gameState === 'playing') {
    if (e.code === 'Space' || e.code === 'KeyP') {
      e.preventDefault();
      gameState = 'paused';
      return;
    }
    if (e.code === 'ArrowUp' && direction !== DOWN) {
      direction = { ...UP };
      e.preventDefault();
    } else if (e.code === 'ArrowDown' && direction !== UP) {
      direction = { ...DOWN };
      e.preventDefault();
    } else if (e.code === 'ArrowLeft' && direction !== RIGHT) {
      direction = { ...LEFT };
      e.preventDefault();
    } else if (e.code === 'ArrowRight' && direction !== LEFT) {
      direction = { ...RIGHT };
      e.preventDefault();
    }
  }
}

function draw() {
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, WIDTH, HEIGHT);

  ctx.fillStyle = '#0f0';
  for (const seg of snake) {
    ctx.fillRect(seg.x * CELL_SIZE, seg.y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
  }

  if (food) {
    ctx.fillStyle = '#f00';
    ctx.fillRect(food.x * CELL_SIZE, food.y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
  }

  const speed = getSpeed(score, slowdownMultiplier);

  ctx.fillStyle = '#fff';
  ctx.font = '24px Arial';
  ctx.textBaseline = 'top';
  
  // Отображаем оставшееся время и режим
  let timeText = '';
  if (gameMode === 'dima' && remainingTime !== null) {
    timeText = `Время: ${formatTime(remainingTime)} | `;
  }
  ctx.fillText(`${timeText}Счёт: ${score}  Скорость: ${speed} FPS`, 10, 10);
  
  // Режим игры в правом верхнем углу
  ctx.textAlign = 'right';
  const modeText = gameMode === 'dima' ? 'Дима 👶' : 'Папа 👨';
  ctx.fillText(modeText, WIDTH - 10, 10);
  ctx.textAlign = 'left';

  let timerText;
  if (gameState === 'playing') {
    const remaining = Math.max(0, MATH_INTERVAL - (Date.now() - lastMathTime));
    const seconds = Math.floor(remaining / 1000);
    timerText = `Пример через: ${seconds}с`;
  } else if (gameState === 'math_puzzle') {
    timerText = 'Пример через: --с';
  } else {
    timerText = '';
  }

  if (timerText) {
    ctx.textAlign = 'right';
    ctx.fillText(timerText, WIDTH - 10, 10);
    ctx.textAlign = 'left';
  }

  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  if (gameState === 'game_over') {
    ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = '#fff';
    ctx.font = '48px Arial';
    ctx.fillText('Игра окончена!', WIDTH / 2, HEIGHT / 2 - 40);
    ctx.font = '24px Arial';
    ctx.fillText('Нажмите ПРОБЕЛ чтобы начать заново или ESC для выхода', WIDTH / 2, HEIGHT / 2 + 20);
  } else if (gameState === 'paused') {
    ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = '#fff';
    ctx.font = '48px Arial';
    ctx.fillText('ПАУЗА', WIDTH / 2, HEIGHT / 2);
  } else if (gameState === 'math_puzzle') {
    ctx.fillStyle = 'rgba(30, 30, 30, 0.7)';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.font = '36px Arial';
    ctx.fillStyle = '#ffff64';
    ctx.fillText(mathQuestion, WIDTH / 2, HEIGHT / 2 - 60);
    ctx.font = '36px Arial';
    ctx.fillStyle = '#fff';
    ctx.fillText(`Ответ: ${userInput || '_'}`, WIDTH / 2, HEIGHT / 2);
    ctx.font = '24px Arial';
    ctx.fillStyle = '#c8c8c8';
    ctx.fillText('Введите ответ и нажмите Enter', WIDTH / 2, HEIGHT / 2 + 50);
  } else if (gameState === 'time_limit') {
    ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = '#ff6b6b';
    ctx.font = '48px Arial';
    ctx.fillText('Время вышло!', WIDTH / 2, HEIGHT / 2 - 40);
    ctx.font = '24px Arial';
    ctx.fillStyle = '#fff';
    ctx.fillText('Игра закончена. Можно отдохнуть!', WIDTH / 2, HEIGHT / 2 + 20);
    ctx.font = '18px Arial';
    ctx.fillText('Нажмите ESC для выхода', WIDTH / 2, HEIGHT / 2 + 60);
  } else if (gameState === 'password') {
    ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = '#4ecdc4';
    ctx.font = '36px Arial';
    ctx.fillText('Введите пароль:', WIDTH / 2, HEIGHT / 2 - 60);
    ctx.font = '48px Arial';
    ctx.fillStyle = '#fff';
    ctx.fillText('*'.repeat(passwordInput.length) || '_', WIDTH / 2, HEIGHT / 2);
    ctx.font = '18px Arial';
    ctx.fillStyle = '#c8c8c8';
    ctx.fillText('Enter - подтвердить, ESC - отмена', WIDTH / 2, HEIGHT / 2 + 50);
  }

  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  
  // Обновляем HTML-индикаторы
  updateUIindicators();
}

function gameTick() {
  if (gameState === 'playing') {
    // Проверяем лимит времени
    if (!checkTimeLimit()) {
      draw();
      return;
    }
    
    const now = Date.now();
    if (now - lastMathTime >= MATH_INTERVAL) {
      const prob = generateMathProblem();
      mathQuestion = prob.question;
      mathAnswer = prob.answer;
      userInput = '';
      gameState = 'math_puzzle';
    } else {
      move();
    }
  }
  draw();
  const delay = 1000 / getSpeed(score, slowdownMultiplier);
  gameLoopId = setTimeout(gameTick, delay);
}

function resizeCanvas() {
  const pad = 16;
  const dpad = document.getElementById('dpad');
  const dpadVisible = getComputedStyle(dpad).display !== 'none';
  const dpadHeight = dpadVisible ? dpad.offsetHeight + 40 : 0;

  const dpr = window.devicePixelRatio || 1;
  const availW = window.innerWidth - pad * 2;
  const availH = window.innerHeight - pad * 2 - dpadHeight;

  // Целое число физических пикселей на клетку. Без дробного масштабирования
  // между сегментами змейки не появляются щели и тёмные полосы.
  let cell = Math.floor((Math.min(availW, availH) * dpr) / COLS);
  if (cell < 4) cell = 4;

  const px = cell * COLS;
  canvas.width = px;
  canvas.height = px;
  canvas.style.width = px / dpr + 'px';
  canvas.style.height = px / dpr + 'px';

  // Логическая система координат остаётся 600x600 (клетка 20),
  // масштаб переводит её в физические пиксели ровно, без остатка.
  const scale = cell / CELL_SIZE;
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  ctx.imageSmoothingEnabled = false;
}

window.addEventListener('resize', resizeCanvas);
window.addEventListener('orientationchange', resizeCanvas);

document.addEventListener('keydown', handleKey);

document.querySelectorAll('.dpad-btn').forEach(btn => {
  const dir = btn.dataset.dir;
  const handler = e => {
    e.preventDefault();
    if (gameState !== 'playing') return;
    if (dir === 'up' && direction !== DOWN) direction = { ...UP };
    else if (dir === 'down' && direction !== UP) direction = { ...DOWN };
    else if (dir === 'left' && direction !== RIGHT) direction = { ...LEFT };
    else if (dir === 'right' && direction !== LEFT) direction = { ...RIGHT };
  };
  btn.addEventListener('touchstart', handler, { passive: false });
  btn.addEventListener('mousedown', handler);
});

resizeCanvas();
resetGame();
updateUIindicators();
gameTick();
