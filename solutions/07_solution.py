"""
--- Day 7: Lava Flows ---

Part 1 has time complexity O(U * N) where N is the number of instructions,
and U is the number of unique locations. The instructions and memory dict created have space complexity O(U).

Part 2 has time complexity O(U * N^2) for the least square solve (provided U ≥ N),
 and the matrix eq has space complexity O(U * N).

https://adventofcode.com/2026
"""

from utils import timer, load_input
import numpy as np

DAY = 7

def add_to_dict(loc: str, instruction: tuple[list[tuple[str, float | int]], tuple[int, int]], instructions):
    """
    Append an instruction to a location's instruction list. The instruction is a tuple containing:
    a list of locations and weights, and a const offset, such that: loc_out = sum of loc_in * weight_in + offset.
    """
    if loc not in instructions:
        instructions[loc] = [instruction]
    else:
        instructions[loc].append(instruction)

def parse(data: str):
    """Parse instructions and known coordinates from the input."""
    instructions = {}
    memory = {}
    for line in data.splitlines():
        instruction_split = line.split(" ")
        if "at" in instruction_split:
            loc0, _, _, coords = instruction_split
            x0, y0 = coords.split(",")
            if loc0 not in memory.keys():
                memory[loc0] = int(x0), int(y0)
        elif "from" in instruction_split:
            loc0, _, coords, _, loc1 = instruction_split
            x0, y0 = coords.split(",")
            x0, y0 = int(x0), int(y0)
            add_to_dict(loc0, ([(loc1, 1)], (x0, y0)), instructions)
            add_to_dict(loc1, ([(loc0, 1)], (-x0, -y0)), instructions)
        elif "between" in instruction_split:
            loc0, _, _, loc1, _, loc2 = instruction_split
            add_to_dict(loc0, ([(loc1, 0.5), (loc2, 0.5)], (0, 0)), instructions)
            add_to_dict(loc1, ([(loc0, 2), (loc2, -1)], (0, 0)), instructions)
            add_to_dict(loc2, ([(loc0, 2), (loc1, -1)], (0, 0)), instructions)
    return instructions, memory

def find_loc(target:str, instructions, memory: dict[str, tuple]) -> tuple[int, int]:
    """Return a target location's coordinates, updating memory."""
    made_changes = True
    while target not in memory and made_changes:
        made_changes = False
        for loc, entries in instructions.items():
            if loc in memory:
                continue
            for variables, offset in entries:
                if all([v[0] in memory for v in variables]):
                    x0, y0 = offset
                    for v, w in variables:
                        x1, y1 = memory[v]
                        x0 += x1 * w
                        y0 += y1 * w
                    memory[loc] = int(x0), int(y0)
                    made_changes = True
                    break
    return memory[target]

@timer
def part1(data: str) -> str:
    """Return the shovel's coordinates as a comma-separated string."""
    instructions, memory = parse(data)
    x, y = find_loc("SHOVEL", instructions, memory)
    return f"{x},{y}"

def build_equations(data: str) -> list:
    """
    Convert input instructions into a list of independent equations,
    each composed of a list of variables and their weights, and constants."""
    equations = []
    for line in data.splitlines():
        instruction_split = line.split(" ")
        if "at" in instruction_split:
            loc0, _, _, coords = instruction_split
            x0, y0 = coords.split(",")
            equations.append(({loc0: 1}, (int(x0), int(y0))))
        elif "from" in instruction_split:
            loc0, _, coords, _, loc1 = instruction_split
            x0, y0 = coords.split(",")
            equations.append(({loc0: 1, loc1: -1}, (int(x0), int(y0))))
        elif "between" in instruction_split:
            loc0, _, _, loc1, _, loc2 = instruction_split
            equations.append(({loc0: 2, loc1: -1, loc2: -1}, (0, 0)))
    return equations

def solve(target: str, equations: list) -> tuple[int, int]:
    """Solve the least-squares system for a location's coordinates."""
    unique_loc = sorted({v for variables, _ in equations for v in variables})
    column = {v: i for i, v in enumerate(unique_loc)}

    # build matrix eq var_matrix * target = const_matrix
    var_matrix = np.zeros((len(equations), len(unique_loc)))
    const_matrix = np.zeros((len(equations), 2))

    for row, (variables, const) in enumerate(equations):
        for v, w in variables.items():
            var_matrix[row, column[v]] = w
            const_matrix[row] = const

    solution, _, _, _ = np.linalg.lstsq(var_matrix, const_matrix, rcond=None)
    x, y = solution[column[target]]
    return int(x), int(y)

@timer
def part2(data) -> str:
    """Build the equations and return location X's coordinates."""
    equations = build_equations(data)
    x, y = solve("X", equations)
    return f"{x},{y}"

def main():
    data = load_input(DAY)
    print(f"Part 1: {part1(data)}")
    print(f"Part 2: {part2(data)}")

if __name__ == "__main__":
    main()