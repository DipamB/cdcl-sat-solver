from typing import List, Tuple


def parse_dimacs(text: str) -> Tuple[int, List[List[int]]]:
    """Parse DIMACS CNF text. Return (num_vars, clauses).
    Literals are nonzero ints: 3 means x3, -3 means NOT x3."""
    num_vars = 0
    max_seen = 0
    clauses: List[List[int]] = []
    current: List[int] = []

    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("c"):
            continue
        if line.startswith("%"):          # some benchmark files end with %
            break
        if line.startswith("p"):
            parts = line.split()
            if len(parts) != 4 or parts[1] != "cnf":
                raise ValueError(f"Bad problem line: {line}")
            num_vars = int(parts[2])
            continue
        for tok in line.split():
            lit = int(tok)
            if lit == 0:                  # 0 ends a clause (clauses may span lines)
                clauses.append(current)
                current = []
            else:
                current.append(lit)
                max_seen = max(max_seen, abs(lit))

    if current:                           # tolerate a missing final 0
        clauses.append(current)
    return max(num_vars, max_seen), clauses


def normalize(clauses: List[List[int]]) -> List[List[int]]:
    """Remove duplicate literals and drop tautologies (x OR NOT x)."""
    out = []
    for c in clauses:
        s = set(c)
        if any(-l in s for l in s):
            continue
        out.append(sorted(s, key=abs))
    return out


def lit_index(lit: int) -> int:
    """Map a literal to an array index: +v -> 2(v-1), -v -> 2(v-1)+1."""
    v = abs(lit) - 1
    return 2 * v if lit > 0 else 2 * v + 1