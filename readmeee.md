# PathFinder – Algorithm Visualizer (Python Edition)

An interactive desktop application that visually demonstrates how classic
pathfinding algorithms — **BFS**, **DFS**, **Dijkstra's**, and **A\*** — explore
a grid to find the shortest path. Draw your own walls, generate random or
recursive-division mazes, and watch each algorithm search step by step.

> This is a Python/Pygame reimplementation of the original React +
> TypeScript web version, rebuilt for a desktop audience while keeping the
> same core feature set: grid maze creation, obstacle placement, and
> animated step-by-step visualization.

## Features

- **4 algorithms**: Breadth-First Search, Depth-First Search, Dijkstra's
  (supports weighted terrain), and A* (Manhattan-distance heuristic).
- **Interactive grid**: click-and-drag to draw/erase walls, place Start and
  End nodes, in real time.
- **Maze generation**: instant random-obstacle mazes, or a proper
  recursive-division maze generator.
- **Animated visualization**: each algorithm is implemented as a Python
  generator, stepped once per frame, so you see the frontier expand and the
  final path highlight — with adjustable speed.
- **Performance**: 4-directional neighbor lists are precomputed once per
  grid, and drawing only touches `pygame.draw.rect` calls per cell, so even
  large grids (1000+ cells) animate smoothly at 60 FPS.

## Project structure

```
pathfinder/
├── main.py          # App entry point: window, UI panel, input handling, game loop
├── grid.py           # Grid class: node storage, neighbor wiring, maze generation
├── node.py           # Node (cell) class: state + drawing
├── algorithms.py     # BFS, DFS, Dijkstra, A* as animated generators
├── requirements.txt
└── README.md
```

## Setup

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Controls

| Action                          | Input                        |
|----------------------------------|-------------------------------|
| Draw walls                      | Left click + drag             |
| Erase walls                     | Right click + drag            |
| Move Start                      | `Shift` + Left click           |
| Move End                        | `Ctrl` + Left click            |
| Select BFS / DFS / Dijkstra / A* | `1` `2` `3` `4`                |
| Run selected algorithm          | `Space` (or the Run button)    |
| Random obstacle maze            | `M`                            |
| Recursive-division maze         | `N`                            |
| Clear whole board                | `C`                            |
| Clear search only (keep walls)  | `R`                            |
| Speed up / slow down animation  | `+` / `-`                      |

## How the algorithms are implemented

Each algorithm in `algorithms.py` is written as a **generator function**
that `yield`s once per node processed. `main.py` calls `next()` on the
active generator a configurable number of times per frame — this is what
drives the animation without freezing the UI or needing threads.

- **BFS** — plain queue (`collections.deque`), guarantees the shortest path
  by number of steps on an unweighted grid.
- **DFS** — plain stack, explores deep paths first; intentionally **not**
  guaranteed to find the shortest path (this mirrors real DFS behavior and
  is educational to compare against BFS).
- **Dijkstra** — `heapq` priority queue keyed on accumulated cost;
  respects `node.weight`, so mazes generated with "weighted terrain" show
  Dijkstra correctly preferring cheaper cells.
- **A\*** — same priority-queue approach as Dijkstra, but the priority is
  `cost_so_far + manhattan_distance(node, end)`, so it explores toward the
  goal far more efficiently.

## Extending it

- Add diagonal movement by adding the 4 diagonal offsets in
  `Grid._wire_neighbors`.
- Add new algorithms by writing another generator with the same
  `yield "step"` / `yield ("done", path, cost)` contract and registering it
  in `algorithms.ALGORITHMS`.
- Swap Pygame for a web frontend later by keeping `grid.py` and
  `algorithms.py` as-is (they're UI-agnostic) and writing a new renderer.
