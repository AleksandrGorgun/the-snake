"""Игра «Змейка» на PyGame: игровое поле, яблоко и змейка."""
from random import choice, randint
import pygame


pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption("Змейка")

GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

SPEED = 20

KEY_TO_DIRECTION = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}

VALID_KEYS = {key for key in KEY_TO_DIRECTION}


class GameObject:
    """Базовый класс для всех игровых объектов (змейка, яблоко)."""

    def __init__(self, body_color=None):
        """Инициализирует игровой объект.

        Args:
            body_color: Цвет объекта в формате RGB.
        """
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = body_color

    def draw_cell(self, position, fill_color, border_color=BORDER_COLOR):
        """Отрисовывает одну клетку игрового поля с заливкой и границей.

        Args:
            position: Координаты верхнего левого угла клетки.
            fill_color: Цвет заливки в формате RGB.
            border_color: Цвет границы. Если None, граница не рисуется.
        """
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, fill_color, rect)
        if border_color is not None:
            pygame.draw.rect(screen, border_color, rect, 1)

    def draw(self):
        """Отрисовывает весь игровой объект."""
        raise NotImplementedError(
            f"Метод draw() должен быть реализован в классе "
            f"{self.__class__.__name__}"
        )


class Apple(GameObject):
    """Игровой объект «Яблоко». Появляется в случайной свободной клетке."""

    def __init__(self, occupied_positions=None, body_color=APPLE_COLOR):
        """Создаёт яблоко и размещает его в случайной точке.

        Args:
            occupied_positions: Список занятых позиций,
            куда яблоко не должно попасть.
            body_color: Цвет яблока (по умолчанию — красный).
        """
        super().__init__(body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=None):
        """Размещает яблоко в случайной незанятой клетке поля."""
        while True:
            new_position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if (
                occupied_positions is None or
                new_position not in occupied_positions
            ):
                self.position = new_position
                break

    def draw(self):
        """Отрисовывает яблоко как одну закрашенную клетку."""
        self.draw_cell(self.position, self.body_color)


class Snake(GameObject):
    """Игровой объект «Змейка».

    Хранит сегменты, отвечает за движение и рост.
    """

    def __init__(self, body_color=SNAKE_COLOR):
        """Создаёт змейку и инициализирует её начальное состояние.

        Args:
            body_color: Цвет змейки (по умолчанию — зелёный).
        """
        super().__init__(body_color)
        self.reset()

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self, new_direction):
        """Обновляет направление движения змейки, если оно допустимо."""
        if new_direction is None:
            return

        opposite = (
            (self.direction == UP and new_direction == DOWN)
            or (self.direction == DOWN and new_direction == UP)
            or (self.direction == LEFT and new_direction == RIGHT)
            or (self.direction == RIGHT and new_direction == LEFT)
        )
        if not opposite:
            self.direction = new_direction

    def move(self):
        """Выполняет один шаг движения змейки с зацикливанием поля."""
        head_position = self.get_head_position()
        x, y = head_position
        dx, dy = self.direction

        new_head = (
            (x + (dx * GRID_SIZE)) % SCREEN_WIDTH,
            (y + (dy * GRID_SIZE)) % SCREEN_HEIGHT,
        )

        self.positions.insert(0, new_head)
        self.last = (
            self.positions.pop()
            if len(self.positions) > self.length
            else None
        )

    def reset(self):
        """Сбрасывает змейку в начальное состояние после столкновения."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.last = None

    def draw_head(self):
        """Отрисовывает только голову змейки."""
        head_pos = self.get_head_position()
        self.draw_cell(head_pos, self.body_color)

    def erase_tail(self):
        """Стирает сегмент хвоста, который змейка покинула при движении."""
        if self.last:
            self.draw_cell(
                self.last,
                BOARD_BACKGROUND_COLOR,
                border_color=None
            )

    def draw(self):
        """Полностью отрисовывает змейку (все сегменты)."""
        for position in self.positions[:-1]:
            self.draw_cell(position, self.body_color)
        self.draw_head()


def handle_keys(game_object):
    """Обрабатывает события ввода и обновляет направление змейки."""
    new_direction = None

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            pygame.quit()
            raise SystemExit

        if event.type != pygame.KEYDOWN:
            continue

        if event.key in VALID_KEYS:
            new_direction = KEY_TO_DIRECTION[event.key]

    game_object.update_direction(new_direction)


def main():
    """Точка входа в игру. Запускает игровой цикл."""
    clock = pygame.time.Clock()
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)
    score = 0

    screen.fill(BOARD_BACKGROUND_COLOR)
    apple.draw()
    snake.draw()
    pygame.display.update()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.move()

        ate = snake.get_head_position() == apple.position

        if ate:
            snake.length += 1
            score += 1
            apple.randomize_position(snake.positions)
            pygame.display.set_caption(f"Змейка | Очки: {score}")
        elif snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            score = 0
            pygame.display.set_caption(f"Змейка | Очки: {score}")

            screen.fill(BOARD_BACKGROUND_COLOR)
            apple.draw()
            snake.draw()
            pygame.display.update()
            continue

        snake.draw_head()
        if not ate:
            snake.erase_tail()

        apple.draw()
        pygame.display.update()


if __name__ == "__main__":
    main()
