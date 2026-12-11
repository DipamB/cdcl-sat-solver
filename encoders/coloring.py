from itertools import combinations
from typing import Dict, List, Tuple

Edge = Tuple[int, int]


def var(k_colors: int, v: int, k: int) -> int:
    return v * k_colors + k + 1


def encode(num_vertices: int, edges: List[Edge],
           k_colors: int) -> Tuple[int, List[List[int]]]:
    clauses: List[List[int]] = []

    for v in range(num_vertices):
        clauses.append([var(k_colors, v, k) for k in range(k_colors)])   # >= 1 color
        for a, b in combinations(range(k_colors), 2):                    # <= 1 color
            clauses.append([-var(k_colors, v, a), -var(k_colors, v, b)])

    for u, v in edges:
        for k in range(k_colors):
            clauses.append([-var(k_colors, u, k), -var(k_colors, v, k)])

    return num_vertices * k_colors, clauses


def decode(num_vertices: int, k_colors: int, model: Dict[int, bool]) -> List[int]:
    """Return color[v] for each vertex."""
    return [next(k for k in range(k_colors) if model[var(k_colors, v, k)])
            for v in range(num_vertices)]


def is_valid_coloring(colors: List[int], edges: List[Edge], k_colors: int) -> bool:
    return (all(0 <= c < k_colors for c in colors)
            and all(colors[u] != colors[v] for u, v in edges))