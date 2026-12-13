"""
--- Day 11: Sprawling Warehouse ---

Had to rewrite Part 2 to save possible location IDs as a list of intervals,
since a set of individual IDs became too large and time-inefficient.

For Part 1, Time and Space Complexity are O(N) and O(1), respectively.
Here N is the number of instructions.

For Part 2, given a list of k intervals, the maximum Time Complexity is O(N * N log N)
due to a sort being required after the execution of the reverse operation, per interval up to N.
The Space Complexity is O(N) for the list of intervals.

https://adventofcode.com/2026
"""

from utils import timer, load_input
from math import inf
from typing import Optional, Tuple
import re

Instruction = Tuple[str, int, Optional[str], Optional[int]]

DAY = 11
PI_ID = 2026

PATTERN = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<cmp>[<>]) (?P<limit>-?\d+))?$"
)

def parse(data: str) -> list[Instruction]:
    """Return list of (op, num, cmp, limit)."""
    instructions = []
    for line in data.splitlines():
        m = PATTERN.match(line.strip())
        if m is None:
            raise ValueError(f"Unrecognised instruction: {line!r}")
        op, num = ("add", int(m["add"])) if m["add"] is not None else ("sub", int(m["sub"]))
        limit = int(m["limit"]) if m["limit"] is not None else None
        instructions.append((op, num, m["cmp"], limit))
    return instructions

def condition(value: int, limit: int, cmp: str) -> bool:
    """Return true if value meets limit comparison."""
    return value < limit if cmp == "<" else value > limit

@timer
def part1(acc: int, instructions: list[Instruction]) -> int:
    """Return the location ID of item by processing the list of instructions."""
    for op, num, cmp, limit in instructions:
        if cmp is not None and not condition(acc, limit, cmp):
            continue
        acc = acc + num if op == "add" else num - acc
    return acc

def intersect(intervals: list[tuple[int, int]], a: int, b: int) -> list[tuple[int, int]]:
    """Intersect a list of (lower, upper) intervals with [a, b]."""
    out = []
    for lower, upper in intervals:
        lower, upper = max(lower, a), min(upper, b)
        if lower <= upper:
            out.append((lower, upper))
    return out

def merge(intervals: list[tuple[int, int]]):
    """Sort and merge overlapping intervals."""
    out = []
    for lower, upper in sorted(intervals):
        if out and lower <= out[-1][1] + 1:
            if upper > out[-1][1]:
                out[-1] = (out[-1][0], upper)
        else:
            out.append((lower, upper))
    return out

def reverse(intervals: list[tuple[int, int]], num: int, op: str) -> list[tuple[int, int]]:
    """Displace intervals by the inverse operation."""
    if op == "add":
        return [(lower - num, upper - num) for lower, upper in intervals]
    return [(num - upper, num - lower) for lower, upper in intervals]  # range is mirrored!

@timer
def part2(target: int, instructions: list[Instruction]) -> int:
    """
    Return all location IDs that would result in the target number,
    when transformed by the instructions.
    """
    intervals = [(target, target)]
    for op, num, cmp, limit in reversed(instructions):
        prev = reverse(intervals, num, op)
        if cmp is None:
            intervals = merge(prev)
            continue

        if cmp == "<":
            ran = intersect(prev, -inf, limit - 1) # condition met
            skipped = intersect(intervals, limit, inf) # condition failed
        else:
            ran = intersect(prev, limit + 1, inf)
            skipped = intersect(intervals, -inf, limit)
        intervals = merge(ran + skipped)

    return sum(upper - lower + 1 for lower, upper in intervals)

def main():
    instructions = parse(load_input(DAY))

    print(f"Part 1: {part1(PI_ID, instructions)}")
    print(f"Part 2: {part2(PI_ID, instructions)}")

if __name__ == "__main__":
    main()