"""
node.py
Defines the Node (cell) class used by the Grid. Each Node knows its own
position, size, neighbors, and drawing state (empty / wall / visited / path
/ start / end / weight-for-Dijkstra-demo).
"""

import pygame

# ----- Color palette (kept in one place so the whole app is easy to re-theme) -----
COLOR_EMPTY = (255, 255, 255)
COLOR_WALL = (34, 34, 34)
COLOR_START = (46, 204, 113)
COLOR_END = (231, 76, 60)
COLOR_VISITED = (174, 214, 241)
COLOR_FRONTIER = (133, 193, 233)
COLOR_PATH = (241, 196, 15)
COLOR_GRID_LINE = (210, 210, 210)
COLOR_WEIGHT = (253, 235, 208)


class Node:
    __slots__ = (
        "row", "col", "x", "y", "size",
        "is_wall", "is_start", "is_end",
        "visited", "is_frontier", "is_path",
        "weight", "neighbors",
    )

    def __init__(self, row, col, size):
        self.row = row
        self.col = col
        self.size = size
        self.x = col * size
        self.y = row * size

        self.is_wall = False
        self.is_start = False
        self.is_end = False

        self.visited = False
        self.is_frontier = False
        self.is_path = False

        self.weight = 1  # used by Dijkstra to demonstrate weighted terrain
        self.neighbors = []

    # ---- state helpers ----
    def reset_search_state(self):
        """Clear only the algorithm's visited/frontier/path markings."""
        self.visited = False
        self.is_frontier = False
        self.is_path = False

    def reset_all(self):
        """Full reset: also clears walls/start/end/weight."""
        self.reset_search_state()
        self.is_wall = False
        self.is_start = False
        self.is_end = False
        self.weight = 1

    def make_wall(self):
        if not self.is_start and not self.is_end:
            self.is_wall = True

    def remove_wall(self):
        self.is_wall = False

    def get_color(self):
        if self.is_start:
            return COLOR_START
        if self.is_end:
            return COLOR_END
        if self.is_wall:
            return COLOR_WALL
        if self.is_path:
            return COLOR_PATH
        if self.is_frontier:
            return COLOR_FRONTIER
        if self.visited:
            return COLOR_VISITED
        if self.weight > 1:
            return COLOR_WEIGHT
        return COLOR_EMPTY

    def draw(self, surface):
        pygame.draw.rect(
            surface, self.get_color(),
            (self.x, self.y, self.size, self.size),
        )
        pygame.draw.rect(
            surface, COLOR_GRID_LINE,
            (self.x, self.y, self.size, self.size), 1,
        )

    def __repr__(self):
        return f"Node({self.row},{self.col})"

    def __lt__(self, other):
        # Needed so Node objects can sit in a heapq alongside equal priorities
        return False
