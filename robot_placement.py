
import random
import time

GRID_SIZE = 4
NUM_ROBOTS = 4
ALL_CELLS = [
    (row, col)
    for row in range(GRID_SIZE)
    for col in range(GRID_SIZE)
]


# ---------------------------------------------------------------
# Conflict detection
# ---------------------------------------------------------------
def conflict(a, b):
    row1, col1 = a
    row2, col2 = b

    same_row = row1 == row2
    same_column = col1 == col2
    same_diagonal = abs(row1 - row2) == abs(col1 - col2)

    return same_row or same_column or same_diagonal


# ---------------------------------------------------------------
# Algorithm 1: Backtracking Search
# ---------------------------------------------------------------
def backtracking():
    states = 0

    def place_next(placed):
        nonlocal states

        if len(placed) == NUM_ROBOTS:
            return placed

        for cell in ALL_CELLS:
            states += 1

            if all(not conflict(cell, other) for other in placed):
                result = place_next(placed + [cell])

                if result is not None:
                    return result

        return None

    return place_next([]), states


# ---------------------------------------------------------------
# Algorithm 2: Min-Conflicts
# Start with a random arrangement.
# Move conflicting robots to positions with fewer conflicts.
# ---------------------------------------------------------------
def min_conflicts(max_steps=1000, max_restarts=20):
    states = 0

    for restart in range(max_restarts):

        # Initially place one robot in each row
        robots = [
            (row, random.randrange(GRID_SIZE))
            for row in range(NUM_ROBOTS)
        ]

        for step in range(max_steps):

            # Find robots currently involved in conflicts
            conflicted = []

            for i in range(NUM_ROBOTS):
                for j in range(NUM_ROBOTS):
                    if i != j and conflict(robots[i], robots[j]):
                        conflicted.append(i)
                        break

            # No conflicts means we found a solution
            if not conflicted:
                return robots, states

            # Randomly select a conflicting robot
            robot_index = random.choice(conflicted)
            current_row = robots[robot_index][0]

            # Evaluate every possible column
            scores = []

            for col in range(GRID_SIZE):
                candidate = (current_row, col)

                conflicts = sum(
                    conflict(candidate, robots[j])
                    for j in range(NUM_ROBOTS)
                    if j != robot_index
                )

                states += 1
                scores.append((conflicts, col))

            # Find the column with the fewest conflicts
            min_conflicts_count = min(score[0] for score in scores)

            best_columns = [
                col for conflicts, col in scores
                if conflicts == min_conflicts_count
            ]

            # Randomly choose among equally good positions
            best_column = random.choice(best_columns)

            robots[robot_index] = (current_row, best_column)

    # No solution found within the allowed attempts
    return None, states


# ---------------------------------------------------------------
# Validate solution
# ---------------------------------------------------------------
def is_valid(robots):
    if robots is None or len(robots) != NUM_ROBOTS:
        return False

    return all(
        not conflict(robots[i], robots[j])
        for i in range(NUM_ROBOTS)
        for j in range(i + 1, NUM_ROBOTS)
    )


# ---------------------------------------------------------------
# Display robot positions
# ---------------------------------------------------------------
def print_grid(robots):
    if robots is None:
        print("No valid arrangement found.")
        return

    for row in range(GRID_SIZE):
        line = ""

        for col in range(GRID_SIZE):
            if (row, col) in robots:
                robot_number = robots.index((row, col)) + 1
                line += f" R{robot_number}"
            else:
                line += "  ."

        print(line)


# ---------------------------------------------------------------
# Benchmark both algorithms
# ---------------------------------------------------------------
def benchmark(algorithm, runs):
    total_time = 0
    total_states = 0
    successful_runs = 0
    best_solution = None

    for _ in range(runs):

        start = time.perf_counter()
        solution, states = algorithm()
        elapsed = time.perf_counter() - start

        total_time += elapsed
        total_states += states

        if is_valid(solution):
            successful_runs += 1

            if best_solution is None:
                best_solution = solution

    avg_time = (total_time / runs) * 1000
    avg_states = total_states / runs
    success_rate = (successful_runs / runs) * 100

    return best_solution, avg_time, avg_states, success_rate


# ---------------------------------------------------------------
# Main program
# ---------------------------------------------------------------
if __name__ == "__main__":

    RUNS = 10

    algorithms = [
        ("Backtracking", backtracking),
        ("Min-Conflicts", min_conflicts)
    ]

    results = []

    print("\nWAREHOUSE ROBOT POSITIONING")
    print("=" * 75)

    for name, algorithm in algorithms:

        solution, avg_ms, avg_states, success_rate = benchmark(
            algorithm, RUNS
        )

        results.append(
            (name, solution, avg_ms, avg_states, success_rate)
        )

    # Display comparison
    print(f"\n{'Algorithm':<20}{'Time (ms)':>12}"
          f"{'States':>12}{'Success':>12}")

    print("-" * 56)

    for name, solution, avg_ms, avg_states, success_rate in results:

        print(
            f"{name:<20}"
            f"{avg_ms:>12.4f}"
            f"{avg_states:>12.1f}"
            f"{success_rate:>11.1f}%"
        )

    # Display solutions
    for name, solution, avg_ms, avg_states, success_rate in results:

        print(f"\n{name} Robot Arrangement")
        print("-" * 35)

        if solution:
            print_grid(solution)

            print("\nRobot Coordinates:")

            for i, position in enumerate(solution):
                print(f"Robot {i + 1}: {position}")

            print("\nValid Arrangement:", is_valid(solution))

        else:
            print("No valid solution found.")
