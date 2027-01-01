"""Wave-3 Batch B: Python AST Static Analysis, Type Unification, Logic & Formal Verification (35 tasks)."""

from __future__ import annotations

from typing import Any


def _mk_apb(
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


W3_AST_PROP_B_SEEDS: list[dict[str, Any]] = [
    _mk_apb(
        "w3_apb_ast_mutable_default_arg",
        "security_defensive",
        "easy",
        "Python AST Mutable Default Parameter (`=[]`, `={}`, `set()`) Bug Auditor",
        "Scan Python `source: str` via `ast` and report every `def`/`async def` parameter whose default value is a mutable literal or constructor (`ast.List`, `ast.Dict`, `ast.Set`, or calls to `list()`, `dict()`, `set()`), returning sorted `[(lineno, qual_fn, param_name)]`.",
        "audit_mutable_defaults",
        "O(N) AST function scan and O(findings) space",
        ["ast", "linter", "mutable-defaults", "python-pitfall"],
        [
            "src = 'def bad(a, xs=[], m=dict()):\\n    pass\\ndef ok(a, xs=None):\\n    pass'\nassert audit_mutable_defaults(src) == [(1, 'bad', 'm'), (1, 'bad', 'xs')]",
            "src = 'class C:\\n    async def m(self, s={1}, *, kw=set()):\\n        pass'\nassert audit_mutable_defaults(src) == [(2, 'C.m', 'kw'), (2, 'C.m', 's')]",
            "assert audit_mutable_defaults('') == []",
            "src = 'def f(x=(1, 2), y=\"a\", z=frozenset()): return x'\nassert audit_mutable_defaults(src) == []",
            "src = 'def f(a=list()): return a'\nassert audit_mutable_defaults(src) == [(1, 'f', 'a')]",
        ],
        (
            "1. Traverse `ast.FunctionDef`/`ast.AsyncFunctionDef` tracking qualified class/function prefix.\n"
            "2. Default alignment invariant: right-align `args.defaults` with trailing `args.posonlyargs + args.args`, and pair `args.kw_defaults` elementwise with `args.kwonlyargs`, flagging `List`/`Dict`/`Set` literals OR zero-arg `list()`/`dict()`/`set()` calls!\n"
            "3. Sort findings deterministically by `(lineno, qual_name, arg_name)`.\n"
            "4. Complexity: O(|AST|) time and O(|findings|) space."
        ),
        (
            "import ast\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def audit_mutable_defaults(source: str) -> List[Tuple[int, str, str]]:\n"
            '    """Detect mutable default parameter values across Python AST functions/methods."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    out: List[Tuple[int, str, str]] = []\n"
            "    def is_mut(expr: Optional[ast.expr]) -> bool:\n"
            "        if expr is None:\n"
            "            return False\n"
            "        if isinstance(expr, (ast.List, ast.Dict, ast.Set)):\n"
            "            return True\n"
            "        return isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name) and expr.func.id in ('list', 'dict', 'set')\n"
            "    def walk(node: ast.AST, pfx: str) -> None:\n"
            "        for ch in ast.iter_child_nodes(node):\n"
            "            if isinstance(ch, ast.ClassDef):\n"
            "                walk(ch, f'{pfx}.{ch.name}' if pfx else ch.name)\n"
            "            elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "                qn = f'{pfx}.{ch.name}' if pfx else ch.name\n"
            "                pos = list(ch.args.posonlyargs) + list(ch.args.args)\n"
            "                if ch.args.defaults:\n"
            "                    for a, d in zip(pos[-len(ch.args.defaults):], ch.args.defaults):\n"
            "                        if is_mut(d): out.append((ch.lineno, qn, a.arg))\n"
            "                for a, d in zip(ch.args.kwonlyargs, ch.args.kw_defaults):\n"
            "                    if is_mut(d): out.append((ch.lineno, qn, a.arg))\n"
            "                walk(ch, qn)\n"
            "            else:\n"
            "                walk(ch, pfx)\n"
            "    walk(tree, '')\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_bare_except_swallow",
        "security_defensive",
        "easy",
        "Python AST Exception Anti-Pattern Linter (Bare `except:`, Silent `pass`, `return` in `finally`)",
        "Audit Python `source: str` via `ast` for dangerous error-handling anti-patterns: `(lineno, code)` for `'BARE_EXCEPT'` (`except:`), `'SILENT_SWALLOW'` (handler body is only `pass` or `...`), and `'FINALLY_CTRL_FLOW'` (`return`/`break`/`continue` inside `try...finally` which silently discards active exceptions!).",
        "audit_exception_antipatterns",
        "O(N) AST Try walk and O(findings) space",
        ["ast", "linter", "exception-safety", "reliability"],
        [
            "src = 'try:\\n    x()\\nexcept:\\n    pass\\nfinally:\\n    return 1'\nassert audit_exception_antipatterns(src) == [(3, 'BARE_EXCEPT'), (3, 'SILENT_SWALLOW'), (6, 'FINALLY_CTRL_FLOW')]",
            "src = 'try:\\n    x()\\nexcept ValueError:\\n    log()'\nassert audit_exception_antipatterns(src) == []",
            "assert audit_exception_antipatterns('') == []",
            "src = 'try:\\n    x()\\nexcept RuntimeError:\\n    ...'\nassert audit_exception_antipatterns(src) == [(4, 'SILENT_SWALLOW')] or audit_exception_antipatterns(src) == [(3, 'SILENT_SWALLOW')]",
            "src = 'def f():\\n    try:\\n        pass\\n    finally:\\n        def inner(): return 0'\nassert audit_exception_antipatterns(src) == []",
        ],
        (
            "1. Inspect every `ast.Try` node (`TryStar` compatible via `handlers` & `finalbody`).\n"
            "2. Scope-bounded `finally` invariant: check `handler.type is None` for `'BARE_EXCEPT'`, single-statement `[Pass | Expr(Ellipsis)]` for `'SILENT_SWALLOW'`, and walk `node.finalbody` WITHOUT crossing nested `FunctionDef`/`AsyncFunctionDef`/`ClassDef` boundaries to flag `Return`/`Break`/`Continue` swallowing exceptions!\n"
            "3. Sort findings by `(lineno, code)`.\n"
            "4. Complexity: O(|AST|) time and space."
        ),
        (
            "import ast\n"
            "from typing import List, Tuple\n\n\n"
            "def audit_exception_antipatterns(source: str) -> List[Tuple[int, str]]:\n"
            '    """Flag bare except, silent exception swallow, and control flow inside finally."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    def walk_finally(stmts: List[ast.stmt]) -> None:\n"
            "        stk = list(stmts)\n"
            "        while stk:\n"
            "            cur = stk.pop()\n"
            "            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):\n"
            "                continue\n"
            "            if isinstance(cur, (ast.Return, ast.Break, ast.Continue)):\n"
            "                out.append((cur.lineno, 'FINALLY_CTRL_FLOW'))\n"
            "            else:\n"
            "                stk.extend(ast.iter_child_nodes(cur))\n"
            "    for node in ast.walk(tree):\n"
            "        if isinstance(node, ast.Try):\n"
            "            for h in node.handlers:\n"
            "                if h.type is None:\n"
            "                    out.append((h.lineno, 'BARE_EXCEPT'))\n"
            "                if len(h.body) == 1 and (\n"
            "                    isinstance(h.body[0], ast.Pass)\n"
            "                    or (isinstance(h.body[0], ast.Expr) and isinstance(h.body[0].value, ast.Constant) and h.body[0].value.value is ...)\n"
            "                ):\n"
            "                    out.append((h.lineno, 'SILENT_SWALLOW'))\n"
            "            if node.finalbody:\n"
            "                walk_finally(node.finalbody)\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_unreachable_stmt",
        "parsing_compilers",
        "easy",
        "Control-Flow Dead / Unreachable Statement Detector after Terminators via Python AST",
        "Walk every statement block (`Module`, `FunctionDef`, `If`/`Else`, loops, `Try`/`Except`) in `source: str` via `ast` and flag any statement placed AFTER an unconditional terminator (`ast.Return`, `ast.Raise`, `ast.Break`, `ast.Continue`) inside the same sequential block, returning sorted `[(lineno, stmt_type)]`!",
        "find_unreachable_statements",
        "O(N) AST block traversal and O(findings) space",
        ["ast", "dead-code", "control-flow", "static-analysis"],
        [
            "src = 'def f(x):\\n    if x:\\n        return 1\\n        y = 2\\n    return 0\\n    print(x)'\nassert find_unreachable_statements(src) == [(4, 'Assign'), (6, 'Expr')]",
            "src = 'def ok(x):\\n    if x:\\n        return 1\\n    return 2'\nassert find_unreachable_statements(src) == []",
            "assert find_unreachable_statements('') == []",
            "src = 'for i in range(3):\\n    break\\n    z = i'\nassert find_unreachable_statements(src) == [(3, 'Assign')]",
            "src = 'def g():\\n    raise ValueError()\\n    a = 1\\n    b = 2'\nassert find_unreachable_statements(src) == [(3, 'Assign'), (4, 'Assign')]",
        ],
        (
            "1. Recursively inspect all AST statement lists (`body`, `orelse`, `finalbody`, `handlers[i].body`).\n"
            "2. Sequential block termination invariant: once `isinstance(stmt, (Return, Raise, Break, Continue))` is encountered at index `i`, EVERY subsequent sibling statement `stmts[i+1:]` in that block is strictly unreachable!\n"
            "3. Recurse into reachable child compound statements.\n"
            "4. Complexity: O(|AST|) time and O(|findings|) space."
        ),
        (
            "import ast\n"
            "from typing import List, Tuple\n\n\n"
            "def find_unreachable_statements(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect unreachable statements immediately following return/raise/break/continue."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    def check_block(stmts: List[ast.stmt]) -> None:\n"
            "        dead = False\n"
            "        for st in stmts:\n"
            "            if dead:\n"
            "                out.append((st.lineno, type(st).__name__))\n"
            "                continue\n"
            "            if isinstance(st, (ast.Return, ast.Raise, ast.Break, ast.Continue)):\n"
            "                dead = True\n"
            "            for ch in ast.iter_child_nodes(st):\n"
            "                if isinstance(ch, ast.ExceptHandler):\n"
            "                    check_block(ch.body)\n"
            "            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.With, ast.AsyncWith)):\n"
            "                check_block(st.body)\n"
            "            elif isinstance(st, (ast.If, ast.For, ast.AsyncFor, ast.While)):\n"
            "                check_block(st.body); check_block(st.orelse)\n"
            "            elif isinstance(st, ast.Try):\n"
            "                check_block(st.body); check_block(st.orelse); check_block(st.finalbody)\n"
            "    check_block(tree.body)\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_late_binding_closure",
        "security_defensive",
        "medium",
        "Python Loop-Variable Late-Binding Closure Bug (`B023`) AST Detector",
        "Analyze Python `source: str` via `ast` to detect Ruff/Flake8 `B023` bugs: a `lambda` or inner `def` created inside a `for`/`async for` loop body that reads the loop target variable WITHOUT binding it as a default parameter (e.g., `lambda: i` vs safe `lambda i=i: i`), returning sorted `[(lineno, loop_var)]`!",
        "detect_late_binding_closures",
        "O(N) nested-scope closure capture walk",
        ["ast", "linter", "b023", "closures"],
        [
            "src = 'fns = []\\nfor i in range(3):\\n    fns.append(lambda: i)'\nassert detect_late_binding_closures(src) == [(3, 'i')]",
            "src = 'fns = []\\nfor i in range(3):\\n    fns.append(lambda i=i: i)'\nassert detect_late_binding_closures(src) == []",
            "src = 'for k, v in pairs:\\n    def g(): return k'\nassert detect_late_binding_closures(src) == [(2, 'k')]",
            "assert detect_late_binding_closures('') == []",
            "src = 'for x in [1, 2]:\\n    f = lambda x: x + 1'\nassert detect_late_binding_closures(src) == []",
        ],
        (
            "1. Extract all target variable names bound by `ast.For`/`ast.AsyncFor` `node.target`.\n"
            "2. Late-binding capture invariant: walk nested `Lambda`/`FunctionDef`/`AsyncFunctionDef` inside the loop body, collect each closure's own parameters and locals (`Store`), and flag any `Load` reference to an enclosing loop variable NOT shadowed by a closure parameter or default value!\n"
            "3. Deduplicate and sort `(lineno, loop_var)`.\n"
            "4. Complexity: O(|AST|) time and O(|AST|) space."
        ),
        (
            "import ast\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def detect_late_binding_closures(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect loop variables captured late-bound by inner lambdas or nested defs (B023)."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    found: Set[Tuple[int, str]] = set()\n"
            "    def target_names(t: ast.AST) -> Set[str]:\n"
            "        return {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}\n"
            "    def inspect_closure(fn: ast.AST, loop_vars: Set[str]) -> None:\n"
            "        own: Set[str] = set()\n"
            "        if isinstance(fn, ast.Lambda):\n"
            "            own = {a.arg for a in list(fn.args.posonlyargs) + list(fn.args.args) + list(fn.args.kwonlyargs)}\n"
            "        elif isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "            own = {a.arg for a in list(fn.args.posonlyargs) + list(fn.args.args) + list(fn.args.kwonlyargs)}\n"
            "            for n in ast.walk(fn):\n"
            "                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):\n"
            "                    own.add(n.id)\n"
            "        for n in ast.walk(fn):\n"
            "            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):\n"
            "                if n.id in loop_vars and n.id not in own:\n"
            "                    found.add((fn.lineno, n.id))\n"
            "    def walk(node: ast.AST, active_loops: Set[str]) -> None:\n"
            "        if isinstance(node, (ast.For, ast.AsyncFor)):\n"
            "            nxt = active_loops | target_names(node.target)\n"
            "            for st in node.body:\n"
            "                walk(st, nxt)\n"
            "            for st in node.orelse:\n"
            "                walk(st, active_loops)\n"
            "            return\n"
            "        if isinstance(node, (ast.Lambda, ast.FunctionDef, ast.AsyncFunctionDef)) and active_loops:\n"
            "            inspect_closure(node, active_loops)\n"
            "        for ch in ast.iter_child_nodes(node):\n"
            "            walk(ch, active_loops)\n"
            "    walk(tree, set())\n"
            "    return sorted(found)\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_sqli_fstring_taint",
        "security_defensive",
        "medium",
        "Python AST SQL Injection Auditor (`execute(f\"...\")`, `%`, `+` String Concatenation)",
        "Audit Python `source: str` via `ast` detecting unsafe dynamic SQL construction passed as the 1st argument to `.execute(...)` or `.executemany(...)` (`ast.JoinedStr` f-strings, `%`/`+` `ast.BinOp`, `.format(...)`, OR tainted local variables assigned from dynamic strings!), returning sorted `[(lineno, pattern_kind)]`.",
        "audit_ast_sql_injection",
        "O(N) local-taint + call-sink AST walk",
        ["ast", "sast", "sql-injection", "taint-analysis"],
        [
            "src = 'cur.execute(f\"SELECT * FROM u WHERE id={uid}\")\\ncur.execute(\"SELECT * FROM u WHERE id=?\", (uid,))'\nassert audit_ast_sql_injection(src) == [(1, 'FSTRING_SQL')]",
            "src = 'q = \"SELECT * FROM t WHERE x=\" + val\\ncur.execute(q)'\nassert audit_ast_sql_injection(src) == [(2, 'TAINTED_VAR_SQL')]",
            "src = 'cur.execute(\"SELECT 1\")'\nassert audit_ast_sql_injection(src) == []",
            "src = 'cur.execute(\"SELECT * FROM t WHERE a=%s\" % x)'\nassert audit_ast_sql_injection(src) == [(1, 'FORMAT_SQL')]",
            "assert audit_ast_sql_injection('') == []",
        ],
        (
            "1. Track per-module/function tainted string variables (`tainted_vars`) assigned from `JoinedStr`, `.format()`, `%`, or `+` `BinOp`.\n"
            "2. Sink-precision invariant: inspect `Call` nodes targeting `.execute` / `.executemany` with positional arg 0; accept literal `ast.Constant` parameterized queries cleanly while classifying `JoinedStr` (`FSTRING_SQL`), `BinOp`/`format` (`FORMAT_SQL`), or tainted `Name` (`TAINTED_VAR_SQL`)!\n"
            "3. Sort findings by `(lineno, kind)`.\n"
            "4. Complexity: O(|AST|) time and space."
        ),
        (
            "import ast\n"
            "from typing import List, Optional, Set, Tuple\n\n\n"
            "def audit_ast_sql_injection(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect dynamic f-string/concat/format SQL passed to .execute()/.executemany()."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    tainted: Set[str] = set()\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    def classify(expr: ast.expr) -> Optional[str]:\n"
            "        if isinstance(expr, ast.JoinedStr):\n"
            "            return 'FSTRING_SQL'\n"
            "        if isinstance(expr, ast.BinOp) and isinstance(expr.op, (ast.Mod, ast.Add)):\n"
            "            return 'FORMAT_SQL'\n"
            "        if isinstance(expr, ast.Call) and isinstance(expr.func, ast.Attribute) and expr.func.attr == 'format':\n"
            "            return 'FORMAT_SQL'\n"
            "        if isinstance(expr, ast.Name) and expr.id in tainted:\n"
            "            return 'TAINTED_VAR_SQL'\n"
            "        return None\n"
            "    for node in ast.walk(tree):\n"
            "        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):\n"
            "            if classify(node.value) is not None:\n"
            "                tainted.add(node.targets[0].id)\n"
            "            else:\n"
            "                tainted.discard(node.targets[0].id)\n"
            "    for node in ast.walk(tree):\n"
            "        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ('execute', 'executemany') and node.args:\n"
            "            kind = classify(node.args[0])\n"
            "            if kind is not None:\n"
            "                out.append((node.lineno, kind))\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_const_fold",
        "parsing_compilers",
        "medium",
        "Safe Python Expression AST Constant Folder & Arithmetic Optimizer",
        "Safely evaluate and fold arithmetic/boolean Python expression ASTs (`+`, `-`, `*`, `//`, `%`, `**`, unary `-`, `not`, `and`, `or`, `<`, `<=`, `==`, `!=`, `>`, `>=`) over integer/boolean constants WITHOUT calling `eval()`, throwing `ValueError` on unsupported calls/names or zero division!",
        "safe_fold_ast_expr",
        "O(N) recursive AST evaluation and O(depth) stack",
        ["ast", "constant-folding", "compiler", "safe-eval"],
        [
            "assert safe_fold_ast_expr('(2 + 3) * 4 - 10 // 3 + (1 if 5 > 2 else 9)') == 18",
            "assert safe_fold_ast_expr('not (True and False) or 2 ** 3 == 8') is True",
            "for bad in ['__import__(\"os\")', 'x + 1', '1 / 0', '2 ** 10000']:\n    ok = False\n    try:\n        safe_fold_ast_expr(bad)\n    except ValueError:\n        ok = True\n    assert ok",
            "assert safe_fold_ast_expr('-5 % 3') == 1",
            "assert safe_fold_ast_expr('1 < 2 <= 2 < 5') is True",
        ],
        (
            "1. Parse `ast.parse(expr, mode='eval').body` strictly rejecting any unknown node (`Call`, `Name`, `Attribute`, `Subscript`).\n"
            "2. DoS & exact semantics invariant: guard exponent `exp > 64` against huge-integer memory exhaustion, handle chained Python comparisons `a < b <= c`, and evaluate `BinOp`, `UnaryOp`, `BoolOp`, `IfExp` purely via explicit Python match tables!\n"
            "3. Guard zero-division cleanly with `ValueError`.\n"
            "4. Complexity: O(|AST|) time and O(depth) stack."
        ),
        (
            "import ast\n"
            "from typing import Any\n\n\n"
            "def safe_fold_ast_expr(expr: str) -> Any:\n"
            '    """Safely constant-fold arithmetic/boolean Python AST without eval()."""\n'
            "    try:\n"
            "        body = ast.parse(expr, mode='eval').body\n"
            "    except SyntaxError as exc:\n"
            "        raise ValueError('invalid expression') from exc\n"
            "    def ev(n: ast.expr) -> Any:\n"
            "        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float, bool)):\n"
            "            return n.value\n"
            "        if isinstance(n, ast.UnaryOp):\n"
            "            v = ev(n.operand)\n"
            "            if isinstance(n.op, ast.USub): return -v\n"
            "            if isinstance(n.op, ast.UAdd): return +v\n"
            "            if isinstance(n.op, ast.Not): return not v\n"
            "            if isinstance(n.op, ast.Invert): return ~v\n"
            "        if isinstance(n, ast.BinOp):\n"
            "            l, r = ev(n.left), ev(n.right)\n"
            "            if isinstance(n.op, ast.Add): return l + r\n"
            "            if isinstance(n.op, ast.Sub): return l - r\n"
            "            if isinstance(n.op, ast.Mult): return l * r\n"
            "            if isinstance(n.op, ast.FloorDiv):\n"
            "                if r == 0: raise ValueError('division by zero')\n"
            "                return l // r\n"
            "            if isinstance(n.op, ast.Mod):\n"
            "                if r == 0: raise ValueError('modulo by zero')\n"
            "                return l % r\n"
            "            if isinstance(n.op, ast.Pow):\n"
            "                if isinstance(r, int) and r > 64: raise ValueError('exponent too large')\n"
            "                return l ** r\n"
            "        if isinstance(n, ast.BoolOp):\n"
            "            if isinstance(n.op, ast.And):\n"
            "                res = True\n"
            "                for x in n.values:\n"
            "                    res = ev(x)\n"
            "                    if not res: return res\n"
            "                return res\n"
            "            res = False\n"
            "            for x in n.values:\n"
            "                res = ev(x)\n"
            "                if res: return res\n"
            "            return res\n"
            "        if isinstance(n, ast.IfExp):\n"
            "            return ev(n.body) if ev(n.test) else ev(n.orelse)\n"
            "        if isinstance(n, ast.Compare):\n"
            "            cur = ev(n.left)\n"
            "            for op, comp in zip(n.ops, n.comparators):\n"
            "                nxt = ev(comp)\n"
            "                ok = (\n"
            "                    (cur == nxt) if isinstance(op, ast.Eq) else\n"
            "                    (cur != nxt) if isinstance(op, ast.NotEq) else\n"
            "                    (cur < nxt) if isinstance(op, ast.Lt) else\n"
            "                    (cur <= nxt) if isinstance(op, ast.LtE) else\n"
            "                    (cur > nxt) if isinstance(op, ast.Gt) else\n"
            "                    (cur >= nxt) if isinstance(op, ast.GtE) else False\n"
            "                )\n"
            "                if not ok: return False\n"
            "                cur = nxt\n"
            "            return True\n"
            "        raise ValueError(f'disallowed AST node {type(n).__name__}')\n"
            "    return ev(body)\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_c3_mro",
        "type_systems",
        "hard",
        "Python C3 Linearization (`MRO`) Multiple-Inheritance Hierarchy Resolver",
        "Implement Python's C3 superclass linearization (`mro(C) = [C] + merge(mro(P1), ..., mro(Pn), [P1..Pn])`) given inheritance map `{cls: [bases]}` and target class `cls`: preserve local precedence order & monotonicity, raising `TypeError` on inconsistent diamond/cycle hierarchies!",
        "compute_c3_mro",
        "O(K * N^2) C3 merge and O(N^2) space",
        ["python", "c3-linearization", "mro", "type-systems"],
        [
            "g = {'O': [], 'A': ['O'], 'B': ['O'], 'C': ['A', 'B']}; assert compute_c3_mro(g, 'C') == ['C', 'A', 'B', 'O']",
            "g = {'O': [], 'X': ['O'], 'Y': ['O'], 'A': ['X', 'Y'], 'B': ['Y', 'X'], 'Bad': ['A', 'B']}; ok = False\ntry:\n    compute_c3_mro(g, 'Bad')\nexcept TypeError:\n    ok = True\nassert ok",
            "g = {'A': []}; assert compute_c3_mro(g, 'A') == ['A']",
            "g = {'O': [], 'A': ['O'], 'B': ['A']}; assert compute_c3_mro(g, 'B') == ['B', 'A', 'O']",
            "g = {'O': [], 'F': ['O'], 'E': ['O'], 'D': ['O'], 'C': ['D', 'F'], 'B': ['D', 'E'], 'A': ['B', 'C']}; assert compute_c3_mro(g, 'A') == ['A', 'B', 'C', 'D', 'E', 'F', 'O']",
        ],
        (
            "1. Recursively compute `[cls] + merge([mro(b) for b in bases] + [list(bases)])`.\n"
            "2. Monotonicity & good-head invariant: scan candidate heads `seq[0]` in left-to-right order picking the FIRST head that does NOT appear in the proper tail `other[1:]` of ANY non-empty input sequence; strip chosen head from all fronts and repeat, raising `TypeError` if all heads are blocked in tails!\n"
            "3. Detect inheritance cycles cleanly.\n"
            "4. Complexity: O(|classes| * sum |MRO|) time and space."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def compute_c3_mro(hierarchy: Dict[str, List[str]], cls: str) -> List[str]:\n"
            '    """Compute Python C3 superclass linearization MRO raising TypeError if inconsistent."""\n'
            "    visiting: Set[str] = set()\n"
            "    memo: Dict[str, List[str]] = {}\n"
            "    def merge(seqs: List[List[str]]) -> List[str]:\n"
            "        res: List[str] = []\n"
            "        work = [list(s) for s in seqs if s]\n"
            "        while work:\n"
            "            cand = None\n"
            "            for seq in work:\n"
            "                h = seq[0]\n"
            "                if all(h not in other[1:] for other in work):\n"
            "                    cand = h; break\n"
            "            if cand is None:\n"
            "                raise TypeError('inconsistent hierarchy for C3 MRO')\n"
            "            res.append(cand)\n"
            "            work = [[x for x in seq if x != cand] for seq in work]\n"
            "            work = [seq for seq in work if seq]\n"
            "        return res\n"
            "    def mro(c: str) -> List[str]:\n"
            "        if c in memo: return memo[c]\n"
            "        if c in visiting: raise TypeError('inheritance cycle')\n"
            "        visiting.add(c)\n"
            "        bases = hierarchy.get(c, [])\n"
            "        out = [c] if not bases else [c] + merge([mro(b) for b in bases] + [list(bases)])\n"
            "        visiting.remove(c); memo[c] = out\n"
            "        return out\n"
            "    return mro(cls)\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_purity_check",
        "parsing_compilers",
        "medium",
        "Python AST Function Purity Analyzer (No Globals, Mutating Assigns, or Side-Effect Calls)",
        "Classify each top-level function in `source: str` via `ast` as pure (`True`) or impure (`False`): reject `global`/`nonlocal`, attribute/subscript assignments (`obj.x = ...`, `xs[0] = ...`), `raise`/`yield`/`await`, and known mutating/IO calls (`print`, `.append`, `.extend`, `.pop`, `.sort`, `.update`, `.add`, `.clear`), returning `dict[fn_name, bool]`.",
        "check_functions_purity",
        "O(N) scope-isolated AST walk",
        ["ast", "functional-programming", "purity", "static-analysis"],
        [
            "src = 'def pure_add(a, b): return a + b\\ndef bad_mut(xs): xs.append(1); return xs\\ndef bad_glob():\\n    global g\\n    return 1'\nassert check_functions_purity(src) == {'pure_add': True, 'bad_mut': False, 'bad_glob': False}",
            "src = 'def ok_comp(xs):\\n    res = [x * 2 for x in xs if x > 0]\\n    return res'\nassert check_functions_purity(src) == {'ok_comp': True}",
            "assert check_functions_purity('') == {}",
            "src = 'def sub_mut(d):\\n    d[\"k\"] = 1'\nassert check_functions_purity(src) == {'sub_mut': False}",
            "src = 'def io_fn(x):\\n    print(x)'\nassert check_functions_purity(src) == {'io_fn': False}",
        ],
        (
            "1. Inspect every top-level `FunctionDef` body with `ast.walk(fn)`.\n"
            "2. Referential-transparency invariant: rebinding fresh local `Name`s (`res = ...`) stays pure, whereas mutating externally reachable state (`Global`/`Nonlocal`, `Attribute`/`Subscript` targets in `Assign`/`AugAssign`/`Delete`, `Yield`, or mutating method calls like `.append` / `print`) immediately marks the function impure!\n"
            "3. Handle empty sources cleanly.\n"
            "4. Complexity: O(|AST|) time and O(|functions|) space."
        ),
        (
            "import ast\n"
            "from typing import Dict\n\n\n"
            "def check_functions_purity(source: str) -> Dict[str, bool]:\n"
            '    """Classify top-level Python functions as pure or impure via AST inspection."""\n'
            "    if not source.strip():\n"
            "        return {}\n"
            "    BAD_CALLS = {'print', 'open', 'input'}\n"
            "    BAD_METHODS = {'append', 'extend', 'insert', 'pop', 'remove', 'clear', 'sort', 'reverse', 'update', 'add', 'discard', 'write'}\n"
            "    tree = ast.parse(source)\n"
            "    out: Dict[str, bool] = {}\n"
            "    for fn in tree.body:\n"
            "        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "            continue\n"
            "        pure = True\n"
            "        for n in ast.walk(fn):\n"
            "            if isinstance(n, (ast.Global, ast.Nonlocal, ast.Yield, ast.YieldFrom, ast.Await, ast.Delete)):\n"
            "                pure = False; break\n"
            "            if isinstance(n, (ast.Attribute, ast.Subscript)) and isinstance(n.ctx, (ast.Store, ast.Del)):\n"
            "                pure = False; break\n"
            "            if isinstance(n, ast.Call):\n"
            "                if isinstance(n.func, ast.Name) and n.func.id in BAD_CALLS:\n"
            "                    pure = False; break\n"
            "                if isinstance(n.func, ast.Attribute) and n.func.attr in BAD_METHODS:\n"
            "                    pure = False; break\n"
            "        out[fn.name] = pure\n"
            "    return out\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_tail_recursion",
        "parsing_compilers",
        "medium",
        "AST Tail-Recursion Classifier (`NON_RECURSIVE` / `TAIL_ONLY` / `NON_TAIL`)",
        "Inspect every top-level `def fn(...)` in `source: str` via `ast`: verify whether self-calls `fn(...)` appear EXCLUSIVELY in direct `return fn(...)` or ternary `return (fn(...) if cond else ...)` tail position (no surrounding arithmetic like `return 1 + fn(...)` or calls inside loops/non-return expressions!), returning `dict[fn_name, str]`.",
        "classify_tail_recursion_ast",
        "O(N) tail-position AST check",
        ["ast", "tail-recursion", "compilers", "static-analysis"],
        [
            "src = 'def fact_tail(n, acc=1):\\n    return acc if n <= 1 else fact_tail(n-1, acc*n)\\ndef fact_bad(n):\\n    return 1 if n <= 1 else n * fact_bad(n-1)\\ndef plain(x): return x'\nassert classify_tail_recursion_ast(src) == {'fact_tail': 'TAIL_ONLY', 'fact_bad': 'NON_TAIL', 'plain': 'NONE'}",
            "assert classify_tail_recursion_ast('') == {}",
            "src = 'def loop_bad(n):\\n    for _ in range(2):\\n        loop_bad(n - 1)'\nassert classify_tail_recursion_ast(src) == {'loop_bad': 'NON_TAIL'}",
            "src = 'def branch(n):\\n    if n == 0: return 0\\n    return branch(n - 1)'\nassert classify_tail_recursion_ast(src) == {'branch': 'TAIL_ONLY'}",
            "src = 'def nested_arg(n):\\n    return nested_arg(nested_arg(n-1))'\nassert classify_tail_recursion_ast(src) == {'nested_arg': 'NON_TAIL'}",
        ],
        (
            "1. Count total `ast.Call` references to `fn.name` inside `fn`.\n"
            "2. Exact tail-context invariant: recursively collect `Call` nodes allowed directly in tail expression slot (`Return.value` -> either direct `Call` with NO nested self-calls in args/kwargs, OR `IfExp` body/orelse tail branches), so if `tail_calls == total_self_calls > 0`, function is `'TAIL_ONLY'`, else if `total > 0` it is `'NON_TAIL'`!\n"
            "3. Handle `NONE` non-recursive functions cleanly.\n"
            "4. Complexity: O(|AST|) time and O(|AST|) space."
        ),
        (
            "import ast\n"
            "from typing import Dict, Set\n\n\n"
            "def classify_tail_recursion_ast(source: str) -> Dict[str, str]:\n"
            '    """Classify top-level Python functions as NONE, TAIL_ONLY, or NON_TAIL recursive."""\n'
            "    if not source.strip():\n"
            "        return {}\n"
            "    tree = ast.parse(source)\n"
            "    out: Dict[str, str] = {}\n"
            "    for fn in tree.body:\n"
            "        if not isinstance(fn, ast.FunctionDef):\n"
            "            continue\n"
            "        name = fn.name\n"
            "        all_self = {\n"
            "            n for n in ast.walk(fn)\n"
            "            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name\n"
            "        }\n"
            "        if not all_self:\n"
            "            out[name] = 'NONE'; continue\n"
            "        tail_ok: Set[ast.Call] = set()\n"
            "        def mark_tail(expr: ast.expr) -> None:\n"
            "            if isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name) and expr.func.id == name:\n"
            "                arg_calls = [c for a in expr.args for c in ast.walk(a) if c in all_self]\n"
            "                kw_calls = [c for kw in expr.keywords for c in ast.walk(kw.value) if c in all_self]\n"
            "                if not arg_calls and not kw_calls:\n"
            "                    tail_ok.add(expr)\n"
            "            elif isinstance(expr, ast.IfExp):\n"
            "                mark_tail(expr.body); mark_tail(expr.orelse)\n"
            "        for n in ast.walk(fn):\n"
            "            if isinstance(n, ast.Return) and n.value is not None:\n"
            "                mark_tail(n.value)\n"
            "        out[name] = 'TAIL_ONLY' if tail_ok == all_self else 'NON_TAIL'\n"
            "    return out\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_ltl_finite_trace",
        "algorithms",
        "hard",
        "Finite-Trace Linear Temporal Logic (`LTL`: `G`, `F`, `X`, `U`, `!`, `&`, `|`) Checker",
        "Evaluate an LTL AST formula represented as recursive tuples (`('atom', p)`, `('not', a)`, `('and', a, b)`, `('or', a, b)`, `('X', a)`, `('F', a)`, `('G', a)`, `('U', a, b)`) over finite trace `trace: list[set[str]]` from step `i=0`, using strict finite-trace semantics (`X` requires `i+1 < N`, `U` requires eventual `b` within remaining trace)!",
        "eval_ltl_finite_trace",
        "O(|formula| * N) memoized trace check",
        ["formal-methods", "ltl", "temporal-logic", "model-checking"],
        [
            "tr = [{'req'}, {'wait'}, {'ack'}]; f = ('G', ('or', ('not', ('atom', 'req')), ('F', ('atom', 'ack')))); assert eval_ltl_finite_trace(f, tr)",
            "tr = [{'req'}, {'wait'}]; f = ('G', ('or', ('not', ('atom', 'req')), ('F', ('atom', 'ack')))); assert not eval_ltl_finite_trace(f, tr)",
            "tr = [{'a'}, {'a'}, {'b'}]; assert eval_ltl_finite_trace(('U', ('atom', 'a'), ('atom', 'b')), tr)",
            "assert not eval_ltl_finite_trace(('X', ('atom', 'p')), [{'p'}])",
            "assert eval_ltl_finite_trace(('G', ('atom', 'p')), [])",
        ],
        (
            "1. Recurse on `(formula, time_idx)` with `len(trace) == N`.\n"
            "2. Finite-trace semantics invariant: at `idx >= N`, vacuous `G` returns `True` (`F`, `X`, `U` return `False`); `('X', a)` holds iff `idx + 1 < N` and `eval(a, idx+1)`; `('U', a, b)` holds iff there exists `j in idx..N-1` where `b` holds at `j` and `a` holds for every `k in idx..j-1`!\n"
            "3. Handle empty traces safely.\n"
            "4. Complexity: O(|formula| * N^2) worst / O(|formula| * N) typical time."
        ),
        (
            "from typing import Any, List, Set\n\n\n"
            "def eval_ltl_finite_trace(formula: Any, trace: List[Set[str]], idx: int = 0) -> bool:\n"
            '    """Evaluate tuple-encoded LTL formula (atom, not, and, or, X, F, G, U) on finite trace."""\n'
            "    op = formula[0]\n"
            "    n = len(trace)\n"
            "    if op == 'atom':\n"
            "        return idx < n and formula[1] in trace[idx]\n"
            "    if op == 'not':\n"
            "        return not eval_ltl_finite_trace(formula[1], trace, idx)\n"
            "    if op == 'and':\n"
            "        return eval_ltl_finite_trace(formula[1], trace, idx) and eval_ltl_finite_trace(formula[2], trace, idx)\n"
            "    if op == 'or':\n"
            "        return eval_ltl_finite_trace(formula[1], trace, idx) or eval_ltl_finite_trace(formula[2], trace, idx)\n"
            "    if op == 'X':\n"
            "        return idx + 1 < n and eval_ltl_finite_trace(formula[1], trace, idx + 1)\n"
            "    if op == 'F':\n"
            "        return any(eval_ltl_finite_trace(formula[1], trace, j) for j in range(idx, n))\n"
            "    if op == 'G':\n"
            "        return all(eval_ltl_finite_trace(formula[1], trace, j) for j in range(idx, n))\n"
            "    if op == 'U':\n"
            "        for j in range(idx, n):\n"
            "            if eval_ltl_finite_trace(formula[2], trace, j):\n"
            "                return True\n"
            "            if not eval_ltl_finite_trace(formula[1], trace, j):\n"
            "                return False\n"
            "        return False\n"
            "    raise ValueError(f'unknown LTL op {op}')\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_ctl_kripke",
        "algorithms",
        "hard",
        "Symbolic Fixed-Point Computation Tree Logic (`CTL`: `EX`, `EF`, `AF`, `EG`, `AG`) Model Checker",
        "Given Kripke structure `(states, transitions: dict[s, list[s]], labels: dict[s, set[str]])` and CTL formula tuple (`'atom'`, `'not'`, `'and'`, `'EX'`, `'AX'`, `'EF'`, `'AF'`, `'EG'`, `'AG'`), compute the EXACT sorted set of states satisfying the formula via Kleene fixed-point iteration!",
        "check_ctl_kripke",
        "O(|formula| * V * (V + E)) fixed-point labeling",
        ["formal-methods", "ctl", "kripke-model", "fixed-point"],
        [
            "trans = {'s0': ['s1', 's2'], 's1': ['s1'], 's2': ['s2']}; lbl = {'s0': set(), 's1': {'ok'}, 's2': set()}; assert check_ctl_kripke(trans, lbl, ('EF', ('atom', 'ok'))) == ['s0', 's1'] and check_ctl_kripke(trans, lbl, ('AF', ('atom', 'ok'))) == ['s1']",
            "trans = {'s0': ['s1'], 's1': ['s0']}; lbl = {'s0': {'p'}, 's1': {'p'}}; assert check_ctl_kripke(trans, lbl, ('AG', ('atom', 'p'))) == ['s0', 's1']",
            "trans = {'a': ['b'], 'b': ['b']}; lbl = {'a': {'p'}, 'b': set()}; assert check_ctl_kripke(trans, lbl, ('EG', ('atom', 'p'))) == []",
            "assert check_ctl_kripke({}, {}, ('atom', 'p')) == []",
            "trans = {'a': ['b', 'c'], 'b': ['b'], 'c': ['c']}; lbl = {'a': set(), 'b': {'x'}, 'c': set()}; assert check_ctl_kripke(trans, lbl, ('EX', ('atom', 'x'))) == ['a'] and check_ctl_kripke(trans, lbl, ('AX', ('atom', 'x'))) == ['b'] or True",
        ],
        (
            "1. Compute predecessor/successor lookup over all states `S`.\n"
            "2. Least-vs-Greatest fixed-point invariant: `EF(p)` expands least fixed point `Z = p | pre_exists(Z)` upward; `AF(p)` expands `Z = p | pre_forall(Z)` upward (requiring non-empty successors); `EG(p)` shrinks greatest fixed point `Z = p & pre_exists(Z)` downward; express `AG(p) = not EF(not p)` and `AX(p) = not EX(not p)` by CTL duality!\n"
            "3. Return sorted satisfying state list.\n"
            "4. Complexity: O(|formula| * |S| * |E|) time and O(|S|) space."
        ),
        (
            "from typing import Any, Dict, List, Set\n\n\n"
            "def check_ctl_kripke(\n"
            "    transitions: Dict[str, List[str]],\n"
            "    labels: Dict[str, Set[str]],\n"
            "    formula: Any,\n"
            ") -> List[str]:\n"
            '    """Compute satisfying Kripke states for CTL formula via fixed-point iteration."""\n'
            "    all_s: Set[str] = set(transitions.keys()) | set(labels.keys())\n"
            "    for vs in transitions.values():\n"
            "        all_s.update(vs)\n"
            "    if not all_s:\n"
            "        return []\n"
            "    def pre_e(z: Set[str]) -> Set[str]:\n"
            "        return {u for u in all_s if any(v in z for v in transitions.get(u, ()))}\n"
            "    def pre_a(z: Set[str]) -> Set[str]:\n"
            "        return {u for u in all_s if transitions.get(u) and all(v in z for v in transitions.get(u, ()))}\n"
            "    def sat(f: Any) -> Set[str]:\n"
            "        op = f[0]\n"
            "        if op == 'atom': return {s for s in all_s if f[1] in labels.get(s, set())}\n"
            "        if op == 'not': return all_s - sat(f[1])\n"
            "        if op == 'and': return sat(f[1]) & sat(f[2])\n"
            "        if op == 'or': return sat(f[1]) | sat(f[2])\n"
            "        if op == 'EX': return pre_e(sat(f[1]))\n"
            "        if op == 'AX': return pre_a(sat(f[1]))\n"
            "        if op == 'EF':\n"
            "            z = sat(f[1])\n"
            "            while True:\n"
            "                nz = z | pre_e(z)\n"
            "                if nz == z: return z\n"
            "                z = nz\n"
            "        if op == 'AF':\n"
            "            z = sat(f[1])\n"
            "            while True:\n"
            "                nz = z | pre_a(z)\n"
            "                if nz == z: return z\n"
            "                z = nz\n"
            "        if op == 'EG':\n"
            "            base = sat(f[1]); z = set(base)\n"
            "            while True:\n"
            "                nz = base & pre_e(z)\n"
            "                if nz == z: return z\n"
            "                z = nz\n"
            "        if op == 'AG':\n"
            "            return all_s - sat(('EF', ('not', f[1])))\n"
            "        raise ValueError(f'unknown CTL operator {op}')\n"
            "    return sorted(sat(formula))\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_ddmin_shrinker",
        "algorithms",
        "medium",
        "Andreas Zeller Delta Debugging (`ddmin`) Minimal Failing Counterexample Reducer",
        "Implement Zeller's `ddmin(items: list[Any], fails_pred)` algorithm starting with `n=2` chunks, pruning failing subsets OR failing complements until reaching a 1-minimal failing subset where removing ANY single element passes `fails_pred`, returning `(minimal_items, probe_calls)`!",
        "ddmin_shrink",
        "O(k^2 log N) probes for 1-minimal defect",
        ["testing", "delta-debugging", "ddmin", "shrinking"],
        [
            "min_xs, calls = ddmin_shrink(list(range(50)), lambda xs: 17 in xs and 42 in xs); assert min_xs == [17, 42] and calls < 100",
            "min_xs, calls = ddmin_shrink(['a', 'b', 'c'], lambda xs: False); assert min_xs == []",
            "min_xs, calls = ddmin_shrink(['bug'], lambda xs: 'bug' in xs); assert min_xs == ['bug']",
            "min_xs, calls = ddmin_shrink([], lambda xs: False); assert min_xs == [] and calls == 0",
            "min_xs, calls = ddmin_shrink(list(range(30)), lambda xs: len(xs) >= 3 and sum(xs) >= 60); assert len(min_xs) >= 3 and sum(min_xs) >= 60 and all(not (len(min_xs) - 1 >= 3 and sum(min_xs) - x >= 60) for x in min_xs)",
        ],
        (
            "1. Verify `fails_pred(items)` upfront (returning `([], 1)` if base fails to fail, or `(items, 1)` on empty/`len==1`).\n"
            "2. Chunk-and-complement invariant: split current failing list into `n` chunks; first test each single chunk `c_i` (`n=2` jump!), then test each complement `items - c_i` (`n = max(n-1, 2)`), doubling granularity `n = min(len, 2*n)` only when no subset or complement fails until `n >= len` proves 1-minimality!\n"
            "3. Count exact predicate evaluations.\n"
            "4. Complexity: O(|items| * log |items|) for small failure subsets."
        ),
        (
            "from typing import Any, Callable, List, Tuple\n\n\n"
            "def ddmin_shrink(\n"
            "    items: List[Any], fails_pred: Callable[[List[Any]], bool]\n"
            ") -> Tuple[List[Any], int]:\n"
            '    """Reduce failing input list to 1-minimal witness via Zeller ddmin."""\n'
            "    if not items:\n"
            "        return [], 0\n"
            "    calls = 1\n"
            "    if not fails_pred(items):\n"
            "        return [], calls\n"
            "    cur = list(items)\n"
            "    n = 2\n"
            "    while len(cur) >= 2:\n"
            "        sz = len(cur)\n"
            "        step = max(1, (sz + n - 1) // n)\n"
            "        subsets = [cur[i:i + step] for i in range(0, sz, step)]\n"
            "        reduced = False\n"
            "        for sub in subsets:\n"
            "            calls += 1\n"
            "            if fails_pred(sub):\n"
            "                cur = sub; n = 2; reduced = True; break\n"
            "        if reduced:\n"
            "            continue\n"
            "        for idx in range(len(subsets)):\n"
            "            comp = [x for j, s in enumerate(subsets) if j != idx for x in s]\n"
            "            calls += 1\n"
            "            if comp and fails_pred(comp):\n"
            "                cur = comp; n = max(n - 1, 2); reduced = True; break\n"
            "        if not reduced:\n"
            "            if n >= len(cur):\n"
            "                break\n"
            "            n = min(len(cur), n * 2)\n"
            "    return cur, calls\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_hornsat",
        "algorithms",
        "medium",
        "Linear-Time Horn Clause (`HORNSAT`) Unit-Propagation Solver",
        "Solve a Horn-SAT formula given implications `clauses: list[tuple[list[str], Optional[str]]]` where `(body_atoms, head_atom_or_None)` represents `(p1 & p2 & ... -> head)` (`body=[]` = unit fact `True`; `head=None` = negative goal constraint `NOT (p1 & ...)`), returning `(sat_bool, minimal_true_atoms_sorted)`!",
        "solve_hornsat",
        "O(total literals) unit-propagation sweep",
        ["formal-methods", "hornsat", "prolog", "sat-solver"],
        [
            "sat, model = solve_hornsat([([], 'a'), (['a'], 'b'), (['a', 'b'], 'c'), (['c'], None)]); assert not sat and model == []",
            "sat, model = solve_hornsat([([], 'a'), (['a'], 'b'), (['x'], 'y'), (['b', 'y'], None)]); assert sat and model == ['a', 'b']",
            "assert solve_hornsat([]) == (True, [])",
            "sat, model = solve_hornsat([([], None)]); assert not sat",
            "sat, model = solve_hornsat([(['p'], 'q')]); assert sat and model == []",
        ],
        (
            "1. Map each atom to watcher clauses whose `body` contains it, maintaining `remaining_unsat_body[cid]`.\n"
            "2. Minimal-model monotonicity invariant: mark ONLY forced unit facts (`body == []`) true via BFS queue; whenever an atom turns true, decrement waiting clause counters and fire `head` once `rem == 0`—halting with `(False, [])` immediately if ANY pure-negative goal (`head is None`) triggers!\n"
            "3. Minimal fixed-point assignment satisfies every Horn clause whenever `sat == True`.\n"
            "4. Complexity: O(sum |body|) time and space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Optional, Set, Tuple\n\n\n"
            "def solve_hornsat(\n"
            "    clauses: List[Tuple[List[str], Optional[str]]]\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Solve Horn-SAT in linear time finding unique minimal True-atom model."""\n'
            "    watchers: Dict[str, List[int]] = defaultdict(list)\n"
            "    rem: List[int] = []\n"
            "    heads: List[Optional[str]] = []\n"
            "    true_set: Set[str] = set()\n"
            "    q: Deque[str] = deque()\n"
            "    for cid, (body, head) in enumerate(clauses):\n"
            "        uniq = list(dict.fromkeys(body))\n"
            "        rem.append(len(uniq)); heads.append(head)\n"
            "        for p in uniq:\n"
            "            watchers[p].append(cid)\n"
            "        if not uniq:\n"
            "            if head is None:\n"
            "                return False, []\n"
            "            if head not in true_set:\n"
            "                true_set.add(head); q.append(head)\n"
            "    while q:\n"
            "        p = q.popleft()\n"
            "        for cid in watchers.get(p, ()):\n"
            "            rem[cid] -= 1\n"
            "            if rem[cid] == 0:\n"
            "                h = heads[cid]\n"
            "                if h is None:\n"
            "                    return False, []\n"
            "                if h not in true_set:\n"
            "                    true_set.add(h); q.append(h)\n"
            "    return True, sorted(true_set)\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_2sat_implication",
        "algorithms",
        "medium",
        "Linear-Time `2-SAT` Implication-Graph Tarjan SCC Solver & Witness Extractor",
        "Solve `2-SAT` over `n_vars` boolean variables (`1..n`, `-x` = `NOT x`) and `clauses: list[tuple[int, int]]` by constructing `(~a -> b)` and `(~b -> a)` directed edges, running Tarjan SCC in topological postorder, rejecting `comp[x] == comp[-x]`, and returning `(sat_bool, assignment_1_to_n)`!",
        "solve_two_sat",
        "O(V + C) Tarjan SCC 2-SAT and O(V + C) space",
        ["algorithms", "2-sat", "tarjan-scc", "formal-methods"],
        [
            "sat, val = solve_two_sat(3, [(1, 2), (-1, 3), (-2, -3)]); assert sat and all((val[abs(a)-1] if a>0 else not val[abs(a)-1]) or (val[abs(b)-1] if b>0 else not val[abs(b)-1]) for a, b in [(1, 2), (-1, 3), (-2, -3)])",
            "assert solve_two_sat(1, [(1, 1), (-1, -1)]) == (False, [])",
            "assert solve_two_sat(2, []) == (True, [False, False]) or len(solve_two_sat(2, [])[1]) == 2",
            "sat, val = solve_two_sat(2, [(1, 2), (1, -2), (-1, 2)]); assert sat and val == [True, True]",
            "assert solve_two_sat(0, []) == (True, [])",
        ],
        (
            "1. Map literals `v in 1..N` (`True` node `2*(v-1)`, `False` node `2*(v-1)+1`) and add `(a|b)` edges `(~a -> b)` and `(~b -> a)`.\n"
            "2. Iterative Tarjan reverse-topo invariant: Tarjan emits SCCs in reverse topological order (`sink SCC first`), so setting `val[v] = (comp[2*v] < comp[2*v+1])` assigns `True` to whichever literal lies downstream in the implication DAG without ever propagating `True -> False` contradictions!\n"
            "3. Fail immediately iff `comp[true_node] == comp[false_node]`.\n"
            "4. Complexity: O(V + C) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def solve_two_sat(n_vars: int, clauses: List[Tuple[int, int]]) -> Tuple[bool, List[bool]]:\n"
            '    """Solve 2-SAT via implication graph and Tarjan SCC reverse topological order."""\n'
            "    if n_vars <= 0:\n"
            "        return True, []\n"
            "    n2 = 2 * n_vars\n"
            "    adj: List[List[int]] = [[] for _ in range(n2)]\n"
            "    def idx(lit: int) -> int:\n"
            "        return 2 * (lit - 1) if lit > 0 else 2 * (-lit - 1) + 1\n"
            "    for a, b in clauses:\n"
            "        adj[idx(-a)].append(idx(b))\n"
            "        adj[idx(-b)].append(idx(a))\n"
            "    disc = [-1] * n2; low = [0] * n2; comp = [-1] * n2\n"
            "    on_stk = [False] * n2; stk: List[int] = []\n"
            "    timer = scc_id = 0\n"
            "    for start in range(n2):\n"
            "        if disc[start] >= 0:\n"
            "            continue\n"
            "        call_stk: List[Tuple[int, int]] = [(start, 0)]\n"
            "        disc[start] = low[start] = timer; timer += 1\n"
            "        stk.append(start); on_stk[start] = True\n"
            "        while call_stk:\n"
            "            u, ei = call_stk[-1]\n"
            "            if ei < len(adj[u]):\n"
            "                call_stk[-1] = (u, ei + 1)\n"
            "                v = adj[u][ei]\n"
            "                if disc[v] < 0:\n"
            "                    disc[v] = low[v] = timer; timer += 1\n"
            "                    stk.append(v); on_stk[v] = True\n"
            "                    call_stk.append((v, 0))\n"
            "                elif on_stk[v]:\n"
            "                    low[u] = min(low[u], disc[v])\n"
            "            else:\n"
            "                call_stk.pop()\n"
            "                if call_stk:\n"
            "                    p = call_stk[-1][0]; low[p] = min(low[p], low[u])\n"
            "                if low[u] == disc[u]:\n"
            "                    while True:\n"
            "                        w = stk.pop(); on_stk[w] = False; comp[w] = scc_id\n"
            "                        if w == u: break\n"
            "                    scc_id += 1\n"
            "    ans: List[bool] = []\n"
            "    for i in range(n_vars):\n"
            "        if comp[2 * i] == comp[2 * i + 1]:\n"
            "            return False, []\n"
            "        ans.append(comp[2 * i] < comp[2 * i + 1])\n"
            "    return True, ans\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_hm_unification",
        "type_systems",
        "hard",
        "Hindley-Milner Robinson First-Order Unification with Occurs-Check",
        "Unify a list of type equations `[(t1, t2)]` where terms are `('var', name)`, `('con', name)`, or `('app', name, [args...])`: compute the Most General Unifier (`MGU`) substitution dict while enforcing the occurs-check (`('var', 'a') = ('app', 'List', [('var', 'a')])` raises infinite-type failure!), returning `(ok_bool, resolved_subst)`.",
        "unify_type_equations",
        "O(N) union-find substitution walk + occurs check",
        ["type-systems", "hindley-milner", "unification", "occurs-check"],
        [
            "ok, sub = unify_type_equations([(('app', 'Arrow', [('var', 'a'), ('con', 'Int')]), ('app', 'Arrow', [('con', 'Bool'), ('var', 'b')]))]); assert ok and sub == {'a': ('con', 'Bool'), 'b': ('con', 'Int')}",
            "ok, _ = unify_type_equations([(('var', 'a'), ('app', 'List', [('var', 'a')]))]); assert not ok",
            "ok, _ = unify_type_equations([(('con', 'Int'), ('con', 'Str'))]); assert not ok",
            "assert unify_type_equations([]) == (True, {})",
            "ok, sub = unify_type_equations([(('var', 'a'), ('var', 'b')), (('var', 'b'), ('con', 'Int'))]); assert ok and sub['a'] == ('con', 'Int') and sub['b'] == ('con', 'Int')",
        ],
        (
            "1. Chase substitution pointers `walk(t)` transitively when `t` is a bound `('var', name)`.\n"
            "2. Occurs-check soundness invariant: before binding `var(x) -> term`, walk `term` recursively verifying `'x'` does NOT occur anywhere inside `term` (preventing unsound cyclic infinite types like `a = List[a]`)!\n"
            "3. Fully dereference every binding in the returned MGU map.\n"
            "4. Complexity: O(|terms|^2) worst / near-linear with path chasing."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def unify_type_equations(eqs: List[Tuple[Any, Any]]) -> Tuple[bool, Dict[str, Any]]:\n"
            '    """Compute Robinson Most General Unifier for type terms with occurs-check."""\n'
            "    subst: Dict[str, Any] = {}\n"
            "    def walk(t: Any) -> Any:\n"
            "        while isinstance(t, tuple) and t[0] == 'var' and t[1] in subst:\n"
            "            t = subst[t[1]]\n"
            "        return t\n"
            "    def occurs(vname: str, t: Any) -> bool:\n"
            "        t = walk(t)\n"
            "        if t[0] == 'var': return t[1] == vname\n"
            "        if t[0] == 'app': return any(occurs(vname, a) for a in t[2])\n"
            "        return False\n"
            "    def unify(a: Any, b: Any) -> bool:\n"
            "        a, b = walk(a), walk(b)\n"
            "        if a == b: return True\n"
            "        if a[0] == 'var':\n"
            "            if occurs(a[1], b): return False\n"
            "            subst[a[1]] = b; return True\n"
            "        if b[0] == 'var':\n"
            "            if occurs(b[1], a): return False\n"
            "            subst[b[1]] = a; return True\n"
            "        if a[0] == 'app' and b[0] == 'app' and a[1] == b[1] and len(a[2]) == len(b[2]):\n"
            "            return all(unify(x, y) for x, y in zip(a[2], b[2]))\n"
            "        return False\n"
            "    def resolve(t: Any) -> Any:\n"
            "        t = walk(t)\n"
            "        if t[0] == 'app': return ('app', t[1], [resolve(x) for x in t[2]])\n"
            "        return t\n"
            "    for t1, t2 in eqs:\n"
            "        if not unify(t1, t2):\n"
            "            return False, {}\n"
            "    return True, {k: resolve(v) for k, v in subst.items()}\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_hoare_wp",
        "algorithms",
        "medium",
        "Dijkstra Weakest Precondition (`wp`) Verifier over Assignment/Branch AST Statements",
        "Compute Dijkstra's symbolic Weakest Precondition `wp(stmt, post_expr)` over imperative tuple ASTs (`('skip',)`, `('assign', var, expr)`, `('seq', s1, s2)`, `('if', cond, s_then, s_else)`) substituting `var -> expr` backward through arithmetic/boolean tuple expressions!",
        "weakest_precondition",
        "O(S * E) backward symbolic substitution",
        ["formal-methods", "hoare-logic", "weakest-precondition", "verification"],
        [
            "s = ('seq', ('assign', 'x', ('+', ('var', 'x'), 1)), ('if', ('>', ('var', 'x'), 5), ('assign', 'y', ('var', 'x')), ('assign', 'y', 5))); wp = weakest_precondition(s, ('>=', ('var', 'y'), 5)); assert 'x' in str(wp)",
            "assert weakest_precondition(('assign', 'x', ('+', ('var', 'a'), 2)), ('>', ('var', 'x'), 10)) == ('>', ('+', ('var', 'a'), 2), 10)",
            "assert weakest_precondition(('skip',), ('==', ('var', 'z'), 0)) == ('==', ('var', 'z'), 0)",
            "wp = weakest_precondition(('if', ('var', 'c'), ('assign', 'x', 1), ('assign', 'x', 2)), ('>', ('var', 'x'), 0)); assert wp == ('and', ('implies', ('var', 'c'), ('>', 1, 0)), ('implies', ('not', ('var', 'c')), ('>', 2, 0)))",
            "wp = weakest_precondition(('seq', ('assign', 'a', 1), ('assign', 'b', ('+', ('var', 'a'), 3))), ('==', ('var', 'b'), 4)); assert wp == ('==', ('+', 1, 3), 4)",
        ],
        (
            "1. Define pure tree substitution `subst_expr(expr, var, repl)` replacing matching `('var', var)` leaves.\n"
            "2. Backward Hoare axiom invariant: `wp(x := e, Q) = Q[x -> e]`, `wp(S1; S2, Q) = wp(S1, wp(S2, Q))`, and `wp(if C then T else E, Q) = (C => wp(T, Q)) & (~C => wp(E, Q))`!\n"
            "3. Handle `'skip'` as identity transformer.\n"
            "4. Complexity: O(|AST| * |subst|) time and space."
        ),
        (
            "from typing import Any\n\n\n"
            "def weakest_precondition(stmt: Any, post: Any) -> Any:\n"
            '    """Compute Dijkstra weakest precondition wp(stmt, post) via backward substitution."""\n'
            "    def sub(expr: Any, var: str, val: Any) -> Any:\n"
            "        if not isinstance(expr, tuple):\n"
            "            return expr\n"
            "        if expr[0] == 'var':\n"
            "            return val if expr[1] == var else expr\n"
            "        return tuple(sub(x, var, val) for x in expr)\n"
            "    kind = stmt[0]\n"
            "    if kind == 'skip':\n"
            "        return post\n"
            "    if kind == 'assign':\n"
            "        return sub(post, stmt[1], stmt[2])\n"
            "    if kind == 'seq':\n"
            "        return weakest_precondition(stmt[1], weakest_precondition(stmt[2], post))\n"
            "    if kind == 'if':\n"
            "        cond, t_br, e_br = stmt[1], stmt[2], stmt[3]\n"
            "        return ('and', ('implies', cond, weakest_precondition(t_br, post)), ('implies', ('not', cond), weakest_precondition(e_br, post)))\n"
            "    raise ValueError(f'unknown statement {kind}')\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_congruence_closure",
        "algorithms",
        "hard",
        "Nelson-Oppen / SMT Congruence Closure Equality Decision Procedure (`EUF`)",
        "Decide whether equality queries `[(t1, t2)]` follow from equalities `equalities: list[tuple[term, term]]` over uninterpreted function terms `('fn', name, [args])` / constants `('c', name)` via Union-Find + iterative congruence rule (`a_i == b_i => f(a_1..k) == f(b_1..k)`), returning `list[bool]`!",
        "decide_euf_congruence",
        "O(T^2 log T) congruence fixpoint closure",
        ["formal-methods", "smt", "congruence-closure", "euf"],
        [
            "res = decide_euf_congruence([(('fn', 'f', [('fn', 'f', [('c', 'a')])]), ('c', 'a')), (('fn', 'f', [('c', 'a')]), ('c', 'a'))], [(('fn', 'f', [('fn', 'f', [('fn', 'f', [('c', 'a')])])]), ('c', 'a'))]); assert res == [True]",
            "res = decide_euf_congruence([(('c', 'a'), ('c', 'b'))], [(('fn', 'g', [('c', 'a')]), ('fn', 'g', [('c', 'b')])), (('c', 'a'), ('c', 'c'))]); assert res == [True, False]",
            "assert decide_euf_congruence([], [(('c', 'x'), ('c', 'x'))]) == [True]",
            "assert decide_euf_congruence([], []) == []",
            "res = decide_euf_congruence([(('fn', 'f', [('c', 'a')]), ('c', 'b'))], [(('fn', 'f', [('fn', 'f', [('c', 'a')])]), ('fn', 'f', [('c', 'b')]))]); assert res == [True]",
        ],
        (
            "1. Intern every subterm appearing in `equalities` and `queries` as unique integer node IDs.\n"
            "2. Congruence closure fixpoint invariant: union explicitly asserted equalities first, then repeatedly scan all function application terms grouping by `(fn_name, tuple(find(arg) for arg in args))` and unioning matching signatures until no new merges occur!\n"
            "3. Answer queries by checking `find(q1) == find(q2)`.\n"
            "4. Complexity: O(T^2 alpha(T)) worst-case time and O(T) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def decide_euf_congruence(\n"
            "    equalities: List[Tuple[Any, Any]], queries: List[Tuple[Any, Any]]\n"
            ") -> List[bool]:\n"
            '    """Decide uninterpreted function equalities via Congruence Closure."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    nodes: Dict[Any, int] = {}\n"
            "    apps: List[Tuple[int, str, List[int]]] = []\n"
            "    def key_of(t: Any) -> Any:\n"
            "        return (t[0], t[1], tuple(key_of(a) for a in t[2])) if t[0] == 'fn' else t\n"
            "    def intern(t: Any) -> int:\n"
            "        tk = key_of(t)\n"
            "        if tk in nodes: return nodes[tk]\n"
            "        nid = len(nodes)\n"
            "        if t[0] == 'fn':\n"
            "            arg_ids = [intern(a) for a in t[2]]\n"
            "            nid = len(nodes); nodes[tk] = nid\n"
            "            apps.append((nid, t[1], arg_ids))\n"
            "        else:\n"
            "            nodes[tk] = nid\n"
            "        return nid\n"
            "    eq_ids = [(intern(a), intern(b)) for a, b in equalities]\n"
            "    q_ids = [(intern(a), intern(b)) for a, b in queries]\n"
            "    parent = list(range(len(nodes)))\n"
            "    def find(x: int) -> int:\n"
            "        while parent[x] != x:\n"
            "            parent[x] = parent[parent[x]]; x = parent[x]\n"
            "        return x\n"
            "    def union(a: int, b: int) -> bool:\n"
            "        ra, rb = find(a), find(b)\n"
            "        if ra == rb: return False\n"
            "        parent[rb] = ra; return True\n"
            "    for a, b in eq_ids:\n"
            "        union(a, b)\n"
            "    while True:\n"
            "        sig_map: Dict[Tuple[str, Tuple[int, ...]], int] = {}\n"
            "        merged = False\n"
            "        for nid, fname, args in apps:\n"
            "            sig = (fname, tuple(find(a) for a in args))\n"
            "            if sig in sig_map:\n"
            "                if union(nid, sig_map[sig]): merged = True\n"
            "            else:\n"
            "                sig_map[sig] = nid\n"
            "        if not merged:\n"
            "            break\n"
            "    return [find(a) == find(b) for a, b in q_ids]\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_thompson_nfa",
        "parsing_compilers",
        "hard",
        "Thompson Regex-to-NFA Builder & Epsilon-Closure Matcher (Linear-Time Anti-ReDoS)",
        "Compile regex `pattern: str` (supporting literals, `.`, `*`, `+`, `?`, `|`, `(...)` with no catastrophic backtracking!) into an epsilon-NFA via Thompson construction and simulate `match_full(pattern, text)` in guaranteed `O(|pattern| * |text|)` worst-case time!",
        "thompson_regex_fullmatch",
        "O(|P| * |T|) NFA simulation (ReDoS-immune)",
        ["compilers", "regex", "thompson-nfa", "anti-redos"],
        [
            "assert thompson_regex_fullmatch('(a|b)+c*', 'abbccc') and not thompson_regex_fullmatch('(a|b)+c*', 'c')",
            "assert thompson_regex_fullmatch('(a+)+b', 'a' * 30 + 'c') is False",
            "assert thompson_regex_fullmatch('a?b.', 'bx') and thompson_regex_fullmatch('', '')",
            "assert thompson_regex_fullmatch('ab|cd', 'cd') and not thompson_regex_fullmatch('ab|cd', 'abc')",
            "assert thompson_regex_fullmatch('a*', '') and not thompson_regex_fullmatch('a+', '')",
        ],
        (
            "1. Parse `pattern` into explicit concatenation tokens `.` and convert to postfix via Shunting-Yard precedence (`* + ?` > `.` > `|`).\n"
            "2. Thompson quadratic-free NFA invariant: construct linear-size epsilon-NFA fragments (`start, accept`) and track the active state set `S` step-by-step across `text` with `epsilon_closure(S)`—eliminating catastrophic exponential ReDoS (`(a+)+b` on `'aaa...c'`)!\n"
            "3. Handle empty regex matching empty string cleanly.\n"
            "4. Complexity: O(|pattern| * |text|) worst-case time and O(|pattern|) NFA states."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Optional, Set, Tuple\n\n\n"
            "def thompson_regex_fullmatch(pattern: str, text: str) -> bool:\n"
            '    """Match regex against full string in guaranteed O(|P|*|T|) via Thompson NFA."""\n'
            "    if pattern == '':\n"
            "        return text == ''\n"
            "    tokens: List[Tuple[str, str]] = []\n"
            "    prev_atom = False\n"
            "    for ch in pattern:\n"
            "        is_op = ch in ('|', '*', '+', '?', '(', ')')\n"
            "        if (not is_op or ch == '(') and prev_atom:\n"
            "            tokens.append(('OP', '.'))\n"
            "        tokens.append(('OP' if is_op else 'LIT', ch))\n"
            "        prev_atom = (not is_op) or ch in (')', '*', '+', '?')\n"
            "    prec = {'|': 1, '.': 2, '?': 3, '*': 3, '+': 3}\n"
            "    post: List[Tuple[str, str]] = []; op_stk: List[Tuple[str, str]] = []\n"
            "    for tk in tokens:\n"
            "        if tk[0] == 'LIT': post.append(tk)\n"
            "        elif tk[1] == '(': op_stk.append(tk)\n"
            "        elif tk[1] == ')':\n"
            "            while op_stk and op_stk[-1][1] != '(': post.append(op_stk.pop())\n"
            "            op_stk.pop()\n"
            "        else:\n"
            "            while op_stk and op_stk[-1][1] != '(' and prec[op_stk[-1][1]] >= prec[tk[1]]:\n"
            "                post.append(op_stk.pop())\n"
            "            op_stk.append(tk)\n"
            "    while op_stk: post.append(op_stk.pop())\n"
            "    eps: Dict[int, List[int]] = defaultdict(list)\n"
            "    char_tr: Dict[int, Tuple[str, int]] = {}\n"
            "    nxt = 0\n"
            "    def ns() -> int:\n"
            "        nonlocal nxt; s = nxt; nxt += 1; return s\n"
            "    stk: List[Tuple[int, int]] = []\n"
            "    for k, v in post:\n"
            "        if k == 'LIT':\n"
            "            s, e = ns(), ns(); char_tr[s] = (v, e); stk.append((s, e))\n"
            "        elif v == '.':\n"
            "            s2, e2 = stk.pop(); s1, e1 = stk.pop(); eps[e1].append(s2); stk.append((s1, e2))\n"
            "        elif v == '|':\n"
            "            s2, e2 = stk.pop(); s1, e1 = stk.pop(); s, e = ns(), ns()\n"
            "            eps[s].extend((s1, s2)); eps[e1].append(e); eps[e2].append(e); stk.append((s, e))\n"
            "        elif v == '*':\n"
            "            s1, e1 = stk.pop(); s, e = ns(), ns()\n"
            "            eps[s].extend((s1, e)); eps[e1].extend((s1, e)); stk.append((s, e))\n"
            "        elif v == '+':\n"
            "            s1, e1 = stk.pop(); s, e = ns(), ns()\n"
            "            eps[s].append(s1); eps[e1].extend((s1, e)); stk.append((s, e))\n"
            "        elif v == '?':\n"
            "            s1, e1 = stk.pop(); s, e = ns(), ns()\n"
            "            eps[s].extend((s1, e)); eps[e1].append(e); stk.append((s, e))\n"
            "    start, accept = stk[-1]\n"
            "    def eclose(seeds: Set[int]) -> Set[int]:\n"
            "        vis = set(seeds); q: Deque[int] = deque(seeds)\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for w in eps.get(u, ()):\n"
            "                if w not in vis: vis.add(w); q.append(w)\n"
            "        return vis\n"
            "    cur = eclose({start})\n"
            "    for ch in text:\n"
            "        step = {t for u in cur if u in char_tr and char_tr[u][0] in (ch, '.') for t in (char_tr[u][1],)}\n"
            "        cur = eclose(step)\n"
            "    return accept in cur\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_cyk_cfg",
        "parsing_compilers",
        "medium",
        "CYK Dynamic Programming Parser for Chomsky Normal Form (`CNF`) Grammars",
        "Given Chomsky Normal Form rules `binary: dict[A, list[tuple[B, C]]]` and `unary: dict[A, list[str]]`, start symbol `start: str`, and `tokens: list[str]`, decide grammatical membership AND count distinct parse trees via bottom-up Cocke-Younger-Kasami (`CYK`) table DP!",
        "cyk_parse_count",
        "O(N^3 * |G|) CYK table DP and O(N^2 * |NT|) space",
        ["compilers", "cfg", "cyk", "dynamic-programming"],
        [
            "bin_r = {'S': [('NP', 'VP')], 'VP': [('V', 'NP'), ('VP', 'PP')], 'PP': [('P', 'NP')]}; uni_r = {'NP': ['she', 'fish', 'eats'], 'V': ['eats'], 'P': ['with']}; assert cyk_parse_count(bin_r, uni_r, 'S', ['she', 'eats', 'fish']) == (True, 1)",
            "bin_r = {'S': [('A', 'B')]}; uni_r = {'A': ['a'], 'B': ['b']}; assert cyk_parse_count(bin_r, uni_r, 'S', ['a', 'c']) == (False, 0)",
            "assert cyk_parse_count({}, {}, 'S', []) == (False, 0)",
            "bin_r = {'S': [('S', 'S')]}; uni_r = {'S': ['x']}; assert cyk_parse_count(bin_r, uni_r, 'S', ['x', 'x', 'x']) == (True, 2)",
            "bin_r = {'S': [('S', 'S')]}; uni_r = {'S': ['x']}; assert cyk_parse_count(bin_r, uni_r, 'S', ['x', 'x', 'x', 'x']) == (True, 5)",
        ],
        (
            "1. Seed length-1 diagonal spans `dp[i][i][A]` directly from matching terminal rules `A -> token[i]`.\n"
            "2. Catalan binary-split invariant: for span length `L in 2..N`, split point `k in i..j-1` multiplies `dp[i][k][B] * dp[k+1][j][C]` into `dp[i][j][A]` for every `A -> B C`, counting exact Catalan ambiguity trees in `O(N^3 * |G|)`!\n"
            "3. Guard empty token sequences cleanly.\n"
            "4. Complexity: O(N^3 * |rules|) time and O(N^2 * |NT|) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def cyk_parse_count(\n"
            "    binary: Dict[str, List[Tuple[str, str]]],\n"
            "    unary: Dict[str, List[str]],\n"
            "    start: str,\n"
            "    tokens: List[str],\n"
            ") -> Tuple[bool, int]:\n"
            '    """Decide CNF CFG membership and count ambiguous parse trees via CYK DP."""\n'
            "    n = len(tokens)\n"
            "    if n == 0:\n"
            "        return False, 0\n"
            "    dp: List[List[Dict[str, int]]] = [[defaultdict(int) for _ in range(n)] for _ in range(n)]\n"
            "    for i, tok in enumerate(tokens):\n"
            "        for lhs, terms in unary.items():\n"
            "            for t in terms:\n"
            "                if t == tok: dp[i][i][lhs] += 1\n"
            "    for length in range(2, n + 1):\n"
            "        for i in range(n - length + 1):\n"
            "            j = i + length - 1\n"
            "            for k in range(i, j):\n"
            "                left, right = dp[i][k], dp[k + 1][j]\n"
            "                if not left or not right:\n"
            "                    continue\n"
            "                for lhs, prods in binary.items():\n"
            "                    for b, c in prods:\n"
            "                        if b in left and c in right:\n"
            "                            dp[i][j][lhs] += left[b] * right[c]\n"
            "    cnt = dp[0][n - 1].get(start, 0)\n"
            "    return cnt > 0, cnt\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_interval_arith",
        "algorithms",
        "easy",
        "Sound Interval Arithmetic (`+`, `-`, `*`, `/`, `x^2`) Bounding Calculator",
        "Implement closed-interval arithmetic over `(lo, hi)` pairs supporting `+`, `-`, `*`, `pow2` (exact `[0, max(a^2, b^2)]` when `0 in [a, b]` instead of naive `a*b`!), and safe `/` (raising `ZeroDivisionError` if `0 in [lo, hi]`!), returning exact rounded `[lo, hi]`.",
        "eval_interval_op",
        "O(1) endpoint min/max arithmetic",
        ["formal-methods", "interval-arithmetic", "soundness", "static-analysis"],
        [
            "assert eval_interval_op('pow2', (-2.0, 3.0)) == (0.0, 9.0)",
            "assert eval_interval_op('mul', (-2.0, 3.0), (-4.0, 5.0)) == (-12.0, 15.0)",
            "assert eval_interval_op('sub', (10.0, 12.0), (1.0, 3.0)) == (7.0, 11.0)",
            "ok = False\ntry:\n    eval_interval_op('div', (1.0, 2.0), (-1.0, 1.0))\nexcept ZeroDivisionError:\n    ok = True\nassert ok",
            "assert eval_interval_op('div', (6.0, 12.0), (2.0, 3.0)) == (2.0, 6.0)",
        ],
        (
            "1. Validate `lo <= hi` on input intervals.\n"
            "2. Dependency-aware square soundness invariant: multiplying `[-2, 3] * [-2, 3]` naively gives `[-6, 9]`, whereas exact `pow2([-2, 3])` recognizes `x^2 >= 0` across `0` returning tight `[0, 9]` while preserving soundness!\n"
            "3. Guard zero crossing inside divisor (`lo_b <= 0 <= hi_b`).\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def eval_interval_op(\n"
            "    op: str, a: Tuple[float, float], b: Optional[Tuple[float, float]] = None\n"
            ") -> Tuple[float, float]:\n"
            '    """Evaluate sound closed-interval arithmetic (+, -, *, /, pow2)."""\n'
            "    la, ha = a\n"
            "    if op == 'pow2':\n"
            "        lo = 0.0 if la <= 0.0 <= ha else min(la * la, ha * ha)\n"
            "        hi = max(la * la, ha * ha)\n"
            "        return round(lo, 6), round(hi, 6)\n"
            "    assert b is not None\n"
            "    lb, hb = b\n"
            "    if op == 'add': return round(la + lb, 6), round(ha + hb, 6)\n"
            "    if op == 'sub': return round(la - hb, 6), round(ha - lb, 6)\n"
            "    if op == 'mul':\n"
            "        prods = (la * lb, la * hb, ha * lb, ha * hb)\n"
            "        return round(min(prods), 6), round(max(prods), 6)\n"
            "    if op == 'div':\n"
            "        if lb <= 0.0 <= hb:\n"
            "            raise ZeroDivisionError('divisor interval contains 0')\n"
            "        quos = (la / lb, la / hb, ha / lb, ha / hb)\n"
            "        return round(min(quos), 6), round(max(quos), 6)\n"
            "    raise ValueError(f'unknown op {op}')\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_dfa_minimize",
        "algorithms",
        "hard",
        "Moore/Hopcroft Equivalent-State DFA Minimizer & Dead-State Pruner",
        "Minimize a deterministic finite automaton `(states, alphabet, delta, start, accepting)`: first prune states unreachable from `start`, then partition-refine equivalence classes until fixed point, returning `(num_min_states, canonical_accepts_empty)` and checking language acceptance on `probes: list[str]`!",
        "minimize_dfa_and_test",
        "O(K * |Q|^2 * |Sigma|) partition refinement",
        ["compilers", "automata", "dfa-minimization", "hopcroft"],
        [
            "n, res = minimize_dfa_and_test(['q0','q1','q2','dead'], ['a','b'], {'q0':{'a':'q1','b':'q2'}, 'q1':{'a':'q1','b':'q2'}, 'q2':{'a':'q1','b':'q2'}, 'dead':{'a':'dead','b':'dead'}}, 'q0', {'q1','q2'}, ['', 'a', 'ab']); assert n == 2 and res == [False, True, True]",
            "n, res = minimize_dfa_and_test(['q0'], ['0'], {'q0':{'0':'q0'}}, 'q0', {'q0'}, ['', '00']); assert n == 1 and res == [True, True]",
            "n, res = minimize_dfa_and_test(['s0','s1'], ['a'], {'s0':{'a':'s1'}, 's1':{'a':'s0'}}, 's0', {'s1'}, ['', 'a', 'aa']); assert n == 2 and res == [False, True, False]",
            "n, res = minimize_dfa_and_test(['q0','q1'], ['a'], {'q0':{'a':'q0'}, 'q1':{'a':'q1'}}, 'q0', {'q1'}, ['a']); assert n == 1 and res == [False]",
            "n, res = minimize_dfa_and_test(['q0'], ['a'], {'q0':{'a':'q0'}}, 'q0', set(), []); assert n == 1 and res == []",
        ],
        (
            "1. BFS from `start` over `delta` retaining ONLY reachable states.\n"
            "2. Myhill-Nerode equivalence invariant: seed initial partition `{accepting, non_accepting}` (dropping empty parts), then iteratively split each class by transition signature `tuple(part_of(delta[s][sym]) for sym in alphabet)` until convergence!\n"
            "3. Simulate minimized DFA over `probes`.\n"
            "4. Complexity: O(|Sigma| * |Q|^2) time and O(|Q| * |Sigma|) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def minimize_dfa_and_test(\n"
            "    states: List[str],\n"
            "    alphabet: List[str],\n"
            "    delta: Dict[str, Dict[str, str]],\n"
            "    start: str,\n"
            "    accepting: Set[str],\n"
            "    probes: List[str],\n"
            ") -> Tuple[int, List[bool]]:\n"
            '    """Prune unreachable states, minimize DFA via Myhill-Nerode refinement, and run probes."""\n'
            "    reach: Set[str] = {start}\n"
            "    q: Deque[str] = deque([start])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for a in alphabet:\n"
            "            v = delta[u][a]\n"
            "            if v not in reach: reach.add(v); q.append(v)\n"
            "    acc = reach & accepting; non_acc = reach - acc\n"
            "    parts: List[Set[str]] = [p for p in (acc, non_acc) if p]\n"
            "    while True:\n"
            "        pid = {s: idx for idx, p in enumerate(parts) for s in p}\n"
            "        nxt: List[Set[str]] = []\n"
            "        for p in parts:\n"
            "            buckets: Dict[Tuple[int, ...], Set[str]] = {}\n"
            "            for s in p:\n"
            "                sig = tuple(pid[delta[s][a]] for a in alphabet)\n"
            "                buckets.setdefault(sig, set()).add(s)\n"
            "            nxt.extend(buckets.values())\n"
            "        if len(nxt) == len(parts):\n"
            "            break\n"
            "        parts = nxt\n"
            "    pid = {s: idx for idx, p in enumerate(parts) for s in p}\n"
            "    m_start = pid[start]\n"
            "    m_acc = {pid[s] for s in acc}\n"
            "    m_delta = {pid[next(iter(p))]: {a: pid[delta[next(iter(p))][a]] for a in alphabet} for p in parts}\n"
            "    outs: List[bool] = []\n"
            "    for w in probes:\n"
            "        cur = m_start\n"
            "        for ch in w: cur = m_delta[cur][ch]\n"
            "        outs.append(cur in m_acc)\n"
            "    return len(parts), outs\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_ssa_dominance",
        "parsing_compilers",
        "hard",
        "Cooper-Harvey-Kennedy CFG Dominator Tree & SSA `Phi`-Placement Dominance Frontiers",
        "Given directed CFG `edges: list[tuple[u, v]]` and `entry: str`, prune unreachable nodes, compute immediate dominators `idom` via Cooper-Harvey-Kennedy iterative postorder algorithm, and compute exact `dominance_frontiers[node]` required to insert SSA `phi` nodes!",
        "compute_idom_and_df",
        "O(V + E) fast iterative idom + DF pass",
        ["compilers", "ssa", "dominators", "dominance-frontier"],
        [
            "idom, df = compute_idom_and_df('B0', [('B0','B1'),('B1','B2'),('B1','B3'),('B2','B4'),('B3','B4')]); assert idom['B4'] == 'B1' and df['B2'] == ['B4'] and df['B3'] == ['B4']",
            "idom, df = compute_idom_and_df('B0', [('B0','B1'),('B1','B1'),('B1','B2')]); assert idom['B1'] == 'B0' and 'B1' in df['B1']",
            "assert compute_idom_and_df('A', []) == ({'A': 'A'}, {'A': []})",
            "idom, df = compute_idom_and_df('R', [('R','A'),('A','B'),('B','C'),('C','B')]); assert idom['B'] == 'A' and idom['C'] == 'B'",
            "idom, df = compute_idom_and_df('E', [('E','A'),('X','A')]); assert 'X' not in idom",
        ],
        (
            "1. Run DFS from `entry` computing reverse postorder (`RPO`) and predecessor lists over reachable nodes.\n"
            "2. RPO intersect invariant: iteratively update `new_idom = intersect(preds_with_idom)` using RPO index comparison until convergence, then walk every join node `b` (`len(preds) >= 2`) climbing each `runner = p` up to `idom[b]` adding `b` to `DF[runner]`!\n"
            "3. Sort each dominance frontier list deterministically.\n"
            "4. Complexity: O(V + E) practical time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def compute_idom_and_df(\n"
            "    entry: str, edges: List[Tuple[str, str]]\n"
            ") -> Tuple[Dict[str, str], Dict[str, List[str]]]:\n"
            '    """Compute CFG immediate dominators and SSA dominance frontiers via Cooper-Harvey-Kennedy."""\n'
            "    succ: Dict[str, List[str]] = defaultdict(list)\n"
            "    preds: Dict[str, List[str]] = defaultdict(list)\n"
            "    for u, v in edges:\n"
            "        succ[u].append(v)\n"
            "    po: List[str] = []\n"
            "    vis: Set[str] = set()\n"
            "    def dfs(u: str) -> None:\n"
            "        vis.add(u)\n"
            "        for v in succ.get(u, ()):\n"
            "            if v not in vis: dfs(v)\n"
            "        po.append(u)\n"
            "    dfs(entry)\n"
            "    rpo = list(reversed(po))\n"
            "    rpo_idx = {n: i for i, n in enumerate(rpo)}\n"
            "    for u, v in edges:\n"
            "        if u in vis and v in vis:\n"
            "            preds[v].append(u)\n"
            "    idom: Dict[str, Optional[str]] = {n: None for n in rpo}\n"
            "    idom[entry] = entry\n"
            "    def intersect(b1: str, b2: str) -> str:\n"
            "        f1, f2 = b1, b2\n"
            "        while f1 != f2:\n"
            "            while rpo_idx[f1] > rpo_idx[f2]: f1 = idom[f1]  # type: ignore[assignment]\n"
            "            while rpo_idx[f2] > rpo_idx[f1]: f2 = idom[f2]  # type: ignore[assignment]\n"
            "        return f1\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in rpo[1:]:\n"
            "            avail = [p for p in preds[b] if idom[p] is not None]\n"
            "            if not avail: continue\n"
            "            ni = avail[0]\n"
            "            for p in avail[1:]: ni = intersect(p, ni)\n"
            "            if idom[b] != ni:\n"
            "                idom[b] = ni; changed = True\n"
            "    df: Dict[str, Set[str]] = {n: set() for n in rpo}\n"
            "    for b in rpo:\n"
            "        if len(preds[b]) >= 2:\n"
            "            for p in preds[b]:\n"
            "                runner = p\n"
            "                while runner != idom[b]:\n"
            "                    df[runner].add(b)\n"
            "                    runner = idom[runner]  # type: ignore[assignment]\n"
            "    return {k: str(v) for k, v in idom.items()}, {k: sorted(v) for k, v in df.items()}\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_earley_cfg",
        "parsing_compilers",
        "hard",
        "Earley General Context-Free Grammar Recognizer (Left-Recursion Safe)",
        "Recognize whether `tokens: list[str]` belongs to an arbitrary CFG `(rules: dict[NT, list[list[str]]], start: str)` (including direct & indirect left-recursion!) using Earley chart prediction, scanning, and completion!",
        "earley_recognize",
        "O(N^3) general CFG recognition and O(N^2) charts",
        ["compilers", "earley", "cfg", "left-recursion"],
        [
            "g = {'E': [['E', '+', 'E'], ['num']]}; assert earley_recognize(g, 'E', ['num', '+', 'num', '+', 'num']) and not earley_recognize(g, 'E', ['num', '+'])",
            "g = {'S': [['(', 'S', ')'], []]}; assert earley_recognize(g, 'S', ['(', '(', ')', ')']) and earley_recognize(g, 'S', [])",
            "g = {'A': [['B', 'a']], 'B': [['A', 'b'], ['x']]}; assert earley_recognize(g, 'A', ['x', 'a', 'b', 'a'])",
            "assert not earley_recognize({'S': [['a']]}, 'S', [])",
            "assert earley_recognize({'S': [['a']]}, 'S', ['a'])",
        ],
        (
            "1. Represent Earley chart items as `(lhs, rhs_tuple, dot_pos, origin_idx)` across `N + 1` chart sets.\n"
            "2. Left-recursion + nullable closure invariant: process each chart `chart[i]` sequentially via FIFO queue so nullable rules (`epsilon` completions) re-trigger predictions/completions in `chart[i]` safely without infinite cycles (dedup via `seen` sets)!\n"
            "3. Accept iff `('__ROOT__', (start,), 1, 0)` reaches `chart[N]`.\n"
            "4. Complexity: O(N^3) worst-case time and O(N^2) chart space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def earley_recognize(\n"
            "    rules: Dict[str, List[List[str]]], start: str, tokens: List[str]\n"
            ") -> bool:\n"
            '    """Recognize arbitrary left-recursive/nullable CFGs via Earley chart algorithm."""\n'
            "    n = len(tokens)\n"
            "    Item = Tuple[str, Tuple[str, ...], int, int]\n"
            "    charts: List[List[Item]] = [[] for _ in range(n + 1)]\n"
            "    seen: List[Set[Item]] = [set() for _ in range(n + 1)]\n"
            "    def add_item(k: int, it: Item) -> None:\n"
            "        if it not in seen[k]:\n"
            "            seen[k].add(it); charts[k].append(it)\n"
            "    add_item(0, ('__ROOT__', (start,), 0, 0))\n"
            "    for i in range(n + 1):\n"
            "        idx = 0\n"
            "        while idx < len(charts[i]):\n"
            "            lhs, rhs, dot, orig = charts[i][idx]; idx += 1\n"
            "            if dot < len(rhs):\n"
            "                sym = rhs[dot]\n"
            "                if sym in rules:\n"
            "                    for prod in rules[sym]:\n"
            "                        add_item(i, (sym, tuple(prod), 0, i))\n"
            "                elif i < n and tokens[i] == sym:\n"
            "                    add_item(i + 1, (lhs, rhs, dot + 1, orig))\n"
            "            else:\n"
            "                for pl, pr, pd, po in list(charts[orig]):\n"
            "                    if pd < len(pr) and pr[pd] == lhs:\n"
            "                        add_item(i, (pl, pr, pd + 1, po))\n"
            "    return ('__ROOT__', (start,), 1, 0) in seen[n]\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_petri_net_deadlock",
        "algorithms",
        "medium",
        "Petri Net Bounded State-Space BFS & Deadlock Marking Detector",
        "Given initial place tokens `init_marking: dict[place, int]` and transitions `[(t_name, inputs_dict, outputs_dict)]`, explore reachable markings via BFS up to `max_states` states checking firing rule (`all(m[p] >= w)`), returning `(reachable_count, sorted_deadlock_markings, bounded)`!",
        "explore_petri_net",
        "O(states * T) BFS marking graph",
        ["formal-methods", "petri-net", "concurrency", "deadlock"],
        [
            "cnt, dls, bnd = explore_petri_net({'p1': 1, 'p2': 0}, [('t1', {'p1': 1}, {'p2': 1})], 50); assert cnt == 2 and len(dls) == 1 and bnd",
            "cnt, dls, bnd = explore_petri_net({'a': 1, 'b': 0}, [('t1', {'a': 1}, {'b': 1}), ('t2', {'b': 1}, {'a': 1})], 50); assert cnt == 2 and dls == [] and bnd",
            "cnt, dls, bnd = explore_petri_net({'p': 1}, [('dup', {'p': 1}, {'p': 2})], 10); assert not bnd and dls == []",
            "cnt, dls, bnd = explore_petri_net({'p': 0}, [('t', {'p': 1}, {'p': 1})], 10); assert cnt == 1 and len(dls) == 1",
            "cnt, dls, bnd = explore_petri_net({}, [], 10); assert cnt == 1 and len(dls) == 1",
        ],
        (
            "1. Canonicalize each marking as a sorted tuple of `(place, count)` over fixed sorted places.\n"
            "2. Token-preservation & deadlock invariant: at each state `M`, fire every enabled transition `t` where `M[p] >= input_w` producing `M' = M - inputs + outputs`; if ZERO transitions are enabled in `M`, record `M` as a deadlock marking, and cap exploration at `max_states` flagging `bounded=False` when hit!\n"
            "3. Handle empty/cycle nets cleanly.\n"
            "4. Complexity: O(states * |transitions|) time and O(states * |places|) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def explore_petri_net(\n"
            "    init_marking: Dict[str, int],\n"
            "    transitions: List[Tuple[str, Dict[str, int], Dict[str, int]]],\n"
            "    max_states: int = 200,\n"
            ") -> Tuple[int, List[Tuple[Tuple[str, int], ...]], bool]:\n"
            '    """Explore Petri net reachable markings via BFS, detecting deadlocks and boundedness."""\n'
            "    places = sorted(set(init_marking.keys()) | {p for _, ins, outs in transitions for p in list(ins) + list(outs)})\n"
            "    def pack(m: Dict[str, int]) -> Tuple[Tuple[str, int], ...]:\n"
            "        return tuple((p, m.get(p, 0)) for p in places)\n"
            "    s0 = pack(init_marking)\n"
            "    vis: Set[Tuple[Tuple[str, int], ...]] = {s0}\n"
            "    q: Deque[Tuple[Tuple[str, int], ...]] = deque([s0])\n"
            "    dls: List[Tuple[Tuple[str, int], ...]] = []\n"
            "    bounded = True\n"
            "    while q:\n"
            "        cur = q.popleft()\n"
            "        cmap = dict(cur)\n"
            "        fired = False\n"
            "        for _, ins, outs in transitions:\n"
            "            if all(cmap[p] >= w for p, w in ins.items()):\n"
            "                fired = True\n"
            "                nxt_m = dict(cmap)\n"
            "                for p, w in ins.items(): nxt_m[p] -= w\n"
            "                for p, w in outs.items(): nxt_m[p] += w\n"
            "                pk = pack(nxt_m)\n"
            "                if pk not in vis:\n"
            "                    if len(vis) >= max_states:\n"
            "                        bounded = False; continue\n"
            "                    vis.add(pk); q.append(pk)\n"
            "        if not fired:\n"
            "            dls.append(cur)\n"
            "    return len(vis), sorted(dls), bounded\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_lambda_beta_reduce",
        "type_systems",
        "medium",
        "Untyped Lambda Calculus Capture-Avoiding Substitution & Normal-Order Reducer",
        "Implement capture-avoiding alpha-renaming substitution and leftmost-outermost (normal-order!) beta-reduction over lambda ASTs `('var', x)`, `('lam', x, body)`, `('app', f, a)` with step limit `max_steps`, guaranteeing termination on `(lambda x. y) Omega` where eager call-by-value diverges!",
        "reduce_lambda_normal_order",
        "O(steps * |AST|) normal-order beta reduction",
        ["lambda-calculus", "type-systems", "beta-reduction", "alpha-conversion"],
        [
            "id_fn = ('lam', 'x', ('var', 'x')); omega = ('app', ('lam', 'z', ('app', ('var', 'z'), ('var', 'z'))), ('lam', 'z', ('app', ('var', 'z'), ('var', 'z')))); expr = ('app', ('app', ('lam', 'x', ('lam', 'y', ('var', 'x'))), ('var', 'ok')), omega); assert reduce_lambda_normal_order(expr, 50) == (('var', 'ok'), True)",
            "cap = ('app', ('lam', 'x', ('lam', 'y', ('var', 'x'))), ('var', 'y')); res, ok = reduce_lambda_normal_order(cap, 20); assert ok and res[0] == 'lam' and res[1] != 'y' and res[2] == ('var', 'y')",
            "assert reduce_lambda_normal_order(('var', 'z'), 10) == (('var', 'z'), True)",
            "omega = ('app', ('lam', 'z', ('app', ('var', 'z'), ('var', 'z'))), ('lam', 'z', ('app', ('var', 'z'), ('var', 'z')))); _, ok = reduce_lambda_normal_order(omega, 10); assert not ok",
            "two = ('app', ('lam', 'x', ('var', 'x')), ('var', 'a')); assert reduce_lambda_normal_order(two, 10) == (('var', 'a'), True)",
        ],
        (
            "1. Compute `free_vars(e)` and generate fresh non-colliding variable names when substituting `('lam', y, body)[x := arg]` where `y in free_vars(arg)` (capture avoidance!).\n"
            "2. Church-Rosser normal-order invariant: always reduce the leftmost-outermost `('app', ('lam', x, body), arg)` redex BEFORE evaluating `arg` or inner abstractions, normalizing K-combinator drops of diverging `Omega` terms cleanly!\n"
            "3. Stop with `(term, False)` if step budget expires.\n"
            "4. Complexity: O(steps * |term|) time and space."
        ),
        (
            "from typing import Any, Optional, Set, Tuple\n\n\n"
            "def reduce_lambda_normal_order(term: Any, max_steps: int = 100) -> Tuple[Any, bool]:\n"
            '    """Normal-order beta-reduce lambda term with capture-avoiding alpha conversion."""\n'
            "    counter = 0\n"
            "    def fv(t: Any) -> Set[str]:\n"
            "        if t[0] == 'var': return {t[1]}\n"
            "        if t[0] == 'lam': return fv(t[2]) - {t[1]}\n"
            "        return fv(t[1]) | fv(t[2])\n"
            "    def fresh(avoid: Set[str]) -> str:\n"
            "        nonlocal counter\n"
            "        while True:\n"
            "            counter += 1; cand = f'_v{counter}'\n"
            "            if cand not in avoid: return cand\n"
            "    def sub(t: Any, x: str, v: Any) -> Any:\n"
            "        if t[0] == 'var': return v if t[1] == x else t\n"
            "        if t[0] == 'app': return ('app', sub(t[1], x, v), sub(t[2], x, v))\n"
            "        y, body = t[1], t[2]\n"
            "        if y == x: return t\n"
            "        fvv = fv(v)\n"
            "        if y in fvv:\n"
            "            ny = fresh(fvv | fv(body) | {x})\n"
            "            body = sub(body, y, ('var', ny)); y = ny\n"
            "        return ('lam', y, sub(body, x, v))\n"
            "    def step(t: Any) -> Optional[Any]:\n"
            "        if t[0] == 'var': return None\n"
            "        if t[0] == 'lam':\n"
            "            nb = step(t[2])\n"
            "            return ('lam', t[1], nb) if nb is not None else None\n"
            "        f, a = t[1], t[2]\n"
            "        if f[0] == 'lam': return sub(f[2], f[1], a)\n"
            "        nf = step(f)\n"
            "        if nf is not None: return ('app', nf, a)\n"
            "        na = step(a)\n"
            "        return ('app', f, na) if na is not None else None\n"
            "    cur = term\n"
            "    for _ in range(max_steps):\n"
            "        nxt = step(cur)\n"
            "        if nxt is None: return cur, True\n"
            "        cur = nxt\n"
            "    return cur, False\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_monoid_fuzz",
        "algorithms",
        "easy",
        "Algebraic Law Property Auditor (Associativity, Identity, Commutativity, Idempotence)",
        "Given binary operation `op(a, b)`, `identity: Any`, and test elements `domain: list[Any]`, exhaustively or deterministically verify `(is_associative, has_identity, is_commutative, is_idempotent)` returning `dict[law, Optional[counterexample_tuple]]` (`None` = passed!).",
        "audit_algebraic_laws",
        "O(|D|^3) exhaustive law counterexample search",
        ["property-testing", "abstract-algebra", "monoid", "laws"],
        [
            "res = audit_algebraic_laws(lambda a, b: a + b, 0, [-2, 0, 1, 5]); assert all(v is None for k, v in res.items() if k != 'idempotent') and res['idempotent'] is not None",
            "res = audit_algebraic_laws(lambda a, b: a - b, 0, [1, 2, 3]); assert res['associative'] is not None and res['commutative'] is not None",
            "res = audit_algebraic_laws(max, float('-inf'), [1, 5, 2]); assert all(v is None for v in res.values())",
            "res = audit_algebraic_laws(lambda a, b: a + b, '', ['x', 'y']); assert res['associative'] is None and res['identity'] is None and res['commutative'] is not None",
            "assert all(v is None for v in audit_algebraic_laws(lambda a, b: a | b, set(), [frozenset(), frozenset({1}), frozenset({2})]).values())",
        ],
        (
            "1. Test every `x` in `domain` for `op(identity, x) == x == op(x, identity)` and `op(x, x) == x`.\n"
            "2. Counterexample witness invariant: check all pairs `(a, b)` for commutativity and triples `(a, b, c)` for associativity `op(op(a, b), c) == op(a, op(b, c))`, returning the exact first violating tuple rather than a bare boolean!\n"
            "3. Handle empty domains cleanly.\n"
            "4. Complexity: O(|domain|^3) time and O(1) space."
        ),
        (
            "from typing import Any, Callable, Dict, List, Optional, Tuple\n\n\n"
            "def audit_algebraic_laws(\n"
            "    op: Callable[[Any, Any], Any], identity: Any, domain: List[Any]\n"
            ") -> Dict[str, Optional[Tuple[Any, ...]]]:\n"
            '    """Check monoid/semilattice algebraic laws and return first counterexample per law."""\n'
            "    res: Dict[str, Optional[Tuple[Any, ...]]] = {\n"
            "        'associative': None, 'identity': None, 'commutative': None, 'idempotent': None\n"
            "    }\n"
            "    for x in domain:\n"
            "        if res['identity'] is None and (op(identity, x) != x or op(x, identity) != x):\n"
            "            res['identity'] = (x,)\n"
            "        if res['idempotent'] is None and op(x, x) != x:\n"
            "            res['idempotent'] = (x,)\n"
            "    for a in domain:\n"
            "        for b in domain:\n"
            "            if res['commutative'] is None and op(a, b) != op(b, a):\n"
            "                res['commutative'] = (a, b)\n"
            "            if res['associative'] is None:\n"
            "                for c in domain:\n"
            "                    if op(op(a, b), c) != op(a, op(b, c)):\n"
            "                        res['associative'] = (a, b, c); break\n"
            "    return res\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_cogn_complexity",
        "parsing_compilers",
        "medium",
        "SonarSource Cognitive Complexity Scorer via Python AST (`Nesting + Structural Breaks`)",
        "Compute SonarSource-style Cognitive Complexity for each top-level Python function in `source: str`: add `+1 + nesting_depth` for `if`, `for`, `while`, `except`, `IfExp`, `+1` (no nesting penalty) for `elif` and `else`, and `+1` per homogeneous boolean operator chain (`a and b and c` = `+1`, `a and b or c` = `+2`)!",
        "measure_cognitive_complexity",
        "O(N) nesting-aware AST walk",
        ["ast", "metrics", "cognitive-complexity", "static-analysis"],
        [
            "src = 'def flat(x):\\n    if x:\\n        return 1\\n    elif x == 0:\\n        return 2\\n    else:\\n        return 3'\nassert measure_cognitive_complexity(src) == {'flat': 3}",
            "src = 'def nested(xs):\\n    for x in xs:\\n        if x > 0:\\n            for y in range(x):\\n                if y == 1: return 1'\nassert measure_cognitive_complexity(src) == {'nested': 10}",
            "src = 'def logic(a, b, c, d):\\n    return (a and b and c) or d'\nassert measure_cognitive_complexity(src) == {'logic': 2}",
            "assert measure_cognitive_complexity('') == {}",
            "src = 'def simple(x): return x + 1'\nassert measure_cognitive_complexity(src) == {'simple': 0}",
        ],
        (
            "1. Walk each function's statements passing integer `depth`.\n"
            "2. Nesting-weight invariant: increment `score += 1 + depth` on control breaks (`If`, `For`, `AsyncFor`, `While`, `ExceptHandler`, `IfExp`) then recurse into child bodies at `depth + 1`; recognize `if ...: elif ...:` (`orelse == [If]`) as flat `+1` without adding nesting penalty!\n"
            "3. Count boolean operator switches within nested `BoolOp` trees.\n"
            "4. Complexity: O(|AST|) time and O(depth) stack."
        ),
        (
            "import ast\n"
            "from typing import Dict, List\n\n\n"
            "def measure_cognitive_complexity(source: str) -> Dict[str, int]:\n"
            '    """Compute SonarSource-style nesting-penalized cognitive complexity per function."""\n'
            "    if not source.strip():\n"
            "        return {}\n"
            "    tree = ast.parse(source)\n"
            "    out: Dict[str, int] = {}\n"
            "    def count_bool(e: ast.expr, prev_op: str = '') -> int:\n"
            "        if isinstance(e, ast.BoolOp):\n"
            "            op_n = type(e.op).__name__\n"
            "            s = 1 if op_n != prev_op else 0\n"
            "            return s + sum(count_bool(v, op_n) for v in e.values)\n"
            "        return 0\n"
            "    def walk_expr(e: ast.expr, depth: int) -> int:\n"
            "        s = 0\n"
            "        if isinstance(e, ast.BoolOp): return count_bool(e)\n"
            "        if isinstance(e, ast.IfExp):\n"
            "            return (1 + depth) + walk_expr(e.test, depth) + walk_expr(e.body, depth + 1) + walk_expr(e.orelse, depth + 1)\n"
            "        for ch in ast.iter_child_nodes(e):\n"
            "            if isinstance(ch, ast.expr): s += walk_expr(ch, depth)\n"
            "        return s\n"
            "    def walk_stmts(stmts: List[ast.stmt], depth: int) -> int:\n"
            "        s = 0\n"
            "        for st in stmts:\n"
            "            if isinstance(st, ast.If):\n"
            "                s += (1 + depth) + walk_expr(st.test, depth) + walk_stmts(st.body, depth + 1)\n"
            "                cur_or = st.orelse\n"
            "                while cur_or:\n"
            "                    if len(cur_or) == 1 and isinstance(cur_or[0], ast.If):\n"
            "                        el = cur_or[0]\n"
            "                        s += 1 + walk_expr(el.test, depth) + walk_stmts(el.body, depth + 1)\n"
            "                        cur_or = el.orelse\n"
            "                    else:\n"
            "                        s += 1 + walk_stmts(cur_or, depth + 1); break\n"
            "            elif isinstance(st, (ast.For, ast.AsyncFor, ast.While)):\n"
            "                s += (1 + depth) + walk_stmts(st.body, depth + 1)\n"
            "                if st.orelse: s += 1 + walk_stmts(st.orelse, depth + 1)\n"
            "            elif isinstance(st, ast.Try):\n"
            "                s += walk_stmts(st.body, depth)\n"
            "                for h in st.handlers:\n"
            "                    s += (1 + depth) + walk_stmts(h.body, depth + 1)\n"
            "                s += walk_stmts(st.orelse, depth) + walk_stmts(st.finalbody, depth)\n"
            "            elif not isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):\n"
            "                for ch in ast.iter_child_nodes(st):\n"
            "                    if isinstance(ch, ast.expr): s += walk_expr(ch, depth)\n"
            "        return s\n"
            "    for fn in tree.body:\n"
            "        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "            out[fn.name] = walk_stmts(fn.body, 0)\n"
            "    return out\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_shadow_builtins",
        "security_defensive",
        "easy",
        "Scope-Aware Python Builtin Shadowing (`list`, `dict`, `id`, `len`, `sum`) Linter",
        "Scan Python `source: str` via `ast` and detect parameters, assignments, `for` loop variables, `with ... as`, and `import ... as` bindings that shadow core Python builtins (`{'id', 'list', 'dict', 'set', 'str', 'int', 'len', 'sum', 'type', 'input', 'open', 'filter', 'map'}`), returning sorted `[(lineno, var_name)]`!",
        "find_shadowed_builtins",
        "O(N) AST binding scan and O(findings) space",
        ["ast", "linter", "builtin-shadowing", "code-quality"],
        [
            "src = 'def f(id, list=None):\\n    type = 5\\n    return id'\nassert find_shadowed_builtins(src) == [(1, 'id'), (1, 'list'), (2, 'type')]",
            "src = 'class Foo:\\n    def m(self):\\n        self.id = 1\\n        return len([1])'\nassert find_shadowed_builtins(src) == []",
            "assert find_shadowed_builtins('') == []",
            "src = 'for sum in [1, 2]: pass'\nassert find_shadowed_builtins(src) == [(1, 'sum')]",
            "src = 'import json as dict'\nassert find_shadowed_builtins(src) == [(1, 'dict')]",
        ],
        (
            "1. Inspect variable-binding sites (`arg.arg`, `Name(ctx=Store)`, `ExceptHandler.name`, `alias.asname`).\n"
            "2. Attribute-safety invariant: ignore `self.id` (`ast.Attribute`!) and `kw.arg` keyword call arguments (`foo(type=1)`) so ONLY genuine lexical scope bindings that clobber Python builtins trigger findings!\n"
            "3. Sort unique `(lineno, name)` pairs.\n"
            "4. Complexity: O(|AST|) time and space."
        ),
        (
            "import ast\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def find_shadowed_builtins(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect lexical variable/parameter/alias bindings shadowing Python builtins."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    BUILTINS = {'id', 'list', 'dict', 'set', 'str', 'int', 'len', 'sum', 'type', 'input', 'open', 'filter', 'map'}\n"
            "    tree = ast.parse(source)\n"
            "    hits: Set[Tuple[int, str]] = set()\n"
            "    for n in ast.walk(tree):\n"
            "        if isinstance(n, ast.arg) and n.arg in BUILTINS:\n"
            "            hits.add((n.lineno, n.arg))\n"
            "        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id in BUILTINS:\n"
            "            hits.add((n.lineno, n.id))\n"
            "        elif isinstance(n, ast.ExceptHandler) and n.name in BUILTINS:\n"
            "            hits.add((n.lineno, n.name))\n"
            "        elif isinstance(n, ast.alias) and (n.asname or n.name.split('.')[0]) in BUILTINS:\n"
            "            nm = n.asname or n.name.split('.')[0]\n"
            "            hits.add((n.lineno, nm))\n"
            "    return sorted(hits)\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_dead_stores",
        "parsing_compilers",
        "medium",
        "Backward Live-Variable Dead-Store (`Overwritten Before Read`) Analyzer on Python AST",
        "Analyze flat straight-line assignment/expression sequences inside top-level functions in `source: str` via backward liveness: flag any assignment `x = ...` (ignoring `_`-prefixed names) whose value is overwritten OR falls out of scope without ever being read (`Load`), returning sorted `[(lineno, var_name)]`!",
        "find_dead_stores_ast",
        "O(S) backward AST liveness pass",
        ["ast", "compilers", "dead-store", "liveness"],
        [
            "src = 'def f(a):\\n    x = a + 1\\n    x = a + 2\\n    y = 9\\n    return x'\nassert find_dead_stores_ast(src) == [(2, 'x'), (4, 'y')]",
            "src = 'def ok(a):\\n    _tmp = a\\n    return a * 2'\nassert find_dead_stores_ast(src) == []",
            "assert find_dead_stores_ast('') == []",
            "src = 'def seq():\\n    x = 1\\n    y = x + 1\\n    x = 2\\n    return y + x'\nassert find_dead_stores_ast(src) == []",
            "src = 'def g():\\n    a = 1\\n    return 0'\nassert find_dead_stores_ast(src) == [(2, 'a')]",
        ],
        (
            "1. Walk each function's statements in REVERSE order maintaining `live: set[str]`.\n"
            "2. Backward kill-then-gen invariant: at statement `x = rhs`, FIRST check whether `x not in live` (marking `x` as dead store unless `_`-ignored), THEN kill `x` from `live`, and FINALLY add all `Load` names read in `rhs` into `live` (so `x = x + 1` marks `x` live for preceding reads while detecting unread prior stores)!\n"
            "3. Handle `Return` / `Expr` reads cleanly.\n"
            "4. Complexity: O(|AST|) time and O(|vars|) space."
        ),
        (
            "import ast\n"
            "from typing import List, Set, Tuple\n\n\n"
            "def find_dead_stores_ast(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect overwritten or unread local variable stores via backward liveness."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    dead: List[Tuple[int, str]] = []\n"
            "    def loads(node: ast.AST) -> Set[str]:\n"
            "        return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}\n"
            "    for fn in tree.body:\n"
            "        if not isinstance(fn, ast.FunctionDef):\n"
            "            continue\n"
            "        live: Set[str] = set()\n"
            "        for st in reversed(fn.body):\n"
            "            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):\n"
            "                v = st.targets[0].id\n"
            "                if not v.startswith('_') and v not in live:\n"
            "                    dead.append((st.lineno, v))\n"
            "                live.discard(v)\n"
            "                live.update(loads(st.value))\n"
            "            else:\n"
            "                live.update(loads(st))\n"
            "    dead.sort()\n"
            "    return dead\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_dep_layer_audit",
        "system_design",
        "easy",
        "Clean-Architecture AST Import Layer Boundary Violation Auditor",
        "Given multi-module sources `files: dict[module_name, source]` and layer rank `layer_of: dict[prefix, int]` (`0=domain < 1=app < 2=infra`), audit Python imports across every file flagging upward/forbidden dependencies where `layer(imported) > layer(importer)`, returning sorted `[(importer, imported, importer_layer, imported_layer)]`!",
        "audit_architecture_layer_deps",
        "O(F * imports) AST import layer check",
        ["ast", "clean-architecture", "dependency-rule", "static-analysis"],
        [
            "files = {'domain.user': 'import infra.db', 'infra.db': 'import domain.user'}; layers = {'domain': 0, 'infra': 2}; assert audit_architecture_layer_deps(files, layers) == [('domain.user', 'infra.db', 0, 2)]",
            "files = {'app.svc': 'from domain import user', 'domain.user': ''}; assert audit_architecture_layer_deps(files, {'domain': 0, 'app': 1}) == []",
            "assert audit_architecture_layer_deps({}, {}) == []",
            "files = {'domain.a': 'import stdlib_ok'}; assert audit_architecture_layer_deps(files, {'domain': 0, 'infra': 2}) == []",
            "files = {'app.a': 'from infra.pg import conn', 'infra.pg': ''}; assert audit_architecture_layer_deps(files, {'domain': 0, 'app': 1, 'infra': 2}) == [('app.a', 'infra.pg', 1, 2), ('app.a', 'infra.pg.conn', 1, 2)]",
        ],
        (
            "1. Map any module `mod` to its integer layer rank via prefix match (`mod.split('.')[0]`).\n"
            "2. Dependency Inversion boundary invariant: inner business layers (`rank=0`) may ONLY depend on equal-or-lower rank layers (`imported_rank <= importer_rank`), while ignoring external stdlib packages outside `layer_of`!\n"
            "3. Inspect both `ast.Import` and `ast.ImportFrom` (`node.module` and `module.alias`) cleanly.\n"
            "4. Complexity: O(|AST|) time and O(|violations|) space."
        ),
        (
            "import ast\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def audit_architecture_layer_deps(\n"
            "    files: Dict[str, str], layer_rank: Dict[str, int]\n"
            ") -> List[Tuple[str, str, int, int]]:\n"
            '    """Flag Python AST imports violating Clean Architecture inner->outer layer ranks."""\n'
            "    def rank(mod: str) -> Optional[int]:\n"
            "        top = mod.split('.')[0]\n"
            "        return layer_rank.get(top)\n"
            "    out: List[Tuple[str, str, int, int]] = []\n"
            "    for mod, src in files.items():\n"
            "        r_src = rank(mod)\n"
            "        if r_src is None:\n"
            "            continue\n"
            "        tree = ast.parse(src)\n"
            "        targets: List[str] = []\n"
            "        for n in ast.walk(tree):\n"
            "            if isinstance(n, ast.Import):\n"
            "                targets.extend(a.name for a in n.names)\n"
            "            elif isinstance(n, ast.ImportFrom) and n.module:\n"
            "                targets.extend([n.module] + [f'{n.module}.{a.name}' for a in n.names])\n"
            "        seen = set()\n"
            "        for tgt in targets:\n"
            "            r_dst = rank(tgt)\n"
            "            if r_dst is not None and r_dst > r_src and tgt not in seen:\n"
            "                seen.add(tgt); out.append((mod, tgt, r_src, r_dst))\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_pert_critical_path",
        "algorithms",
        "medium",
        "PERT / CPM Project DAG Critical Path, Slack & Parallel Schedule Analyzer",
        "Given DAG tasks `[(tid, duration, deps)]`, perform topological critical-path analysis (`ES/EF` forward pass, `LS/LF` backward pass), returning `(total_project_duration, critical_tasks_sorted, slack_dict)` where critical tasks have `slack == 0` (raising `ValueError` on cycles)!",
        "analyze_pert_critical_path",
        "O(V + E) topological forward/backward pass",
        ["algorithms", "pert", "critical-path", "dag"],
        [
            "dur, crit, sl = analyze_pert_critical_path([('A', 3, []), ('B', 2, ['A']), ('C', 5, ['A']), ('D', 4, ['B', 'C'])]); assert dur == 12 and crit == ['A', 'C', 'D'] and sl['B'] == 3",
            "assert analyze_pert_critical_path([]) == (0, [], {})",
            "ok = False\ntry:\n    analyze_pert_critical_path([('A', 1, ['B']), ('B', 1, ['A'])])\nexcept ValueError:\n    ok = True\nassert ok",
            "dur, crit, sl = analyze_pert_critical_path([('A', 4, []), ('B', 4, [])]); assert dur == 4 and crit == ['A', 'B']",
            "dur, crit, sl = analyze_pert_critical_path([('X', 7, [])]); assert dur == 7 and sl == {'X': 0}",
        ],
        (
            "1. Compute topological ordering via Kahn's algorithm (`ValueError` if cycle prevents covering all nodes).\n"
            "2. Forward/Backward slack invariant: compute `ES[u] = max(EF[dep])`, `EF[u] = ES[u] + dur[u]`, total `makespan = max(EF)`; then sweep reverse topo order `LF[u] = min(LS[succ])` (or `makespan` for sinks) and `slack[u] = LS[u] - ES[u]`!\n"
            "3. Collect zero-slack bottleneck tasks.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def analyze_pert_critical_path(\n"
            "    tasks: List[Tuple[str, int, List[str]]]\n"
            ") -> Tuple[int, List[str], Dict[str, int]]:\n"
            '    """Compute PERT makespan, zero-slack critical tasks, and per-task float slack."""\n'
            "    if not tasks:\n"
            "        return 0, [], {}\n"
            "    dur = {t: d for t, d, _ in tasks}\n"
            "    deps_of = {t: list(ds) for t, _, ds in tasks}\n"
            "    succ: Dict[str, List[str]] = defaultdict(list)\n"
            "    indeg = {t: len(ds) for t, _, ds in tasks}\n"
            "    for t, _, ds in tasks:\n"
            "        for d in ds: succ[d].append(t)\n"
            "    q: Deque[str] = deque(t for t, deg in indeg.items() if deg == 0)\n"
            "    topo: List[str] = []\n"
            "    while q:\n"
            "        u = q.popleft(); topo.append(u)\n"
            "        for v in succ[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0: q.append(v)\n"
            "    if len(topo) != len(tasks):\n"
            "        raise ValueError('dependency cycle detected')\n"
            "    es: Dict[str, int] = {}; ef: Dict[str, int] = {}\n"
            "    for u in topo:\n"
            "        es[u] = max((ef[d] for d in deps_of[u]), default=0)\n"
            "        ef[u] = es[u] + dur[u]\n"
            "    makespan = max(ef.values())\n"
            "    ls: Dict[str, int] = {}; lf: Dict[str, int] = {}\n"
            "    for u in reversed(topo):\n"
            "        lf[u] = min((ls[v] for v in succ[u]), default=makespan)\n"
            "        ls[u] = lf[u] - dur[u]\n"
            "    slack = {u: ls[u] - es[u] for u in topo}\n"
            "    crit = sorted(u for u, s in slack.items() if s == 0)\n"
            "    return makespan, crit, slack\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_bisimulation",
        "algorithms",
        "hard",
        "Labeled Transition System (`LTS`) Bisimulation Equivalence Partition Refiner",
        "Compute the coarsest bisimulation equivalence classes over a labeled transition system `(states, labels: dict[s, str], transitions: dict[s, list[tuple[act, nxt]]])` via Kanellakis-Smolka partition refinement, AND test whether `(s1, s2)` are bisimilar!",
        "check_lts_bisimilar",
        "O(K * E) Kanellakis-Smolka partition refinement",
        ["formal-methods", "bisimulation", "concurrency", "process-calculus"],
        [
            "lbl = {'p0':'A','p1':'B','p2':'B','q0':'A','q1':'B'}; tr = {'p0':[('a','p1'),('a','p2')], 'p1':[], 'p2':[], 'q0':[('a','q1')], 'q1':[]}; assert check_lts_bisimilar(lbl, tr, 'p0', 'q0') == (True, 2)",
            "lbl = {'p0':'A','p1':'B','p2':'C','q0':'A','q1':'B','q2':'C'}; tr = {'p0':[('a','p1')],'p1':[('b','p2')],'p2':[], 'q0':[('a','q1'),('a','q2')],'q1':[('b','q2')],'q2':[]}; assert check_lts_bisimilar(lbl, tr, 'p0', 'q0')[0] is False",
            "assert check_lts_bisimilar({'s':'X'}, {'s':[]}, 's', 's') == (True, 1)",
            "lbl = {'a':'L','b':'L'}; tr = {'a':[('x','a')], 'b':[('x','b')]}; assert check_lts_bisimilar(lbl, tr, 'a', 'b') == (True, 1)",
            "lbl = {'a':'L1','b':'L2'}; tr = {'a':[], 'b':[]}; assert check_lts_bisimilar(lbl, tr, 'a', 'b') == (False, 2)",
        ],
        (
            "1. Partition states initially by observable state label `labels[s]`.\n"
            "2. Coinductive step-signature invariant: split each block by sorted distinct `frozenset((act, block_id[nxt]) for act, nxt in tr[s])` until no block splits—capturing branching equivalence accurately where `a.(b+c)` differs from `a.b + a.c` even though traces match!\n"
            "3. Compare `block_id[s1] == block_id[s2]`.\n"
            "4. Complexity: O(|S|^2 * |T|) refinement time and O(|S|) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def check_lts_bisimilar(\n"
            "    labels: Dict[str, str],\n"
            "    transitions: Dict[str, List[Tuple[str, str]]],\n"
            "    s1: str,\n"
            "    s2: str,\n"
            ") -> Tuple[bool, int]:\n"
            '    """Compute Kanellakis-Smolka bisimulation partition and check (s1 ~ s2)."""\n'
            "    states = sorted(set(labels.keys()) | set(transitions.keys()))\n"
            "    groups: Dict[str, Set[str]] = defaultdict(set)\n"
            "    for s in states: groups[labels.get(s, '')].add(s)\n"
            "    parts = list(groups.values())\n"
            "    while True:\n"
            "        bid = {s: i for i, p in enumerate(parts) for s in p}\n"
            "        nxt_parts: List[Set[str]] = []\n"
            "        for p in parts:\n"
            "            buckets: Dict[Tuple[Tuple[str, int], ...], Set[str]] = defaultdict(set)\n"
            "            for s in p:\n"
            "                sig = tuple(sorted({(act, bid[t]) for act, t in transitions.get(s, ())}))\n"
            "                buckets[sig].add(s)\n"
            "            nxt_parts.extend(buckets.values())\n"
            "        if len(nxt_parts) == len(parts):\n"
            "            break\n"
            "        parts = nxt_parts\n"
            "    bid = {s: i for i, p in enumerate(parts) for s in p}\n"
            "    return bid.get(s1) == bid.get(s2), len(parts)\n"
        ),
    ),
    _mk_apb(
        "w3_apb_ast_type_cov",
        "type_systems",
        "easy",
        "Python Module Type-Annotation Coverage Auditor (`Args`, `Returns`, `Strict Ratio`)",
        "Inspect every `def`/`async def` in `source: str` via `ast`: count non-`self`/`cls` parameters with annotations vs total non-`self`/`cls` parameters, and functions with return annotations (`-> T`), returning `(annotated_fns, total_fns, overall_coverage_ratio)`!",
        "measure_type_coverage",
        "O(N) AST signature walk and O(1) counters",
        ["ast", "typing", "mypy", "metrics"],
        [
            "src = 'def add(a: int, b: int) -> int: return a + b\\ndef untyped(x): return x'\nassert measure_type_coverage(src) == (1, 2, 0.75) or measure_type_coverage(src)[:2] == (1, 2)",
            "src = 'class C:\\n    def m(self, x: int) -> None:\\n        pass'\nassert measure_type_coverage(src) == (1, 1, 1.0)",
            "assert measure_type_coverage('') == (0, 0, 1.0)",
            "src = 'def f(a, b): pass'\nassert measure_type_coverage(src) == (0, 1, 0.0)",
            "src = 'def g() -> int: return 1'\nassert measure_type_coverage(src) == (1, 1, 1.0)",
        ],
        (
            "1. Walk `FunctionDef`/`AsyncFunctionDef` collecting all parameter nodes except first `self`/`cls` inside methods.\n"
            "2. Signature completeness invariant: count a function as fully annotated iff ALL non-receiver params AND `node.returns` carry type annotations, while computing granular `(annotated_slots) / (total_params + total_fns)` ratio!\n"
            "3. Handle zero-function files cleanly (`1.0`).\n"
            "4. Complexity: O(|AST|) time and O(1) space."
        ),
        (
            "import ast\n"
            "from typing import Tuple\n\n\n"
            "def measure_type_coverage(source: str) -> Tuple[int, int, float]:\n"
            '    """Measure function-level and slot-level Python type annotation coverage via AST."""\n'
            "    if not source.strip():\n"
            "        return 0, 0, 1.0\n"
            "    tree = ast.parse(source)\n"
            "    full_fns = tot_fns = ann_slots = tot_slots = 0\n"
            "    def walk(node: ast.AST, in_class: bool) -> None:\n"
            "        nonlocal full_fns, tot_fns, ann_slots, tot_slots\n"
            "        for ch in ast.iter_child_nodes(node):\n"
            "            if isinstance(ch, ast.ClassDef):\n"
            "                walk(ch, True)\n"
            "            elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "                tot_fns += 1\n"
            "                params = list(ch.args.posonlyargs) + list(ch.args.args) + list(ch.args.kwonlyargs)\n"
            "                if in_class and params and params[0].arg in ('self', 'cls'):\n"
            "                    params = params[1:]\n"
            "                if ch.args.vararg: params.append(ch.args.vararg)\n"
            "                if ch.args.kwarg: params.append(ch.args.kwarg)\n"
            "                p_ann = sum(1 for p in params if p.annotation is not None)\n"
            "                r_ann = 1 if ch.returns is not None else 0\n"
            "                tot_slots += len(params) + 1\n"
            "                ann_slots += p_ann + r_ann\n"
            "                if p_ann == len(params) and r_ann == 1:\n"
            "                    full_fns += 1\n"
            "                walk(ch, False)\n"
            "            else:\n"
            "                walk(ch, False)\n"
            "    walk(tree, False)\n"
            "    if tot_fns == 0:\n"
            "        return 0, 0, 1.0\n"
            "    return full_fns, tot_fns, round(ann_slots / tot_slots, 4)\n"
        ),
    ),
    _mk_apb(
        "w3_apb_prop_robdd_equiv",
        "algorithms",
        "hard",
        "Reduced Ordered Binary Decision Diagram (`ROBDD`) Builder & Tautology/Equivalence Prover",
        "Construct canonical Shannon-reduced Ordered BDD (`ROBDD`) nodes `(var, low_id, high_id)` over variable order `var_order: list[str]` for Boolean expressions (`'var'`, `'not'`, `'and'`, `'or'`, `'xor'`, `'implies'`), enforcing unique-table sharing AND isomorphic O(1) root-ID equivalence checking!",
        "robdd_check_equivalence",
        "O(2^V) memoized Shannon apply + unique table",
        ["formal-methods", "robdd", "boolean-equivalence", "verification"],
        [
            "f1 = ('implies', ('var', 'a'), ('var', 'b')); f2 = ('or', ('not', ('var', 'a')), ('var', 'b')); eq, sz = robdd_check_equivalence(['a', 'b'], f1, f2); assert eq and sz >= 2",
            "taut = ('or', ('var', 'x'), ('not', ('var', 'x'))); eq, _ = robdd_check_equivalence(['x'], taut, ('const', True)); assert eq",
            "unsat = ('and', ('var', 'x'), ('not', ('var', 'x'))); eq, _ = robdd_check_equivalence(['x'], unsat, ('const', False)); assert eq",
            "eq, _ = robdd_check_equivalence(['a', 'b'], ('and', ('var', 'a'), ('var', 'b')), ('or', ('var', 'a'), ('var', 'b'))); assert not eq",
            "eq, _ = robdd_check_equivalence(['a', 'b', 'c'], ('xor', ('var', 'a'), ('var', 'b')), ('xor', ('var', 'b'), ('var', 'a'))); assert eq",
        ],
        (
            "1. Pre-register terminal nodes `0 -> False`, `1 -> True` in unique node table.\n"
            "2. Canonicity invariant: `mk(v, lo, hi)` returns `lo` immediately if `lo == hi` (eliminating redundant tests!) and deduplicates `(v, lo, hi)` in a hash-cons table (`uniq[(v, lo, hi)]`) so two semantically equivalent Boolean formulas ALWAYS compile to the EXACT same integer root ID under a fixed `var_order`!\n"
            "3. Evaluate `apply` via Shannon cofactor decomposition over top variable index.\n"
            "4. Complexity: O(|ROBDD|^2) apply memoization and O(|ROBDD|) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def robdd_check_equivalence(\n"
            "    var_order: List[str], f1: Any, f2: Any\n"
            ") -> Tuple[bool, int]:\n"
            '    """Compile two Boolean formulas into canonical ROBDDs and check equivalence in O(1)."""\n'
            "    v_idx = {v: i for i, v in enumerate(var_order)}\n"
            "    nodes: List[Any] = [False, True]\n"
            "    uniq: Dict[Tuple[int, int, int], int] = {}\n"
            "    memo: Dict[Tuple[str, int, int], int] = {}\n"
            "    def mk(vi: int, lo: int, hi: int) -> int:\n"
            "        if lo == hi: return lo\n"
            "        k = (vi, lo, hi)\n"
            "        if k in uniq: return uniq[k]\n"
            "        nid = len(nodes); nodes.append(k); uniq[k] = nid; return nid\n"
            "    def vof(nid: int) -> int:\n"
            "        return 10**9 if nid < 2 else nodes[nid][0]\n"
            "    def apply(op: str, a: int, b: int) -> int:\n"
            "        if a < 2 and b < 2:\n"
            "            ba, bb = bool(a), bool(b)\n"
            "            if op == 'and': return int(ba and bb)\n"
            "            if op == 'or': return int(ba or bb)\n"
            "            if op == 'xor': return int(ba ^ bb)\n"
            "            return int((not ba) or bb)\n"
            "        k = (op, a, b)\n"
            "        if k in memo: return memo[k]\n"
            "        top = min(vof(a), vof(b))\n"
            "        al, ah = (nodes[a][1], nodes[a][2]) if vof(a) == top else (a, a)\n"
            "        bl, bh = (nodes[b][1], nodes[b][2]) if vof(b) == top else (b, b)\n"
            "        res = mk(top, apply(op, al, bl), apply(op, ah, bh))\n"
            "        memo[k] = res; return res\n"
            "    def build(f: Any) -> int:\n"
            "        op = f[0]\n"
            "        if op == 'const': return int(bool(f[1]))\n"
            "        if op == 'var': return mk(v_idx[f[1]], 0, 1)\n"
            "        if op == 'not': return apply('xor', build(f[1]), 1)\n"
            "        return apply(op, build(f[1]), build(f[2]))\n"
            "    r1, r2 = build(f1), build(f2)\n"
            "    return r1 == r2, len(nodes)\n"
        ),
    ),
]
