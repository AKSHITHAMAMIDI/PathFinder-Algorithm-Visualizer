"""
main.py
PathFinder - Algorithm Visualizer (Python / Pygame edition)

A desktop reimplementation of the original React/TypeScript project.
Visually demonstrates BFS, DFS, Dijkstra, and A* pathfinding, lets you
draw obstacles by hand, generate random or recursive-division mazes, and
watch the algorithm explore the grid step by step.

Run:
    pip install -r requirements.txt
    python main.py

Controls:
    Left click + drag   -> place walls (first click sets Start, second sets End)
    Right click + drag  -> erase walls
    Shift + Left click   -> move Start
    Ctrl  + Left click   -> move End
    1 / 2 / 3 / 4         -> select BFS / DFS / Dijkstra / A*
    SPACE                 -> run the selected algorithm
    M                     -> generate a random-obstacle maze
    N                     -> generate a recursive-division maze
    C                     -> clear the whole board
    R                     -> clear the search (keep walls/start/end)
    +  /  -                -> speed up / slow down the animation
"""

import sys
import pygame

from grid import Grid
from node import COLOR_START, COLOR_END, COLOR_WALL, COLOR_PATH, COLOR_VISITED
from algorithms import ALGORITHMS

# ----------------------------- Configuration ----------------------------- #
CELL_SIZE = 24
ROWS, COLS = 25, 45
GRID_WIDTH = COLS * CELL_SIZE
GRID_HEIGHT = ROWS * CELL_SIZE
PANEL_HEIGHT = 96
WIDTH, HEIGHT = GRID_WIDTH, GRID_HEIGHT + PANEL_HEIGHT

BG_PANEL = (28, 30, 38)
TEXT_COLOR = (235, 235, 235)
MUTED = (150, 153, 163)
ACCENT = (52, 152, 219)

FONT_NAME = "freesansbold.ttf"


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("PathFinder – Algorithm Visualizer")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(FONT_NAME, 16)
        self.font_small = pygame.font.Font(FONT_NAME, 13)
        self.font_big = pygame.font.Font(FONT_NAME, 20)

        self.grid = Grid(ROWS, COLS, CELL_SIZE)
        self._default_start_end()

        self.algorithm_name = "A*"
        self.generator = None
        self.running_search = False
        self.finished_message = ""
        self.steps_per_frame = 4  # animation speed

        self.mouse_down_left = False
        self.mouse_down_right = False

    # ------------------------------------------------------------------ #
    def _default_start_end(self):
        start = self.grid.nodes[ROWS // 2][5]
        end = self.grid.nodes[ROWS // 2][COLS - 6]
        self.grid.set_start(start)
        self.grid.set_end(end)

    # ------------------------------------------------------------------ #
    def run(self):
        while True:
            self._handle_events()
            if self.running_search:
                self._advance_search()
            self._draw()
            self.clock.tick(60)

    # ------------------------------------------------------------------ #
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.mouse_down_left = True
                    self._handle_left_click(event.pos)
                elif event.button == 3:
                    self.mouse_down_right = True
                    self._handle_right_click(event.pos)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.mouse_down_left = False
                elif event.button == 3:
                    self.mouse_down_right = False

            elif event.type == pygame.MOUSEMOTION:
                if self.mouse_down_left:
                    self._handle_left_click(event.pos, dragging=True)
                elif self.mouse_down_right:
                    self._handle_right_click(event.pos)

    def _handle_keydown(self, event):
        if self.running_search:
            # Only allow speed changes / quit while animating
            if event.key in (pygame.K_PLUS, pygame.K_EQUALS):
                self.steps_per_frame = min(60, self.steps_per_frame + 2)
            elif event.key in (pygame.K_MINUS, pygame.K_UNDERSCORE):
                self.steps_per_frame = max(1, self.steps_per_frame - 2)
            return

        if event.key == pygame.K_1:
            self.algorithm_name = "BFS"
        elif event.key == pygame.K_2:
            self.algorithm_name = "DFS"
        elif event.key == pygame.K_3:
            self.algorithm_name = "Dijkstra"
        elif event.key == pygame.K_4:
            self.algorithm_name = "A*"
        elif event.key == pygame.K_SPACE:
            self._start_search()
        elif event.key == pygame.K_m:
            self.grid.random_maze(weighted=(self.algorithm_name in ("Dijkstra", "A*")))
            self.finished_message = "Random maze generated"
        elif event.key == pygame.K_n:
            self.grid.recursive_division_maze()
            self.finished_message = "Recursive-division maze generated"
        elif event.key == pygame.K_c:
            self.grid.clear_all()
            self._default_start_end()
            self.finished_message = "Board cleared"
        elif event.key == pygame.K_r:
            self.grid.clear_search()
            self.finished_message = "Search cleared"
        elif event.key in (pygame.K_PLUS, pygame.K_EQUALS):
            self.steps_per_frame = min(60, self.steps_per_frame + 2)
        elif event.key in (pygame.K_MINUS, pygame.K_UNDERSCORE):
            self.steps_per_frame = max(1, self.steps_per_frame - 2)

    # ------------------------------------------------------------------ #
    def _handle_left_click(self, pos, dragging=False):
        if self.running_search:
            return
        x, y = pos
        if y >= GRID_HEIGHT:
            self._handle_panel_click(pos)
            return
        node = self.grid.node_at_pixel(x, y)
        if node is None:
            return

        mods = pygame.key.get_mods()
        if mods & pygame.KMOD_SHIFT:
            self.grid.set_start(node)
        elif mods & pygame.KMOD_CTRL:
            self.grid.set_end(node)
        elif not dragging and self.grid.start is None:
            self.grid.set_start(node)
        elif not dragging and self.grid.end is None and node is not self.grid.start:
            self.grid.set_end(node)
        elif node is not self.grid.start and node is not self.grid.end:
            node.make_wall()

    def _handle_right_click(self, pos):
        if self.running_search:
            return
        x, y = pos
        if y >= GRID_HEIGHT:
            return
        node = self.grid.node_at_pixel(x, y)
        if node:
            node.remove_wall()

    def _handle_panel_click(self, pos):
        x, y = pos
        for rect, name in self._button_rects():
            if rect.collidepoint(x, y):
                if name == "run":
                    self._start_search()
                elif name == "maze":
                    self.grid.random_maze(weighted=(self.algorithm_name in ("Dijkstra", "A*")))
                    self.finished_message = "Random maze generated"
                elif name == "clear":
                    self.grid.clear_all()
                    self._default_start_end()
                    self.finished_message = "Board cleared"
                else:
                    self.algorithm_name = name

    # ------------------------------------------------------------------ #
    def _start_search(self):
        if not self.grid.start or not self.grid.end:
            self.finished_message = "Set both Start and End first"
            return
        self.grid.clear_search()
        algo_fn = ALGORITHMS[self.algorithm_name]
        self.generator = algo_fn(self.grid, self.grid.start, self.grid.end)
        self.running_search = True
        self.finished_message = f"Running {self.algorithm_name}..."

    def _advance_search(self):
        for _ in range(self.steps_per_frame):
            try:
                result = next(self.generator)
            except StopIteration:
                self.running_search = False
                return

            if isinstance(result, tuple) and result[0] == "done":
                _, path, cost = result
                self.running_search = False
                if path:
                    for node in path:
                        node.is_path = True
                    self.finished_message = (
                        f"{self.algorithm_name} found a path — "
                        f"{len(path)} steps, cost {cost}"
                    )
                else:
                    self.finished_message = f"{self.algorithm_name}: no path found"
                return

    # ------------------------------------------------------------------ #
    def _button_rects(self):
        """Layout of the bottom control panel; returns (Rect, id) pairs."""
        buttons = []
        x = 12
        y = GRID_HEIGHT + 10
        algo_w, algo_h = 78, 32
        for name in ("BFS", "DFS", "Dijkstra", "A*"):
            buttons.append((pygame.Rect(x, y, algo_w, algo_h), name))
            x += algo_w + 8

        x += 16
        buttons.append((pygame.Rect(x, y, 90, algo_h), "run"))
        x += 90 + 8
        buttons.append((pygame.Rect(x, y, 110, algo_h), "maze"))
        x += 110 + 8
        buttons.append((pygame.Rect(x, y, 80, algo_h), "clear"))
        return buttons

    # ------------------------------------------------------------------ #
    def _draw(self):
        self.screen.fill((255, 255, 255))
        for node in self.grid.all_nodes():
            node.draw(self.screen)
        self._draw_panel()
        pygame.display.flip()

    def _draw_panel(self):
        panel_rect = pygame.Rect(0, GRID_HEIGHT, WIDTH, PANEL_HEIGHT)
        pygame.draw.rect(self.screen, BG_PANEL, panel_rect)

        for rect, name in self._button_rects():
            if name == "run":
                color = (39, 174, 96)
                label = "Run  (Space)"
            elif name == "maze":
                color = (142, 68, 173)
                label = "Random Maze (M)"
            elif name == "clear":
                color = (192, 57, 43)
                label = "Clear (C)"
            else:
                color = ACCENT if name == self.algorithm_name else (52, 55, 68)
                label = name

            pygame.draw.rect(self.screen, color, rect, border_radius=6)
            if name == self.algorithm_name and name in ALGORITHMS:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=6)
            text = self.font_small.render(label, True, (255, 255, 255))
            self.screen.blit(
                text,
                (rect.centerx - text.get_width() // 2, rect.centery - text.get_height() // 2),
            )

        status = self.finished_message or "Draw walls, place Start/End, pick an algorithm, hit Run"
        status_surf = self.font.render(status, True, TEXT_COLOR)
        self.screen.blit(status_surf, (12, GRID_HEIGHT + 52))

        speed_surf = self.font_small.render(
            f"Speed: {self.steps_per_frame} steps/frame  (+/-)", True, MUTED
        )
        self.screen.blit(speed_surf, (WIDTH - speed_surf.get_width() - 12, GRID_HEIGHT + 52))

        legend_surf = self.font_small.render(
            "Shift+Click: move Start   Ctrl+Click: move End   Right-drag: erase   N: recursive maze   R: reset search",
            True, MUTED,
        )
        self.screen.blit(legend_surf, (12, GRID_HEIGHT + 74))


if __name__ == "__main__":
    App().run()
