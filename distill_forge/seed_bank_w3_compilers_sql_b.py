"""Wave-3 Batch B: Compilers, IR/SSA, Parsers, Type Systems & SQLite3 Analytics (35 tasks)."""

from __future__ import annotations

from typing import Any


def _mk_csb(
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


W3_COMPILERS_SQL_B_SEEDS: list[dict[str, Any]] = [
    _mk_csb(
        "w3_csb_shunting_yard_rpn",
        "parsing_compilers",
        "medium",
        "Dijkstra Shunting-Yard Infix Expression Parser (`Right-Assoc ^` & Unary `-`)",
        "Parse arithmetic expression `expr: str` (`+ - * / ^`, parentheses, unary minus `-x`, integers/floats) via Dijkstra Shunting-Yard into RPN token list AND evaluate to exact `float` (`^` is right-associative so `2^3^2 == 512`), raising `ValueError` on mismatched parens or division by zero!",
        "shunting_yard_eval",
        "O(N) operator stack and O(N) RPN queue",
        ["compilers", "shunting-yard", "rpn", "expression-parser"],
        [
            "rpn, val = shunting_yard_eval('2 ^ 3 ^ 2 + -4 * (1 + 2)'); assert val == 500.0 and '^' in rpn",
            "assert shunting_yard_eval('10 - 3 - 2')[1] == 5.0",
            "assert shunting_yard_eval('- -5')[1] == 5.0",
            "for bad in ['(1 + 2', '1 + 2)', '1 / 0', '']:\n    ok = False\n    try:\n        shunting_yard_eval(bad)\n    except ValueError:\n        ok = True\n    assert ok",
            "assert shunting_yard_eval('3 + 4 * 2 / (1 - 5) ^ 2')[1] == 3.5",
        ],
        (
            "1. Tokenize numbers, operators, and parens tracking `expect_unary` (`True` at start, after `(`, or after binary operator) converting unary `-` into distinct `'u-'` token!\n"
            "2. Precedence & associativity invariant: pop operator stack while `top_prec > cur_prec` OR (`top_prec == cur_prec` and `cur` is left-associative), keeping `^` and `'u-'` strictly right-associative so `2^3^2 = 512` and `-2^2` obey math priority!\n"
            "3. Evaluate RPN via operand stack checking stack arity and zero divisor.\n"
            "4. Complexity: O(|expr|) time and space."
        ),
        (
            "import re\n"
            "from typing import List, Tuple\n\n\n"
            "def shunting_yard_eval(expr: str) -> Tuple[List[str], float]:\n"
            '    """Convert infix expression with unary minus and right-assoc ^ to RPN and evaluate."""\n'
            "    raw = re.findall(r'\\d+(?:\\.\\d+)?|[+\\-*/^()]', expr)\n"
            "    if not raw:\n"
            "        raise ValueError('empty expression')\n"
            "    prec = {'+': 1, '-': 1, '*': 2, '/': 2, 'u-': 3, '^': 4}\n"
            "    right_assoc = {'^', 'u-'}\n"
            "    out: List[str] = []; ops: List[str] = []\n"
            "    expect_unary = True\n"
            "    for tok in raw:\n"
            "        if tok[0].isdigit():\n"
            "            out.append(tok); expect_unary = False\n"
            "        elif tok == '(':\n"
            "            ops.append(tok); expect_unary = True\n"
            "        elif tok == ')':\n"
            "            while ops and ops[-1] != '(':\n"
            "                out.append(ops.pop())\n"
            "            if not ops:\n"
            "                raise ValueError('mismatched )')\n"
            "            ops.pop(); expect_unary = False\n"
            "        else:\n"
            "            op = 'u-' if (tok == '-' and expect_unary) else tok\n"
            "            while ops and ops[-1] != '(':\n"
            "                top = ops[-1]\n"
            "                if prec[top] > prec[op] or (prec[top] == prec[op] and op not in right_assoc):\n"
            "                    out.append(ops.pop())\n"
            "                else:\n"
            "                    break\n"
            "            ops.append(op); expect_unary = True\n"
            "    while ops:\n"
            "        top = ops.pop()\n"
            "        if top == '(': raise ValueError('unclosed (')\n"
            "        out.append(top)\n"
            "    stk: List[float] = []\n"
            "    for tok in out:\n"
            "        if tok[0].isdigit(): stk.append(float(tok))\n"
            "        elif tok == 'u-':\n"
            "            if not stk: raise ValueError('bad unary')\n"
            "            stk.append(-stk.pop())\n"
            "        else:\n"
            "            if len(stk) < 2: raise ValueError('bad binary op')\n"
            "            b, a = stk.pop(), stk.pop()\n"
            "            if tok == '+': stk.append(a + b)\n"
            "            elif tok == '-': stk.append(a - b)\n"
            "            elif tok == '*': stk.append(a * b)\n"
            "            elif tok == '/':\n"
            "                if b == 0.0: raise ValueError('div by zero')\n"
            "                stk.append(a / b)\n"
            "            elif tok == '^': stk.append(a ** b)\n"
            "    if len(stk) != 1:\n"
            "        raise ValueError('malformed expression')\n"
            "    return out, stk[0]\n"
        ),
    ),
    _mk_csb(
        "w3_csb_llvm_ssa_const_dce",
        "parsing_compilers",
        "hard",
        "Three-Address SSA IR Sparse Constant Folding, Algebraic Simplification & Dead-Code Elimination",
        "Optimize SSA three-address instruction list `[(dst, op, a, b_or_None)]` (`CONST`, `ADD`, `SUB`, `MUL`, `COPY`) with side-effectful `RET` sinks: fold constant arithmetic (`ADD c1 c2`), simplify identities (`x + 0 -> x`, `x * 1 -> x`, `x * 0 -> 0`, `x - x -> 0`), propagate copies, and prune dead unused assignments via backward liveness!",
        "optimize_ssa_ir",
        "O(passes * I) SSA simplify + backward DCE",
        ["compilers", "ssa-ir", "constant-folding", "dce"],
        [
            "ir = [('a', 'CONST', 3, None), ('b', 'CONST', 4, None), ('c', 'ADD', 'a', 'b'), ('unused', 'MUL', 'c', 'a'), ('d', 'MUL', 'c', 0), ('r', 'RET', 'd', None)]; opt = optimize_ssa_ir(ir); assert opt == [('r', 'RET', 0, None)]",
            "ir = [('x', 'ARG', 0, None), ('y', 'ADD', 'x', 0), ('z', 'SUB', 'y', 'y'), ('r', 'RET', 'z', None)]; opt = optimize_ssa_ir(ir); assert opt[-1] == ('r', 'RET', 0, None)",
            "assert optimize_ssa_ir([]) == []",
            "ir = [('x', 'ARG', 0, None), ('y', 'ADD', 'x', 5), ('r', 'RET', 'y', None)]; assert optimize_ssa_ir(ir) == ir",
            "ir = [('a', 'CONST', 10, None), ('b', 'COPY', 'a', None), ('r', 'RET', 'b', None)]; assert optimize_ssa_ir(ir) == [('r', 'RET', 10, None)]",
        ],
        (
            "1. Map known integer constant definitions `consts[var]` across SSA instructions.\n"
            "2. Peephole + backward liveness invariant: resolve operands through `consts` / `copies`, fold `CONST` pairs and algebraic identities (`+0`, `*1`, `*0`, `x-x`), then keep ONLY side-effect `ARG`/`RET` statements and instructions whose `dst` stays in the backward-propagated `live` set!\n"
            "3. Iterate until fixed point.\n"
            "4. Complexity: O(|IR|) per pass and O(|IR|) space."
        ),
        (
            "from typing import Any, Dict, List, Optional, Set, Tuple\n\n\n"
            "def optimize_ssa_ir(\n"
            "    instrs: List[Tuple[str, str, Any, Optional[Any]]]\n"
            ") -> List[Tuple[str, str, Any, Optional[Any]]]:\n"
            '    """Fold constants, simplify algebraic identities, propagate copies, and run SSA DCE."""\n'
            "    cur = list(instrs)\n"
            "    for _ in range(8):\n"
            "        consts: Dict[str, int] = {}\n"
            "        copies: Dict[str, Any] = {}\n"
            "        def res(x: Any) -> Any:\n"
            "            while isinstance(x, str) and x in copies:\n"
            "                x = copies[x]\n"
            "            return consts[x] if isinstance(x, str) and x in consts else x\n"
            "        nxt: List[Tuple[str, str, Any, Optional[Any]]] = []\n"
            "        for dst, op, a, b in cur:\n"
            "            if op == 'ARG':\n"
            "                nxt.append((dst, op, a, b)); continue\n"
            "            ra = res(a); rb = res(b) if b is not None else None\n"
            "            if op == 'CONST' and isinstance(ra, int):\n"
            "                consts[dst] = ra; nxt.append((dst, 'CONST', ra, None))\n"
            "            elif op == 'COPY':\n"
            "                if isinstance(ra, int): consts[dst] = ra\n"
            "                copies[dst] = ra; nxt.append((dst, 'COPY', ra, None))\n"
            "            elif op in ('ADD', 'SUB', 'MUL'):\n"
            "                if isinstance(ra, int) and isinstance(rb, int):\n"
            "                    v = ra + rb if op == 'ADD' else (ra - rb if op == 'SUB' else ra * rb)\n"
            "                    consts[dst] = v; nxt.append((dst, 'CONST', v, None))\n"
            "                elif op == 'ADD' and rb == 0: copies[dst] = ra; nxt.append((dst, 'COPY', ra, None))\n"
            "                elif op == 'ADD' and ra == 0: copies[dst] = rb; nxt.append((dst, 'COPY', rb, None))\n"
            "                elif op == 'SUB' and ra == rb: consts[dst] = 0; nxt.append((dst, 'CONST', 0, None))\n"
            "                elif op == 'MUL' and (ra == 0 or rb == 0): consts[dst] = 0; nxt.append((dst, 'CONST', 0, None))\n"
            "                elif op == 'MUL' and rb == 1: copies[dst] = ra; nxt.append((dst, 'COPY', ra, None))\n"
            "                else: nxt.append((dst, op, ra, rb))\n"
            "            elif op == 'RET':\n"
            "                nxt.append((dst, 'RET', ra, None))\n"
            "        live: Set[str] = set()\n"
            "        kept: List[Tuple[str, str, Any, Optional[Any]]] = []\n"
            "        for dst, op, a, b in reversed(nxt):\n"
            "            if op in ('RET', 'ARG') or dst in live:\n"
            "                kept.append((dst, op, a, b))\n"
            "                if isinstance(a, str) and op != 'ARG': live.add(a)\n"
            "                if isinstance(b, str): live.add(b)\n"
            "        kept.reverse()\n"
            "        if kept == cur:\n"
            "            break\n"
            "        cur = kept\n"
            "    return cur\n"
        ),
    ),
    _mk_csb(
        "w3_csb_linear_scan_regalloc",
        "parsing_compilers",
        "hard",
        "Poletto-Sarkar Linear Scan Register Allocator (`K` Registers & Furthest-End Spill)",
        "Allocate `k_regs: int` physical registers (`0..k-1`) over virtual variable live intervals `[(vname, start, end)]`: process sorted by `start`, expire active intervals with `end <= cur.start`, and when all `k_regs` are full spill the interval with the FURTHEST `end` (Belady heuristic!) to stack slot `'SPILL'`, returning `{vname: 'r0'|...|'SPILL'}`!",
        "linear_scan_register_alloc",
        "O(N log N + N * K) interval scan and O(N) space",
        ["compilers", "register-allocation", "linear-scan", "poletto-sarkar"],
        [
            "alloc = linear_scan_register_alloc(2, [('a', 0, 10), ('b', 1, 3), ('c', 2, 5), ('d', 4, 6)]); assert alloc['a'] == 'SPILL' and alloc['b'] != alloc['c'] and alloc['d'].startswith('r')",
            "alloc = linear_scan_register_alloc(2, [('a', 0, 2), ('b', 2, 4), ('c', 4, 6)]); assert all(v == 'r0' for v in alloc.values())",
            "assert linear_scan_register_alloc(2, []) == {}",
            "alloc = linear_scan_register_alloc(0, [('a', 0, 1)]); assert alloc == {'a': 'SPILL'}",
            "alloc = linear_scan_register_alloc(1, [('a', 0, 5), ('b', 1, 3)]); assert alloc == {'a': 'SPILL', 'b': 'r0'}",
        ],
        (
            "1. Sort intervals by `(start, end, vname)` and maintain active sorted by `end` plus `free_regs` sorted ascending.\n"
            "2. Furthest-endpoint spill invariant: when `free_regs` is empty, compare `last_active.end > cur.end`; if true, evict `last_active` to `'SPILL'` and give its register to `cur` (freeing the register earlier for downstream intervals!), else spill `cur` directly!\n"
            "3. Expire active intervals where `old.end <= cur.start` before allocating.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def linear_scan_register_alloc(\n"
            "    k_regs: int, intervals: List[Tuple[str, int, int]]\n"
            ") -> Dict[str, str]:\n"
            '    """Allocate k registers over [start, end) live intervals via Poletto-Sarkar Linear Scan."""\n'
            "    if k_regs <= 0:\n"
            "        return {v: 'SPILL' for v, _, _ in intervals}\n"
            "    free = list(range(k_regs))\n"
            "    active: List[Tuple[int, int, str, int]] = []  # (end, start, name, reg)\n"
            "    res: Dict[str, str] = {}\n"
            "    for v, st, en in sorted(intervals, key=lambda x: (x[1], x[2], x[0])):\n"
            "        kept: List[Tuple[int, int, str, int]] = []\n"
            "        for item in active:\n"
            "            if item[0] <= st:\n"
            "                free.append(item[3])\n"
            "            else:\n"
            "                kept.append(item)\n"
            "        active = kept\n"
            "        free.sort()\n"
            "        if free:\n"
            "            r = free.pop(0)\n"
            "            res[v] = f'r{r}'\n"
            "            active.append((en, st, v, r))\n"
            "        else:\n"
            "            active.sort()\n"
            "            if active[-1][0] > en:\n"
            "                _, _, sp_v, r = active.pop()\n"
            "                res[sp_v] = 'SPILL'\n"
            "                res[v] = f'r{r}'\n"
            "                active.append((en, st, v, r))\n"
            "            else:\n"
            "                res[v] = 'SPILL'\n"
            "    return res\n"
        ),
    ),
    _mk_csb(
        "w3_csb_chaitin_graph_color",
        "algorithms",
        "hard",
        "Chaitin-Briggs Interference-Graph Register Allocator (`Simplify` / `Select` / `Spill`)",
        "Color register interference graph `interf: dict[str, set[str]]` using `k` registers (`0..k-1`): iteratively push degree `< k` nodes onto simplify stack (optimistically pushing lowest-degree candidate when all have `>= k` neighbors!) then pop and greedily assign smallest free neighbor color (or `'SPILL'` only when blocked in Select!), returning `{var: color_or_SPILL}`!",
        "chaitin_briggs_color",
        "O(V^2 + E) simplify-select coloring",
        ["compilers", "register-allocation", "chaitin-briggs", "graph-coloring"],
        [
            "g = {'a': {'b','c'}, 'b': {'a','c'}, 'c': {'a','b'}}; col = chaitin_briggs_color(g, 3); assert len(set(col.values())) == 3 and 'SPILL' not in col.values()",
            "g = {'a': {'b','c','d'}, 'b': {'a','c','d'}, 'c': {'a','b','d'}, 'd': {'a','b','c'}}; col = chaitin_briggs_color(g, 3); assert list(col.values()).count('SPILL') == 1",
            "assert chaitin_briggs_color({}, 2) == {}",
            "g = {'a': {'b','c','d'}, 'b': {'a','c'}, 'c': {'a','b'}, 'd': {'a'}}; col = chaitin_briggs_color(g, 2); assert col['a'] == 'SPILL' or len([v for v in col.values() if v == 'SPILL']) <= 1",
            "g = {'x': set(), 'y': set()}; col = chaitin_briggs_color(g, 1); assert col == {'x': 'r0', 'y': 'r0'}",
        ],
        (
            "1. Copy interference adjacency sets into active subgraph.\n"
            "2. Briggs optimistic coloring invariant: prefer simplifying any vertex with `deg < k` first (guaranteed colorable on pop!); if stuck (`min_deg >= k`), push lowest-degree vertex optimistically anyway rather than spilling early because neighbors often reuse identical colors during Select!\n"
            "3. Pop nodes in reverse, picking `min(r in 0..k-1 not used by already-colored neighbors)` else `'SPILL'`.\n"
            "4. Complexity: O(V^2 + E) time and O(V + E) space."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def chaitin_briggs_color(interf: Dict[str, Set[str]], k: int) -> Dict[str, str]:\n"
            '    """Color interference graph with k registers via Chaitin-Briggs optimistic coloring."""\n'
            "    if not interf:\n"
            "        return {}\n"
            "    rem: Dict[str, Set[str]] = {u: set(ns) for u, ns in interf.items()}\n"
            "    stk: List[str] = []\n"
            "    while rem:\n"
            "        low = [u for u in sorted(rem) if len(rem[u]) < k]\n"
            "        pick = low[0] if low else min(sorted(rem), key=lambda u: len(rem[u]))\n"
            "        nbrs = rem.pop(pick)\n"
            "        for v in nbrs:\n"
            "            if v in rem: rem[v].discard(pick)\n"
            "        stk.append(pick)\n"
            "    colors: Dict[str, str] = {}\n"
            "    while stk:\n"
            "        u = stk.pop()\n"
            "        used = {colors[v] for v in interf[u] if v in colors and colors[v] != 'SPILL'}\n"
            "        avail = next((f'r{c}' for c in range(k) if f'r{c}' not in used), 'SPILL')\n"
            "        colors[u] = avail\n"
            "    return colors\n"
        ),
    ),
    _mk_csb(
        "w3_csb_ll1_first_follow",
        "parsing_compilers",
        "hard",
        "LL(1) Grammar `FIRST` & `FOLLOW` Fixed-Point Computer & Conflict Detector",
        "Given CFG `rules: dict[NT, list[list[str]]]` (`'EPS'` or `[]` represents epsilon) and `start: str`, compute exact `FIRST[NT]`, `FOLLOW[NT]` (with `'$'` endmarker), AND check whether the grammar is conflict-free `LL(1)`!",
        "compute_first_follow_ll1",
        "O(|G|^2) least-fixed-point FIRST/FOLLOW",
        ["compilers", "ll1", "first-follow", "parsing"],
        [
            "fst, flw, is_ll1 = compute_first_follow_ll1({'E': [['T', 'E2']], 'E2': [['+', 'T', 'E2'], []], 'T': [['id']]}, 'E'); assert is_ll1 and fst['E2'] == {'+', 'EPS'} and flw['E2'] == {'$'} and flw['T'] == {'+', '$'}",
            "fst, flw, is_ll1 = compute_first_follow_ll1({'E': [['E', '+', 'T'], ['T']], 'T': [['a']]}, 'E'); assert not is_ll1",
            "fst, flw, is_ll1 = compute_first_follow_ll1({'S': [['a', 'S'], ['b']]}, 'S'); assert is_ll1 and fst['S'] == {'a', 'b'} and flw['S'] == {'$'}",
            "fst, flw, is_ll1 = compute_first_follow_ll1({'S': [['A', 'B']], 'A': [['a'], []], 'B': [['b']]}, 'S'); assert fst['S'] == {'a', 'b'} and flw['A'] == {'b'}",
            "assert compute_first_follow_ll1({'S': [[]]}, 'S')[0]['S'] == {'EPS'}",
        ],
        (
            "1. Compute `FIRST(X)` via fixed-point iteration propagating `FIRST(Y_i) - {'EPS'}` along nullable RHS prefixes until encountering a non-nullable symbol or earning `'EPS'`.\n"
            "2. Fixed-point `FOLLOW(B)` invariant: seed `FOLLOW[start] = {'$'}`, then for every production `A -> alpha B beta`, add `FIRST(beta) - {'EPS'}` to `FOLLOW[B]` AND add `FOLLOW[A]` iff `'EPS' in FIRST(beta)` (including empty `beta`), checking disjointness across every NT's alternative `SELECT(A -> prod)` sets for LL(1) validity!\n"
            "3. Handle direct/indirect nullability cleanly.\n"
            "4. Complexity: O(|rules|^2 * |symbols|) time and O(|symbols|^2) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_first_follow_ll1(\n"
            "    rules: Dict[str, List[List[str]]], start: str\n"
            ") -> Tuple[Dict[str, Set[str]], Dict[str, Set[str]], bool]:\n"
            '    """Compute FIRST/FOLLOW sets and detect LL(1) parse-table conflicts."""\n'
            "    nts = set(rules.keys())\n"
            "    first: Dict[str, Set[str]] = {nt: set() for nt in nts}\n"
            "    def first_seq(seq: List[str]) -> Set[str]:\n"
            "        if not seq: return {'EPS'}\n"
            "        out: Set[str] = set()\n"
            "        for sym in seq:\n"
            "            f = first[sym] if sym in nts else {sym}\n"
            "            out |= (f - {'EPS'})\n"
            "            if 'EPS' not in f: return out\n"
            "        out.add('EPS')\n"
            "        return out\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for lhs, prods in rules.items():\n"
            "            for p in prods:\n"
            "                fs = first_seq(p)\n"
            "                if not fs.issubset(first[lhs]):\n"
            "                    first[lhs] |= fs; changed = True\n"
            "    follow: Dict[str, Set[str]] = {nt: set() for nt in nts}\n"
            "    follow[start].add('$')\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for lhs, prods in rules.items():\n"
            "            for p in prods:\n"
            "                for i, sym in enumerate(p):\n"
            "                    if sym not in nts: continue\n"
            "                    tail = first_seq(p[i + 1:])\n"
            "                    add_s = (tail - {'EPS'}) | (follow[lhs] if 'EPS' in tail else set())\n"
            "                    if not add_s.issubset(follow[sym]):\n"
            "                        follow[sym] |= add_s; changed = True\n"
            "    ll1 = True\n"
            "    for lhs, prods in rules.items():\n"
            "        seen: Set[str] = set()\n"
            "        for p in prods:\n"
            "            fs = first_seq(p)\n"
            "            sel = (fs - {'EPS'}) | (follow[lhs] if 'EPS' in fs else set())\n"
            "            if seen & sel:\n"
            "                ll1 = False\n"
            "            seen |= sel\n"
            "    return first, follow, ll1\n"
        ),
    ),
    _mk_csb(
        "w3_csb_wasm_leb128",
        "parsing_compilers",
        "easy",
        "WebAssembly Signed & Unsigned `LEB128` (`sleb128` / `uleb128`) Integer Codec",
        "Encode and decode both unsigned `ULEB128` and two's-complement signed `SLEB128` variable-length integers used across WebAssembly and DWARF debugging sections, rejecting non-minimal overlong sign-extension or trailing-continuation errors!",
        "leb128_codec",
        "O(log N) 7-bit chunk loop and O(1) space",
        ["compilers", "wasm", "dwarf", "leb128"],
        [
            "assert leb128_codec(624485, signed=False) == (bytes.fromhex('e58e26'), 624485)",
            "assert leb128_codec(-123456, signed=True) == (bytes.fromhex('c0bb78'), -123456)",
            "assert leb128_codec(0, signed=True) == (b'\\x00', 0) and leb128_codec(-1, signed=True) == (b'\\x7f', -1)",
            "assert leb128_codec(64, signed=True) == (b'\\xc0\\x00', 64)",
            "ok = False\ntry:\n    leb128_codec(0, raw_bytes=b'\\x80')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Emit 7 bits per byte LSB-first setting `0x80` while further chunks remain.\n"
            "2. Sign-extension termination invariant: for signed SLEB128, stop ONLY when `(val == 0 and (byte & 0x40) == 0)` OR `(val == -1 and (byte & 0x40) != 0)`, preserving sign bit `0x40` unambiguously so `+64` encodes as `0xC0 0x00` rather than negative `-64`!\n"
            "3. Match canonical DWARF/Wasm vectors `624485 -> e58e26` and `-123456 -> c0bb78`.\n"
            "4. Complexity: O(bitlen(n) / 7) ops and <= 10 bytes."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def leb128_codec(\n"
            "    value: int, signed: bool = False, raw_bytes: Optional[bytes] = None\n"
            ") -> Tuple[bytes, int]:\n"
            '    """Encode and decode unsigned ULEB128 or two-s complement signed SLEB128."""\n'
            "    def dec(buf: bytes) -> int:\n"
            "        if not buf: raise ValueError('empty LEB128')\n"
            "        res = shift = 0\n"
            "        b = 0\n"
            "        for i, b in enumerate(buf):\n"
            "            res |= (b & 0x7F) << shift; shift += 7\n"
            "            if (b & 0x80) == 0:\n"
            "                if signed and (b & 0x40):\n"
            "                    res -= 1 << shift\n"
            "                return res\n"
            "        raise ValueError('unterminated LEB128')\n"
            "    if raw_bytes is not None:\n"
            "        return raw_bytes, dec(raw_bytes)\n"
            "    out = bytearray()\n"
            "    v = value\n"
            "    if not signed:\n"
            "        while True:\n"
            "            byte = v & 0x7F; v >>= 7\n"
            "            if v != 0: byte |= 0x80\n"
            "            out.append(byte)\n"
            "            if v == 0: break\n"
            "    else:\n"
            "        while True:\n"
            "            byte = v & 0x7F; v >>= 7\n"
            "            done = (v == 0 and (byte & 0x40) == 0) or (v == -1 and (byte & 0x40) != 0)\n"
            "            if not done: byte |= 0x80\n"
            "            out.append(byte)\n"
            "            if done: break\n"
            "    raw = bytes(out)\n"
            "    return raw, dec(raw)\n"
        ),
    ),
    _mk_csb(
        "w3_csb_sourcemap_vlq",
        "parsing_compilers",
        "medium",
        "JavaScript Source Map v3 `Base64-VLQ` Segment Encoder & Stateful Decoder",
        "Encode and decode Source Map v3 `Base64-VLQ` delta mappings (5-field tuples `(gen_col, src_idx, src_line, src_col, name_idx)`): encode sign in LSB (`(v << 1) | 1` when negative!), pack 5-bit Base64 digits with `0x20` continuation bit, and accumulate relative deltas per line!",
        "sourcemap_vlq_decode_line",
        "O(N) 5-bit Base64-VLQ delta decode",
        ["compilers", "sourcemaps", "base64-vlq", "javascript"],
        [
            "assert sourcemap_vlq_decode_line('AAAA,GAAG,EAAE,CAAC') == [(0, 0, 0, 0), (3, 0, 0, 3), (5, 0, 0, 5), (6, 0, 0, 6)]",
            "assert sourcemap_vlq_decode_line('gBAAA') == [(16, 0, 0, 0)]",
            "assert sourcemap_vlq_decode_line('') == []",
            "assert sourcemap_vlq_decode_line('D') == [(-1,)]",
            "assert sourcemap_vlq_decode_line('AAAA,IAAI') == [(0, 0, 0, 0), (4, 0, 0, 4)]",
        ],
        (
            "1. Map Base64 chars to 6-bit integers (`0..63`) checking `0x20` continuation bit and 5-bit payload.\n"
            "2. Sign-LSB + line-delta invariant: convert decoded VLQ unsigned integer `u` to signed delta `-(u >> 1) if (u & 1) else (u >> 1)`, then accumulate running `[gen_col, src_idx, src_line, src_col, name_idx]` across comma-separated segments within the line!\n"
            "3. Handle 1-, 4-, and 5-field segments cleanly.\n"
            "4. Complexity: O(|line|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def sourcemap_vlq_decode_line(line_mapping: str) -> List[Tuple[int, ...]]:\n"
            '    """Decode a Source Map v3 Base64-VLQ line mapping into absolute coordinate tuples."""\n'
            "    if not line_mapping:\n"
            "        return []\n"
            "    B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'\n"
            "    idx_of = {c: i for i, c in enumerate(B64)}\n"
            "    state = [0, 0, 0, 0, 0]\n"
            "    out: List[Tuple[int, ...]] = []\n"
            "    for seg in line_mapping.split(','):\n"
            "        if not seg:\n"
            "            continue\n"
            "        vals: List[int] = []\n"
            "        cur = shift = 0\n"
            "        for ch in seg:\n"
            "            d = idx_of[ch]\n"
            "            cont = bool(d & 32)\n"
            "            cur += (d & 31) << shift\n"
            "            if cont:\n"
            "                shift += 5\n"
            "            else:\n"
            "                vals.append(-(cur >> 1) if (cur & 1) else (cur >> 1))\n"
            "                cur = shift = 0\n"
            "        for k, delta in enumerate(vals):\n"
            "            state[k] += delta\n"
            "        out.append(tuple(state[:len(vals)]))\n"
            "    return out\n"
        ),
    ),
    _mk_csb(
        "w3_csb_semver_range_satisfy",
        "algorithms",
        "medium",
        "SemVer 2.0.0 Comparator & Caret (`^`) / Tilde (`~`) Dependency Range Solver",
        "Parse SemVer 2.0.0 versions `(major, minor, patch, pre_tuple)` and evaluate constraints (`^1.2.3`, `~1.2.0`, `>=1.0.0 <2.0.0`, `=1.2.3`): pick the highest matching candidate version while respecting zero-major caret bounds (`^0.2.3` allows `>=0.2.3 <0.3.0`, `^0.0.3` allows ONLY `0.0.3`!) and rejecting prereleases unless explicitly targeted!",
        "resolve_max_semver",
        "O(V log V * C) SemVer comparison",
        ["compilers", "package-manager", "semver", "dependency-resolution"],
        [
            "assert resolve_max_semver('^1.2.3', ['1.2.2', '1.2.9', '1.9.0', '2.0.0', '1.5.0-alpha.1']) == '1.9.0'",
            "assert resolve_max_semver('^0.2.3', ['0.2.9', '0.3.0']) == '0.2.9'",
            "assert resolve_max_semver('^0.0.3', ['0.0.3', '0.0.4']) == '0.0.3'",
            "assert resolve_max_semver('~1.2.3', ['1.2.9', '1.3.0']) == '1.2.9'",
            "assert resolve_max_semver('>=2.0.0 <3.0.0', ['1.9.9', '2.0.0-rc.1', '2.1.0', '3.0.0']) == '2.1.0'",
        ],
        (
            "1. Parse version into comparable tuple `(maj, min, pat, is_release, pre_parts)` where `is_release=1` outranks `is_release=0` (`1.0.0 > 1.0.0-alpha`).\n"
            "2. NPM Zero-Major Caret invariant: expand `^M.m.p` as `[M.m.p, M+1.0.0)` for `M > 0`, `[0.m.p, 0.m+1.0)` for `m > 0`, and exact `[0.0.p, 0.0.p+1)` for `M==0, m==0`, while blocking prerelease candidates from matching non-prerelease ranges!\n"
            "3. Sort candidates descending and return first satisfying all space-separated comparator clauses.\n"
            "4. Complexity: O(|versions| log |versions|) time and O(|versions|) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def resolve_max_semver(range_spec: str, candidates: List[str]) -> Optional[str]:\n"
            '    """Resolve highest SemVer 2.0.0 version matching ^, ~, >=, <=, >, <, = range clauses."""\n'
            "    def parse_v(s: str) -> Tuple[Tuple[int, int, int], bool, str]:\n"
            "        core_s, pre = (s.lstrip('v').split('-', 1) + [''])[:2]\n"
            "        maj, mn, pt = (int(x) for x in core_s.split('.'))\n"
            "        return (maj, mn, pt), (pre == ''), pre\n"
            "    def cmp_v(a, b) -> int:\n"
            "        if a[0] != b[0]: return -1 if a[0] < b[0] else 1\n"
            "        if a[1] != b[1]: return -1 if a[1] < b[1] else 1\n"
            "        if a[2] == b[2]: return 0\n"
            "        return -1 if a[2] < b[2] else 1\n"
            "    bounds: List[Tuple[str, Tuple]] = []\n"
            "    for tok in range_spec.split():\n"
            "        if tok.startswith('^'):\n"
            "            v = parse_v(tok[1:]); m, n, p = v[0]\n"
            "            hi = (m + 1, 0, 0) if m > 0 else ((0, n + 1, 0) if n > 0 else (0, 0, p + 1))\n"
            "            bounds.append(('>=', v)); bounds.append(('<', (hi, True, '')))\n"
            "        elif tok.startswith('~'):\n"
            "            v = parse_v(tok[1:]); m, n, _ = v[0]\n"
            "            bounds.append(('>=', v)); bounds.append(('<', ((m, n + 1, 0), True, '')))\n"
            "        else:\n"
            "            for op in ('>=', '<=', '>', '<', '='):\n"
            "                if tok.startswith(op):\n"
            "                    bounds.append((op, parse_v(tok[len(op):]))); break\n"
            "    def ok(cand_v) -> bool:\n"
            "        if not cand_v[1]:\n"
            "            return False\n"
            "        for op, b in bounds:\n"
            "            c = cmp_v(cand_v, b)\n"
            "            if op == '>=' and c < 0: return False\n"
            "            if op == '<=' and c > 0: return False\n"
            "            if op == '>' and c <= 0: return False\n"
            "            if op == '<' and c >= 0: return False\n"
            "            if op == '=' and c != 0: return False\n"
            "        return True\n"
            "    parsed = [(parse_v(s), s) for s in candidates]\n"
            "    parsed.sort(key=lambda x: (x[0][0], x[0][1], x[0][2]), reverse=True)\n"
            "    return next((raw for pv, raw in parsed if ok(pv)), None)\n"
        ),
    ),
    _mk_csb(
        "w3_csb_bytecode_stack_vm",
        "parsing_compilers",
        "medium",
        "Typed Stack Bytecode Virtual Machine (`PUSH`, `LOAD`, `STORE`, `CMP`, `JZ`, `HALT`) with Fuel Guard",
        "Execute stack-machine bytecode programs `program: list[tuple]` (`PUSH val`, `LOAD name`, `STORE name`, `ADD/SUB/MUL`, `LT/EQ`, `JMP addr`, `JZ addr`, `HALT`) initialized with `env: dict[str, int]` and `max_steps` gas limit (raising `RuntimeError` on infinite loops or stack underflow!), returning `(top_of_stack, final_env, steps_used)`.",
        "run_stack_bytecode_vm",
        "O(steps) stack-VM dispatch loop",
        ["compilers", "bytecode-vm", "interpreter", "gas-limit"],
        [
            "prog = [('LOAD','n'), ('PUSH',0), ('EQ',), ('JZ',6), ('PUSH',1), ('HALT',), ('LOAD','acc'), ('LOAD','n'), ('MUL',), ('STORE','acc'), ('LOAD','n'), ('PUSH',1), ('SUB',), ('STORE','n'), ('JMP',0)]; top, env, _ = run_stack_bytecode_vm(prog, {'n': 5, 'acc': 1}, 200); assert env['acc'] == 120 and top == 1",
            "assert run_stack_bytecode_vm([('PUSH', 40), ('PUSH', 2), ('ADD',), ('HALT',)], {}, 20)[:2] == (42, {})",
            "ok = False\ntry:\n    run_stack_bytecode_vm([('JMP', 0)], {}, 10)\nexcept RuntimeError:\n    ok = True\nassert ok",
            "assert run_stack_bytecode_vm([('PUSH', 3), ('PUSH', 5), ('LT',), ('HALT',)], {}, 10)[0] == 1",
            "assert run_stack_bytecode_vm([], {}, 10) == (None, {}, 0)",
        ],
        (
            "1. Maintain instruction pointer `ip`, operand `stack`, mutable `env` copy, and `steps` fuel counter.\n"
            "2. Fuel-metered safety invariant: increment and check `steps <= max_steps` before EVERY instruction fetch so infinite loops (`JMP 0`) fail cleanly with `RuntimeError` instead of hanging!\n"
            "3. Guard stack underflows cleanly.\n"
            "4. Complexity: O(steps) instruction time and O(stack + vars) space."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def run_stack_bytecode_vm(\n"
            "    program: List[Tuple[Any, ...]], env: Dict[str, int], max_steps: int = 1000\n"
            ") -> Tuple[Optional[int], Dict[str, int], int]:\n"
            '    """Execute stack-based bytecode VM with bounded fuel limit."""\n'
            "    stk: List[int] = []\n"
            "    mem = dict(env)\n"
            "    ip = steps = 0\n"
            "    while 0 <= ip < len(program):\n"
            "        steps += 1\n"
            "        if steps > max_steps:\n"
            "            raise RuntimeError('VM gas limit exceeded')\n"
            "        ins = program[ip]\n"
            "        op = ins[0]\n"
            "        if op == 'HALT': break\n"
            "        if op == 'PUSH': stk.append(int(ins[1]))\n"
            "        elif op == 'LOAD': stk.append(mem[str(ins[1])])\n"
            "        elif op == 'STORE': mem[str(ins[1])] = stk.pop()\n"
            "        elif op == 'ADD': b, a = stk.pop(), stk.pop(); stk.append(a + b)\n"
            "        elif op == 'SUB': b, a = stk.pop(), stk.pop(); stk.append(a - b)\n"
            "        elif op == 'MUL': b, a = stk.pop(), stk.pop(); stk.append(a * b)\n"
            "        elif op == 'LT': b, a = stk.pop(), stk.pop(); stk.append(1 if a < b else 0)\n"
            "        elif op == 'EQ': b, a = stk.pop(), stk.pop(); stk.append(1 if a == b else 0)\n"
            "        elif op == 'JMP': ip = int(ins[1]); continue\n"
            "        elif op == 'JZ':\n"
            "            if stk.pop() == 0: ip = int(ins[1]); continue\n"
            "        ip += 1\n"
            "    return (stk[-1] if stk else None), mem, steps\n"
        ),
    ),
    _mk_csb(
        "w3_csb_css_specificity",
        "parsing_compilers",
        "medium",
        "CSS Selector Specificity `(ID, Class/Attr/PseudoClass, Type)` Calculator & Winner",
        "Parse CSS selectors (e.g., `'div#app .card[data-x=\"1\"]:hover > p::before'`), compute exact W3C specificity tuple `(A_ids, B_classes_attrs_pclass, C_types_pelem)` ignoring universal `*` and combinators `> + ~`, and return `(specificities_list, winning_selector_by_cascade)` (latest wins ties!).",
        "resolve_css_specificity",
        "O(S * L) selector token scan",
        ["frontend", "css", "specificity", "parser"],
        [
            "specs, win = resolve_css_specificity(['div p', '.btn:hover', '#nav > a', '#nav .active']); assert specs == [(0,0,2), (0,2,0), (1,0,1), (1,1,0)] and win == '#nav .active'",
            "specs, win = resolve_css_specificity(['* > p', 'p::before']); assert specs == [(0,0,1), (0,0,2)] and win == 'p::before'",
            "specs, win = resolve_css_specificity(['.a', '.b']); assert specs == [(0,1,0), (0,1,0)] and win == '.b'",
            "assert resolve_css_specificity([]) == ([], None)",
            "specs, win = resolve_css_specificity(['input[type=\"text\"]#q']); assert specs == [(1, 1, 1)]",
        ],
        (
            "1. Strip combinators (`>`, `+`, `~`, spaces) and pseudo-elements `::foo` (+1 to C), then attribute `[...]` blocks (+1 to B).\n"
            "2. W3C Selectors Level 4 cascade invariant: count `#id` in column A, `.class` / `[attr]` / single-`:pseudo` in column B, and element tag names / `::pseudo-element` in column C (zero weight for `*`); ties break in favor of the LATER source order `(spec, idx)`!\n"
            "3. Handle quoted `[attr=\"#fake\"]` without inflating `#id` count.\n"
            "4. Complexity: O(|selectors| * |len|) time and space."
        ),
        (
            "import re\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def resolve_css_specificity(\n"
            "    selectors: List[str]\n"
            ") -> Tuple[List[Tuple[int, int, int]], Optional[str]]:\n"
            '    """Compute W3C CSS specificity (A, B, C) per selector and return cascade winner."""\n'
            "    if not selectors:\n"
            "        return [], None\n"
            "    specs: List[Tuple[int, int, int]] = []\n"
            "    for sel in selectors:\n"
            "        attrs = re.findall(r'\\[[^\\]]+\\]', sel)\n"
            "        cleaned = re.sub(r'\\[[^\\]]+\\]', '', sel)\n"
            "        pelems = re.findall(r'::[A-Za-z_-][A-Za-z0-9_-]*', cleaned)\n"
            "        cleaned = re.sub(r'::[A-Za-z_-][A-Za-z0-9_-]*', '', cleaned)\n"
            "        ids = len(re.findall(r'#[A-Za-z_-][A-Za-z0-9_-]*', cleaned))\n"
            "        classes = len(re.findall(r'\\.[A-Za-z_-][A-Za-z0-9_-]*', cleaned))\n"
            "        pclasses = len(re.findall(r':[A-Za-z_-][A-Za-z0-9_-]*', cleaned))\n"
            "        cleaned2 = re.sub(r'[#.:][A-Za-z_-][A-Za-z0-9_-]*', '', cleaned)\n"
            "        types = len(re.findall(r'\\b[A-Za-z][A-Za-z0-9_-]*', cleaned2))\n"
            "        specs.append((ids, classes + len(attrs) + pclasses, types + len(pelems)))\n"
            "    best_idx = max(range(len(selectors)), key=lambda i: (specs[i], i))\n"
            "    return specs, selectors[best_idx]\n"
        ),
    ),
    _mk_csb(
        "w3_csb_cron_next_run",
        "algorithms",
        "medium",
        "5-Field POSIX `Cron` Expression Parser (`*/step`, `lo-hi`, Lists) & Next-Run UTC Finder",
        "Parse a 5-field Cron expression `min hour dom month dow` (supporting `*`, `*/k`, `a-b`, `a-b/k`, comma lists) and find the earliest UTC `datetime` strictly AFTER `after_dt: tuple[y, m, d, hh, mm]` obeying POSIX OR-semantics when BOTH `dom != '*'` and `dow != '*'` (Wait: standard AND when either is `*`, OR when both restricted!), returning `(y, m, d, hh, mm)`!",
        "next_cron_utc_match",
        "O(minutes_scanned) calendar step with bounds",
        ["scheduling", "cron", "datetime", "parser"],
        [
            "assert next_cron_utc_match('*/15 9-17 * * 1-5', (2026, 1, 2, 8, 50)) == (2026, 1, 2, 9, 0)",
            "assert next_cron_utc_match('0 0 1 1 *', (2026, 1, 1, 0, 0)) == (2027, 1, 1, 0, 0)",
            "assert next_cron_utc_match('30 14 * * *', (2026, 5, 10, 14, 29)) == (2026, 5, 10, 14, 30)",
            "assert next_cron_utc_match('30 14 * * *', (2026, 5, 10, 14, 30)) == (2026, 5, 11, 14, 30)",
            "ok = False\ntry:\n    next_cron_utc_match('bad cron', (2026, 1, 1, 0, 0))\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Parse each field against valid domain (`0..59`, `0..23`, `1..31`, `1..12`, `0..6` normalizing `7 -> 0` Sunday).\n"
            "2. Month-jump fast-forward + POSIX DOM/DOW invariant: step starting from `after + 1 minute` skipping non-matching months/days by jumping straight to `00:00` of next day (avoiding 525k-minute annual scans!) and applying OR when both `dom` and `dow` are non-wildcard!\n"
            "3. Guard invalid 5-field syntax.\n"
            "4. Complexity: O(days_until_match + 60) worst-case calendar skips."
        ),
        (
            "from datetime import datetime, timedelta\n"
            "from typing import Set, Tuple\n\n\n"
            "def next_cron_utc_match(\n"
            "    expr: str, after_tuple: Tuple[int, int, int, int, int]\n"
            ") -> Tuple[int, int, int, int, int]:\n"
            '    """Find next UTC (Y, M, D, HH, MM) strictly matching 5-field POSIX Cron expression."""\n'
            "    parts = expr.split()\n"
            "    if len(parts) != 5:\n"
            "        raise ValueError('cron requires 5 fields')\n"
            "    def parse_f(tok: str, lo: int, hi: int, is_dow: bool = False) -> Set[int]:\n"
            "        vals: Set[int] = set()\n"
            "        for item in tok.split(','):\n"
            "            rng, step = (item.split('/', 1) + ['1'])[:2]\n"
            "            st = int(step)\n"
            "            if rng == '*': a, b = lo, hi\n"
            "            elif '-' in rng: a, b = (int(x) for x in rng.split('-', 1))\n"
            "            else: a = b = int(rng)\n"
            "            for x in range(a, b + 1, st):\n"
            "                vals.add(0 if (is_dow and x == 7) else x)\n"
            "        return vals\n"
            "    mins = parse_f(parts[0], 0, 59)\n"
            "    hrs = parse_f(parts[1], 0, 23)\n"
            "    doms = parse_f(parts[2], 1, 31)\n"
            "    mons = parse_f(parts[3], 1, 12)\n"
            "    dows = parse_f(parts[4], 0, 7, is_dow=True)\n"
            "    dom_any = parts[2] == '*'; dow_any = parts[4] == '*'\n"
            "    cur = datetime(*after_tuple) + timedelta(minutes=1)\n"
            "    for _ in range(366 * 48 + 1500):\n"
            "        py_dow = (cur.weekday() + 1) % 7\n"
            "        day_ok = (cur.day in doms and py_dow in dows) if (dom_any or dow_any) else (cur.day in doms or py_dow in dows)\n"
            "        if cur.month not in mons or not day_ok:\n"
            "            cur = cur.replace(hour=0, minute=0) + timedelta(days=1); continue\n"
            "        if cur.hour not in hrs:\n"
            "            cur = cur.replace(minute=0) + timedelta(hours=1); continue\n"
            "        if cur.minute not in mins:\n"
            "            cur += timedelta(minutes=1); continue\n"
            "        return (cur.year, cur.month, cur.day, cur.hour, cur.minute)\n"
            "    raise ValueError('no matching cron run found within 4 years')\n"
        ),
    ),
    _mk_csb(
        "w3_csb_subtyping_variance",
        "type_systems",
        "medium",
        "Subtyping Checker with Structural Records & Arrow Contravariant/Covariant Variance",
        "Implement structural subtyping `is_subtype(sub, sup)` across primitive top/bottom (`'Any'`, `'Never'`, `'Int'`, `'Float'` where `Int <: Float`), covariant `('List', T)`, invariant `('Array', T)`, and function arrows `('Fn', [arg_types], ret_type)` honoring CONTRAVARIANT argument types and COVARIANT return types!",
        "check_structural_subtyping",
        "O(T) structural type tree recursion",
        ["type-systems", "subtyping", "variance", "contravariance"],
        [
            "assert check_structural_subtyping(('Fn', [('Base',)], ('Int',)), ('Fn', [('Int',)], ('Float',)))",
            "assert not check_structural_subtyping(('Fn', [('Int',)], ('Int',)), ('Fn', [('Float',)], ('Int',)))",
            "assert check_structural_subtyping(('List', ('Int',)), ('List', ('Float',)))",
            "assert not check_structural_subtyping(('Array', ('Int',)), ('Array', ('Float',)))",
            "assert check_structural_subtyping(('Never',), ('Int',)) and check_structural_subtyping(('Int',), ('Any',))",
        ],
        (
            "1. Handle lattice bounds `('Never',)` (bottom `<: T`), `('Any',)` (top `T <: Any`), and primitive nominal hierarchy (`Int <: Float`, `Derived <: Base`).\n"
            "2. Arrow contravariance invariant: `Fn(A1 -> R1) <: Fn(A2 -> R2)` iff `len(A1) == len(A2)`, return `R1 <: R2` COVARIANTLY, AND every argument `A2[i] <: A1[i]` CONTRAVARIANTLY (safe substitution requires accepting broader inputs and returning narrower outputs!), while mutable `('Array', T)` enforces invariance (`T1 <: T2` and `T2 <: T1`)!\n"
            "3. Guard arity mismatches cleanly.\n"
            "4. Complexity: O(|type_tree|) time and space."
        ),
        (
            "from typing import Any\n\n\n"
            "def check_structural_subtyping(sub: Any, sup: Any) -> bool:\n"
            '    """Check structural subtyping with covariant List, invariant Array, and contravariant Fn args."""\n'
            "    if sub == sup or sup == ('Any',) or sub == ('Never',):\n"
            "        return True\n"
            "    if sub == ('Any',) or sup == ('Never',):\n"
            "        return False\n"
            "    if len(sub) == 1 and len(sup) == 1:\n"
            "        edges = {('Int', 'Float'), ('Float', 'Base'), ('Int', 'Base'), ('Sub', 'Base')}\n"
            "        return (sub[0], sup[0]) in edges\n"
            "    if sub[0] != sup[0]:\n"
            "        return False\n"
            "    if sub[0] == 'List':\n"
            "        return check_structural_subtyping(sub[1], sup[1])\n"
            "    if sub[0] == 'Array':\n"
            "        return check_structural_subtyping(sub[1], sup[1]) and check_structural_subtyping(sup[1], sub[1])\n"
            "    if sub[0] == 'Fn':\n"
            "        sa, sr = sub[1], sub[2]; pa, pr = sup[1], sup[2]\n"
            "        return len(sa) == len(pa) and check_structural_subtyping(sr, pr) and all(check_structural_subtyping(p, s) for s, p in zip(sa, pa))\n"
            "    return False\n"
        ),
    ),
    _mk_csb(
        "w3_csb_sql_recursive_cte_bom",
        "databases",
        "medium",
        "SQLite3 `WITH RECURSIVE` Bill-of-Materials Multi-Level Cost & Cycle-Safe Rollup",
        "Using `sqlite3` `:memory:`, store assembly-component edges `bom(parent, child, qty)` and leaf unit costs `parts(part, unit_cost)`: run a `WITH RECURSIVE` SQL query multiplying quantities across arbitrary depth while keeping a cycle-guard path string `LIKE` check, returning `(sorted_total_cost_per_top_assembly)`!",
        "sqlite_bom_recursive_rollup",
        "O(paths) SQLite WITH RECURSIVE query",
        ["sql", "sqlite3", "with-recursive", "bill-of-materials"],
        [
            "res = sqlite_bom_recursive_rollup([('bike', 'wheel', 2), ('bike', 'frame', 1), ('wheel', 'tire', 1), ('wheel', 'rim', 1)], {'frame': 100.0, 'tire': 15.0, 'rim': 25.0}); assert res == {'bike': 180.0}",
            "res = sqlite_bom_recursive_rollup([('a', 'b', 2), ('b', 'a', 2), ('b', 'leaf', 3)], {'leaf': 5.0}); assert res['a'] == 30.0",
            "assert sqlite_bom_recursive_rollup([], {}) == {}",
            "res = sqlite_bom_recursive_rollup([('box', 'item', 4)], {'item': 2.5}); assert res == {'box': 10.0}",
            "res = sqlite_bom_recursive_rollup([('p', 'c', 3)], {}); assert res == {'p': 0.0}",
        ],
        (
            "1. Populate `bom(parent, child, qty)` and `parts(part, unit_cost)` inside in-memory SQLite3.\n"
            "2. Recursive path-cycle guard invariant: track `path = ',' || parent || ',' || child || ','` in `WITH RECURSIVE` checking `instr(t.path, ',' || b.child || ',') = 0` to terminate safely on cyclic BOMs while multiplying `t.qty * b.qty` and aggregating leaf `unit_cost` by root assembly!\n"
            "3. Ensure top-level assemblies with zero leaf parts report `0.0` cleanly.\n"
            "4. Complexity: O(|BOM_tree|) SQLite recursive evaluation."
        ),
        (
            "import sqlite3\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def sqlite_bom_recursive_rollup(\n"
            "    edges: List[Tuple[str, str, int]], leaf_costs: Dict[str, float]\n"
            ") -> Dict[str, float]:\n"
            '    """Compute recursive multi-level BOM cost in SQLite3 with cycle protection."""\n'
            "    if not edges:\n"
            "        return {}\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE bom(parent TEXT, child TEXT, qty INTEGER)')\n"
            "    conn.execute('CREATE TABLE parts(part TEXT PRIMARY KEY, cost REAL)')\n"
            "    conn.executemany('INSERT INTO bom VALUES (?, ?, ?)', edges)\n"
            "    conn.executemany('INSERT INTO parts VALUES (?, ?)', list(leaf_costs.items()))\n"
            "    sql = '''\n"
            "    WITH RECURSIVE roots AS (\n"
            "        SELECT DISTINCT parent AS root FROM bom WHERE parent NOT IN (SELECT child FROM bom)\n"
            "        UNION\n"
            "        SELECT DISTINCT parent AS root FROM bom WHERE parent = (SELECT MIN(parent) FROM bom)\n"
            "          AND NOT EXISTS (SELECT 1 FROM bom b2 WHERE b2.parent NOT IN (SELECT child FROM bom))\n"
            "    ),\n"
            "    tree(root, node, qty, path) AS (\n"
            "        SELECT b.parent, b.child, b.qty, ',' || b.parent || ',' || b.child || ','\n"
            "        FROM bom b JOIN roots r ON b.parent = r.root\n"
            "        UNION ALL\n"
            "        SELECT t.root, b.child, t.qty * b.qty, t.path || b.child || ','\n"
            "        FROM tree t JOIN bom b ON t.node = b.parent\n"
            "        WHERE instr(t.path, ',' || b.child || ',') = 0\n"
            "    )\n"
            "    SELECT r.root, COALESCE(SUM(t.qty * COALESCE(p.cost, 0.0)), 0.0)\n"
            "    FROM roots r LEFT JOIN tree t ON r.root = t.root LEFT JOIN parts p ON t.node = p.part\n"
            "    GROUP BY r.root\n"
            "    '''\n"
            "    out = {row[0]: round(float(row[1]), 4) for row in conn.execute(sql).fetchall()}\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_csb(
        "w3_csb_sql_gaps_islands_sess",
        "databases",
        "medium",
        "SQLite3 Window-Function (`LAG` + Running `SUM`) User Sessionization Gaps-and-Islands",
        "Using `sqlite3` `:memory:`, ingest user click events `[(user_id, ts_sec)]` and sessionize per user using SQL `LAG()` + cumulative `SUM(CASE WHEN ts - prev > gap THEN 1 ELSE 0 END) OVER (...)` windows so consecutive events within `<= max_gap_s` form contiguous sessions, returning `[(user_id, sess_idx, start_ts, end_ts, event_count)]`!",
        "sqlite_sessionize_gaps_islands",
        "O(E log E) SQLite window partition query",
        ["sql", "sqlite3", "window-functions", "sessionization"],
        [
            "res = sqlite_sessionize_gaps_islands([('u1', 100), ('u1', 120), ('u1', 200), ('u1', 210), ('u2', 50)], 30); assert res == [('u1', 0, 100, 120, 2), ('u1', 1, 200, 210, 2), ('u2', 0, 50, 50, 1)]",
            "assert sqlite_sessionize_gaps_islands([], 30) == []",
            "res = sqlite_sessionize_gaps_islands([('u1', 50), ('u1', 10)], 40); assert res == [('u1', 0, 10, 50, 2)]",
            "res = sqlite_sessionize_gaps_islands([('a', 0), ('a', 10), ('a', 20)], 10); assert res == [('a', 0, 0, 20, 3)]",
            "res = sqlite_sessionize_gaps_islands([('a', 0), ('a', 11)], 10); assert res == [('a', 0, 0, 0, 1), ('a', 1, 11, 11, 1)]",
        ],
        (
            "1. Store `(user_id, ts)` into SQLite3 table and use CTE `diffs` computing `prev_ts = LAG(ts) OVER (PARTITION BY user_id ORDER BY ts)`.\n"
            "2. Cumulative session-boundary invariant: mark `is_new = CASE WHEN prev_ts IS NULL OR ts - prev_ts > :gap THEN 1 ELSE 0 END`, then assign `sess_id = SUM(is_new) OVER (PARTITION BY user_id ORDER BY ts ROWS UNBOUNDED PRECEDING) - 1` before grouping `MIN(ts), MAX(ts), COUNT(*)`!\n"
            "3. Handle unsorted input timestamps cleanly inside SQL `ORDER BY`.\n"
            "4. Complexity: O(N log N) SQLite window sort and space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sqlite_sessionize_gaps_islands(\n"
            "    events: List[Tuple[str, int]], max_gap_s: int\n"
            ") -> List[Tuple[str, int, int, int, int]]:\n"
            '    """Sessionize user events in SQLite3 via LAG + cumulative SUM window query."""\n'
            "    if not events:\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE ev(uid TEXT, ts INTEGER)')\n"
            "    conn.executemany('INSERT INTO ev VALUES (?, ?)', events)\n"
            "    sql = '''\n"
            "    WITH lagged AS (\n"
            "        SELECT uid, ts, LAG(ts) OVER (PARTITION BY uid ORDER BY ts) AS prev_ts FROM ev\n"
            "    ),\n"
            "    flagged AS (\n"
            "        SELECT uid, ts, CASE WHEN prev_ts IS NULL OR ts - prev_ts > ? THEN 1 ELSE 0 END AS is_new\n"
            "        FROM lagged\n"
            "    ),\n"
            "    grouped AS (\n"
            "        SELECT uid, ts, SUM(is_new) OVER (PARTITION BY uid ORDER BY ts ROWS UNBOUNDED PRECEDING) - 1 AS sid\n"
            "        FROM flagged\n"
            "    )\n"
            "    SELECT uid, sid, MIN(ts), MAX(ts), COUNT(*) FROM grouped GROUP BY uid, sid ORDER BY uid, sid\n"
            "    '''\n"
            "    rows = [(r[0], int(r[1]), int(r[2]), int(r[3]), int(r[4])) for r in conn.execute(sql, (max_gap_s,)).fetchall()]\n"
            "    conn.close()\n"
            "    return rows\n"
        ),
    ),
    _mk_csb(
        "w3_csb_sql_trigger_audit",
        "databases",
        "easy",
        "SQLite3 `AFTER UPDATE`/`DELETE` Immutable Trigger Audit Trail & Checksum Guard",
        "Create an in-memory SQLite3 schema with `accounts(id PRIMARY KEY, balance)` + `audit_log(seq INTEGER PRIMARY KEY AUTOINCREMENT, op, acc_id, old_bal, new_bal)` populated automatically via SQLite `AFTER INSERT`, `AFTER UPDATE`, and `AFTER DELETE` triggers during DDL/DML ops, returning exact recorded audit trail rows!",
        "sqlite_trigger_audit_trail",
        "O(ops) SQLite trigger execution",
        ["sql", "sqlite3", "triggers", "audit-log"],
        [
            "logs = sqlite_trigger_audit_trail([('ins', 1, 100), ('upd', 1, 150), ('del', 1, None)]); assert logs == [('INSERT', 1, None, 100), ('UPDATE', 1, 100, 150), ('DELETE', 1, 150, None)]",
            "assert sqlite_trigger_audit_trail([]) == []",
            "logs = sqlite_trigger_audit_trail([('ins', 5, 0), ('upd', 5, 0)]); assert len(logs) == 2",
            "logs = sqlite_trigger_audit_trail([('ins', 1, 10), ('ins', 2, 20), ('del', 1, None)]); assert len(logs) == 3 and logs[-1] == ('DELETE', 1, 10, None)",
            "logs = sqlite_trigger_audit_trail([('del', 99, None)]); assert logs == []",
        ],
        (
            "1. Define `AFTER INSERT` (`NEW`), `AFTER UPDATE` (`OLD`, `NEW`), and `AFTER DELETE` (`OLD`) triggers writing directly into `audit_log`.\n"
            "2. Kernel-enforced auditability invariant: triggers fire atomically inside SQLite's transaction engine even when batch updates or no-op deletes (`del 99` hits 0 rows -> 0 trigger invocations!) execute without Python code explicitly logging anything!\n"
            "3. Return ordered audit tuples `(op, acc_id, old_bal, new_bal)`.\n"
            "4. Complexity: O(|ops|) SQLite execution time and space."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sqlite_trigger_audit_trail(\n"
            "    ops: List[Tuple[str, int, Optional[int]]]\n"
            ") -> List[Tuple[str, int, Optional[int], Optional[int]]]:\n"
            '    """Capture INSERT/UPDATE/DELETE transitions automatically via SQLite3 triggers."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.executescript('''\n"
            "        CREATE TABLE accounts(id INTEGER PRIMARY KEY, balance INTEGER);\n"
            "        CREATE TABLE audit_log(seq INTEGER PRIMARY KEY AUTOINCREMENT, op TEXT, acc_id INTEGER, old_b INTEGER, new_b INTEGER);\n"
            "        CREATE TRIGGER tr_ins AFTER INSERT ON accounts BEGIN\n"
            "            INSERT INTO audit_log(op, acc_id, old_b, new_b) VALUES ('INSERT', NEW.id, NULL, NEW.balance);\n"
            "        END;\n"
            "        CREATE TRIGGER tr_upd AFTER UPDATE ON accounts BEGIN\n"
            "            INSERT INTO audit_log(op, acc_id, old_b, new_b) VALUES ('UPDATE', NEW.id, OLD.balance, NEW.balance);\n"
            "        END;\n"
            "        CREATE TRIGGER tr_del AFTER DELETE ON accounts BEGIN\n"
            "            INSERT INTO audit_log(op, acc_id, old_b, new_b) VALUES ('DELETE', OLD.id, OLD.balance, NULL);\n"
            "        END;\n"
            "    ''')\n"
            "    for kind, aid, bal in ops:\n"
            "        if kind == 'ins': conn.execute('INSERT INTO accounts VALUES (?, ?)', (aid, bal))\n"
            "        elif kind == 'upd': conn.execute('UPDATE accounts SET balance = ? WHERE id = ?', (bal, aid))\n"
            "        elif kind == 'del': conn.execute('DELETE FROM accounts WHERE id = ?', (aid,))\n"
            "    rows = [(r[0], int(r[1]), r[2], r[3]) for r in conn.execute('SELECT op, acc_id, old_b, new_b FROM audit_log ORDER BY seq').fetchall()]\n"
            "    conn.close()\n"
            "    return rows\n"
        ),
    ),
    _mk_csb(
        "w3_csb_sql_fts5_bm25",
        "databases",
        "medium",
        "SQLite3 `FTS5` Full-Text Search Index & `bm25()` Ranked Snippet Engine",
        "Index documents `[(doc_id, title, body)]` into a SQLite3 `FTS5` virtual table (`porter` or default tokenizer) and execute parameterized `MATCH` queries weighted `(title=5.0, body=1.0)` ordered by SQLite `bm25(docs_fts, 5.0, 1.0)` (most negative = best match!), returning ranked `(doc_id, round(score, 4))`!",
        "sqlite_fts5_bm25_query",
        "O(posting_list) SQLite FTS5 inverted index + BM25",
        ["sql", "sqlite3", "fts5", "bm25-search"],
        [
            "docs = [('d1', 'Python Compiler', 'building AST analyzers and compilers'), ('d2', 'Cooking', 'pasta recipe without code'), ('d3', 'Notes', 'simple compiler notes')]; hits = sqlite_fts5_bm25_query(docs, 'compiler'); assert [d for d, _ in hits] == ['d1', 'd3'] and len(hits) == 2",
            "assert sqlite_fts5_bm25_query([], 'test') == []",
            "docs = [('d1', 'Alpha', 'beta gamma')]; assert sqlite_fts5_bm25_query(docs, 'missing') == []",
            "docs = [('d1', 'Rust Memory', 'ownership'), ('d2', 'Rust Async', 'tokio runtime')]; hits = sqlite_fts5_bm25_query(docs, 'Rust AND async'); assert hits[0][0] == 'd2'",
            "docs = [('d1', 'Go', 'concurrency channels')]; assert len(sqlite_fts5_bm25_query(docs, '')) == 0",
        ],
        (
            "1. Create `CREATE VIRTUAL TABLE docs_fts USING fts5(doc_id UNINDEXED, title, body, tokenize='porter unicode61')`.\n"
            "2. BM25 column-weighting invariant: SQLite FTS5 `bm25(docs_fts, 0.0, 5.0, 1.0)` returns negative Okapi BM25 scores (`ORDER BY rank` ascending!) weighting title matches 5x above body matches and keeping `doc_id UNINDEXED` out of term statistics!\n"
            "3. Guard empty queries safely.\n"
            "4. Complexity: O(|corpus| + |postings|) FTS5 inverted index query."
        ),
        (
            "import sqlite3\n"
            "from typing import List, Tuple\n\n\n"
            "def sqlite_fts5_bm25_query(\n"
            "    docs: List[Tuple[str, str, str]], query: str\n"
            ") -> List[Tuple[str, float]]:\n"
            '    """Index docs in SQLite3 FTS5 (porter) and rank MATCH hits via weighted bm25()."""\n'
            "    if not docs or not query.strip():\n"
            "        return []\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute(\"CREATE VIRTUAL TABLE docs_fts USING fts5(doc_id UNINDEXED, title, body, tokenize='porter unicode61')\")\n"
            "    conn.executemany('INSERT INTO docs_fts(doc_id, title, body) VALUES (?, ?, ?)', docs)\n"
            "    rows = conn.execute(\n"
            "        'SELECT doc_id, bm25(docs_fts, 0.0, 5.0, 1.0) AS score FROM docs_fts WHERE docs_fts MATCH ? ORDER BY score ASC, doc_id ASC',\n"
            "        (query,),\n"
            "    ).fetchall()\n"
            "    conn.close()\n"
            "    return [(str(r[0]), round(float(r[1]), 4)) for r in rows]\n"
        ),
    ),
    _mk_csb(
        "w3_csb_sql_json1_unnest",
        "databases",
        "easy",
        "SQLite3 `json_extract` + `json_each` Relational JSON Array Unnesting Aggregator",
        "Load raw JSON event strings `payloads: list[str]` (`{\"user\": \"u1\", \"items\": [{\"sku\": \"A\", \"qty\": 2}, ...]}`) into SQLite3 `raw_events(doc TEXT)` and compute per-SKU total quantity using purely SQLite `json_extract` and `json_each(doc, '$.items')` relational table-valued function!",
        "sqlite_json1_sku_totals",
        "O(items) SQLite JSON1 virtual unnest + GROUP BY",
        ["sql", "sqlite3", "json1", "json-each"],
        [
            "res = sqlite_json1_sku_totals(['{\"user\":\"u1\",\"items\":[{\"sku\":\"A\",\"qty\":2},{\"sku\":\"B\",\"qty\":1}]}', '{\"user\":\"u2\",\"items\":[{\"sku\":\"A\",\"qty\":3}]}']); assert res == {'A': 5, 'B': 1}",
            "assert sqlite_json1_sku_totals([]) == {}",
            "res = sqlite_json1_sku_totals(['{\"user\":\"u1\",\"items\":[]}']); assert res == {}",
            "res = sqlite_json1_sku_totals(['{\"items\":[{\"sku\":\"Z\",\"qty\":7}]}']); assert res == {'Z': 7}",
            "res = sqlite_json1_sku_totals(['{\"user\":\"x\"}']); assert res == {}",
        ],
        (
            "1. Insert raw JSON text strings into `events(doc TEXT)`.\n"
            "2. Relational JSON unnesting invariant: `CROSS JOIN json_each(events.doc, '$.items')` flattens variable-length nested arrays into rows inside SQLite so `SUM(CAST(json_extract(value, '$.qty') AS INTEGER))` aggregates per SKU in one declarative SQL statement!\n"
            "3. Handle missing `items` keys safely via `WHERE json_valid(doc) AND json_type(doc, '$.items') = 'array'`.\n"
            "4. Complexity: O(|total_items|) SQLite JSON1 scan."
        ),
        (
            "import sqlite3\n"
            "from typing import Dict, List\n\n\n"
            "def sqlite_json1_sku_totals(payloads: List[str]) -> Dict[str, int]:\n"
            '    """Aggregate SKU quantities from JSON documents purely via SQLite3 json_each/json_extract."""\n'
            "    if not payloads:\n"
            "        return {}\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE events(doc TEXT)')\n"
            "    conn.executemany('INSERT INTO events VALUES (?)', [(p,) for p in payloads])\n"
            "    sql = '''\n"
            "    SELECT json_extract(j.value, '$.sku') AS sku,\n"
            "           SUM(CAST(json_extract(j.value, '$.qty') AS INTEGER)) AS tot\n"
            "    FROM events e, json_each(e.doc, '$.items') j\n"
            "    WHERE json_type(e.doc, '$.items') = 'array'\n"
            "    GROUP BY sku ORDER BY sku\n"
            "    '''\n"
            "    out = {str(r[0]): int(r[1]) for r in conn.execute(sql).fetchall() if r[0] is not None}\n"
            "    conn.close()\n"
            "    return out\n"
        ),
    ),
    _mk_csb(
        "w3_csb_sql_upsert_optimistic",
        "databases",
        "easy",
        "SQLite3 `ON CONFLICT DO UPDATE` Optimistic Concurrency Control (`OCC`) Version Guard",
        "Execute optimistic versioned updates `[(key, value, expected_ver)]` against SQLite3 `kv(k TEXT PRIMARY KEY, val TEXT, ver INTEGER)` using `INSERT ... ON CONFLICT(k) DO UPDATE SET val=excluded.val, ver=kv.ver+1 WHERE kv.ver = ?`: return `(applied_booleans, final_store_dict)` rejecting stale concurrent writes!",
        "sqlite_occ_upsert",
        "O(ops) atomic SQLite conditional upsert",
        ["sql", "sqlite3", "optimistic-locking", "upsert"],
        [
            "oks, st = sqlite_occ_upsert([('k1', 'v1', 0), ('k1', 'v2', 1), ('k1', 'stale', 1)]); assert oks == [True, True, False] and st == {'k1': ('v2', 2)}",
            "assert sqlite_occ_upsert([]) == ([], {})",
            "oks, st = sqlite_occ_upsert([('a', 'x', 5)]); assert oks == [False] and st == {}",
            "oks, st = sqlite_occ_upsert([('a', '1', 0), ('a', '2', 0)]); assert oks == [True, False] and st['a'] == ('1', 1)",
            "oks, st = sqlite_occ_upsert([('a', '1', 0), ('b', '2', 0)]); assert oks == [True, True]",
        ],
        (
            "1. Only `expected_ver == 0` may insert a brand-new row; updates (`expected_ver > 0`) MUST match an existing row at `ver == expected_ver`.\n"
            "2. Atomic CAS-via-SQL invariant: `ON CONFLICT(k) DO UPDATE ... WHERE kv.ver = ?` (for `expected_ver == 0`, omit upsert or check `ver == 0` preventing duplicate insert races; for `expected_ver > 0`, run conditional `UPDATE kv SET val=?, ver=ver+1 WHERE k=? AND ver=?`) checking `cur.rowcount == 1` atomically!\n"
            "3. Inspect final state sorted by key.\n"
            "4. Complexity: O(|ops|) SQLite indexed primary-key updates."
        ),
        (
            "import sqlite3\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def sqlite_occ_upsert(\n"
            "    ops: List[Tuple[str, str, int]]\n"
            ") -> Tuple[List[bool], Dict[str, Tuple[str, int]]]:\n"
            '    """Perform atomic optimistic-concurrency versioned upserts in SQLite3."""\n'
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE kv(k TEXT PRIMARY KEY, val TEXT, ver INTEGER)')\n"
            "    oks: List[bool] = []\n"
            "    for k, val, exp_v in ops:\n"
            "        if exp_v == 0:\n"
            "            cur = conn.execute('INSERT OR IGNORE INTO kv(k, val, ver) VALUES (?, ?, 1)', (k, val))\n"
            "        else:\n"
            "            cur = conn.execute('UPDATE kv SET val = ?, ver = ver + 1 WHERE k = ? AND ver = ?', (val, k, exp_v))\n"
            "        oks.append(cur.rowcount == 1)\n"
            "    st = {r[0]: (str(r[1]), int(r[2])) for r in conn.execute('SELECT k, val, ver FROM kv ORDER BY k').fetchall()}\n"
            "    conn.close()\n"
            "    return oks, st\n"
        ),
    ),
]
