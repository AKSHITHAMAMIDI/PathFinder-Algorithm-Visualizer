"""
grid.py
The Grid owns the 2D array of Node objects, builds neighbor relationships,
converts mouse pixel coordinates into row/col, and generates random mazes
via recursive division (a classic maze-generation algorithm).
"""

import random
from node import Node


class Grid:
    def __init__(self, rows, cols, cell_size):
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.nodes = [
            [Node(r, c, cell_size) for c in range(cols)]
            for r in range(rows)
        ]
        self.start = None
        self.end = None
        self._wire_neighbors()

    # ---------------------------------------------------------------- #
    def _wire_neighbors(self):
        """Precompute 4-directional neighbors (up/down/left/right) for speed."""
        for r in range(self.rows):
            for c in range(self.cols):
                node = self.nodes[r][c]
                node.neighbors = []
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        node.neighbors.append(self.nodes[nr][nc])

    def get_neighbors(self, node):
        return [n for n in node.neighbors if not n.is_wall]

    def node_at_pixel(self, x, y):
        col = x // self.cell_size
        row = y // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.nodes[row][col]
        return None

    # ---------------------------------------------------------------- #
    def set_start(self, node):
        if self.start:
            self.start.is_start = False
        node.is_wall = False
        node.is_start = True
        node.is_end = False
        self.start = node

    def set_end(self, node):
        if self.end:
            self.end.is_end = False
        node.is_wall = False
        node.is_end = True
        node.is_start = False
        self.end = node

    def clear_search(self):
        for row in self.nodes:
            for node in row:
                node.reset_search_state()

    def clear_all(self):
        for row in self.nodes:
            for node in row:
                node.reset_all()
        self.start = None
        self.end = None

    def clear_walls_only(self):
        for row in self.nodes:
            for node in row:
                node.is_wall = False
                node.weight = 1

    def all_nodes(self):
        for row in self.nodes:
            for node in row:
                yield node

    # ---------------------------------------------------------------- #
    def random_maze(self, wall_density=0.28, weighted=False):
        """Sprinkle random walls (fast 'obstacle course' maze)."""
        self.clear_search()
        self.clear_walls_only()
        for node in self.all_nodes():
            if node.is_start or node.is_end:
                continue
            if random.random() < wall_density:
                node.is_wall = True
            elif weighted and random.random() < 0.15:
                node.weight = random.choice([2, 3, 4, 5])

    def recursive_division_maze(self):
        """
        Classic recursive-division maze: start with an open room bordered
        by walls, then recursively bisect the free space with a wall that
        has one gap, alternating horizontal/vertical cuts.
        """
        self.clear_search()
        self.clear_walls_only()

        # Border walls
        for r in range(self.rows):
            for c in (0, self.cols - 1):
                self.nodes[r][c].is_wall = True
        for c in range(self.cols):
            for r in (0, self.rows - 1):
                self.nodes[r][c].is_wall = True

        def divide(r1, r2, c1, c2):
            height = r2 - r1
            width = c2 - c1
            if height < 3 or width < 3:
                return

            horizontal = height > width if height != width else random.random() < 0.5

            if horizontal:
                wall_row = random.randrange(r1 + 1, r2, 2) if (r2 - r1 - 1) > 1 else r1 + 1
                gap_col = random.randrange(c1, c2 + 1)
                for c in range(c1, c2 + 1):
                    if c != gap_col:
                        self._safe_wall(wall_row, c)
                divide(r1, wall_row - 1, c1, c2)
                divide(wall_row + 1, r2, c1, c2)
            else:
                wall_col = random.randrange(c1 + 1, c2, 2) if (c2 - c1 - 1) > 1 else c1 + 1
                gap_row = random.randrange(r1, r2 + 1)
                for r in range(r1, r2 + 1):
                    if r != gap_row:
                        self._safe_wall(r, wall_col)
                divide(r1, r2, c1, wall_col - 1)
                divide(r1, r2, wall_col + 1, c2)

        divide(1, self.rows - 2, 1, self.cols - 2)

    def _safe_wall(self, r, c):
        if 0 <= r < self.rows and 0 <= c < self.cols:
            node = self.nodes[r][c]
            if not node.is_start and not node.is_end:
                node.is_wall = True
