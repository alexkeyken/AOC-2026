import time
from functools import wraps
from pathlib import Path

def timer(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        print(f"Time {fn.__name__}: {time.perf_counter() - start:.4f} s")
        return result
    return wrapper

def load_input(day: int) -> str:
    return Path(f"../inputs/{day:02d}_input.txt").read_text().strip()