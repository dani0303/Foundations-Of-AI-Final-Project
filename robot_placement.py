
import random
import time

GRID_SIZE = 4
NUM_ROBOTS = 4
ALL_CELLS = [(row, col) for row in range(GRID_SIZE) for col in range(GRID_SIZE)]


# ---------------------------------------------------------------
# The rule: do two robots face each other?
# ---------------------------------------------------------------
def conflict(a, b):
    row1, col1 = a
    row2, col2 = b
    same_row = row1 == row2
    same_column = col1 == col2
    same_diagonal = abs(row1 - row2) == abs(col1 - col2)
    return same_row or same_column or same_diagonal


# ---------------------------------------------------------------
# Algorithm 1: Baseline backtracking
# Place robots one at a time. If a robot has no safe cell, go back
# and change the previous robot.
# ---------------------------------------------------------------
def backtracking():
    states = 0

    def place_next(placed):
        nonlocal states
        if len(placed) == NUM_ROBOTS:          # all robots placed
            return placed

        for cell in ALL_CELLS:
            states += 1                         # one state explored
            if all(not conflict(cell, other) for other in placed):
                result = place_next(placed + [cell])
                if result is not None:
                    return result
        return None                             # dead end: backtrack

    return place_next([]), states


# ---------------------------------------------------------------
# Helpers to check and show the answer
# ---------------------------------------------------------------
def is_valid(robots):
    return all(not conflict(robots[i], robots[j])
               for i in range(NUM_ROBOTS) for j in range(i + 1, NUM_ROBOTS))


def print_grid(robots):
    for row in range(GRID_SIZE):
        line = ""
        for col in range(GRID_SIZE):
            if (row, col) in robots:
                line += f" R{robots.index((row, col)) + 1}"
            else:
                line += "  ."
        print(line)


# ---------------------------------------------------------------
# Compare the algorithms
# ---------------------------------------------------------------
def benchmark(algorithm, runs):
    """Run the algorithm many times and return the averages."""
    total_time = 0
    total_states = 0
    for _ in range(runs):
        start = time.perf_counter()
        solution, states = algorithm()
        total_time += time.perf_counter() - start
        total_states += states
    return solution, total_time / runs * 1000, total_states / runs


if __name__ == "__main__":
    solution, avg_ms, avg_states = benchmark(backtracking, runs=10)

    print(f"{'Algorithm':<26}{'Time (ms)':>10}{'States':>9}   Valid?")
    print(f"{'Backtracking (baseline)':<26}{avg_ms:>10.4f}{avg_states:>9.1f}   {is_valid(solution)}")
    print()
    print_grid(solution)
