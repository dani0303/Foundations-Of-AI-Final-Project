import random
import statistics
import time
from itertools import product

N_ROBOTS = 4  # grid is N x N




def in_conflict(a, b):
    (r1, c1), (r2, c2) = a, b
    return r1 == r2 or c1 == c2 or abs(r1 - r2) == abs(c1 - c2)


def count_conflicts(cell, others):
    return sum(in_conflict(cell, o) for o in others)


def all_cells(n):
    return list(product(range(n), range(n)))



def backtracking(n):
    cells = all_cells(n)
    stats = {"states": 0}
    assignment = []

    def solve():
        if len(assignment) == n:
            return True
        for cell in cells:
            stats["states"] += 1
            if all(not in_conflict(cell, other) for other in assignment):
                assignment.append(cell)
                if solve():
                    return True
                assignment.pop()
        return False

    ok = solve()
    return (list(assignment) if ok else None), stats["states"]



def smart_backtracking(n):
    stats = {"states": 0}
    domains = {i: set(all_cells(n)) for i in range(n)}
    assignment = {}

    def solve(domains):
        if len(assignment) == n:
            return True
        # MRV: unassigned robot with fewest legal cells
        var = min((v for v in domains if v not in assignment),
                  key=lambda v: len(domains[v]))
        for cell in sorted(domains[var]):
            stats["states"] += 1
            # forward check
            new_domains = {}
            dead_end = False
            for v, dom in domains.items():
                if v == var or v in assignment:
                    new_domains[v] = dom
                    continue
                pruned = {c for c in dom if not in_conflict(c, cell)}
                if not pruned:
                    dead_end = True
                    break
                new_domains[v] = pruned
            if dead_end:
                continue
            assignment[var] = cell
            if solve(new_domains):
                return True
            del assignment[var]
        return False

    ok = solve(domains)
    return ([assignment[i] for i in range(n)] if ok else None), stats["states"]



def min_conflicts(n, max_steps=1000, max_restarts=100, seed=None):
    rng = random.Random(seed)
    cells = all_cells(n)
    states = 0

    for _ in range(max_restarts):
        pos = [rng.choice(cells) for _ in range(n)]
        states += 1
        for _ in range(max_steps):
            conflicted = [i for i in range(n)
                          if count_conflicts(pos[i], pos[:i] + pos[i + 1:]) > 0]
            if not conflicted:
                return pos, states
            i = rng.choice(conflicted)
            others = pos[:i] + pos[i + 1:]
            scores = {c: count_conflicts(c, others) for c in cells}
            best = min(scores.values())
            pos[i] = rng.choice([c for c, s in scores.items() if s == best])
            states += 1
    return None, states



def is_valid(solution, n):
    if solution is None or len(solution) != n:
        return False
    return all(not in_conflict(a, b)
               for i, a in enumerate(solution) for b in solution[i + 1:])


def show_grid(solution, n):
    labels = {cell: f"R{i + 1}" for i, cell in enumerate(solution)}
    for r in range(n):
        print("   " + " ".join(f"{labels.get((r, c), '.'):>3}" for c in range(n)))


def run(name, fn, n, repeats=1):
    times, states_list, last = [], [], None
    for _ in range(repeats):
        t0 = time.perf_counter()
        sol, states = fn(n)
        times.append((time.perf_counter() - t0) * 1000)
        states_list.append(states)
        last = sol
    return name, last, statistics.mean(times), statistics.mean(states_list)


def main(n=N_ROBOTS, repeats=200):
    random.seed(42)
    algos = [
        ("Backtracking (baseline)", backtracking),
        ("Smart Backtracking", smart_backtracking),
        ("Min-Conflicts", lambda k: min_conflicts(k)),
    ]
    results = []
    print(f"\nPlacing {n} robots on a {n}x{n} grid\n" + "=" * 60)
    for name, fn in algos:
        r = repeats if "Min-Conflicts" in name else 20
        results.append(run(name, fn, n, repeats=r))

    base_time = results[0][2]
    for name, sol, t, s in results:
        print(f"\n{name}")
        print(f"  valid: {is_valid(sol, n)}   positions (row, col): {sol}")
        show_grid(sol, n)
        print(f"  avg time: {t:.4f} ms   avg states explored: {s:.1f}")

    print("\n" + "=" * 60)
    print(f"{'Algorithm':<26}{'Time (ms)':>12}{'States':>10}{'vs baseline':>14}")
    for name, _, t, s in results:
        print(f"{name:<26}{t:>12.4f}{s:>10.1f}{base_time / t:>13.1f}x")


if __name__ == "__main__":
    main()
