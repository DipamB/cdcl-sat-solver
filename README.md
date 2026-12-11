# CDCL SAT Solver + Puzzle Encoders (pure Python)

A conflict-driven clause learning (CDCL) SAT solver written from scratch in Python, with no external dependencies, plus encoders that turn Sudoku, N-Queens and graph coloring into CNF and decode the solver's answer back into a solution.

## Features

**Solver (`solver/`)**
- DIMACS CNF parser with normalization (duplicate literals, tautologies)
- DPLL baseline, used as a correctness oracle
- CDCL core: trail, decision levels, implication reasons, 1-UIP conflict analysis, non-chronological backjumping
- Two-watched-literal propagation
- VSIDS decision heuristic (heap with lazy deletion), phase saving
- Luby restarts
- Learned-clause deletion by LBD, never deleting binary, low-LBD or locked clauses

**Encoders (`encoders/`)**
- Sudoku (729 variables), N-Queens, graph k-coloring
- Each has a decoder and an independent solution checker, so an encoding bug can't hide behind the solver

## Project layout
```
sat_project/
  solver/        dimacs.py, dpll.py, cdcl.py, verify.py
  encoders/      sudoku.py, nqueens.py, coloring.py
  benchmarks/    bench.py, bench_hard.py, plot.py, results*.csv, plot.png
  tests/         pytest suite
  main.py        command-line interface
```

## Usage
```powershell
py -m pytest -q                          # run all tests (34)
py main.py dimacs path\to\file.cnf       # solve a DIMACS file
py main.py queens 8                      # N-Queens
py main.py sudoku "8........ ..36..... .7..9.2.. .5...7... ....457.. ...1...3. ..1....68 ..85...1. .9....4.."
py main.py color edges.txt -k 3          # graph coloring (one "u v" pair per line)
py -m benchmarks.bench                   # random 3-SAT benchmark
py -m benchmarks.bench_hard              # pigeonhole ablation
py -m benchmarks.plot                    # plot results
py -m streamlit run app.py              # Sudoku web UI
```

## Testing
34 pytest tests cover:
- the parser
- DPLL against brute force on small random formulas
- CDCL against DPLL on thousands of random formulas, including with aggressive restarts and clause deletion
- pigeonhole UNSAT instances
- every SAT model, verified by an independent model checker
- Sudoku, N-Queens and graph coloring, including unsolvable cases

## Benchmarks

Measured on my machine (Python 3.14, Windows). Single-threaded, pure Python.

**Hard Sudoku** (hard puzzle): solved in 0.036 s with 55 conflicts, and the result passes an independent validity check.

**Random 3-SAT at clause ratio 4.26** (10 instances per size, average time in seconds)

| n | DPLL | CDCL | CDCL, no restarts | CDCL, no deletion |
|---|---|---|---|---|
| 20 | 0.0012 | 0.0009 | 0.0008 | 0.0006 |
| 30 | 0.0029 | 0.0018 | 0.0030 | 0.0017 |
| 40 | 0.0109 | 0.0036 | 0.0027 | 0.0023 |
| 60 | not run | 0.0059 | 0.0059 | 0.0088 |
| 80 | not run | 0.0324 | 0.0340 | 0.0267 |

CDCL is about 3x faster than DPLL at n=40, and the gap grows with size. The three CDCL variants are within noise of each other: these instances finish in a few dozen conflicts, so restarts and deletion barely trigger.

**Pigeonhole (UNSAT), single run per cell**

| Instance | Variant | Time (s) | Conflicts | Restarts | Deleted |
|---|---|---|---|---|---|
| php6 | cdcl | 0.123 | 855 | 6 | 600 |
| php6 | no restarts | 0.102 | 832 | 0 | 582 |
| php6 | no deletion | 0.176 | 805 | 6 | 0 |
| php6 | early limits | 0.199 | 1488 | 26 | 1226 |
| php7 | cdcl | 3.875 | 10823 | 45 | 8940 |
| php7 | no restarts | 1.636 | 4144 | 0 | 3551 |
| php7 | no deletion | 3.483 | 3654 | 18 | 0 |
| php7 | early limits | 4.362 | 13536 | 126 | 11667 |

Findings:
- Restarts did not help on pigeonhole. Disabling them made php7 about 2.4x faster. This is a symmetric UNSAT family, where restarts are not expected to help.
- Deletion gave a modest speedup on php6 (0.123 s vs 0.176 s). On php7 the times were similar, because without deletion there were fewer conflicts but a larger clause database to propagate through.
- Very aggressive limits (`early limits`) were slowest, since useful clauses were thrown away.

Caveats: one run per cell, one problem family, and conflict counts vary a lot between configurations. These numbers show the features work and interact, not that any one setting is generally best.

## Design notes and limitations
- Pure Python is roughly 50-100x slower than C/C++ solvers such as MiniSat. It handles puzzles and random instances up to a few hundred variables, not industrial benchmarks.
- Learned clauses are minimized only by 1-UIP, with no recursive clause minimization.
- Deleted clauses are set to `None` and removed from all watch lists at once, which is simple and correct but O(total watches) per cleanup.
- No incremental solving, no preprocessing, and no DRAT proof output.

## Future work
- Recursive learned-clause minimization
- DRAT proof logging for UNSAT answers
- SATLIB benchmark instances
