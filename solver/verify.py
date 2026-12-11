from itertools import product


def check_model(clauses, model) -> bool:
    """True if every clause has at least one true literal."""
    return all(any(model[abs(l)] == (l > 0) for l in c) for c in clauses)


def brute_force(num_vars, clauses) -> bool:
    """Exponential reference solver. Only use for num_vars <= ~16."""
    for bits in product([False, True], repeat=num_vars):
        m = {i + 1: b for i, b in enumerate(bits)}
        if check_model(clauses, m):
            return True
    return False