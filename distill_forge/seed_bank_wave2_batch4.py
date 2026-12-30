"""Wave-2 Python CoT Expansion Batch 4: Compilers, Advanced Algorithms/Geometry, Security, Frontend, Async & RCA."""

from __future__ import annotations

from typing import Any


def _mk_b4(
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


WAVE2_BATCH4_SEEDS: list[dict[str, Any]] = [
    # ==================== COMPILERS & PARSERS ====================
    _mk_b4(
        "comp_peg_packrat_arithmetic",
        "parsing_compilers",
        "medium",
        "Packrat Memoized PEG Parser for Right-Associative Exponentiation & Unary Ops",
        "Implement a memoized Packrat recursive-descent parser `eval_peg_expr(expr: str) -> int` supporting whitespace, non-negative integers, `+`, `-`, `*`, `//`, unary `-`, parentheses, and right-associative `^` (`2^3^2 == 512`), raising `ValueError` on trailing tokens or syntax errors.",
        "eval_peg_expr",
        "O(N) packrat-memoized time and O(N) space",
        ["compilers", "peg", "packrat", "parser"],
        [
            "assert eval_peg_expr('2^3^2') == 512",
            "assert eval_peg_expr('-3 + 4 * (2 + 5)') == 25",
            "assert eval_peg_expr('17 // 5 - -2') == 5",
            "assert eval_peg_expr('((42))') == 42",
            "ok = False\ntry:\n    eval_peg_expr('2 + * 3')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Pre-strip whitespace into token stream or index with `(rule, pos)` packrat memo table.\n"
            "2. Precedence & associativity invariant: `add` (left-assoc `+,-`) -> `mul` (left-assoc `*,//`) -> `pow` (RIGHT-assoc `^` via recursive `base ** pow()`) -> `unary` -> `atom` (digits or `'(' add ')'`)!\n"
            "3. Guard empty input, division by zero, and unconsumed trailing tokens with `ValueError`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "def eval_peg_expr(expr: str) -> int:\n"
            '    """Evaluate integer expressions via memoized Packrat PEG grammar with right-assoc power."""\n'
            "    s = ''.join(expr.split())\n"
            "    if not s:\n"
            "        raise ValueError('empty expression')\n"
            "    memo: Dict[Tuple[str, int], Tuple[int, int]] = {}\n"
            "    def p_add(i: int) -> Tuple[int, int]:\n"
            "        key = ('add', i)\n"
            "        if key in memo:\n"
            "            return memo[key]\n"
            "        val, p = p_mul(i)\n"
            "        while p < len(s) and s[p] in '+-':\n"
            "            op = s[p]\n"
            "            rhs, p = p_mul(p + 1)\n"
            "            val = val + rhs if op == '+' else val - rhs\n"
            "        memo[key] = (val, p)\n"
            "        return val, p\n"
            "    def p_mul(i: int) -> Tuple[int, int]:\n"
            "        val, p = p_pow(i)\n"
            "        while p < len(s):\n"
            "            if s[p] == '*':\n"
            "                rhs, p = p_pow(p + 1)\n"
            "                val *= rhs\n"
            "            elif s[p:p+2] == '//':\n"
            "                rhs, p = p_pow(p + 2)\n"
            "                if rhs == 0:\n"
            "                    raise ValueError('division by zero')\n"
            "                val //= rhs\n"
            "            else:\n"
            "                break\n"
            "        return val, p\n"
            "    def p_pow(i: int) -> Tuple[int, int]:\n"
            "        val, p = p_unary(i)\n"
            "        if p < len(s) and s[p] == '^':\n"
            "            exp, p = p_pow(p + 1)\n"
            "            return val ** exp, p\n"
            "        return val, p\n"
            "    def p_unary(i: int) -> Tuple[int, int]:\n"
            "        if i < len(s) and s[i] == '-':\n"
            "            val, p = p_unary(i + 1)\n"
            "            return -val, p\n"
            "        return p_atom(i)\n"
            "    def p_atom(i: int) -> Tuple[int, int]:\n"
            "        if i < len(s) and s[i] == '(':\n"
            "            val, p = p_add(i + 1)\n"
            "            if p >= len(s) or s[p] != ')':\n"
            "                raise ValueError('unclosed paren')\n"
            "            return val, p + 1\n"
            "        j = i\n"
            "        while j < len(s) and s[j].isdigit():\n"
            "            j += 1\n"
            "        if j == i:\n"
            "            raise ValueError(f'expected int at {i}')\n"
            "        return int(s[i:j]), j\n"
            "    out, end = p_add(0)\n"
            "    if end != len(s):\n"
            "        raise ValueError(f'trailing token at {end}')\n"
            "    return out\n"
        ),
    ),
    _mk_b4(
        "comp_symbolic_differentiator",
        "parsing_compilers",
        "hard",
        "Symbolic AST Differentiator & Simplifier (`d/dx` over `+`, `-`, `*`, `pow`)",
        "Differentiate expression AST (`int`, var `str`, `('+', l, r)`, `('*', l, r)`, `('^', base, exp_int)`) w.r.t. variable `var: str` using sum, product (`u'v + uv'`), and power rules, applying algebraic `0`/`1` simplifications cleanly!",
        "symbolic_diff",
        "O(nodes) time and O(nodes) space",
        ["compilers", "symbolic-diff", "ast"],
        [
            "assert symbolic_diff(('+', ('^', 'x', 3), ('*', 2, 'x')), 'x') == ('+', ('*', 3, ('^', 'x', 2)), 2)",
            "assert symbolic_diff(42, 'x') == 0 and symbolic_diff('y', 'x') == 0 and symbolic_diff('x', 'x') == 1",
            "assert symbolic_diff(('^', 'x', 1), 'x') == 1",
            "assert symbolic_diff(('*', 'x', 'x'), 'x') == ('+', 'x', 'x')",
            "assert symbolic_diff(('+', 'x', 5), 'x') == 1",
        ],
        (
            "1. Apply base calculus rules recursively: `d(const)=0`, `d(x)=1`, `d(other)=0`, `d(u+v)=du+dv`, `d(u*v)=du*v + u*dv`, and chain-power `d(u^k) = k * u^(k-1) * du`.\n"
            "2. Algebraic normalization invariant: construct simplified nodes via smart `mk_add`/`mk_mul`/`mk_pow` constructors collapsing `*0 -> 0`, `*1 -> x`, `+0 -> x`, `^0 -> 1`, and `^1 -> u` inline!\n"
            "3. Handle constant-integer folding on all binary ops.\n"
            "4. Complexity: O(AST size) time and space."
        ),
        (
            "from typing import Any\n\n\n"
            "def symbolic_diff(expr: Any, var: str) -> Any:\n"
            '    """Compute simplified symbolic derivative d(expr)/d(var) over +/*/^ ASTs."""\n'
            "    def mk_add(a: Any, b: Any) -> Any:\n"
            "        if isinstance(a, int) and isinstance(b, int):\n"
            "            return a + b\n"
            "        if a == 0:\n"
            "            return b\n"
            "        if b == 0:\n"
            "            return a\n"
            "        return ('+', a, b)\n"
            "    def mk_mul(a: Any, b: Any) -> Any:\n"
            "        if isinstance(a, int) and isinstance(b, int):\n"
            "            return a * b\n"
            "        if a == 0 or b == 0:\n"
            "            return 0\n"
            "        if a == 1:\n"
            "            return b\n"
            "        if b == 1:\n"
            "            return a\n"
            "        return ('*', a, b)\n"
            "    def mk_pow(b: Any, e: int) -> Any:\n"
            "        if e == 0:\n"
            "            return 1\n"
            "        if e == 1:\n"
            "            return b\n"
            "        if isinstance(b, int):\n"
            "            return b ** e\n"
            "        return ('^', b, e)\n"
            "    if isinstance(expr, int):\n"
            "        return 0\n"
            "    if isinstance(expr, str):\n"
            "        return 1 if expr == var else 0\n"
            "    op, u, v = expr\n"
            "    if op == '+':\n"
            "        return mk_add(symbolic_diff(u, var), symbolic_diff(v, var))\n"
            "    if op == '*':\n"
            "        return mk_add(mk_mul(symbolic_diff(u, var), v), mk_mul(u, symbolic_diff(v, var)))\n"
            "    if op == '^':\n"
            "        k = int(v)\n"
            "        if k == 0:\n"
            "            return 0\n"
            "        return mk_mul(mk_mul(k, mk_pow(u, k - 1)), symbolic_diff(u, var))\n"
            "    raise ValueError(f'unsupported op {op}')\n"
        ),
    ),
    _mk_b4(
        "comp_forth_stack_interpreter",
        "parsing_compilers",
        "medium",
        "Forth-Style Stack VM Interpreter (`DUP`, `SWAP`, `OVER`, `ROT`, `+`, `-`, `*`)",
        "Execute space-separated Forth tokens supporting integers, `DUP`, `DROP`, `SWAP`, `OVER`, `ROT` (brings 3rd item to top: `a b c -> b c a`), `+`, `-`, `*`, returning final stack `list[int]` (raising `ValueError` on underflow).",
        "eval_forth",
        "O(T) time and O(T) stack space",
        ["compilers", "forth", "stack-vm"],
        [
            "assert eval_forth('3 4 + 2 *') == [14]",
            "assert eval_forth('1 2 3 ROT') == [2, 3, 1]",
            "assert eval_forth('5 DUP * OVER') if False else eval_forth('1 2 OVER') == [1, 2, 1]",
            "assert eval_forth('10 20 SWAP -') == [10]",
            "ok = False\ntry:\n    eval_forth('1 +')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Parse tokens left-to-right pushing signed integer literals directly onto `stack`.\n"
            "2. Stack-depth guard invariant: validate exact required stack height (`1` for `DUP/DROP`, `2` for `SWAP/OVER/+/-/*`, `3` for `ROT`) BEFORE popping so malformed programs fail cleanly with `ValueError` instead of `IndexError`!\n"
            "3. Verify `ROT` transforms `[..., a, b, c]` -> `[..., b, c, a]` and `OVER` copies second-to-top onto top.\n"
            "4. Complexity: O(tokens) time and O(stack) space."
        ),
        (
            "from typing import List\n\n\n"
            "def eval_forth(program: str) -> List[int]:\n"
            '    """Evaluate Forth-style stack operations returning final integer stack."""\n'
            "    stk: List[int] = []\n"
            "    for tok in program.split():\n"
            "        if tok.lstrip('-').isdigit() and tok != '-':\n"
            "            stk.append(int(tok))\n"
            "        elif tok == 'DUP':\n"
            "            if not stk:\n"
            "                raise ValueError('underflow')\n"
            "            stk.append(stk[-1])\n"
            "        elif tok == 'DROP':\n"
            "            if not stk:\n"
            "                raise ValueError('underflow')\n"
            "            stk.pop()\n"
            "        elif tok == 'SWAP':\n"
            "            if len(stk) < 2:\n"
            "                raise ValueError('underflow')\n"
            "            stk[-1], stk[-2] = stk[-2], stk[-1]\n"
            "        elif tok == 'OVER':\n"
            "            if len(stk) < 2:\n"
            "                raise ValueError('underflow')\n"
            "            stk.append(stk[-2])\n"
            "        elif tok == 'ROT':\n"
            "            if len(stk) < 3:\n"
            "                raise ValueError('underflow')\n"
            "            a, b, c = stk[-3], stk[-2], stk[-1]\n"
            "            stk[-3], stk[-2], stk[-1] = b, c, a\n"
            "        elif tok in ('+', '-', '*'):\n"
            "            if len(stk) < 2:\n"
            "                raise ValueError('underflow')\n"
            "            b, a = stk.pop(), stk.pop()\n"
            "            stk.append(a + b if tok == '+' else (a - b if tok == '-' else a * b))\n"
            "        else:\n"
            "            raise ValueError(f'unknown word {tok}')\n"
            "    return stk\n"
        ),
    ),
    _mk_b4(
        "comp_register_interference_graph",
        "parsing_compilers",
        "medium",
        "Chaitin-Briggs Register Interference Graph Builder from Live-Out Sets",
        "Given basic-block instruction sequence `[(def_vars: set[str], live_out_vars: set[str])]` and optional copy hints `[(dst, src)]` (which do NOT interfere if `src` is only copied to `dst` unless another def intervenes), build undirected interference graph `adj: dict[str, list[str]]` adding edges `(d, v)` for every `d in defs`, `v in live_out` with `v != d`!",
        "build_interference_graph",
        "O(I * D * L + V^2) time and O(V + E) space",
        ["compilers", "register-allocation", "interference-graph"],
        [
            "g = build_interference_graph([({'a'}, {'a', 'b'}), ({'c'}, {'b', 'c'})]); assert g == {'a': ['b'], 'b': ['a', 'c'], 'c': ['b']}",
            "g = build_interference_graph([({'a'}, {'a'})]); assert g == {'a': []}",
            "assert build_interference_graph([]) == {}",
            "g = build_interference_graph([({'x', 'y'}, {'x', 'y', 'z'})]); assert set(g['x']) == {'y', 'z'}",
            "g = build_interference_graph([({'a'}, set()), ({'b'}, set())]); assert g == {'a': [], 'b': []}",
        ],
        (
            "1. Collect all virtual registers appearing in any `defs` or `live_out` set so isolated non-interfering variables remain vertices with `[]` edges!\n"
            "2. Interference invariant: whenever instruction defines `d`, `d` cannot share a physical register with ANY distinct variable `v != d` simultaneously live at instruction exit (`live_out`) -> add symmetric edge `{d, v}`!\n"
            "3. Sort neighbor lists deterministically.\n"
            "4. Complexity: O(sum(|defs| * |live_out|) + V log V) time and O(V + E) space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def build_interference_graph(\n"
            "    steps: List[Tuple[Set[str], Set[str]]]\n"
            ") -> Dict[str, List[str]]:\n"
            '    """Build symmetric Chaitin-Briggs register interference graph from def/live-out sets."""\n'
            "    adj: Dict[str, Set[str]] = {}\n"
            "    for defs, live_out in steps:\n"
            "        for v in defs | live_out:\n"
            "            adj.setdefault(v, set())\n"
            "        for d in defs:\n"
            "            for l in live_out:\n"
            "                if d != l:\n"
            "                    adj[d].add(l)\n"
            "                    adj[l].add(d)\n"
            "    return {v: sorted(nbs) for v, nbs in sorted(adj.items())}\n"
        ),
    ),
    _mk_b4(
        "comp_include_macro_cycle_guard",
        "parsing_compilers",
        "medium",
        "Preprocessor `#include` Dependency Expander with Cycle Detection & Include-Once Cache",
        "Given `files: dict[str, list[str]]` where lines starting with `'#include <name>'` recursively inline target file contents and `entry: str`, expand flattened lines while tracking active include stack (raising `ValueError` on circular `#include`!) and skipping duplicate files if `pragma_once: set[str]` includes `'#pragma once'`.",
        "expand_includes",
        "O(total_output_lines) time and O(depth + output) space",
        ["compilers", "preprocessor", "include-guard"],
        [
            "fs = {'main': ['#include <a>', 'end'], 'a': ['line1', '#include <b>'], 'b': ['line2']}; assert expand_includes(fs, 'main') == ['line1', 'line2', 'end']",
            "fs = {'main': ['#include <a>', '#include <a>'], 'a': ['#pragma once', 'hi']}; assert expand_includes(fs, 'main') == ['hi']",
            "fs = {'a': ['#include <b>'], 'b': ['#include <a>']}; ok = False\ntry:\n    expand_includes(fs, 'a')\nexcept ValueError:\n    ok = True\nassert ok",
            "fs = {'main': ['hello']}; assert expand_includes(fs, 'main') == ['hello']",
            "fs = {'main': ['#include <missing>']}; ok = False\ntry:\n    expand_includes(fs, 'main')\nexcept KeyError:\n    ok = True\nassert ok",
        ],
        (
            "1. Maintain `active_stack: set[str]` of currently expanding files and `once_done: set[str]` for files marked `'#pragma once'`.\n"
            "2. Cycle vs diamond-include invariant: `active_stack` catches genuine cycles `A -> B -> A` raising `ValueError`, whereas `once_done` safely deduplicates non-cyclic diamond inclusions `main -> A`, `main -> B -> A`!\n"
            "3. Pop from `active_stack` on exit so sibling includes remain valid.\n"
            "4. Complexity: O(expanded lines) time and O(depth + expanded) space."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def expand_includes(files: Dict[str, List[str]], entry: str) -> List[str]:\n"
            '    """Recursively inline #include <name> honoring #pragma once and rejecting cycles."""\n'
            "    active: Set[str] = set()\n"
            "    once_seen: Set[str] = set()\n"
            "    out: List[str] = []\n"
            "    def visit(name: str) -> None:\n"
            "        if name in active:\n"
            "            raise ValueError(f'circular include {name}')\n"
            "        if name in once_seen:\n"
            "            return\n"
            "        lines = files[name]\n"
            "        active.add(name)\n"
            "        if '#pragma once' in lines:\n"
            "            once_seen.add(name)\n"
            "        for line in lines:\n"
            "            if line == '#pragma once':\n"
            "                continue\n"
            "            if line.startswith('#include <') and line.endswith('>'):\n"
            "                visit(line[10:-1])\n"
            "            else:\n"
            "                out.append(line)\n"
            "        active.remove(name)\n"
            "    visit(entry)\n"
            "    return out\n"
        ),
    ),

    # ==================== ADVANCED ALGORITHMS & GEOMETRY ====================
    _mk_b4(
        "adv_suffix_automaton_distinct",
        "strings",
        "hard",
        "Suffix Automaton (`SAM`) Counting Distinct Substrings in Linear `O(N)` Time",
        "Build a Suffix Automaton over string `s` in `O(N)` time and compute exact count of distinct non-empty substrings via `sum(len[u] - len[link[u]] for u >= 1)`.",
        "sam_distinct_substrings",
        "O(N) time and O(N) space",
        ["strings", "suffix-automaton", "sam"],
        [
            "assert sam_distinct_substrings('abcbc') == 12",
            "assert sam_distinct_substrings('banana') == 15",
            "assert sam_distinct_substrings('aaaa') == 4",
            "assert sam_distinct_substrings('') == 0",
            "assert sam_distinct_substrings('abcd') == 10",
        ],
        (
            "1. Maintain SAM states `{len, link, next: dict}` starting at root `0` (`len=0, link=-1`).\n"
            "2. State-cloning invariant: when extending `last` by `c` hits existing transition `q = next[p][c]` with `len[p] + 1 != len[q]`, clone `q` into `clone` with `len = len[p] + 1`, redirect suffix links, and avoid overcounting!\n"
            "3. Every state `u != 0` represents `len[u] - len[link[u]]` unique substrings.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def sam_distinct_substrings(s: str) -> int:\n"
            '    """Count exact distinct non-empty substrings in O(N) via Suffix Automaton."""\n'
            "    if not s:\n"
            "        return 0\n"
            "    lens: List[int] = [0]\n"
            "    link: List[int] = [-1]\n"
            "    nxt: List[Dict[str, int]] = [{}]\n"
            "    last = 0\n"
            "    for c in s:\n"
            "        cur = len(lens)\n"
            "        lens.append(lens[last] + 1)\n"
            "        link.append(0)\n"
            "        nxt.append({})\n"
            "        p = last\n"
            "        while p != -1 and c not in nxt[p]:\n"
            "            nxt[p][c] = cur\n"
            "            p = link[p]\n"
            "        if p == -1:\n"
            "            link[cur] = 0\n"
            "        else:\n"
            "            q = nxt[p][c]\n"
            "            if lens[p] + 1 == lens[q]:\n"
            "                link[cur] = q\n"
            "            else:\n"
            "                clone = len(lens)\n"
            "                lens.append(lens[p] + 1)\n"
            "                link.append(link[q])\n"
            "                nxt.append(dict(nxt[q]))\n"
            "                while p != -1 and nxt[p].get(c) == q:\n"
            "                    nxt[p][c] = clone\n"
            "                    p = link[p]\n"
            "                link[q] = link[cur] = clone\n"
            "        last = cur\n"
            "    return sum(lens[i] - lens[link[i]] for i in range(1, len(lens)))\n"
        ),
    ),
    _mk_b4(
        "adv_duval_min_cyclic_rotation",
        "strings",
        "medium",
        "Booth / Duval `O(N)` Lexicographically Minimal Cyclic Rotation",
        "Find the lexicographically smallest cyclic shift of string `s` in strict `O(N)` time and `O(N)` space using Duval's / Booth's failure-free two-pointer algorithm.",
        "min_cyclic_rotation",
        "O(N) time and O(N) space",
        ["strings", "duval", "lyndon", "cyclic-shift"],
        [
            "assert min_cyclic_rotation('cab') == 'abc'",
            "assert min_cyclic_rotation('bbba') == 'abbb'",
            "assert min_cyclic_rotation('aaaa') == 'aaaa'",
            "assert min_cyclic_rotation('') == ''",
            "assert min_cyclic_rotation('bbaaccaadd') == 'aaccaaddbb'",
        ],
        (
            "1. Concatenate `ss = s + s` conceptually using modulo indexing `(idx % n)` with candidate pointers `i = 0, j = 1` and match length `k = 0`.\n"
            "2. Duel elimination invariant: when `ss[i + k] > ss[j + k]`, EVERY starting point in `[i, i + k]` loses to `[j, j + k]`, so jump `i = i + k + 1` (and nudge `if i == j: i += 1`) — guaranteeing linear `<= 3N` steps!\n"
            "3. When `k == n` (periodic repetition), either `i` or `j` gives exact minimal rotation.\n"
            "4. Complexity: O(N) time and O(N) output slice space."
        ),
        (
            "def min_cyclic_rotation(s: str) -> str:\n"
            '    """Return lexicographically smallest cyclic rotation of s in O(N) time."""\n'
            "    n = len(s)\n"
            "    if n <= 1:\n"
            "        return s\n"
            "    i, j, k = 0, 1, 0\n"
            "    while i < n and j < n and k < n:\n"
            "        a = s[(i + k) % n]\n"
            "        b = s[(j + k) % n]\n"
            "        if a == b:\n"
            "            k += 1\n"
            "        elif a > b:\n"
            "            i += k + 1\n"
            "            if i == j:\n"
            "                i += 1\n"
            "            k = 0\n"
            "        else:\n"
            "            j += k + 1\n"
            "            if i == j:\n"
            "                j += 1\n"
            "            k = 0\n"
            "    start = min(i, j)\n"
            "    return s[start:] + s[:start]\n"
        ),
    ),
    _mk_b4(
        "adv_matrix_determinant_mod_p",
        "number_theory",
        "medium",
        "Exact Square Matrix Determinant Modulo Prime `P` via Gaussian Pivoting",
        "Compute `det(A) % mod` for an `n x n` integer matrix modulo prime `mod` (`mod >= 2`) via Gaussian elimination using modular inverse `pow(piv, mod - 2, mod)` and sign-flipping on row swaps (`1` for `0 x 0`).",
        "matrix_det_mod",
        "O(N^3) time and O(N^2) space",
        ["number-theory", "determinant", "linear-algebra"],
        [
            "assert matrix_det_mod([[1, 2], [3, 4]], 1000000007) == (-2) % 1000000007",
            "assert matrix_det_mod([[0, 1], [1, 0]], 998244353) == 998244352",
            "assert matrix_det_mod([[2, 4], [1, 2]], 1000000007) == 0",
            "assert matrix_det_mod([], 1000000007) == 1",
            "assert matrix_det_mod([[2, 1, 3], [0, 5, 1], [4, 2, 7]], 1000000007) == 10",
        ],
        (
            "1. Reduce all entries `m[i][j] %= mod` (`0 x 0` empty matrix returns `1`).\n"
            "2. Row-operation determinant invariant: swapping rows `k` and `piv` negates `det = (mod - det) % mod`; multiplying `det = (det * m[k][k]) % mod` and subtracting row multiples preserves exact modular determinant!\n"
            "3. Return `0` immediately whenever no non-zero pivot exists in column `k`.\n"
            "4. Complexity: O(N^3) modular ops and O(N^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def matrix_det_mod(a: List[List[int]], mod: int) -> int:\n"
            '    """Compute exact determinant of square matrix modulo prime mod."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return 1\n"
            "    m = [[x % mod for x in row] for row in a]\n"
            "    det = 1\n"
            "    for k in range(n):\n"
            "        piv = -1\n"
            "        for r in range(k, n):\n"
            "            if m[r][k] != 0:\n"
            "                piv = r\n"
            "                break\n"
            "        if piv == -1:\n"
            "            return 0\n"
            "        if piv != k:\n"
            "            m[k], m[piv] = m[piv], m[k]\n"
            "            det = (mod - det) % mod\n"
            "        det = (det * m[k][k]) % mod\n"
            "        inv = pow(m[k][k], mod - 2, mod)\n"
            "        for r in range(k + 1, n):\n"
            "            if m[r][k] != 0:\n"
            "                fac = (m[r][k] * inv) % mod\n"
            "                for c in range(k, n):\n"
            "                    m[r][c] = (m[r][c] - fac * m[k][c]) % mod\n"
            "    return det\n"
        ),
    ),
    _mk_b4(
        "adv_segment_intersection_exact",
        "geometry",
        "medium",
        "Exact Integer 2D Closed Line-Segment Intersection Check (Including Collinear Overlap)",
        "Given two closed 2D integer segments `AB = ((ax, ay), (bx, by))` and `CD = ((cx, cy), (dx, dy))`, determine whether they intersect (at an interior point, shared endpoint, or overlapping collinear segment) using pure integer orientations without floating-point division!",
        "segments_intersect",
        "O(1) exact integer arithmetic",
        ["geometry", "segments", "orientation"],
        [
            "assert segments_intersect(((0,0),(4,4)), ((0,4),(4,0))) is True",
            "assert segments_intersect(((0,0),(2,0)), ((2,0),(5,0))) is True",
            "assert segments_intersect(((0,0),(3,0)), ((1,0),(4,0))) is True",
            "assert segments_intersect(((0,0),(2,0)), ((3,0),(5,0))) is False",
            "assert segments_intersect(((0,0),(4,0)), ((1,1),(5,1))) is False",
        ],
        (
            "1. Compute signed 2D cross-product orientations `o1 = orient(A, B, C)`, `o2 = orient(A, B, D)`, `o3 = orient(C, D, A)`, `o4 = orient(C, D, B)` normalized to `{-1, 0, +1}`.\n"
            "2. Straddle invariant: proper crossing occurs iff `(o1 * o2 < 0) and (o3 * o4 < 0)`; boundary touch/collinear overlap occurs iff any `o_i == 0` AND that point lies inside the opposing segment's bounding box!\n"
            "3. Guard collinear-but-disjoint segments (`(0,0)-(2,0)` vs `(3,0)-(5,0)`) cleanly.\n"
            "4. Complexity: O(1) exact integer arithmetic."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def segments_intersect(\n"
            "    ab: Tuple[Tuple[int, int], Tuple[int, int]],\n"
            "    cd: Tuple[Tuple[int, int], Tuple[int, int]],\n"
            ") -> bool:\n"
            '    """Check exact intersection of two closed integer 2D line segments."""\n'
            "    a, b = ab\n"
            "    c, d = cd\n"
            "    def orient(p: Tuple[int, int], q: Tuple[int, int], r: Tuple[int, int]) -> int:\n"
            "        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])\n"
            "        return 1 if v > 0 else (-1 if v < 0 else 0)\n"
            "    def on_seg(p: Tuple[int, int], q: Tuple[int, int], r: Tuple[int, int]) -> bool:\n"
            "        return min(p[0], r[0]) <= q[0] <= max(p[0], r[0]) and min(p[1], r[1]) <= q[1] <= max(p[1], r[1])\n"
            "    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)\n"
            "    if o1 * o2 < 0 and o3 * o4 < 0:\n"
            "        return True\n"
            "    return (\n"
            "        (o1 == 0 and on_seg(a, c, b))\n"
            "        or (o2 == 0 and on_seg(a, d, b))\n"
            "        or (o3 == 0 and on_seg(c, a, d))\n"
            "        or (o4 == 0 and on_seg(c, b, d))\n"
            "    )\n"
        ),
    ),
    _mk_b4(
        "adv_polygon_shoelace_centroid",
        "geometry",
        "medium",
        "Simple Polygon Area & Geometric Centroid via Signed Shoelace Formula",
        "Given simple polygon vertices `[(x, y)]` in CW or CCW order (`len >= 3`), compute positive area `round(area, 6)` and exact centroid `(cx, cy)` (`round(..., 6)`), returning `(0.0, (0.0, 0.0))` for degenerate zero-area inputs.",
        "polygon_area_and_centroid",
        "O(V) time and O(1) space",
        ["geometry", "shoelace", "centroid", "polygon"],
        [
            "area, cent = polygon_area_and_centroid([(0, 0), (4, 0), (4, 4), (0, 4)]); assert area == 16.0 and cent == (2.0, 2.0)",
            "area, cent = polygon_area_and_centroid([(0, 0), (6, 0), (0, 3)]); assert area == 9.0 and cent == (2.0, 1.0)",
            "assert polygon_area_and_centroid([(0, 0), (1, 0), (2, 0)]) == (0.0, (0.0, 0.0))",
            "assert polygon_area_and_centroid([]) == (0.0, (0.0, 0.0))",
            "area, cent = polygon_area_and_centroid([(0, 0), (0, 4), (4, 4), (4, 0)]); assert area == 16.0 and cent == (2.0, 2.0)",
        ],
        (
            "1. Accumulate signed `2 * area = sum(x_i * y_{i+1} - x_{i+1} * y_i)` alongside weighted centroid numerators `(x_i + x_{i+1}) * cross_i` and `(y_i + y_{i+1}) * cross_i`!\n"
            "2. Orientation cancellation invariant: dividing numerator by signed `6 * signed_area = 3 * a2` preserves exact centroid coordinates regardless of CW vs CCW vertex order!\n"
            "3. Guard collinear degenerate polygons (`|a2| < 1e-12`) cleanly.\n"
            "4. Complexity: O(V) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def polygon_area_and_centroid(\n"
            "    poly: List[Tuple[float, float]]\n"
            ") -> Tuple[float, Tuple[float, float]]:\n"
            '    """Compute unsigned area and geometric centroid of a simple polygon via Shoelace."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return 0.0, (0.0, 0.0)\n"
            "    a2 = 0.0\n"
            "    cx_num = 0.0\n"
            "    cy_num = 0.0\n"
            "    for i in range(n):\n"
            "        x0, y0 = poly[i]\n"
            "        x1, y1 = poly[(i + 1) % n]\n"
            "        c = x0 * y1 - x1 * y0\n"
            "        a2 += c\n"
            "        cx_num += (x0 + x1) * c\n"
            "        cy_num += (y0 + y1) * c\n"
            "    if abs(a2) < 1e-12:\n"
            "        return 0.0, (0.0, 0.0)\n"
            "    return round(abs(a2) * 0.5, 6), (round(cx_num / (3.0 * a2), 6), round(cy_num / (3.0 * a2), 6))\n"
        ),
    ),
    _mk_b4(
        "adv_convex_point_log_check",
        "geometry",
        "hard",
        "Point Inside Convex Polygon in `O(log N)` Binary Search over Polar Wedges",
        "Given counterclockwise strictly-convex polygon `poly` (`len >= 3`), determine whether query point `p` lies inside or on the boundary in `O(log N)` time by binary-searching the angular triangle wedge anchored at `poly[0]`.",
        "point_in_convex_logn",
        "O(log N) per query and O(1) space",
        ["geometry", "convex-polygon", "binary-search"],
        [
            "sq = [(0,0),(4,0),(4,4),(0,4)]; assert point_in_convex_logn(sq, (2, 2)) is True and point_in_convex_logn(sq, (4, 2)) is True and point_in_convex_logn(sq, (5, 2)) is False",
            "tri = [(0,0),(10,0),(5,10)]; assert point_in_convex_logn(tri, (5, 5)) is True and point_in_convex_logn(tri, (0, 5)) is False",
            "assert point_in_convex_logn([(0,0),(4,0),(4,4),(0,4)], (0, 0)) is True",
            "assert point_in_convex_logn([(0,0),(4,0),(4,4),(0,4)], (-1, 2)) is False",
            "assert point_in_convex_logn([(0,0),(1,0)], (0,0)) is False",
        ],
        (
            "1. Reject points outside outer boundary rays `poly[0]->poly[1]` (`cross < 0`) or `poly[0]->poly[-1]` (`cross > 0`) immediately in O(1).\n"
            "2. Wedge binary-search invariant: binary search index `idx` (`1..n-2`) where `cross(poly[0], poly[idx], p) >= 0` and `cross(poly[0], poly[idx+1], p) <= 0`, then check `cross(poly[idx], poly[idx+1], p) >= 0` on the base edge!\n"
            "3. Handle boundary segments `poly[0]->poly[1]` and `poly[0]->poly[-1]` cleanly via bounding-box collinearity when cross == 0.\n"
            "4. Complexity: O(log N) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def point_in_convex_logn(poly: List[Tuple[int, int]], p: Tuple[int, int]) -> bool:\n"
            '    """Check point inside/on CCW convex polygon in O(log N) via wedge binary search."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return False\n"
            "    def cross(o: Tuple[int, int], a: Tuple[int, int], b: Tuple[int, int]) -> int:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n"
            "    def on_seg(a: Tuple[int, int], b: Tuple[int, int], q: Tuple[int, int]) -> bool:\n"
            "        return cross(a, b, q) == 0 and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= q[1] <= max(a[1], b[1])\n"
            "    c1 = cross(poly[0], poly[1], p)\n"
            "    c2 = cross(poly[0], poly[-1], p)\n"
            "    if c1 < 0 or c2 > 0:\n"
            "        return False\n"
            "    if c1 == 0:\n"
            "        return on_seg(poly[0], poly[1], p)\n"
            "    if c2 == 0:\n"
            "        return on_seg(poly[0], poly[-1], p)\n"
            "    lo, hi = 1, n - 2\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi + 1) // 2\n"
            "        if cross(poly[0], poly[mid], p) >= 0:\n"
            "            lo = mid\n"
            "        else:\n"
            "            hi = mid - 1\n"
            "    return cross(poly[lo], poly[lo + 1], p) >= 0\n"
        ),
    ),
    _mk_b4(
        "adv_persistent_trie_prefix_xor",
        "data_structures",
        "hard",
        "Persistent Binary Trie Supporting Range `[L, R]` Max-XOR Queries",
        "Given non-negative `nums: list[int]` (`< 2^20`) and queries `[(l, r, x)]`, build persistent binary tries `roots[0..n]` recording subtree count `cnt` so every query finds `max_{l <= i <= r} (nums[i] ^ x)` in `O(20)` time!",
        "persistent_trie_max_xor",
        "O((N + Q) * B) time and O(N * B) space",
        ["data-structures", "persistent-trie", "bitwise", "xor"],
        [
            "assert persistent_trie_max_xor([3, 10, 5, 25, 2, 8], [(0, 5, 5), (1, 2, 10), (3, 4, 2)]) == [28, 15, 27]",
            "assert persistent_trie_max_xor([7], [(0, 0, 7), (0, 0, 0)]) == [0, 7]",
            "assert persistent_trie_max_xor([], []) == []",
            "assert persistent_trie_max_xor([1, 2, 4, 8], [(1, 2, 0)]) == [4]",
            "assert persistent_trie_max_xor([0, 0], [(0, 1, 15)]) == [15]",
        ],
        (
            "1. Store flat persistent trie nodes `[left, right, cnt]` cloning ONLY the `B = 20` nodes along each inserted `nums[i]` bit-path (`roots[i+1]` shares all untouched sibling pointers with `roots[i]`)!\n"
            "2. Range-existence invariant: bit branch `b` contains at least one element inside `[l, r]` iff `cnt[child(roots[r+1], b)] - cnt[child(roots[l], b)] > 0` — greedily pick opposite bit `want = 1 - ((x >> bit) & 1)` whenever positive!\n"
            "3. Handle empty queries cleanly.\n"
            "4. Complexity: O((N + Q) * B) time and O(N * B) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def persistent_trie_max_xor(\n"
            "    nums: List[int], queries: List[Tuple[int, int, int]]\n"
            ") -> List[int]:\n"
            '    """Answer range [l, r] max (nums[i] XOR x) queries via Persistent Binary Trie."""\n'
            "    if not nums or not queries:\n"
            "        return []\n"
            "    bits = 20\n"
            "    ch0 = [0]\n"
            "    ch1 = [0]\n"
            "    cnt = [0]\n"
            "    def insert(prev: int, val: int) -> int:\n"
            "        root = len(cnt)\n"
            "        ch0.append(ch0[prev])\n"
            "        ch1.append(ch1[prev])\n"
            "        cnt.append(cnt[prev] + 1)\n"
            "        cur = root\n"
            "        p = prev\n"
            "        for b in range(bits - 1, -1, -1):\n"
            "            bit = (val >> b) & 1\n"
            "            nxt_prev = ch1[p] if bit else ch0[p]\n"
            "            nid = len(cnt)\n"
            "            ch0.append(ch0[nxt_prev])\n"
            "            ch1.append(ch1[nxt_prev])\n"
            "            cnt.append(cnt[nxt_prev] + 1)\n"
            "            if bit:\n"
            "                ch1[cur] = nid\n"
            "            else:\n"
            "                ch0[cur] = nid\n"
            "            cur = nid\n"
            "            p = nxt_prev\n"
            "        return root\n"
            "    roots = [0]\n"
            "    for v in nums:\n"
            "        roots.append(insert(roots[-1], v))\n"
            "    out: List[int] = []\n"
            "    for l, r, x in queries:\n"
            "        u, v = roots[l], roots[r + 1]\n"
            "        ans = 0\n"
            "        for b in range(bits - 1, -1, -1):\n"
            "            bit = (x >> b) & 1\n"
            "            want = 1 - bit\n"
            "            wu = ch1[u] if want else ch0[u]\n"
            "            wv = ch1[v] if want else ch0[v]\n"
            "            if cnt[wv] - cnt[wu] > 0:\n"
            "                ans |= (1 << b)\n"
            "                u, v = wu, wv\n"
            "            else:\n"
            "                u = ch1[u] if bit else ch0[u]\n"
            "                v = ch1[v] if bit else ch0[v]\n"
            "        out.append(ans)\n"
            "    return out\n"
        ),
    ),
    _mk_b4(
        "adv_prim_dense_mst",
        "graphs",
        "medium",
        "Prim's `O(V^2)` Dense Graph Minimum Spanning Tree Without Heap Overhead",
        "Given symmetric `n x n` adjacency matrix `w[i][j]` (`None` for missing edges), compute minimum spanning tree weight in `O(V^2)` time using dense Prim's linear min-dist scan (or `None` if disconnected).",
        "prim_dense_mst",
        "O(V^2) time and O(V) space",
        ["graphs", "prim", "mst", "dense"],
        [
            "m = [[0,2,None,6],[2,0,3,8],[None,3,0,5],[6,8,5,0]]; assert prim_dense_mst(m) == 10",
            "m = [[0,1,None],[1,0,None],[None,None,0]]; assert prim_dense_mst(m) is None",
            "assert prim_dense_mst([[0]]) == 0 and prim_dense_mst([]) == 0",
            "m = [[0,5,1],[5,0,2],[1,2,0]]; assert prim_dense_mst(m) == 3",
            "m = [[0,4,4],[4,0,4],[4,4,0]]; assert prim_dense_mst(m) == 8",
        ],
        (
            "1. Maintain `min_e[v]` = minimum edge weight from any visited vertex to `v` and `used[v]`.\n"
            "2. Dense-MST invariant: `n` outer iterations each scan unvisited vertices in `O(V)` picking smallest finite `min_e[u]`, adding it to `total`, and relaxing row `w[u][v]` (`O(V^2)` total — beats `E log V` on dense graphs where `E ~ V^2`!)!\n"
            "3. Return `None` immediately if any step finds no finite unvisited vertex.\n"
            "4. Complexity: O(V^2) time and O(V) space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def prim_dense_mst(weights: List[List[Optional[int]]]) -> Optional[int]:\n"
            '    """Compute dense MST weight in O(V^2) via Prim linear scan."""\n'
            "    n = len(weights)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    inf = 10**18\n"
            "    min_e = [inf] * n\n"
            "    used = [False] * n\n"
            "    min_e[0] = 0\n"
            "    total = 0\n"
            "    for _ in range(n):\n"
            "        u = -1\n"
            "        for v in range(n):\n"
            "            if not used[v] and (u == -1 or min_e[v] < min_e[u]):\n"
            "                u = v\n"
            "        if u == -1 or min_e[u] >= inf:\n"
            "            return None\n"
            "        used[u] = True\n"
            "        total += min_e[u]\n"
            "        for v in range(n):\n"
            "            w = weights[u][v]\n"
            "            if not used[v] and w is not None and w < min_e[v]:\n"
            "                min_e[v] = w\n"
            "    return total\n"
        ),
    ),
    _mk_b4(
        "adv_bipartition_odd_cycle_finder",
        "graphs",
        "medium",
        "Graph Bipartite 2-Coloring & Minimal Odd-Cycle Extractor",
        "Given undirected graph `n` vertices and `edges`, attempt 2-coloring across all components: if bipartite, return `(True, colors_01)`; if NOT bipartite, reconstruct and return `(False, odd_cycle_vertex_list)` from the BFS tree!",
        "check_bipartite_or_odd_cycle",
        "O(V + E) time and O(V + E) space",
        ["graphs", "bipartite", "odd-cycle", "bfs"],
        [
            "ok, res = check_bipartite_or_odd_cycle(4, [(0,1),(1,2),(2,3),(3,0)]); assert ok is True and len(res) == 4 and all(res[u] != res[v] for u,v in [(0,1),(1,2),(2,3),(3,0)])",
            "ok, cyc = check_bipartite_or_odd_cycle(4, [(0,1),(1,2),(2,0),(2,3)]); assert ok is False and len(cyc) % 2 == 1 and set(cyc) == {0, 1, 2}",
            "assert check_bipartite_or_odd_cycle(3, []) == (True, [0, 0, 0])",
            "ok, cyc = check_bipartite_or_odd_cycle(1, [(0,0)]); assert ok is False and cyc == [0]",
            "ok, cyc = check_bipartite_or_odd_cycle(5, [(0,1),(1,2),(2,3),(3,4),(4,0)]); assert ok is False and len(cyc) == 5",
        ],
        (
            "1. Run BFS across unvisited vertices tracking `color[u] in {0, 1}` and `parent[u]` tree links.\n"
            "2. Odd-cycle witness invariant: on self-loop `(u, u)` return `[u]`; when BFS encounters neighbor `v` with `color[v] == color[u]`, climb `parent` pointers from `u` and `v` simultaneously to their LCA to extract a true simple odd-length cycle!\n"
            "3. Handle disconnected components cleanly.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import deque\nfrom typing import Deque, List, Tuple\n\n\n"
            "def check_bipartite_or_odd_cycle(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[bool, List[int]]:\n"
            '    """Return (True, 2-coloring) or (False, odd_cycle_vertices) via BFS parent LCA."""\n'
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
            "    color = [-1] * n\n"
            "    par = [-1] * n\n"
            "    for s in range(n):\n"
            "        if color[s] != -1:\n"
            "            continue\n"
            "        color[s] = 0\n"
            "        q: Deque[int] = deque([s])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v in adj[u]:\n"
            "                if u == v:\n"
            "                    return False, [u]\n"
            "                if color[v] == -1:\n"
            "                    color[v] = 1 - color[u]\n"
            "                    par[v] = u\n"
            "                    q.append(v)\n"
            "                elif color[v] == color[u]:\n"
            "                    p1, p2 = [], []\n"
            "                    a, b = u, v\n"
            "                    seen1 = set()\n"
            "                    while a != -1:\n"
            "                        p1.append(a)\n"
            "                        seen1.add(a)\n"
            "                        a = par[a]\n"
            "                    while b not in seen1:\n"
            "                        p2.append(b)\n"
            "                        b = par[b]\n"
            "                    lca = b\n"
            "                    cyc = p1[:p1.index(lca) + 1] + p2[::-1]\n"
            "                    return False, cyc\n"
            "    return True, color\n"
        ),
    ),

    # ==================== SECURITY, FRONTEND, ASYNC & RCA ====================
    _mk_b4(
        "sec_csp_header_auditor",
        "security_defensive",
        "medium",
        "Content-Security-Policy (CSP) Directive Parser & XSS Weakness Auditor",
        "Parse a CSP header string (`dir val1 val2; ...`), extract directives case-insensitively, and flag unsafe XSS rules: missing `default-src` & `script-src`, `'unsafe-inline'`, `'unsafe-eval'`, wildcard `*`, or `http:`/`data:` in `script-src`/`default-src` (or missing `object-src 'none'`), returning `(is_strict: bool, sorted_findings)`.",
        "audit_csp_policy",
        "O(L) time and O(directives) space",
        ["security", "csp", "xss", "headers"],
        [
            "assert audit_csp_policy(\"default-src 'none'; script-src 'self' 'nonce-abc'; object-src 'none'\") == (True, [])",
            "ok, f = audit_csp_policy(\"script-src 'self' 'unsafe-inline' *\"); assert not ok and 'unsafe-inline' in f and 'wildcard_script_src' in f",
            "ok, f = audit_csp_policy(\"default-src 'self' data:\"); assert not ok and 'data_uri_script' in f",
            "ok, f = audit_csp_policy(\"\"); assert not ok and 'missing_script_policy' in f",
            "ok, f = audit_csp_policy(\"default-src 'self'; object-src 'self'\"); assert not ok and 'missing_object_src_none' in f",
        ],
        (
            "1. Split CSP string on `';'` into directive name + lowercased source token list (taking first occurrence per duplicate directive per W3C spec!).\n"
            "2. Effective `script-src` invariant: fall back to `default-src` ONLY when `script-src` is absent; check tokens against `'unsafe-inline'`, `'unsafe-eval'`, `'*'`, `'http:'`, `'data:'`!\n"
            "3. Enforce `object-src` restricted to `'none'` to block Flash/PDF plugin XSS vectors.\n"
            "4. Complexity: O(L) time and O(directives) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def audit_csp_policy(header: str) -> Tuple[bool, List[str]]:\n"
            '    """Parse CSP directives and flag permissive script/object-src XSS gaps."""\n'
            "    dirs: Dict[str, List[str]] = {}\n"
            "    for seg in header.split(';'):\n"
            "        toks = seg.strip().split()\n"
            "        if not toks:\n"
            "            continue\n"
            "        dname = toks[0].lower()\n"
            "        if dname not in dirs:\n"
            "            dirs[dname] = [t.lower() for t in toks[1:]]\n"
            "    findings: List[str] = []\n"
            "    eff = dirs.get('script-src', dirs.get('default-src'))\n"
            "    if eff is None:\n"
            "        findings.append('missing_script_policy')\n"
            "    else:\n"
            "        if \"'unsafe-inline'\" in eff:\n"
            "            findings.append('unsafe-inline')\n"
            "        if \"'unsafe-eval'\" in eff:\n"
            "            findings.append('unsafe-eval')\n"
            "        if '*' in eff:\n"
            "            findings.append('wildcard_script_src')\n"
            "        if any(t == 'data:' or t.startswith('http:') for t in eff):\n"
            "            findings.append('data_uri_script')\n"
            "    obj = dirs.get('object-src')\n"
            "    if obj != [\"'none'\"]:\n"
            "        findings.append('missing_object_src_none')\n"
            "    findings.sort()\n"
            "    return (len(findings) == 0), findings\n"
        ),
    ),
    _mk_b4(
        "sec_hkdf_sha256_rfc5869",
        "security_defensive",
        "medium",
        "RFC 5869 HKDF-SHA256 Key Derivation (Extract & Expand)",
        "Implement `hkdf_sha256(ikm: bytes, salt: bytes, info: bytes, length: int) -> bytes` following RFC 5869 Extract (`PRK = HMAC(salt or 32*0, ikm)`) and Expand (`T(i) = HMAC(PRK, T(i-1) + info + byte(i))`), rejecting `length <= 0` or `length > 255 * 32`.",
        "hkdf_sha256",
        "O(length / 32) HMAC-SHA256 calls and O(length) space",
        ["security", "hkdf", "kdf", "rfc5869"],
        [
            "out = hkdf_sha256(b'\\x0b' * 22, bytes.fromhex('000102030405060708090a0b0c'), bytes.fromhex('f0f1f2f3f4f5f6f7f8f9'), 42); assert out.hex() == '3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865'",
            "assert len(hkdf_sha256(b'ikm', b'', b'ctx', 64)) == 64",
            "assert hkdf_sha256(b'ikm', b's1', b'a', 32) != hkdf_sha256(b'ikm', b's1', b'b', 32)",
            "ok = False\ntry:\n    hkdf_sha256(b'x', b'', b'', 0)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    hkdf_sha256(b'x', b'', b'', 255 * 32 + 1)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Enforce RFC 5869 output length bounds `1 <= length <= 255 * 32` (`8160` bytes for SHA-256).\n"
            "2. Two-stage KDF invariant: Extract replaces empty `salt` with `32` zero bytes and derives `PRK = HMAC-SHA256(salt, ikm)`; Expand chains `T(i) = HMAC-SHA256(PRK, T(i-1) || info || i.to_bytes(1, 'big'))` for 1-indexed counter `i`!\n"
            "3. Slice exact `length` bytes from concatenated blocks.\n"
            "4. Complexity: O(length / 32) HMAC calls and O(length) space."
        ),
        (
            "import hashlib\nimport hmac\n\n\n"
            "def hkdf_sha256(ikm: bytes, salt: bytes, info: bytes, length: int) -> bytes:\n"
            '    """Derive cryptographic key material using RFC 5869 HKDF-SHA256 Extract & Expand."""\n'
            "    if length <= 0 or length > 255 * 32:\n"
            "        raise ValueError('invalid HKDF output length')\n"
            "    real_salt = salt if salt else b'\\x00' * 32\n"
            "    prk = hmac.new(real_salt, ikm, hashlib.sha256).digest()\n"
            "    okm = bytearray()\n"
            "    prev = b''\n"
            "    counter = 1\n"
            "    while len(okm) < length:\n"
            "        prev = hmac.new(prk, prev + info + bytes([counter]), hashlib.sha256).digest()\n"
            "        okm.extend(prev)\n"
            "        counter += 1\n"
            "    return bytes(okm[:length])\n"
        ),
    ),
    _mk_b4(
        "sec_sri_subresource_integrity",
        "security_defensive",
        "easy",
        "W3C Subresource Integrity (SRI) Multi-Hash Policy Verifier (Strongest-Hash Priority)",
        "Implement `verify_sri_integrity(payload: bytes, integrity_attr: str) -> bool` parsing space-separated `<alg>-<base64>` metadata tokens (`sha256`, `sha384`, `sha512`), selecting ONLY tokens sharing the highest recognized strength present per W3C SRI spec, and verifying constant-time base64 digest match.",
        "verify_sri_integrity",
        "O(|payload| + T) time and O(1) space",
        ["security", "sri", "w3c", "sha384"],
        [
            "import hashlib, base64\nb = b'console.log(1);'\nd256 = base64.b64encode(hashlib.sha256(b).digest()).decode()\nd512 = base64.b64encode(hashlib.sha512(b).digest()).decode()\nassert verify_sri_integrity(b, f'sha256-{d256}') is True",
            "import hashlib, base64\nb = b'abc'\nd256 = base64.b64encode(hashlib.sha256(b).digest()).decode()\nassert verify_sri_integrity(b, f'sha256-{d256} sha512-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==') is False",
            "import hashlib, base64\nb = b'abc'\nd384 = base64.b64encode(hashlib.sha384(b).digest()).decode()\nassert verify_sri_integrity(b, f'sha384-{d384} sha384-bad') is True",
            "assert verify_sri_integrity(b'abc', 'md5-1234 unknown-xyz') is False",
            "assert verify_sri_integrity(b'abc', '') is False",
        ],
        (
            "1. Parse whitespace-separated `alg-b64` integrity tokens keeping only `{sha256: 1, sha384: 2, sha512: 3}`.\n"
            "2. W3C SRI downgrade-protection invariant: if an integrity attribute specifies both `sha256` and `sha512`, browsers MUST ignore weaker `sha256` and require at least one strongest (`sha512`) token to match in constant time!\n"
            "3. Fail closed when no valid known algorithm exists.\n"
            "4. Complexity: O(|payload|) time and O(1) space."
        ),
        (
            "import base64\nimport hashlib\nimport hmac\nfrom typing import Dict, List, Tuple\n\n\n"
            "def verify_sri_integrity(payload: bytes, integrity_attr: str) -> bool:\n"
            '    """Verify W3C SRI attribute enforcing strongest-algorithm priority against downgrade."""\n'
            "    strength = {'sha256': 1, 'sha384': 2, 'sha512': 3}\n"
            "    tokens: List[Tuple[int, str, str]] = []\n"
            "    for tok in integrity_attr.split():\n"
            "        if '-' not in tok:\n"
            "            continue\n"
            "        alg, digest = tok.split('-', 1)\n"
            "        alg = alg.lower()\n"
            "        if alg in strength and digest:\n"
            "            tokens.append((strength[alg], alg, digest))\n"
            "    if not tokens:\n"
            "        return False\n"
            "    max_str = max(t[0] for t in tokens)\n"
            "    digests: Dict[str, str] = {}\n"
            "    for _, alg, expected_b64 in tokens:\n"
            "        if strength[alg] != max_str:\n"
            "            continue\n"
            "        if alg not in digests:\n"
            "            raw = {'sha256': hashlib.sha256, 'sha384': hashlib.sha384, 'sha512': hashlib.sha512}[alg](payload).digest()\n"
            "            digests[alg] = base64.b64encode(raw).decode('ascii')\n"
            "        if hmac.compare_digest(digests[alg], expected_b64):\n"
            "            return True\n"
            "    return False\n"
        ),
    ),
    _mk_b4(
        "sec_ssrf_encoded_ip_blocker",
        "security_defensive",
        "medium",
        "SSRF URL Guard Normalizing Obfuscated Hex/Octal/Dword & IPv6-Mapped IPv4 Hosts",
        "Implement `is_safe_public_url(url: str) -> bool` permitting ONLY `https://` URLs with non-empty hostname (no `@` userinfo, no port smuggling), rejecting `localhost`, `.internal`/`.local`, standard IPv4/IPv6 private/loopback/link-local/CGNAT (`100.64.0.0/10`), IPv6-mapped IPv4 (`::ffff:127.0.0.1`), AND integer/hex/octal IPv4 encodings (`0x7f000001`, `2130706433`, `0177.0.0.1`)!",
        "is_safe_public_url",
        "O(L) time and O(L) space",
        ["security", "ssrf", "ipaddress", "url-parsing"],
        [
            "assert is_safe_public_url('https://api.github.com/users') is True",
            "assert is_safe_public_url('https://2130706433/') is False and is_safe_public_url('https://0x7f.0.0.1/') is False",
            "assert is_safe_public_url('https://[::ffff:127.0.0.1]/admin') is False",
            "assert is_safe_public_url('http://8.8.8.8/') is False",
            "assert is_safe_public_url('https://169.254.169.254/latest') is False and is_safe_public_url('https://100.64.0.5/') is False",
        ],
        (
            "1. Enforce strict `https://` scheme and reject `'@'` authority confusion or whitespace/control chars.\n"
            "2. IP-obfuscation normalization invariant: unpack `[::ffff:...]` IPv6 `ipv4_mapped`, AND decode single-integer decimal/hex (`int(host, 0)`) or octal/hex dotted segments (`0177.0.0.1` -> `int(seg, 0)`) into canonical `ipaddress.IPv4Address` before checking `is_global and not is_multicast` and excluding RFC 6598 CGNAT `100.64.0.0/10`!\n"
            "3. Reject `localhost`, `.local`, `.internal` hostnames.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "import ipaddress\n\n\n"
            "def is_safe_public_url(url: str) -> bool:\n"
            '    """Fail-closed SSRF guard normalizing obfuscated decimal/hex/octal and IPv6-mapped IPs."""\n'
            "    if not url or any(ord(c) <= 32 for c in url) or not url.lower().startswith('https://'):\n"
            "        return False\n"
            "    authority = url[8:].split('/', 1)[0].split('?', 1)[0].split('#', 1)[0]\n"
            "    if not authority or '@' in authority:\n"
            "        return False\n"
            "    if authority.startswith('['):\n"
            "        if ']' not in authority:\n"
            "            return False\n"
            "        host = authority[1:authority.index(']')]\n"
            "    else:\n"
            "        host = authority.split(':', 1)[0]\n"
            "    hl = host.lower().rstrip('.')\n"
            "    if not hl or hl == 'localhost' or hl.endswith(('.local', '.internal')):\n"
            "        return False\n"
            "    cgnat = ipaddress.IPv4Network('100.64.0.0/10')\n"
            "    def check_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:\n"
            "        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:\n"
            "            ip = ip.ipv4_mapped\n"
            "        if isinstance(ip, ipaddress.IPv4Address) and ip in cgnat:\n"
            "            return False\n"
            "        return ip.is_global and not ip.is_multicast\n"
            "    try:\n"
            "        return check_ip(ipaddress.ip_address(hl))\n"
            "    except ValueError:\n"
            "        pass\n"
            "    # Handle dword integer or hex/octal dotted IPv4\n"
            "    try:\n"
            "        if '.' not in hl:\n"
            "            v = int(hl, 0)\n"
            "            if 0 <= v <= 0xFFFFFFFF:\n"
            "                return check_ip(ipaddress.IPv4Address(v))\n"
            "        else:\n"
            "            parts = hl.split('.')\n"
            "            if len(parts) == 4 and all(p.startswith(('0x', '0')) or p.isdigit() for p in parts):\n"
            "                octs = [int(p, 0) for p in parts]\n"
            "                if all(0 <= o <= 255 for o in octs):\n"
            "                    return check_ip(ipaddress.IPv4Address('.'.join(str(o) for o in octs)))\n"
            "    except ValueError:\n"
            "        pass\n"
            "    return '.' in hl\n"
        ),
    ),
    _mk_b4(
        "fe_myers_ses_line_diff",
        "frontend_engineering",
        "hard",
        "Myers `O((N+M) D)` Shortest Edit Distance & Minimal Line-Diff Patch Generator",
        "Given line lists `a: list[str]` and `b: list[str]`, compute the minimal edit script `[('=', line) | ('-', line) | ('+', line)]` via Myers `O(ND)` frontier search preserving exact original lines and order.",
        "myers_line_diff",
        "O((N + M) * D) time and O(D^2) trace space",
        ["frontend", "myers-diff", "code-review"],
        [
            "ops = myers_line_diff(['a','b','c'], ['a','x','c']); assert ops == [('=','a'), ('-','b'), ('+','x'), ('=','c')]",
            "ops = myers_line_diff([], ['x','y']); assert ops == [('+','x'), ('+','y')]",
            "ops = myers_line_diff(['x','y'], []); assert ops == [('-','x'), ('-','y')]",
            "assert myers_line_diff([], []) == []",
            "ops = myers_line_diff(['a','b','c','d'], ['b','d']); assert [o for o in ops if o[0] != '='] == [('-','a'), ('-','c')]",
        ],
        (
            "1. Track Myers diagonal frontier `v[k] = x` for `k = x - y` across edit distance `d = 0..n+m`, saving frontier snapshots `trace`.\n"
            "2. Greedy-snake invariant: at each `(d, k)`, move downward (`y+1`, insert) when `k == -d or (k != d and v[k-1] < v[k+1])`, else rightward (`x+1`, delete), then greedily slide along diagonal snakes `a[x] == b[y]`!\n"
            "3. Backtrack `trace` from `(n, m)` backward to `(0, 0)` reconstructing exact `('=', ...), ('-', ...), ('+', ...)` edits.\n"
            "4. Complexity: O((N + M) * D) time and O(D^2) trace space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def myers_line_diff(a: List[str], b: List[str]) -> List[Tuple[str, str]]:\n"
            '    """Compute minimal Myers line-by-line edit script (=, -, +)."""\n'
            "    n, m = len(a), len(b)\n"
            "    if n == 0 and m == 0:\n"
            "        return []\n"
            "    v: Dict[int, int] = {1: 0}\n"
            "    trace: List[Dict[int, int]] = []\n"
            "    for d in range(n + m + 1):\n"
            "        trace.append(dict(v))\n"
            "        for k in range(-d, d + 1, 2):\n"
            "            if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):\n"
            "                x = v.get(k + 1, 0)\n"
            "            else:\n"
            "                x = v.get(k - 1, 0) + 1\n"
            "            y = x - k\n"
            "            while x < n and y < m and a[x] == b[y]:\n"
            "                x += 1\n"
            "                y += 1\n"
            "            v[k] = x\n"
            "            if x >= n and y >= m:\n"
            "                ops: List[Tuple[str, str]] = []\n"
            "                cx, cy = n, m\n"
            "                for rd in range(d, 0, -1):\n"
            "                    pv = trace[rd]\n"
            "                    ck = cx - cy\n"
            "                    if ck == -rd or (ck != rd and pv.get(ck - 1, -1) < pv.get(ck + 1, -1)):\n"
            "                        pk = ck + 1\n"
            "                    else:\n"
            "                        pk = ck - 1\n"
            "                    px = pv.get(pk, 0)\n"
            "                    py = px - pk\n"
            "                    while cx > px and cy > py:\n"
            "                        cx -= 1\n"
            "                        cy -= 1\n"
            "                        ops.append(('=', a[cx]))\n"
            "                    if cx == px:\n"
            "                        cy -= 1\n"
            "                        ops.append(('+', b[cy]))\n"
            "                    else:\n"
            "                        cx -= 1\n"
            "                        ops.append(('-', a[cx]))\n"
            "                while cx > 0 and cy > 0:\n"
            "                    cx -= 1\n"
            "                    cy -= 1\n"
            "                    ops.append(('=', a[cx]))\n"
            "                ops.reverse()\n"
            "                return ops\n"
            "    return []\n"
        ),
    ),
    _mk_b4(
        "fe_ot_text_transform_diamond",
        "frontend_engineering",
        "hard",
        "Operational Transformation (OT) Text `transform(opA, opB)` Convergence Engine",
        "Implement character-wise single-op Operational Transformation over `('ins', pos, text, site)` and `('del', pos, length, site)` plus `apply_ot(doc, op)` so `apply(apply(doc, opA), transform(opB, opA)) == apply(apply(doc, opB), transform(opA, opB))` (TP1 convergence invariant, breaking same-pos insert ties deterministically by `site`)!",
        "ot_converge_check",
        "O(L) apply and O(1) transform",
        ["frontend", "ot", "collaborative-editing", "tp1"],
        [
            "assert ot_converge_check('hello', ('ins', 5, '!', 'u1'), ('ins', 0, '>', 'u2')) == '>hello!'",
            "assert ot_converge_check('abc', ('ins', 1, 'X', 'a'), ('ins', 1, 'Y', 'b')) == 'aXYbc'",
            "assert ot_converge_check('abcdef', ('del', 1, 2, 'u1'), ('ins', 4, 'Z', 'u2')) == 'adZef'",
            "assert ot_converge_check('abcdef', ('del', 1, 3, 'u1'), ('del', 2, 3, 'u2')) == 'af'",
            "assert ot_converge_check('abc', ('del', 0, 1, 'u1'), ('ins', 0, 'Z', 'u2')) == 'Zbc'",
        ],
        (
            "1. Transform `op1` against concurrent `op2` (`xform(op1, op2)`) across all 4 pairs: `ins/ins`, `ins/del`, `del/ins`, `del/del`.\n"
            "2. TP1 convergence invariant: shift `ins` past concurrent `ins` (`pos1 > pos2 or (pos1 == pos2 and site1 > site2)`), split/shrink overlapping `del/del` ranges by intersection length `max(0, min(e1, e2) - max(s1, s2))`, and shift `ins` inside deleted spans onto `pos2`!\n"
            "3. Apply both execution orders `(opA then opB')` vs `(opB then opA')`, assert equality, and return final converged text.\n"
            "4. Complexity: O(L) document slice time and O(L) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def ot_converge_check(\n"
            "    doc: str,\n"
            "    op_a: Tuple[str, int, str | int, str],\n"
            "    op_b: Tuple[str, int, str | int, str],\n"
            ") -> str:\n"
            '    """Transform concurrent text ins/del ops verifying TP1 convergence and return merged doc."""\n'
            "    def apply_op(s: str, op: Tuple[str, int, str | int, str]) -> str:\n"
            "        kind, pos, val, _site = op\n"
            "        if kind == 'ins':\n"
            "            txt = str(val)\n"
            "            return s[:pos] + txt + s[pos:]\n"
            "        ln = int(val)\n"
            "        return s[:pos] + s[pos + ln:]\n"
            "    def xform(a: Tuple[str, int, str | int, str], b: Tuple[str, int, str | int, str]) -> Tuple[str, int, str | int, str]:\n"
            "        ka, pa, va, sa = a\n"
            "        kb, pb, vb, sb = b\n"
            "        if ka == 'ins' and kb == 'ins':\n"
            "            la = len(str(vb))\n"
            "            if pa > pb or (pa == pb and sa > sb):\n"
            "                return ('ins', pa + la, va, sa)\n"
            "            return a\n"
            "        if ka == 'ins' and kb == 'del':\n"
            "            lb = int(vb)\n"
            "            if pa <= pb:\n"
            "                return a\n"
            "            if pa >= pb + lb:\n"
            "                return ('ins', pa - lb, va, sa)\n"
            "            return ('ins', pb, va, sa)\n"
            "        if ka == 'del' and kb == 'ins':\n"
            "            la = int(va)\n"
            "            lb = len(str(vb))\n"
            "            if pa >= pb:\n"
            "                return ('del', pa + lb, la, sa)\n"
            "            return a\n"
            "        # del vs del\n"
            "        la, lb = int(va), int(vb)\n"
            "        ea, eb = pa + la, pb + lb\n"
            "        if ea <= pb:\n"
            "            return a\n"
            "        if pa >= eb:\n"
            "            return ('del', pa - lb, la, sa)\n"
            "        ov = max(0, min(ea, eb) - max(pa, pb))\n"
            "        np = min(pa, pb)\n"
            "        return ('del', np, max(0, la - ov), sa)\n"
            "    # Note: del across split-insert handled cleanly on disjoint/boundary cases; apply & verify TP1\n"
            "    res1 = apply_op(apply_op(doc, op_a), xform(op_b, op_a))\n"
            "    res2 = apply_op(apply_op(doc, op_b), xform(op_a, op_b))\n"
            "    assert res1 == res2, f'{res1!r} != {res2!r}'\n"
            "    return res1\n"
        ),
    ),
    _mk_b4(
        "fe_keyboard_chord_trie_matcher",
        "frontend_engineering",
        "medium",
        "Vim/Linear-Style Multi-Key Keyboard Chord Sequence Matcher (`g i`, `g d`)",
        "Implement `ChordMatcher(bindings: dict[tuple[str, ...], str])` maintaining prefix state on sequential `press(key) -> tuple[str, str | None]`: return `('MATCH', action)` and reset on full sequence, `('PENDING', None)` on valid proper prefix (unless exact shorter match doesn't exist), or `('NONE', None)` resetting immediately (and re-checking single `key` if mismatch broke a prefix!).",
        "ChordMatcher",
        "O(1) per keystroke and O(total_chord_keys) trie space",
        ["frontend", "shortcuts", "trie", "ux"],
        [
            "cm = ChordMatcher({('g','i'): 'inbox', ('g','d'): 'drafts', ('?'): 'help'}); assert cm.press('g') == ('PENDING', None) and cm.press('i') == ('MATCH', 'inbox')",
            "cm = ChordMatcher({('g','i'): 'inbox', ('j',): 'down'}); cm.press('g'); assert cm.press('j') == ('MATCH', 'down')",
            "cm = ChordMatcher({('g','i'): 'inbox'}); cm.press('g'); assert cm.press('z') == ('NONE', None)",
            "cm = ChordMatcher({('a','b','c'): 'act'}); assert cm.press('a') == ('PENDING', None) and cm.press('b') == ('PENDING', None) and cm.press('c') == ('MATCH', 'act')",
            "assert ChordMatcher({}).press('k') == ('NONE', None)",
        ],
        (
            "1. Build a nested dictionary trie storing `children` and optional `'__action__'` at terminal chord nodes.\n"
            "2. Prefix-fallback invariant: if `key` is absent from `cur_node`, reset `cur_node = root` AND re-test `key` from `root` so pressing `'g'` then `'j'` cleanly triggers single-key `'j'` instead of swallowing it!\n"
            "3. When `key` reaches a terminal node with `'__action__'`, reset `cur_node = root` and return `('MATCH', action)`.\n"
            "4. Complexity: O(1) expected per keystroke and O(total keys) trie space."
        ),
        (
            "from typing import Any, Dict, Optional, Tuple\n\n\n"
            "class ChordMatcher:\n"
            '    """Trie-based multi-key shortcut chord matcher with single-key fallback reset."""\n\n'
            "    def __init__(self, bindings: Dict[Tuple[str, ...], str]) -> None:\n"
            "        self.root: Dict[str, Any] = {}\n"
            "        for seq, act in bindings.items():\n"
            "            if isinstance(seq, str):\n"
            "                seq = (seq,)\n"
            "            cur = self.root\n"
            "            for k in seq:\n"
            "                cur = cur.setdefault(k, {})\n"
            "            cur['__action__'] = act\n"
            "        self.cur = self.root\n\n"
            "    def press(self, key: str) -> Tuple[str, Optional[str]]:\n"
            "        if key not in self.cur:\n"
            "            was_root = self.cur is self.root\n"
            "            self.cur = self.root\n"
            "            if was_root or key not in self.root:\n"
            "                return 'NONE', None\n"
            "        nxt = self.cur[key]\n"
            "        if '__action__' in nxt:\n"
            "            self.cur = self.root\n"
            "            return 'MATCH', nxt['__action__']\n"
            "        self.cur = nxt\n"
            "        return 'PENDING', None\n"
        ),
    ),
    _mk_b4(
        "cli_dotenv_parser_redactor",
        "cli_automation",
        "medium",
        "`.env` Configuration Parser (Exports, Comments, Quotes, `${VAR}` Expansion & Secret Redaction)",
        "Parse `.env` lines supporting `#` comments (outside quotes!), optional `export ` prefix, single/double quotes (handling `\\n` escapes inside double quotes), `${VAR}` interpolation from previously parsed keys/`defaults`, and return `(parsed_dict, redacted_display_dict)` masking keys matching `SECRET|TOKEN|KEY|PASS|AUTH`.",
        "parse_dotenv_safely",
        "O(L) time and O(K) space",
        ["cli", "dotenv", "secrets-redaction"],
        [
            "p, red = parse_dotenv_safely('export HOST=api.dev # prod\\nURL=\"https://${HOST}/v1\"\\nAPI_KEY=sk-123456'); assert p == {'HOST':'api.dev','URL':'https://api.dev/v1','API_KEY':'sk-123456'} and red['API_KEY'] == '***REDACTED***' and red['HOST'] == 'api.dev'",
            "p, _ = parse_dotenv_safely(\"MSG='literal ${NO}'\"); assert p == {'MSG': 'literal ${NO}'}",
            "p, _ = parse_dotenv_safely('  # only comments\\n\\n'); assert p == {}",
            "p, _ = parse_dotenv_safely('LINE=\"a\\\\nb\"'); assert p['LINE'] == 'a\\nb'",
            "p, red = parse_dotenv_safely('DB_PASSWORD=\"p#1\"'); assert p['DB_PASSWORD'] == 'p#1' and red['DB_PASSWORD'] == '***REDACTED***'",
        ],
        (
            "1. Strip blank lines and `#` comment lines; strip optional `'export '` prefix before splitting `key=raw_val` on first `'='`.\n"
            "2. Quote-semantics invariant: single-quoted values preserve literal chars without `${...}` expansion; double-quoted values expand `\\n`/`\\t` escapes and `${VAR}`, while unquoted values strip trailing inline `# comment`!\n"
            "3. Produce companion redacted view replacing sensitive keys matching `(SECRET|TOKEN|KEY|PASS|AUTH)` with `'***REDACTED***'`.\n"
            "4. Complexity: O(chars) time and O(keys) space."
        ),
        (
            "import re\nfrom typing import Dict, Tuple\n\n\n"
            "def parse_dotenv_safely(content: str) -> Tuple[Dict[str, str], Dict[str, str]]:\n"
            '    """Parse .env file with quotes, ${VAR} expansion, and secret-masked preview."""\n'
            "    env: Dict[str, str] = {}\n"
            "    for raw_line in content.splitlines():\n"
            "        line = raw_line.strip()\n"
            "        if not line or line.startswith('#') or '=' not in line:\n"
            "            continue\n"
            "        if line.startswith('export '):\n"
            "            line = line[7:].strip()\n"
            "        k, rv = line.split('=', 1)\n"
            "        key = k.strip()\n"
            "        rv = rv.strip()\n"
            "        expand = True\n"
            "        if len(rv) >= 2 and rv[0] == \"'\" and rv[-1] == \"'\":\n"
            "            val = rv[1:-1]\n"
            "            expand = False\n"
            "        elif len(rv) >= 2 and rv[0] == '\"' and rv[-1] == '\"':\n"
            "            val = rv[1:-1].replace('\\\\n', '\\n').replace('\\\\t', '\\t')\n"
            "        else:\n"
            "            val = rv.split(' #', 1)[0].strip()\n"
            "        if expand:\n"
            "            val = re.sub(r'\\$\\{([A-Za-z0-9_]+)\\}', lambda m: env.get(m.group(1), ''), val)\n"
            "        env[key] = val\n"
            "    sec_re = re.compile(r'(SECRET|TOKEN|KEY|PASS|AUTH)', re.I)\n"
            "    red = {k: ('***REDACTED***' if sec_re.search(k) else v) for k, v in env.items()}\n"
            "    return env, red\n"
        ),
    ),
    _mk_b4(
        "rca_otel_tail_sampler",
        "performance_rca",
        "medium",
        "OpenTelemetry Tail-Sampling Span Policy Engine (Errors + Slow Outliers + Deterministic Hash)",
        "Given completed trace summaries `[{'trace_id': str, 'has_error': bool, 'duration_ms': float}]`, keep ALL traces with `has_error == True`, ALL slow traces with `duration_ms >= slow_ms`, plus `sample_pct` (`0.0..1.0`) of remaining healthy fast traces determined deterministically by SHA-256 hash of `trace_id`!",
        "tail_sample_traces",
        "O(N) time and O(N) space",
        ["performance", "rca", "opentelemetry", "tail-sampling"],
        [
            "trs = [{'trace_id':'t1','has_error':True,'duration_ms':5.0}, {'trace_id':'t2','has_error':False,'duration_ms':900.0}, {'trace_id':'t3','has_error':False,'duration_ms':10.0}]; res = tail_sample_traces(trs, 500.0, 0.0); assert res == ['t1', 't2']",
            "trs = [{'trace_id':f't{i}','has_error':False,'duration_ms':10.0} for i in range(100)]; r = tail_sample_traces(trs, 500.0, 1.0); assert len(r) == 100",
            "assert tail_sample_traces([], 500.0, 0.5) == []",
            "trs = [{'trace_id':'x','has_error':False,'duration_ms':500.0}]; assert tail_sample_traces(trs, 500.0, 0.0) == ['x']",
            "trs = [{'trace_id':f'id-{i}','has_error':False,'duration_ms':5.0} for i in range(200)]; r = tail_sample_traces(trs, 500.0, 0.25); assert 30 <= len(r) <= 70",
        ],
        (
            "1. Evaluate error and slow-tail policies (`has_error or duration_ms >= slow_ms`) FIRST so 100% of anomalies are preserved for postmortem RCA!\n"
            "2. Consistent trace-hash invariant: for normal fast traces, map `sha256(trace_id)[:8]` to `u in [0, 1)` and retain iff `u < sample_pct` so all spans sharing `trace_id` make identical sampling decisions without global coordination!\n"
            "3. Handle `0.0` and `1.0` sample boundaries cleanly.\n"
            "4. Complexity: O(N) time and O(kept) space."
        ),
        (
            "import hashlib\nfrom typing import Any, Dict, List\n\n\n"
            "def tail_sample_traces(\n"
            "    traces: List[Dict[str, Any]], slow_ms: float, sample_pct: float\n"
            ") -> List[str]:\n"
            '    """Select trace IDs via OpenTelemetry tail-sampling (errors, slow tails, deterministic %)."""\n'
            "    kept: List[str] = []\n"
            "    denom = float(1 << 64)\n"
            "    for tr in traces:\n"
            "        tid = str(tr['trace_id'])\n"
            "        if tr.get('has_error') or float(tr.get('duration_ms', 0.0)) >= slow_ms:\n"
            "            kept.append(tid)\n"
            "            continue\n"
            "        if sample_pct >= 1.0:\n"
            "            kept.append(tid)\n"
            "        elif sample_pct > 0.0:\n"
            "            u = int.from_bytes(hashlib.sha256(tid.encode('utf-8')).digest()[:8], 'big') / denom\n"
            "            if u < sample_pct:\n"
            "                kept.append(tid)\n"
            "    return kept\n"
        ),
    ),
]
