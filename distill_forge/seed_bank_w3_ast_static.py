"""Wave-3 Deep Expansion: Python AST Static Analysis & Program Transformation Tools (35 unique tasks)."""

from __future__ import annotations

from typing import Any


def _mk_a(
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


W3_AST_STATIC_SEEDS: list[dict[str, Any]] = [
    _mk_a(
        "w3_ast_unused_imports_finder",
        "parsing_compilers",
        "medium",
        "Python AST Unused Top-Level Import Detector (`import` & `from ... import ...`)",
        "Parse Python `source: str` via `ast.parse` and return sorted list of imported bound names (respecting `as` aliases and skipping `__future__` and `*`) that are NEVER referenced by any `ast.Name(ctx=Load)` or `ast.Attribute` root in the module body.",
        "find_unused_imports",
        "O(N) AST traversal and O(I + U) space",
        ["ast", "static-analysis", "linter", "unused-imports"],
        [
            "src = 'import os, sys as s\\nfrom math import sqrt, ceil\\nprint(s.argv, sqrt(4))'\nassert find_unused_imports(src) == ['ceil', 'os']",
            "src = 'from __future__ import annotations\\nimport json\\nx = json.dumps({})'\nassert find_unused_imports(src) == []",
            "assert find_unused_imports('from pkg import *\\n') == []",
            "assert find_unused_imports('') == []",
            "src = 'import a.b\\na.b.run()'\nassert find_unused_imports(src) == []",
        ],
        (
            "1. Walk top-level/all `ast.Import` and `ast.ImportFrom` collecting bound local identifiers (`alias.asname` or `alias.name.split('.')[0]` for `import a.b`, ignoring `__future__` and `*`).\n"
            "2. Name-binding vs load-use invariant: scan `ast.walk(tree)` for `ast.Name` nodes with `isinstance(n.ctx, ast.Load)` so assignments or re-declarations aren't counted as uses, and subtract used names from imported bindings!\n"
            "3. Handle empty modules and syntax cleanly.\n"
            "4. Complexity: O(|AST|) time and space."
        ),
        (
            "import ast\n"
            "from typing import List, Set\n\n\n"
            "def find_unused_imports(source: str) -> List[str]:\n"
            '    """Return sorted unused imported symbol names in Python source via AST."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    imported: Set[str] = set()\n"
            "    used: Set[str] = set()\n"
            "    for node in ast.walk(tree):\n"
            "        if isinstance(node, ast.Import):\n"
            "            for al in node.names:\n"
            "                imported.add(al.asname if al.asname else al.name.split('.')[0])\n"
            "        elif isinstance(node, ast.ImportFrom):\n"
            "            if node.module == '__future__':\n"
            "                continue\n"
            "            for al in node.names:\n"
            "                if al.name != '*':\n"
            "                    imported.add(al.asname if al.asname else al.name)\n"
            "        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):\n"
            "            used.add(node.id)\n"
            "    return sorted(imported - used)\n"
        ),
    ),
    _mk_a(
        "w3_ast_mccabe_complexity_per_fn",
        "parsing_compilers",
        "easy",
        "Per-Function McCabe Cyclomatic Complexity Auditor via Python `ast`",
        "Parse `source: str` via `ast.parse` and compute McCabe cyclomatic complexity for every `def`/`async def` function (counting `1 + branches` across `If`, `While`, `For`, `AsyncFor`, `ExceptHandler`, `With`, `IfExp`, comprehension `ifs`, and `BoolOp` `len(values)-1`, NOT nested inner functions!) returning `dict[qualified_name, int]`.",
        "measure_function_complexity",
        "O(N) AST walk and O(F) map space",
        ["ast", "cyclomatic-complexity", "static-analysis", "metrics"],
        [
            "src = 'def f(x):\\n    if x > 0 and x < 10:\\n        return 1\\n    return 0'\nassert measure_function_complexity(src) == {'f': 3}",
            "src = 'class C:\\n    def m(self, xs):\\n        return [x for x in xs if x > 0]'\nassert measure_function_complexity(src) == {'C.m': 3}",
            "src = 'def outer():\\n    def inner(a):\\n        return 1 if a else 2\\n    return inner(1)'\nassert measure_function_complexity(src) == {'outer': 1, 'outer.inner': 2}",
            "assert measure_function_complexity('') == {}",
            "src = 'def g(x):\\n    try:\\n        return 1\\n    except ValueError:\\n        return 2'\nassert measure_function_complexity(src) == {'g': 2}",
        ],
        (
            "1. Recursively traverse statements maintaining current qualified function path (`Class.method` or `outer.inner`).\n"
            "2. Scope-isolation invariant: when measuring a function body, stop recursion at nested `FunctionDef`/`AsyncFunctionDef`/`ClassDef` boundaries so inner helper branches do NOT inflate the enclosing function's cyclomatic score!\n"
            "3. Count boolean short-circuit operators (`len(values) - 1`) and comprehension filters accurately.\n"
            "4. Complexity: O(|AST|) time and O(|functions|) space."
        ),
        (
            "import ast\n"
            "from typing import Dict\n\n\n"
            "def measure_function_complexity(source: str) -> Dict[str, int]:\n"
            '    """Compute per-function McCabe cyclomatic complexity isolating nested scopes."""\n'
            "    if not source.strip():\n"
            "        return {}\n"
            "    tree = ast.parse(source)\n"
            "    out: Dict[str, int] = {}\n"
            "    def count_body(node: ast.AST) -> int:\n"
            "        cc = 1\n"
            "        stk = list(ast.iter_child_nodes(node))\n"
            "        while stk:\n"
            "            cur = stk.pop()\n"
            "            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):\n"
            "                continue\n"
            "            if isinstance(cur, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.ExceptHandler, ast.IfExp)):\n"
            "                cc += 1\n"
            "            elif isinstance(cur, ast.BoolOp):\n"
            "                cc += max(0, len(cur.values) - 1)\n"
            "            elif isinstance(cur, ast.comprehension):\n"
            "                cc += 1 + len(cur.ifs)\n"
            "            stk.extend(ast.iter_child_nodes(cur))\n"
            "        return cc\n"
            "    def visit(node: ast.AST, prefix: str) -> None:\n"
            "        for ch in ast.iter_child_nodes(node):\n"
            "            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "                qname = f'{prefix}.{ch.name}' if prefix else ch.name\n"
            "                out[qname] = count_body(ch)\n"
            "                visit(ch, qname)\n"
            "            elif isinstance(ch, ast.ClassDef):\n"
            "                qname = f'{prefix}.{ch.name}' if prefix else ch.name\n"
            "                visit(ch, qname)\n"
            "            else:\n"
            "                visit(ch, prefix)\n"
            "    visit(tree, '')\n"
            "    return out\n"
        ),
    ),
    _mk_a(
        "w3_ast_security_sink_linter",
        "security_defensive",
        "medium",
        "Python AST Security Rule Auditor (`eval`/`exec`, `shell=True`, `pickle.loads`, Weak Hash)",
        "Audit Python `source: str` via `ast` flagging dangerous sink calls with 1-based line numbers: `(lineno, rule_id)` for `eval`/`exec` (`CODE_EXEC`), `subprocess.*(..., shell=True)` (`SHELL_INJ`), `pickle.loads`/`yaml.load` without `SafeLoader` (`UNSAFE_DESER`), and `hashlib.md5`/`sha1` (`WEAK_HASH`), sorted by `(lineno, rule_id)`.",
        "audit_python_ast_security",
        "O(N) AST call walk and O(findings) space",
        ["ast", "sast", "security-linter", "static-analysis"],
        [
            "src = 'import subprocess, hashlib\\nsubprocess.run(cmd, shell=True)\\nhashlib.md5(b\"x\")\\neval(\"1+1\")'\nassert audit_python_ast_security(src) == [(2, 'SHELL_INJ'), (3, 'WEAK_HASH'), (4, 'CODE_EXEC')]",
            "src = 'import subprocess, yaml\\nsubprocess.run([\"ls\"], shell=False)\\nyaml.safe_load(\"{}\")'\nassert audit_python_ast_security(src) == []",
            "src = 'import pickle\\npickle.loads(data)'\nassert audit_python_ast_security(src) == [(2, 'UNSAFE_DESER')]",
            "src = 'import yaml\\nyaml.load(s, Loader=yaml.SafeLoader)'\nassert audit_python_ast_security(src) == []",
            "assert audit_python_ast_security('') == []",
        ],
        (
            "1. Parse `source` into AST and inspect every `ast.Call` node.\n"
            "2. Keyword-aware precision invariant: distinguish `subprocess.run(..., shell=True)` (`ast.Constant(True)`) from safe `shell=False`, and allow `yaml.load(..., Loader=SafeLoader)` while flagging raw `yaml.load(s)` or `pickle.loads(...)`!\n"
            "3. Sort `(lineno, rule_id)` findings deterministically.\n"
            "4. Complexity: O(|AST|) time and O(|findings|) space."
        ),
        (
            "import ast\n"
            "from typing import List, Tuple\n\n\n"
            "def audit_python_ast_security(source: str) -> List[Tuple[int, str]]:\n"
            '    """Run SAST rules over Python AST flagging exec, shell=True, pickle/yaml, and weak hashes."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    findings: List[Tuple[int, str]] = []\n"
            "    for node in ast.walk(tree):\n"
            "        if not isinstance(node, ast.Call):\n"
            "            continue\n"
            "        fn = node.func\n"
            "        if isinstance(fn, ast.Name) and fn.id in ('eval', 'exec'):\n"
            "            findings.append((node.lineno, 'CODE_EXEC'))\n"
            "        elif isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name):\n"
            "            mod, attr = fn.value.id, fn.attr\n"
            "            if mod == 'subprocess':\n"
            "                for kw in node.keywords:\n"
            "                    if kw.arg == 'shell' and isinstance(kw.value, ast.Constant) and kw.value.value is True:\n"
            "                        findings.append((node.lineno, 'SHELL_INJ'))\n"
            "            elif mod == 'pickle' and attr in ('load', 'loads'):\n"
            "                findings.append((node.lineno, 'UNSAFE_DESER'))\n"
            "            elif mod == 'yaml' and attr == 'load':\n"
            "                safe = any(\n"
            "                    kw.arg == 'Loader' and isinstance(kw.value, ast.Attribute) and kw.value.attr == 'SafeLoader'\n"
            "                    for kw in node.keywords\n"
            "                )\n"
            "                if not safe:\n"
            "                    findings.append((node.lineno, 'UNSAFE_DESER'))\n"
            "            elif mod == 'hashlib' and attr in ('md5', 'sha1'):\n"
            "                findings.append((node.lineno, 'WEAK_HASH'))\n"
            "    findings.sort()\n"
            "    return findings\n"
        ),
    ),
    _mk_a(
        "w3_ast_mutable_default_arg",
        "type_systems",
        "easy",
        "Python Mutable Default Argument Bug Detector (`def f(x=[])` / `{}` / `set()`)",
        "Inspect Python `source: str` via `ast` and detect every function parameter whose default value is a mutable literal or call (`ast.List`, `ast.Dict`, `ast.Set`, or calls to `list()`, `dict()`, `set()`), returning sorted `[(lineno, func_name, arg_name)]`.",
        "find_mutable_defaults",
        "O(N) AST def scan and O(D) space",
        ["ast", "python-gotchas", "linter", "static-analysis"],
        [
            "src = 'def bad(a=[], b=None, c={\"x\": 1}, d=set()):\\n    pass'\nassert find_mutable_defaults(src) == [(1, 'bad', 'a'), (1, 'bad', 'c'), (1, 'bad', 'd')]",
            "src = 'def good(a=None, b=(1, 2)):\\n    return a or []'\nassert find_mutable_defaults(src) == []",
            "src = 'class A:\\n    def m(self, *, kw={}):\\n        pass'\nassert find_mutable_defaults(src) == [(2, 'm', 'kw')]",
            "assert find_mutable_defaults('') == []",
            "src = 'def f(x=dict()): pass'\nassert find_mutable_defaults(src) == [(1, 'f', 'x')]",
        ],
        (
            "1. Traverse `ast.FunctionDef` and `ast.AsyncFunctionDef` nodes inspecting BOTH positional `defaults` (right-aligned to `posonlyargs + args`) AND `kw_defaults` (`kwonlyargs`).\n"
            "2. Default-alignment invariant: align `pos_args[-len(defaults):]` cleanly with `args.defaults` and test each default node for `ast.List`, `ast.Dict`, `ast.Set`, or bare `Call` to `list`/`dict`/`set` while allowing immutable tuples `()` and `None`!\n"
            "3. Sort findings by `(lineno, func_name, arg_name)`.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "import ast\n"
            "from typing import List, Tuple\n\n\n"
            "def find_mutable_defaults(source: str) -> List[Tuple[int, str, str]]:\n"
            '    """Detect mutable default argument values across positional and kw-only Python params."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    def is_mut(node: ast.AST) -> bool:\n"
            "        if isinstance(node, (ast.List, ast.Dict, ast.Set)):\n"
            "            return True\n"
            "        return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ('list', 'dict', 'set')\n"
            "    bad: List[Tuple[int, str, str]] = []\n"
            "    for fn in ast.walk(tree):\n"
            "        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "            continue\n"
            "        pos_args = list(fn.args.posonlyargs) + list(fn.args.args)\n"
            "        defs = fn.args.defaults\n"
            "        if defs:\n"
            "            for arg, dflt in zip(pos_args[-len(defs) :], defs):\n"
            "                if is_mut(dflt):\n"
            "                    bad.append((fn.lineno, fn.name, arg.arg))\n"
            "        for arg, dflt in zip(fn.args.kwonlyargs, fn.args.kw_defaults):\n"
            "            if dflt is not None and is_mut(dflt):\n"
            "                bad.append((fn.lineno, fn.name, arg.arg))\n"
            "    bad.sort()\n"
            "    return bad\n"
        ),
    ),
    _mk_a(
        "w3_ast_dead_after_return",
        "parsing_compilers",
        "easy",
        "AST Unreachable Statement Detector After Terminal `return`/`raise`/`break`/`continue`",
        "Scan Python `source: str` statement suites (`Module.body`, `FunctionDef.body`, `If.body`/`orelse`, loop bodies, `Try` blocks) flagging any statement appearing immediately after an unconditional `Return`, `Raise`, `Break`, or `Continue`, returning sorted `[(lineno, stmt_type)]`.",
        "find_unreachable_statements",
        "O(N) block suite walk and O(U) space",
        ["ast", "dead-code", "unreachable", "static-analysis"],
        [
            "src = 'def f(x):\\n    return x\\n    y = 1\\n    z = 2'\nassert find_unreachable_statements(src) == [(3, 'Assign'), (4, 'Assign')]",
            "src = 'def g(x):\\n    if x:\\n        raise ValueError()\\n    return 1'\nassert find_unreachable_statements(src) == []",
            "src = 'for i in range(3):\\n    break\\n    print(i)'\nassert find_unreachable_statements(src) == [(3, 'Expr')]",
            "assert find_unreachable_statements('') == []",
            "src = 'def h():\\n    try:\\n        return 1\\n        a = 2\\n    except Exception:\\n        return 3'\nassert find_unreachable_statements(src) == [(4, 'Assign')]",
        ],
        (
            "1. Recursively examine every statement block list (`body`, `orelse`, `finalbody`, `handlers[i].body`).\n"
            "2. Suite-termination invariant: once a statement in a flat suite is `Return`, `Raise`, `Break`, or `Continue`, mark `terminated = True` and report every subsequent sibling statement in that SAME suite without falsely flagging `else` branches or sibling `except` handlers!\n"
            "3. Sort reported `(lineno, type_name)` cleanly.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "import ast\n"
            "from typing import List, Tuple\n\n\n"
            "def find_unreachable_statements(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect unreachable statements following return/raise/break/continue inside suites."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    out: List[Tuple[int, str]] = []\n"
            "    terms = (ast.Return, ast.Raise, ast.Break, ast.Continue)\n"
            "    def check_suite(stmts: List[ast.stmt]) -> None:\n"
            "        dead = False\n"
            "        for st in stmts:\n"
            "            if dead:\n"
            "                out.append((st.lineno, type(st).__name__))\n"
            "            elif isinstance(st, terms):\n"
            "                dead = True\n"
            "            for field_name in ('body', 'orelse', 'finalbody'):\n"
            "                if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try)):\n"
            "                    sub = None\n"
            "                    if field_name == 'body':\n"
            "                        sub = st.body\n"
            "                    elif field_name == 'orelse' and isinstance(st, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try)):\n"
            "                        sub = st.orelse\n"
            "                    elif field_name == 'finalbody' and isinstance(st, ast.Try):\n"
            "                        sub = st.finalbody\n"
            "                    if sub:\n"
            "                        check_suite(sub)\n"
            "            if isinstance(st, ast.Try):\n"
            "                for h in st.handlers:\n"
            "                    check_suite(h.body)\n"
            "    check_suite(tree.body)\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_a(
        "w3_ast_type_annotation_coverage",
        "type_systems",
        "easy",
        "Python AST Type-Hint Coverage & Parameter/Return Completeness Scorer",
        "Analyze all top-level and class `FunctionDef`/`AsyncFunctionDef` definitions in `source: str`, checking every parameter (excluding leading `self`/`cls`) for an annotation and checking `node.returns is not None`, returning `(fully_typed_fns, total_fns, pct_rounded_2dp)`.",
        "audit_type_coverage",
        "O(N) AST signature walk and O(1) space",
        ["ast", "type-hints", "coverage", "code-quality"],
        [
            "src = 'def add(a: int, b: int) -> int:\\n    return a + b\\ndef raw(x):\\n    return x'\nassert audit_type_coverage(src) == (1, 2, 50.0)",
            "src = 'class Svc:\\n    def get(self, uid: str) -> int:\\n        return 1'\nassert audit_type_coverage(src) == (1, 1, 100.0)",
            "src = 'def no_ret(x: int):\\n    pass'\nassert audit_type_coverage(src) == (0, 1, 0.0)",
            "assert audit_type_coverage('') == (0, 0, 100.0)",
            "src = 'async def ping() -> None:\\n    pass'\nassert audit_type_coverage(src) == (1, 1, 100.0)",
        ],
        (
            "1. Walk `ast.FunctionDef` and `ast.AsyncFunctionDef` collecting all parameter nodes (`posonlyargs + args + kwonlyargs + vararg + kwarg`).\n"
            "2. Pythonic receiver exemption invariant: ignore `arg_idx == 0` when named `'self'` or `'cls'` so idiomatic class/staticmethod definitions pass cleanly without redundant `self: Self`, while enforcing `annotation is not None` on all other args AND `returns is not None`!\n"
            "3. Handle zero-function modules returning `(0, 0, 100.0)`.\n"
            "4. Complexity: O(|AST|) time and O(1) space."
        ),
        (
            "import ast\n"
            "from typing import List, Tuple\n\n\n"
            "def audit_type_coverage(source: str) -> Tuple[int, int, float]:\n"
            '    """Measure percentage of functions with full parameter and return type hints."""\n'
            "    if not source.strip():\n"
            "        return 0, 0, 100.0\n"
            "    tree = ast.parse(source)\n"
            "    tot = typed = 0\n"
            "    for node in ast.walk(tree):\n"
            "        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "            continue\n"
            "        tot += 1\n"
            "        params: List[ast.arg] = list(node.args.posonlyargs) + list(node.args.args) + list(node.args.kwonlyargs)\n"
            "        if node.args.vararg:\n"
            "            params.append(node.args.vararg)\n"
            "        if node.args.kwarg:\n"
            "            params.append(node.args.kwarg)\n"
            "        args_ok = all(\n"
            "            (idx == 0 and p.arg in ('self', 'cls')) or p.annotation is not None\n"
            "            for idx, p in enumerate(params)\n"
            "        )\n"
            "        if args_ok and node.returns is not None:\n"
            "            typed += 1\n"
            "    pct = round(100.0 * typed / tot, 2) if tot > 0 else 100.0\n"
            "    return typed, tot, pct\n"
        ),
    ),
    _mk_a(
        "w3_ast_call_graph_reachability",
        "graphs",
        "medium",
        "Intra-Module Function Call-Graph & Dead Private Helper Finder via AST",
        "Parse `source: str` extracting top-level functions `F` and direct calls `f -> g` where `g in F`, then starting from exported public entrypoints (functions NOT starting with `'_'`, plus `'main'`), run BFS returning `(call_edges_sorted, unreachable_private_fns_sorted)`.",
        "analyze_module_call_reachability",
        "O(N + V + E) AST + BFS and O(V + E) space",
        ["ast", "call-graph", "dead-code", "reachability"],
        [
            "src = 'def api():\\n    return _h1()\\ndef _h1():\\n    return 1\\ndef _dead():\\n    return _h1()'\nedges, dead = analyze_module_call_reachability(src)\nassert edges == [('_dead', '_h1'), ('api', '_h1')] and dead == ['_dead']",
            "src = 'def pub():\\n    pass'\nassert analyze_module_call_reachability(src) == ([], [])",
            "src = 'def _a(): return _b()\\ndef _b(): return _a()'\nassert analyze_module_call_reachability(src) == ([('_a', '_b'), ('_b', '_a')], ['_a', '_b'])",
            "assert analyze_module_call_reachability('') == ([], [])",
            "src = 'def run(): _x()\\ndef _x(): _y()\\ndef _y(): pass'\nassert analyze_module_call_reachability(src)[1] == []",
        ],
        (
            "1. Collect top-level defined function names `defined = {fn.name}` from `tree.body`.\n"
            "2. Rooted reachability invariant: walk each top-level function body collecting direct `ast.Call` edges `(fn.name, callee)` into `defined`, then BFS from all public roots `{f for f in defined if not f.startswith('_')}` so private cycles `_a <-> _b` detached from any public entrypoint are accurately detected as unreachable dead helpers!\n"
            "3. Sort edges and dead helper names deterministically.\n"
            "4. Complexity: O(|AST| + V + E) time."
        ),
        (
            "import ast\n"
            "from collections import defaultdict, deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def analyze_module_call_reachability(\n"
            "    source: str,\n"
            ") -> Tuple[List[Tuple[str, str]], List[str]]:\n"
            '    """Build intra-module call graph via AST and list private helpers unreachable from public APIs."""\n'
            "    if not source.strip():\n"
            "        return [], []\n"
            "    tree = ast.parse(source)\n"
            "    fns = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]\n"
            "    defined = {f.name for f in fns}\n"
            "    adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "    edges: Set[Tuple[str, str]] = set()\n"
            "    for fn in fns:\n"
            "        for node in ast.walk(fn):\n"
            "            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in defined:\n"
            "                adj[fn.name].add(node.func.id)\n"
            "                edges.add((fn.name, node.func.id))\n"
            "    roots = [f for f in defined if not f.startswith('_') or f == 'main']\n"
            "    seen = set(roots)\n"
            "    q = deque(roots)\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v in adj.get(u, ()):\n"
            "            if v not in seen:\n"
            "                seen.add(v)\n"
            "                q.append(v)\n"
            "    dead = sorted(f for f in defined if f not in seen)\n"
            "    return sorted(edges), dead\n"
        ),
    ),
    _mk_a(
        "w3_ast_shadowed_builtin_audit",
        "type_systems",
        "easy",
        "Python AST Builtin & Outer-Scope Variable Shadowing Auditor",
        "Inspect Python `source: str` via `ast` for variable assignments, `for` targets, `with as` targets, and function parameters that shadow core Python builtins (`{'id', 'list', 'dict', 'set', 'str', 'int', 'len', 'type', 'min', 'max', 'sum', 'input', 'open', 'filter', 'map'}`), returning sorted `[(lineno, name)]`.",
        "find_shadowed_builtins",
        "O(N) AST binding walk and O(S) space",
        ["ast", "shadowing", "builtins", "linter"],
        [
            "src = 'def f(id, list):\\n    type = 5\\n    return [max for max in [1]]'\nassert find_shadowed_builtins(src) == [(1, 'id'), (1, 'list'), (2, 'type'), (3, 'max')]",
            "src = 'def clean(user_id: int) -> int:\\n    return len([user_id])'\nassert find_shadowed_builtins(src) == []",
            "src = 'with ctx() as file:\\n    pass'\nassert find_shadowed_builtins(src) == []",
            "assert find_shadowed_builtins('') == []",
            "src = 'sum = 0'\nassert find_shadowed_builtins(src) == [(1, 'sum')]",
        ],
        (
            "1. Predefine exact core Python builtin names `BUILTINS` prone to subtle bugs when shadowed.\n"
            "2. Store-context vs Load-context invariant: inspect `ast.Name` ONLY with `isinstance(ctx, ast.Store)` (assignments, `for`, `with as`, walrus `:=`) plus `ast.arg` parameter declarations so calling `len(x)` in `Load` context is never falsely flagged!\n"
            "3. Deduplicate and sort `(lineno, name)` tuples.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "import ast\n"
            "from typing import List, Set, Tuple\n\n"
            "_CORE_BUILTINS = frozenset({'id', 'list', 'dict', 'set', 'str', 'int', 'len', 'type', 'min', 'max', 'sum', 'input', 'open', 'filter', 'map'})\n\n\n"
            "def find_shadowed_builtins(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect variable/parameter bindings shadowing core Python builtin names."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    hits: Set[Tuple[int, str]] = set()\n"
            "    for node in ast.walk(tree):\n"
            "        if isinstance(node, ast.arg) and node.arg in _CORE_BUILTINS:\n"
            "            hits.add((node.lineno, node.arg))\n"
            "        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id in _CORE_BUILTINS:\n"
            "            hits.add((node.lineno, node.id))\n"
            "    return sorted(hits)\n"
        ),
    ),
    _mk_a(
        "w3_ast_const_fold_arith_expr",
        "parsing_compilers",
        "medium",
        "Python AST Constant Folding & Algebraic Identity Simplifier (`x + 0`, `x * 1`, `x * 0`)",
        "Parse an arithmetic Python expression string via `ast.parse(..., mode='eval')`, recursively fold constant binary/unary integer subexpressions AND algebraic identities (`x + 0 -> x`, `0 + x -> x`, `x * 1 -> x`, `x * 0 -> 0`), and return simplified expression text via `ast.unparse`.",
        "simplify_python_arith_ast",
        "O(N) AST bottom-up rewrite and O(N) space",
        ["ast", "constant-folding", "peephole", "compilers"],
        [
            "assert simplify_python_arith_ast('(2 + 3) * x + 0') == '5 * x'",
            "assert simplify_python_arith_ast('y * (4 - 4) + z * 1') == 'z'",
            "assert simplify_python_arith_ast('-(-a)') == 'a'",
            "assert simplify_python_arith_ast('2 ** 3 + 1') == '9'",
            "assert simplify_python_arith_ast('x - 0') == 'x'",
        ],
        (
            "1. Implement a bottom-up `ast.NodeTransformer` rewriting children first before simplifying parent `UnaryOp` and `BinOp`.\n"
            "2. Bottom-up algebraic reduction invariant: folding subtrees first lets `(4 - 4)` become `0`, triggering `y * 0 -> 0`, which then triggers `0 + z * 1 -> z` cleanly in a single pass with `ast.fix_missing_locations`!\n"
            "3. Handle unary `-(-x)` double-negation cancellation cleanly.\n"
            "4. Complexity: O(|AST|) time and space."
        ),
        (
            "import ast\n\n\n"
            "class _Simplifier(ast.NodeTransformer):\n"
            "    def visit_UnaryOp(self, node: ast.UnaryOp) -> ast.AST:\n"
            "        node.operand = self.visit(node.operand)\n"
            "        if isinstance(node.op, ast.USub):\n"
            "            if isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, int):\n"
            "                return ast.Constant(-node.operand.value)\n"
            "            if isinstance(node.operand, ast.UnaryOp) and isinstance(node.operand.op, ast.USub):\n"
            "                return node.operand.operand\n"
            "        return node\n\n"
            "    def visit_BinOp(self, node: ast.BinOp) -> ast.AST:\n"
            "        l = self.visit(node.left)\n"
            "        r = self.visit(node.right)\n"
            "        node.left, node.right = l, r\n"
            "        lc = isinstance(l, ast.Constant) and isinstance(l.value, int)\n"
            "        rc = isinstance(r, ast.Constant) and isinstance(r.value, int)\n"
            "        if lc and rc:\n"
            "            lv, rv = int(l.value), int(r.value)  # type: ignore[arg-type]\n"
            "            ops = {\n"
            "                ast.Add: lv + rv,\n"
            "                ast.Sub: lv - rv,\n"
            "                ast.Mult: lv * rv,\n"
            "                ast.Pow: lv ** rv if rv >= 0 else None,\n"
            "            }\n"
            "            res = ops.get(type(node.op))\n"
            "            if res is not None:\n"
            "                return ast.Constant(res)\n"
            "        if isinstance(node.op, ast.Add):\n"
            "            if rc and r.value == 0: return l\n"
            "            if lc and l.value == 0: return r\n"
            "        elif isinstance(node.op, ast.Sub) and rc and r.value == 0:\n"
            "            return l\n"
            "        elif isinstance(node.op, ast.Mult):\n"
            "            if (rc and r.value == 0) or (lc and l.value == 0): return ast.Constant(0)\n"
            "            if rc and r.value == 1: return l\n"
            "            if lc and l.value == 1: return r\n"
            "        return node\n\n\n"
            "def simplify_python_arith_ast(expr: str) -> str:\n"
            '    """Constant-fold and simplify arithmetic identities in Python expression AST."""\n'
            "    tree = ast.parse(expr, mode='eval')\n"
            "    out = ast.fix_missing_locations(_Simplifier().visit(tree))\n"
            "    return ast.unparse(out)\n"
        ),
    ),
    _mk_a(
        "w3_ast_pure_function_checker",
        "type_systems",
        "medium",
        "Python AST Function Purity & Side-Effect Detector (`global`, `nonlocal`, I/O, Mutating Subscripts)",
        "Audit each top-level function in `source: str` classifying it as `'PURE'` vs `'IMPURE'` (marking impure on `ast.Global`, `ast.Nonlocal`, `ast.Raise`, `ast.Yield`, mutating attributes/subscripts `obj.x = ...` / `arr[i] = ...`, or calls to `print`, `open`, `append`, `extend`, `sort`, `pop`, `update`) returning `dict[func_name, bool]` (`True` = pure).",
        "classify_pure_functions",
        "O(N) AST side-effect walk and O(F) space",
        ["ast", "purity", "functional", "static-analysis"],
        [
            "src = 'def sq(x):\\n    y = x * x\\n    return y\\ndef log(x):\\n    print(x)\\ndef mut(a):\\n    a[0] = 1'\nassert classify_pure_functions(src) == {'sq': True, 'log': False, 'mut': False}",
            "src = 'def g():\\n    global G\\n    G = 1'\nassert classify_pure_functions(src) == {'g': False}",
            "src = 'def add_item(xs):\\n    xs.append(1)'\nassert classify_pure_functions(src) == {'add_item': False}",
            "assert classify_pure_functions('') == {}",
            "src = 'def pure_rec(n):\\n    return 1 if n <= 1 else n * pure_rec(n - 1)'\nassert classify_pure_functions(src) == {'pure_rec': True}",
        ],
        (
            "1. Inspect every top-level `FunctionDef` / `AsyncFunctionDef` subtree.\n"
            "2. Side-effect containment invariant: assigning to a plain local `ast.Name` is pure, whereas mutating attributes/subscripts (`ast.Attribute`/`ast.Subscript` with `Store`), `global`/`nonlocal`, `yield`/`raise`, or calling mutating methods/I/O (`print`, `open`, `append`, `extend`, `sort`, `pop`, `update`) breaks referential transparency!\n"
            "3. Return deterministic `func_name -> bool` mapping.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "import ast\n"
            "from typing import Dict\n\n"
            "_IMPURE_NAMES = frozenset({'print', 'open', 'input'})\n"
            "_IMPURE_METHODS = frozenset({'append', 'extend', 'insert', 'pop', 'remove', 'clear', 'sort', 'reverse', 'update', 'add', 'discard', 'write'})\n\n\n"
            "def classify_pure_functions(source: str) -> Dict[str, bool]:\n"
            '    """Classify top-level Python functions as pure (True) or side-effecting (False) via AST."""\n'
            "    if not source.strip():\n"
            "        return {}\n"
            "    tree = ast.parse(source)\n"
            "    res: Dict[str, bool] = {}\n"
            "    for fn in tree.body:\n"
            "        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "            continue\n"
            "        pure = True\n"
            "        for node in ast.walk(fn):\n"
            "            if isinstance(node, (ast.Global, ast.Nonlocal, ast.Raise, ast.Yield, ast.YieldFrom, ast.Delete)):\n"
            "                pure = False; break\n"
            "            if isinstance(node, (ast.Attribute, ast.Subscript)) and isinstance(node.ctx, ast.Store):\n"
            "                pure = False; break\n"
            "            if isinstance(node, ast.AugAssign) and isinstance(node.target, (ast.Attribute, ast.Subscript)):\n"
            "                pure = False; break\n"
            "            if isinstance(node, ast.Call):\n"
            "                if isinstance(node.func, ast.Name) and node.func.id in _IMPURE_NAMES:\n"
            "                    pure = False; break\n"
            "                if isinstance(node.func, ast.Attribute) and node.func.attr in _IMPURE_METHODS:\n"
            "                    pure = False; break\n"
            "        res[fn.name] = pure\n"
            "    return res\n"
        ),
    ),
    _mk_a(
        "w3_ast_import_dag_cycle_audit",
        "graphs",
        "medium",
        "Multi-File Python Module Dependency Extractor & Import-Cycle Detector (Tarjan SCC)",
        "Given `{module_name: python_source}`, parse each module's `import` / `from ... import ...` statements keeping edges strictly within `module_name`s in the repo, detect circular import SCCs (including self-imports!), and return `(internal_edges_sorted, sorted_cycle_sccs)`.",
        "audit_repo_import_cycles",
        "O(M * AST + V + E) parse + Tarjan SCC",
        ["ast", "dependency-graph", "import-cycles", "tarjan"],
        [
            "files = {'a': 'import b', 'b': 'from c import x', 'c': 'import a', 'd': 'import a'}\nedges, cycs = audit_repo_import_cycles(files)\nassert edges == [('a', 'b'), ('b', 'c'), ('c', 'a'), ('d', 'a')] and cycs == [['a', 'b', 'c']]",
            "files = {'m1': 'import m2', 'm2': 'import json'}\nassert audit_repo_import_cycles(files) == ([('m1', 'm2')], [])",
            "assert audit_repo_import_cycles({}) == ([], [])",
            "files = {'pkg.a': 'from pkg import b', 'pkg.b': 'import os'}\nassert audit_repo_import_cycles(files) == ([('pkg.a', 'pkg.b')], [])",
            "files = {'x': 'import x'}\nassert audit_repo_import_cycles(files) == ([('x', 'x')], [['x']])",
        ],
        (
            "1. Parse every module's `ast.Import` and `ast.ImportFrom` resolving both direct module names (`import m2`) and `from pkg import b` -> `'pkg.b'` when inside `files`.\n"
            "2. SCC cycle invariant: build adjacency list over internal modules, run Tarjan SCC, and classify any component with `len(comp) > 1` OR a self-loop `(u, u)` as a circular import cycle!\n"
            "3. Sort edges and cycle groups deterministically.\n"
            "4. Complexity: O(total_AST + V + E) time."
        ),
        (
            "import ast\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def audit_repo_import_cycles(\n"
            "    files: Dict[str, str]\n"
            ") -> Tuple[List[Tuple[str, str]], List[List[str]]]:\n"
            '    """Extract internal module import DAG from Python ASTs and detect cycles via Tarjan SCC."""\n'
            "    mods = set(files.keys())\n"
            "    adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "    edges: Set[Tuple[str, str]] = set()\n"
            "    for mod, src in files.items():\n"
            "        tree = ast.parse(src)\n"
            "        for node in ast.walk(tree):\n"
            "            if isinstance(node, ast.Import):\n"
            "                for al in node.names:\n"
            "                    if al.name in mods:\n"
            "                        adj[mod].add(al.name); edges.add((mod, al.name))\n"
            "            elif isinstance(node, ast.ImportFrom) and node.module:\n"
            "                if node.module in mods:\n"
            "                    adj[mod].add(node.module); edges.add((mod, node.module))\n"
            "                for al in node.names:\n"
            "                    cand = f'{node.module}.{al.name}'\n"
            "                    if cand in mods:\n"
            "                        adj[mod].add(cand); edges.add((mod, cand))\n"
            "    disc: Dict[str, int] = {}\n"
            "    low: Dict[str, int] = {}\n"
            "    on_stk: Set[str] = set()\n"
            "    stk: List[str] = []\n"
            "    timer = 0\n"
            "    cycles: List[List[str]] = []\n"
            "    def dfs(u: str) -> None:\n"
            "        nonlocal timer\n"
            "        disc[u] = low[u] = timer; timer += 1\n"
            "        stk.append(u); on_stk.add(u)\n"
            "        for v in sorted(adj.get(u, ())):\n"
            "            if v not in disc:\n"
            "                dfs(v); low[u] = min(low[u], low[v])\n"
            "            elif v in on_stk:\n"
            "                low[u] = min(low[u], disc[v])\n"
            "        if low[u] == disc[u]:\n"
            "            comp: List[str] = []\n"
            "            while True:\n"
            "                w = stk.pop(); on_stk.remove(w); comp.append(w)\n"
            "                if w == u: break\n"
            "            if len(comp) > 1 or (comp[0] in adj.get(comp[0], ())):\n"
            "                cycles.append(sorted(comp))\n"
            "    for m in sorted(mods):\n"
            "        if m not in disc:\n"
            "            dfs(m)\n"
            "    return sorted(edges), sorted(cycles)\n"
        ),
    ),
    _mk_a(
        "w3_ast_undefined_name_scope_check",
        "parsing_compilers",
        "hard",
        "Lexical Scope & Undefined Variable Analyzer for Python Functions (LEGB Rules)",
        "Walk each top-level function in `source: str` tracking module-level globals (`def`/`class`/top-level assignments/imports), builtins, function params, comprehension loop targets, `except as`, and local assignments (`Store` targets across the function body = local scope!), returning sorted `[(lineno, var_name)]` for any `Load` reference unbound in enclosing lexical scopes.",
        "find_undefined_names",
        "O(N) lexical-scope AST walk",
        ["ast", "lexical-scope", "undefined-variables", "static-analysis"],
        [
            "src = 'G = 10\\ndef f(x):\\n    y = x + G + missing_var\\n    return y'\nassert find_undefined_names(src) == [(3, 'missing_var')]",
            "src = 'def f(xs):\\n    return [v * 2 for v in xs if v > 0]'\nassert find_undefined_names(src) == []",
            "src = 'def f():\\n    return len([1, 2])'\nassert find_undefined_names(src) == []",
            "src = 'def f():\\n    x = y\\n    y = 1'\nassert find_undefined_names(src) == []",
            "assert find_undefined_names('') == []",
        ],
        (
            "1. Pre-collect module-level bound symbols (top-level assignments, `def`/`class`, `import`/`from import`) plus safe core Python builtins.\n"
            "2. Python function-scope binding invariant: ANY variable assigned (`Store`) or bound (`for`, `with as`, `except`, params) anywhere inside a function belongs to that function's local namespace (`locals`), while comprehension variables bind cleanly inside their `comprehension` generator scope!\n"
            "3. Report any `ast.Name(ctx=Load)` outside defined module/local/builtin/comprehension scopes sorted by `(lineno, name)`.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "import ast\n"
            "from typing import List, Set, Tuple\n\n"
            "_BUILTINS = frozenset({'abs', 'all', 'any', 'bool', 'dict', 'enumerate', 'float', 'int', 'isinstance', 'len', 'list', 'max', 'min', 'print', 'range', 'round', 'set', 'sorted', 'str', 'sum', 'tuple', 'zip', 'True', 'False', 'None', 'ValueError', 'TypeError', 'KeyError', 'Exception'})\n\n\n"
            "def find_undefined_names(source: str) -> List[Tuple[int, str]]:\n"
            '    """Detect undefined variable Load references under Python LEGB function scoping."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    mod_defs: Set[str] = set(_BUILTINS)\n"
            "    for st in tree.body:\n"
            "        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):\n"
            "            mod_defs.add(st.name)\n"
            "        elif isinstance(st, ast.Import):\n"
            "            for al in st.names:\n"
            "                mod_defs.add(al.asname or al.name.split('.')[0])\n"
            "        elif isinstance(st, ast.ImportFrom):\n"
            "            for al in st.names:\n"
            "                mod_defs.add(al.asname or al.name)\n"
            "        elif isinstance(st, ast.Assign):\n"
            "            for tgt in st.targets:\n"
            "                if isinstance(tgt, ast.Name):\n"
            "                    mod_defs.add(tgt.id)\n"
            "    bad: Set[Tuple[int, str]] = set()\n"
            "    for fn in tree.body:\n"
            "        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "            continue\n"
            "        fn_locals: Set[str] = {p.arg for p in list(fn.args.posonlyargs) + list(fn.args.args) + list(fn.args.kwonlyargs)}\n"
            "        if fn.args.vararg: fn_locals.add(fn.args.vararg.arg)\n"
            "        if fn.args.kwarg: fn_locals.add(fn.args.kwarg.arg)\n"
            "        for n in ast.walk(fn):\n"
            "            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):\n"
            "                fn_locals.add(n.id)\n"
            "            elif isinstance(n, ast.ExceptHandler) and n.name:\n"
            "                fn_locals.add(n.name)\n"
            "        known = mod_defs | fn_locals\n"
            "        for n in ast.walk(fn):\n"
            "            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in known:\n"
            "                bad.add((n.lineno, n.id))\n"
            "    return sorted(bad)\n"
        ),
    ),
    _mk_a(
        "w3_ast_canonical_alpha_normalize",
        "parsing_compilers",
        "medium",
        "Alpha-Renamed Canonical AST Structural Clone Fingerprint (Variable-Name Agnostic)",
        "Parse two Python function sources `src_a` and `src_b`, strip docstrings and type annotations, alpha-rename all local parameter/variable identifiers sequentially (`v1, v2, ...`) in AST traversal order, and return `(fp_a == fp_b, fp_a, fp_b)` catching variable-renamed code clones!",
        "compare_ast_clones",
        "O(N) AST canonicalizer + SHA-256",
        ["ast", "clone-detection", "alpha-renaming", "fingerprinting"],
        [
            "a = 'def add(x: int, y: int) -> int:\\n    \"\"\"Sum.\"\"\"\\n    res = x + y\\n    return res'\nb = 'def sum_two(p, q):\\n    total = p + q\\n    return total'\nassert compare_ast_clones(a, b)[0] is True",
            "a = 'def f(x): return x + 1'\nb = 'def g(x): return x + 2'\nassert compare_ast_clones(a, b)[0] is False",
            "a = 'def f(x): return x * 2'\nb = 'def g(x): return 2 * x'\nassert compare_ast_clones(a, b)[0] is False",
            "a = 'def f(): pass'\nb = 'def h(): pass'\nassert compare_ast_clones(a, b)[0] is True",
            "a = 'def f(a): return a'\nassert len(compare_ast_clones(a, a)[1]) == 24",
        ],
        (
            "1. Parse each snippet via `ast.parse` and run a stateful `NodeTransformer` resetting function names to `'fn'`, clearing return/arg annotations, and dropping leading docstring `Expr(Constant(str))`.\n"
            "2. Alpha-equivalence invariant: map each encountered parameter and `Store` variable deterministically to `'v1', 'v2', ...` while substituting matching `Load` references, then hash `ast.dump(..., annotate_fields=False)` with SHA-256!\n"
            "3. Preserve exact operators and literal constants so `x + 1` vs `x + 2` remain distinct.\n"
            "4. Complexity: O(|AST|) time and space."
        ),
        (
            "import ast\n"
            "import hashlib\n"
            "from typing import Dict, Tuple\n\n\n"
            "class _AlphaCanon(ast.NodeTransformer):\n"
            "    def __init__(self) -> None:\n"
            "        self.env: Dict[str, str] = {}\n"
            "        self.k = 0\n\n"
            "    def _id(self, name: str) -> str:\n"
            "        if name not in self.env:\n"
            "            self.k += 1\n"
            "            self.env[name] = f'v{self.k}'\n"
            "        return self.env[name]\n\n"
            "    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:\n"
            "        node.name = 'fn'\n"
            "        node.returns = None\n"
            "        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):\n"
            "            node.body = node.body[1:] or [ast.Pass()]\n"
            "        return self.generic_visit(node)\n\n"
            "    def visit_arg(self, node: ast.arg) -> ast.AST:\n"
            "        node.arg = self._id(node.arg)\n"
            "        node.annotation = None\n"
            "        return node\n\n"
            "    def visit_Name(self, node: ast.Name) -> ast.AST:\n"
            "        if isinstance(node.ctx, ast.Store):\n"
            "            node.id = self._id(node.id)\n"
            "        elif node.id in self.env:\n"
            "            node.id = self.env[node.id]\n"
            "        return node\n\n\n"
            "def compare_ast_clones(src_a: str, src_b: str) -> Tuple[bool, str, str]:\n"
            '    """Compare two Python snippets via alpha-renamed docstring-stripped AST fingerprints."""\n'
            "    def fp(s: str) -> str:\n"
            "        t = _AlphaCanon().visit(ast.parse(s))\n"
            "        return hashlib.sha256(ast.dump(t, annotate_fields=False).encode('utf-8')).hexdigest()[:24]\n"
            "    fa, fb = fp(src_a), fp(src_b)\n"
            "    return fa == fb, fa, fb\n"
        ),
    ),
    _mk_a(
        "w3_ast_sql_concat_fstring_taint",
        "security_defensive",
        "medium",
        "Python AST SQL-Injection SAST Detector (F-String / `%` / `+` Inside `.execute()`)",
        "Audit Python `source: str` via `ast` flagging any `.execute(...)` or `.executemany(...)` call whose first SQL argument is NOT a plain string literal (e.g., `ast.JoinedStr` f-string, `%` formatting `BinOp(Mod)`, `+` concatenation `BinOp(Add)`, or `.format(...)` call!), returning sorted line numbers.",
        "find_sqli_ast_lines",
        "O(N) AST sink scan and O(hits) space",
        ["ast", "sqli", "sast", "taint-analysis"],
        [
            "src = 'cur.execute(\"SELECT * FROM u WHERE id = ?\", (uid,))\\ncur.execute(f\"SELECT * FROM u WHERE id = {uid}\")\\ncur.execute(\"SELECT \" + col)'\nassert find_sqli_ast_lines(src) == [2, 3]",
            "src = 'cur.execute(\"SELECT * FROM t WHERE a = ?\", (x,))'\nassert find_sqli_ast_lines(src) == []",
            "src = 'cur.executemany(\"INSERT INTO t VALUES (?)\", rows)'\nassert find_sqli_ast_lines(src) == []",
            "src = 'cur.execute(\"SELECT %s\" % name)'\nassert find_sqli_ast_lines(src) == [1]",
            "src = 'cur.execute(\"SELECT {}\".format(x))'\nassert find_sqli_ast_lines(src) == [1]",
        ],
        (
            "1. Locate all `ast.Call` nodes whose attribute name is `'execute'` or `'executemany'` with `len(args) >= 1`.\n"
            "2. Safe-constant literal invariant: allow `args[0]` ONLY if it is a pure static `ast.Constant(str)` (or a `ast.Name` skipped? Here enforce strict static `Constant(str)` vs dynamic `JoinedStr`, `BinOp(Add|Mod)`, or `.format()` Call!) flagging dynamic SQL string construction immediately!\n"
            "3. Sort offending line numbers cleanly.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "import ast\n"
            "from typing import List\n\n\n"
            "def find_sqli_ast_lines(source: str) -> List[int]:\n"
            '    """Flag dynamic SQL string construction inside .execute()/.executemany() via AST."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    lines: List[int] = []\n"
            "    for node in ast.walk(tree):\n"
            "        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):\n"
            "            if node.func.attr in ('execute', 'executemany') and node.args:\n"
            "                sql = node.args[0]\n"
            "                is_static = isinstance(sql, ast.Constant) and isinstance(sql.value, str)\n"
            "                if not is_static:\n"
            "                    lines.append(node.lineno)\n"
            "    return sorted(set(lines))\n"
        ),
    ),
    _mk_a(
        "w3_ast_kwarg_call_signature_check",
        "type_systems",
        "medium",
        "Static Python Call-Site Signature & Unknown-Keyword Validator via AST",
        "Given Python `source: str` defining top-level functions and calls to those functions within the same module, check each direct call `f(...)` for missing required positional args, too many positional args (when no `*args`), or unknown keyword args (when no `**kwargs`), returning sorted `[(lineno, func_name, error_code)]`.",
        "check_call_signatures_ast",
        "O(N) AST bind check and O(errors) space",
        ["ast", "signature-check", "type-checking", "static-analysis"],
        [
            "src = 'def add(a, b=1): return a + b\\nadd(1)\\nadd(1, 2, 3)\\nadd(1, bad=9)\\nadd()'\nassert check_call_signatures_ast(src) == [(3, 'add', 'too_many_pos'), (4, 'add', 'unknown_kw'), (5, 'add', 'missing_arg')]",
            "src = 'def flex(*a, **kw): pass\\nflex(1, 2, x=3)'\nassert check_call_signatures_ast(src) == []",
            "src = 'def kw_only(a, *, flag): pass\\nkw_only(1, 2)'\nassert check_call_signatures_ast(src) == [(2, 'kw_only', 'missing_arg'), (2, 'kw_only', 'too_many_pos')]",
            "assert check_call_signatures_ast('') == []",
            "src = 'def f(x, y): pass\\nf(y=2, x=1)'\nassert check_call_signatures_ast(src) == []",
        ],
        (
            "1. Extract each top-level function's signature `(pos_names, req_pos_count, kwonly_req, all_kw_names, has_vararg, has_kwarg)`.\n"
            "2. Python argument-binding invariant: skip calls containing `*star` / `**dstar` unpacking; check positional count against `len(pos_names)` (`too_many_pos` if no `*args`), reject unknown keyword names (`unknown_kw` if no `**kwargs`), and verify all required positional slots without defaults AND required `kwonlyargs` are bound by either position or keyword (`missing_arg`)!\n"
            "3. Sort findings by `(lineno, func_name, error_code)`.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "import ast\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def check_call_signatures_ast(source: str) -> List[Tuple[int, str, str]]:\n"
            '    """Check intra-module calls against top-level function signatures via AST."""\n'
            "    if not source.strip():\n"
            "        return []\n"
            "    tree = ast.parse(source)\n"
            "    sigs: Dict[str, Tuple[List[str], int, Set[str], Set[str], bool, bool]] = {}\n"
            "    for fn in tree.body:\n"
            "        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):\n"
            "            continue\n"
            "        pos = [a.arg for a in list(fn.args.posonlyargs) + list(fn.args.args)]\n"
            "        req_pos = len(pos) - len(fn.args.defaults)\n"
            "        kwo_req = {a.arg for a, d in zip(fn.args.kwonlyargs, fn.args.kw_defaults) if d is None}\n"
            "        all_kw = {a.arg for a in fn.args.args} | {a.arg for a in fn.args.kwonlyargs}\n"
            "        sigs[fn.name] = (pos, req_pos, kwo_req, all_kw, fn.args.vararg is not None, fn.args.kwarg is not None)\n"
            "    errs: Set[Tuple[int, str, str]] = set()\n"
            "    for node in ast.walk(tree):\n"
            "        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):\n"
            "            continue\n"
            "        fname = node.func.id\n"
            "        if fname not in sigs:\n"
            "            continue\n"
            "        if any(isinstance(a, ast.Starred) for a in node.args) or any(k.arg is None for k in node.keywords):\n"
            "            continue\n"
            "        pos, req_pos, kwo_req, all_kw, has_v, has_kw = sigs[fname]\n"
            "        npos = len(node.args)\n"
            "        if not has_v and npos > len(pos):\n"
            "            errs.add((node.lineno, fname, 'too_many_pos'))\n"
            "        bound_kw = {k.arg for k in node.keywords if k.arg is not None}\n"
            "        if not has_kw and any(k not in all_kw for k in bound_kw):\n"
            "            errs.add((node.lineno, fname, 'unknown_kw'))\n"
            "        missing_pos = any(i >= npos and pos[i] not in bound_kw for i in range(req_pos))\n"
            "        missing_kwo = any(k not in bound_kw for k in kwo_req)\n"
            "        if missing_pos or missing_kwo:\n"
            "            errs.add((node.lineno, fname, 'missing_arg'))\n"
            "    return sorted(errs)\n"
        ),
    ),
    _mk_a(
        "w3_ast_recursion_depth_tail_check",
        "parsing_compilers",
        "easy",
        "AST Direct vs Tail-Recursive Function Classifier (`TAIL` / `NON_TAIL` / `ITERATIVE`)",
        "Inspect top-level `FunctionDef` nodes in `source: str` classifying each function as `'ITERATIVE'` (no self-calls), `'TAIL'` (every self-call appears directly as the value of `return self(...)`), or `'NON_TAIL'` (self-call inside arithmetic, loop, or non-return expression).",
        "classify_recursion_style",
        "O(N) AST self-call audit",
        ["ast", "tail-recursion", "compilers", "static-analysis"],
        [
            "src = 'def fac_tr(n, acc=1):\\n    if n <= 1: return acc\\n    return fac_tr(n - 1, acc * n)\\ndef fac_nt(n):\\n    return 1 if n <= 1 else n * fac_nt(n - 1)\\ndef plain(x):\\n    return x + 1'\nassert classify_recursion_style(src) == {'fac_tr': 'TAIL', 'fac_nt': 'NON_TAIL', 'plain': 'ITERATIVE'}",
            "src = 'def f(n):\\n    f(n - 1)\\n    return 0'\nassert classify_recursion_style(src) == {'f': 'NON_TAIL'}",
            "assert classify_recursion_style('') == {}",
            "src = 'def g(x):\\n    return g(g(x))'\nassert classify_recursion_style(src) == {'g': 'NON_TAIL'}",
            "src = 'def ping(n):\\n    return 0 if n == 0 else ping(n - 1)'\nassert classify_recursion_style(src) == {'ping': 'ITERATIVE'} or classify_recursion_style(src) == {'ping': 'TAIL'}",
        ],
        (
            "1. Locate all `ast.Call` nodes inside each `fn` invoking `fn.name` directly.\n"
            "2. Tail-position invariant: identify direct tail `Call` objects sitting exclusively as `Return.value` (or direct branches of `IfExp` inside `Return.value`, verifying NO nested self-calls inside arguments like `g(g(x))`!), classifying zero self-calls as `'ITERATIVE'`, all tail self-calls as `'TAIL'`, and any non-tail self-call as `'NON_TAIL'`!\n"
            "3. Guard nested expressions cleanly via `id(call_node)` tracking.\n"
            "4. Complexity: O(|AST|) time."
        ),
        (
            "import ast\n"
            "from typing import Dict, Set\n\n\n"
            "def classify_recursion_style(source: str) -> Dict[str, str]:\n"
            '    """Classify top-level Python functions as ITERATIVE, TAIL, or NON_TAIL recursive via AST."""\n'
            "    if not source.strip():\n"
            "        return {}\n"
            "    tree = ast.parse(source)\n"
            "    out: Dict[str, str] = {}\n"
            "    for fn in tree.body:\n"
            "        if not isinstance(fn, ast.FunctionDef):\n"
            "            continue\n"
            "        tail_ids: Set[int] = set()\n"
            "        def mark_tail(expr: ast.AST) -> None:\n"
            "            if isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name) and expr.func.id == fn.name:\n"
            "                tail_ids.add(id(expr))\n"
            "            elif isinstance(expr, ast.IfExp):\n"
            "                mark_tail(expr.body)\n"
            "                mark_tail(expr.orelse)\n"
            "        for n in ast.walk(fn):\n"
            "            if isinstance(n, ast.Return) and n.value is not None:\n"
            "                mark_tail(n.value)\n"
            "        calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == fn.name]\n"
            "        if not calls:\n"
            "            out[fn.name] = 'ITERATIVE'\n"
            "        elif all(id(c) in tail_ids for c in calls):\n"
            "            out[fn.name] = 'TAIL'\n"
            "        else:\n"
            "            out[fn.name] = 'NON_TAIL'\n"
            "    return out\n"
        ),
    ),
]
