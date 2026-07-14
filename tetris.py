import random
import sys

import pygame


# =========================
# 기본 설정
# =========================
pygame.init()

BLOCK_SIZE = 30
BOARD_WIDTH = 10
BOARD_HEIGHT = 20

BOARD_PIXEL_WIDTH = BOARD_WIDTH * BLOCK_SIZE
BOARD_PIXEL_HEIGHT = BOARD_HEIGHT * BLOCK_SIZE

SIDE_PANEL_WIDTH = 180
SCREEN_WIDTH = BOARD_PIXEL_WIDTH + SIDE_PANEL_WIDTH
SCREEN_HEIGHT = BOARD_PIXEL_HEIGHT

FPS = 60

BLACK = (15, 15, 20)
WHITE = (240, 240, 240)
GRAY = (55, 55, 65)
GRID_COLOR = (40, 40, 50)
PANEL_COLOR = (25, 25, 32)

COLORS = {
    "I": (0, 220, 220),
    "O": (240, 220, 0),
    "T": (170, 0, 220),
    "S": (0, 210, 80),
    "Z": (230, 40, 40),
    "J": (40, 80, 230),
    "L": (240, 140, 20),
}


# =========================
# 테트로미노 모양
# =========================
SHAPES = {
    "I": [
        [
            [0, 0, 0, 0],
            [1, 1, 1, 1],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 0, 1, 0],
            [0, 0, 1, 0],
            [0, 0, 1, 0],
            [0, 0, 1, 0],
        ],
    ],
    "O": [
        [
            [1, 1],
            [1, 1],
        ],
    ],
    "T": [
        [
            [0, 1, 0],
            [1, 1, 1],
            [0, 0, 0],
        ],
        [
            [0, 1, 0],
            [0, 1, 1],
            [0, 1, 0],
        ],
        [
            [0, 0, 0],
            [1, 1, 1],
            [0, 1, 0],
        ],
        [
            [0, 1, 0],
            [1, 1, 0],
            [0, 1, 0],
        ],
    ],
    "S": [
        [
            [0, 1, 1],
            [1, 1, 0],
            [0, 0, 0],
        ],
        [
            [0, 1, 0],
            [0, 1, 1],
            [0, 0, 1],
        ],
    ],
    "Z": [
        [
            [1, 1, 0],
            [0, 1, 1],
            [0, 0, 0],
        ],
        [
            [0, 0, 1],
            [0, 1, 1],
            [0, 1, 0],
        ],
    ],
    "J": [
        [
            [1, 0, 0],
            [1, 1, 1],
            [0, 0, 0],
        ],
        [
            [0, 1, 1],
            [0, 1, 0],
            [0, 1, 0],
        ],
        [
            [0, 0, 0],
            [1, 1, 1],
            [0, 0, 1],
        ],
        [
            [0, 1, 0],
            [0, 1, 0],
            [1, 1, 0],
        ],
    ],
    "L": [
        [
            [0, 0, 1],
            [1, 1, 1],
            [0, 0, 0],
        ],
        [
            [0, 1, 0],
            [0, 1, 0],
            [0, 1, 1],
        ],
        [
            [0, 0, 0],
            [1, 1, 1],
            [1, 0, 0],
        ],
        [
            [1, 1, 0],
            [0, 1, 0],
            [0, 1, 0],
        ],
    ],
}


# =========================
# 블록 클래스
# =========================
class Tetromino:
    def __init__(self, shape_name):
        self.shape_name = shape_name
        self.rotations = SHAPES[shape_name]
        self.rotation_index = 0
        self.color = COLORS[shape_name]

        shape_width = len(self.current_shape()[0])
        self.x = BOARD_WIDTH // 2 - shape_width // 2
        self.y = -1

    def current_shape(self):
        return self.rotations[self.rotation_index]

    def rotate_clockwise(self):
        self.rotation_index = (
            self.rotation_index + 1
        ) % len(self.rotations)

    def rotate_counterclockwise(self):
        self.rotation_index = (
            self.rotation_index - 1
        ) % len(self.rotations)


# =========================
# 게임 클래스
# =========================
class TetrisGame:
    def __init__(self):
        self.board = self.create_empty_board()
        self.next_piece = self.create_random_piece()
        self.current_piece = self.get_next_piece()

        self.score = 0
        self.lines = 0
        self.level = 1
        self.game_over = False

    @staticmethod
    def create_empty_board():
        return [
            [None for _ in range(BOARD_WIDTH)]
            for _ in range(BOARD_HEIGHT)
        ]

    @staticmethod
    def create_random_piece():
        shape_name = random.choice(list(SHAPES.keys()))
        return Tetromino(shape_name)

    def get_next_piece(self):
        piece = self.next_piece
        self.next_piece = self.create_random_piece()
        return piece

    def get_piece_cells(self, piece, x_offset=0, y_offset=0):
        cells = []
        shape = piece.current_shape()

        for row_index, row in enumerate(shape):
            for column_index, value in enumerate(row):
                if value:
                    board_x = piece.x + column_index + x_offset
                    board_y = piece.y + row_index + y_offset
                    cells.append((board_x, board_y))

        return cells

    def is_valid_position(self, piece, x_offset=0, y_offset=0):
        for x, y in self.get_piece_cells(
            piece,
            x_offset,
            y_offset,
        ):
            if x < 0 or x >= BOARD_WIDTH:
                return False

            if y >= BOARD_HEIGHT:
                return False

            if y >= 0 and self.board[y][x] is not None:
                return False

        return True

    def move_piece(self, dx, dy):
        if self.game_over:
            return False

        if self.is_valid_position(
            self.current_piece,
            x_offset=dx,
            y_offset=dy,
        ):
            self.current_piece.x += dx
            self.current_piece.y += dy
            return True

        return False

    def rotate_piece(self):
        if self.game_over:
            return

        self.current_piece.rotate_clockwise()

        # 벽이나 쌓인 블록과 충돌하면 좌우로 조금 이동하여 회전 시도
        wall_kicks = [0, -1, 1, -2, 2]

        for offset in wall_kicks:
            if self.is_valid_position(
                self.current_piece,
                x_offset=offset,
            ):
                self.current_piece.x += offset
                return

        # 회전할 공간이 없으면 원래 방향으로 복구
        self.current_piece.rotate_counterclockwise()

    def hard_drop(self):
        if self.game_over:
            return

        dropped_cells = 0

        while self.move_piece(0, 1):
            dropped_cells += 1

        self.score += dropped_cells * 2
        self.lock_piece()

    def lock_piece(self):
        for x, y in self.get_piece_cells(self.current_piece):
            if y < 0:
                self.game_over = True
                return

            self.board[y][x] = self.current_piece.color

        cleared_lines = self.clear_completed_lines()
        self.update_score(cleared_lines)

        self.current_piece = self.get_next_piece()

        if not self.is_valid_position(self.current_piece):
            self.game_over = True

    def clear_completed_lines(self):
        remaining_rows = [
            row
            for row in self.board
            if any(cell is None for cell in row)
        ]

        cleared_count = BOARD_HEIGHT - len(remaining_rows)

        for _ in range(cleared_count):
            remaining_rows.insert(
                0,
                [None for _ in range(BOARD_WIDTH)],
            )

        self.board = remaining_rows
        return cleared_count

    def update_score(self, cleared_lines):
        line_scores = {
            0: 0,
            1: 100,
            2: 300,
            3: 500,
            4: 800,
        }

        self.score += line_scores[cleared_lines] * self.level
        self.lines += cleared_lines
        self.level = self.lines // 10 + 1

    def get_fall_interval(self):
        # 레벨이 높아질수록 블록이 빠르게 떨어짐
        return max(100, 700 - (self.level - 1) * 60)

    def reset(self):
        self.__init__()


# =========================
# 화면 출력 함수
# =========================
def draw_block(screen, x, y, color, offset_x=0, offset_y=0):
    block_rect = pygame.Rect(
        offset_x + x * BLOCK_SIZE,
        offset_y + y * BLOCK_SIZE,
        BLOCK_SIZE,
        BLOCK_SIZE,
    )

    pygame.draw.rect(screen, color, block_rect)
    pygame.draw.rect(screen, WHITE, block_rect, 1)

    highlight_rect = pygame.Rect(
        block_rect.x + 4,
        block_rect.y + 4,
        block_rect.width - 8,
        block_rect.height - 8,
    )
    pygame.draw.rect(screen, color, highlight_rect)


def draw_board(screen, game):
    board_rect = pygame.Rect(
        0,
        0,
        BOARD_PIXEL_WIDTH,
        BOARD_PIXEL_HEIGHT,
    )
    pygame.draw.rect(screen, BLACK, board_rect)

    # 고정된 블록 출력
    for y in range(BOARD_HEIGHT):
        for x in range(BOARD_WIDTH):
            color = game.board[y][x]

            if color is not None:
                draw_block(screen, x, y, color)

    # 현재 떨어지는 블록 출력
    if not game.game_over:
        for x, y in game.get_piece_cells(game.current_piece):
            if y >= 0:
                draw_block(
                    screen,
                    x,
                    y,
                    game.current_piece.color,
                )

    # 격자 출력
    for x in range(BOARD_WIDTH + 1):
        pygame.draw.line(
            screen,
            GRID_COLOR,
            (x * BLOCK_SIZE, 0),
            (x * BLOCK_SIZE, BOARD_PIXEL_HEIGHT),
        )

    for y in range(BOARD_HEIGHT + 1):
        pygame.draw.line(
            screen,
            GRID_COLOR,
            (0, y * BLOCK_SIZE),
            (BOARD_PIXEL_WIDTH, y * BLOCK_SIZE),
        )


def draw_next_piece(screen, piece, start_x, start_y):
    shape = piece.current_shape()
    preview_block_size = 22

    for row_index, row in enumerate(shape):
        for column_index, value in enumerate(row):
            if not value:
                continue

            rect = pygame.Rect(
                start_x + column_index * preview_block_size,
                start_y + row_index * preview_block_size,
                preview_block_size,
                preview_block_size,
            )

            pygame.draw.rect(screen, piece.color, rect)
            pygame.draw.rect(screen, WHITE, rect, 1)


def draw_side_panel(screen, game, font, small_font):
    panel_rect = pygame.Rect(
        BOARD_PIXEL_WIDTH,
        0,
        SIDE_PANEL_WIDTH,
        SCREEN_HEIGHT,
    )
    pygame.draw.rect(screen, PANEL_COLOR, panel_rect)

    panel_x = BOARD_PIXEL_WIDTH + 20

    title = font.render("TETRIS", True, WHITE)
    screen.blit(title, (panel_x, 25))

    score_text = small_font.render(
        f"Score: {game.score}",
        True,
        WHITE,
    )
    lines_text = small_font.render(
        f"Lines: {game.lines}",
        True,
        WHITE,
    )
    level_text = small_font.render(
        f"Level: {game.level}",
        True,
        WHITE,
    )

    screen.blit(score_text, (panel_x, 90))
    screen.blit(lines_text, (panel_x, 120))
    screen.blit(level_text, (panel_x, 150))

    next_text = small_font.render("Next", True, WHITE)
    screen.blit(next_text, (panel_x, 205))

    draw_next_piece(
        screen,
        game.next_piece,
        panel_x + 15,
        245,
    )

    controls = [
        "Controls",
        "← → : Move",
        "↑ : Rotate",
        "↓ : Down",
        "Space : Drop",
        "R : Restart",
        "ESC : Quit",
    ]

    start_y = 380

    for index, text in enumerate(controls):
        rendered_text = small_font.render(text, True, WHITE)
        screen.blit(
            rendered_text,
            (panel_x, start_y + index * 27),
        )


def draw_game_over(screen, font, small_font):
    overlay = pygame.Surface(
        (BOARD_PIXEL_WIDTH, BOARD_PIXEL_HEIGHT),
        pygame.SRCALPHA,
    )
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    game_over_text = font.render(
        "GAME OVER",
        True,
        WHITE,
    )
    restart_text = small_font.render(
        "Press R to restart",
        True,
        WHITE,
    )

    game_over_rect = game_over_text.get_rect(
        center=(
            BOARD_PIXEL_WIDTH // 2,
            BOARD_PIXEL_HEIGHT // 2 - 20,
        )
    )
    restart_rect = restart_text.get_rect(
        center=(
            BOARD_PIXEL_WIDTH // 2,
            BOARD_PIXEL_HEIGHT // 2 + 25,
        )
    )

    screen.blit(game_over_text, game_over_rect)
    screen.blit(restart_text, restart_rect)


# =========================
# 메인 실행 함수
# =========================
def main():
    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    pygame.display.set_caption("Pygame Tetris")

    clock = pygame.time.Clock()

    font = pygame.font.SysFont(
        ["arial", "malgungothic"],
        32,
        bold=True,
    )
    small_font = pygame.font.SysFont(
        ["arial", "malgungothic"],
        18,
    )

    game = TetrisGame()

    fall_timer = 0
    soft_drop_timer = 0
    move_timer = 0

    running = True

    while running:
        elapsed_time = clock.tick(FPS)
        fall_timer += elapsed_time
        soft_drop_timer += elapsed_time
        move_timer += elapsed_time

        # -------------------------
        # 이벤트 처리
        # -------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_r:
                    game.reset()
                    fall_timer = 0

                elif not game.game_over:
                    if event.key == pygame.K_LEFT:
                        game.move_piece(-1, 0)
                        move_timer = 0

                    elif event.key == pygame.K_RIGHT:
                        game.move_piece(1, 0)
                        move_timer = 0

                    elif event.key == pygame.K_UP:
                        game.rotate_piece()

                    elif event.key == pygame.K_DOWN:
                        if game.move_piece(0, 1):
                            game.score += 1
                        else:
                            game.lock_piece()

                        soft_drop_timer = 0
                        fall_timer = 0

                    elif event.key == pygame.K_SPACE:
                        game.hard_drop()
                        fall_timer = 0

        # -------------------------
        # 키를 길게 눌렀을 때 이동
        # -------------------------
        keys = pygame.key.get_pressed()

        if not game.game_over:
            if move_timer >= 110:
                if keys[pygame.K_LEFT]:
                    game.move_piece(-1, 0)
                    move_timer = 0

                elif keys[pygame.K_RIGHT]:
                    game.move_piece(1, 0)
                    move_timer = 0

            if keys[pygame.K_DOWN] and soft_drop_timer >= 50:
                if game.move_piece(0, 1):
                    game.score += 1
                else:
                    game.lock_piece()

                soft_drop_timer = 0
                fall_timer = 0

            # -------------------------
            # 자동 낙하
            # -------------------------
            if fall_timer >= game.get_fall_interval():
                if not game.move_piece(0, 1):
                    game.lock_piece()

                fall_timer = 0

        # -------------------------
        # 화면 출력
        # -------------------------
        screen.fill(BLACK)

        draw_board(screen, game)
        draw_side_panel(
            screen,
            game,
            font,
            small_font,
        )

        if game.game_over:
            draw_game_over(screen, font, small_font)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()