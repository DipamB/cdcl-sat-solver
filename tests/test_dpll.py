import random
from solver.dpll import DPLL
from solver.verify import check_model, brute_force


def random_ksat(n, m, k=3, rng=random):
    clauses = []
    for _ in range(m):
        vs = rng.sample(range(1, n + 1), k)
        clauses.append([v if rng.random() < 0.5 else -v for v in vs])
    return clauses


def test_trivial():
    assert DPLL(1, [[1]]).solve()
    assert not DPLL(1, [[1], [-1]]).solve()
    assert not DPLL(2, [[1, 2], []]).solve()


def test_random_vs_bruteforce():
    rng = random.Random(42)
    for _ in range(300):
        n = rng.randint(3, 10)
        m = rng.randint(1, 5 * n)   # spans SAT and UNSAT around the 4.26 ratio
        cl = random_ksat(n, m, 3, rng)
        s = DPLL(n, cl)
        sat = s.solve()
        assert sat == brute_force(n, cl)
        if sat:
            assert check_model(cl, s.model())