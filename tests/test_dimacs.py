from solver.dimacs import parse_dimacs, normalize, lit_index


def test_basic():
    text = "c example\np cnf 3 2\n1 -3 0\n2 3 -1 0\n"
    n, cl = parse_dimacs(text)
    assert n == 3
    assert cl == [[1, -3], [2, 3, -1]]


def test_clause_spans_lines():
    n, cl = parse_dimacs("p cnf 3 1\n1 2\n3 0\n")
    assert cl == [[1, 2, 3]]


def test_missing_final_zero():
    n, cl = parse_dimacs("p cnf 2 1\n1 -2")
    assert cl == [[1, -2]]


def test_normalize():
    assert normalize([[1, 1, 2], [3, -3]]) == [[1, 2]]


def test_lit_index():
    assert lit_index(1) == 0
    assert lit_index(-1) == 1
    assert lit_index(2) == 2
    assert lit_index(-2) == 3
    # negation is always index ^ 1
    for v in range(1, 20):
        assert lit_index(v) ^ 1 == lit_index(-v)