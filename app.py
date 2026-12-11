import time

import pandas as pd
import streamlit as st

from encoders.sudoku import encode, decode, is_valid_solution, parse_grid, format_grid
from solver.cdcl import CDCL

EXAMPLES = {
    "Easy": "53..7.... 6..195... .98....6. 8...6...3 4..8.3..1 7...2...6 .6....28. ...419..5 ....8..79",
    "Hard": "8........ ..36..... .7..9.2.. .5...7... ....457.. ...1...3. ..1....68 ..85...1. .9....4..",
    "Empty": "." * 81,
}

st.set_page_config(page_title="CDCL Sudoku Solver", layout="centered")
st.title("Sudoku solver")
st.caption("Encoded to CNF and solved by a from-scratch CDCL SAT solver.")

name = st.selectbox("Example puzzle", list(EXAMPLES))
start = parse_grid(EXAMPLES[name])

df = pd.DataFrame(start, columns=[str(i) for i in range(1, 10)])
edited = st.data_editor(
    df,
    key=f"grid_{name}",                      # resets when the example changes
    hide_index=True,
    use_container_width=True,
    column_config={
        str(i): st.column_config.NumberColumn(min_value=0, max_value=9, step=1)
        for i in range(1, 10)
    },
)
st.caption("Type digits 1-9 into cells. 0 means empty.")

if st.button("Solve", type="primary"):
    grid = edited.fillna(0).astype(int).values.tolist()
    n, clauses = encode(grid)
    s = CDCL(n, clauses)
    t = time.perf_counter()
    sat = s.solve()
    elapsed = time.perf_counter() - t

    if sat:
        solution = decode(s.model())
        st.success(f"Solved in {elapsed * 1000:.1f} ms")
        st.code(format_grid(solution))
        st.write("Independent check:", is_valid_solution(solution, grid))
    else:
        st.error("No solution: the givens contradict each other.")

    st.subheader("Solver stats")
    st.write(f"Variables: {n}, clauses: {len(clauses)}")
    st.json(s.stats)