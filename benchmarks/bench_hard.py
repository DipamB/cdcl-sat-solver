import csv
import time

from solver.cdcl import CDCL
from benchmarks.bench import make_cdcl, make_no_restarts, make_no_deletion


def pigeonhole(holes):
    p = lambda i, j: i * holes + j + 1
    cl = [[p(i, j) for j in range(holes)] for i in range(holes + 1)]
    for j in range(holes):
        for a in range(holes + 1):
            for b in range(a + 1, holes + 1):
                cl.append([-p(a, j), -p(b, j)])
    return (holes + 1) * holes, cl


def make_lowlimits(n, cl):
    """Restarts and deletion kicking in early, so they actually run."""
    s = CDCL(n, cl)
    s.RESTART_UNIT = 30
    s.max_learnts = 100
    return s


VARIANTS = {
    "cdcl": make_cdcl,
    "cdcl_no_restarts": make_no_restarts,
    "cdcl_no_deletion": make_no_deletion,
    "cdcl_early_limits": make_lowlimits,
}

if __name__ == "__main__":
    rows = []
    for holes in (5, 6, 7):
        n, cl = pigeonhole(holes)
        for name, make in VARIANTS.items():
            s = make(n, cl)
            t = time.perf_counter()
            sat = s.solve()
            elapsed = time.perf_counter() - t
            assert not sat
            row = {"instance": f"php{holes}", "solver": name,
                   "time_s": round(elapsed, 3),
                   "conflicts": s.stats["conflicts"],
                   "restarts": s.stats["restarts"],
                   "deleted": s.stats["deleted"]}
            rows.append(row)
            print(row)
    with open("benchmarks/results_hard.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("saved benchmarks/results_hard.csv")