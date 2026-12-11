import csv
import random
import time

from solver.cdcl import CDCL
from solver.dpll import DPLL
from solver.verify import check_model


def random_ksat(n, m, k, rng):
    out = []
    for _ in range(m):
        vs = rng.sample(range(1, n + 1), k)
        out.append([v if rng.random() < 0.5 else -v for v in vs])
    return out


def make_cdcl(n, cl):
    return CDCL(n, cl)


def make_no_restarts(n, cl):
    s = CDCL(n, cl)
    s.RESTART_UNIT = 10**9
    return s


def make_no_deletion(n, cl):
    s = CDCL(n, cl)
    s.max_learnts = 10**9
    return s


SOLVERS = {
    "dpll": DPLL,
    "cdcl": make_cdcl,
    "cdcl_no_restarts": make_no_restarts,
    "cdcl_no_deletion": make_no_deletion,
}


def bench(sizes, instances, solvers, seed=1):
    rows = []
    for n in sizes:
        rng = random.Random(seed + n)
        formulas = [random_ksat(n, int(4.26 * n), 3, rng) for _ in range(instances)]
        for name in solvers:
            total, sat_count = 0.0, 0
            for cl in formulas:
                s = SOLVERS[name](n, cl)
                t = time.perf_counter()
                sat = s.solve()
                total += time.perf_counter() - t
                sat_count += sat
                if sat:
                    assert check_model(cl, s.model())
            rows.append({"solver": name, "n": n, "instances": instances,
                         "sat": sat_count, "avg_time_s": round(total / instances, 4)})
            print(rows[-1])
    return rows


def save_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    # DPLL is slow: keep sizes small so everything finishes
    rows = bench([20, 30, 40], 10, list(SOLVERS))
    rows += bench([60, 80], 10, ["cdcl", "cdcl_no_restarts", "cdcl_no_deletion"])
    save_csv(rows, "benchmarks/results.csv")
    print("saved benchmarks/results.csv")