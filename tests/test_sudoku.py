from encoders.sudoku import (parse_grid, encode, decode,
                             is_valid_solution, var)
from solver.cdcl import CDCL

EASY = """
53..7....
6..195...
.98....6.
8...6...3
4..8.3..1
7...2...6
.6....28.
...419..5
....8..79
"""

HARD = """
8........
..36.....
.7..9.2..
.5...7...
....457..
...1...3.
..1....68
..85...1.
.9....4..
"""


def solve_puzzle(text):
    puzzle = parse_grid(text)
    n, clauses = encode(puzzle)
    s = CDCL(n, clauses)
    sat = s.solve()
    return puzzle, s, sat


def test_var_numbering_is_unique():
    ids = {var(r, c, d) for r in range(9) for c in range(9) for d in range(9)}
    assert ids == set(range(1, 730))


def test_easy_puzzle():
    puzzle, s, sat = solve_puzzle(EASY)
    assert sat
    assert is_valid_solution(decode(s.model()), puzzle)


def test_hard_puzzle():
    puzzle, s, sat = solve_puzzle(HARD)
    assert sat
    assert is_valid_solution(decode(s.model()), puzzle)


def test_empty_grid_is_solvable():
    puzzle, s, sat = solve_puzzle("." * 81)
    assert sat
    assert is_valid_solution(decode(s.model()), puzzle)


def test_contradictory_givens_are_unsat():
    # two 5s in the first row
    puzzle, s, sat = solve_puzzle("55" + "." * 79)
    assert not sat


def test_unsolvable_but_no_direct_clash():
    # row 0 holds 1..8, so (0,8) must be 9, but column 8 already has a 9
    text = "12345678." + ".........." * 0
    grid = parse_grid("12345678." + "." * 72)
    grid[1][8] = 9
    n, clauses = encode(grid)
    assert not CDCL(n, clauses).solve()