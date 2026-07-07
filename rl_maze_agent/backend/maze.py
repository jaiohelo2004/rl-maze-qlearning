"""
Procedural maze generation using recursive backtracking (a randomized
depth-first search). This produces a "perfect maze" — exactly one path
between any two cells, no loops, no isolated sections.

The maze is represented as a grid of cells, where each cell tracks which
of its 4 walls (N, S, E, W) are OPEN (i.e. you can pass through them).
Initially all walls are closed; the algorithm "carves" passages by
opening walls between adjacent cells as it visits them.
"""
import random

# Direction vectors and their opposites, used when carving passages
# between cells during generation.
DIRECTIONS = {
    "N": (0, -1),
    "S": (0, 1),
    "E": (1, 0),
    "W": (-1, 0),
}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}


class Maze:
    def __init__(self, width: int, height: int, seed: int = None):
        self.width = width
        self.height = height
        if seed is not None:
            random.seed(seed)

        # grid[(x, y)] = {"N": bool, "S": bool, "E": bool, "W": bool}
        # True means that wall is OPEN (passable).
        self.grid = {
            (x, y): {"N": False, "S": False, "E": False, "W": False}
            for x in range(width)
            for y in range(height)
        }

        self._generate()

    def _in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def _generate(self):
        """
        Recursive backtracking: start at a random cell, repeatedly move
        to a random unvisited neighbor (carving a passage as we go), and
        backtrack via a stack when we hit a dead end.
        """
        visited = set()
        start = (0, 0)
        stack = [start]
        visited.add(start)

        while stack:
            x, y = stack[-1]

            # Find unvisited neighbors
            unvisited_neighbors = []
            for direction, (dx, dy) in DIRECTIONS.items():
                nx, ny = x + dx, y + dy
                if self._in_bounds(nx, ny) and (nx, ny) not in visited:
                    unvisited_neighbors.append((direction, nx, ny))

            if unvisited_neighbors:
                direction, nx, ny = random.choice(unvisited_neighbors)
                # Carve the passage: open the wall on both sides
                self.grid[(x, y)][direction] = True
                self.grid[(nx, ny)][OPPOSITE[direction]] = True
                visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                # Dead end — backtrack
                stack.pop()

    def can_move(self, x: int, y: int, direction: str) -> bool:
        """Check whether moving from (x, y) in `direction` is legal."""
        if not self._in_bounds(x, y):
            return False
        return self.grid[(x, y)][direction]

    def to_ascii(self, agent_pos=None, goal_pos=None) -> str:
        """
        Render the maze as text, for quick console debugging.
        Each cell is drawn as a 2x1 block; walls are drawn as | and _.
        """
        lines = []
        # Top border
        lines.append(" " + "_" * (self.width * 2 - 1))

        for y in range(self.height):
            row = "|"
            for x in range(self.width):
                cell = self.grid[(x, y)]

                # South wall: draw underscore unless open, or last row
                if y == self.height - 1:
                    south_char = "_"
                else:
                    south_char = " " if cell["S"] else "_"

                if (x, y) == agent_pos:
                    south_char = "A" if south_char == " " else south_char
                elif (x, y) == goal_pos:
                    south_char = "G" if south_char == " " else south_char

                row += south_char

                # East wall
                if cell["E"]:
                    row += " "
                else:
                    row += "|"
            lines.append(row)

        return "\n".join(lines)


if __name__ == "__main__":
    maze = Maze(8, 8, seed=42)
    print(maze.to_ascii(agent_pos=(0, 0), goal_pos=(7, 7)))
