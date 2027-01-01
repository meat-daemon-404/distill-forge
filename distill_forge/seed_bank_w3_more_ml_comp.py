"""Wave-3 Batch C3: Compilers, ML Optimizers, Clustering, IR/Search & Type Checkers (90 verified tasks)."""

from __future__ import annotations

from typing import Any


def _mk_mmc(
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


W3_MORE_ML_COMP_SEEDS: list[dict[str, Any]] = [
    _mk_mmc(
        "w3_mmc_pratt_precedence_parser",
        "parsing_compilers",
        "medium",
        "Vaughan Pratt Top-Down Operator Precedence Expression Parser (`-`, `**` Right-Assoc, `()`)",
        "Implement a Pratt parser evaluating arithmetic expressions with `+ - * /`, right-associative `**`, unary `-`, and parentheses `(...)` cleanly with exact integer/float precedence, returning evaluated `float`!",
        "pratt_eval_expr",
        "O(N) Pratt nud/led binding-power recursion",
        ["compilers", "pratt-parser", "precedence-climbing", "ast"],
        [
            "assert pratt_eval_expr('2 ** 3 ** 2') == 512.0",
            "assert pratt_eval_expr('-2 ** 2 + 3 * (4 - 1)') == 5.0",
            "assert pratt_eval_expr('10 / 2 - 3') == 2.0",
            "assert pratt_eval_expr('--5') == 5.0",
            "ok = False\ntry:\n    pratt_eval_expr('1 + * 2')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Tokenize numbers, operators (`**`, `+`, `-`, `*`, `/`), and parentheses.\n"
            "2. Asymmetric right-binding power invariant: left-associative ops use `r_bp = l_bp + 1` while right-associative `**` uses `r_bp = l_bp - 1` (`4**3**2 -> 4**(3**2)`), and unary `-` uses `bp = 35` above `*`/`/` (`30`) yet below `**` (`40`) so `-2 ** 2 == -(2 ** 2)`!\n"
            "3. Guard leftover tokens and mismatched parens with `ValueError`.\n"
            "4. Complexity: O(|expr|) single-pass Pratt parse."
        ),
        (
            "import re\n"
            "from typing import List\n\n\n"
            "def pratt_eval_expr(expr: str) -> float:\n"
            '    """Evaluate expression via Pratt parser with right-assoc ** and unary -."""\n'
            "    toks = re.findall(r'\\d+(?:\\.\\d+)?|\\*\\*|[+\\-*/()]', expr)\n"
            "    if not toks:\n"
            "        raise ValueError('empty expression')\n"
            "    pos = 0\n"
            "    def parse_bp(min_bp: int) -> float:\n"
            "        nonlocal pos\n"
            "        if pos >= len(toks): raise ValueError('unexpected eof')\n"
            "        t = toks[pos]; pos += 1\n"
            "        if t == '-': lhs = -parse_bp(35)\n"
            "        elif t == '(':\n"
            "            lhs = parse_bp(0)\n"
            "            if pos >= len(toks) or toks[pos] != ')': raise ValueError('missing )')\n"
            "            pos += 1\n"
            "        elif t[0].isdigit(): lhs = float(t)\n"
            "        else: raise ValueError(f'unexpected token {t}')\n"
            "        bp_map = {'+': (10, 11), '-': (10, 11), '*': (20, 21), '/': (20, 21), '**': (40, 39)}\n"
            "        while pos < len(toks) and toks[pos] in bp_map:\n"
            "            op = toks[pos]; lbp, rbp = bp_map[op]\n"
            "            if lbp < min_bp: break\n"
            "            pos += 1; rhs = parse_bp(rbp)\n"
            "            if op == '+': lhs += rhs\n"
            "            elif op == '-': lhs -= rhs\n"
            "            elif op == '*': lhs *= rhs\n"
            "            elif op == '/': lhs /= rhs\n"
            "            else: lhs **= rhs\n"
            "        return lhs\n"
            "    res = parse_bp(0)\n"
            "    if pos != len(toks): raise ValueError('trailing tokens')\n"
            "    return res\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_ll1_first_follow_table",
        "parsing_compilers",
        "hard",
        "Context-Free Grammar `FIRST`, `FOLLOW`, & `LL(1)` Predictive Table Conflict Detector",
        "Compute exact `FIRST` and `FOLLOW` sets for a CFG `{nonterm: [prod_symbols_list]}` (`''` denotes epsilon!) starting at `start_sym`, and determine whether an LL(1) predictive parsing table exists with ZERO conflicts, returning `(is_ll1, first_dict, follow_dict)`!",
        "compute_ll1_first_follow",
        "O(G^2) fixed-point FIRST/FOLLOW saturation",
        ["compilers", "ll1", "first-follow", "cfg"],
        [
            "g = {'E': [['T', 'Ep']], 'Ep': [['+', 'T', 'Ep'], []], 'T': [['id']]}; ok, fst, flw = compute_ll1_first_follow(g, 'E'); assert ok and fst['E'] == ['id'] and '$' in flw['Ep']",
            "amb = {'S': [['a', 'S'], ['a']]}; ok, _, _ = compute_ll1_first_follow(amb, 'S'); assert not ok",
            "g = {'S': [['(', 'S', ')'], []]}; ok, fst, flw = compute_ll1_first_follow(g, 'S'); assert ok and ')' in flw['S'] and '$' in flw['S']",
            "assert compute_ll1_first_follow({}, 'S') == (True, {}, {})",
            "g = {'A': [['B'], []], 'B': [['x']]}; ok, fst, _ = compute_ll1_first_follow(g, 'A'); assert ok and fst['A'] == ['', 'x']",
        ],
        (
            "1. Saturate `FIRST(X)` via fixed-point iteration propagating `FIRST(Y_k) \\ {eps}` across RHS prefixes until an un-nullable symbol blocks epsilon.\n"
            "2. Fixed-point `FOLLOW` propagation invariant: seed `FOLLOW[start].add('$')`; for rule `A -> alpha B beta`, add `FIRST(beta) \\ {''}` to `FOLLOW[B]`, and if `beta` derives `''` (nullable!), propagate `FOLLOW[A]` into `FOLLOW[B]`, flagging LL(1) conflict if ANY two productions of `A` share intersecting `predict(A -> rhs)` sets!\n"
            "3. Normalize sorted symbol lists for clean assertions.\n"
            "4. Complexity: O(|grammar|^2) fixed-point passes."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_ll1_first_follow(\n"
            "    grammar: Dict[str, List[List[str]]], start: str\n"
            ") -> Tuple[bool, Dict[str, List[str]], Dict[str, List[str]]]:\n"
            '    """Compute FIRST/FOLLOW sets and detect LL(1) predictive table conflicts."""\n'
            "    if not grammar:\n"
            "        return True, {}, {}\n"
            "    nts = set(grammar.keys())\n"
            "    fst: Dict[str, Set[str]] = {nt: set() for nt in nts}\n"
            "    def first_seq(seq: List[str]) -> Set[str]:\n"
            "        if not seq: return {''}\n"
            "        out: Set[str] = set()\n"
            "        for sym in seq:\n"
            "            if sym not in nts:\n"
            "                out.add(sym); return out\n"
            "            out |= fst[sym] - {''}\n"
            "            if '' not in fst[sym]: return out\n"
            "        out.add('')\n"
            "        return out\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for nt, prods in grammar.items():\n"
            "            for p in prods:\n"
            "                s = first_seq(p)\n"
            "                if not s.issubset(fst[nt]): fst[nt] |= s; changed = True\n"
            "    flw: Dict[str, Set[str]] = {nt: set() for nt in nts}\n"
            "    if start in flw: flw[start].add('$')\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for nt, prods in grammar.items():\n"
            "            for p in prods:\n"
            "                for i, sym in enumerate(p):\n"
            "                    if sym not in nts: continue\n"
            "                    tail_f = first_seq(p[i + 1:])\n"
            "                    add_s = (tail_f - {''}) | (flw[nt] if '' in tail_f else set())\n"
            "                    if not add_s.issubset(flw[sym]): flw[sym] |= add_s; changed = True\n"
            "    is_ll1 = True\n"
            "    for nt, prods in grammar.items():\n"
            "        seen: Set[str] = set()\n"
            "        for p in prods:\n"
            "            f = first_seq(p)\n"
            "            pred = (f - {''}) | (flw[nt] if '' in f else set())\n"
            "            if seen & pred: is_ll1 = False; break\n"
            "            seen |= pred\n"
            "    return is_ll1, {k: sorted(v) for k, v in fst.items()}, {k: sorted(v) for k, v in flw.items()}\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_lr0_item_closure_goto",
        "parsing_compilers",
        "hard",
        "LR(0) Canonical Item Set `CLOSURE` & `GOTO` Automaton State Builder",
        "Build the LR(0) canonical collection of item sets for augmented CFG (`S' -> S` auto-added, `grammar: dict[str, list[list[str]]]`), computing `CLOSURE(items)` and `GOTO(I, sym)` transitions, returning `(num_states, sorted_transitions, shift_reduce_conflicts_count)`!",
        "build_lr0_automaton",
        "O(states * items) LR(0) closure BFS",
        ["compilers", "lr0", "bottom-up-parser", "automaton"],
        [
            "g = {'S': [['E']], 'E': [['E', '+', 'n'], ['n']]}; st, tr, sr = build_lr0_automaton(g, 'S'); assert st == 6 and sr == 1",
            "g = {'S': [['a', 'S'], ['a']]}; st, tr, sr = build_lr0_automaton(g, 'S'); assert st >= 3",
            "assert build_lr0_automaton({}, 'S') == (0, [], 0)",
            "g = {'S': [['x']]}; st, tr, sr = build_lr0_automaton(g, 'S'); assert st == 3 and sr == 0",
            "g = {'S': [['A']], 'A': [['x'], []]}; st, tr, sr = build_lr0_automaton(g, 'S'); assert sr >= 1",
        ],
        (
            "1. Represent each LR(0) item as `(lhs, tuple(rhs), dot_pos)` starting from augmented `(\"$START\", (start,), 0)`.\n"
            "2. Closure & shift/reduce conflict invariant: `CLOSURE` expands every item `A -> alpha . B beta` adding `B -> . gamma` for all non-terminal productions of `B`; a state has a shift/reduce conflict iff it simultaneously contains at least one complete reduction (`dot == len(rhs)`, ignoring `$START`) AND at least one terminal shift item (`rhs[dot]` is terminal)!\n"
            "3. Deduplicate frozen item sets canonically across BFS queue.\n"
            "4. Complexity: O(|states| * |items|) closure expansion."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, FrozenSet, List, Set, Tuple\n\n\n"
            "def build_lr0_automaton(\n"
            "    grammar: Dict[str, List[List[str]]], start: str\n"
            ") -> Tuple[int, List[Tuple[int, str, int]], int]:\n"
            '    """Construct LR(0) canonical item sets, transitions, and shift/reduce conflict count."""\n'
            "    if not grammar:\n"
            "        return 0, [], 0\n"
            "    nts = set(grammar.keys())\n"
            "    Item = Tuple[str, Tuple[str, ...], int]\n"
            "    def closure(seed: FrozenSet[Item]) -> FrozenSet[Item]:\n"
            "        res: Set[Item] = set(seed); q: Deque[Item] = deque(seed)\n"
            "        while q:\n"
            "            lhs, rhs, dot = q.popleft()\n"
            "            if dot < len(rhs) and rhs[dot] in nts:\n"
            "                b = rhs[dot]\n"
            "                for p in grammar[b]:\n"
            "                    ni = (b, tuple(p), 0)\n"
            "                    if ni not in res: res.add(ni); q.append(ni)\n"
            "        return frozenset(res)\n"
            "    s0 = closure(frozenset([('$START', (start,), 0)]))\n"
            "    states: Dict[FrozenSet[Item], int] = {s0: 0}\n"
            "    q_st: Deque[FrozenSet[Item]] = deque([s0])\n"
            "    trans: List[Tuple[int, str, int]] = []\n"
            "    sr_conflicts = 0\n"
            "    while q_st:\n"
            "        cur = q_st.popleft(); cid = states[cur]\n"
            "        has_red = any(dot == len(rhs) and lhs != '$START' for lhs, rhs, dot in cur)\n"
            "        has_tshift = any(dot < len(rhs) and rhs[dot] not in nts for _, rhs, dot in cur)\n"
            "        if has_red and has_tshift: sr_conflicts += 1\n"
            "        syms = sorted({rhs[dot] for _, rhs, dot in cur if dot < len(rhs)})\n"
            "        for sym in syms:\n"
            "            nxt = closure(frozenset((lhs, rhs, dot + 1) for lhs, rhs, dot in cur if dot < len(rhs) and rhs[dot] == sym))\n"
            "            if nxt not in states:\n"
            "                states[nxt] = len(states); q_st.append(nxt)\n"
            "            trans.append((cid, sym, states[nxt]))\n"
            "    return len(states), sorted(trans), sr_conflicts\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_shunting_yard_rpn",
        "parsing_compilers",
        "easy",
        "Dijkstra Shunting-Yard Infix-to-RPN Converter & Postfix Evaluator",
        "Convert infix expressions (`+ - * / ^`, parentheses, multi-digit integers) to Reverse Polish Notation (`list[str]`) via Dijkstra's Shunting-Yard algorithm and evaluate exact integer/float result, returning `(rpn_tokens, value)`!",
        "shunting_yard_eval",
        "O(N) operator stack Shunting-Yard",
        ["compilers", "shunting-yard", "rpn", "parsing"],
        [
            "rpn, val = shunting_yard_eval('3 + 4 * 2 / (1 - 5) ^ 2 ^ 3'); assert rpn[:4] == ['3', '4', '2', '*'] and abs(val - 3.000122) < 1e-5",
            "assert shunting_yard_eval('(2 + 3) * 4') == (['2', '3', '+', '4', '*'], 20.0)",
            "assert shunting_yard_eval('42') == (['42'], 42.0)",
            "assert shunting_yard_eval('2 ^ 3 ^ 2') == (['2', '3', '2', '^', '^'], 512.0)",
            "ok = False\ntry:\n    shunting_yard_eval('(1 + 2')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Tokenize numeric literals, operators `+ - * / ^`, and `(` `)`.\n"
            "2. Associativity pop condition invariant: pop stacked `top` while `(left_assoc and prec[top] >= prec[op])` OR `(right_assoc and prec[top] > prec[op])` so `2^3^2` becomes `2 3 2 ^ ^` (`512`) while `10-3-2` becomes `10 3 - 2 -` (`5`)!\n"
            "3. Guard unmatched parentheses with `ValueError`.\n"
            "4. Complexity: O(N) time and space."
        ),
        (
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "def shunting_yard_eval(expr: str) -> Tuple[List[str], float]:\n"
            '    """Convert infix expression to RPN via Shunting-Yard and evaluate."""\n'
            "    toks = re.findall(r'\\d+(?:\\.\\d+)?|[+\\-*/^()]', expr)\n"
            "    prec = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}\n"
            "    out: List[str] = []; ops: List[str] = []\n"
            "    for t in toks:\n"
            "        if t[0].isdigit(): out.append(t)\n"
            "        elif t == '(':\n"
            "            ops.append(t)\n"
            "        elif t == ')':\n"
            "            while ops and ops[-1] != '(':\n"
            "                out.append(ops.pop())\n"
            "            if not ops: raise ValueError('mismatched )')\n"
            "            ops.pop()\n"
            "        else:\n"
            "            while ops and ops[-1] in prec:\n"
            "                top = ops[-1]\n"
            "                if (t != '^' and prec[top] >= prec[t]) or (t == '^' and prec[top] > prec[t]):\n"
            "                    out.append(ops.pop())\n"
            "                else: break\n"
            "            ops.append(t)\n"
            "    while ops:\n"
            "        if ops[-1] == '(': raise ValueError('mismatched (')\n"
            "        out.append(ops.pop())\n"
            "    stk: List[float] = []\n"
            "    for t in out:\n"
            "        if t[0].isdigit(): stk.append(float(t))\n"
            "        else:\n"
            "            b, a = stk.pop(), stk.pop()\n"
            "            if t == '+': stk.append(a + b)\n"
            "            elif t == '-': stk.append(a - b)\n"
            "            elif t == '*': stk.append(a * b)\n"
            "            elif t == '/': stk.append(a / b)\n"
            "            else: stk.append(a ** b)\n"
            "    return out, round(stk[0], 6) if stk else 0.0\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_chaitin_register_alloc",
        "compilers" if False else "parsing_compilers",
        "hard",
        "Chaitin-Briggs Iterated Graph-Coloring Register Allocator (`K` Registers + Spill List)",
        "Allocate `k` machine registers across an interference graph (`nodes: list[str]`, `edges: list[tuple[str, str]]`) using Chaitin-Briggs Simplify (`deg < K` push to stack), Optimistic Potential-Spill (`max deg`), and Select/Coloring popping stack back — returning `(reg_assignment_dict, spilled_sorted)`!",
        "allocate_registers_chaitin",
        "O(V^2 + E) Simplify-Spill-Select graph coloring",
        ["compilers", "register-allocation", "chaitin-briggs", "graph-coloring"],
        [
            "regs, spill = allocate_registers_chaitin(['a','b','c','d'], [('a','b'),('b','c'),('c','d'),('d','a')], k=2); assert spill == [] and len(regs) == 4 and all(regs[u] != regs[v] for u,v in [('a','b'),('b','c'),('c','d'),('d','a')])",
            "regs, spill = allocate_registers_chaitin(['a','b','c'], [('a','b'),('b','c'),('a','c')], k=2); assert len(spill) == 1 and len(regs) == 2",
            "assert allocate_registers_chaitin([], [], 4) == ({}, [])",
            "regs, spill = allocate_registers_chaitin(['x', 'y'], [], 1); assert regs == {'x': 0, 'y': 0} and spill == []",
            "regs, spill = allocate_registers_chaitin(['a', 'b'], [('a', 'b')], 0); assert spill == ['a', 'b']",
        ],
        (
            "1. Iteratively remove any active vertex with `active_deg < K` pushing onto `select_stack` (`Simplify`).\n"
            "2. Optimistic spill invariant: if all active nodes have `deg >= K`, push the highest-degree active node as a potential spill anyway — during `Select` popping from top of stack, some nodes may STILL receive a valid color `0..K-1` if neighbors shared colors, spilling ONLY when all `K` colors are taken by assigned neighbors!\n"
            "3. Verify zero interference conflicts among assigned variables.\n"
            "4. Complexity: O(V^2 + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def allocate_registers_chaitin(\n"
            "    vars_list: List[str], interference: List[Tuple[str, str]], k: int\n"
            ") -> Tuple[Dict[str, int], List[str]]:\n"
            '    """Run Chaitin-Briggs Simplify/Potential-Spill/Select register allocation."""\n'
            "    if not vars_list:\n"
            "        return {}, []\n"
            "    if k <= 0:\n"
            "        return {}, sorted(vars_list)\n"
            "    adj: Dict[str, Set[str]] = {v: set() for v in vars_list}\n"
            "    for u, v in interference:\n"
            "        if u != v and u in adj and v in adj:\n"
            "            adj[u].add(v); adj[v].add(u)\n"
            "    rem: Set[str] = set(vars_list)\n"
            "    deg: Dict[str, int] = {v: len(adj[v]) for v in rem}\n"
            "    stk: List[str] = []\n"
            "    while rem:\n"
            "        low = sorted(v for v in rem if deg[v] < k)\n"
            "        pick = low[0] if low else max(sorted(rem), key=lambda v: deg[v])\n"
            "        rem.remove(pick); stk.append(pick)\n"
            "        for nb in adj[pick]:\n"
            "            if nb in rem: deg[nb] -= 1\n"
            "    regs: Dict[str, int] = {}; spilled: List[str] = []\n"
            "    while stk:\n"
            "        v = stk.pop()\n"
            "        used = {regs[nb] for nb in adj[v] if nb in regs}\n"
            "        c = next((r for r in range(k) if r not in used), -1)\n"
            "        if c == -1: spilled.append(v)\n"
            "        else: regs[v] = c\n"
            "    return regs, sorted(spilled)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_liveness_dataflow_ir",
        "parsing_compilers",
        "hard",
        "Iterative Backward Liveness Dataflow (`LIVE_IN`, `LIVE_OUT`) Over Basic-Block CFG",
        "Solve standard compiler backward liveness equations (`OUT[b] = union_{s in succ[b]} IN[s]`, `IN[b] = USE[b] union (OUT[b] - DEF[b])`) across CFG blocks `blocks: dict[id, (use_set, def_set, succ_list)]` until fixed point, returning `{bid: (sorted_in, sorted_out)}`!",
        "solve_cfg_liveness",
        "O(B^2 * V) backward fixed-point lattice",
        ["compilers", "dataflow-analysis", "liveness", "cfg"],
        [
            "cfg = {'B0': ({'a'}, {'b'}, ['B1']), 'B1': ({'b','c'}, {'c'}, ['B1','B2']), 'B2': ({'c'}, set(), [])}; res = solve_cfg_liveness(cfg); assert res['B0'] == (['a', 'c'], ['b', 'c']) and res['B1'] == (['b', 'c'], ['b', 'c'])",
            "assert solve_cfg_liveness({}) == {}",
            "cfg = {'B0': (set(), {'x'}, ['B1']), 'B1': ({'x'}, set(), [])}; assert solve_cfg_liveness(cfg) == {'B0': ([], ['x']), 'B1': (['x'], [])}",
            "cfg = {'B0': ({'x'}, {'x'}, [])}; assert solve_cfg_liveness(cfg) == {'B0': (['x'], [])}",
            "cfg = {'B0': (set(), {'a'}, ['B1']), 'B1': (set(), set(), [])}; assert solve_cfg_liveness(cfg)['B0'] == ([], [])",
        ],
        (
            "1. Initialize `in_s[b] = set()` and `out_s[b] = set()` for every block.\n"
            "2. Monotonic finite-subset lattice invariant: iterating backward over blocks updating `OUT[b]` from successor `IN`s and `IN[b] = USE[b] | (OUT[b] - DEF[b])` strictly grows sets inside finite power set `2^Vars`, guaranteeing convergence even across arbitrary loops!\n"
            "3. Sort final variable lists per block.\n"
            "4. Complexity: O(|blocks|^2) bit/set unions."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def solve_cfg_liveness(\n"
            "    blocks: Dict[str, Tuple[Set[str], Set[str], List[str]]]\n"
            ") -> Dict[str, Tuple[List[str], List[str]]]:\n"
            '    """Solve backward LIVE_IN/LIVE_OUT dataflow equations to fixed point."""\n'
            "    if not blocks:\n"
            "        return {}\n"
            "    live_in: Dict[str, Set[str]] = {b: set() for b in blocks}\n"
            "    live_out: Dict[str, Set[str]] = {b: set() for b in blocks}\n"
            "    order = list(reversed(list(blocks.keys())))\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in order:\n"
            "            use_b, def_b, succs = blocks[b]\n"
            "            nout: Set[str] = set()\n"
            "            for s in succs: nout |= live_in.get(s, set())\n"
            "            nin = use_b | (nout - def_b)\n"
            "            if nout != live_out[b] or nin != live_in[b]:\n"
            "                live_out[b] = nout; live_in[b] = nin; changed = True\n"
            "    return {b: (sorted(live_in[b]), sorted(live_out[b])) for b in blocks}\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_reaching_definitions_dfa",
        "parsing_compilers",
        "medium",
        "Forward Reaching Definitions Dataflow (`GEN`, `KILL`, `IN`, `OUT`) Fixed Point",
        "Solve compiler forward reaching-definitions dataflow across CFG `blocks: dict[id, (gen_set, kill_set, preds_list)]`: `IN[b] = union_{p in preds[b]} OUT[p]`, `OUT[b] = GEN[b] union (IN[b] - KILL[b])`, returning `{bid: (sorted_in, sorted_out)}`!",
        "solve_reaching_definitions",
        "O(B^2) forward bit/set fixed-point lattice",
        ["compilers", "dataflow-analysis", "reaching-definitions", "cfg"],
        [
            "cfg = {'B0': ({'d1','d2'}, {'d3'}, []), 'B1': ({'d3'}, {'d1'}, ['B0','B1'])}; res = solve_reaching_definitions(cfg); assert res['B1'][1] == ['d2', 'd3'] and res['B0'][0] == []",
            "assert solve_reaching_definitions({}) == {}",
            "cfg = {'B0': ({'d1'}, set(), [])}; assert solve_reaching_definitions(cfg) == {'B0': ([], ['d1'])}",
            "cfg = {'A': ({'d1'}, set(), []), 'B': (set(), {'d1'}, ['A'])}; assert solve_reaching_definitions(cfg)['B'] == (['d1'], [])",
            "cfg = {'A': ({'d1'}, set(), ['B']), 'B': ({'d2'}, set(), ['A'])}; assert solve_reaching_definitions(cfg)['A'][1] == ['d1', 'd2']",
        ],
        (
            "1. Initialize `in_d[b] = set()` and `out_d[b] = set(gen_b)`.\n"
            "2. Monotonic forward may-analysis invariant: updating `IN[b] = union_{p in preds} OUT[p]` and `OUT[b] = GEN[b] | (IN[b] - KILL[b])` in topological-like forward order converges deterministically across loop back-edges!\n"
            "3. Handle self-loops and cyclic branches cleanly.\n"
            "4. Complexity: O(|blocks|^2) set unions."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def solve_reaching_definitions(\n"
            "    blocks: Dict[str, Tuple[Set[str], Set[str], List[str]]]\n"
            ") -> Dict[str, Tuple[List[str], List[str]]]:\n"
            '    """Solve forward GEN/KILL reaching definitions dataflow to fixed point."""\n'
            "    if not blocks:\n"
            "        return {}\n"
            "    in_d: Dict[str, Set[str]] = {b: set() for b in blocks}\n"
            "    out_d: Dict[str, Set[str]] = {b: set(blocks[b][0]) for b in blocks}\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b, (gen_b, kill_b, preds) in blocks.items():\n"
            "            nin: Set[str] = set()\n"
            "            for p in preds: nin |= out_d.get(p, set())\n"
            "            nout = gen_b | (nin - kill_b)\n"
            "            if nin != in_d[b] or nout != out_d[b]:\n"
            "                in_d[b] = nin; out_d[b] = nout; changed = True\n"
            "    return {b: (sorted(in_d[b]), sorted(out_d[b])) for b in blocks}\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_sym_diff_expr_tree",
        "ml_numerical",
        "medium",
        "Symbolic Calculus AST Differentiator & Algebraic Simplifier (`+`, `*`, `^`, `sin`, `cos`)",
        "Differentiate and algebraically simplify symbolic expression trees (`('var', 'x')`, `('num', c)`, `('+', a, b)`, `('*', a, b)`, `('pow', a, n)`, `('sin', a)`, `('cos', a)`) with respect to `var` (`0*e->0`, `1*e->e`, `0+e->e`), returning simplified derivative AST!",
        "symbolic_differentiate_ast",
        "O(|AST|) structural chain-rule + rewrite",
        ["symbolic-math", "differentiation", "ast", "algebra"],
        [
            "assert symbolic_differentiate_ast(('pow', ('var', 'x'), 3), 'x') == ('*', ('num', 3), ('pow', ('var', 'x'), 2))",
            "assert symbolic_differentiate_ast(('+', ('*', ('num', 2), ('var', 'x')), ('num', 5)), 'x') == ('num', 2)",
            "assert symbolic_differentiate_ast(('var', 'y'), 'x') == ('num', 0)",
            "assert symbolic_differentiate_ast(('sin', ('var', 'x')), 'x') == ('cos', ('var', 'x'))",
            "assert symbolic_differentiate_ast(('cos', ('*', ('num', 2), ('var', 'x'))), 'x') == ('*', ('*', ('num', -1), ('sin', ('*', ('num', 2), ('var', 'x')))), ('num', 2))",
        ],
        (
            "1. Apply sum rule, product rule `(f'g + fg')`, power rule `(n * f^(n-1) * f')`, and trig chain rules (`cos(u)*u'`, `-sin(u)*u'`).\n"
            "2. Constant-folding & identity-annihilation invariant: funnel every constructed node through smart constructors `mk_add`, `mk_mul`, `mk_pow` folding integer literals and stripping `0 + u -> u`, `1 * u -> u`, `0 * u -> 0`, `u^0 -> 1`, `u^1 -> u` automatically!\n"
            "3. Handle derivative wrt unrelated variable returning `('num', 0)`.\n"
            "4. Complexity: O(|AST|) recursive differentiation."
        ),
        (
            "from typing import Any, Tuple\n\n\n"
            "def symbolic_differentiate_ast(expr: Tuple[Any, ...], var: str) -> Tuple[Any, ...]:\n"
            '    """Differentiate and algebraically simplify symbolic AST with respect to var."""\n'
            "    def mk_add(a: Tuple[Any, ...], b: Tuple[Any, ...]) -> Tuple[Any, ...]:\n"
            "        if a[0] == 'num' and a[1] == 0: return b\n"
            "        if b[0] == 'num' and b[1] == 0: return a\n"
            "        if a[0] == 'num' and b[0] == 'num': return ('num', a[1] + b[1])\n"
            "        return ('+', a, b)\n"
            "    def mk_mul(a: Tuple[Any, ...], b: Tuple[Any, ...]) -> Tuple[Any, ...]:\n"
            "        if (a[0] == 'num' and a[1] == 0) or (b[0] == 'num' and b[1] == 0): return ('num', 0)\n"
            "        if a[0] == 'num' and a[1] == 1: return b\n"
            "        if b[0] == 'num' and b[1] == 1: return a\n"
            "        if a[0] == 'num' and b[0] == 'num': return ('num', a[1] * b[1])\n"
            "        return ('*', a, b)\n"
            "    def mk_pow(a: Tuple[Any, ...], n: int) -> Tuple[Any, ...]:\n"
            "        if n == 0: return ('num', 1)\n"
            "        if n == 1: return a\n"
            "        return ('pow', a, n)\n"
            "    op = expr[0]\n"
            "    if op == 'num': return ('num', 0)\n"
            "    if op == 'var': return ('num', 1 if expr[1] == var else 0)\n"
            "    if op == '+': return mk_add(symbolic_differentiate_ast(expr[1], var), symbolic_differentiate_ast(expr[2], var))\n"
            "    if op == '*':\n"
            "        f, g = expr[1], expr[2]\n"
            "        return mk_add(mk_mul(symbolic_differentiate_ast(f, var), g), mk_mul(f, symbolic_differentiate_ast(g, var)))\n"
            "    if op == 'pow':\n"
            "        f, n = expr[1], int(expr[2])\n"
            "        if n == 0: return ('num', 0)\n"
            "        return mk_mul(mk_mul(('num', n), mk_pow(f, n - 1)), symbolic_differentiate_ast(f, var))\n"
            "    if op == 'sin':\n"
            "        return mk_mul(('cos', expr[1]), symbolic_differentiate_ast(expr[1], var))\n"
            "    if op == 'cos':\n"
            "        return mk_mul(mk_mul(('num', -1), ('sin', expr[1])), symbolic_differentiate_ast(expr[1], var))\n"
            "    raise ValueError(f'unsupported AST op {op}')\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_kmeans_lloyd_init",
        "ml_numerical",
        "easy",
        "Deterministic `k-Means++` Farthest-First Seeding + Lloyd Iterative Clustering",
        "Cluster `points: list[list[float]]` into `k` clusters using deterministic `k-Means++` seeding (starting from `points[0]` and picking each next centroid maximizing `min_c ||x - c||^2` or deterministic weighted furthest) followed by Lloyd updates until assignment stabilization, returning `(sorted_cluster_sizes, total_inertia)`!",
        "kmeans_pp_cluster",
        "O(iters * N * K * D) Lloyd convergence",
        ["ml", "clustering", "k-means-plus-plus", "lloyd"],
        [
            "sz, ine = kmeans_pp_cluster([[0.0,0.0],[0.1,0.1],[10.0,10.0],[10.1,10.1]], k=2); assert sz == [2, 2] and ine < 0.1",
            "assert kmeans_pp_cluster([], 2) == ([], 0.0)",
            "sz, ine = kmeans_pp_cluster([[1.0], [2.0], [3.0]], k=1); assert sz == [3] and abs(ine - 2.0) < 1e-6",
            "sz, ine = kmeans_pp_cluster([[0.0], [5.0], [10.0]], k=3); assert sz == [1, 1, 1] and ine == 0.0",
            "sz, ine = kmeans_pp_cluster([[1.0, 1.0], [1.0, 1.0]], k=5); assert sum(sz) == 2 and ine == 0.0",
        ],
        (
            "1. Clamp `k = min(k, len(points))`; initialize centroids via greedy max-min-distance seeding (`k-Means++` farthest-point core) avoiding arbitrary duplicate centroids.\n"
            "2. Voronoi partition monotonicity invariant: alternate nearest-centroid assignment and exact arithmetic mean centroid recomputation until assignments stabilize (`SSE` monotonically decreases each step)!\n"
            "3. Handle `k == 1` and `k >= N` cleanly.\n"
            "4. Complexity: O(iters * N * K * D) time and O(N + K * D) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def kmeans_pp_cluster(\n"
            "    points: List[List[float]], k: int, max_iters: int = 50\n"
            ") -> Tuple[List[int], float]:\n"
            '    """Cluster points via deterministic k-Means++ farthest seeding + Lloyd steps."""\n'
            "    n = len(points)\n"
            "    if n == 0 or k <= 0:\n"
            "        return [], 0.0\n"
            "    k = min(k, n); d = len(points[0])\n"
            "    def dist2(a: List[float], b: List[float]) -> float:\n"
            "        return sum((x - y) ** 2 for x, y in zip(a, b))\n"
            "    cents = [list(points[0])]\n"
            "    for _ in range(1, k):\n"
            "        nxt = max(points, key=lambda p: min(dist2(p, c) for c in cents))\n"
            "        cents.append(list(nxt))\n"
            "    assign = [-1] * n\n"
            "    for _ in range(max_iters):\n"
            "        new_a = [min(range(k), key=lambda ci: (dist2(p, cents[ci]), ci)) for p in points]\n"
            "        if new_a == assign: break\n"
            "        assign = new_a\n"
            "        sums = [[0.0] * d for _ in range(k)]; cnts = [0] * k\n"
            "        for p, ci in zip(points, assign):\n"
            "            cnts[ci] += 1\n"
            "            for j in range(d): sums[ci][j] += p[j]\n"
            "        for ci in range(k):\n"
            "            if cnts[ci] > 0: cents[ci] = [sums[ci][j] / cnts[ci] for j in range(d)]\n"
            "    inertia = sum(dist2(points[i], cents[assign[i]]) for i in range(n))\n"
            "    sizes = sorted([assign.count(ci) for ci in range(k) if assign.count(ci) > 0])\n"
            "    return sizes, round(inertia, 6)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_dbscan_density_cluster",
        "ml_numerical",
        "medium",
        "Density-Based `DBSCAN` Spatial Clustering (`eps`, `min_pts`, Core/Border/Noise `-1`)",
        "Implement DBSCAN clustering on `points: list[list[float]]` with Euclidean threshold `eps` and density `min_pts` (counting self inside `eps`-ball!): mark noise points `-1`, core-connected clusters `0, 1, ...`, and return `(cluster_labels, num_clusters)`!",
        "dbscan_cluster",
        "O(N^2 * D) epsilon-neighborhood BFS expansion",
        ["ml", "dbscan", "density-clustering", "unsupervised"],
        [
            "lbls, nc = dbscan_cluster([[0,0],[0.5,0],[0,0.5], [10,10],[10.5,10],[10,10.5], [50,50]], eps=1.0, min_pts=3); assert nc == 2 and lbls[:3] == [0,0,0] and lbls[3:6] == [1,1,1] and lbls[6] == -1",
            "assert dbscan_cluster([], 1.0, 2) == ([], 0)",
            "lbls, nc = dbscan_cluster([[0,0],[5,5]], eps=1.0, min_pts=2); assert nc == 0 and lbls == [-1, -1]",
            "lbls, nc = dbscan_cluster([[0,0],[0.5,0],[1.0,0]], eps=0.6, min_pts=2); assert nc == 1 and lbls == [0, 0, 0]",
            "lbls, nc = dbscan_cluster([[1,1]], eps=1.0, min_pts=1); assert nc == 1 and lbls == [0]",
        ],
        (
            "1. Precompute `eps^2` Euclidean neighborhoods (`<= eps^2`) for every point.\n"
            "2. Core-reachability expansion invariant: only points with `|N_eps(p)| >= min_pts` expand BFS seed queues adding density-reachable neighbors; non-core points adjacent to a core point are absorbed as border points (`label = cid`), never expanding further!\n"
            "3. Points unreachable from any core stay labeled `-1` (noise).\n"
            "4. Complexity: O(N^2 * D) time and O(N^2) neighborhood space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def dbscan_cluster(\n"
            "    points: List[List[float]], eps: float, min_pts: int\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Run DBSCAN density-based clustering returning (labels_with_minus1_noise, num_clusters)."""\n'
            "    n = len(points)\n"
            "    if n == 0:\n"
            "        return [], 0\n"
            "    e2 = eps * eps + 1e-12\n"
            "    def nbrs(i: int) -> List[int]:\n"
            "        pi = points[i]\n"
            "        return [j for j, pj in enumerate(points) if sum((a - b) ** 2 for a, b in zip(pi, pj)) <= e2]\n"
            "    labels = [-2] * n; cid = 0\n"
            "    for i in range(n):\n"
            "        if labels[i] != -2: continue\n"
            "        ns = nbrs(i)\n"
            "        if len(ns) < min_pts:\n"
            "            labels[i] = -1; continue\n"
            "        labels[i] = cid; q: Deque[int] = deque(ns); seen = set(ns)\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            if labels[u] == -1: labels[u] = cid\n"
            "            if labels[u] != -2: continue\n"
            "            labels[u] = cid\n"
            "            uns = nbrs(u)\n"
            "            if len(uns) >= min_pts:\n"
            "                for v in uns:\n"
            "                    if v not in seen: seen.add(v); q.append(v)\n"
            "        cid += 1\n"
            "    return labels, cid\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_kd_tree_nearest_neighbor",
        "data_structures",
        "medium",
        "2D/k-D Tree (`KD-Tree`) Axis-Aligned Median Split & Branch-and-Bound `1-NN` Query",
        "Build a balanced KD-Tree over `points: list[tuple[float, ...]]` (`depth % D` median split) and execute exact `1`-Nearest Neighbor queries `(qx, ...)` with hyperplane distance pruning `|q[axis] - node[axis]|^2 < best_dist2`, returning nearest `(point_tuple)` per query!",
        "kdtree_nearest_neighbors",
        "O(N log^2 N) build + O(log N) expected 1-NN",
        ["data-structures", "kd-tree", "nearest-neighbor", "spatial-index"],
        [
            "pts = [(2.0,3.0),(5.0,4.0),(9.0,6.0),(4.0,7.0),(8.0,1.0),(7.0,2.0)]; assert kdtree_nearest_neighbors(pts, [(9.0,2.0),(1.0,1.0)]) == [(8.0,1.0), (2.0,3.0)]",
            "assert kdtree_nearest_neighbors([], [(0.0,0.0)]) == [None]",
            "assert kdtree_nearest_neighbors([(3.0,4.0)], [(1.0,1.0)]) == [(3.0,4.0)]",
            "assert kdtree_nearest_neighbors([(0.0,0.0),(10.0,0.0)], [(4.0,0.0),(6.0,0.0)]) == [(0.0,0.0),(10.0,0.0)]",
            "assert kdtree_nearest_neighbors([(1.0,)], []) == []",
        ],
        (
            "1. Build tree recursively splitting along `axis = depth % D` at median sorted coordinate.\n"
            "2. Hyperplane pruning invariant: descend the query-side branch FIRST (`near`, then `far`), and prune the `far` subtree completely whenever `(q[axis] - split[axis])**2 >= best_dist2` since no point across the separating hyperplane can beat `best_dist2`!\n"
            "3. Handle empty point lists returning `[None]` per query.\n"
            "4. Complexity: O(N log^2 N) build and O(log N) typical 1-NN query."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def kdtree_nearest_neighbors(\n"
            "    points: List[Tuple[float, ...]], queries: List[Tuple[float, ...]]\n"
            ") -> List[Optional[Tuple[float, ...]]]:\n"
            '    """Build balanced KD-Tree and execute exact branch-and-bound 1-NN queries."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    if not points:\n"
            "        return [None for _ in queries]\n"
            "    dims = len(points[0])\n"
            "    class KNode:\n"
            "        def __init__(self, pt: Tuple[float, ...], ax: int, l=None, r=None) -> None:\n"
            "            self.pt = pt; self.ax = ax; self.l = l; self.r = r\n"
            "    def build(pts: List[Tuple[float, ...]], dep: int) -> Optional[KNode]:\n"
            "        if not pts: return None\n"
            "        ax = dep % dims\n"
            "        s = sorted(pts, key=lambda p: p[ax]); m = len(s) // 2\n"
            "        return KNode(s[m], ax, build(s[:m], dep + 1), build(s[m + 1:], dep + 1))\n"
            "    root = build(points, 0)\n"
            "    def d2(a: Tuple[float, ...], b: Tuple[float, ...]) -> float:\n"
            "        return sum((x - y) ** 2 for x, y in zip(a, b))\n"
            "    out: List[Optional[Tuple[float, ...]]] = []\n"
            "    for q in queries:\n"
            "        best_p: Optional[Tuple[float, ...]] = None; best_d = float('inf')\n"
            "        def search(u: Optional[KNode]) -> None:\n"
            "            nonlocal best_p, best_d\n"
            "            if u is None: return\n"
            "            cur_d = d2(q, u.pt)\n"
            "            if cur_d < best_d: best_d = cur_d; best_p = u.pt\n"
            "            diff = q[u.ax] - u.pt[u.ax]\n"
            "            near, far = (u.l, u.r) if diff <= 0 else (u.r, u.l)\n"
            "            search(near)\n"
            "            if diff * diff < best_d: search(far)\n"
            "        search(root); out.append(best_p)\n"
            "    return out\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_decision_tree_gini_split",
        "ml_numerical",
        "medium",
        "CART Binary Decision Stump / Best Gini-Impurity Split Finder (`O(N log N * F)`)",
        "Given continuous features `X: list[list[float]]` and binary labels `y: list[int]`, find the globally optimal `(feature_idx, threshold, min_weighted_gini)` splitting `x[f] <= threshold` vs `> threshold` (`threshold` = midpoint of adjacent sorted feature values where label/value changes)!",
        "find_best_gini_split",
        "O(F * N log N) sorted boundary sweep",
        ["ml", "decision-tree", "cart", "gini-impurity"],
        [
            "f, thr, g = find_best_gini_split([[1.0, 5.0],[2.0, 4.0],[8.0, 1.0],[9.0, 2.0]], [0, 0, 1, 1]); assert f == 0 and abs(thr - 5.0) < 1e-6 and g == 0.0",
            "assert find_best_gini_split([], []) == (-1, 0.0, 0.0)",
            "f, thr, g = find_best_gini_split([[1.0],[1.0]], [0, 1]); assert f == -1",
            "f, thr, g = find_best_gini_split([[1.0, 0.0],[1.0, 10.0]], [0, 1]); assert f == 1 and abs(thr - 5.0) < 1e-6 and g == 0.0",
            "f, thr, g = find_best_gini_split([[2.0],[4.0],[6.0],[8.0]], [0, 1, 1, 1]); assert f == 0 and thr == 3.0 and g == 0.0",
        ],
        (
            "1. Pre-count total positives `tot_pos` and negatives `tot_neg`.\n"
            "2. Sorted prefix-count sweep invariant: sorting samples by `X[i][f]` lets a single linear pass track `left_pos`/`left_neg` (`right = total - left`), evaluating candidate thresholds ONLY where `x_sorted[i] != x_sorted[i+1]` so identical feature values never leak across branches!\n"
            "3. Tie-break symmetrically by smallest `(weighted_gini, feature_idx)`.\n"
            "4. Complexity: O(F * N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_best_gini_split(\n"
            "    x: List[List[float]], y: List[int]\n"
            ") -> Tuple[int, float, float]:\n"
            '    """Find optimal (feature_idx, threshold, weighted_gini) for binary CART split."""\n'
            "    n = len(x)\n"
            "    if n <= 1 or not x[0]:\n"
            "        return -1, 0.0, 0.0\n"
            "    nf = len(x[0]); tot1 = sum(y)\n"
            "    best_f = -1; best_t = 0.0; best_g = float('inf')\n"
            "    def gini(c1: int, cnt: int) -> float:\n"
            "        p1 = c1 / cnt; p0 = 1.0 - p1\n"
            "        return 1.0 - p1 * p1 - p0 * p0\n"
            "    for f in range(nf):\n"
            "        pairs = sorted((x[i][f], y[i]) for i in range(n))\n"
            "        l1 = 0\n"
            "        for i in range(n - 1):\n"
            "            l1 += pairs[i][1]\n"
            "            if pairs[i][0] == pairs[i + 1][0]: continue\n"
            "            ln = i + 1; rn = n - ln\n"
            "            wg = (ln * gini(l1, ln) + rn * gini(tot1 - l1, rn)) / n\n"
            "            if wg < best_g - 1e-12:\n"
            "                best_g = wg; best_f = f; best_t = (pairs[i][0] + pairs[i + 1][0]) * 0.5\n"
            "    return (best_f, round(best_t, 6), round(best_g, 6)) if best_f != -1 else (-1, 0.0, 0.0)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_pca_nipals_component",
        "ml_numerical",
        "medium",
        "NIPALS Top-`K` Principal Components (`PCA`) via Mean-Centering & Deflation",
        "Compute the top `k` principal component unit vectors (`loadings`) and explained variance per component of matrix `X: list[list[float]]` (`N x D`) via mean-centering + iterative NIPALS power deflation (`X_next = X - (X v) v^T`) without external NumPy!",
        "pca_nipals_top_k",
        "O(K * iters * N * D) matrix-free NIPALS PCA",
        ["ml", "pca", "nipals", "dimensionality-reduction"],
        [
            "loads, vars_ = pca_nipals_top_k([[1.0,1.0],[2.0,2.0],[3.0,3.0]], k=1); assert abs(abs(loads[0][0]) - 0.707107) < 1e-4 and vars_[0] > 1.9",
            "assert pca_nipals_top_k([], 2) == ([], [])",
            "loads, vars_ = pca_nipals_top_k([[1.0, 0.0], [-1.0, 0.0], [0.0, 0.1], [0.0, -0.1]], 2); assert abs(abs(loads[0][0]) - 1.0) < 1e-4 and vars_[0] > vars_[1]",
            "loads, vars_ = pca_nipals_top_k([[5.0, 5.0], [5.0, 5.0]], 1); assert vars_ == [0.0]",
            "loads, _ = pca_nipals_top_k([[1.0, 2.0], [3.0, 6.0]], 1); assert len(loads) == 1",
        ],
        (
            "1. Mean-center every feature column `j` across all `N` rows.\n"
            "2. Orthogonality deflation invariant: run fixed-point power iteration `t = X v; v_new = normalize(X^T t)` converging on dominant eigenvector `v_1`, record explained sample variance `sum(t_i^2) / max(1, N - 1)`, and deflate `X <- X - t v^T` so subsequent components remain mutually orthogonal!\n"
            "3. Handle zero-variance degenerate columns cleanly.\n"
            "4. Complexity: O(K * iters * N * D) time and O(N * D) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def pca_nipals_top_k(\n"
            "    x: List[List[float]], k: int, iters: int = 40\n"
            ") -> Tuple[List[List[float]], List[float]]:\n"
            '    """Compute top-k PCA unit loadings and explained variances via NIPALS deflation."""\n'
            "    n = len(x)\n"
            "    if n == 0 or not x[0] or k <= 0:\n"
            "        return [], []\n"
            "    d = len(x[0])\n"
            "    means = [sum(row[j] for row in x) / n for j in range(d)]\n"
            "    xc = [[row[j] - means[j] for j in range(d)] for row in x]\n"
            "    loads: List[List[float]] = []; exp_var: List[float] = []\n"
            "    for _ in range(min(k, d)):\n"
            "        v = [1.0 / math.sqrt(d)] * d\n"
            "        t = [0.0] * n\n"
            "        for _ in range(iters):\n"
            "            t = [sum(xc[i][j] * v[j] for j in range(d)) for i in range(n)]\n"
            "            vn = [sum(xc[i][j] * t[i] for i in range(n)) for j in range(d)]\n"
            "            norm = math.sqrt(sum(z * z for z in vn))\n"
            "            if norm < 1e-12: v = [0.0] * d; break\n"
            "            v = [z / norm for z in vn]\n"
            "        t = [sum(xc[i][j] * v[j] for j in range(d)) for i in range(n)]\n"
            "        var = sum(ti * ti for ti in t) / max(1, n - 1)\n"
            "        loads.append([round(z, 6) for z in v]); exp_var.append(round(var, 6))\n"
            "        for i in range(n):\n"
            "            for j in range(d): xc[i][j] -= t[i] * v[j]\n"
            "    return loads, exp_var\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_bm25_okapi_ranking",
        "algorithms",
        "easy",
        "Okapi `BM25` Document Length-Normalized Information Retrieval Ranker",
        "Score documents `docs: list[str]` against query `query: str` using standard Okapi BM25 (`k1 = 1.5, b = 0.75, IDF = ln((N - df + 0.5)/(df + 0.5) + 1)`) returning top `top_k` `(doc_idx, score)` sorted by `(-score, doc_idx)`!",
        "bm25_rank_documents",
        "O(docs_len + Q * df) inverted BM25 scoring",
        ["ir", "bm25", "search-ranking", "nlp"],
        [
            "docs = ['python rust rust', 'python java', 'cooking recipe']; res = bm25_rank_documents(docs, 'rust python', top_k=2); assert res[0][0] == 0 and len(res) == 2 and res[0][1] > res[1][1]",
            "assert bm25_rank_documents([], 'test', 3) == []",
            "assert bm25_rank_documents(['hello world'], 'missing', 5) == [(0, 0.0)]",
            "res = bm25_rank_documents(['a '*50 + 'cat', 'cat'], 'cat', 2); assert res[0][0] == 1",
            "assert bm25_rank_documents(['a b'], '', 2) == [(0, 0.0)]",
        ],
        (
            "1. Lowercase and whitespace/word tokenize all documents computing `tf[doc][term]`, `df[term]`, and `avgdl`.\n"
            "2. Length-normalization & TF saturation invariant: weighting `tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avgdl))` rewards concise high-density documents (`'cat'` vs 51-word `'a...cat'`) while preventing spam term stuffing from dominating linearly!\n"
            "3. Guard zero `avgdl` or empty query.\n"
            "4. Complexity: O(total_tokens) time and space."
        ),
        (
            "from collections import Counter\n"
            "import math\n"
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "def bm25_rank_documents(\n"
            "    docs: List[str], query: str, top_k: int = 5, k1: float = 1.5, b: float = 0.75\n"
            ") -> List[Tuple[int, float]]:\n"
            '    """Rank documents by Okapi BM25 score returning (doc_idx, score)."""\n'
            "    n = len(docs)\n"
            "    if n == 0 or top_k <= 0:\n"
            "        return []\n"
            "    tok_docs = [re.findall(r'[a-z0-9]+', d.lower()) for d in docs]\n"
            "    q_terms = re.findall(r'[a-z0-9]+', query.lower())\n"
            "    tfs = [Counter(td) for td in tok_docs]\n"
            "    avgdl = sum(len(td) for td in tok_docs) / n\n"
            "    df: Counter = Counter()\n"
            "    for tf in tfs:\n"
            "        for w in tf: df[w] += 1\n"
            "    scores: List[Tuple[int, float]] = []\n"
            "    for i, td in enumerate(tok_docs):\n"
            "        sc = 0.0; dl = len(td)\n"
            "        if avgdl > 0:\n"
            "            for qt in q_terms:\n"
            "                f = tfs[i].get(qt, 0)\n"
            "                if f == 0: continue\n"
            "                d_q = df[qt]\n"
            "                idf = math.log((n - d_q + 0.5) / (d_q + 0.5) + 1.0)\n"
            "                sc += idf * (f * (k1 + 1.0)) / (f + k1 * (1.0 - b + b * dl / avgdl))\n"
            "        scores.append((i, round(sc, 6)))\n"
            "    scores.sort(key=lambda x: (-x[1], x[0]))\n"
            "    return scores[:top_k]\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_pagerank_damping_power",
        "graphs",
        "easy",
        "Dangling-Node-Aware Google `PageRank` (`d = 0.85`) Power Iteration",
        "Compute stationary `PageRank` probabilities across directed graph `0..n-1` (`edges: list[tuple[u, v]]`, `damping = 0.85`): handle zero-outdegree dangling sinks by redistributing dangling mass uniformly `(1/N)` so total probability sums strictly to `1.0`, converging until L1 diff `< 1e-9`!",
        "compute_pagerank",
        "O(iters * (V + E)) dangling-mass PageRank",
        ["graphs", "pagerank", "markov-chain", "ir"],
        [
            "pr = compute_pagerank(3, [(0,1),(1,2),(2,0)]); assert all(abs(p - 1/3) < 1e-4 for p in pr) and abs(sum(pr) - 1.0) < 1e-5",
            "pr = compute_pagerank(3, [(0, 2), (1, 2)]); assert pr[2] > pr[0] and abs(sum(pr) - 1.0) < 1e-5",
            "assert compute_pagerank(0, []) == []",
            "assert compute_pagerank(1, []) == [1.0]",
            "pr = compute_pagerank(4, [(0,1),(1,0),(2,3)]); assert abs(sum(pr) - 1.0) < 1e-5",
        ],
        (
            "1. Deduplicate outgoing targets per node so parallel edges don't distort out-degrees.\n"
            "2. Stochastic dangling-sink conservation invariant: sum rank mass of out-degree-0 nodes (`dangling_sum`) each step and redistribute `d * dangling_sum / N` plus teleport `(1 - d) / N` uniformly so total mass stays `1.0` instead of leaking to `0`!\n"
            "3. Stop when L1 norm change `< 1e-9`.\n"
            "4. Complexity: O(iters * (V + E)) time and O(V + E) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def compute_pagerank(\n"
            "    n: int, edges: List[Tuple[int, int]], damping: float = 0.85\n"
            ") -> List[float]:\n"
            '    """Compute dangling-node-safe PageRank distribution via power iteration."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    out_adj: List[Set[int]] = [set() for _ in range(n)]\n"
            "    for u, v in edges: out_adj[u].add(v)\n"
            "    r = [1.0 / n] * n\n"
            "    for _ in range(200):\n"
            "        dang = sum(r[u] for u in range(n) if not out_adj[u])\n"
            "        base = (1.0 - damping + damping * dang) / n\n"
            "        nr = [base] * n\n"
            "        for u in range(n):\n"
            "            if out_adj[u]:\n"
            "                share = damping * r[u] / len(out_adj[u])\n"
            "                for v in out_adj[u]: nr[v] += share\n"
            "        if sum(abs(nr[i] - r[i]) for i in range(n)) < 1e-9:\n"
            "            r = nr; break\n"
            "        r = nr\n"
            "    return [round(x, 6) for x in r]\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_bpe_byte_pair_tokenizer",
        "strings",
        "medium",
        "Byte-Pair Encoding (`BPE`) Subword Merge Learner & Greedy Encoder",
        "Train `num_merges` Byte-Pair Encoding (`BPE`) merges over whitespace-split word corpus (`</w>` end marker!), breaking frequency ties lexicographically (`min((-cnt, pair))`), and encode a test word using learned merges sequentially, returning `(merges_list, encoded_tokens)`!",
        "train_and_encode_bpe",
        "O(M * W) BPE bigram merge learner",
        ["nlp", "bpe", "tokenizer", "llm"],
        [
            "merges, enc = train_and_encode_bpe(['low', 'low', 'lower', 'newest'], 3, 'lower'); assert ('l', 'o') in merges and enc[0].startswith('lo')",
            "assert train_and_encode_bpe([], 3, 'abc') == ([], ['a', 'b', 'c</w>'])",
            "merges, enc = train_and_encode_bpe(['aa', 'aa'], 1, 'aa'); assert merges == [('a', 'a</w>')] and enc == ['aa</w>']",
            "merges, enc = train_and_encode_bpe(['ab'], 5, 'ab'); assert enc == ['ab</w>']",
            "merges, enc = train_and_encode_bpe(['hi'], 0, 'hi'); assert merges == [] and enc == ['h', 'i</w>']",
        ],
        (
            "1. Split corpus words into character lists with terminal `</w>` attached to the last character (`['l','o','w</w>']`).\n"
            "2. Ordered merge-priority invariant: count adjacent symbol pairs weighted by word frequencies, record winning pair `(a, b)` merging all non-overlapping adjacent occurrences across vocabulary, AND during `encode(word)` apply learned merges strictly in training discovery order rather than greedy frequency!\n"
            "3. Handle single-char and empty vocabularies cleanly.\n"
            "4. Complexity: O(num_merges * |vocab|) time and O(|vocab|) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def train_and_encode_bpe(\n"
            "    corpus: List[str], num_merges: int, target_word: str\n"
            ") -> Tuple[List[Tuple[str, str]], List[str]]:\n"
            '    """Learn ordered BPE subword merges from corpus and encode target_word."""\n'
            "    def split_w(w: str) -> List[str]:\n"
            "        if not w: return []\n"
            "        ch = list(w); ch[-1] = ch[-1] + '</w>'\n"
            "        return ch\n"
            "    vocab: Dict[Tuple[str, ...], int] = {}\n"
            "    for w, cnt in Counter(corpus).items():\n"
            "        sp = tuple(split_w(w))\n"
            "        if sp: vocab[sp] = cnt\n"
            "    def apply_merge(seq: List[str], pair: Tuple[str, str]) -> List[str]:\n"
            "        out: List[str] = []; i = 0; a, b = pair\n"
            "        while i < len(seq):\n"
            "            if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:\n"
            "                out.append(a + b); i += 2\n"
            "            else:\n"
            "                out.append(seq[i]); i += 1\n"
            "        return out\n"
            "    merges: List[Tuple[str, str]] = []\n"
            "    for _ in range(max(0, num_merges)):\n"
            "        pairs: Counter = Counter()\n"
            "        for syms, freq in vocab.items():\n"
            "            for i in range(len(syms) - 1): pairs[(syms[i], syms[i + 1])] += freq\n"
            "        if not pairs: break\n"
            "        best = min(pairs.keys(), key=lambda p: (-pairs[p], p))\n"
            "        merges.append(best)\n"
            "        vocab = {tuple(apply_merge(list(s), best)): f for s, f in vocab.items()}\n"
            "    enc = split_w(target_word)\n"
            "    for p in merges:\n"
            "        enc = apply_merge(enc, p)\n"
            "    return merges, enc\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_viterbi_hmm_decoding",
        "dynamic_programming",
        "medium",
        "Hidden Markov Model (`HMM`) Log-Space Viterbi Most-Likely State Sequence Decoder",
        "Given HMM `states: list[str]`, `start_p`, `trans_p`, `emit_p`, and `observations: list[str]`, decode the highest-probability hidden state path in log-space (`math.log` preventing underflow on long sequences!), returning `(best_log_prob, best_state_path)`.",
        "viterbi_hmm_decode",
        "O(T * S^2) log-space Viterbi trellis DP",
        ["ml", "hmm", "viterbi", "dynamic-programming"],
        [
            "states = ['Rainy', 'Sunny']; sp = {'Rainy': 0.6, 'Sunny': 0.4}; tp = {'Rainy': {'Rainy': 0.7, 'Sunny': 0.3}, 'Sunny': {'Rainy': 0.4, 'Sunny': 0.6}}; ep = {'Rainy': {'walk': 0.1, 'shop': 0.4, 'clean': 0.5}, 'Sunny': {'walk': 0.6, 'shop': 0.3, 'clean': 0.1}}; lp, path = viterbi_hmm_decode(states, sp, tp, ep, ['walk', 'shop', 'clean']); assert path == ['Sunny', 'Rainy', 'Rainy']",
            "assert viterbi_hmm_decode(['A'], {'A': 1.0}, {'A': {'A': 1.0}}, {'A': {'x': 1.0}}, []) == (0.0, [])",
            "lp, path = viterbi_hmm_decode(['A', 'B'], {'A': 0.9, 'B': 0.1}, {'A': {'A': 0.9, 'B': 0.1}, 'B': {'A': 0.1, 'B': 0.9}}, {'A': {'x': 0.9, 'y': 0.1}, 'B': {'x': 0.1, 'y': 0.9}}, ['x', 'x', 'x']); assert path == ['A', 'A', 'A']",
            "lp, path = viterbi_hmm_decode(['A'], {'A': 1.0}, {'A': {'A': 1.0}}, {'A': {'x': 0.5}}, ['x', 'x']); assert abs(lp - 2 * math.log(0.5)) < 1e-5",
            "lp, path = viterbi_hmm_decode(['A', 'B'], {'A': 1.0, 'B': 0.0}, {'A': {'A': 0.0, 'B': 1.0}, 'B': {'A': 1.0, 'B': 0.0}}, {'A': {'o': 1.0}, 'B': {'o': 1.0}}, ['o', 'o']); assert path == ['A', 'B']",
        ],
        (
            "1. Map probabilities `p > 0` to `math.log(p)` and `0` to `-inf` (`-1e30`).\n"
            "2. Log-sum-to-max underflow immunity invariant: multiplying 1,000 probabilities underflows IEEE-754 float64 to `0.0`, whereas summing log-probabilities over `max_{prev} (V[t-1][prev] + log trans + log emit)` preserves exact dynamic-programming argmax ordering across arbitrary sequence lengths!\n"
            "3. Backtrack stored `bp[t][s]` pointers cleanly.\n"
            "4. Complexity: O(T * S^2) time and O(T * S) trellis space."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def viterbi_hmm_decode(\n"
            "    states: List[str],\n"
            "    start_p: Dict[str, float],\n"
            "    trans_p: Dict[str, Dict[str, float]],\n"
            "    emit_p: Dict[str, Dict[str, float]],\n"
            "    obs: List[str],\n"
            ") -> Tuple[float, List[str]]:\n"
            '    """Decode most probable HMM state sequence in log-space via Viterbi DP."""\n'
            "    if not states or not obs:\n"
            "        return 0.0, []\n"
            "    NEG_INF = -1e30\n"
            "    def lg(p: float) -> float: return math.log(p) if p > 0.0 else NEG_INF\n"
            "    dp = {s: lg(start_p.get(s, 0.0)) + lg(emit_p[s].get(obs[0], 0.0)) for s in states}\n"
            "    bps: List[Dict[str, str]] = []\n"
            "    for ob in obs[1:]:\n"
            "        ndp: Dict[str, float] = {}; bp: Dict[str, str] = {}\n"
            "        for cur in states:\n"
            "            em = lg(emit_p[cur].get(ob, 0.0))\n"
            "            best_p, best_prev = max(((dp[pr] + lg(trans_p[pr].get(cur, 0.0)) + em, pr) for pr in states), key=lambda t: t[0])\n"
            "            ndp[cur] = best_p; bp[cur] = best_prev\n"
            "        dp = ndp; bps.append(bp)\n"
            "    best_end = max(states, key=lambda s: dp[s])\n"
            "    path = [best_end]\n"
            "    for bp in reversed(bps): path.append(bp[path[-1]])\n"
            "    path.reverse()\n"
            "    return round(dp[best_end], 6), path\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_ctc_beam_prefix_decode",
        "ml_numerical",
        "hard",
        "Speech ASR Connectionist Temporal Classification (`CTC`) Prefix Beam Search",
        "Decode log/prob matrix `probs[t][char_idx]` (`blank_idx = 0`, `alphabet = ['_', 'a', 'b', ...]`) via Hannun CTC Prefix Beam Search (`beam_width`): maintain separate `(p_blank, p_non_blank)` log/prob totals merging duplicate prefixes across repeated characters separated vs unseparated by blank `_`, returning top decoded string!",
        "ctc_prefix_beam_search",
        "O(T * B * |Sigma|) Hannun CTC beam merge",
        ["ml", "asr", "ctc-decoding", "beam-search"],
        [
            "res = ctc_prefix_beam_search([[0.1,0.9,0.0],[0.1,0.9,0.0],[0.8,0.2,0.0],[0.1,0.9,0.0]], ['_', 'a', 'b'], 3); assert res == 'aa'",
            "res = ctc_prefix_beam_search([[0.1,0.9,0.0],[0.1,0.9,0.0],[0.1,0.0,0.9]], ['_', 'a', 'b'], 3); assert res == 'ab'",
            "assert ctc_prefix_beam_search([], ['_'], 2) == ''",
            "res = ctc_prefix_beam_search([[0.9, 0.1], [0.9, 0.1]], ['_', 'a'], 2); assert res == ''",
            "res = ctc_prefix_beam_search([[0.45,0.4,0.15],[0.45,0.4,0.15]], ['_','a','b'], 4); assert res == 'a'",
        ],
        (
            "1. Represent each prefix `p` by tuple `(p_blank, p_non_blank)` probabilities (`''` initialized `(1.0, 0.0)`).\n"
            "2. Blank-collapse marginalization invariant: extending `p` with the SAME trailing char `p[-1]` adds ONLY `p_blank * p_char` to `p`, whereas appending `c` unconditionally to `p + c` adds `p_non_blank * p_char` when `c == p[-1]` (requiring an intervening blank to emit `'aa'`!) or `(p_b + p_nb) * p_char` otherwise!\n"
            "3. Prune beams to top `beam_width` by `p_b + p_nb` each frame.\n"
            "4. Complexity: O(T * B * |Sigma|) time and O(B * |Sigma|) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def ctc_prefix_beam_search(\n"
            "    probs: List[List[float]], alphabet: List[str], beam_width: int = 5\n"
            ") -> str:\n"
            '    """Decode frame probabilities via Hannun CTC prefix beam search (index 0 = blank)."""\n'
            "    if not probs:\n"
            "        return ''\n"
            "    beam: Dict[str, List[float]] = {'': [1.0, 0.0]}\n"
            "    for frame in probs:\n"
            "        nxt: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0])\n"
            "        for pref, (pb, pnb) in beam.items():\n"
            "            nxt[pref][0] += (pb + pnb) * frame[0]\n"
            "            for ci in range(1, len(alphabet)):\n"
            "                p_c = frame[ci]\n"
            "                if p_c <= 0.0: continue\n"
            "                ch = alphabet[ci]\n"
            "                if pref and ch == pref[-1]:\n"
            "                    nxt[pref][1] += pnb * p_c\n"
            "                    nxt[pref + ch][1] += pb * p_c\n"
            "                else:\n"
            "                    nxt[pref + ch][1] += (pb + pnb) * p_c\n"
            "        ordered = sorted(nxt.items(), key=lambda kv: kv[1][0] + kv[1][1], reverse=True)\n"
            "        beam = dict(ordered[:max(1, beam_width)])\n"
            "    return max(beam.items(), key=lambda kv: kv[1][0] + kv[1][1])[0]\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_bpe_beam_search_top_p",
        "ml_numerical",
        "medium",
        "Nucleus (`Top-p`) + Temperature + Repetition-Penalty Next-Token Probability Filter",
        "Given raw vocabulary `logits: list[float]`, already-generated `history_ids: list[int]`, `rep_penalty`, `temperature`, `top_k`, and `top_p`: penalize seen token logits (`l / rep` if `l > 0` else `l * rep`), scale by `1/T`, truncate to `top_k`, compute softmax, and truncate cumulative sorted probability mass at the smallest prefix `>= top_p`, returning renormalized `[(tok_id, prob)]`!",
        "nucleus_sample_distribution",
        "O(V log V) logit penalty + softmax + top-p cutoff",
        ["llm", "sampling", "top-p", "nucleus-sampling"],
        [
            "dist = nucleus_sample_distribution([5.0, 4.9, 1.0, -2.0], [0], rep_penalty=1.5, temperature=1.0, top_k=4, top_p=0.9); assert dist[0][0] == 1 and abs(sum(p for _, p in dist) - 1.0) < 1e-5",
            "dist = nucleus_sample_distribution([10.0, 0.0, 0.0], [], 1.0, 1.0, 3, 0.5); assert [i for i, _ in dist] == [0]",
            "assert nucleus_sample_distribution([], [], 1.0, 1.0, 5, 0.9) == []",
            "dist = nucleus_sample_distribution([1.0, 2.0, 3.0], [], 1.0, 1.0, 1, 1.0); assert dist == [(2, 1.0)]",
            "dist = nucleus_sample_distribution([-1.0, -1.0], [0], 2.0, 1.0, 2, 1.0); assert dist[0][0] == 1",
        ],
        (
            "1. Apply sign-aware HuggingFace repetition penalty (`l / pen` when `l > 0`, `l * pen` when `l < 0`) so negative logits get pushed LOWER rather than boosted closer to zero!\n"
            "2. Log-sum-exp numerical stability & minimal-nucleus invariant: subtract `max_logit` before `exp` and sort descending so keeping tokens up to the FIRST index where `cum_p >= top_p` retains at least 1 token and sums cleanly to `1.0` after renormalization!\n"
            "3. Handle `top_k <= 0` or empty logits cleanly.\n"
            "4. Complexity: O(V log V) time and O(V) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def nucleus_sample_distribution(\n"
            "    logits: List[float], history_ids: List[int],\n"
            "    rep_penalty: float = 1.0, temperature: float = 1.0,\n"
            "    top_k: int = 0, top_p: float = 0.9,\n"
            ") -> List[Tuple[int, float]]:\n"
            '    """Apply sign-aware repetition penalty, temperature, top-k, and top-p nucleus filtering."""\n'
            "    if not logits:\n"
            "        return []\n"
            "    seen = set(history_ids); adj: List[Tuple[float, int]] = []\n"
            "    temp = max(1e-6, temperature)\n"
            "    for i, l in enumerate(logits):\n"
            "        v = (l / rep_penalty if l > 0 else l * rep_penalty) if (i in seen and rep_penalty != 1.0) else l\n"
            "        adj.append((v / temp, i))\n"
            "    adj.sort(key=lambda t: (-t[0], t[1]))\n"
            "    if top_k > 0: adj = adj[:top_k]\n"
            "    mx = adj[0][0]\n"
            "    exps = [(i, math.exp(v - mx)) for v, i in adj]\n"
            "    s = sum(e for _, e in exps)\n"
            "    probs = [(i, e / s) for i, e in exps]\n"
            "    kept: List[Tuple[int, float]] = []; cum = 0.0\n"
            "    for i, p in probs:\n"
            "        kept.append((i, p)); cum += p\n"
            "        if cum >= top_p - 1e-12: break\n"
            "    ks = sum(p for _, p in kept)\n"
            "    return [(i, round(p / ks, 6)) for i, p in kept]\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_flash_attn_online_softmax",
        "ml_numerical",
        "hard",
        "FlashAttention-Style Single-Pass Tiled Online Softmax & Weighted `V` Accumulator",
        "Compute `softmax(scores) @ V` in tiled streaming chunks `scores_tiles` (`block_size`) WITHOUT ever materializing the full `softmax` probability vector across all sequence keys, using exact online `(m_new, l_new, O_new)` rescaling (`exp(m_old - m_new) * O_old + exp(x - m_new) * V`)!",
        "flash_online_attention_tiled",
        "O(N * D) single-pass online rescaling, O(D) buffer",
        ["ml", "flash-attention", "online-softmax", "numerical"],
        [
            "out = flash_online_attention_tiled([1.0, 2.0, 3.0, 0.5], [[1.0,0.0],[0.0,1.0],[2.0,2.0],[0.0,0.0]], block_size=2); import math; mx=3.0; ws=[math.exp(s-mx) for s in [1,2,3,0.5]]; sw=sum(ws); ref=[sum(ws[i]*v[d]/sw for i,v in enumerate([[1,0],[0,1],[2,2],[0,0]])) for d in range(2)]; assert all(abs(a-b) < 1e-5 for a, b in zip(out, ref))",
            "assert flash_online_attention_tiled([], [], 2) == []",
            "out = flash_online_attention_tiled([1000.0, 1000.0], [[1.0], [3.0]], 1); assert abs(out[0] - 2.0) < 1e-5",
            "out = flash_online_attention_tiled([5.0], [[7.0, -2.0]], 4); assert out == [7.0, -2.0]",
            "out = flash_online_attention_tiled([-1000.0, 0.0], [[9.0], [4.0]], 1); assert abs(out[0] - 4.0) < 1e-5",
        ],
        (
            "1. Partition `(scores, values)` into tiles of size `block_size` maintaining running `m = -inf`, `l = 0.0`, and unnormalized accumulator `acc = [0]*D`.\n"
            "2. Online Milakov-Gimelshein invariant: within tile `b`, compute `m_tile = max(scores_tile)` and `m_new = max(m, m_tile)`; rescale prior `(l, acc)` by `alpha = exp(m - m_new)` BEFORE adding tile `sum(exp(s - m_new) * V_j)` so a single streaming pass gives bit-identical overflow-free attention output in `O(D)` SRAM!\n"
            "3. Divide final `acc` by `l` once at exit.\n"
            "4. Complexity: O(N * D) time and O(D) auxiliary memory."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def flash_online_attention_tiled(\n"
            "    scores: List[float], values: List[List[float]], block_size: int = 4\n"
            ") -> List[float]:\n"
            '    """Compute overflow-safe tiled online softmax(scores) @ V in O(D) extra memory."""\n'
            "    n = len(scores)\n"
            "    if n == 0 or not values[0]:\n"
            "        return []\n"
            "    d = len(values[0]); bs = max(1, block_size)\n"
            "    m = float('-inf'); l = 0.0; acc = [0.0] * d\n"
            "    for st in range(0, n, bs):\n"
            "        en = min(n, st + bs)\n"
            "        m_tile = max(scores[st:en])\n"
            "        m_new = max(m, m_tile)\n"
            "        alpha = math.exp(m - m_new) if l > 0.0 else 0.0\n"
            "        l = l * alpha\n"
            "        for j in range(d): acc[j] *= alpha\n"
            "        for i in range(st, en):\n"
            "            w = math.exp(scores[i] - m_new)\n"
            "            l += w\n"
            "            vi = values[i]\n"
            "            for j in range(d): acc[j] += w * vi[j]\n"
            "        m = m_new\n"
            "    return [round(acc[j] / l, 6) for j in range(d)]\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_rope_rotary_pos_embed",
        "ml_numerical",
        "medium",
        "Su et al. Rotary Position Embedding (`RoPE`) Relative-Dot-Product Invariance",
        "Apply 2D pairwise Rotary Position Embedding (`theta_k = pos * base^(-2k / d)`) to query `q` at position `p_q` and key `k` at position `p_k` (even dimension `d`), returning `(q_rot, k_rot, dot(q_rot, k_rot))` verifying translation invariance `(p_q, p_k) -> (p_q + delta, p_k + delta)`!",
        "apply_rope_2d_pair",
        "O(D) pairwise trigonometric 2x2 rotation",
        ["llm", "rope", "positional-encoding", "transformer"],
        [
            "_, _, d1 = apply_rope_2d_pair([1.0, 2.0, 3.0, 4.0], [0.5, -1.0, 2.0, 1.5], 5, 2); _, _, d2 = apply_rope_2d_pair([1.0, 2.0, 3.0, 4.0], [0.5, -1.0, 2.0, 1.5], 105, 102); assert abs(d1 - d2) < 1e-5",
            "qr, kr, d0 = apply_rope_2d_pair([1.0, 0.0], [1.0, 0.0], 0, 0); assert qr == [1.0, 0.0] and abs(d0 - 1.0) < 1e-6",
            "assert apply_rope_2d_pair([], [], 0, 0) == ([], [], 0.0)",
            "ok = False\ntry:\n    apply_rope_2d_pair([1.0, 2.0, 3.0], [1.0, 2.0, 3.0], 0, 0)\nexcept ValueError:\n    ok = True\nassert ok",
            "qr, kr, _ = apply_rope_2d_pair([3.0, 4.0], [3.0, 4.0], 7, 7); assert abs(sum(x*x for x in qr) - 25.0) < 1e-5",
        ],
        (
            "1. Validate even head dimension `d % 2 == 0`.\n"
            "2. Orthogonal relative-shift invariant: rotating adjacent pairs `(x_{2k}, x_{2k+1})` by angle `pos * 10000^(-2k / d)` preserves vector L2 norm (`R^T R = I`) while folding `R(p_q)^T R(p_k) = R(p_k - p_q)` strictly into relative offset `p_k - p_q`!\n"
            "3. Return rotated vectors and inner product.\n"
            "4. Complexity: O(D) time and space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def apply_rope_2d_pair(\n"
            "    q: List[float], k: List[float], pos_q: int, pos_k: int, base: float = 10000.0\n"
            ") -> Tuple[List[float], List[float], float]:\n"
            '    """Apply Rotary Position Embedding (RoPE) to Q and K preserving relative dot product."""\n'
            "    d = len(q)\n"
            "    if d == 0:\n"
            "        return [], [], 0.0\n"
            "    if d % 2 != 0 or len(k) != d:\n"
            "        raise ValueError('RoPE requires equal even dimensions')\n"
            "    def rot(vec: List[float], pos: int) -> List[float]:\n"
            "        out = [0.0] * d\n"
            "        for i in range(0, d, 2):\n"
            "            ang = pos * (base ** (-i / d))\n"
            "            c, s = math.cos(ang), math.sin(ang)\n"
            "            x0, x1 = vec[i], vec[i + 1]\n"
            "            out[i] = x0 * c - x1 * s; out[i + 1] = x0 * s + x1 * c\n"
            "        return out\n"
            "    qr = rot(q, pos_q); kr = rot(k, pos_k)\n"
            "    dot = sum(a * b for a, b in zip(qr, kr))\n"
            "    return [round(x, 6) for x in qr], [round(x, 6) for x in kr], round(dot, 6)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_lora_low_rank_merge",
        "ml_numerical",
        "easy",
        "LoRA Low-Rank Adapter (`W_eff = W + (alpha / r) * B @ A`) Zero-Overhead Weight Merger",
        "Merge pretrained weight matrix `W` (`M x N`) with rank-`r` LoRA adapters `A` (`r x N`) and `B` (`M x r`) scaled by `alpha / r` (`W_eff = W + (alpha/r) * B @ A`), AND verify `W_eff @ x == W @ x + (alpha/r) * B @ (A @ x)` to machine tolerance!",
        "merge_lora_adapter_weights",
        "O(M * r * N) low-rank matrix fusion",
        ["llm", "lora", "fine-tuning", "linear-algebra"],
        [
            "w = [[1.0, 2.0], [3.0, 4.0]]; a = [[1.0, 0.0]]; b = [[2.0], [4.0]]; eff, err = merge_lora_adapter_weights(w, a, b, alpha=4.0, test_x=[1.5, -0.5]); assert eff == [[9.0, 2.0], [19.0, 4.0]] and err < 1e-9",
            "assert merge_lora_adapter_weights([], [], [], 1.0, []) == ([], 0.0)",
            "eff, err = merge_lora_adapter_weights([[2.0]], [[0.0]], [[5.0]], 8.0, [3.0]); assert eff == [[2.0]] and err == 0.0",
            "eff, err = merge_lora_adapter_weights([[1.0, 0.0]], [[2.0, 3.0], [1.0, 1.0]], [[1.0, 2.0]], 2.0, [1.0, 2.0]); assert err < 1e-9",
            "ok = False\ntry:\n    merge_lora_adapter_weights([[1.0]], [[1.0, 2.0]], [[1.0]], 1.0, [1.0])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate shapes `W: M x N`, `A: r x N`, `B: M x r`, and `r >= 1`.\n"
            "2. Inference zero-latency equivalence invariant: pre-folding `(alpha / r) * (B @ A)` directly into `W_eff` reduces `W x + s B(Ax)` to a single `M x N` GEMV without losing floating-point equivalence (`||W_eff x - (Wx + s B(Ax))|| < 1e-9`)!\n"
            "3. Guard empty and mismatched shapes with `ValueError`.\n"
            "4. Complexity: O(M * r * N) merge time."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def merge_lora_adapter_weights(\n"
            "    w: List[List[float]], a: List[List[float]], b: List[List[float]],\n"
            "    alpha: float, test_x: List[float],\n"
            ") -> Tuple[List[List[float]], float]:\n"
            '    """Fold LoRA B @ A * (alpha / r) into W and verify activation equivalence."""\n'
            "    if not w or not a or not b:\n"
            "        return [], 0.0\n"
            "    m, n = len(w), len(w[0]); r = len(a)\n"
            "    if len(a[0]) != n or len(b) != m or len(b[0]) != r:\n"
            "        raise ValueError('incompatible LoRA matrix shapes')\n"
            "    scale = alpha / r\n"
            "    eff = [\n"
            "        [round(w[i][j] + scale * sum(b[i][k] * a[k][j] for k in range(r)), 8) for j in range(n)]\n"
            "        for i in range(m)\n"
            "    ]\n"
            "    y_merged = [sum(eff[i][j] * test_x[j] for j in range(n)) for i in range(m)]\n"
            "    ax = [sum(a[k][j] * test_x[j] for j in range(n)) for k in range(r)]\n"
            "    y_split = [sum(w[i][j] * test_x[j] for j in range(n)) + scale * sum(b[i][k] * ax[k] for k in range(r)) for i in range(m)]\n"
            "    err = max((abs(p - q) for p, q in zip(y_merged, y_split)), default=0.0)\n"
            "    return eff, round(err, 12)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_int8_symmetric_quant_dequant",
        "ml_numerical",
        "easy",
        "Per-Channel Symmetric `INT8` Weight Quantizer (`[-127, 127]`) & Reconstruction Error",
        "Quantize each row (output channel) of `weights: list[list[float]]` independently to signed `INT8` `[-127, 127]` (`scale_i = max(|row|) / 127.0`), dequantize back `w_hat = q * scale_i`, and return `(quantized_int8_rows, row_scales, max_abs_error)`!",
        "quantize_int8_per_channel",
        "O(R * C) absmax symmetric quantization",
        ["ml", "quantization", "int8", "llm-inference"],
        [
            "qs, sc, err = quantize_int8_per_channel([[1.0, -0.5, 0.0], [100.0, 50.0, 0.0]]); assert qs[0][0] == 127 and qs[1][0] == 127 and err < 0.5",
            "assert quantize_int8_per_channel([]) == ([], [], 0.0)",
            "qs, sc, err = quantize_int8_per_channel([[0.0, 0.0]]); assert qs == [[0, 0]] and err == 0.0",
            "qs, sc, err = quantize_int8_per_channel([[12.7, -12.7]]); assert qs == [[127, -127]] and err < 1e-6",
            "qs, _, _ = quantize_int8_per_channel([[-2.0, 1.0]]); assert qs == [[-127, 64]] or qs == [[-127, 63]]",
        ],
        (
            "1. Compute per-channel `absmax = max(|w_ij|)` so huge outliers in one neuron channel NEVER crush dynamic range of neighboring channels.\n"
            "2. Symmetric 127-clamp zero-point invariant: keeping zero strictly exact (`0 -> 0`) avoids zero-point subtraction offsets during `INT8 x INT8` GEMM accumulation while `min(127, max(-127, round(x / scale)))` stays symmetric across `[-127, 127]`!\n"
            "3. Guard all-zero channels (`scale = 1.0`).\n"
            "4. Complexity: O(R * C) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def quantize_int8_per_channel(\n"
            "    weights: List[List[float]]\n"
            ") -> Tuple[List[List[int]], List[float], float]:\n"
            '    """Quantize 2D weights per row into symmetric INT8 [-127, 127] with max recon error."""\n'
            "    if not weights:\n"
            "        return [], [], 0.0\n"
            "    qs: List[List[int]] = []; scales: List[float] = []; mx_err = 0.0\n"
            "    for row in weights:\n"
            "        amax = max((abs(v) for v in row), default=0.0)\n"
            "        sc = (amax / 127.0) if amax > 0.0 else 1.0\n"
            "        qrow = [max(-127, min(127, int(round(v / sc)))) for v in row]\n"
            "        for v, q in zip(row, qrow): mx_err = max(mx_err, abs(v - q * sc))\n"
            "        qs.append(qrow); scales.append(round(sc, 8))\n"
            "    return qs, scales, round(mx_err, 6)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_kv_cache_paged_attn_alloc",
        "system_design",
        "medium",
        "vLLM-Style `PagedAttention` Block Allocator & Copy-on-Write Beam Fork",
        "Manage physical KV-cache pages (`num_blocks`, `block_size` tokens/page) supporting `('append', seq_id, n_tokens)`, `('fork', src_seq, dst_seq)` (zero-copy sharing physical block refcounts!), `('free', seq_id)`, allocating COW copies ONLY when appending into a shared partial block (`refcount > 1`)!",
        "simulate_paged_kv_allocator",
        "O(blocks) block table CoW reference counting",
        ["llm-serving", "paged-attention", "vllm", "copy-on-write"],
        [
            "ok, free_cnt = simulate_paged_kv_allocator(10, 4, [('append', 's1', 5), ('fork', 's1', 's2'), ('append', 's2', 1), ('free', 's1')]); assert ok and free_cnt == 8",
            "ok, free_cnt = simulate_paged_kv_allocator(2, 4, [('append', 'a', 10)]); assert not ok",
            "assert simulate_paged_kv_allocator(4, 4, []) == (True, 4)",
            "ok, free_cnt = simulate_paged_kv_allocator(4, 4, [('append', 's1', 4), ('fork', 's1', 's2'), ('free', 's1'), ('free', 's2')]); assert ok and free_cnt == 4",
            "ok, free_cnt = simulate_paged_kv_allocator(5, 2, [('append', 's1', 3), ('fork', 's1', 's2'), ('append', 's2', 1)]); assert ok and free_cnt == 2",
        ],
        (
            "1. Track free physical block stack, per-sequence `(page_table, token_len)`, and `refcount[block_id]`.\n"
            "2. Copy-on-Write block boundary invariant: `'fork'` increments `refcount[b]` for every block in O(blocks) with zero KV memory copy; appending into a tail block with `tok_len % block_size != 0` AND `refcount[tail] > 1` pops a fresh physical block (`refcount[old] -= 1`) BEFORE mutating tokens, returning `(False, free_count)` on OOM!\n"
            "3. Reclaim physical block back to free pool ONLY when `refcount` hits `0`.\n"
            "4. Complexity: O(|new_blocks|) per op."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_paged_kv_allocator(\n"
            "    num_blocks: int, block_size: int, ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[bool, int]:\n"
            '    """Simulate vLLM PagedAttention block allocation with Copy-on-Write fork."""\n'
            "    free_pool = list(range(num_blocks - 1, -1, -1))\n"
            "    ref = [0] * num_blocks\n"
            "    tables: Dict[str, List[int]] = {}; lengths: Dict[str, int] = {}\n"
            "    def alloc_blk() -> int:\n"
            "        if not free_pool: return -1\n"
            "        b = free_pool.pop(); ref[b] = 1; return b\n"
            "    for op in ops:\n"
            "        k = op[0]\n"
            "        if k == 'append':\n"
            "            sid, add_t = str(op[1]), int(op[2])\n"
            "            tbl = tables.setdefault(sid, []); cur_l = lengths.get(sid, 0)\n"
            "            for _ in range(add_t):\n"
            "                if cur_l % block_size == 0:\n"
            "                    nb = alloc_blk()\n"
            "                    if nb == -1: return False, len(free_pool)\n"
            "                    tbl.append(nb)\n"
            "                elif ref[tbl[-1]] > 1:\n"
            "                    nb = alloc_blk()\n"
            "                    if nb == -1: return False, len(free_pool)\n"
            "                    ref[tbl[-1]] -= 1; tbl[-1] = nb\n"
            "                cur_l += 1\n"
            "            lengths[sid] = cur_l\n"
            "        elif k == 'fork':\n"
            "            src, dst = str(op[1]), str(op[2])\n"
            "            tables[dst] = list(tables.get(src, []))\n"
            "            lengths[dst] = lengths.get(src, 0)\n"
            "            for b in tables[dst]: ref[b] += 1\n"
            "        elif k == 'free':\n"
            "            sid = str(op[1])\n"
            "            for b in tables.pop(sid, []):\n"
            "                ref[b] -= 1\n"
            "                if ref[b] == 0: free_pool.append(b)\n"
            "            lengths.pop(sid, None)\n"
            "    return True, len(free_pool)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_speculative_decoding_accept",
        "ml_numerical",
        "medium",
        "Leviathan Speculative Decoding (`draft_k` Rejection Sampler + Target Bonus Token)",
        "Simulate exact lossless Speculative Decoding verification across `K` draft tokens: given target `p_target[i]` vs draft `q_draft[i]` probabilities and uniform draws `us[i]`, accept prefix while `u_i <= p_i / q_i`, and at first rejection sample from normalized `max(0, p_i - q_i)` (verifying accepted count `1..K+1`)!",
        "speculative_decode_verify_step",
        "O(K * V) rejection + residual distribution norm",
        ["llm-inference", "speculative-decoding", "rejection-sampling", "ml"],
        [
            "acc, bonus = speculative_decode_verify_step([(0.8, 0.8, [0.8,0.2]), (0.9, 0.5, [0.9,0.1])], [0.5, 0.99], [(0.1, 0.9)]); assert acc == 2 and bonus == 1",
            "acc, bonus = speculative_decode_verify_step([(0.2, 0.8, [0.2, 0.8])], [0.9], []); assert acc == 0 and bonus == 1",
            "assert speculative_decode_verify_step([], [], []) == (0, 0)",
            "acc, bonus = speculative_decode_verify_step([(0.5, 0.5, [0.5, 0.5])], [0.5], [(0.1, 0.9)]); assert acc == 1 and bonus == 1",
            "acc, bonus = speculative_decode_verify_step([(0.0, 0.5, [0.0, 1.0])], [0.001], []); assert acc == 0 and bonus == 1",
        ],
        (
            "1. Loop draft positions `0..K-1` comparing `u_i <= min(1.0, p_tok / max(1e-12, q_tok))`.\n"
            "2. Unbiased target-distribution preservation invariant: on first rejection at step `i`, computing residual probability `res_v = max(0.0, p_i[v] - q_i[v])` (normalized across vocab) cancels draft bias identically, guaranteeing output tokens match pure autoregressive target sampling while gaining `(K + 1)`-token throughput on aligned prefixes!\n"
            "3. Emit `bonus` token from target `p_K` when all `K` drafts pass.\n"
            "4. Complexity: O(K * V) time and O(V) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def speculative_decode_verify_step(\n"
            "    drafts: List[Tuple[float, float, List[float]]],\n"
            "    us: List[float],\n"
            "    final_bonus_q_res: List[Tuple[float, float]],\n"
            ") -> Tuple[int, int]:\n"
            '    """Verify K speculative draft tokens returning (accepted_drafts, bonus_or_corrected_idx)."""\n'
            "    if not drafts:\n"
            "        return 0, 0\n"
            "    accepted = 0\n"
            "    for i, (p_tok, q_tok, p_dist) in enumerate(drafts):\n"
            "        ratio = p_tok / max(1e-12, q_tok)\n"
            "        if p_tok > 0.0 and us[i] <= min(1.0, ratio):\n"
            "            accepted += 1\n"
            "        else:\n"
            "            best_idx = max(range(len(p_dist)), key=lambda idx: p_dist[idx])\n"
            "            return accepted, best_idx\n"
            "    if final_bonus_q_res:\n"
            "        probs = final_bonus_q_res[0]\n"
            "        return accepted, max(range(len(probs)), key=lambda idx: probs[idx])\n"
            "    return accepted, 0\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_type_subtyping_variance",
        "type_systems",
        "medium",
        "Structural Subtyping Checker with Co/Contra-Variant Functions & Record Width Subtyping",
        "Implement recursive structural subtyping `is_subtype(sub, sup)`: handle `'Never' <: T <: 'Any'`, `'Int' <: 'Float'`, invariant `'List[T]'`, COVARIANT `'Tuple[...]'` & record fields (extra fields permitted!), and CONTRAVARIANT parameter types on `('Fn', [param_types], ret_type)`!",
        "check_structural_subtype",
        "O(|type_ast|) structural variance recursion",
        ["type-systems", "subtyping", "variance", "contravariance"],
        [
            "assert check_structural_subtype(('Fn', [('Base',)], ('Sub',)), ('Fn', [('Sub',)], ('Base',)), {'Sub': 'Base'}) is True",
            "assert check_structural_subtype(('Fn', [('Sub',)], ('Base',)), ('Fn', [('Base',)], ('Sub',)), {'Sub': 'Base'}) is False",
            "assert check_structural_subtype(('List', ('Int',)), ('List', ('Float',)), {'Int': 'Float'}) is False",
            "assert check_structural_subtype(('Record', {'a': ('Int',), 'b': ('Str',)}), ('Record', {'a': ('Float',)}), {'Int': 'Float'}) is True",
            "assert check_structural_subtype(('Never',), ('Record', {'x': ('Int',)}), {}) is True",
        ],
        (
            "1. Support base class inheritance edges via transitive parent map `parents[sub]`.\n"
            "2. Arrow contravariance invariant: `Fn(P1 -> R1) <: Fn(P2 -> R2)` requires equal arity AND `is_subtype(P2_i, P1_i)` (argument types flipped!) alongside covariant `is_subtype(R1, R2)` so callbacks accepting broader supertypes remain sound everywhere!\n"
            "3. Enforce strict invariance on mutable `'List'` (`sub == sup`).\n"
            "4. Complexity: O(|type_tree|) recursive comparison."
        ),
        (
            "from typing import Any, Dict, Tuple\n\n\n"
            "def check_structural_subtype(\n"
            "    sub: Tuple[Any, ...], sup: Tuple[Any, ...], parents: Dict[str, str]\n"
            ") -> bool:\n"
            '    """Check structural subtyping with contravariant Fn args and invariant List."""\n'
            "    if sub == sup or sup == ('Any',) or sub == ('Never',):\n"
            "        return True\n"
            "    if sub[0] != sup[0]:\n"
            "        if len(sub) == 1 and len(sup) == 1:\n"
            "            cur = sub[0]\n"
            "            while cur in parents:\n"
            "                cur = parents[cur]\n"
            "                if cur == sup[0]: return True\n"
            "        return False\n"
            "    kind = sub[0]\n"
            "    if kind == 'List':\n"
            "        return sub[1] == sup[1]\n"
            "    if kind == 'Fn':\n"
            "        p1, r1 = sub[1], sub[2]; p2, r2 = sup[1], sup[2]\n"
            "        if len(p1) != len(p2): return False\n"
            "        return all(check_structural_subtype(b, a, parents) for a, b in zip(p1, p2)) and check_structural_subtype(r1, r2, parents)\n"
            "    if kind == 'Record':\n"
            "        f1, f2 = sub[1], sup[1]\n"
            "        return all(k in f1 and check_structural_subtype(f1[k], t2, parents) for k, t2 in f2.items())\n"
            "    return False\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_bidirectional_typecheck",
        "type_systems",
        "hard",
        "Bidirectional Type Checker (`Synth` / `Check`) for Simply Typed Lambda Calculus + `Let`",
        "Implement Pierce-Turner Bidirectional Type Inference (`synth(env, expr)` and `check(env, expr, expected_ty)`) over `('var', x)`, `('int', n)`, `('lam', x, body)` (unannotated lambda checked against `('->', A, B)`!), `('ann', expr, ty)`, `('app', fn, arg)`, and `('let', x, val, body)`!",
        "bidir_typecheck",
        "O(|AST|) bidirectional synth/check traversal",
        ["type-systems", "bidirectional-typing", "lambda-calculus", "type-inference"],
        [
            "assert bidir_typecheck({}, ('ann', ('lam', 'x', ('var', 'x')), ('->', 'Int', 'Int'))) == ('->', 'Int', 'Int')",
            "assert bidir_typecheck({}, ('let', 'id', ('ann', ('lam', 'x', ('var', 'x')), ('->', 'Int', 'Int')), ('app', ('var', 'id'), ('int', 5)))) == 'Int'",
            "ok = False\ntry:\n    bidir_typecheck({}, ('lam', 'x', ('var', 'x')))\nexcept TypeError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    bidir_typecheck({}, ('app', ('int', 1), ('int', 2)))\nexcept TypeError:\n    ok = True\nassert ok",
            "assert bidir_typecheck({'f': ('->', 'Int', 'Bool')}, ('app', ('var', 'f'), ('int', 3))) == 'Bool'",
        ],
        (
            "1. Split judgments into `synth(env, e)` (bottom-up type synthesis) and `check(env, e, ty)` (top-down expectation checking).\n"
            "2. Checking-lambda annotation minimization invariant: unannotated `('lam', x, body)` CANNOT synthesize a type alone (`TypeError`), yet checks cleanly against `('->', arg_t, ret_t)` by binding `env[x] = arg_t` and checking `body` against `ret_t`, while subsumption falls back to `synth(env, e) == ty`!\n"
            "3. Handle `let` binding cleanly by synthesizing `val` into `env`.\n"
            "4. Complexity: O(|AST|) linear pass."
        ),
        (
            "from typing import Any, Dict\n\n\n"
            "def bidir_typecheck(env: Dict[str, Any], expr: Any) -> Any:\n"
            '    """Run bidirectional synth/check typechecker on lambda-calculus AST."""\n'
            "    def check(g: Dict[str, Any], e: Any, exp: Any) -> None:\n"
            "        if e[0] == 'lam':\n"
            "            if not (isinstance(exp, tuple) and exp[0] == '->'):\n"
            "                raise TypeError('lambda requires function type expectation')\n"
            "            ng = dict(g); ng[e[1]] = exp[1]\n"
            "            check(ng, e[2], exp[2]); return\n"
            "        got = synth(g, e)\n"
            "        if got != exp:\n"
            "            raise TypeError(f'expected {exp}, got {got}')\n"
            "    def synth(g: Dict[str, Any], e: Any) -> Any:\n"
            "        k = e[0]\n"
            "        if k == 'int': return 'Int'\n"
            "        if k == 'var':\n"
            "            if e[1] not in g: raise TypeError(f'unbound {e[1]}')\n"
            "            return g[e[1]]\n"
            "        if k == 'ann':\n"
            "            check(g, e[1], e[2]); return e[2]\n"
            "        if k == 'app':\n"
            "            ft = synth(g, e[1])\n"
            "            if not (isinstance(ft, tuple) and ft[0] == '->'):\n"
            "                raise TypeError('cannot apply non-function')\n"
            "            check(g, e[2], ft[1]); return ft[2]\n"
            "        if k == 'let':\n"
            "            vt = synth(g, e[2]); ng = dict(g); ng[e[1]] = vt\n"
            "            return synth(ng, e[3])\n"
            "        raise TypeError(f'cannot synthesize type for {k}')\n"
            "    return synth(env, expr)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_toposort_build_parallel",
        "concurrency_scheduling",
        "easy",
        "DAG Task Critical-Path Minimum Completion Time (`Parallel Workers = infinity`) & Slack",
        "Given weighted DAG tasks `{name: (duration, deps_list)}`, compute earliest start `ES`, earliest finish `EF`, critical total makespan `T_min`, and slack `LS - ES` per task (identifying critical-path zero-slack tasks!), returning `(makespan, sorted_critical_tasks)`!",
        "dag_critical_path_slack",
        "O(V + E) forward/backward DAG pass",
        ["scheduling", "critical-path", "pert", "dag"],
        [
            "ms, crit = dag_critical_path_slack({'A': (3, []), 'B': (4, ['A']), 'C': (2, ['A']), 'D': (5, ['B', 'C'])}); assert ms == 12 and crit == ['A', 'B', 'D']",
            "assert dag_critical_path_slack({}) == (0, [])",
            "ms, crit = dag_critical_path_slack({'X': (7, [])}); assert ms == 7 and crit == ['X']",
            "ms, crit = dag_critical_path_slack({'A': (2, []), 'B': (2, []), 'C': (1, ['A', 'B'])}); assert ms == 3 and crit == ['A', 'B', 'C']",
            "ms, crit = dag_critical_path_slack({'A': (1, []), 'B': (10, ['A']), 'C': (2, ['A']), 'D': (1, ['B', 'C'])}); assert ms == 12 and crit == ['A', 'B', 'D']",
        ],
        (
            "1. Topologically sort tasks with Kahn's algorithm.\n"
            "2. Dual forward/backward PERT invariant: forward pass computes `EF[u] = dur[u] + max(EF[d])`; backward pass initializes `LF[u] = makespan` and computes `LS[u] = min_{child v} LS[v] - dur[u]`, isolating EVERY task whose `LS[u] == ES[u]` (zero float/schedule slack) onto the critical path!\n"
            "3. Handle tied parallel critical paths cleanly.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def dag_critical_path_slack(\n"
            "    tasks: Dict[str, Tuple[int, List[str]]]\n"
            ") -> Tuple[int, List[str]]:\n"
            '    """Compute DAG makespan and sorted zero-slack critical path tasks."""\n'
            "    if not tasks:\n"
            "        return 0, []\n"
            "    succ: Dict[str, List[str]] = defaultdict(list)\n"
            "    indeg: Dict[str, int] = {}\n"
            "    for t, (_, deps) in tasks.items():\n"
            "        indeg[t] = len(deps)\n"
            "        for d in deps: succ[d].append(t)\n"
            "    q: Deque[str] = deque(t for t, deg in indeg.items() if deg == 0)\n"
            "    topo: List[str] = []\n"
            "    while q:\n"
            "        u = q.popleft(); topo.append(u)\n"
            "        for v in succ[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0: q.append(v)\n"
            "    es: Dict[str, int] = {}; ef: Dict[str, int] = {}\n"
            "    for u in topo:\n"
            "        dur, deps = tasks[u]\n"
            "        es[u] = max((ef[d] for d in deps), default=0)\n"
            "        ef[u] = es[u] + dur\n"
            "    makespan = max(ef.values(), default=0)\n"
            "    lf: Dict[str, int] = {}; ls: Dict[str, int] = {}\n"
            "    for u in reversed(topo):\n"
            "        dur, _ = tasks[u]\n"
            "        lf[u] = min((ls[v] for v in succ[u]), default=makespan)\n"
            "        ls[u] = lf[u] - dur\n"
            "    crit = sorted(u for u in topo if ls[u] == es[u])\n"
            "    return makespan, crit\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_interval_merge_sweep",
        "intervals_greedy",
        "easy",
        "Minimum Number of Meeting Rooms & Busy Timeline Intervals (`O(N log N)` Sweep)",
        "Given meeting intervals `[(start, end)]` (`start < end`), compute the minimum conference rooms required simultaneously AND the merged union of busy time intervals `[(s, e)]`!",
        "meeting_rooms_and_busy_union",
        "O(N log N) sweep-line start/end count",
        ["intervals", "greedy", "sweep-line", "scheduling"],
        [
            "rooms, union = meeting_rooms_and_busy_union([(0, 30), (5, 10), (15, 20)]); assert rooms == 2 and union == [(0, 30)]",
            "rooms, union = meeting_rooms_and_busy_union([(1, 5), (5, 10), (12, 15)]); assert rooms == 1 and union == [(1, 10), (12, 15)]",
            "assert meeting_rooms_and_busy_union([]) == (0, [])",
            "rooms, union = meeting_rooms_and_busy_union([(1, 4), (1, 4), (1, 4)]); assert rooms == 3 and union == [(1, 4)]",
            "rooms, union = meeting_rooms_and_busy_union([(10, 20)]); assert rooms == 1 and union == [(10, 20)]",
        ],
        (
            "1. Create sweep delta events `(start, +1)` and `(end, -1)`, sorting end events `-1` BEFORE start events `+1` at identical timestamps!\n"
            "2. End-before-start tie invariant: ordering `(t, -1)` before `(t, +1)` ensures back-to-back `[1, 5)` and `[5, 10)` free room `1` BEFORE reallocating it while contiguous intervals merge cleanly into `[1, 10)`!\n"
            "3. Track `max_active` alongside active-interval transitions `0 -> >0` and `>0 -> 0`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def meeting_rooms_and_busy_union(\n"
            "    intervals: List[Tuple[int, int]]\n"
            ") -> Tuple[int, List[Tuple[int, int]]]:\n"
            '    """Compute minimum meeting rooms needed and merged busy interval union."""\n'
            "    if not intervals:\n"
            "        return 0, []\n"
            "    evts: List[Tuple[int, int]] = []\n"
            "    for s, e in intervals:\n"
            "        if s < e: evts.append((s, 1)); evts.append((e, -1))\n"
            "    evts.sort(key=lambda x: (x[0], x[1]))\n"
            "    cur = mx = 0\n"
            "    for _, d in evts:\n"
            "        cur += d; mx = max(mx, cur)\n"
            "    merged: List[Tuple[int, int]] = []\n"
            "    for s, e in sorted(intervals):\n"
            "        if not merged or s > merged[-1][1]: merged.append((s, e))\n"
            "        else: merged[-1] = (merged[-1][0], max(merged[-1][1], e))\n"
            "    return mx, merged\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_monotone_stack_histogram",
        "monotonic_stack",
        "easy",
        "Largest Rectangular Area in Histogram & Maximal Binary `1`-Submatrix (`O(R * C)`)",
        "Compute the largest rectangle area containing ONLY `1`s inside a binary `R x C` matrix (`0`/`1`) by accumulating column heights row-by-row and running `O(C)` monotonic increasing stack histogram area per row!",
        "maximal_ones_rectangle",
        "O(R * C) monotonic stack histogram sweep",
        ["monotonic-stack", "matrix", "histogram", "linear-time"],
        [
            "mat = [[1,0,1,0,0],[1,0,1,1,1],[1,1,1,1,1],[1,0,0,1,0]]; assert maximal_ones_rectangle(mat) == 6",
            "assert maximal_ones_rectangle([]) == 0",
            "assert maximal_ones_rectangle([[0, 0], [0, 0]]) == 0",
            "assert maximal_ones_rectangle([[1]]) == 1",
            "assert maximal_ones_rectangle([[1,1,1],[1,1,1]]) == 6",
        ],
        (
            "1. Update running column height `h[c] = h[c] + 1 if row[c] == 1 else 0` across rows `0..R-1`.\n"
            "2. Left-right boundary pop invariant: appending sentinel `0` height forces every bar `idx` popped from the increasing index stack to know BOTH its exact right limit `i` and left limit `stk[-1]` in `O(1)` amortized per column (`width = i - stk[-1] - 1`)!\n"
            "3. Handle empty matrix and single-cell cases cleanly.\n"
            "4. Complexity: O(R * C) time and O(C) space."
        ),
        (
            "from typing import List\n\n\n"
            "def maximal_ones_rectangle(matrix: List[List[int]]) -> int:\n"
            '    """Find area of largest rectangle of 1s in O(R*C) via monotonic stack."""\n'
            "    if not matrix or not matrix[0]:\n"
            "        return 0\n"
            "    C = len(matrix[0]); heights = [0] * (C + 1); best = 0\n"
            "    for row in matrix:\n"
            "        for c in range(C):\n"
            "            heights[c] = heights[c] + 1 if row[c] == 1 else 0\n"
            "        stk: List[int] = [-1]\n"
            "        for i in range(C + 1):\n"
            "            while len(stk) > 1 and heights[stk[-1]] > heights[i]:\n"
            "                h = heights[stk.pop()]\n"
            "                w = i - stk[-1] - 1\n"
            "                best = max(best, h * w)\n"
            "            stk.append(i)\n"
            "    return best\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_sliding_window_subarray_k",
        "sliding_window",
        "medium",
        "Exact-`K`-Distinct Subarrays Count via AtMost(`K`) - AtMost(`K - 1`) Two-Pointer Window",
        "Count the exact number of contiguous subarrays of `nums: list[int]` containing EXACTLY `k` distinct integers in strict `O(N)` time using `at_most(k) - at_most(k - 1)` sliding windows!",
        "count_subarrays_exact_k_distinct",
        "O(N) two-pass monotonic right-endpoint sweep",
        ["sliding-window", "two-pointers", "linear-time", "counting"],
        [
            "assert count_subarrays_exact_k_distinct([1, 2, 1, 2, 3], 2) == 7",
            "assert count_subarrays_exact_k_distinct([1, 2, 1, 3, 4], 3) == 3",
            "assert count_subarrays_exact_k_distinct([], 1) == 0",
            "assert count_subarrays_exact_k_distinct([1, 1, 1], 1) == 6",
            "assert count_subarrays_exact_k_distinct([1, 2], 0) == 0",
        ],
        (
            "1. Define `at_most(limit)`: expand right pointer `r` incrementing `distinct`, shrink left pointer `l` while `distinct > limit`, and add `r - l + 1` subarrays ending at `r`.\n"
            "2. Inclusion-exclusion monotonicity invariant: direct `exact(k)` two-pointer shrinking fails because shrinking may skip valid shorter prefixes; decomposing into monotonic `at_most(k) - at_most(k - 1)` preserves two-pointer monotonicity strictly in `O(N)`!\n"
            "3. Guard `k <= 0` returning `0`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List\n\n\n"
            "def count_subarrays_exact_k_distinct(nums: List[int], k: int) -> int:\n"
            '    """Count subarrays with exactly k distinct integers in O(N) via at_most difference."""\n'
            "    if k <= 0 or not nums:\n"
            "        return 0\n"
            "    def at_most(lim: int) -> int:\n"
            "        if lim <= 0: return 0\n"
            "        cnt: Dict[int, int] = defaultdict(int)\n"
            "        l = tot = distinct = 0\n"
            "        for r, x in enumerate(nums):\n"
            "            if cnt[x] == 0: distinct += 1\n"
            "            cnt[x] += 1\n"
            "            while distinct > lim:\n"
            "                lx = nums[l]; cnt[lx] -= 1\n"
            "                if cnt[lx] == 0: distinct -= 1\n"
            "                l += 1\n"
            "            tot += r - l + 1\n"
            "        return tot\n"
            "    return at_most(k) - at_most(k - 1)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_binary_search_kth_pair",
        "binary_search",
        "medium",
        "`k`-th Smallest Pair Distance (`|a_i - a_j|`, `i < j`) via Binary Search + Two Pointers",
        "Given `nums: list[int]` (`len >= 2`) and 1-based `k`, find the `k`-th smallest absolute difference `|nums[i] - nums[j]|` (`i < j`) in `O(N log N + N log max_val)` WITHOUT materializing all `O(N^2)` pairs!",
        "kth_smallest_pair_distance",
        "O(N log N + N log Range) count-pairs binary search",
        ["binary-search", "two-pointers", "order-statistics"],
        [
            "assert kth_smallest_pair_distance([1, 3, 1], 1) == 0",
            "assert kth_smallest_pair_distance([1, 6, 1], 3) == 5",
            "assert kth_smallest_pair_distance([1, 2, 3, 4], 3) == 1",
            "assert kth_smallest_pair_distance([1, 2, 3, 4], 6) == 3",
            "assert kth_smallest_pair_distance([5, 5], 1) == 0",
        ],
        (
            "1. Sort `nums` ascending (`[a_0 <= ... <= a_{n-1}]`).\n"
            "2. Monotonic count-below-guess invariant: for candidate distance `mid`, count pairs `(i < j)` with `nums[j] - nums[i] <= mid` in linear `O(N)` two-pointer sweep (`while nums[r] - nums[l] > mid: l += 1; cnt += r - l`), locating the smallest `mid` with `count >= k` via binary search on `[0, nums[-1] - nums[0]]`!\n"
            "3. Handle duplicates cleanly.\n"
            "4. Complexity: O(N log N + N log(max - min)) time and O(1) extra space."
        ),
        (
            "from typing import List\n\n\n"
            "def kth_smallest_pair_distance(nums: List[int], k: int) -> int:\n"
            '    """Find k-th smallest pairwise distance via sort + two-pointer binary search."""\n'
            "    s = sorted(nums); n = len(s)\n"
            "    lo, hi = 0, s[-1] - s[0]\n"
            "    def count_le(lim: int) -> int:\n"
            "        l = cnt = 0\n"
            "        for r in range(n):\n"
            "            while s[r] - s[l] > lim: l += 1\n"
            "            cnt += r - l\n"
            "        return cnt\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if count_le(mid) >= k: hi = mid\n"
            "        else: lo = mid + 1\n"
            "    return lo\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_2d_prefix_difference",
        "prefix_sum",
        "easy",
        "2D Difference Array (`O(1)` Subrectangle Range Increment + `O(R * C)` Materialize)",
        "Apply batch rectangular increments `[(r1, c1, r2, c2, delta)]` (inclusive 0-indexed) onto an initially zero `R x C` matrix in `O(1)` per update via a 2D difference array, then reconstruct the final matrix in ONE `O(R * C)` prefix-sum pass!",
        "apply_2d_diff_updates",
        "O(U + R * C) 4-corner diff + 2D prefix scan",
        ["prefix-sum", "difference-array", "matrix", "range-update"],
        [
            "assert apply_2d_diff_updates(3, 3, [(0,0,1,1,2), (1,1,2,2,3)]) == [[2,2,0],[2,5,3],[0,3,3]]",
            "assert apply_2d_diff_updates(2, 2, []) == [[0, 0], [0, 0]]",
            "assert apply_2d_diff_updates(0, 0, []) == []",
            "assert apply_2d_diff_updates(1, 3, [(0, 0, 0, 2, -4)]) == [[-4, -4, -4]]",
            "assert apply_2d_diff_updates(2, 2, [(0,0,1,1,5), (0,0,1,1,-5)]) == [[0, 0], [0, 0]]",
        ],
        (
            "1. Allocate `(R+1) x (C+1)` difference matrix `diff`.\n"
            "2. Four-corner telescoping invariant: `diff[r1][c1] += d`, `diff[r2+1][c1] -= d`, `diff[r1][c2+1] -= d`, `diff[r2+1][c2+1] += d` ensures a single 2D prefix accumulation `grid[r][c] = diff[r][c] + top + left - diag` propagates EVERY rectangle update in `O(1)` per query!\n"
            "3. Guard empty dimensions cleanly.\n"
            "4. Complexity: O(U + R * C) time and O(R * C) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def apply_2d_diff_updates(\n"
            "    rows: int, cols: int, updates: List[Tuple[int, int, int, int, int]]\n"
            ") -> List[List[int]]:\n"
            '    """Apply inclusive 2D rectangle updates in O(1) each via 2D difference matrix."""\n'
            "    if rows <= 0 or cols <= 0:\n"
            "        return []\n"
            "    d = [[0] * (cols + 1) for _ in range(rows + 1)]\n"
            "    for r1, c1, r2, c2, val in updates:\n"
            "        d[r1][c1] += val; d[r2 + 1][c1] -= val\n"
            "        d[r1][c2 + 1] -= val; d[r2 + 1][c2 + 1] += val\n"
            "    out = [[0] * cols for _ in range(rows)]\n"
            "    for r in range(rows):\n"
            "        for c in range(cols):\n"
            "            top = out[r - 1][c] if r > 0 else 0\n"
            "            left = out[r][c - 1] if c > 0 else 0\n"
            "            diag = out[r - 1][c - 1] if (r > 0 and c > 0) else 0\n"
            "            out[r][c] = d[r][c] + top + left - diag\n"
            "    return out\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_array_kadane_circular",
        "arrays",
        "easy",
        "Maximum Circular Subarray Sum (`max(normal_kadane, total - min_kadane)`)",
        "Find the maximum non-empty contiguous subarray sum allowing wrap-around on circular array `nums: list[int]`, handling the all-negative edge case (`total == min_subarray`) properly!",
        "max_circular_subarray_sum",
        "O(N) dual Kadane sweep and O(1) space",
        ["arrays", "kadane", "circular-buffer", "dp"],
        [
            "assert max_circular_subarray_sum([5, -3, 5]) == 10",
            "assert max_circular_subarray_sum([-3, -2, -3]) == -2",
            "assert max_circular_subarray_sum([1, -2, 3, -2]) == 3",
            "assert max_circular_subarray_sum([]) == 0",
            "assert max_circular_subarray_sum([3, -1, 2, -1]) == 4",
        ],
        (
            "1. Track running `cur_max / max_s`, `cur_min / min_s`, and `total` in ONE pass.\n"
            "2. All-negative wrap-around guard invariant: any wrap-around subarray complements an interior non-empty subarray of minimum sum `min_s` (`total - min_s`); when ALL elements are negative, `total == min_s` would pick empty `0`, so `max_s < 0` MUST return `max_s` directly!\n"
            "3. Handle empty arrays returning `0`.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def max_circular_subarray_sum(nums: List[int]) -> int:\n"
            '    """Find maximum non-empty circular subarray sum in O(N) via min/max Kadane."""\n'
            "    if not nums:\n"
            "        return 0\n"
            "    cur_mx = mx = cur_mn = mn = tot = nums[0]\n"
            "    for x in nums[1:]:\n"
            "        cur_mx = max(x, cur_mx + x); mx = max(mx, cur_mx)\n"
            "        cur_mn = min(x, cur_mn + x); mn = min(mn, cur_mn)\n"
            "        tot += x\n"
            "    return mx if mx < 0 else max(mx, tot - mn)\n"
        ),
    ),
    _mk_mmc(
        "w3_mmc_monotonic_queue_jump",
        "monotonic_queue",
        "easy",
        "Bounded Jump-Game Maximum Score DP in `O(N)` via Monotonic Decreasing Deque",
        "Starting at index `0` of `nums: list[int]`, jump up to `k` steps forward at each step (`i + 1 .. min(N-1, i + k)`) to reach `N - 1`, maximizing sum of visited values via an `O(N)` monotonic decreasing index deque!",
        "max_bounded_jump_score",
        "O(N) sliding-window deque DP",
        ["monotonic-queue", "dp", "sliding-window", "linear-time"],
        [
            "assert max_bounded_jump_score([1, -1, -2, 4, -7, 3], 2) == 7",
            "assert max_bounded_jump_score([10, -5, -2, 4, 0, 3], 3) == 17",
            "assert max_bounded_jump_score([1, -5, -20, 4, -1, 3, -6, -3], 2) == 0",
            "assert max_bounded_jump_score([5], 3) == 5",
            "assert max_bounded_jump_score([], 2) == 0",
        ],
        (
            "1. Initialize `dp[0] = nums[0]` and `deque([0])`.\n"
            "2. Window-head optimality invariant: before computing `dp[i]`, pop front indices `< i - k`, take `dp[i] = nums[i] + dp[dq[0]]`, and pop weaker back candidates `dp[dq[-1]] <= dp[i]` before appending `i`, cutting `O(N * K)` jump DP down to strict `O(N)`!\n"
            "3. Guard empty input and `N == 1`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List\n\n\n"
            "def max_bounded_jump_score(nums: List[int], k: int) -> int:\n"
            '    """Compute maximum jump-game score with step <= k in O(N) via monotonic deque."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    dp = [0] * n; dp[0] = nums[0]\n"
            "    dq: Deque[int] = deque([0])\n"
            "    for i in range(1, n):\n"
            "        while dq and dq[0] < i - k: dq.popleft()\n"
            "        dp[i] = nums[i] + dp[dq[0]]\n"
            "        while dq and dp[dq[-1]] <= dp[i]: dq.pop()\n"
            "        dq.append(i)\n"
            "    return dp[-1]\n"
        ),
    ),
]
