import random
from solver.cdcl import CDCL, luby
from solver.dpll import DPLL
from solver.verify import check_model
from tests.test_dpll import random_ksat
def test_luby_sequence():
    assert [luby(i) for i in range(1, 16)] == [1, 1, 2, 1, 1, 2, 4, 1, 1, 2, 1, 1, 2, 4, 8]


def test_hard_random_near_threshold():
    rng = random.Random(2024)
    for _ in range(15):
        n = 100
        cl = random_ksat(n, int(n * 4.26), 3, rng)
        s = CDCL(n, cl)
        if s.solve():
            assert check_model(cl, s.model())


def test_restarts_happen_and_stay_correct():
    n, cl = pigeonhole(7)
    s = CDCL(n, cl)
    s.RESTART_UNIT = 5                           # force frequent restarts
    assert not s.solve()
    assert s.stats["restarts"] > 0

def test_bigger_random_models_valid():
    rng = random.Random(11)
    for _ in range(40):
        n = rng.randint(40, 80)
        cl = random_ksat(n, int(n * 3.8), 3, rng)
        s = CDCL(n, cl)
        if s.solve():
            assert check_model(cl, s.model())


def test_many_small_vs_dpll():
    rng = random.Random(99)
    for _ in range(1000):
        n = rng.randint(3, 15)
        cl = random_ksat(n, rng.randint(1, 6 * n), 3, rng)
        assert CDCL(n, cl).solve() == DPLL(n, cl).solve()

def pigeonhole(holes):
    """holes+1 pigeons into `holes` holes: always UNSAT and needs real learning."""
    p = lambda i, j: i * holes + j + 1
    cl = [[p(i, j) for j in range(holes)] for i in range(holes + 1)]
    for j in range(holes):
        for a in range(holes + 1):
            for b in range(a + 1, holes + 1):
                cl.append([-p(a, j), -p(b, j)])
    return (holes + 1) * holes, cl


def test_trivial():
    assert CDCL(1, [[1]]).solve()
    assert not CDCL(1, [[1], [-1]]).solve()
    assert not CDCL(2, [[1, 2], []]).solve()


def test_random_vs_dpll():
    rng = random.Random(7)
    for _ in range(300):
        n = rng.randint(5, 30)
        m = int(n * rng.uniform(3.0, 5.5))       # around the 4.26 threshold
        cl = random_ksat(n, m, 3, rng)
        s = CDCL(n, cl)
        sat = s.solve()
        assert sat == DPLL(n, cl).solve()
        if sat:
            assert check_model(cl, s.model())


def test_pigeonhole_unsat():
    for h in range(2, 7):
        n, cl = pigeonhole(h)
        assert not CDCL(n, cl).solve()
        