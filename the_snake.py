"""Игра «Змейка» на PyGame: игровое поле, яблоко и змейка."""
from random import choice, randint
import pygame

# --- Инициализация и глобальные переменные ---
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')

# --- Константы ---
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Скорость игры (кадров в секунду)
SPEED = 20

# Словарь: клавиша -> направление
KEY_TO_DIRECTION = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}

# Множество валидных клавиш (через set comprehension)
VALID_KEYS = {key for key in KEY_TO_DIRECTION}


class GameObject:
    """
    Базовый класс для всех игровых объектов (змейка, яблоко).
    
    Обеспечивает общую логику отрисовки одной клетки поля.
    Наследующие классы должны реализовать метод draw() для отрисовки всего объекта.
    """

    def __init__(self, body_color=None):
        """
        Инициализирует игровой объект.
        
        Args:
            body_color (tuple[int, int, int] | None): Цвет объекта в формате RGB.
                Если не указан, остаётся None (должен быть задан в наследнике).
        """
        # Начальная позиция — центр экрана (может быть переопределена в наследниках)
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = body_color

    def draw_cell(self, position, fill_color, border_color=BORDER_COLOR):
        """
        Отрисовывает одну клетку игрового поля с заливкой и границей.
        
        Этот метод инкапсулирует логику отрисовки прямоугольника, чтобы не дублировать её
        в каждом классе. Использует глобальную переменную screen.
        
        Args:
            position (tuple[int, int]): Координаты верхнего левого угла клетки.
            fill_color (tuple[int, int, int]): Цвет заливки в формате RGB.
            border_color (tuple[int, int, int] | None): Цвет границы. 
                Если None, граница не рисуется.
        """
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, fill_color, rect)
        if border_color is not None:
            pygame.draw.rect(screen, border_color, rect, 1)

    def draw(self):
        """
        Отрисовывает весь игровой объект.
        
        Должен быть реализован в каждом наследнике (Snake, Apple).
        Вызывает NotImplementedError, если не переопределён.
        
        Raises:
            NotImplementedError: Если метод не реализован в дочернем классе.
        """
        raise NotImplementedError(
            f'Метод draw() должен быть реализован в классе '
            f'{self.__class__.__name__}'
        )


class Apple(GameObject):
    """
    Игровой объект «Яблоко».
    
    Появляется в случайной свободной клетке игрового поля.
    При съедании змеёй пересоздаётся в новой случайной позиции.
    """

    def __init__(self, occupied_positions=None, body_color=APPLE_COLOR):
        """
        Создаёт яблоко и размещает его в случайной точке.
        
        Args:
            occupied_positions (list[tuple[int, int]] | None): Список занятых позиций,
                куда яблоко не должно попасть (например, сегменты змейки).
            body_color (tuple[int, int, int]): Цвет яблока (по умолчанию — красный).
        """
        super().__init__(body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=None):
        """
        Размещает яблоко в случайной незанятой клетке поля.
        
        Если передан список занятых позиций, будет искать место вне этого списка.
        Гарантирует, что яблоко не появится внутри змейки.
        
        Args:
            occupied_positions (list[tuple[int, int]] | None): Позиции, которые нужно избегать.
        """
        while True:
            new_position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if occupied_positions is None or new_position not in occupied_positions:
                self.position = new_position
                break

    def draw(self):
        """
        Отрисовывает яблоко как одну закрашенную клетку.
        Использует базовый метод draw_cell для единообразия отрисовки.
        """
        self.draw_cell(self.position, self.body_color)


class Snake(GameObject):
    """
    Игровой объект «Змейка».
    
    Хранит список сегментов, отвечает за движение, изменение направления,
    рост при поедании яблока и проверку столкновений.
    """

    def __init__(self, body_color=SNAKE_COLOR):
        """
        Создаёт змейку и инициализирует её начальное состояние.
        
        Args:
            body_color (tuple[int, int, int]): Цвет змейки (по умолчанию — зелёный).
        """
        super().__init__(body_color)
        self.reset()

    def get_head_position(self):
        """
        Возвращает координаты головы змейки.
        
        Returns:
            tuple[int, int]: Координаты головы (x, y).
        """
        return self.positions[0]

    def update_direction(self, new_direction):
        """
        Обновляет направление движения змейки, если оно допустимо.
        
        Запрещает разворот на 180 градусов (нельзя пойти вверх, если двигались вниз, и т.д.).
        
        Args:
            new_direction (tuple[int, int] | None): Новое направление в виде вектора (dx, dy).
        """
        if new_direction is None:
            return

        # Проверка на противоположное направление
        opposite = (
            (self.direction == UP and new_direction == DOWN) or
            (self.direction == DOWN and new_direction == UP) or
            (self.direction == LEFT and new_direction == RIGHT) or
            (self.direction == RIGHT and new_direction == LEFT)
        )
        if not opposite:
            self.direction = new_direction

    def move(self):
        """
        Выполняет один шаг движения змейки.
        
        Вычисляет новую позицию головы, добавляет её в начало списка сегментов
        и удаляет последний сегмент (если змейка не растёт в этом кадре).
        Поддерживает «зацикленное» поле (выход за край экрана телепортирует на противоположную сторону).
        """
        head_position = self.get_head_position()
        x, y = head_position
        dx, dy = self.direction

        new_head = (
            (x + (dx * GRID_SIZE)) % SCREEN_WIDTH,
            (y + (dy * GRID_SIZE)) % SCREEN_HEIGHT,
        )

        self.positions.insert(0, new_head)
        # Сохраняем старый хвост для последующего стирания, если змейка не выросла
        self.last = self.positions.pop() if len(self.positions) > self.length else None

    def reset(self):
        """
        Сбрасывает змейку в начальное состояние (после столкновения с собой).
        
        Устанавливает длину 1, начальную позицию, случайное направление и очищает историю хвоста.
        """
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.last = None

    def draw_head(self):
        """
        Отрисовывает только голову змейки.
        
        Используется в основном игровом цикле для частичной перерисовки.
        Получает позицию головы через get_head_position и рисует её через draw_cell.
        """
        head_pos = self.get_head_position()
        self.draw_cell(head_pos, self.body_color)

    def erase_tail(self):
        """
        Стирает сегмент хвоста, который змейка покинула при последнем движении.
        
        Рисует на месте старого хвоста цвет фона, создавая эффект движения.
        Выполняется только если есть сохранённая позиция хвоста (self.last).
        """
        if self.last:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR, border_color=None)

    def draw(self):
        """
        Полностью отрисовывает змейку (все сегменты).
        
        Используется при старте игры и после сброса (reset).
        Рисует все сегменты кроме головы, затем отдельно рисует голову.
        """
        for position in self.positions[:-1]:
            self.draw_cell(position, self.body_color)
        self.draw_head()


def handle_keys(game_object):
    """
    Обрабатывает события ввода (нажатия клавиш) и обновляет направление змейки.
    
    Проверяет события закрытия окна и нажатия Esc для выхода из игры.
    Обрабатывает нажатия стрелок, преобразуя их в векторы направлений через словарь KEY_TO_DIRECTION.
    
    Args:
        game_object (Snake): Экземпляр змейки, которому нужно обновить направление.
    """
    new_direction = None

    for event in pygame.event.get():
        # Guard-блок: закрытие окна крестиком
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        # Guard-блок: выход по клавише Esc
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            pygame.quit()
            raise SystemExit

        # Пропускаем все события, не являющиеся нажатием клавиши
        if event.type != pygame.KEYDOWN:
            continue

        # Если нажата одна из кнопок управления — получаем направление из словаря
        if event.key in VALID_KEYS:
            new_direction = KEY_TO_DIRECTION[event.key]

    game_object.update_direction(new_direction)


def main():
    """
    Точка входа в игру. Инициализирует pygame, создаёт объекты и запускает игровой цикл.
    
    Настраивает окно, создаёт экземпляры змейки и яблока, выполняет первоначальную отрисовку.
    В бесконечном цикле обрабатывает ввод, движение, логику столкновений и отрисовку кадров.
    """
    clock = pygame.time.Clock()

    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)

    # --- ПЕРВОНАЧАЛЬНАЯ ОТРИСОВКА (ОДИН РАЗ ПЕРЕД ЦИКЛОМ) ---
    screen.fill(BOARD_BACKGROUND_COLOR)
    apple.draw()
    snake.draw()
    pygame.display.update()

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.move()

        ate = snake.get_head_position() == apple.position
        
        # Логика событий: либо съела яблоко, либо врезалась в себя (взаимоисключающие)
        if ate:
            snake.length += 1
            apple.randomize_position(snake.positions)
        elif snake.get_head_position() in snake.positions[1:]:
            # --- СБРОС И ПОЛНАЯ ПЕРЕРИСОВКА ---
            snake.reset()
            apple.randomize_position(snake.positions)
            
            screen.fill(BOARD_BACKGROUND_COLOR)  # Заполняем фон только при необходимости
            apple.draw()
            snake.draw()
            pygame.display.update()               # Обновляем экран сразу после полной перерисовки
            continue                            # Пропускаем остальную отрисовку этого кадра

        # --- ЧАСТИЧНАЯ ОТРИСОВКА (обычный кадр) ---
        # Рисуем новую голову поверх старого места
        snake.draw_head()
        
        # Если не съели яблоко, значит хвост сдвинулся — нужно затереть старый хвост
        if not ate:
            snake.erase_tail()

        # Яблоко рисуем каждый кадр (проще всего, оно одно)
        apple.draw()

        pygame.display.update()


if __name__ == '__main__':
    main()
