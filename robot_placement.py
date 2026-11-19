"""
Warehouse Robot Placement (simple version)

Place 4 robots on a 4x4 grid so that no two robots share a row,
a column, or a diagonal. Compares three algorithms by time and by
the number of states explored.
"""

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
# Algorithm 2: Smart backtracking (forward checking)
# Same idea, but after each placement we remove unsafe cells from
# the options of the robots still to be placed. If any of them has
# no options left, we skip this cell right away.
# ---------------------------------------------------------------
def smart_backtracking():
    states = 0

    def place_next(placed, options):
        # options[0] = safe cells for the robot we are placing now,
        # options[1:] = safe cells for the robots still waiting.
        nonlocal states
        if len(placed) == NUM_ROBOTS:
            return placed

        for cell in options[0]:
            states += 1

            # Look ahead: which cells stay safe for the waiting robots?
            new_options = []
            for waiting in options[1:]:
                still_safe = [c for c in waiting if not conflict(c, cell)]
                new_options.append(still_safe)

            # If some waiting robot has nowhere to go, skip this cell.
            if any(len(safe) == 0 for safe in new_options):
                continue

            result = place_next(placed + [cell], new_options)
            if result is not None:
                return result
        return None

    start_options = [ALL_CELLS] * NUM_ROBOTS
    return place_next([], start_options), states


# ---------------------------------------------------------------
# Algorithm 3: Min-conflicts
# Start with all robots in random places. Repeatedly pick a robot
# that has a conflict and move it to the cell with the fewest
# conflicts.
# ---------------------------------------------------------------
def count_conflicts(robot, cell, robots):
    """How many OTHER robots would conflict with `robot` standing on `cell`?"""
    return sum(conflict(cell, other)
               for i, other in enumerate(robots) if i != robot)


def min_conflicts(max_steps=100):
    states = 0

    while True:   # if we get stuck, restart with a new random layout
        robots = [random.choice(ALL_CELLS) for _ in range(NUM_ROBOTS)]
        states += 1

        for _ in range(max_steps):
            # Which robots currently have a conflict?
            in_trouble = [i for i in range(NUM_ROBOTS)
                          if count_conflicts(i, robots[i], robots) > 0]

            if not in_trouble:                  # no conflicts: solved
                return robots, states

            # Pick one at random and move it to its best cell
            robot = random.choice(in_trouble)
            scores = {cell: count_conflicts(robot, cell, robots)
                      for cell in ALL_CELLS}
            fewest = min(scores.values())
            best_cells = [c for c in ALL_CELLS if scores[c] == fewest]
            robots[robot] = random.choice(best_cells)
            states += 1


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
    algorithms = [
        ("Backtracking (baseline)", backtracking),
        ("Smart Backtracking", smart_backtracking),
        ("Min-Conflicts", min_conflicts),
    ]

    print(f"{'Algorithm':<26}{'Time (ms)':>10}{'States':>9}   Valid?")
    for name, algorithm in algorithms:
        solution, avg_ms, avg_states = benchmark(algorithm, runs=200)
        print(f"{name:<26}{avg_ms:>10.4f}{avg_states:>9.1f}   {is_valid(solution)}")

        print_grid(solution)
        print()
