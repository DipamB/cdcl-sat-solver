from typing import Dict, List, Optional


def assign_literal(clauses: List[List[int]], lit: int) -> Optional[List[List[int]]]:
    """Make `lit` true. Drop satisfied clauses, remove -lit from the others.
    Return None if some clause becomes empty (conflict)."""
    out = []
    for c in clauses:
        if lit in c:
            continue
        if -lit in c:
            c2 = [l for l in c if l != -lit]
            if not c2:
                return None
            out.append(c2)
        else:
            out.append(c)
    return out


class DPLL:
    def __init__(self, num_vars: int, clauses: List[List[int]]):
        self.num_vars = num_vars
        self.clauses = [list(c) for c in clauses]
        self._model: Dict[int, bool] = {}
        self.stats = {"decisions": 0, "propagations": 0, "backtracks": 0}

    def solve(self) -> bool:
        if any(len(c) == 0 for c in self.clauses):
            return False
        result = self._search(self.clauses, {})
        if result is None:
            return False
        # Unconstrained variables can take any value
        self._model = {v: result.get(v, False) for v in range(1, self.num_vars + 1)}
        return True

    def model(self) -> Dict[int, bool]:
        return self._model

    def _search(self, clauses, assignment):
        assignment = dict(assignment)

        # Unit propagation
        while True:
            unit = next((c[0] for c in clauses if len(c) == 1), None)
            if unit is None:
                break
            self.stats["propagations"] += 1
            assignment[abs(unit)] = unit > 0
            clauses = assign_literal(clauses, unit)
            if clauses is None:
                self.stats["backtracks"] += 1
                return None

        if not clauses:
            return assignment

        # Decision: first literal of the shortest clause
        lit = min(clauses, key=len)[0]
        for choice in (lit, -lit):
            self.stats["decisions"] += 1
            reduced = assign_literal(clauses, choice)
            if reduced is None:
                self.stats["backtracks"] += 1
                continue
            a = dict(assignment)
            a[abs(choice)] = choice > 0
            res = self._search(reduced, a)
            if res is not None:
                return res
        self.stats["backtracks"] += 1
        return None