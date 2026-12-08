"""
--- Day 7: Lava Flows ---

Time complexity is O(N * log log P), where N is the length of the password and P its starting position.
This is because the exponent of starting position P is halved approx log P times during the backwards search,
until a solution is found.

Space complexity is O(N).

https://adventofcode.com/2026
"""

from utils import timer, load_input
from math import isqrt

DAY = 8

@timer
def find_pwd(seed: str, pwd_start: int, pwd_len: int) -> str:
    """
    Find PWD without expanding the seed, by tracing each PWD letter's origin position,
    using the fact that steps 1 to N add N * (N - 1) / 2 letters.
    """
    pwd = ""
    for str_pos in range(pwd_start, pwd_start + pwd_len):
        pos = str_pos
        while pos > len(seed):
            # to find n number of steps to reach the current pos,
            # solve: n(n+1)/2 ≤ pos - len(seed)
            steps = (isqrt(8 * (pos - len(seed)) - 7) + 1) // 2

            # transform global pos into local pos_substr,
            # then work out the previous letter pos
            prev_len = len(seed) + steps * (steps - 1) // 2
            pos_substr = pos - prev_len
            pos = 2 * steps - pos_substr
        pwd += seed[pos - 1]
    return pwd

def main():
    data = load_input(DAY).splitlines()

    seed = data[0].split(" ")[-1]
    pwd_start = int(data[1].split(" ")[-1])
    pwd_len = int(data[2].split(" ")[-1])

    print(f"Part 1: {find_pwd(seed, pwd_start, pwd_len)}")
    print(f"Part 2: {find_pwd(seed, pwd_start + 10**14, pwd_len)}")

if __name__ == "__main__":
    main()