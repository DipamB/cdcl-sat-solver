from itertools import combinations
from typing import Dict, List, Tuple

Grid = List[List[int]]   # 9x9, 0 means empty


def var(r: int, c: int, d: int) -> int:
    """Variable id for 'cell (r, c) holds digit d+1'. r, c, d in 0..8."""
    return r * 81 + c * 9 + d + 1


def parse_grid(text: str) -> Grid:
    """Parse 81 characters; '.' or '0' means empty. Whitespace is ignored."""
    chars = [ch for ch in text if not ch.isspace()]
    if len(chars) != 81:
        raise ValueError(f"Expected 81 cells, got {len(chars)}")
    grid = []
    for r in range(9):
        row = []
        for c in range(9):
            ch = chars[r * 9 + c]
            row.append(0 if ch in ".0" else int(ch))
        grid.append(row)
    return grid


def _exactly_one(lits: List[int]) -> List[List[int]]:
    clauses = [list(lits)]                              # at least one
    for a, b in combinations(lits, 2):                  # at most one
        clauses.append([-a, -b])
    return clauses


def encode(grid: Grid) -> Tuple[int, List[List[int]]]:
    """Return (num_vars, clauses) for the puzzle."""
    clauses: List[List[int]] = []

    # each cell holds exactly one digit
    for r in range(9):
        for c in range(9):
            clauses += _exactly_one([var(r, c, d) for d in range(9)])

    for d in range(9):
        # each digit exactly once per row
        for r in range(9):
            clauses += _exactly_one([var(r, c, d) for c in range(9)])
        # ... per column
        for c in range(9):
            clauses += _exactly_one([var(r, c, d) for r in range(9)])
        # ... per 3x3 box
        for br in range(3):
            for bc in range(3):
                clauses += _exactly_one([var(br * 3 + i, bc * 3 + j, d)
                                         for i in range(3) for j in range(3)])

    # givens
    for r in range(9):
        for c in range(9):
            v = grid[r][c]
            if v:
                clauses.append([var(r, c, v - 1)])

    return 729, clauses


def decode(model: Dict[int, bool]) -> Grid:
    """Turn a SAT model back into a 9x9 grid."""
    grid = [[0] * 9 for _ in range(9)]
    for r in range(9):
        for c in range(9):
            for d in range(9):
                if model[var(r, c, d)]:
                    grid[r][c] = d + 1
                    break
    return grid


def is_valid_solution(grid: Grid, puzzle: Grid) -> bool:
    """Independent check: complete, rule-abiding, and respects the givens."""
    full = set(range(1, 10))
    for r in range(9):
        if set(grid[r]) != full:
            return False
    for c in range(9):
        if {grid[r][c] for r in range(9)} != full:
            return False
    for br in range(3):
        for bc in range(3):
            if {grid[br * 3 + i][bc * 3 + j] for i in range(3) for j in range(3)} != full:
                return False
    return all(puzzle[r][c] in (0, grid[r][c]) for r in range(9) for c in range(9))


def format_grid(grid: Grid) -> str:
    lines = []
    for r in range(9):
        if r % 3 == 0 and r > 0:
            lines.append("------+-------+------")
        parts = []
        for c in range(9):
            if c % 3 == 0 and c > 0:
                parts.append("|")
            parts.append(str(grid[r][c]) if grid[r][c] else ".")
        lines.append(" ".join(parts))
    return "\n".join(lines)