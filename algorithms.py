"""
algorithms.py
BFS, DFS, Dijkstra, and A* — each implemented as a Python *generator* that
yields once per visited node. The UI calls next() on the generator every
frame (at a speed the user controls), which is what produces the animated
"exploration then final path" effect, mirroring what the original
React/TypeScript visualizer did with step-by-step state updates.

Every algorithm follows the same contract:
    yield "step"                after marking a node visited/frontier
    yield ("done", path, cost)  once when finished (path may be [] if none)
"""

import heapq
from collections import deque


def _reconstruct_path(came_from, end):
    path = []
    node = end
    while node in came_from:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path


def _mark_frontier(nodes):
    for n in nodes:
        n.is_frontier = True


# --------------------------------------------------------------------- #
def bfs(grid, start, end):
    """Breadth-First Search — unweighted shortest path, explores in rings."""
    queue = deque([start])
    came_from = {}
    visited_set = {start}

    while queue:
        current = queue.popleft()
        current.is_frontier = False
        if current is not start and current is not end:
            current.visited = True

        if current is end:
            path = _reconstruct_path(came_from, end)
            yield ("done", path, len(path))
            return

        for neighbor in grid.get_neighbors(current):
            if neighbor not in visited_set:
                visited_set.add(neighbor)
                came_from[neighbor] = current
                neighbor.is_frontier = True
                queue.append(neighbor)

        yield "step"

    yield ("done", [], 0)


# --------------------------------------------------------------------- #
def dfs(grid, start, end):
    """Depth-First Search — dives deep first; NOT guaranteed shortest path."""
    stack = [start]
    came_from = {}
    visited_set = {start}

    while stack:
        current = stack.pop()
        current.is_frontier = False
        if current is not start and current is not end:
            current.visited = True

        if current is end:
            path = _reconstruct_path(came_from, end)
            yield ("done", path, len(path))
            return

        for neighbor in grid.get_neighbors(current):
            if neighbor not in visited_set:
                visited_set.add(neighbor)
                came_from[neighbor] = current
                neighbor.is_frontier = True
                stack.append(neighbor)

        yield "step"

    yield ("done", [], 0)


# --------------------------------------------------------------------- #
def dijkstra(grid, start, end):
    """Dijkstra's algorithm — supports weighted terrain via node.weight."""
    dist = {start: 0}
    came_from = {}
    counter = 0  # tie-breaker so heap never compares Node objects directly
    heap = [(0, counter, start)]
    visited_set = set()

    while heap:
        d, _, current = heapq.heappop(heap)
        if current in visited_set:
            continue
        visited_set.add(current)
        current.is_frontier = False
        if current is not start and current is not end:
            current.visited = True

        if current is end:
            path = _reconstruct_path(came_from, end)
            yield ("done", path, dist[end])
            return

        for neighbor in grid.get_neighbors(current):
            new_dist = d + neighbor.weight
            if neighbor not in dist or new_dist < dist[neighbor]:
                dist[neighbor] = new_dist
                came_from[neighbor] = current
                counter += 1
                neighbor.is_frontier = True
                heapq.heappush(heap, (new_dist, counter, neighbor))

        yield "step"

    yield ("done", [], 0)


# --------------------------------------------------------------------- #
def _manhattan(a, b):
    return abs(a.row - b.row) + abs(a.col - b.col)


def astar(grid, start, end):
    """A* — Dijkstra guided by a Manhattan-distance heuristic to `end`."""
    g_score = {start: 0}
    came_from = {}
    counter = 0
    heap = [(_manhattan(start, end), counter, start)]
    open_set = {start}

    while heap:
        _, _, current = heapq.heappop(heap)
        if current not in open_set:
            continue
        open_set.discard(current)
        current.is_frontier = False
        if current is not start and current is not end:
            current.visited = True

        if current is end:
            path = _reconstruct_path(came_from, end)
            yield ("done", path, g_score[end])
            return

        for neighbor in grid.get_neighbors(current):
            tentative_g = g_score[current] + neighbor.weight
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                f_score = tentative_g + _manhattan(neighbor, end)
                counter += 1
                neighbor.is_frontier = True
                open_set.add(neighbor)
                heapq.heappush(heap, (f_score, counter, neighbor))

        yield "step"

    yield ("done", [], 0)


ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "Dijkstra": dijkstra,
    "A*": astar,
}
