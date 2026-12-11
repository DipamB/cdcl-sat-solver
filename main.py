import argparse
import sys
import time

from solver.dimacs import parse_dimacs, normalize
from solver.cdcl import CDCL
from encoders import sudoku, nqueens, coloring


def run(n_vars, clauses):
    s = CDCL(n_vars, clauses)
    t = time.perf_counter()
    sat = s.solve()
    return sat, s, time.perf_counter() - t


def print_stats(s, elapsed):
    print(f"c time={elapsed:.3f}s  {s.stats}")


def cmd_dimacs(args):
    with open(args.file) as f:
        n, cl = parse_dimacs(f.read())
    sat, s, t = run(n, normalize(cl))
    if sat:
        print("s SATISFIABLE")
        m = s.model()
        print("v " + " ".join(str(v if m[v] else -v) for v in sorted(m)) + " 0")
    else:
        print("s UNSATISFIABLE")
    print_stats(s, t)


def cmd_sudoku(args):
    text = open(args.puzzle).read() if args.puzzle.endswith(".txt") else args.puzzle
    grid = sudoku.parse_grid(text)
    n, cl = sudoku.encode(grid)
    sat, s, t = run(n, cl)
    if sat:
        sol = sudoku.decode(s.model())
        print(sudoku.format_grid(sol))
        print("valid:", sudoku.is_valid_solution(sol, grid))
    else:
        print("No solution")
    print_stats(s, t)


def cmd_queens(args):
    n, cl = nqueens.encode(args.n)
    sat, s, t = run(n, cl)
    if sat:
        q = nqueens.decode(args.n, s.model())
        print(nqueens.format_board(q))
        print("valid:", nqueens.is_valid_solution(q))
    else:
        print("No solution")
    print_stats(s, t)


def cmd_color(args):
    """Edge file: one 'u v' pair per line (0-based vertex ids)."""
    edges = []
    for line in open(args.file):
        parts = line.split()
        if len(parts) == 2:
            edges.append((int(parts[0]), int(parts[1])))
    nv = max(max(e) for e in edges) + 1
    n, cl = coloring.encode(nv, edges, args.k)
    sat, s, t = run(n, cl)
    if sat:
        colors = coloring.decode(nv, args.k, s.model())
        print("colors:", colors)
        print("valid:", coloring.is_valid_coloring(colors, edges, args.k))
    else:
        print(f"Not {args.k}-colorable")
    print_stats(s, t)


def main():
    p = argparse.ArgumentParser(description="CDCL SAT solver + puzzle encoders")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("dimacs", help="solve a DIMACS .cnf file")
    a.add_argument("file")
    a.set_defaults(fn=cmd_dimacs)

    a = sub.add_parser("sudoku", help="81-char puzzle string or a .txt file")
    a.add_argument("puzzle")
    a.set_defaults(fn=cmd_sudoku)

    a = sub.add_parser("queens", help="N-Queens")
    a.add_argument("n", type=int)
    a.set_defaults(fn=cmd_queens)

    a = sub.add_parser("color", help="graph coloring from an edge file")
    a.add_argument("file")
    a.add_argument("-k", type=int, required=True, help="number of colors")
    a.set_defaults(fn=cmd_color)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    sys.exit(main())