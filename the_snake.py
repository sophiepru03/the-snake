"""Модуль игры "Змейка" на PyGame.

Реализует классическую игру "Змейка": поле размером 640х480
разбито на клетки 20х20; змейка управляется стрелками, увеличивается в размере
при поедании яблок и проходит сквозь края игрового поля.
"""

from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER_X = SCREEN_WIDTH // 2
CENTER_Y = SCREEN_HEIGHT // 2

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self):
        """Инициализирует объект в центре поля с цветом по умолчанию."""
        self.position = (CENTER_X, CENTER_Y)
        self.body_color = None

    def _draw_cell(self, position=None, color=None):
        """Метод для отрисовки одной ячейки на поле."""
        position = position or self.position
        color = color or self.body_color
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect, 1)

    def draw(self):
        """Метод совершает отрисовка игровых объектов на экране."""
        raise NotImplementedError(
            'Метод draw() необходимо переопределить в дочернем классе.'
        )


class Apple(GameObject):
    """Яблоко - игровой объект, занимающий одну клетку поля."""

    def __init__(self, occupied_cells=None, body_color=APPLE_COLOR):
        """Метод создаёт яблоко и ставит его в свободную случайную клетку."""
        super().__init__()
        self.body_color = body_color
        self.randomize_position(occupied_cells)

    def randomize_position(self, occupied_cells=None):
        """Метод ставит яблоко в случайную клетку игрового поля."""
        if occupied_cells is None:
            occupied_cells = set()
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_cells:
                break

    def draw(self):
        """Метод рисует яблоко в форме квадрата в одну клетку."""
        self._draw_cell()


class Snake(GameObject):
    """Змейка - основной игровой объект.

    Хранит сегменты тела, направление движения
    и отвечает за перемещение по игровому полю.
    """

    def __init__(self):
        """Создаёт змейку и приводит её в начальное состояние."""
        super().__init__()
        self.reset(direction=RIGHT)

    def get_head_position(self):
        """Метод возвращает координаты головы - первого сегмента."""
        return self.positions[0]

    def move(self):
        """Метод отвечает за обновление всех координатов змейки."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)  # Новая голова змейки
        # Если сегментов стало больше, чем необходимо, то убираем хвост.
        self.last = (
            self.positions.pop()
            if len(self.positions) > self.length
            else None
        )

    def update_direction(self, new_direction):
        """Метод обновляет текущее направление движения змейки."""
        if new_direction is not None:
            self.direction = new_direction

    def reset(self, direction=None):
        """Метод возвращает змейку в начальное состояние."""
        self.position = (CENTER_X, CENTER_Y)
        self.length = 1
        self.positions = [self.position]
        self.direction = (
            direction
            if direction is not None
            else choice((UP, DOWN, LEFT, RIGHT))
        )
        self.body_color = SNAKE_COLOR
        self.last = None

    def draw(self):
        """Метод рисует голосу змейки и затирает клетку хвоста."""
        if self.last is not None:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)
        self._draw_cell(self.get_head_position())


KEYS_TO_DIRECTION = {
    (pg.K_UP, LEFT): UP,
    (pg.K_UP, RIGHT): UP,
    (pg.K_DOWN, LEFT): DOWN,
    (pg.K_DOWN, RIGHT): DOWN,
    (pg.K_LEFT, UP): LEFT,
    (pg.K_LEFT, DOWN): LEFT,
    (pg.K_RIGHT, UP): RIGHT,
    (pg.K_RIGHT, DOWN): RIGHT,
}


def handle_keys(game_object):
    """Функция отвечает за изменение направления движения змейки."""
    new_direction = None
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit('Игра завершена пользователем.')
        if event.type == pg.KEYDOWN:
            direction = KEYS_TO_DIRECTION.get(
                (event.key, game_object.direction)
            )
            if direction is not None:
                new_direction = direction
    return new_direction


def main():
    """Внутри функции содержится игровой цикл."""
    # Инициализация PyGame:
    pg.init()
    snake = Snake()
    apple = Apple(set(snake.positions))

    # Первичная очистка экрана перед стартом.
    screen.fill(BOARD_BACKGROUND_COLOR)

    running = True
    while running:
        clock.tick(SPEED)
        new_direction = handle_keys(snake)
        # Змейка движется.
        snake.update_direction(new_direction)
        snake.move()
        snake_head = snake.get_head_position()
        # Проверка съеденного яблока.
        if snake_head == apple.position:
            snake.length += 1
            apple.randomize_position(set(snake.positions))
        # Проверка столкновения змейки с собой.
        if snake_head in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(set(snake.positions))
            screen.fill(BOARD_BACKGROUND_COLOR)
        snake.draw()
        apple.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
