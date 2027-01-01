"""Wave-3 Deep Expansion: Property Testing, Fuzzing & Formal Invariants (14+ tasks)."""

from __future__ import annotations

from typing import Any


def _mk_p(
    task_id: str,
    category: str,
    difficulty: str,
    title: str,
    prompt: str,
    entrypoint: str,
    reference_complexity: str,
    tags: list[str],
    tests: list[str],
    reasoning: str,
    code: str,
) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "category": category,
        "difficulty": difficulty,
        "title": title,
        "prompt": prompt,
        "entrypoint": entrypoint,
        "reference_complexity": reference_complexity,
        "tags": tags,
        "tests": tests,
        "reasoning": reasoning,
        "code": code,
    }


W3_PROPTEST_FORMAL_SEEDS: list[dict[str, Any]] = [
    _mk_p(
        "w3_prop_dpll_sat_solver",
        "algorithms",
        "hard",
        "DPLL SAT Solver with Unit Propagation & Pure-Literal Elimination",
        "Given `num_vars: int` and CNF `clauses: list[list[int]]` (1-indexed literals, `-x` = `NOT x`), solve boolean satisfiability via recursive DPLL with unit-clause propagation and empty-clause conflict pruning, returning `(sat: bool, assignment_dict)`.",
        "solve_dpll_sat",
        "O(2^V * C) worst / fast propagation",
        ["formal-methods", "sat-solver", "dpll", "unit-propagation"],
        [
            "sat, env = solve_dpll_sat(3, [[1, 2], [-1, 3], [-2, -3], [1, 3]]); assert sat and all(any((l > 0 and env[l]) or (l < 0 and not env[-l]) for l in cl) for cl in [[1,2],[-1,3],[-2,-3],[1,3]])",
            "assert solve_dpll_sat(1, [[1], [-1]]) == (False, {})",
            "assert solve_dpll_sat(2, []) == (True, {1: True, 2: True})",
            "sat, env = solve_dpll_sat(2, [[]]); assert sat is False and env == {}",
            "sat, env = solve_dpll_sat(3, [[1], [1, 2], [-1, -2, 3]]); assert sat and env[1] is True and env[3] is True",
        ],
        (
            "1. Simplify CNF under partial `env`: drop satisfied clauses and strip falsified literals from remaining clauses, failing fast on empty clause `[]`.\n"
            "2. Unit & Pure-Literal invariant: repeatedly assign forced 1-literal clauses `(unit propagation)` AND single-polarity literals `(pure literal elimination)` until quiescence BEFORE branching `v = True / False` so exponential search shrinks drastically!\n"
            "3. Fill unconstrained variables safely to `True` on `clauses == []`.\n"
            "4. Complexity: O(2^V * |clauses|) worst-case."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def solve_dpll_sat(\n"
            "    num_vars: int, clauses: List[List[int]]\n"
            ") -> Tuple[bool, Dict[int, bool]]:\n"
            '    """Solve CNF SAT via DPLL with unit propagation and pure literal elimination."""\n'
            "    def simplify(cl_list: List[List[int]], lit: int) -> Tuple[bool, List[List[int]]]:\n"
            "        nxt: List[List[int]] = []\n"
            "        for cl in cl_list:\n"
            "            if lit in cl:\n"
            "                continue\n"
            "            red = [x for x in cl if x != -lit]\n"
            "            if not red:\n"
            "                return False, []\n"
            "            nxt.append(red)\n"
            "        return True, nxt\n"
            "    def dpll(cl_list: List[List[int]], env: Dict[int, bool]) -> Tuple[bool, Dict[int, bool]]:\n"
            "        cur_cl = cl_list\n"
            "        cur_env = dict(env)\n"
            "        while True:\n"
            "            if any(len(c) == 0 for c in cur_cl):\n"
            "                return False, {}\n"
            "            if not cur_cl:\n"
            "                for v in range(1, num_vars + 1):\n"
            "                    cur_env.setdefault(v, True)\n"
            "                return True, cur_env\n"
            "            units = [c[0] for c in cur_cl if len(c) == 1]\n"
            "            if units:\n"
            "                lit = units[0]\n"
            "                cur_env[abs(lit)] = lit > 0\n"
            "                ok, cur_cl = simplify(cur_cl, lit)\n"
            "                if not ok:\n"
            "                    return False, {}\n"
            "                continue\n"
            "            all_lits: Set[int] = {x for c in cur_cl for x in c}\n"
            "            pure = next((l for l in all_lits if -l not in all_lits), None)\n"
            "            if pure is not None:\n"
            "                cur_env[abs(pure)] = pure > 0\n"
            "                ok, cur_cl = simplify(cur_cl, pure)\n"
            "                if not ok:\n"
            "                    return False, {}\n"
            "                continue\n"
            "            break\n"
            "        pick = abs(cur_cl[0][0])\n"
            "        for val in (True, False):\n"
            "            lit = pick if val else -pick\n"
            "            nxt_env = dict(cur_env)\n"
            "            nxt_env[pick] = val\n"
            "            ok, nxt_cl = simplify(cur_cl, lit)\n"
            "            if ok:\n"
            "                sat, sol = dpll(nxt_cl, nxt_env)\n"
            "                if sat:\n"
            "                    return True, sol\n"
            "        return False, {}\n"
            "    return dpll(clauses, {})\n"
        ),
    ),
    _mk_p(
        "w3_prop_interval_arithmetic",
        "type_systems",
        "medium",
        "Sound Closed Interval Arithmetic (`+`, `-`, `*`, `/`, Zero-Div Guard) Abstract Domain",
        "Implement closed interval `Interval(lo: float, hi: float)` supporting `add`, `sub`, `mul` (`[min(ac,ad,bc,bd), max(...)]`), and `div` (raising `ZeroDivisionError` whenever `0.0` falls inside `[other.lo, other.hi]`) guaranteeing sound enclosure of every concrete evaluation!",
        "eval_interval_expr",
        "O(1) per operator and O(1) space",
        ["formal-methods", "interval-arithmetic", "abstract-interpretation"],
        [
            "assert eval_interval_expr((-2.0, 3.0), (-4.0, 5.0), 'mul') == (-12.0, 15.0)",
            "assert eval_interval_expr((2.0, 6.0), (1.0, 2.0), 'div') == (1.0, 6.0)",
            "assert eval_interval_expr((1.0, 4.0), (2.0, 3.0), 'sub') == (-2.0, 2.0)",
            "ok = False\ntry:\n    eval_interval_expr((1.0, 2.0), (-1.0, 1.0), 'div')\nexcept ZeroDivisionError:\n    ok = True\nassert ok",
            "assert eval_interval_expr((-5.0, -2.0), (1.0, 3.0), 'add') == (-4.0, 1.0)",
        ],
        (
            "1. Validate `lo <= hi` on input intervals.\n"
            "2. Sound enclosure invariant: for multiplication, evaluating ALL 4 endpoint products `(lo1*lo2, lo1*hi2, hi1*lo2, hi1*hi2)` handles sign flips accurately (`[-2, 3] * [-4, 5] -> [-12, 15]`); for division, invert `[1/hi2, 1/lo2]` ONLY after asserting `0` lies strictly outside `[lo2, hi2]`!\n"
            "3. Guard subtraction inversion (`[lo1 - hi2, hi1 - lo2]`).\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def eval_interval_expr(\n"
            "    a: Tuple[float, float], b: Tuple[float, float], op: str\n"
            ") -> Tuple[float, float]:\n"
            '    """Evaluate sound closed interval arithmetic (+, -, *, /) over [lo, hi] bounds."""\n'
            "    al, ah = a\n"
            "    bl, bh = b\n"
            "    if op == 'add':\n"
            "        return al + bl, ah + bh\n"
            "    if op == 'sub':\n"
            "        return al - bh, ah - bl\n"
            "    if op == 'mul':\n"
            "        ps = (al * bl, al * bh, ah * bl, ah * bh)\n"
            "        return min(ps), max(ps)\n"
            "    if op == 'div':\n"
            "        if bl <= 0.0 <= bh:\n"
            "            raise ZeroDivisionError('divisor interval contains zero')\n"
            "        inv_l, inv_h = 1.0 / bh, 1.0 / bl\n"
            "        ps = (al * inv_l, al * inv_h, ah * inv_l, ah * inv_h)\n"
            "        return round(min(ps), 6), round(max(ps), 6)\n"
            "    raise ValueError(f'unknown op {op}')\n"
        ),
    ),
    _mk_p(
        "w3_prop_quickcheck_list_shrink",
        "algorithms",
        "medium",
        "Hypothesis/QuickCheck Delta-Debugging List Counterexample Shrinker",
        "Given a failing test input `xs: list[int]` where `pred(xs) is True` (bug reproduces!), shrink `xs` down to a 1-minimal counterexample using binary-split delta debugging + element-shrinking toward `0` (`abs(v)` halving) so NO smaller subsequence or closer-to-zero integer still triggers `pred`.",
        "shrink_failing_list",
        "O(N log N * evals) delta debugging shrink",
        ["formal-methods", "property-testing", "delta-debugging", "shrinking"],
        [
            "res = shrink_failing_list([10, 2, 99, 5, 100, 7], lambda xs: sum(xs) >= 150 and len(xs) >= 2)\nassert len(res) == 2 and sum(res) == 150",
            "res = shrink_failing_list([4, 8, -3, 12], lambda xs: any(x < 0 for x in xs))\nassert res == [-1]",
            "res = shrink_failing_list([], lambda xs: True)\nassert res == []",
            "res = shrink_failing_list([1, 2, 3], lambda xs: False)\nassert res == [1, 2, 3]",
            "res = shrink_failing_list([5, 5, 5, 5], lambda xs: len(xs) >= 3)\nassert res == [0, 0, 0]",
        ],
        (
            "1. Verify `pred(xs)` triggers initially; return unchanged if not.\n"
            "2. 1-minimality shrinking invariant: alternate coarse-to-fine delta-debugging chunk removals (granularity `2 -> 4 -> ... -> N`) to minimize list length, THEN shrink each surviving element via binary search toward `0` (`0`, `v // 2`, `v - sign`) until a complete pass achieves zero further reductions!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(N * log(|max_val|)) predicate evaluations."
        ),
        (
            "from typing import Callable, List\n\n\n"
            "def shrink_failing_list(\n"
            "    xs: List[int], pred: Callable[[List[int]], bool]\n"
            ") -> List[int]:\n"
            '    """Delta-debug and element-shrink a counterexample list to a minimal failure."""\n'
            "    cur = list(xs)\n"
            "    if not cur or not pred(cur):\n"
            "        return cur\n"
            "    if pred([]):\n"
            "        return []\n"
            "    n_chunks = 2\n"
            "    while len(cur) > 1 and n_chunks <= len(cur):\n"
            "        step = max(1, len(cur) // n_chunks)\n"
            "        shrank = False\n"
            "        for i in range(0, len(cur), step):\n"
            "            cand = cur[:i] + cur[i + step :]\n"
            "            if pred(cand):\n"
            "                cur = cand\n"
            "                n_chunks = 2\n"
            "                shrank = True\n"
            "                break\n"
            "        if not shrank:\n"
            "            if n_chunks == len(cur):\n"
            "                break\n"
            "            n_chunks = min(len(cur), n_chunks * 2)\n"
            "    for idx in range(len(cur)):\n"
            "        v = cur[idx]\n"
            "        if v == 0:\n"
            "            continue\n"
            "        lo, hi = 0, abs(v)\n"
            "        sgn = 1 if v > 0 else -1\n"
            "        best = v\n"
            "        while lo <= hi:\n"
            "            mid = (lo + hi) >> 1\n"
            "            cand = list(cur)\n"
            "            cand[idx] = sgn * mid\n"
            "            if pred(cand):\n"
            "                best = sgn * mid\n"
            "                hi = mid - 1\n"
            "            else:\n"
            "                lo = mid + 1\n"
            "        cur[idx] = best\n"
            "    return cur\n"
        ),
    ),
    _mk_p(
        "w3_prop_ltl_trace_monitor",
        "algorithms",
        "medium",
        "Finite-Trace Linear Temporal Logic (LTL) Offline Property Verifier (`G`, `F`, `X`, `U`)",
        "Evaluate finite-trace LTL AST formulas (`('atom', p)`, `('not', a)`, `('and', a, b)`, `('or', a, b)`, `('X', a)`, `('F', a)`, `('G', a)`, `('U', a, b)`) at position `0` over state trace `trace: list[set[str]]`, returning `bool` (`X` weak/strong: `False` past end, `G` universal over `[t..T-1]`, `F` existential, `U` strong until).",
        "eval_ltl_trace",
        "O(|formula| * T^2) memoized trace check",
        ["formal-methods", "ltl", "temporal-logic", "model-checking"],
        [
            "tr = [{'req'}, {'wait'}, {'ack'}]\nassert eval_ltl_trace(tr, ('G', ('or', ('not', ('atom', 'req')), ('F', ('atom', 'ack'))))) is True",
            "tr = [{'a'}, {'a'}, {'b'}]\nassert eval_ltl_trace(tr, ('U', ('atom', 'a'), ('atom', 'b'))) is True",
            "tr = [{'a'}, {'c'}, {'b'}]\nassert eval_ltl_trace(tr, ('U', ('atom', 'a'), ('atom', 'b'))) is False",
            "tr = [{'x'}]\nassert eval_ltl_trace(tr, ('X', ('atom', 'x'))) is False",
            "assert eval_ltl_trace([], ('G', ('atom', 'a'))) is True and eval_ltl_trace([], ('F', ('atom', 'a'))) is False",
        ],
        (
            "1. Evaluate `sat(node, t)` with `(id(node), t)` memoization across `0 <= t < len(trace)`.\n"
            "2. Finite-trace semantics invariant: `('G', p)` holds vacuously at EOF (`all(sat(p, k) for k >= t)`), `('F', p)` requires an actual witness `k >= t`, strong `('U', p, q)` requires some `k >= t` satisfying `q` with `p` holding strictly for every `t <= j < k`, and strong `('X', p)` requires `t + 1 < T`!\n"
            "3. Handle empty traces cleanly.\n"
            "4. Complexity: O(|formula| * T^2) time."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def eval_ltl_trace(trace: List[Set[str]], formula: Tuple[Any, ...]) -> bool:\n"
            '    """Evaluate finite-trace LTL formula (atom, not, and, or, X, F, G, U) at t=0."""\n'
            "    n = len(trace)\n"
            "    memo: Dict[Tuple[int, int], bool] = {}\n"
            "    def sat(f: Tuple[Any, ...], t: int) -> bool:\n"
            "        key = (id(f), t)\n"
            "        if key in memo:\n"
            "            return memo[key]\n"
            "        op = f[0]\n"
            "        if op == 'atom':\n"
            "            ans = t < n and f[1] in trace[t]\n"
            "        elif op == 'not':\n"
            "            ans = not sat(f[1], t)\n"
            "        elif op == 'and':\n"
            "            ans = sat(f[1], t) and sat(f[2], t)\n"
            "        elif op == 'or':\n"
            "            ans = sat(f[1], t) or sat(f[2], t)\n"
            "        elif op == 'X':\n"
            "            ans = (t + 1 < n) and sat(f[1], t + 1)\n"
            "        elif op == 'F':\n"
            "            ans = any(sat(f[1], k) for k in range(t, n))\n"
            "        elif op == 'G':\n"
            "            ans = all(sat(f[1], k) for k in range(t, n))\n"
            "        elif op == 'U':\n"
            "            ans = False\n"
            "            for k in range(t, n):\n"
            "                if sat(f[2], k):\n"
            "                    ans = True\n"
            "                    break\n"
            "                if not sat(f[1], k):\n"
            "                    break\n"
            "        else:\n"
            "            raise ValueError(f'unknown LTL op {op}')\n"
            "        memo[key] = ans\n"
            "        return ans\n"
            "    return sat(formula, 0)\n"
        ),
    ),
    _mk_p(
        "w3_prop_fsm_deadlock_reachability",
        "graphs",
        "medium",
        "Finite State Machine Reachability, Deadlock & Unreachable-State Model Checker",
        "Given transition relation `transitions: dict[str, list[tuple[str, str]]]` (`state -> [(event, next_state)]`), `init_state: str`, `all_states: set[str]`, and `terminal_states: set[str]`, run BFS from `init_state` returning `(reachable_sorted, unreachable_sorted, deadlock_states_sorted)` where deadlocks are reachable non-terminal states with zero outgoing transitions!",
        "audit_fsm_model",
        "O(V + E + V log V) BFS model check",
        ["formal-methods", "fsm", "model-checking", "deadlock"],
        [
            "trans = {'INIT': [('go', 'RUN')], 'RUN': [('err', 'STUCK'), ('done', 'END')], 'STUCK': [], 'END': [], 'ORPHAN': [('go', 'INIT')]}\nassert audit_fsm_model(trans, 'INIT', {'INIT', 'RUN', 'STUCK', 'END', 'ORPHAN'}, {'END'}) == (['END', 'INIT', 'RUN', 'STUCK'], ['ORPHAN'], ['STUCK'])",
            "assert audit_fsm_model({'A': [('t', 'A')]}, 'A', {'A'}, set()) == (['A'], [], [])",
            "assert audit_fsm_model({}, 'S0', {'S0'}, {'S0'}) == (['S0'], [], [])",
            "assert audit_fsm_model({}, 'S0', {'S0'}, set()) == (['S0'], [], ['S0'])",
            "assert audit_fsm_model({'A': [('x', 'B')]}, 'A', {'A', 'B'}, {'B'}) == (['A', 'B'], [], [])",
        ],
        (
            "1. Execute BFS starting strictly from `{init_state}` over outgoing `transitions`.\n"
            "2. Liveness & deadlock invariant: distinguish intentional absorbing states (`terminal_states`) from accidental sink deadlocks (`state in reachable and state not in terminal_states and not transitions.get(state)`), while catching unreachable dead states outside BFS!\n"
            "3. Sort all three diagnostic lists cleanly.\n"
            "4. Complexity: O(V + E + V log V) time."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def audit_fsm_model(\n"
            "    transitions: Dict[str, List[Tuple[str, str]]],\n"
            "    init_state: str,\n"
            "    all_states: Set[str],\n"
            "    terminal_states: Set[str],\n"
            ") -> Tuple[List[str], List[str], List[str]]:\n"
            '    """Model-check FSM reachable states, unreachable dead states, and sink deadlocks."""\n'
            "    reach: Set[str] = {init_state}\n"
            "    q = deque([init_state])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for _ev, v in transitions.get(u, ()):\n"
            "            if v not in reach:\n"
            "                reach.add(v)\n"
            "                q.append(v)\n"
            "    unreach = sorted(all_states - reach)\n"
            "    deadlocks = sorted(s for s in reach if s not in terminal_states and not transitions.get(s))\n"
            "    return sorted(reach), unreach, deadlocks\n"
        ),
    ),
    _mk_p(
        "w3_prop_sort_oracle_verifier",
        "algorithms",
        "easy",
        "Sorting Property-Test Oracle Verifier (`Permutation`, `Monotonicity`, `Stability`)",
        "Verify whether candidate sorter output `actual: list[tuple[int, str]]` is a valid STABLE ascending sort by `key = x[0]` of `original: list[tuple[int, str]]` checking: (1) exact multiset permutation equality, (2) non-decreasing keys, AND (3) stability (relative order of equal-key items preserved!), returning `(ok, violated_property)`.",
        "verify_stable_sort_properties",
        "O(N log N) or O(N) exact property check",
        ["formal-methods", "property-testing", "sorting", "stability"],
        [
            "orig = [(2, 'a'), (1, 'x'), (2, 'b'), (1, 'y')]\nassert verify_stable_sort_properties(orig, [(1, 'x'), (1, 'y'), (2, 'a'), (2, 'b')]) == (True, 'ok')",
            "orig = [(2, 'a'), (1, 'x'), (2, 'b')]\nassert verify_stable_sort_properties(orig, [(1, 'x'), (2, 'b'), (2, 'a')]) == (False, 'stability')",
            "assert verify_stable_sort_properties([(1, 'a'), (2, 'b')], [(2, 'b'), (1, 'a')]) == (False, 'order')",
            "assert verify_stable_sort_properties([(1, 'a')], [(1, 'a'), (1, 'a')]) == (False, 'permutation')",
            "assert verify_stable_sort_properties([], []) == (True, 'ok')",
        ],
        (
            "1. Check multiset equality first via `Counter(original) == Counter(actual)`.\n"
            "2. Order & stability invariant: check `actual[i][0] <= actual[i+1][0]` for monotonicity, then group consecutive elements in `original` and `actual` by key `k` asserting `orig_by_key[k] == actual_by_key[k]` to catch unstable swaps on duplicate keys like `(2,'b')` before `(2,'a')`!\n"
            "3. Guard empty lists cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from collections import Counter, defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def verify_stable_sort_properties(\n"
            "    original: List[Tuple[int, str]], actual: List[Tuple[int, str]]\n"
            ") -> Tuple[bool, str]:\n"
            '    """Verify permutation, non-decreasing order, and tie-order stability properties."""\n'
            "    if Counter(original) != Counter(actual):\n"
            "        return False, 'permutation'\n"
            "    if any(actual[i][0] > actual[i + 1][0] for i in range(len(actual) - 1)):\n"
            "        return False, 'order'\n"
            "    g_orig: Dict[int, List[str]] = defaultdict(list)\n"
            "    g_act: Dict[int, List[str]] = defaultdict(list)\n"
            "    for k, v in original:\n"
            "        g_orig[k].append(v)\n"
            "    for k, v in actual:\n"
            "        g_act[k].append(v)\n"
            "    if g_orig != g_act:\n"
            "        return False, 'stability'\n"
            "    return True, 'ok'\n"
        ),
    ),
    _mk_p(
        "w3_prop_hoare_loop_invariant_audit",
        "algorithms",
        "easy",
        "Deterministic PRNG Fuzz Harness Checking Arbitrary Monoid Associativity & Identity",
        "Implement a seeded LCG fuzz harness `fuzz_monoid_axioms(op, identity, elems, seed=7, trials=50) -> tuple[bool, tuple | None]` testing left/right identity (`op(e, x) == x == op(x, e)`) across all `elems` AND associativity `op(op(a, b), c) == op(a, op(b, c))` across deterministic PRNG triples, returning the first counterexample triple on failure!",
        "fuzz_monoid_axioms",
        "O(E + trials) property checks and O(1) space",
        ["formal-methods", "fuzzing", "monoid", "property-testing"],
        [
            "assert fuzz_monoid_axioms(lambda a, b: a + b, 0, [-3, 0, 5, 9]) == (True, None)",
            "ok, cex = fuzz_monoid_axioms(lambda a, b: a - b, 0, [1, 2, 3]); assert ok is False and cex is not None",
            "assert fuzz_monoid_axioms(lambda a, b: max(a, b), -10**9, [-5, 0, 4]) == (True, None)",
            "ok, cex = fuzz_monoid_axioms(lambda a, b: a + b, 1, [2, 3]); assert ok is False and cex == ('identity', 2)",
            "assert fuzz_monoid_axioms(lambda a, b: a + b, 0, []) == (True, None)",
        ],
        (
            "1. Exhaustively check `op(identity, x) == x` and `op(x, identity) == x` for every element in `elems`.\n"
            "2. Counterexample-preserving fuzz invariant: sample `(a, b, c)` triples deterministically using `random.Random(seed)` (`O(trials)`) evaluating `op(op(a, b), c) != op(a, op(b, c))` and returning exact failing triple `(a, b, c)` immediately!\n"
            "3. Guard empty element domains cleanly.\n"
            "4. Complexity: O(|elems| + trials) checks."
        ),
        (
            "import random\n"
            "from typing import Any, Callable, List, Optional, Tuple\n\n\n"
            "def fuzz_monoid_axioms(\n"
            "    op: Callable[[Any, Any], Any],\n"
            "    identity: Any,\n"
            "    elems: List[Any],\n"
            "    seed: int = 7,\n"
            "    trials: int = 50,\n"
            ") -> Tuple[bool, Optional[Tuple[Any, ...]]]:\n"
            '    """Fuzz identity and associativity monoid axioms returning first counterexample."""\n'
            "    if not elems:\n"
            "        return True, None\n"
            "    for x in elems:\n"
            "        if op(identity, x) != x or op(x, identity) != x:\n"
            "            return False, ('identity', x)\n"
            "    rng = random.Random(seed)\n"
            "    for _ in range(trials):\n"
            "        a, b, c = rng.choice(elems), rng.choice(elems), rng.choice(elems)\n"
            "        if op(op(a, b), c) != op(a, op(b, c)):\n"
            "            return False, (a, b, c)\n"
            "    return True, None\n"
        ),
    ),
    _mk_p(
        "w3_prop_petri_net_coverability",
        "graphs",
        "medium",
        "Petri Net Bounded Firing Reachability & Target Marking Checker (`BFS`)",
        "Given transitions `[(inputs: dict[str, int], outputs: dict[str, int])]` and initial token marking `init_marking: dict[str, int]`, run state-space BFS up to `max_states` checking whether `target_marking` is reachable (`M >= inputs` fires `M' = M - inputs + outputs`), returning `(reachable_bool, min_steps_or_neg1)`.",
        "petri_net_reachable",
        "O(S * T) BFS state exploration",
        ["formal-methods", "petri-net", "bfs", "reachability"],
        [
            "tr = [({'A': 2}, {'B': 1}), ({'B': 1, 'C': 1}, {'DONE': 1})]\nassert petri_net_reachable(tr, {'A': 2, 'C': 1}, {'DONE': 1}) == (True, 2)",
            "tr = [({'A': 2}, {'B': 1})]\nassert petri_net_reachable(tr, {'A': 1}, {'B': 1}) == (False, -1)",
            "assert petri_net_reachable([], {'X': 1}, {'X': 1}) == (True, 0)",
            "tr = [({'A': 1}, {'A': 1, 'B': 1})]\nassert petri_net_reachable(tr, {'A': 1}, {'A': 1, 'B': 2}, max_states=100) == (True, 2)",
            "assert petri_net_reachable([], {}, {'A': 1}) == (False, -1)",
        ],
        (
            "1. Canonicalize zero-token entries out of marking tuples (`tuple(sorted((p, c) for p, c in m.items() if c > 0))`) so equivalent markings deduplicate in `visited`.\n"
            "2. Token-conservation & bounded-BFS invariant: fire transition `t` whenever `all(cur.get(p, 0) >= req ...)`, computing exact next marking `cur - inputs + outputs`, halting immediately on `target` match or capping search cleanly at `max_states` to stay decidable on unbounded nets!\n"
            "3. Guard `init == target` returning `(True, 0)`.\n"
            "4. Complexity: O(max_states * |transitions|) time."
        ),
        (
            "from collections import Counter, deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def petri_net_reachable(\n"
            "    transitions: List[Tuple[Dict[str, int], Dict[str, int]]],\n"
            "    init_marking: Dict[str, int],\n"
            "    target_marking: Dict[str, int],\n"
            "    max_states: int = 2000,\n"
            ") -> Tuple[bool, int]:\n"
            '    """Explore Petri net firing graph via bounded BFS to check target marking reachability."""\n'
            "    def norm(m: Dict[str, int]) -> Tuple[Tuple[str, int], ...]:\n"
            "        return tuple(sorted((k, v) for k, v in m.items() if v > 0))\n"
            "    s0 = norm(init_marking)\n"
            "    tgt = norm(target_marking)\n"
            "    if s0 == tgt:\n"
            "        return True, 0\n"
            "    seen: Set[Tuple[Tuple[str, int], ...]] = {s0}\n"
            "    q = deque([(s0, 0)])\n"
            "    while q and len(seen) < max_states:\n"
            "        cur_t, steps = q.popleft()\n"
            "        cur = Counter(dict(cur_t))\n"
            "        for ins, outs in transitions:\n"
            "            if all(cur.get(p, 0) >= req for p, req in ins.items()):\n"
            "                nxt = cur.copy()\n"
            "                for p, req in ins.items():\n"
            "                    nxt[p] -= req\n"
            "                for p, add in outs.items():\n"
            "                    nxt[p] += add\n"
            "                nt = norm(nxt)\n"
            "                if nt == tgt:\n"
            "                    return True, steps + 1\n"
            "                if nt not in seen:\n"
            "                    seen.add(nt)\n"
            "                    q.append((nt, steps + 1))\n"
            "    return False, -1\n"
        ),
    ),
]
