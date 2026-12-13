"""
--- Day 10: Icy Expanse ---

Solution relies on the maze being bounded by "#" and each robot being in a separate section of the maze.

The Time and Space Complexity, per maze, for mazes of N cells, are both O(N) for Part 1.

For Part 2, the worst case Time Complexity is O(4 * N^r * r log r * log(heap size)),
where 4 is the number of possible moves per location, N^r is the number of distinguishable states
given r robots and r log r is for sorting the states.

The Space Complexity of Part 2 is the list of stored states O(r * N^r).

https://adventofcode.com/2026
"""

from utils import timer, load_input
from collections import deque
from heapq import heappush, heappop

DAY = 10

START, END = "@", "S"
DIRECTIONS = {"U": (-1, 0), "R": (0, 1), "D": (1, 0), "L": (0, -1)}
WALKABLE = {".", START, END}

def find_targets(target: str, maze: list[list[str]]) -> list[tuple[int, int]]:
    """Return a list of position coords for occurrences of the target within the maze."""
    targets = []
    for x in range(len(maze)):
        for y in range(len(maze[x])):
            if maze[x][y] == target:
                targets.append((x, y))
    return targets

def check_neighbours(pos: tuple[int, int], maze: list[list[str]]) -> tuple[str, tuple[int, int]]:
    """Return the direction and coords of the next allowed move by the robot."""
    x0, y0 = pos
    for move, (dx, dy) in DIRECTIONS.items():
        x1, y1 = x0 + dx, y0 + dy
        if maze[x1][y1] in WALKABLE:
            yield move, (x1, y1)

def distances_to_ends(ends: list[tuple[int, int]], maze: list[list[str]]) -> dict[tuple[int, int], int]:
    """Return a dict containing the distance from each maze cell to the maze goal."""
    dist = {end: 0 for end in ends}
    queue = deque(ends)
    while queue:
        pos = queue.popleft()
        for _, new_pos in check_neighbours(pos, maze):
            if new_pos not in dist:
                dist[new_pos] = dist[pos] + 1
                queue.append(new_pos)
    return dist

@timer
def part1(mazes: list[str]) -> int:
    """Return the sum of commands lengths solving the maze for each robot."""
    sol = 1
    for maze in mazes:
        maze = [list(line) for line in maze.splitlines()]
        ends = find_targets(END, maze)
        dist = distances_to_ends(ends, maze)
        robots = find_targets(START, maze)
        sol *= sum(dist[robot] for robot in robots)
    return sol

def step_broadcast(positions: tuple[tuple[int, int], ...], move: str, maze: list[list[str]]) -> tuple[tuple[int, int], ...]:
    """Take a synchronized step for all robots in the maze. Robots that are stuck do not move."""
    dx, dy = DIRECTIONS[move]
    occupied = set(positions)

    for x0, y0 in positions:
        x1, y1 = x0 + dx, y0 + dy
        if maze[x1][y1] in WALKABLE and (x1, y1) not in occupied: # can move
            occupied.remove((x0, y0))
            occupied.add((x1, y1))
    return tuple(sorted(occupied))

def solve_maze_broadcast(starts: list[tuple[int, int]], ends: list[tuple[int, int]], maze: list[list[str]]) -> str | None:
    """Simultaneously solve the maze for all robots within, prioritizing the robot that is furthest."""
    starts, ends = tuple(sorted(starts)), tuple(sorted(ends))
    dist = distances_to_ends(ends, maze)
    if any(pos not in dist for pos in starts):
        return None

    def furthest(position: tuple[tuple[int, int]]) -> int:
        """Return the distance from the goal of the furthest robot."""
        return max(dist[pos] for pos in position)

    heap = [(furthest(starts), 0, starts, "")]
    best = {starts: 0}

    while heap:
        _, neg_cost, positions, command = heappop(heap)
        cost = -neg_cost
        if positions == ends:
            return command
        for move in DIRECTIONS:
            new_positions = step_broadcast(positions, move, maze)
            if cost + 1 < best.get(new_positions, float("inf")):
                best[new_positions] = cost + 1
                heappush(heap, (cost + 1 + furthest(new_positions), -(cost + 1),
                                    new_positions, command + move))
    return None

@timer
def part2(mazes: list[str]) -> int:
    """Solve each maze for all robots within simultaneously, then return the length of the command."""
    sol = 1
    for maze in mazes:
        maze = [list(line) for line in maze.splitlines()]
        robots, safes = find_targets(START, maze), find_targets(END, maze)
        path = solve_maze_broadcast(robots, safes, maze)
        if path is None:
            raise ValueError("Maze has no solution")
        sol *= len(path)
    return sol

def main():
    mazes = load_input(DAY).split("\n\n")

    print(f"Part 1: {part1(mazes)}")
    print(f"Part 2: {part2(mazes)}")

if __name__ == "__main__":
    main()