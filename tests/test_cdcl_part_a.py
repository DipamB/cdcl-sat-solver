from solver.cdcl import CDCL
from tests.test_cdcl import pigeonhole

def test_pigeonhole_unsat():
    for h in range(2, 7):
        n, cl = pigeonhole(h)
        assert not CDCL(n, cl).solve()


def test_deletion_happens_and_stays_correct():
    n, cl = pigeonhole(7)
    s = CDCL(n, cl)
    s.max_learnts = 20                           # force frequent cleanups
    assert not s.solve()
    assert s.stats["deleted"] > 0
def test_unit_clauses_at_level0():
    s = CDCL(3, [[1], [-1, 2], [-2, 3]])
    assert s.ok
    assert s._propagate() is None
    assert s.val[1] == 1 and s.val[2] == 1 and s.val[3] == 1
    assert s.reason[2] is not None          # 2 was forced by a clause


def test_conflicting_units():
    assert not CDCL(1, [[1], [-1]]).ok


def test_empty_clause():
    assert not CDCL(2, [[1, 2], []]).ok


def test_conflict_detected():
    # 1 forces both 2 and 3, but (-2 or -3) forbids that
    s = CDCL(3, [[-1, 2], [-1, 3], [-2, -3]])
    s.trail_lim.append(len(s.trail))        # pretend we decided at level 1
    s._enqueue(1, None)
    assert s._propagate() is not None


def test_no_conflict_when_satisfiable():
    s = CDCL(3, [[1, 2], [-1, 3]])
    s.trail_lim.append(len(s.trail))
    s._enqueue(1, None)
    assert s._propagate() is None
    assert s.val[3] == 1                    # forced by (-1 or 3)