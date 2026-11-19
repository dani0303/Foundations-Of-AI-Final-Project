# Warehouse Robot Placement

A Python program that finds safe positions for four warehouse robots on a square grid so that no two robots face each other, and compares three search algorithms on **execution time** and **number of states explored**.

## The Problem

Four robots (Robot1–Robot4) must be placed on a 4×4 factory grid. Two robots are in danger of colliding if they are:

- in the **same row** (front/back),
- in the **same column** (side to side), or
- on the **same diagonal**.

This is a constraint satisfaction problem (CSP), equivalent to the classic N-Queens puzzle.

| CSP element | In this program |
|---|---|
| **Variables** | Robot1, Robot2, Robot3, Robot4 |
| **Domain** | Every cell `(row, col)` on the grid (16 cells for a 4×4 grid) |
| **Constraint** | For every pair of robots: `r1 != r2`, `c1 != c2`, and `abs(r1 - r2) != abs(c1 - c2)` |

## Requirements and Usage

- Python 3.8 or newer. No external packages are needed.

```bash
python3 robot_placement.py
```

To change the number of robots (and grid size), edit `N_ROBOTS` at the top of the file or call `main(n=6)`. Note that the baseline slows down quickly as `n` grows, because it searches the full-grid domain.

## How the Code Works

### 1. Constraint helpers

- `in_conflict(a, b)` returns `True` if robots at cells `a` and `b` share a row, column, or diagonal.
- `count_conflicts(cell, others)` counts how many robots in `others` conflict with a robot placed at `cell`.
- `all_cells(n)` builds the list of every `(row, col)` cell, which is each robot's domain.

### 2. Baseline: `backtracking(n)`

Robots are placed one at a time in a fixed order (Robot1, then Robot2, and so on).

1. For the current robot, try each cell on the grid in order.
2. If the cell does not conflict with any robot already placed, keep it and move on to the next robot.
3. If no cell works, **backtrack**: undo the previous robot's placement and try its next cell.

It only finds out a choice was bad when a later robot has no legal cell, so it wastes effort on dead ends. This is the reference point for the other algorithms.

**States counted:** every time a cell is tried for a robot.

### 3. Smart Backtracking: `smart_backtracking(n)`

Same backtracking structure, with two improvements:

- **Forward checking (looking one step ahead).** After placing a robot, the program removes every conflicting cell from the domains of all unplaced robots. If any robot is left with **no** legal cells, that placement is a dead end and is rejected immediately, before going deeper.
- **MRV ordering (Minimum Remaining Values).** The next robot to place is the one with the fewest legal cells left, so failures are discovered as early as possible.

**States counted:** every time a cell is tried for a robot.

### 4. Min-Conflicts: `min_conflicts(n, max_steps=1000, max_restarts=100, seed=None)`

A local search that works with complete (possibly invalid) arrangements instead of building one robot at a time.

1. Place all robots on random cells.
2. If no robot is in conflict, the arrangement is valid and the search stops.
3. Otherwise pick a random **conflicted** robot and move it to the cell where it has the **fewest conflicts** (ties are broken randomly).
4. Repeat. If `max_steps` is reached without a solution, restart from a new random arrangement (up to `max_restarts` times).

Because it is randomized, results differ between runs, so the benchmark averages many runs.

**States counted:** each full arrangement examined (the starting arrangement plus one after each move).

### 5. Validation, display, and benchmarking

- `is_valid(solution, n)` independently checks that a returned solution satisfies every pairwise constraint.
- `show_grid(solution, n)` prints the grid with robots as `R1`–`R4` and empty cells as `.`.
- `run(name, fn, n, repeats)` runs an algorithm several times and returns the average time (in milliseconds, using `time.perf_counter()`) and the average number of states explored.
- `main()` runs all three algorithms, prints each solution grid, and prints a comparison table. The deterministic algorithms are run 20 times for stable timing; min-conflicts is run 200 times because its results vary.

## Metrics

| Metric | Meaning |
|---|---|
| **Execution time** | Average wall-clock time to find a valid arrangement |
| **States explored** | Average number of states examined before a solution was found (defined per algorithm above) |
| **Speed vs baseline** | Baseline time divided by the algorithm's time (above 1.0x means faster than baseline) |

## Example Output

Results from one run on a 4×4 grid with 4 robots (exact timings vary by machine):

```
Algorithm                    Time (ms)    States   vs baseline
Backtracking (baseline)         0.1428     274.0          1.0x
Smart Backtracking              0.0456      19.0          3.1x
Min-Conflicts                   0.2431      16.8          0.6x
```

One valid arrangement (rows top to bottom, columns left to right):

```
  .  R1   .   .
  .   .   .  R2
 R3   .   .   .
  .   .  R4   .
```

## Interpreting the Results

- **Smart Backtracking** explores far fewer states than the baseline (about 14× fewer here) and is also faster, because forward checking and MRV prune dead ends early.
- **Min-Conflicts** explores the fewest states, but each step scores every cell for the moved robot, so each state costs more. On a tiny 4×4 grid its overhead makes it slower than the baseline.
- On much larger grids, backtracking approaches blow up combinatorially, while min-conflicts typically stays fast. Try larger values of `n` to see how the trade-off changes.

## Extending the Program

- Add another solver as a function `solver(n) -> (solution, states)` and append it to the `algos` list in `main()`.
- Add metrics such as backtrack counts by incrementing another counter inside the solver.
- Change `in_conflict` to model other collision rules (for example, extra restricted zones in the warehouse).

## Files

| File | Description |
|---|---|
| `robot_placement.py` | The solvers and benchmark harness |
| `README.md` | This document |
