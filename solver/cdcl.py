import heapq
from typing import Dict, List, Optional
from solver.dimacs import lit_index


def luby(i: int) -> int:
    """i-th term (1-based) of the Luby sequence: 1 1 2 1 1 2 4 1 1 2 1 1 2 4 8 ..."""
    k = 1
    while (1 << k) - 1 < i:
        k += 1
    if (1 << k) - 1 == i:
        return 1 << (k - 1)
    return luby(i - (1 << (k - 1)) + 1)


class CDCL:
    VAR_DECAY = 0.95
    RESTART_UNIT = 100
    MIN_LEARNTS = 200

    def __init__(self, num_vars: int, clauses: List[List[int]]):
        self.n = num_vars
        self.clauses: List[Optional[List[int]]] = []
        # lit index -> ids of clauses watching that literal
        self.watches: List[List[int]] = [[] for _ in range(2 * num_vars)]
        self.val = [0] * (num_vars + 1)          # 0 unassigned, 1 true, -1 false
        self.level = [0] * (num_vars + 1)        # decision level of each variable
        self.reason: List[Optional[int]] = [None] * (num_vars + 1)
        self.trail: List[int] = []               # assigned literals, in order
        self.trail_lim: List[int] = []           # trail size at the start of each level
        self.qhead = 0                           # next trail position to propagate
        self.ok = True                           # False once UNSAT is detected

        # VSIDS + phase saving
        self.activity = [0.0] * (num_vars + 1)
        self.var_inc = 1.0
        self.phase = [False] * (num_vars + 1)    # saved phase, default False
        self.heap = [(0.0, v) for v in range(1, num_vars + 1)]  # (-activity, var)
        heapq.heapify(self.heap)

        # learned-clause bookkeeping
        self.learnt_ids: List[int] = []          # ids of learned clauses still alive
        self.lbd: Dict[int, int] = {}            # clause id -> LBD score
        self.max_learnts = 0

        self.stats = {"decisions": 0, "propagations": 0, "conflicts": 0,
                      "learned": 0, "restarts": 0, "deleted": 0}

        for c in clauses:
            if not self.ok:
                break
            c = list(dict.fromkeys(c))           # remove duplicate literals
            if not c:
                self.ok = False                  # empty clause: UNSAT
            elif len(c) == 1:
                if not self._enqueue(c[0], None):
                    self.ok = False              # unit clauses conflict
            else:
                self._add_clause(c)

        self.max_learnts = max(self.MIN_LEARNTS, len(self.clauses) // 3)

    # ---------- helpers ----------
    def _value(self, lit: int) -> int:
        """1 if lit is true, -1 if false, 0 if unassigned."""
        v = self.val[abs(lit)]
        return v if lit > 0 else -v

    def _decision_level(self) -> int:
        return len(self.trail_lim)

    def _add_clause(self, c: List[int]) -> int:
        """Clause must have >= 2 literals. c[0] and c[1] become the watched literals.
        For learned clauses, c[0] is the asserting literal and c[1] has the
        highest remaining level (_analyze guarantees this)."""
        cid = len(self.clauses)
        self.clauses.append(c)
        self.watches[lit_index(c[0])].append(cid)
        self.watches[lit_index(c[1])].append(cid)
        return cid

    def _enqueue(self, lit: int, reason: Optional[int]) -> bool:
        """Make lit true. False if it is already false (conflict)."""
        cur = self._value(lit)
        if cur == -1:
            return False
        if cur == 1:
            return True
        v = abs(lit)
        self.val[v] = 1 if lit > 0 else -1
        self.level[v] = self._decision_level()
        self.reason[v] = reason
        self.trail.append(lit)
        return True

    # ---------- VSIDS ----------
    def _bump(self, v: int):
        self.activity[v] += self.var_inc
        if self.activity[v] > 1e100:             # rescale to avoid float overflow
            for u in range(1, self.n + 1):
                self.activity[u] *= 1e-100
            self.var_inc *= 1e-100
            self.heap = [(-self.activity[u], u)
                         for u in range(1, self.n + 1) if self.val[u] == 0]
            heapq.heapify(self.heap)
        elif self.val[v] == 0:
            heapq.heappush(self.heap, (-self.activity[v], v))

    # ---------- propagation (two watched literals) ----------
    def _propagate(self) -> Optional[int]:
        """Process the trail. Return a conflicting clause id, or None."""
        while self.qhead < len(self.trail):
            p = self.trail[self.qhead]
            self.qhead += 1
            self.stats["propagations"] += 1
            false_lit = -p
            ws = self.watches[lit_index(false_lit)]
            i = j = 0
            n = len(ws)
            confl = None

            while i < n:
                cid = ws[i]
                i += 1
                c = self.clauses[cid]

                # make sure the false literal is at position 1
                if c[0] == false_lit:
                    c[0], c[1] = c[1], c[0]

                # satisfied by the other watch: keep watching, move on
                if self._value(c[0]) == 1:
                    ws[j] = cid
                    j += 1
                    continue

                # look for a replacement watch
                moved = False
                for k in range(2, len(c)):
                    if self._value(c[k]) != -1:
                        c[1], c[k] = c[k], c[1]
                        self.watches[lit_index(c[1])].append(cid)
                        moved = True
                        break
                if moved:
                    continue                 # watch left this list

                # no replacement: unit or conflict. Keep watching false_lit.
                ws[j] = cid
                j += 1
                if self._value(c[0]) == -1:
                    confl = cid
                    while i < n:             # copy the remaining watches over
                        ws[j] = ws[i]
                        j += 1
                        i += 1
                    break
                self._enqueue(c[0], cid)

            del ws[j:]                       # drop watches that moved away
            if confl is not None:
                self.qhead = len(self.trail)
                return confl
        return None

    # ---------- conflict analysis (1-UIP) ----------
    def _analyze(self, confl: int):
        """Return (learned_clause, backjump_level).
        learned_clause[0] is the asserting literal; learned_clause[1] (if any)
        has the highest level among the rest."""
        seen = set()
        learnt: List[int] = []
        counter = 0                              # current-level literals still to resolve
        p = None
        idx = len(self.trail) - 1
        clause = self.clauses[confl]
        cur = self._decision_level()

        while True:
            for q in clause:
                if p is not None and q == p:
                    continue                     # skip the literal we are resolving on
                v = abs(q)
                if v not in seen and self.level[v] > 0:
                    seen.add(v)
                    if self.level[v] == cur:
                        counter += 1
                    else:
                        learnt.append(q)         # lower-level literal goes straight in
            # next seen literal on the trail, going backwards
            while abs(self.trail[idx]) not in seen:
                idx -= 1
            p = self.trail[idx]
            idx -= 1
            counter -= 1
            if counter == 0:
                break                            # p is the 1-UIP
            clause = self.clauses[self.reason[abs(p)]]

        # VSIDS: bump every variable that took part, then grow the increment
        for v in seen:
            self._bump(v)
        self.var_inc /= self.VAR_DECAY

        learnt.insert(0, -p)                     # asserting literal first
        if len(learnt) == 1:
            return learnt, 0
        best = max(range(1, len(learnt)), key=lambda i: self.level[abs(learnt[i])])
        learnt[1], learnt[best] = learnt[best], learnt[1]
        return learnt, self.level[abs(learnt[1])]

    # ---------- backtracking ----------
    def _backtrack(self, lvl: int):
        """Undo all assignments above decision level lvl. Saves phases."""
        if self._decision_level() <= lvl:
            return
        start = self.trail_lim[lvl]
        for lit in self.trail[start:]:
            v = abs(lit)
            self.phase[v] = lit > 0              # phase saving
            self.val[v] = 0
            self.reason[v] = None
            heapq.heappush(self.heap, (-self.activity[v], v))
        del self.trail[start:]
        del self.trail_lim[lvl:]
        self.qhead = len(self.trail)

    # ---------- learned-clause deletion ----------
    def _locked(self, cid: int) -> bool:
        """True if the clause is the reason for its (true) first literal."""
        c = self.clauses[cid]
        v = abs(c[0])
        return self.val[v] != 0 and self.reason[v] == cid and self._value(c[0]) == 1

    def _reduce_db(self):
        """Delete the worse half of the deletable learned clauses."""
        cands = []
        for cid in self.learnt_ids:
            c = self.clauses[cid]
            if len(c) <= 2 or self.lbd[cid] <= 2 or self._locked(cid):
                continue
            cands.append(cid)
        # worst first: high LBD, then long
        cands.sort(key=lambda cid: (self.lbd[cid], len(self.clauses[cid])), reverse=True)
        for cid in cands[:len(cands) // 2]:
            self.clauses[cid] = None
            del self.lbd[cid]
            self.stats["deleted"] += 1
        self.learnt_ids = [cid for cid in self.learnt_ids if self.clauses[cid] is not None]
        # remove dead ids from every watch list
        for ws in self.watches:
            ws[:] = [cid for cid in ws if self.clauses[cid] is not None]
        self.max_learnts = int(self.max_learnts * 1.1) + 1

    # ---------- decisions ----------
    def _pick_branch(self) -> Optional[int]:
        """Highest-activity unassigned variable, using its saved phase."""
        while self.heap:
            neg_act, v = heapq.heappop(self.heap)
            if self.val[v] == 0 and -neg_act == self.activity[v]:
                return v if self.phase[v] else -v
            # otherwise the entry is stale (assigned, or activity changed): skip
        return None

    # ---------- main loop ----------
    def solve(self) -> bool:
        if not self.ok:
            return False
        restart_idx = 1
        restart_limit = self.RESTART_UNIT * luby(restart_idx)
        since_restart = 0

        while True:
            confl = self._propagate()
            if confl is not None:
                self.stats["conflicts"] += 1
                since_restart += 1
                if self._decision_level() == 0:
                    return False                 # conflict with no decisions: UNSAT
                learnt, bt = self._analyze(confl)
                lbd = len({self.level[abs(l)] for l in learnt})   # before backtracking
                self._backtrack(bt)
                if len(learnt) == 1:
                    self._enqueue(learnt[0], None)
                else:
                    cid = self._add_clause(learnt)
                    self.learnt_ids.append(cid)
                    self.lbd[cid] = lbd
                    self._enqueue(learnt[0], cid)
                self.stats["learned"] += 1
            else:
                if len(self.learnt_ids) >= self.max_learnts:
                    self._reduce_db()            # propagation is complete here: safe
                if since_restart >= restart_limit:
                    self._backtrack(0)           # restart: keep learned clauses
                    self.stats["restarts"] += 1
                    restart_idx += 1
                    restart_limit = self.RESTART_UNIT * luby(restart_idx)
                    since_restart = 0
                lit = self._pick_branch()
                if lit is None:
                    return True                  # everything assigned, no conflict: SAT
                self.stats["decisions"] += 1
                self.trail_lim.append(len(self.trail))
                self._enqueue(lit, None)

    def model(self) -> Dict[int, bool]:
        return {v: self.val[v] == 1 for v in range(1, self.n + 1)}