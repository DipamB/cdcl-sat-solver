from encoders import nqueens, coloring
from solver.cdcl import CDCL


def solve(n_vars, clauses):
    s = CDCL(n_vars, clauses)
    return s.solve(), s


def test_nqueens_solvable_sizes():
    for n in (1, 4, 5, 6, 8, 10):
        nv, cl = nqueens.encode(n)
        sat, s = solve(nv, cl)
        assert sat
        assert nqueens.is_valid_solution(nqueens.decode(n, s.model()))


def test_nqueens_unsolvable_sizes():
    for n in (2, 3):
        nv, cl = nqueens.encode(n)
        sat, _ = solve(nv, cl)
        assert not sat


def test_nqueens_12():
    nv, cl = nqueens.encode(12)
    sat, s = solve(nv, cl)
    assert sat
    assert nqueens.is_valid_solution(nqueens.decode(12, s.model()))


def test_triangle_needs_three_colors():
    edges = [(0, 1), (1, 2), (0, 2)]
    nv, cl = coloring.encode(3, edges, 2)
    assert not solve(nv, cl)[0]
    nv, cl = coloring.encode(3, edges, 3)
    sat, s = solve(nv, cl)
    assert sat
    assert coloring.is_valid_coloring(coloring.decode(3, 3, s.model()), edges, 3)


def test_petersen_graph_is_3_colorable_not_2():
    outer = [(i, (i + 1) % 5) for i in range(5)]
    spokes = [(i, i + 5) for i in range(5)]
    inner = [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    edges = outer + spokes + inner
    nv, cl = coloring.encode(10, edges, 2)
    assert not solve(nv, cl)[0]
    nv, cl = coloring.encode(10, edges, 3)
    sat, s = solve(nv, cl)
    assert sat
    assert coloring.is_valid_coloring(coloring.decode(10, 3, s.model()), edges, 3)


def test_k4_not_3_colorable():
    edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    nv, cl = coloring.encode(4, edges, 3)
    assert not solve(nv, cl)[0]