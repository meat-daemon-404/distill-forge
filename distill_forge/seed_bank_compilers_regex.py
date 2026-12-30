"""Curated Compilers, Parsers, Regex Engines, Type Inference & IR/VM CoT seeds."""

from __future__ import annotations

from typing import Any


def _mk_cmp(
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


COMPILER_REGEX_SEEDS: list[dict[str, Any]] = [
    _mk_cmp(
        "comp_pratt_expression_evaluator",
        "parsing_compilers",
        "hard",
        "Pratt Top-Down Operator Precedence Parser (Unary, Binary & Right-Assoc `^`)",
        "Implement a Pratt expression evaluator `eval_pratt(expr: str) -> int` supporting integers, unary `-` / `+`, parentheses, `+`, `-`, `*`, `//`, and right-associative exponentiation `^` (so `'2^3^2'` evaluates to `512`, and `'-3^2'` or unary precedence binds appropriately — handle unary `-` binding weaker than `^` or stronger: specify unary `-` binding power `35` between `*` (20) and `^` (40) or standard Python `-3**2 == -9`!). Let's specify Python precedence: `^` binds tightest (`bp=40, right-assoc`), unary `-` has `bp=30`, `*`/`//` have `20`, `+`/`-` have `10`.",
        "eval_pratt",
        "O(L) time and O(depth) stack space",
        ["compilers", "pratt-parser", "precedence"],
        [
            "assert eval_pratt('2 ^ 3 ^ 2') == 512",
            "assert eval_pratt('-3 ^ 2 + 10') == 1",
            "assert eval_pratt('2 + 3 * (4 - 1) // 2') == 6",
            "assert eval_pratt('--5 + 1') == 6",
        ],
        (
            "1. Tokenize whitespace-separated or adjacent integer literals, parentheses, and `//` or single-char operators.\n"
            "2. Pratt binding-power invariant: `parse_expr(min_bp)` evaluates `nud` (prefix unary `-`/`+` with `bp=30`, parenthesized subexpression, or integer) and loops while `lbp(next_op) > min_bp`, calling `parse_expr(lbp)` for left-associative ops and `parse_expr(lbp - 1)` for right-associative `^` (`lbp=40`)!\n"
            "3. Verify unary `-` binding below `^` matches mathematical `-3^2 = -9`.\n"
            "4. Complexity: O(L) time and O(depth) recursion stack."
        ),
        (
            "from typing import List\n\n\n"
            "def eval_pratt(expr: str) -> int:\n"
            '    """Evaluate integer arithmetic expression with right-assoc ^ via Pratt parsing."""\n'
            "    tokens: List[str] = []\n"
            "    i = 0\n"
            "    while i < len(expr):\n"
            "        if expr[i].isspace():\n"
            "            i += 1\n"
            "        elif expr[i:i + 2] == '//':\n"
            "            tokens.append('//')\n"
            "            i += 2\n"
            "        elif expr[i].isdigit():\n"
            "            j = i\n"
            "            while j < len(expr) and expr[j].isdigit():\n"
            "                j += 1\n"
            "            tokens.append(expr[i:j])\n"
            "            i = j\n"
            "        else:\n"
            "            tokens.append(expr[i])\n"
            "            i += 1\n"
            "    pos = [0]\n"
            "    lbp = {'+': 10, '-': 10, '*': 20, '//': 20, '^': 40}\n\n"
            "    def parse(min_bp: int) -> int:\n"
            "        tok = tokens[pos[0]]\n"
            "        pos[0] += 1\n"
            "        if tok == '(':\n"
            "            val = parse(0)\n"
            "            pos[0] += 1\n"
            "        elif tok == '-':\n"
            "            val = -parse(30)\n"
            "        elif tok == '+':\n"
            "            val = parse(30)\n"
            "        else:\n"
            "            val = int(tok)\n"
            "        while pos[0] < len(tokens):\n"
            "            op = tokens[pos[0]]\n"
            "            if op not in lbp or lbp[op] <= min_bp:\n"
            "                break\n"
            "            pos[0] += 1\n"
            "            rbp = lbp[op] - 1 if op == '^' else lbp[op]\n"
            "            rhs = parse(rbp)\n"
            "            if op == '+':\n"
            "                val += rhs\n"
            "            elif op == '-':\n"
            "                val -= rhs\n"
            "            elif op == '*':\n"
            "                val *= rhs\n"
            "            elif op == '//':\n"
            "                val //= rhs\n"
            "            elif op == '^':\n"
            "                val **= rhs\n"
            "        return val\n\n"
            "    return parse(0)\n"
        ),
    ),
    _mk_cmp(
        "comp_regex_memoized_redos_safe",
        "parsing_compilers",
        "hard",
        "ReDoS-Safe Memoized Regex Full-Match Engine (`.` / `*` / `+` / `?` / `\\` Escape)",
        "Implement `regex_fullmatch(pattern: str, text: str) -> bool` supporting literal characters, `.` (any single char), `*`, `+`, `?`, and `\\x` escapes in polynomial worst-case `O(|P| * |T|)` time using explicit state tokenization + DP/memoization over `(pi, ti)` so pathological `(a+)+b` patterns never catastrophically backtrack!",
        "regex_fullmatch",
        "O(|P| * |T|) time and O(|P| * |T|) space",
        ["compilers", "regex", "redos-safe", "dp"],
        [
            "assert regex_fullmatch('a*b+c?', 'aaabbb') is True and regex_fullmatch('a*b+c?', 'aaac') is False",
            "assert regex_fullmatch('a.*z', 'abcz') is True and regex_fullmatch('a\\\\.z', 'abz') is False and regex_fullmatch('a\\\\.z', 'a.z') is True",
            "assert regex_fullmatch('a+a+a+a+a+b', 'a' * 40) is False",
            "assert regex_fullmatch('', '') is True and regex_fullmatch('a?', '') is True",
        ],
        (
            "1. Parse `pattern` into quantified atoms `[(char_or_dot, min_rep, max_inf)]` handling `\\` escapes before inspecting quantifiers `*` (`0..inf`), `+` (`1..inf`), and `?` (`0..1`).\n"
            "2. Polynomial ReDoS-immunity invariant: DP/memoize boolean state `(atom_idx, text_idx)` over the finite `(|atoms|+1) x (|text|+1)` grid so exponential backtracking collapses to O(|P| * |T|)!\n"
            "3. Handle empty strings with trailing `a*`/`a?` nullable atoms cleanly.\n"
            "4. Complexity: O(|P| * |T|) time and O(|P| * |T|) space."
        ),
        (
            "from functools import lru_cache\nfrom typing import List, Optional, Tuple\n\n\n"
            "def regex_fullmatch(pattern: str, text: str) -> bool:\n"
            '    """Match pattern against full text in O(|P|*|T|) time immune to catastrophic backtracking."""\n'
            "    atoms: List[Tuple[Optional[str], int, bool]] = []\n"
            "    i = 0\n"
            "    while i < len(pattern):\n"
            "        if pattern[i] == '\\\\' and i + 1 < len(pattern):\n"
            "            ch: Optional[str] = pattern[i + 1]\n"
            "            i += 2\n"
            "        elif pattern[i] == '.':\n"
            "            ch = None\n"
            "            i += 1\n"
            "        else:\n"
            "            ch = pattern[i]\n"
            "            i += 1\n"
            "        if i < len(pattern) and pattern[i] in ('*', '+', '?'):\n"
            "            q = pattern[i]\n"
            "            i += 1\n"
            "            if q == '*':\n"
            "                atoms.append((ch, 0, True))\n"
            "            elif q == '+':\n"
            "                atoms.append((ch, 1, True))\n"
            "            else:\n"
            "                atoms.append((ch, 0, False))\n"
            "        else:\n"
            "            atoms.append((ch, 1, False))\n\n"
            "    m, n = len(atoms), len(text)\n"
            "    @lru_cache(maxsize=None)\n"
            "    def dp(ai: int, ti: int) -> bool:\n"
            "        if ai == m:\n"
            "            return ti == n\n"
            "        ch_a, min_r, inf_r = atoms[ai]\n"
            "        def char_ok(c: str) -> bool:\n"
            "            return ch_a is None or ch_a == c\n"
            "        if min_r == 1 and not inf_r:\n"
            "            return ti < n and char_ok(text[ti]) and dp(ai + 1, ti + 1)\n"
            "        if min_r == 0 and not inf_r:\n"
            "            return dp(ai + 1, ti) or (ti < n and char_ok(text[ti]) and dp(ai + 1, ti + 1))\n"
            "        if min_r == 0 and inf_r:\n"
            "            return dp(ai + 1, ti) or (ti < n and char_ok(text[ti]) and dp(ai, ti + 1))\n"
            "        # min_r == 1 and inf_r (+): consume 1 then behave like *\n"
            "        if ti >= n or not char_ok(text[ti]):\n"
            "            return False\n"
            "        return dp(ai + 1, ti + 1) or dp(ai, ti + 1)\n\n"
            "    return dp(0, 0)\n"
        ),
    ),
    _mk_cmp(
        "comp_hindley_milner_unification",
        "parsing_compilers",
        "hard",
        "Hindley-Milner Type Unification with Occurs Check & Substitution Composition",
        "Implement Robinson / Hindley-Milner type unification over AST terms represented as strings (`'int'`, `'bool'` concrete), type variables (`'?a'`, `'?b'` starting with `'?'`), and compound arrows/pairs `('->', t1, t2)` or `('list', t1)`. Implement `unify_constraints(constraints: list[tuple]) -> dict[str, Any] | None` returning final resolved substitution map or `None` on mismatch or infinite recursive occurs check (`?a = ('list', '?a')`).",
        "unify_constraints",
        "O(size^2) worst-case substitution and O(size) space",
        ["compilers", "hindley-milner", "type-inference", "unification"],
        [
            "sub = unify_constraints([(('->', '?a', '?b'), ('->', 'int', ('list', '?a')))]); assert sub == {'?a': 'int', '?b': ('list', 'int')}",
            "assert unify_constraints([('?a', ('list', '?a'))]) is None",
            "assert unify_constraints([('int', 'bool')]) is None",
            "assert unify_constraints([]) == {}",
        ],
        (
            "1. Maintain substitution map `subst: dict[str, Term]` and walk bindings transitively via `apply_subst(term)`.\n"
            "2. Occurs-check invariant: before binding type variable `'?v'` to non-identical term `t`, recursively verify `'?v'` does NOT appear inside `apply_subst(t)` — preventing unsound infinite recursive types!\n"
            "3. Structural recursion decomposes matching tuples `('->', a1, a2)` vs `('->', b1, b2)` pairwise.\n"
            "4. Finally compress every variable binding transitively so callers receive fully resolved concrete/nested types.\n"
            "5. Complexity: O(size * depth) time and O(size) space."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def unify_constraints(constraints: List[Tuple[Any, Any]]) -> Optional[Dict[str, Any]]:\n"
            '    """Unify Hindley-Milner type equations with occurs check and transitive normalization."""\n'
            "    subst: Dict[str, Any] = {}\n\n"
            "    def apply(t: Any) -> Any:\n"
            "        if isinstance(t, str) and t.startswith('?'):\n"
            "            while isinstance(t, str) and t in subst:\n"
            "                t = subst[t]\n"
            "            if isinstance(t, tuple):\n"
            "                return tuple(apply(x) for x in t)\n"
            "            return t\n"
            "        if isinstance(t, tuple):\n"
            "            return tuple(apply(x) for x in t)\n"
            "        return t\n\n"
            "    def occurs(var: str, t: Any) -> bool:\n"
            "        t = apply(t)\n"
            "        if t == var:\n"
            "            return True\n"
            "        if isinstance(t, tuple):\n"
            "            return any(occurs(var, x) for x in t)\n"
            "        return False\n\n"
            "    def unify(a: Any, b: Any) -> bool:\n"
            "        a, b = apply(a), apply(b)\n"
            "        if a == b:\n"
            "            return True\n"
            "        if isinstance(a, str) and a.startswith('?'):\n"
            "            if occurs(a, b):\n"
            "                return False\n"
            "            subst[a] = b\n"
            "            return True\n"
            "        if isinstance(b, str) and b.startswith('?'):\n"
            "            if occurs(b, a):\n"
            "                return False\n"
            "            subst[b] = a\n"
            "            return True\n"
            "        if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and a[0] == b[0]:\n"
            "            return all(unify(x, y) for x, y in zip(a[1:], b[1:]))\n"
            "        return False\n\n"
            "    for lhs, rhs in constraints:\n"
            "        if not unify(lhs, rhs):\n"
            "            return None\n"
            "    return {k: apply(v) for k, v in subst.items()}\n"
        ),
    ),
    _mk_cmp(
        "comp_cyk_cfg_parser",
        "parsing_compilers",
        "hard",
        "CYK Cocke-Younger-Kasami Context-Free Grammar Recognizer in CNF",
        "Given Chomsky Normal Form (CNF) productions `binary_rules: list[tuple[str, str, str]]` (`A -> B C`), `terminal_rules: list[tuple[str, str]]` (`A -> ch`), `start_sym: str`, and input string `s`, decide membership in `O(N^3 * |G|)` using CYK bottom-up span DP (empty string accepted iff `(start_sym, '')` is in `terminal_rules`).",
        "cyk_accepts",
        "O(N^3 * |G|) time and O(N^2 * |V|) space",
        ["compilers", "cyk", "cfg", "parsing"],
        [
            "bin_r = [('S','A','B'), ('S','A','C'), ('C','S','B')]; term_r = [('A','a'), ('B','b')]; assert cyk_accepts(bin_r, term_r, 'S', 'aaabbb') is True and cyk_accepts(bin_r, term_r, 'S', 'aab') is False",
            "assert cyk_accepts([('S','A','A')], [('A','x')], 'S', 'xx') is True",
            "assert cyk_accepts([], [('S','')], 'S', '') is True and cyk_accepts([], [('S','a')], 'S', '') is False",
            "assert cyk_accepts([('S','A','B')], [('A','a'),('B','b')], 'S', 'a') is False",
        ],
        (
            "1. Pre-index terminal map `term_map[ch] -> set[NonTerminal]` and reverse binary map `(B, C) -> set[A]` (or iterate binary productions).\n"
            "2. Bottom-up span invariant: `dp[i][length]` stores non-terminals deriving `s[i:i + length]`; length 1 seeds from `term_map[s[i]]`, and length `>= 2` partitions at `split = 1..length - 1` checking `B in dp[i][split]` and `C in dp[i + split][length - split]`!\n"
            "3. Handle empty string `s == ''` via nullable `start_sym` check.\n"
            "4. Complexity: O(N^3 * |G|) time and O(N^2 * |V|) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, List, Set, Tuple\n\n\n"
            "def cyk_accepts(\n"
            "    binary_rules: List[Tuple[str, str, str]],\n"
            "    terminal_rules: List[Tuple[str, str]],\n"
            "    start_sym: str,\n"
            "    s: str,\n"
            ") -> bool:\n"
            '    """Decide string membership in a Chomsky Normal Form CFG via CYK span DP."""\n'
            "    if not s:\n"
            "        return (start_sym, '') in terminal_rules\n"
            "    tmap: DefaultDict[str, Set[str]] = defaultdict(set)\n"
            "    for lhs, ch in terminal_rules:\n"
            "        tmap[ch].add(lhs)\n"
            "    bmap: DefaultDict[Tuple[str, str], Set[str]] = defaultdict(set)\n"
            "    for lhs, b, c in binary_rules:\n"
            "        bmap[(b, c)].add(lhs)\n"
            "    n = len(s)\n"
            "    dp: List[List[Set[str]]] = [[set() for _ in range(n + 1)] for _ in range(n)]\n"
            "    for i, ch in enumerate(s):\n"
            "        dp[i][1] = set(tmap.get(ch, set()))\n"
            "    for length in range(2, n + 1):\n"
            "        for i in range(n - length + 1):\n"
            "            cell = dp[i][length]\n"
            "            for split in range(1, length):\n"
            "                left_nt = dp[i][split]\n"
            "                right_nt = dp[i + split][length - split]\n"
            "                if not left_nt or not right_nt:\n"
            "                    continue\n"
            "                for b in left_nt:\n"
            "                    for c in right_nt:\n"
            "                        if (b, c) in bmap:\n"
            "                            cell.update(bmap[(b, c)])\n"
            "    return start_sym in dp[0][n]\n"
        ),
    ),
    _mk_cmp(
        "comp_ll1_first_sets",
        "parsing_compilers",
        "medium",
        "CFG Nullable Symbols & `FIRST` Set Fixed-Point Dataflow Solver",
        "Given context-free productions `rules: list[tuple[str, list[str]]]` (uppercase or in `nonterminals: set[str]` are non-terminals, empty list `[]` denotes epsilon, anything else is a terminal), compute `(nullable: set[str], first: dict[str, set[str]])` via monotonic fixed-point iteration.",
        "compute_cfg_first_sets",
        "O(|N| * |rules| * |rhs|) fixed-point time",
        ["compilers", "ll1", "first-sets", "fixed-point"],
        [
            "nul, fst = compute_cfg_first_sets([('S',['A','B']),('A',['a']),('A',[]),('B',['b'])], {'S','A','B'}); assert nul == {'A'} and fst['S'] == {'a', 'b'}",
            "nul, fst = compute_cfg_first_sets([('S',['A','B']),('A',[]),('B',[])], {'S','A','B'}); assert nul == {'S','A','B'} and fst['S'] == set()",
            "assert compute_cfg_first_sets([], {'S'}) == (set(), {'S': set()})",
            "nul, fst = compute_cfg_first_sets([('A',['A','a']),('A',['b'])], {'A'}); assert fst['A'] == {'b'}",
        ],
        (
            "1. Compute `nullable` iteratively until fixed point: `X -> Y_1 ... Y_k` makes `X` nullable iff ALL `Y_i in nullable` (trivially true when `rhs == []`).\n"
            "2. Prefix-propagation invariant: for each production `X -> Y_1 ... Y_k`, add `FIRST(Y_i)` sequentially starting at `i = 0`, stopping immediately after the first `Y_i` NOT in `nullable`!\n"
            "3. Iterate until neither `nullable` nor any `first[X]` grows (guarantees termination even on left-recursive grammars!).\n"
            "4. Complexity: O(|N| * |G|) fixed-point time and O(|N| * |T|) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_cfg_first_sets(\n"
            "    rules: List[Tuple[str, List[str]]], nonterminals: Set[str]\n"
            ") -> Tuple[Set[str], Dict[str, Set[str]]]:\n"
            '    """Compute nullable non-terminals and terminal FIRST sets via fixed-point iteration."""\n'
            "    nullable: Set[str] = set()\n"
            "    first: Dict[str, Set[str]] = {nt: set() for nt in nonterminals}\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for lhs, rhs in rules:\n"
            "            if lhs not in nullable and all(sym in nullable for sym in rhs):\n"
            "                nullable.add(lhs)\n"
            "                changed = True\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for lhs, rhs in rules:\n"
            "            for sym in rhs:\n"
            "                if sym in nonterminals:\n"
            "                    before = len(first[lhs])\n"
            "                    first[lhs].update(first[sym])\n"
            "                    if len(first[lhs]) > before:\n"
            "                        changed = True\n"
            "                    if sym not in nullable:\n"
            "                        break\n"
            "                else:\n"
            "                    if sym not in first[lhs]:\n"
            "                        first[lhs].add(sym)\n"
            "                        changed = True\n"
            "                    break\n"
            "    return nullable, first\n"
        ),
    ),
    _mk_cmp(
        "comp_live_variables_dataflow",
        "parsing_compilers",
        "hard",
        "Backward Dataflow Live-Variable Bitset Analysis (`IN[B] = USE[B] | (OUT[B] - DEF[B])`)",
        "Given basic blocks `{bid: {'use': set[str], 'def': set[str], 'succ': list[int]}}` (where `'use'` holds variables read BEFORE any redefinition inside `B`), solve the backward dataflow equations `OUT[B] = union_{S in succ[B]} IN[S]` and `IN[B] = use[B] | (OUT[B] - def[B])` to exact fixed point, returning `{bid: (sorted_in, sorted_out)}`.",
        "solve_liveness",
        "O(blocks^2 * vars) fixed-point time",
        ["compilers", "dataflow", "liveness", "cfg"],
        [
            "cfg = {0: {'use': {'a'}, 'def': {'b'}, 'succ': [1]}, 1: {'use': {'b', 'c'}, 'def': set(), 'succ': []}}; assert solve_liveness(cfg) == {0: (['a', 'c'], ['b', 'c']), 1: (['b', 'c'], [])}",
            "cfg = {0: {'use': set(), 'def': {'x'}, 'succ': [1]}, 1: {'use': {'x'}, 'def': set(), 'succ': [0]}}; assert solve_liveness(cfg)[0] == ([], ['x'])",
            "assert solve_liveness({}) == {}",
            "cfg = {0: {'use': {'x'}, 'def': {'x'}, 'succ': []}}; assert solve_liveness(cfg) == {0: (['x'], [])}",
        ],
        (
            "1. Initialize `IN[B] = set()` and `OUT[B] = set()` for every block.\n"
            "2. Backward monotonicity invariant: repeatedly traverse blocks in reverse order updating `OUT[B] = union(IN[S] for S in succ[B])` and `IN[B] = use[B] | (OUT[B] - def[B])` until a full sweep produces zero changes (guaranteed to converge over finite variable sets even with loops!).\n"
            "3. Sort output lists for deterministic assertions.\n"
            "4. Complexity: O(|B|^2 * |V|) worst-case time and O(|B| * |V|) space."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def solve_liveness(cfg: Dict[int, Dict[str, Any]]) -> Dict[int, Tuple[List[str], List[str]]]:\n"
            '    """Solve backward CFG live-variable equations to exact fixed point."""\n'
            "    if not cfg:\n"
            "        return {}\n"
            "    live_in: Dict[int, Set[str]] = {b: set() for b in cfg}\n"
            "    live_out: Dict[int, Set[str]] = {b: set() for b in cfg}\n"
            "    bids = sorted(cfg.keys(), reverse=True)\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in bids:\n"
            "            out_b: Set[str] = set()\n"
            "            for s in cfg[b].get('succ', []):\n"
            "                out_b.update(live_in[s])\n"
            "            in_b = set(cfg[b].get('use', set())) | (out_b - set(cfg[b].get('def', set())))\n"
            "            if out_b != live_out[b] or in_b != live_in[b]:\n"
            "                live_out[b] = out_b\n"
            "                live_in[b] = in_b\n"
            "                changed = True\n"
            "    return {b: (sorted(live_in[b]), sorted(live_out[b])) for b in sorted(cfg)}\n"
        ),
    ),
    _mk_cmp(
        "comp_linear_scan_register_alloc",
        "parsing_compilers",
        "medium",
        "Poletto-Sarkar Linear-Scan Register Allocator (`[start, end]` Intervals + Spills)",
        "Given live intervals `[(var_name, start, end)]` and `num_regs >= 1`, allocate registers `0..num_regs-1` in ascending `start` order: expire active intervals with `active_end < cur_start`, assign a free register if available, else spill whichever of `(cur, longest_active)` ends LATER! Return `{'assigned': dict[str, int], 'spilled': list[str]}`.",
        "linear_scan_regalloc",
        "O(N log N) time and O(N) space",
        ["compilers", "register-allocation", "linear-scan"],
        [
            "res = linear_scan_regalloc([('a',0,5),('b',1,4),('c',2,3)], 2); assert res['spilled'] == ['a'] and set(res['assigned'].keys()) == {'b', 'c'}",
            "res = linear_scan_regalloc([('a',0,2),('b',3,5)], 1); assert res['spilled'] == [] and res['assigned'] == {'a': 0, 'b': 0}",
            "assert linear_scan_regalloc([], 2) == {'assigned': {}, 'spilled': []}",
            "res = linear_scan_regalloc([('a',0,10),('b',1,2)], 1); assert res['spilled'] == ['a'] and res['assigned'] == {'b': 0}",
        ],
        (
            "1. Sort intervals by `(start, end, var_name)`.\n"
            "2. Poletto-Sarkar spill invariant: expire all active intervals with `end < cur_start` returning their registers to `free_regs`; when `free_regs` is empty, compare `cur_end` vs `max(active, key=end)` — spilling whichever extends farthest frees a register early!\n"
            "3. Handle `num_regs <= 0` cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def linear_scan_regalloc(\n"
            "    intervals: List[Tuple[str, int, int]], num_regs: int\n"
            ") -> Dict[str, Any]:\n"
            '    """Allocate registers or pick optimal farthest-end spills via Poletto-Sarkar linear scan."""\n'
            "    ordered = sorted(intervals, key=lambda x: (x[1], x[2], x[0]))\n"
            "    free = list(range(num_regs - 1, -1, -1))\n"
            "    active: List[Tuple[int, str, int]] = []\n"
            "    assigned: Dict[str, int] = {}\n"
            "    spilled: List[str] = []\n"
            "    for var, start, end in ordered:\n"
            "        still_active: List[Tuple[int, str, int]] = []\n"
            "        for a_end, a_var, a_reg in active:\n"
            "            if a_end < start:\n"
            "                free.append(a_reg)\n"
            "            else:\n"
            "                still_active.append((a_end, a_var, a_reg))\n"
            "        active = still_active\n"
            "        if free:\n"
            "            reg = free.pop()\n"
            "            assigned[var] = reg\n"
            "            active.append((end, var, reg))\n"
            "        elif active:\n"
            "            far_idx = max(range(len(active)), key=lambda i: active[i][0])\n"
            "            if active[far_idx][0] > end:\n"
            "                _, spill_var, reg = active.pop(far_idx)\n"
            "                del assigned[spill_var]\n"
            "                spilled.append(spill_var)\n"
            "                assigned[var] = reg\n"
            "                active.append((end, var, reg))\n"
            "            else:\n"
            "                spilled.append(var)\n"
            "        else:\n"
            "            spilled.append(var)\n"
            "    return {'assigned': assigned, 'spilled': sorted(spilled)}\n"
        ),
    ),
    _mk_cmp(
        "comp_stack_bytecode_vm_jumps",
        "parsing_compilers",
        "medium",
        "Stack Bytecode Virtual Machine with Jumps, Locals & `CALL`/`RET` Frames",
        "Execute bytecode instructions `[op, arg?]` supporting `('PUSH', val)`, `('ADD',)`, `('SUB',)`, `('MUL',)`, `('LT',)`, `('LOAD', slot)`, `('STORE', slot)`, `('JMP', ip)`, `('JZ', ip)`, `('CALL', ip, n_args)`, `('RET',)` (pops return value and restores caller frame/locals!), and `('HALT',)` returning top of stack (with `max_steps` infinite-loop guard).",
        "run_bytecode_vm",
        "O(steps) time and O(stack + call_depth) space",
        ["compilers", "bytecode-vm", "interpreter"],
        [
            "prog = [('PUSH', 5), ('CALL', 3, 1), ('HALT',), ('LOAD', 0), ('PUSH', 1), ('ADD',), ('RET',)]; assert run_bytecode_vm(prog) == 6",
            "prog = [('PUSH', 0), ('JZ', 4), ('PUSH', 99), ('HALT',), ('PUSH', 42), ('HALT',)]; assert run_bytecode_vm(prog) == 42",
            "prog = [('PUSH', 3), ('PUSH', 4), ('MUL',), ('PUSH', 2), ('SUB',), ('HALT',)]; assert run_bytecode_vm(prog) == 10",
            "prog = [('PUSH', 7), ('STORE', 0), ('LOAD', 0), ('HALT',)]; assert run_bytecode_vm(prog) == 7",
        ],
        (
            "1. Maintain operand `stack`, current `locals_map: dict[int, int]`, instruction pointer `ip`, and `frames` storing `(return_ip, caller_locals)`.\n"
            "2. Frame isolation invariant: `CALL(target_ip, n_args)` pops `n_args` in reverse into the callee's fresh `locals` slots `0..n_args-1` while pushing `(ip + 1, saved_locals)` onto `frames`; `RET` pops top result, restores caller frame, and pushes result back onto operand stack!\n"
            "3. Enforce `max_steps` budget preventing runaway loops.\n"
            "4. Complexity: O(executed_steps) time and O(stack + depth) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def run_bytecode_vm(program: List[Tuple[Any, ...]], max_steps: int = 10000) -> int:\n"
            '    """Execute stack-machine bytecode supporting locals, conditional jumps, and CALL/RET frames."""\n'
            "    stack: List[int] = []\n"
            "    loc: Dict[int, int] = {}\n"
            "    frames: List[Tuple[int, Dict[int, int]]] = []\n"
            "    ip = 0\n"
            "    steps = 0\n"
            "    while 0 <= ip < len(program):\n"
            "        steps += 1\n"
            "        if steps > max_steps:\n"
            "            raise RuntimeError('step budget exceeded')\n"
            "        ins = program[ip]\n"
            "        op = ins[0]\n"
            "        if op == 'HALT':\n"
            "            return stack[-1] if stack else 0\n"
            "        if op == 'PUSH':\n"
            "            stack.append(int(ins[1]))\n"
            "            ip += 1\n"
            "        elif op in ('ADD', 'SUB', 'MUL', 'LT'):\n"
            "            b, a = stack.pop(), stack.pop()\n"
            "            if op == 'ADD':\n"
            "                stack.append(a + b)\n"
            "            elif op == 'SUB':\n"
            "                stack.append(a - b)\n"
            "            elif op == 'MUL':\n"
            "                stack.append(a * b)\n"
            "            else:\n"
            "                stack.append(1 if a < b else 0)\n"
            "            ip += 1\n"
            "        elif op == 'LOAD':\n"
            "            stack.append(loc.get(int(ins[1]), 0))\n"
            "            ip += 1\n"
            "        elif op == 'STORE':\n"
            "            loc[int(ins[1])] = stack.pop()\n"
            "            ip += 1\n"
            "        elif op == 'JMP':\n"
            "            ip = int(ins[1])\n"
            "        elif op == 'JZ':\n"
            "            ip = int(ins[1]) if stack.pop() == 0 else (ip + 1)\n"
            "        elif op == 'CALL':\n"
            "            target, n_args = int(ins[1]), int(ins[2])\n"
            "            args = [stack.pop() for _ in range(n_args)][::-1]\n"
            "            frames.append((ip + 1, loc))\n"
            "            loc = {i: v for i, v in enumerate(args)}\n"
            "            ip = target\n"
            "        elif op == 'RET':\n"
            "            ret_val = stack.pop()\n"
            "            ip, loc = frames.pop()\n"
            "            stack.append(ret_val)\n"
            "        else:\n"
            "            raise ValueError(f'unknown op {op}')\n"
            "    return stack[-1] if stack else 0\n"
        ),
    ),
    _mk_cmp(
        "comp_ast_constant_folding_dce",
        "parsing_compilers",
        "medium",
        "Algebraic Simplification & Constant-Folding Optimizer on Expr AST",
        "Simplify nested arithmetic expression ASTs (`int`, variable `'x'`, or `('+', l, r)`, `('-', l, r)`, `('*', l, r)`): recursively fold `(int, int)` constants and apply algebraic identities `x + 0 -> x`, `0 + x -> x`, `x - 0 -> x`, `x * 1 -> x`, `1 * x -> x`, `x * 0 -> 0`, `0 * x -> 0`.",
        "fold_expr_ast",
        "O(nodes) time and O(depth) space",
        ["compilers", "constant-folding", "ast-opt"],
        [
            "assert fold_expr_ast(('+', ('*', ('-', 5, 2), 3), ('*', 'x', 0))) == 9",
            "assert fold_expr_ast(('+', 'x', ('*', 'y', 0))) == 'x'",
            "assert fold_expr_ast(('*', 1, ('-', 'a', 0))) == 'a'",
            "assert fold_expr_ast(42) == 42",
        ],
        (
            "1. Simplify children bottom-up BEFORE evaluating node-level rules so subtrees like `5 - 2` fold to `3` and trigger outer identities (`* 1`, `+ 0`) in a single pass!\n"
            "2. Constant-folding invariant: whenever BOTH simplified children are `int`, compute exact integer result; otherwise check `0`/`1` identities (`x * 0 -> 0`, `x + 0 -> x`, etc.) and special `a - a`? Keep pure `0`/`1` + `int` fold.\n"
            "3. Handle base ints and variable strings as leaf fixpoints.\n"
            "4. Complexity: O(N) time and O(H) recursion stack."
        ),
        (
            "from typing import Any\n\n\n"
            "def fold_expr_ast(node: Any) -> Any:\n"
            '    """Bottom-up constant folding and algebraic 0/1 identity simplifier."""\n'
            "    if not isinstance(node, tuple):\n"
            "        return node\n"
            "    op, lhs, rhs = node[0], fold_expr_ast(node[1]), fold_expr_ast(node[2])\n"
            "    if isinstance(lhs, int) and isinstance(rhs, int):\n"
            "        if op == '+':\n"
            "            return lhs + rhs\n"
            "        if op == '-':\n"
            "            return lhs - rhs\n"
            "        if op == '*':\n"
            "            return lhs * rhs\n"
            "    if op == '+':\n"
            "        if lhs == 0:\n"
            "            return rhs\n"
            "        if rhs == 0:\n"
            "            return lhs\n"
            "    elif op == '-':\n"
            "        if rhs == 0:\n"
            "            return lhs\n"
            "    elif op == '*':\n"
            "        if lhs == 0 or rhs == 0:\n"
            "            return 0\n"
            "        if lhs == 1:\n"
            "            return rhs\n"
            "        if rhs == 1:\n"
            "            return lhs\n"
            "    return (op, lhs, rhs)\n"
        ),
    ),
    _mk_cmp(
        "comp_thompson_nfa_epsilon_sim",
        "parsing_compilers",
        "hard",
        "Thompson NFA Simulator with Epsilon-Closure (`*`, `|`, Concatenation)",
        "Simulate an NFA given explicit transition table `trans: dict[tuple[int, str], list[int]]` (`''` denotes epsilon move!), `start: int`, `accept: set[int]`, and input `text: str`, computing `epsilon_closure(states)` via BFS/DFS and advancing active state sets per character.",
        "simulate_nfa",
        "O(|T| * (S + E_eps)) time and O(S) space",
        ["compilers", "nfa", "thompson", "automata"],
        [
            "tr = {(0,''):[1,3], (1,'a'):[2], (2,''):[1,5], (3,'b'):[4], (4,''):[5]}; assert simulate_nfa(tr, 0, {5}, 'aaa') and simulate_nfa(tr, 0, {5}, 'b') and not simulate_nfa(tr, 0, {5}, 'ab')",
            "assert simulate_nfa({(0,''):[1]}, 0, {1}, '') is True",
            "assert simulate_nfa({}, 0, {1}, 'a') is False",
            "tr = {(0,'x'):[0]}; assert simulate_nfa(tr, 0, {0}, 'xxx') is True",
        ],
        (
            "1. Implement `eps_closure(seed_states)` via DFS/stack over `trans[(u, '')]` keeping a `visited` set so epsilon cycles never loop infinitely!\n"
            "2. NFA lockstep invariant: start with `cur = eps_closure({start})`, and for each character `ch` compute `nxt_seeds = union(trans[(u, ch)] for u in cur)` followed immediately by `cur = eps_closure(nxt_seeds)`!\n"
            "3. Accept iff `bool(cur & accept)` after consuming the entire string.\n"
            "4. Complexity: O(|T| * (|S| + |E|)) time and O(|S|) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def simulate_nfa(\n"
            "    trans: Dict[Tuple[int, str], List[int]],\n"
            "    start: int,\n"
            "    accept: Set[int],\n"
            "    text: str,\n"
            ") -> bool:\n"
            '    """Simulate an epsilon-NFA lockstep across text using cycle-safe epsilon closure."""\n'
            "    def eps_closure(seeds: Set[int]) -> Set[int]:\n"
            "        seen = set(seeds)\n"
            "        stk = list(seeds)\n"
            "        while stk:\n"
            "            u = stk.pop()\n"
            "            for v in trans.get((u, ''), ()):\n"
            "                if v not in seen:\n"
            "                    seen.add(v)\n"
            "                    stk.append(v)\n"
            "        return seen\n"
            "    cur = eps_closure({start})\n"
            "    for ch in text:\n"
            "        nxt: Set[int] = set()\n"
            "        for u in cur:\n"
            "            nxt.update(trans.get((u, ch), ()))\n"
            "        cur = eps_closure(nxt)\n"
            "        if not cur:\n"
            "            return False\n"
            "    return bool(cur & accept)\n"
        ),
    ),
    _mk_cmp(
        "comp_dominator_tree_iterative",
        "parsing_compilers",
        "hard",
        "Cooper-Harvey-Kennedy Immediate Dominator (`idom`) Fixed-Point CFG Solver",
        "Given reachable directed CFG `adj: dict[int, list[int]]` (`0..n-1`) and `entry: int`, compute immediate dominator `idom[u]` for every reachable node (`idom[entry] = entry`, unreachable nodes absent from result) via reverse-postorder iterative intersection.",
        "compute_idom",
        "O(V + E) typical time and O(V + E) space",
        ["compilers", "dominators", "ssa", "cfg"],
        [
            "adj = {0:[1], 1:[2,3], 2:[4], 3:[4], 4:[]}; assert compute_idom(adj, 0) == {0:0, 1:0, 2:1, 3:1, 4:1}",
            "adj = {0:[1], 1:[2,1], 2:[]}; assert compute_idom(adj, 0) == {0:0, 1:0, 2:1}",
            "adj = {0:[1], 2:[3]}; assert compute_idom(adj, 0) == {0:0, 1:0}",
            "assert compute_idom({0:[]}, 0) == {0:0}",
        ],
        (
            "1. Compute reverse postorder (RPO) from `entry`, indexing each reachable node `rpo_num[u]` and collecting predecessors `preds[v]` restricted to reachable nodes.\n"
            "2. Cooper-Harvey-Kennedy invariant: `intersect(b1, b2)` walks up `idom` pointers comparing `rpo_num` until meeting at lowest common dominator; sweep RPO nodes (excluding `entry`) intersecting already-computed predecessors until `idom` stabilizes!\n"
            "3. Unreachable nodes are cleanly excluded before iteration.\n"
            "4. Complexity: near-linear O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import DefaultDict, Dict, List, Set\n\n\n"
            "def compute_idom(adj: Dict[int, List[int]], entry: int) -> Dict[int, int]:\n"
            '    """Compute Cooper-Harvey-Kennedy immediate dominators on a directed CFG."""\n'
            "    visited: Set[int] = set()\n"
            "    post: List[int] = []\n"
            "    def dfs(u: int) -> None:\n"
            "        visited.add(u)\n"
            "        for v in adj.get(u, ()):\n"
            "            if v not in visited:\n"
            "                dfs(v)\n"
            "        post.append(u)\n"
            "    dfs(entry)\n"
            "    rpo = list(reversed(post))\n"
            "    rpo_idx = {u: i for i, u in enumerate(rpo)}\n"
            "    preds: DefaultDict[int, List[int]] = defaultdict(list)\n"
            "    for u in rpo:\n"
            "        for v in adj.get(u, ()):\n"
            "            if v in rpo_idx:\n"
            "                preds[v].append(u)\n"
            "    idom: Dict[int, int] = {entry: entry}\n"
            "    def intersect(b1: int, b2: int) -> int:\n"
            "        f1, f2 = b1, b2\n"
            "        while f1 != f2:\n"
            "            while rpo_idx[f1] > rpo_idx[f2]:\n"
            "                f1 = idom[f1]\n"
            "            while rpo_idx[f2] > rpo_idx[f1]:\n"
            "                f2 = idom[f2]\n"
            "        return f1\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for u in rpo[1:]:\n"
            "            ready = [p for p in preds[u] if p in idom]\n"
            "            new_id = ready[0]\n"
            "            for p in ready[1:]:\n"
            "                new_id = intersect(p, new_id)\n"
            "            if idom.get(u) != new_id:\n"
            "                idom[u] = new_id\n"
            "                changed = True\n"
            "    return idom\n"
        ),
    ),
    _mk_cmp(
        "comp_peephole_ir_optimizer",
        "parsing_compilers",
        "medium",
        "3-Address IR Peephole Optimizer (Copy Propagation & Redundant Self-Move Elimination)",
        "Given 3-address IR instructions `[(op, dst, a, b)]` (`'MOV'`, `'ADD'`, `'MUL'`, `'RET'`), track constant/copy aliases inside a single basic block: replace operands referencing a known alias `tmp -> src` (`MOV t, x`), drop no-op `MOV x, x`, and evaluate constant `ADD`/`MUL` into `MOV dst, const`, invalidating aliases when `dst` is overwritten!",
        "peephole_optimize_ir",
        "O(N) time and O(N) space",
        ["compilers", "peephole", "ir-optimization"],
        [
            "ir = [('MOV','t','x',None), ('ADD','y','t',0), ('MOV','y','y',None), ('RET','y',None,None)]; opt = peephole_optimize_ir(ir); assert ('ADD','y','x',0) in opt and ('MOV','y','y',None) not in opt",
            "ir = [('MOV','a',2,None), ('MOV','b',3,None), ('ADD','c','a','b'), ('RET','c',None,None)]; assert peephole_optimize_ir(ir)[-2] == ('MOV', 'c', 5, None)",
            "assert peephole_optimize_ir([]) == []",
            "ir = [('MOV','t','x',None), ('MOV','x',9,None), ('ADD','z','t',1)]; opt = peephole_optimize_ir(ir); assert opt[-1] == ('ADD', 'z', 't', 1)",
        ],
        (
            "1. Maintain `alias: dict[str, str | int]` mapping copy/constant variables within the basic block.\n"
            "2. Alias-invalidation invariant: substitute `a` and `b` using `alias` BEFORE executing instruction semantics, THEN invalidate BOTH `alias[dst]` AND any entries `[k for k, v in alias.items() if v == dst]` whenever `dst` is redefined so stale `t -> old_x` never survives `x = 9`!\n"
            "3. Fold `(ADD|MUL)` on two integer operands directly into `MOV dst, val` and omit redundant `MOV x, x`.\n"
            "4. Complexity: O(N) time (per small block) and O(N) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def peephole_optimize_ir(\n"
            "    ir: List[Tuple[str, Any, Any, Any]]\n"
            ") -> List[Tuple[str, Any, Any, Any]]:\n"
            '    """Run local copy/constant propagation and dead self-move removal on 3-address IR."""\n'
            "    alias: Dict[str, Any] = {}\n"
            "    out: List[Tuple[str, Any, Any, Any]] = []\n"
            "    def res(x: Any) -> Any:\n"
            "        return alias.get(x, x) if isinstance(x, str) else x\n"
            "    for op, dst, a, b in ir:\n"
            "        ra = res(a) if a is not None else None\n"
            "        rb = res(b) if b is not None else None\n"
            "        if op == 'RET':\n"
            "            out.append((op, res(dst), None, None))\n"
            "            continue\n"
            "        if op == 'ADD' and isinstance(ra, int) and isinstance(rb, int):\n"
            "            op, ra, rb = 'MOV', ra + rb, None\n"
            "        elif op == 'MUL' and isinstance(ra, int) and isinstance(rb, int):\n"
            "            op, ra, rb = 'MOV', ra * rb, None\n"
            "        if op == 'MOV' and dst == ra:\n"
            "            continue\n"
            "        for k in [k for k, v in alias.items() if k == dst or v == dst]:\n"
            "            del alias[k]\n"
            "        if op == 'MOV' and (isinstance(ra, int) or isinstance(ra, str)):\n"
            "            alias[dst] = ra\n"
            "        out.append((op, dst, ra, rb))\n"
            "    return out\n"
        ),
    ),
    _mk_cmp(
        "comp_semver_range_matcher",
        "parsing_compilers",
        "medium",
        "SemVer 2.0 Caret (`^`) & Tilde (`~`) Version Range Comparator",
        "Implement `satisfies_semver(version: str, spec: str) -> bool` parsing `MAJOR.MINOR.PATCH` and evaluating space-separated comparators (`>=1.2.3`, `<2.0.0`, `^1.2.3` -> `>=1.2.3 <2.0.0` with `^0.2.3 -> >=0.2.3 <0.3.0` and `^0.0.3 -> >=0.0.3 <0.0.4`, `~1.2.3` -> `>=1.2.3 <1.3.0`).",
        "satisfies_semver",
        "O(clauses) time and O(1) space",
        ["compilers", "semver", "package-manager"],
        [
            "assert satisfies_semver('1.5.0', '^1.2.3') and not satisfies_semver('2.0.0', '^1.2.3')",
            "assert satisfies_semver('0.2.9', '^0.2.3') and not satisfies_semver('0.3.0', '^0.2.3')",
            "assert satisfies_semver('1.2.9', '~1.2.3') and not satisfies_semver('1.3.0', '~1.2.3')",
            "assert satisfies_semver('1.4.0', '>=1.2.0 <1.5.0') and not satisfies_semver('1.5.0', '>=1.2.0 <1.5.0')",
        ],
        (
            "1. Parse version strings into comparable `(major, minor, patch)` integer 3-tuples.\n"
            "2. NPM SemVer caret invariant: `^M.m.p` locks the leftmost non-zero component (`M > 0 -> < (M+1, 0, 0)`, `M == 0 and m > 0 -> < (0, m+1, 0)`, `M == 0 and m == 0 -> < (0, 0, p+1)`), while `~M.m.p` locks `M.m` (`< (M, m+1, 0)`)!\n"
            "3. Evaluate every whitespace-delimited clause as logical AND.\n"
            "4. Complexity: O(clauses) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def satisfies_semver(version: str, spec: str) -> bool:\n"
            '    """Check whether SemVer M.m.p satisfies space-joined ^, ~, >=, <=, >, <, = clauses."""\n'
            "    def parse_v(s: str) -> Tuple[int, int, int]:\n"
            "        parts = s.strip().lstrip('v').split('.')\n"
            "        return int(parts[0]), int(parts[1]), int(parts[2])\n"
            "    v = parse_v(version)\n"
            "    for tok in spec.split():\n"
            "        if tok.startswith('^'):\n"
            "            M, m, p = parse_v(tok[1:])\n"
            "            hi = (M + 1, 0, 0) if M > 0 else ((0, m + 1, 0) if m > 0 else (0, 0, p + 1))\n"
            "            if not ((M, m, p) <= v < hi):\n"
            "                return False\n"
            "        elif tok.startswith('~'):\n"
            "            M, m, p = parse_v(tok[1:])\n"
            "            if not ((M, m, p) <= v < (M, m + 1, 0)):\n"
            "                return False\n"
            "        elif tok.startswith('>='):\n"
            "            if not (v >= parse_v(tok[2:])):\n"
            "                return False\n"
            "        elif tok.startswith('<='):\n"
            "            if not (v <= parse_v(tok[2:])):\n"
            "                return False\n"
            "        elif tok.startswith('>'):\n"
            "            if not (v > parse_v(tok[1:])):\n"
            "                return False\n"
            "        elif tok.startswith('<'):\n"
            "            if not (v < parse_v(tok[1:])):\n"
            "                return False\n"
            "        else:\n"
            "            if v != parse_v(tok.lstrip('=')):\n"
            "                return False\n"
            "    return True\n"
        ),
    ),
    _mk_cmp(
        "comp_sexpr_lexical_scope_eval",
        "parsing_compilers",
        "hard",
        "Lexically Scoped Scheme/Lisp S-Expression Evaluator (`let`, `if`, `+`, `-`, `*`, `=`)",
        "Parse and evaluate `(expr)` supporting integers, `'true'`/`'false'`, variables, `(+ a b ...)`, `(- a b)`, `(* a b ...)`, `(= a b)`, `(if cond t e)`, and `(let ((x e1) ...) body)` with lexical scope shadowing.",
        "eval_sexpr",
        "O(L) parse and O(eval_steps) time",
        ["compilers", "lisp", "sexpr", "lexical-scope"],
        [
            "assert eval_sexpr('(let ((x 10) (y 5)) (+ x (* y 2)))') == 20",
            "assert eval_sexpr('(let ((x 1)) (let ((x 2)) (+ x 3)))') == 5",
            "assert eval_sexpr('(if (= (+ 2 3) 5) (* 6 7) 0)') == 42",
            "assert eval_sexpr('(- 10 3)') == 7",
        ],
        (
            "1. Tokenize parentheses with whitespace padding `replace('(', ' ( ').replace(')', ' ) ').split()` into an S-expression AST of nested Python lists, integers, and strings.\n"
            "2. Lexical scoping invariant: evaluate `let` bindings sequentially against `env` into a fresh shallow child dict `{**env, **bindings}` so inner bindings shadow outer ones without mutating outer scopes!\n"
            "3. Short-circuit `(if cond t_branch f_branch)` so untaken branch never executes.\n"
            "4. Complexity: O(L) parse time and O(AST size) evaluation space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def eval_sexpr(src: str) -> Any:\n"
            '    """Parse and evaluate a lexically scoped integer/boolean S-expression."""\n'
            "    toks = src.replace('(', ' ( ').replace(')', ' ) ').split()\n"
            "    pos = [0]\n\n"
            "    def parse() -> Any:\n"
            "        t = toks[pos[0]]\n"
            "        pos[0] += 1\n"
            "        if t == '(':\n"
            "            lst = []\n"
            "            while toks[pos[0]] != ')':\n"
            "                lst.append(parse())\n"
            "            pos[0] += 1\n"
            "            return lst\n"
            "        if t == 'true':\n"
            "            return True\n"
            "        if t == 'false':\n"
            "            return False\n"
            "        if t.lstrip('-').isdigit() and t != '-':\n"
            "            return int(t)\n"
            "        return t\n\n"
            "    def ev(node: Any, env: Dict[str, Any]) -> Any:\n"
            "        if isinstance(node, (int, bool)):\n"
            "            return node\n"
            "        if isinstance(node, str):\n"
            "            return env[node]\n"
            "        op = node[0]\n"
            "        if op == 'let':\n"
            "            child = dict(env)\n"
            "            for var, expr in node[1]:\n"
            "                child[var] = ev(expr, env)\n"
            "            return ev(node[2], child)\n"
            "        if op == 'if':\n"
            "            return ev(node[2] if ev(node[1], env) else node[3], env)\n"
            "        args = [ev(a, env) for a in node[1:]]\n"
            "        if op == '+':\n"
            "            return sum(args)\n"
            "        if op == '-':\n"
            "            return -args[0] if len(args) == 1 else (args[0] - args[1])\n"
            "        if op == '*':\n"
            "            p = 1\n"
            "            for a in args:\n"
            "                p *= a\n"
            "            return p\n"
            "        if op == '=':\n"
            "            return args[0] == args[1]\n"
            "        raise ValueError(f'unknown form {op}')\n\n"
            "    return ev(parse(), {})\n"
        ),
    ),
    _mk_cmp(
        "comp_maximal_munch_lexer",
        "parsing_compilers",
        "medium",
        "Maximal-Munch Lexer Tracking `(kind, lexeme, line, col)` Source Spans",
        "Tokenize source string containing whitespace, `#` line comments, integers, floats (`12.34`), identifiers (`[A-Za-z_][A-Za-z0-9_]*`), two-char ops (`==`, `!=`, `<=`, `>=`, `->`), and single-char punctuation into `[(kind, lexeme, line, col)]` (`1`-indexed lines & columns), raising `ValueError` on unexpected characters.",
        "lex_tokens_with_spans",
        "O(N) time and O(N) space",
        ["compilers", "lexer", "source-spans"],
        [
            "toks = lex_tokens_with_spans('let x == 3.5 # c\\nx -> 1'); assert toks[0] == ('IDENT', 'let', 1, 1) and toks[2] == ('OP', '==', 1, 7) and toks[3] == ('FLOAT', '3.5', 1, 10) and toks[5] == ('OP', '->', 2, 3)",
            "assert lex_tokens_with_spans('  # comment only\\n  ') == []",
            "ok = False\ntry:\n    lex_tokens_with_spans('a @ b')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert lex_tokens_with_spans('42') == [('INT', '42', 1, 1)]",
        ],
        (
            "1. Track `(line, col)` starting at `(1, 1)` incrementing `line += 1, col = 1` ONLY on `'\\n'`.\n"
            "2. Maximal-munch invariant: match two-char operators (`==`, `!=`, `<=`, `>=`, `->`) BEFORE single-char tokens, and consume fractional `.digits` ONLY when `ch.isdigit()` continues after `'.'`!\n"
            "3. Skip whitespace and `# ... \\n` comments cleanly.\n"
            "4. Complexity: O(N) single-pass scan time and O(tokens) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def lex_tokens_with_spans(src: str) -> List[Tuple[str, str, int, int]]:\n"
            '    """Tokenize source with maximal munch and 1-indexed (line, col) source spans."""\n'
            "    out: List[Tuple[str, str, int, int]] = []\n"
            "    i, line, col, n = 0, 1, 1, len(src)\n"
            "    two_ops = {'==', '!=', '<=', '>=', '->'}\n"
            "    one_ops = set('+-*/=<>(),:;{}[]')\n"
            "    while i < n:\n"
            "        ch = src[i]\n"
            "        if ch == '\\n':\n"
            "            i += 1\n"
            "            line += 1\n"
            "            col = 1\n"
            "        elif ch in ' \\t\\r':\n"
            "            i += 1\n"
            "            col += 1\n"
            "        elif ch == '#':\n"
            "            while i < n and src[i] != '\\n':\n"
            "                i += 1\n"
            "                col += 1\n"
            "        elif ch.isalpha() or ch == '_':\n"
            "            j = i\n"
            "            while j < n and (src[j].isalnum() or src[j] == '_'):\n"
            "                j += 1\n"
            "            out.append(('IDENT', src[i:j], line, col))\n"
            "            col += j - i\n"
            "            i = j\n"
            "        elif ch.isdigit():\n"
            "            j = i\n"
            "            while j < n and src[j].isdigit():\n"
            "                j += 1\n"
            "            kind = 'INT'\n"
            "            if j + 1 < n and src[j] == '.' and src[j + 1].isdigit():\n"
            "                kind = 'FLOAT'\n"
            "                j += 1\n"
            "                while j < n and src[j].isdigit():\n"
            "                    j += 1\n"
            "            out.append((kind, src[i:j], line, col))\n"
            "            col += j - i\n"
            "            i = j\n"
            "        elif src[i:i + 2] in two_ops:\n"
            "            out.append(('OP', src[i:i + 2], line, col))\n"
            "            i += 2\n"
            "            col += 2\n"
            "        elif ch in one_ops:\n"
            "            out.append(('OP', ch, line, col))\n"
            "            i += 1\n"
            "            col += 1\n"
            "        else:\n"
            "            raise ValueError(f'unexpected char {ch!r} at {line}:{col}')\n"
            "    return out\n"
        ),
    ),
    _mk_cmp(
        "comp_cron_expression_next_match",
        "parsing_compilers",
        "medium",
        "5-Field Cron Expression Parser & Next Fire Minute Finder",
        "Parse standard 5-field cron `min hour dom mon dow` supporting `*`, `*/step`, ranges `a-b`, and comma lists `a,b,c`, and find the next matching `(year, month, day, hour, minute)` strictly AFTER `after_utc: tuple[int, int, int, int, int]` using `datetime` + `timedelta` (`max_days=400`).",
        "next_cron_occurrence",
        "O(minutes_scanned) bounded time",
        ["compilers", "cron", "parser", "datetime"],
        [
            "assert next_cron_occurrence('*/15 * * * *', (2026, 1, 1, 10, 15)) == (2026, 1, 1, 10, 30)",
            "assert next_cron_occurrence('30 14 1 * *', (2026, 1, 1, 15, 0)) == (2026, 2, 1, 14, 30)",
            "assert next_cron_occurrence('0 9 * * 1', (2026, 1, 4, 8, 0)) == (2026, 1, 5, 9, 0)",
            "assert next_cron_occurrence('0 0 31 2 *', (2026, 1, 1, 0, 0)) is None",
        ],
        (
            "1. Expand each field (`0..59`, `0..23`, `1..31`, `1..12`, `0..6` where `7 -> 0` Sun, matching Python `(weekday + 1) % 7`!) into exact integer bitsets/sets.\n"
            "2. Search optimization invariant: skip non-matching days by jumping straight `timedelta(days=1)` at midnight `(00:00)` before scanning hours/minutes, avoiding `400 * 1440` minute steps!\n"
            "3. Guard impossible dates like Feb 31 cleanly returning `None`.\n"
            "4. Complexity: O(days + 24 + 60) worst-case year scan and O(1) space."
        ),
        (
            "from datetime import datetime, timedelta\nfrom typing import Optional, Set, Tuple\n\n\n"
            "def next_cron_occurrence(\n"
            "    expr: str, after_utc: Tuple[int, int, int, int, int]\n"
            ") -> Optional[Tuple[int, int, int, int, int]]:\n"
            '    """Parse 5-field cron expression and return next strictly future (Y,M,D,H,Min)."""\n'
            "    def parse_field(tok: str, lo: int, hi: int, is_dow: bool = False) -> Set[int]:\n"
            "        res: Set[int] = set()\n"
            "        for part in tok.split(','):\n"
            "            step = 1\n"
            "            if '/' in part:\n"
            "                rng_s, st_s = part.split('/', 1)\n"
            "                step = max(1, int(st_s))\n"
            "            else:\n"
            "                rng_s = part\n"
            "            if rng_s == '*':\n"
            "                a, b = lo, hi\n"
            "            elif '-' in rng_s:\n"
            "                a_s, b_s = rng_s.split('-', 1)\n"
            "                a, b = int(a_s), int(b_s)\n"
            "            else:\n"
            "                a = b = int(rng_s)\n"
            "            for v in range(a, b + 1, step):\n"
            "                res.add(0 if (is_dow and v == 7) else v)\n"
            "        return res\n"
            "    f_min, f_hr, f_dom, f_mon, f_dow = expr.split()\n"
            "    mins = parse_field(f_min, 0, 59)\n"
            "    hrs = parse_field(f_hr, 0, 23)\n"
            "    doms = parse_field(f_dom, 1, 31)\n"
            "    mons = parse_field(f_mon, 1, 12)\n"
            "    dows = parse_field(f_dow, 0, 7, is_dow=True)\n"
            "    cur = datetime(*after_utc) + timedelta(minutes=1)\n"
            "    limit = cur + timedelta(days=400)\n"
            "    while cur <= limit:\n"
            "        dow = (cur.weekday() + 1) % 7\n"
            "        if cur.month not in mons or cur.day not in doms or dow not in dows:\n"
            "            cur = (cur + timedelta(days=1)).replace(hour=0, minute=0)\n"
            "            continue\n"
            "        if cur.hour not in hrs:\n"
            "            cur = (cur + timedelta(hours=1)).replace(minute=0)\n"
            "            continue\n"
            "        if cur.minute not in mins:\n"
            "            cur += timedelta(minutes=1)\n"
            "            continue\n"
            "        return (cur.year, cur.month, cur.day, cur.hour, cur.minute)\n"
            "    return None\n"
        ),
    ),
    _mk_cmp(
        "comp_glob_double_star_matcher",
        "parsing_compilers",
        "medium",
        "POSIX / Gitignore Path Glob Matcher (`**` Zero-or-More Segments, `*`, `?`)",
        "Implement `glob_path_match(pattern: str, path: str) -> bool` supporting segment-level `**` matching 0 or more path segments (`/`-separated) plus intra-segment `*` and `?` (never matching `/` across segments unless consumed by `**`!).",
        "glob_path_match",
        "O(|P_seg| * |Path_seg| * seg_len) memoized time",
        ["compilers", "glob", "path-matching"],
        [
            "assert glob_path_match('src/**/*.py', 'src/a/b/main.py') is True and glob_path_match('src/**/*.py', 'src/main.py') is True",
            "assert glob_path_match('src/*.py', 'src/a/main.py') is False and glob_path_match('src/*.py', 'src/main.py') is True",
            "assert glob_path_match('**/test_?.py', 'test_a.py') is True and glob_path_match('**/test_?.py', 'test_ab.py') is False",
            "assert glob_path_match('', '') is True",
        ],
        (
            "1. Split both `pattern` and `path` on `'/'` into segment lists (`''` -> `[]`).\n"
            "2. Segment boundary invariant: match single segment `*`/`?` strictly inside `seg_match(pat_seg, path_seg)` without crossing `'/'`, while `'**'` consumes `>= 0` segments via memoized `(pi, si)` recursion!\n"
            "3. Handle leading `'**/'` matching root-level files (`'**/x.py'` matches `'x.py'`).\n"
            "4. Complexity: O(|P| * |S| * L) memoized time and O(|P| * |S|) space."
        ),
        (
            "from functools import lru_cache\n\n\n"
            "def glob_path_match(pattern: str, path: str) -> bool:\n"
            '    """Match POSIX slash-separated paths against patterns with **, *, and ? wildcards."""\n'
            "    psegs = [s for s in pattern.split('/') if s != ''] if pattern else []\n"
            "    ssegs = [s for s in path.split('/') if s != ''] if path else []\n\n"
            "    def seg_match(p: str, s: str) -> bool:\n"
            "        @lru_cache(maxsize=None)\n"
            "        def dp(i: int, j: int) -> bool:\n"
            "            if i == len(p):\n"
            "                return j == len(s)\n"
            "            if p[i] == '*':\n"
            "                return dp(i + 1, j) or (j < len(s) and dp(i, j + 1))\n"
            "            if j < len(s) and (p[i] == '?' or p[i] == s[j]):\n"
            "                return dp(i + 1, j + 1)\n"
            "            return False\n"
            "        return dp(0, 0)\n\n"
            "    @lru_cache(maxsize=None)\n"
            "    def match_segs(pi: int, si: int) -> bool:\n"
            "        if pi == len(psegs):\n"
            "            return si == len(ssegs)\n"
            "        if psegs[pi] == '**':\n"
            "            return match_segs(pi + 1, si) or (si < len(ssegs) and match_segs(pi, si + 1))\n"
            "        return si < len(ssegs) and seg_match(psegs[pi], ssegs[si]) and match_segs(pi + 1, si + 1)\n\n"
            "    return match_segs(0, 0)\n"
        ),
    ),
    _mk_cmp(
        "comp_dfa_subset_construction",
        "parsing_compilers",
        "hard",
        "Rabin-Scott NFA-to-DFA Subset Construction with Dead-State Pruning",
        "Convert an NFA `(alphabet: list[str], trans: dict[tuple[int, str], list[int]], start: int, accept: set[int])` (including `''` epsilon edges) into a deterministic DFA returning `{'num_states': int, 'accept_states': set[int], 'transitions': dict[tuple[int, str], int]}` over reachable subset states.",
        "nfa_to_dfa",
        "O(2^S * |alphabet| * E) worst-case time",
        ["compilers", "dfa", "subset-construction", "automata"],
        [
            "dfa = nfa_to_dfa(['a','b'], {(0,'a'):[0,1], (0,'b'):[0], (1,'b'):[2]}, 0, {2}); assert dfa['num_states'] == 3 and len(dfa['accept_states']) == 1",
            "dfa = nfa_to_dfa(['a'], {(0,''):[1], (1,'a'):[2]}, 0, {2}); assert 0 not in dfa['accept_states'] and len(dfa['accept_states']) == 1",
            "dfa = nfa_to_dfa(['a'], {}, 0, {0}); assert dfa['num_states'] == 1 and dfa['accept_states'] == {0}",
            "dfa = nfa_to_dfa(['a'], {(0,'a'):[1]}, 0, {1}); assert (0, 'a') in dfa['transitions']",
        ],
        (
            "1. Compute `eps_closure` around `frozenset({start})` to assign DFA state `0`.\n"
            "2. Subset-construction invariant: BFS over newly discovered `frozenset[int]` NFA closures; for each `sym in alphabet`, take `eps_closure(union(trans[(u, sym)]))`, skip empty dead sets (`not nxt`), and map/enqueue new reachable subsets uniquely via `subset_to_id`!\n"
            "3. Mark any DFA state whose NFA subset intersects `accept` as accepting.\n"
            "4. Complexity: O(|DFA_states| * |alphabet| * |NFA|) time and space."
        ),
        (
            "from collections import deque\nfrom typing import Any, Deque, Dict, FrozenSet, List, Set, Tuple\n\n\n"
            "def nfa_to_dfa(\n"
            "    alphabet: List[str],\n"
            "    trans: Dict[Tuple[int, str], List[int]],\n"
            "    start: int,\n"
            "    accept: Set[int],\n"
            ") -> Dict[str, Any]:\n"
            '    """Convert epsilon-NFA to reachable deterministic DFA via Rabin-Scott subset construction."""\n'
            "    def eps(seeds: Set[int]) -> FrozenSet[int]:\n"
            "        seen = set(seeds)\n"
            "        stk = list(seeds)\n"
            "        while stk:\n"
            "            u = stk.pop()\n"
            "            for v in trans.get((u, ''), ()):\n"
            "                if v not in seen:\n"
            "                    seen.add(v)\n"
            "                    stk.append(v)\n"
            "        return frozenset(seen)\n"
            "    s0 = eps({start})\n"
            "    state_id: Dict[FrozenSet[int], int] = {s0: 0}\n"
            "    q: Deque[FrozenSet[int]] = deque([s0])\n"
            "    dfa_trans: Dict[Tuple[int, str], int] = {}\n"
            "    dfa_acc: Set[int] = {0} if (s0 & accept) else set()\n"
            "    while q:\n"
            "        cur = q.popleft()\n"
            "        cid = state_id[cur]\n"
            "        for sym in alphabet:\n"
            "            mv: Set[int] = set()\n"
            "            for u in cur:\n"
            "                mv.update(trans.get((u, sym), ()))\n"
            "            if not mv:\n"
            "                continue\n"
            "            nxt = eps(mv)\n"
            "            if nxt not in state_id:\n"
            "                nid = len(state_id)\n"
            "                state_id[nxt] = nid\n"
            "                q.append(nxt)\n"
            "                if nxt & accept:\n"
            "                    dfa_acc.add(nid)\n"
            "            dfa_trans[(cid, sym)] = state_id[nxt]\n"
            "    return {'num_states': len(state_id), 'accept_states': dfa_acc, 'transitions': dfa_trans}\n"
        ),
    ),
    _mk_cmp(
        "comp_tiny_sql_where_eval",
        "parsing_compilers",
        "medium",
        "In-Memory Tiny SQL Predicate Filter & Projection (`SELECT cols WHERE expr ORDER BY col`)",
        "Evaluate simple queries over `rows: list[dict[str, Any]]` given `select_cols: list[str]`, conjunctive/disjunctive `where_ast` (`('AND', a, b)`, `('OR', a, b)`, `('EQ'|'GT'|'LT', col, lit)`), `order_by: tuple[str, bool]` (`(col, desc)`), and `limit: int`, returning projected tuple rows.",
        "eval_tiny_sql",
        "O(N log N) time and O(N) space",
        ["compilers", "sql-engine", "ast-eval"],
        [
            "rows = [{'id':1,'age':30,'role':'eng'},{'id':2,'age':22,'role':'ops'},{'id':3,'age':28,'role':'eng'}]; ast = ('AND', ('EQ','role','eng'), ('GT','age',25)); assert eval_tiny_sql(rows, ['id','age'], ast, ('age', True), 5) == [(1, 30), (3, 28)]",
            "assert eval_tiny_sql([], ['id'], None, ('id', False), 10) == []",
            "rows = [{'id':1,'x':5},{'id':2,'x':15}]; assert eval_tiny_sql(rows, ['id'], ('OR', ('LT','x',10), ('EQ','id',2)), ('id', False), 1) == [(1,)]",
            "rows = [{'id':1}]; assert eval_tiny_sql(rows, ['id'], None, ('id', False), 0) == []",
        ],
        (
            "1. Compile or recursively interpret `where_ast` (`None` matches every row) supporting short-circuit `'AND'`/`'OR'` and relational `'EQ'`/`'GT'`/`'LT'` comparisons.\n"
            "2. Relational pipeline invariant: Filter -> Sort by `(row[order_col])` (reversing cleanly if `desc=True`) -> Slice `[:limit]` -> Project `tuple(row[c] for c in select_cols)`!\n"
            "3. Handle `limit <= 0` and empty table scans cleanly.\n"
            "4. Complexity: O(N * |AST| + K log K) time and O(K) space."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def eval_tiny_sql(\n"
            "    rows: List[Dict[str, Any]],\n"
            "    select_cols: List[str],\n"
            "    where_ast: Optional[Tuple[Any, ...]],\n"
            "    order_by: Tuple[str, bool],\n"
            "    limit: int,\n"
            ") -> List[Tuple[Any, ...]]:\n"
            '    """Evaluate SELECT/WHERE/ORDER BY/LIMIT query AST over in-memory table rows."""\n'
            "    if limit <= 0 or not rows:\n"
            "        return []\n"
            "    def pred(r: Dict[str, Any], node: Optional[Tuple[Any, ...]]) -> bool:\n"
            "        if node is None:\n"
            "            return True\n"
            "        op = node[0]\n"
            "        if op == 'AND':\n"
            "            return pred(r, node[1]) and pred(r, node[2])\n"
            "        if op == 'OR':\n"
            "            return pred(r, node[1]) or pred(r, node[2])\n"
            "        if op == 'EQ':\n"
            "            return r.get(node[1]) == node[2]\n"
            "        if op == 'GT':\n"
            "            return r.get(node[1]) > node[2]\n"
            "        if op == 'LT':\n"
            "            return r.get(node[1]) < node[2]\n"
            "        raise ValueError(f'bad op {op}')\n"
            "    filtered = [r for r in rows if pred(r, where_ast)]\n"
            "    ocol, desc = order_by\n"
            "    filtered.sort(key=lambda r: r.get(ocol), reverse=desc)\n"
            "    return [tuple(r.get(c) for c in select_cols) for r in filtered[:limit]]\n"
        ),
    ),
    _mk_cmp(
        "comp_template_filter_pipeline",
        "parsing_compilers",
        "easy",
        "Jinja-Style Safe Template Interpolation (`{{ var | upper | default:N/A }}`)",
        "Render `template: str` by replacing `{{ expr }}` placeholders (never executing arbitrary code!): split pipe chain `var | filter1 | filter2` supporting `trim`, `upper`, `lower`, `default:FALLBACK` (used when variable is missing or empty string `''`), leaving unknown text outside `{{ ... }}` verbatim.",
        "render_safe_template",
        "O(L) time and O(L) space",
        ["compilers", "template-engine", "safe-eval"],
        [
            "assert render_safe_template('Hi {{ name | trim | upper }}!', {'name': '  ada '}) == 'Hi ADA!'",
            "assert render_safe_template('Role: {{ role | default:guest }}', {}) == 'Role: guest'",
            "assert render_safe_template('A={{ x | default:0 | trim }}', {'x': ''}) == 'A=0'",
            "assert render_safe_template('plain text', {'a': '1'}) == 'plain text'",
        ],
        (
            "1. Match non-nested `{{ ... }}` spans via `re.sub` callback so user values containing `{{ ... }}` are NEVER recursively re-interpolated (preventing template-injection!).\n"
            "2. Split expression on `'|'`, look up base variable in `ctx` (defaulting to `''`), then fold pure string transforms sequentially.\n"
            "3. Notice `default:fallback` replaces only when current value is `None` or `''`.\n"
            "4. Complexity: O(L) time and O(L) output space."
        ),
        (
            "import re\nfrom typing import Any, Dict\n\n\n"
            "def render_safe_template(template: str, ctx: Dict[str, Any]) -> str:\n"
            '    """Render {{ var | filter }} placeholders safely without code execution or double-eval."""\n'
            "    def repl(m: re.Match[str]) -> str:\n"
            "        parts = [p.strip() for p in m.group(1).split('|')]\n"
            "        raw = ctx.get(parts[0])\n"
            "        val = '' if raw is None else str(raw)\n"
            "        for f in parts[1:]:\n"
            "            if f == 'trim':\n"
            "                val = val.strip()\n"
            "            elif f == 'upper':\n"
            "                val = val.upper()\n"
            "            elif f == 'lower':\n"
            "                val = val.lower()\n"
            "            elif f.startswith('default:'):\n"
            "                if val == '':\n"
            "                    val = f[8:]\n"
            "        return val\n"
            "    return re.sub(r'\\{\\{(.*?)\\}\\}', repl, template)\n"
        ),
    ),
    _mk_cmp(
        "comp_utf8_byte_offset_to_char",
        "parsing_compilers",
        "medium",
        "UTF-8 Byte-Offset to Unicode Codepoint Index Mapper (LSP/Tree-Sitter Bridge)",
        "Given string `text` (containing ASCII, CJK, and 4-byte emoji), precompute or map requested `byte_offsets: list[int]` into exact Python `str` character indices (raising `ValueError` if an offset lands inside a multi-byte UTF-8 continuation sequence or out of bounds `> len(utf8_bytes)`).",
        "map_utf8_bytes_to_chars",
        "O(N + Q) time and O(N) space",
        ["compilers", "utf8", "lsp", "source-spans"],
        [
            "assert map_utf8_bytes_to_chars('a中😀b', [0, 1, 4, 8, 9]) == [0, 1, 2, 3, 4]",
            "assert map_utf8_bytes_to_chars('', [0]) == [0]",
            "ok = False\ntry:\n    map_utf8_bytes_to_chars('中', [2])\nexcept ValueError:\n    ok = True\nassert ok",
            "assert map_utf8_bytes_to_chars('abc', [0, 3]) == [0, 3]",
        ],
        (
            "1. Walk each character `idx, ch` accumulating exact UTF-8 encoded length `len(ch.encode('utf-8'))` (`1`..`4` bytes) into a boundary map `byte_pos -> char_idx` (including trailing `total_bytes -> len(text)`!).\n"
            "2. Multi-byte alignment invariant: any valid character boundary exists as a key in `b2c`; missing keys immediately identify mid-rune byte offsets or out-of-range indices!\n"
            "3. Handle ASCII, 3-byte CJK, and 4-byte astral emoji cleanly.\n"
            "4. Complexity: O(len(text) + len(queries)) time and O(len(text)) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def map_utf8_bytes_to_chars(text: str, byte_offsets: List[int]) -> List[int]:\n"
            '    """Convert UTF-8 byte offsets to Unicode char indices, rejecting mid-codepoint offsets."""\n'
            "    b2c: Dict[int, int] = {0: 0}\n"
            "    bpos = 0\n"
            "    for cidx, ch in enumerate(text):\n"
            "        bpos += len(ch.encode('utf-8'))\n"
            "        b2c[bpos] = cidx + 1\n"
            "    out: List[int] = []\n"
            "    for bo in byte_offsets:\n"
            "        if bo not in b2c:\n"
            "            raise ValueError(f'invalid UTF-8 boundary offset {bo}')\n"
            "        out.append(b2c[bo])\n"
            "    return out\n"
        ),
    ),
    _mk_cmp(
        "comp_reaching_definitions_bitmask",
        "parsing_compilers",
        "medium",
        "Forward Dataflow Reaching-Definitions Bitset Solver",
        "Given CFG blocks `{bid: {'gen': int_mask, 'kill': int_mask, 'succ': list[int]}}` (`0` is entry), solve forward equations `IN[B] = OR_{P in preds[B]} OUT[P]` and `OUT[B] = GEN[B] | (IN[B] & ~KILL[B])` using Python arbitrary-precision bitmasks to exact fixed point.",
        "solve_reaching_defs",
        "O(|B|^2) bitmask fixed-point time",
        ["compilers", "dataflow", "reaching-definitions", "bitmask"],
        [
            "cfg = {0: {'gen': 0b001, 'kill': 0b010, 'succ': [1]}, 1: {'gen': 0b100, 'kill': 0b001, 'succ': []}}; assert solve_reaching_defs(cfg) == {0: (0, 0b001), 1: (0b001, 0b100)}",
            "cfg = {0: {'gen': 0b01, 'kill': 0, 'succ': [1]}, 1: {'gen': 0b10, 'kill': 0, 'succ': [0]}}; assert solve_reaching_defs(cfg) == {0: (0b11, 0b11), 1: (0b11, 0b11)}",
            "assert solve_reaching_defs({}) == {}",
            "cfg = {0: {'gen': 0b111, 'kill': 0b010, 'succ': []}}; assert solve_reaching_defs(cfg) == {0: (0, 0b111)}",
        ],
        (
            "1. Precompute `preds[b]` reverse edges for every block in `cfg`.\n"
            "2. Bitwise dataflow invariant: represent sets as non-negative ints; union is `|=` and set difference `IN & ~KILL` clears killed definition bits without needing universe width!\n"
            "3. Iterate in sorted block order until `in_b` and `out_b` stabilize across all blocks.\n"
            "4. Complexity: O(|B|^2) word operations and O(|B|) space."
        ),
        (
            "from collections import defaultdict\nfrom typing import Any, DefaultDict, Dict, List, Tuple\n\n\n"
            "def solve_reaching_defs(cfg: Dict[int, Dict[str, Any]]) -> Dict[int, Tuple[int, int]]:\n"
            '    """Solve forward reaching-definitions dataflow bitmasks to exact fixed point."""\n'
            "    if not cfg:\n"
            "        return {}\n"
            "    preds: DefaultDict[int, List[int]] = defaultdict(list)\n"
            "    for b, info in cfg.items():\n"
            "        for s in info.get('succ', []):\n"
            "            preds[s].append(b)\n"
            "    in_m: Dict[int, int] = {b: 0 for b in cfg}\n"
            "    out_m: Dict[int, int] = {b: 0 for b in cfg}\n"
            "    bids = sorted(cfg)\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in bids:\n"
            "            ib = 0\n"
            "            for p in preds[b]:\n"
            "                ib |= out_m[p]\n"
            "            gen = int(cfg[b].get('gen', 0))\n"
            "            kill = int(cfg[b].get('kill', 0))\n"
            "            ob = gen | (ib & ~kill)\n"
            "            if ib != in_m[b] or ob != out_m[b]:\n"
            "                in_m[b], out_m[b] = ib, ob\n"
            "                changed = True\n"
            "    return {b: (in_m[b], out_m[b]) for b in bids}\n"
        ),
    ),
    _mk_cmp(
        "comp_earley_recognizer_nullable",
        "parsing_compilers",
        "hard",
        "Earley Context-Free Grammar Recognizer Handling Arbitrary Ambiguity & Left Recursion",
        "Implement `earley_accepts(rules: list[tuple[str, list[str]]], nonterminals: set[str], start: str, tokens: list[str]) -> bool` building Earley chart sets `S[0..N]` via Scanner, Predictor, and Completer steps (supporting arbitrary CFG including left recursion and nullable productions!).",
        "earley_accepts",
        "O(N^3 * |G|) worst-case (O(N^2) unambiguous)",
        ["compilers", "earley", "cfg", "left-recursion"],
        [
            "rules = [('E',['E','+','E']),('E',['n'])]; assert earley_accepts(rules, {'E'}, 'E', ['n','+','n','+','n']) is True",
            "rules = [('S',['A','B']),('A',[]),('A',['a']),('B',['b'])]; assert earley_accepts(rules, {'S','A','B'}, 'S', ['b']) is True",
            "rules = [('S',['a','S','b']),('S',[])]; assert earley_accepts(rules, {'S'}, 'S', ['a','a','b','b']) and not earley_accepts(rules, {'S'}, 'S', ['a','b','b'])",
            "assert earley_accepts([('S',['a'])], {'S'}, 'S', []) is False",
        ],
        (
            "1. Represent an Earley item as `(lhs, tuple(rhs), dot, origin)` inside ordered deduplicated chart lists `charts[0..n]`.\n"
            "2. Nullable-closure invariant (Aycock-Horspool fix): whenever Predictor predicts `(B -> rhs)` from position `i` AND `B` is already known nullable (or completes at `i == origin`), immediately advance past `B` in waiting items at `i` so zero-length epsilon rules never cause missed completions!\n"
            "3. Accept iff `(start, rhs, len(rhs), 0)` appears in `charts[len(tokens)]`.\n"
            "4. Complexity: O(N^3 * |G|) worst-case and O(N^2 * |G|) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def earley_accepts(\n"
            "    rules: List[Tuple[str, List[str]]],\n"
            "    nonterminals: Set[str],\n"
            "    start: str,\n"
            "    tokens: List[str],\n"
            ") -> bool:\n"
            '    """Recognize arbitrary CFG strings (including left recursion and epsilon) via Earley chart."""\n'
            "    prods: Dict[str, List[Tuple[str, ...]]] = {nt: [] for nt in nonterminals}\n"
            "    for lhs, rhs in rules:\n"
            "        prods.setdefault(lhs, []).append(tuple(rhs))\n"
            "    n = len(tokens)\n"
            "    charts: List[List[Tuple[str, Tuple[str, ...], int, int]]] = [[] for _ in range(n + 1)]\n"
            "    seen: List[Set[Tuple[str, Tuple[str, ...], int, int]]] = [set() for _ in range(n + 1)]\n"
            "    def add(pos: int, item: Tuple[str, Tuple[str, ...], int, int]) -> None:\n"
            "        if item not in seen[pos]:\n"
            "            seen[pos].add(item)\n"
            "            charts[pos].append(item)\n"
            "    for rhs in prods.get(start, ()):\n"
            "        add(0, (start, rhs, 0, 0))\n"
            "    for i in range(n + 1):\n"
            "        idx = 0\n"
            "        while idx < len(charts[i]):\n"
            "            lhs, rhs, dot, orig = charts[i][idx]\n"
            "            idx += 1\n"
            "            if dot < len(rhs):\n"
            "                sym = rhs[dot]\n"
            "                if sym in nonterminals:\n"
            "                    for pr in prods.get(sym, ()):\n"
            "                        add(i, (sym, pr, 0, i))\n"
            "                    for c_lhs, c_rhs, c_dot, c_orig in list(charts[i]):\n"
            "                        if c_lhs == sym and c_orig == i and c_dot == len(c_rhs):\n"
            "                            add(i, (lhs, rhs, dot + 1, orig))\n"
            "                elif i < n and tokens[i] == sym:\n"
            "                    add(i + 1, (lhs, rhs, dot + 1, orig))\n"
            "            else:\n"
            "                for w_lhs, w_rhs, w_dot, w_orig in list(charts[orig]):\n"
            "                    if w_dot < len(w_rhs) and w_rhs[w_dot] == lhs:\n"
            "                        add(i, (w_lhs, w_rhs, w_dot + 1, w_orig))\n"
            "    return any(lhs == start and dot == len(rhs) and orig == 0 for lhs, rhs, dot, orig in charts[n])\n"
        ),
    ),
    _mk_cmp(
        "comp_closure_upvalue_vm",
        "parsing_compilers",
        "medium",
        "Closure Environment Capture & Free-Variable Analysis for Nested Functions",
        "Given AST for nested lambdas/lets (`('lit', int)`, `('var', str)`, `('add', e1, e2)`, `('lam', param: str, body)`, `('app', fn_expr, arg_expr)`), compute `(free_vars_at_root: list[str], eval_result)` supporting first-class lexical closures (e.g. `((lam 'x' (lam 'y' (+ x y))) 3) 4 -> 7`).",
        "eval_lambda_ast",
        "O(nodes) free-var analysis + runtime env lookup",
        ["compilers", "lambda-calculus", "closures"],
        [
            "fv, val = eval_lambda_ast(('app', ('app', ('lam', 'x', ('lam', 'y', ('add', ('var', 'x'), ('var', 'y')))), ('lit', 3)), ('lit', 4))); assert fv == [] and val == 7",
            "fv, val = eval_lambda_ast(('lam', 'x', ('add', ('var', 'x'), ('var', 'z')))); assert fv == ['z'] and callable(val)",
            "assert eval_lambda_ast(('add', ('lit', 2), ('lit', 5))) == ([], 7)",
            "assert eval_lambda_ast(('app', ('lam', 'x', ('var', 'x')), ('lit', 99))) == ([], 99)",
        ],
        (
            "1. Free-variable invariant: `free(lam x. body) = free(body) - {x}`; recursively union children.\n"
            "2. Lexical closure invariant: evaluating `('lam', param, body)` captures immutable snapshot `env_snap = dict(env)` inside a Python closure `(lambda arg, cap=env_snap: eval_in(body, {**cap, param: arg}))` so later/outer bindings never corrupt captured upvalues!\n"
            "3. Handle pure integer literals and binary additions cleanly.\n"
            "4. Complexity: O(AST nodes) analysis and evaluation."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def eval_lambda_ast(expr: Tuple[Any, ...]) -> Tuple[List[str], Any]:\n"
            '    """Compute free variables and evaluate lexically scoped lambda-calculus AST."""\n'
            "    def free_vars(node: Tuple[Any, ...]) -> Set[str]:\n"
            "        tag = node[0]\n"
            "        if tag == 'lit':\n"
            "            return set()\n"
            "        if tag == 'var':\n"
            "            return {node[1]}\n"
            "        if tag == 'add' or tag == 'app':\n"
            "            return free_vars(node[1]) | free_vars(node[2])\n"
            "        if tag == 'lam':\n"
            "            return free_vars(node[2]) - {node[1]}\n"
            "        return set()\n\n"
            "    def ev(node: Tuple[Any, ...], env: Dict[str, Any]) -> Any:\n"
            "        tag = node[0]\n"
            "        if tag == 'lit':\n"
            "            return node[1]\n"
            "        if tag == 'var':\n"
            "            return env.get(node[1])\n"
            "        if tag == 'add':\n"
            "            return ev(node[1], env) + ev(node[2], env)\n"
            "        if tag == 'lam':\n"
            "            param, body = node[1], node[2]\n"
            "            snap = dict(env)\n"
            "            return lambda arg: ev(body, {**snap, param: arg})\n"
            "        if tag == 'app':\n"
            "            fn = ev(node[1], env)\n"
            "            arg = ev(node[2], env)\n"
            "            return fn(arg)\n"
            "        raise ValueError(f'unknown node {tag}')\n\n"
            "    fvs = sorted(free_vars(expr))\n"
            "    val = ev(expr, {}) if not fvs else (lambda _x: None)\n"
            "    return fvs, val\n"
        ),
    ),
    _mk_cmp(
        "comp_html_balanced_tag_validator",
        "parsing_compilers",
        "easy",
        "HTML/XML Balanced Tag & Void-Element Nesting Validator",
        "Given minimal markup tokens `<tag>`, `</tag>`, `<tag/>` (ignoring attributes inside `<tag attr='x'>`), validate tag matching using an explicit tag stack while allowing standard HTML5 void tags (`br`, `hr`, `img`, `input`, `meta`, `link`) without closing tags, returning `(is_valid: bool, error_reason: str)`.",
        "validate_markup_tags",
        "O(L) time and O(depth) space",
        ["compilers", "html-parser", "tag-stack"],
        [
            "assert validate_markup_tags('<div><img src=\"x\"><span>ok</span></div>') == (True, '')",
            "assert validate_markup_tags('<div><span></div></span>')[0] is False",
            "assert validate_markup_tags('<div><p>hi</p>') == (False, 'unclosed:div')",
            "assert validate_markup_tags('<br/>') == (True, '') and validate_markup_tags('') == (True, '')",
        ],
        (
            "1. Scan `<...>` tags via `re.finditer` extracting leading slash `'/'`, lowercased tag name, and trailing self-closing `'/>'`.\n"
            "2. Stack nesting invariant: skip self-closing tags and HTML5 void elements (`br`, `hr`, `img`, `input`, `meta`, `link`); push opening tags; on `</tag>`, pop and verify top equals `tag`!\n"
            "3. Fail immediately on empty-stack closing tag or mismatch, and verify stack is empty at EOF.\n"
            "4. Complexity: O(L) time and O(nesting depth) space."
        ),
        (
            "import re\nfrom typing import List, Tuple\n\n\n"
            "def validate_markup_tags(html: str) -> Tuple[bool, str]:\n"
            '    """Validate balanced HTML/XML tag nesting honoring self-closing and void elements."""\n'
            "    voids = {'br', 'hr', 'img', 'input', 'meta', 'link'}\n"
            "    stk: List[str] = []\n"
            "    for m in re.finditer(r'<(/?)([A-Za-z][A-Za-z0-9]*)([^>]*)>', html):\n"
            "        closing, tag, rest = m.group(1) == '/', m.group(2).lower(), m.group(3)\n"
            "        if closing:\n"
            "            if not stk or stk[-1] != tag:\n"
            "                return False, f'mismatch:{tag}'\n"
            "            stk.pop()\n"
            "        elif rest.rstrip().endswith('/') or tag in voids:\n"
            "            continue\n"
            "        else:\n"
            "            stk.append(tag)\n"
            "    if stk:\n"
            "        return False, f'unclosed:{stk[-1]}'\n"
            "    return True, ''\n"
        ),
    ),
]
