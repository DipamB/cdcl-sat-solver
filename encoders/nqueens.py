from itertools import combinations
from typing import Dict, List, Tuple


def var(n: int, r: int, c: int) -> int:
    return r * n + c + 1


def encode(n: int) -> Tuple[int, List[List[int]]]:
    clauses: List[List[int]] = []

    # at least one queen per row and per column
    for i in range(n):
        clauses.append([var(n, i, c) for c in range(n)])
        clauses.append([var(n, r, i) for r in range(n)])

    # at most one queen per row, column, and diagonal
    lines = []
    for i in range(n):
        lines.append([(i, c) for c in range(n)])             # row
        lines.append([(r, i) for r in range(n)])             # column
    for s in range(2 * n - 1):                               # anti-diagonals: r + c = s
        lines.append([(r, s - r) for r in range(n) if 0 <= s - r < n])
    for d in range(-(n - 1), n):                             # diagonals: r - c = d
        lines.append([(r, r - d) for r in range(n) if 0 <= r - d < n])

    for cells in lines:
        for (r1, c1), (r2, c2) in combinations(cells, 2):
            clauses.append([-var(n, r1, c1), -var(n, r2, c2)])

    return n * n, clauses


def decode(n: int, model: Dict[int, bool]) -> List[int]:
    """Return queens[r] = column of the queen in row r."""
    return [next(c for c in range(n) if model[var(n, r, c)]) for r in range(n)]


def is_valid_solution(queens: List[int]) -> bool:
    n = len(queens)
    if sorted(queens) != list(range(n)):
        return False
    return all(abs(queens[a] - queens[b]) != b - a
               for a in range(n) for b in range(a + 1, n))


def format_board(queens: List[int]) -> str:
    n = len(queens)
    return "\n".join(" ".join("Q" if queens[r] == c else "." for c in range(n))
                     for r in range(n))