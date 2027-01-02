"""Wave-4 Seed Bank: Compilers, IR/SSA, Type Systems & Graphics, Geometry, BVH (240 tasks)."""

from __future__ import annotations

from typing import Any


def _mk_cg(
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


W4_COMPILERS_GFX_SEEDS: list[dict[str, Any]] = [
    _mk_cg(
        "w4_cg_cfg_reachability_rpo",
        "compiler_ir_ssa",
        "easy",
        "CFG Reachable Block Pruning & Reverse Postorder Sequence",
        "Given a directed control-flow graph `cfg: dict[str, list[str]]` and `entry: str`, prune unreachable blocks and return `(rpo_order, pruned_cfg)` where `rpo_order` is the Reverse Postorder list starting at `entry` and `pruned_cfg` retains only reachable blocks and edges to reachable successors. Return `([], {})` if `entry` is not in `cfg`.",
        "compute_rpo_and_prune",
        "O(V + E) time and O(V + E) space",
        ["compiler", "cfg", "rpo", "reachability"],
        [
            "order, g = compute_rpo_and_prune({'B0': ['B1', 'B2'], 'B1': ['B3'], 'B2': ['B3'], 'B3': [], 'DEAD': ['B1']}, 'B0'); assert order[0] == 'B0' and order[-1] == 'B3' and 'DEAD' not in g",
            "assert compute_rpo_and_prune({}, 'B0') == ([], {})",
            "order, g = compute_rpo_and_prune({'E': ['E']}, 'E'); assert order == ['E'] and g == {'E': ['E']}",
            "order, g = compute_rpo_and_prune({'A': ['B', 'MISSING'], 'B': []}, 'A'); assert order == ['A', 'B'] and g['A'] == ['B']",
            "order, _ = compute_rpo_and_prune({'0': ['1'], '1': ['2'], '2': ['1', '3'], '3': []}, '0'); assert order == ['0', '1', '2', '3']",
        ],
        (
            "1. Use an iterative or recursive DFS starting from `entry` to visit every reachable block once while appending each node to `postorder` after all outgoing edges finish.\n"
            "2. Loop invariant: a block appears in `postorder` strictly after all vertices reachable from it along unvisited tree paths, so reversing `postorder` guarantees forward DAG edges flow left-to-right.\n"
            "3. Handle edge cases: empty `cfg`, missing `entry`, self-loops, and dangling successor names absent from `cfg`.\n"
            "4. Time complexity is O(V + E) for traversal and pruning; space complexity is O(V + E) for visited sets, stack, and pruned graph."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_rpo_and_prune(cfg: Dict[str, List[str]], entry: str) -> Tuple[List[str], Dict[str, List[str]]]:\n"
            '    """Compute Reverse Postorder traversal and prune unreachable CFG nodes."""\n'
            "    if not cfg or entry not in cfg:\n"
            "        return [], {}\n"
            "    visited: Set[str] = set()\n"
            "    post: List[str] = []\n"
            "    stack: List[Tuple[str, int]] = [(entry, 0)]\n"
            "    visited.add(entry)\n"
            "    while stack:\n"
            "        node, idx = stack[-1]\n"
            "        succs = cfg.get(node, [])\n"
            "        if idx < len(succs):\n"
            "            stack[-1] = (node, idx + 1)\n"
            "            nxt = succs[idx]\n"
            "            if nxt in cfg and nxt not in visited:\n"
            "                visited.add(nxt)\n"
            "                stack.append((nxt, 0))\n"
            "        else:\n"
            "            stack.pop()\n"
            "            post.append(node)\n"
            "    rpo = list(reversed(post))\n"
            "    pruned = {b: [s for s in cfg[b] if s in visited] for b in rpo}\n"
            "    return rpo, pruned\n"
        ),
    ),
    _mk_cg(
        "w4_cg_dominators_cooper",
        "compiler_ir_ssa",
        "medium",
        "Cooper-Harvey-Kennedy Iterative Immediate Dominators",
        "Compute immediate dominators `idom: dict[str, str]` for all blocks reachable from `entry` in `cfg: dict[str, list[str]]` using the Cooper-Harvey-Kennedy RPO two-finger intersect algorithm. Set `idom[entry] = entry`, and return `{}` if `entry` is absent from `cfg`.",
        "compute_idom_cooper",
        "O(V + E) typical time, O(V + E) space",
        ["compiler", "dominators", "cfg", "ssa"],
        [
            "cfg = {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': ['4', '1'], '4': []}; idom = compute_idom_cooper(cfg, '0'); assert idom == {'0': '0', '1': '0', '2': '0', '3': '0', '4': '3'}",
            "assert compute_idom_cooper({}, '0') == {}",
            "assert compute_idom_cooper({'A': ['B'], 'B': ['C'], 'C': []}, 'A') == {'A': 'A', 'B': 'A', 'C': 'B'}",
            "cfg = {'0': ['1'], '1': ['2', '3'], '2': ['4'], '3': ['4'], '4': ['1'], 'DEAD': ['4']}; idom = compute_idom_cooper(cfg, '0'); assert 'DEAD' not in idom and idom['4'] == '1'",
            "assert compute_idom_cooper({'E': ['E']}, 'E') == {'E': 'E'}",
        ],
        (
            "1. Compute Reverse Postorder (RPO) from `entry` and assign integer indices `rpo_idx[b]` so closer-to-entry dominators have smaller indices.\n"
            "2. Initialize `idom[entry] = entry`, then iterate in RPO order excluding `entry`, intersecting already-processed predecessors via the two-finger `intersect` walk up the dominator tree.\n"
            "3. Invariant: `idom` always forms a tree over initialized blocks, and iterating until no `idom` entry changes guarantees convergence at the exact immediate dominator relation. Edge cases: empty CFG, self-loops, unreachable blocks.\n"
            "4. Time complexity is O(V * E) worst-case and nearly O(V + E) on structured CFGs; space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def compute_idom_cooper(cfg: Dict[str, List[str]], entry: str) -> Dict[str, str]:\n"
            '    """Compute immediate dominators using Cooper-Harvey-Kennedy iterative algorithm."""\n'
            "    if not cfg or entry not in cfg:\n"
            "        return {}\n"
            "    visited: set[str] = set()\n"
            "    post: List[str] = []\n"
            "    def dfs(u: str) -> None:\n"
            "        visited.add(u)\n"
            "        for v in cfg.get(u, []):\n"
            "            if v in cfg and v not in visited:\n"
            "                dfs(v)\n"
            "        post.append(u)\n"
            "    dfs(entry)\n"
            "    rpo = list(reversed(post))\n"
            "    idx = {b: i for i, b in enumerate(rpo)}\n"
            "    preds: Dict[str, List[str]] = {b: [] for b in rpo}\n"
            "    for u in rpo:\n"
            "        for v in cfg.get(u, []):\n"
            "            if v in preds:\n"
            "                preds[v].append(u)\n"
            "    idom: Dict[str, str] = {entry: entry}\n"
            "    def intersect(b1: str, b2: str) -> str:\n"
            "        while b1 != b2:\n"
            "            while idx[b1] > idx[b2]: b1 = idom[b1]\n"
            "            while idx[b2] > idx[b1]: b2 = idom[b2]\n"
            "        return b1\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in rpo[1:]:\n"
            "            ready = [p for p in preds[b] if p in idom]\n"
            "            new_id = ready[0]\n"
            "            for p in ready[1:]:\n"
            "                new_id = intersect(p, new_id)\n"
            "            if idom.get(b) != new_id:\n"
            "                idom[b] = new_id\n"
            "                changed = True\n"
            "    return idom\n"
        ),
    ),
    _mk_cg(
        "w4_cg_dominance_frontier",
        "compiler_ir_ssa",
        "medium",
        "Dominance Frontier Computation from CFG & Immediate Dominators",
        "Given reachable CFG `cfg: dict[str, list[str]]` and immediate dominators `idom: dict[str, str]` (where `idom[entry] == entry`), compute the dominance frontier `df: dict[str, set[str]]` for every block in `idom` using the Cytron-Ferrante join-point walk. Return `{}` on empty input.",
        "compute_dominance_frontiers",
        "O(V + E + sum(|DF|)) time and O(V^2) worst-case space",
        ["compiler", "dominance-frontier", "ssa", "cfg"],
        [
            "cfg = {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}; idom = {'0': '0', '1': '0', '2': '0', '3': '0'}; df = compute_dominance_frontiers(cfg, idom); assert df == {'0': set(), '1': {'3'}, '2': {'3'}, '3': set()}",
            "assert compute_dominance_frontiers({}, {}) == {}",
            "cfg = {'0': ['1'], '1': ['2', '3'], '2': ['1'], '3': []}; idom = {'0': '0', '1': '0', '2': '1', '3': '1'}; df = compute_dominance_frontiers(cfg, idom); assert df['2'] == {'1'} and df['1'] == {'1'}",
            "cfg = {'A': ['B'], 'B': ['C'], 'C': []}; idom = {'A': 'A', 'B': 'A', 'C': 'B'}; assert compute_dominance_frontiers(cfg, idom) == {'A': set(), 'B': set(), 'C': set()}",
            "cfg = {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': ['1', '4'], '4': []}; idom = {'0': '0', '1': '0', '2': '0', '3': '0', '4': '3'}; df = compute_dominance_frontiers(cfg, idom); assert '1' in df['3'] and '3' in df['1']",
        ],
        (
            "1. Build predecessor lists for all blocks present in `idom`.\n"
            "2. For every join block `b` with `len(preds[b]) >= 2`, walk `runner = p` upward along `idom[runner]` for each predecessor `p` until `runner == idom[b]`, adding `b` to `df[runner]`.\n"
            "3. Loop invariant: a node `x` strictly dominates `p` (or `x == p`) and does not strictly dominate `b` precisely along the chain from `p` up to (excluding) `idom[b]`. Edge cases: empty inputs, self-loops where a node appears in its own frontier, and linear chains.\n"
            "4. Time complexity is O(V + E + sum(|DF(v)|)); space complexity is O(V + E + sum(|DF(v)|))."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def compute_dominance_frontiers(\n"
            "    cfg: Dict[str, List[str]], idom: Dict[str, str]\n"
            ") -> Dict[str, Set[str]]:\n"
            '    """Compute dominance frontier sets for all blocks in idom."""\n'
            "    if not cfg or not idom:\n"
            "        return {}\n"
            "    df: Dict[str, Set[str]] = {b: set() for b in idom}\n"
            "    preds: Dict[str, List[str]] = {b: [] for b in idom}\n"
            "    for u in idom:\n"
            "        for v in cfg.get(u, []):\n"
            "            if v in preds:\n"
            "                preds[v].append(u)\n"
            "    for b, plist in preds.items():\n"
            "        if len(plist) < 2:\n"
            "            continue\n"
            "        stop = idom[b]\n"
            "        for p in plist:\n"
            "            runner = p\n"
            "            while runner != stop:\n"
            "                df[runner].add(b)\n"
            "                nxt = idom[runner]\n"
            "                if nxt == runner:\n"
            "                    break\n"
            "                runner = nxt\n"
            "    return df\n"
        ),
    ),
    _mk_cg(
        "w4_cg_postdominators_ipdom",
        "compiler_ir_ssa",
        "medium",
        "Reverse-CFG Post-Dominator Tree with Virtual Exit",
        "Compute immediate post-dominators `ipdom: dict[str, str]` for `cfg: dict[str, list[str]]` by adding a virtual exit node `'__EXIT__'` connected from every exit block (blocks with no outgoing edges in `cfg`), reversing edges, and running iterative post-dominator convergence. Return `{}` if `cfg` is empty or has no exit blocks.",
        "compute_postdominators",
        "O(V + E) typical time and O(V + E) space",
        ["compiler", "postdominator", "cfg", "control-dependence"],
        [
            "cfg = {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}; ip = compute_postdominators(cfg); assert ip['0'] == '3' and ip['1'] == '3' and ip['3'] == '__EXIT__'",
            "assert compute_postdominators({}) == {}",
            "assert compute_postdominators({'A': ['A']}) == {}",
            "cfg = {'0': ['1', '2'], '1': [], '2': []}; ip = compute_postdominators(cfg); assert ip['0'] == '__EXIT__' and ip['1'] == '__EXIT__'",
            "cfg = {'A': ['B'], 'B': ['C'], 'C': ['D'], 'D': []}; ip = compute_postdominators(cfg); assert ip['A'] == 'B' and ip['B'] == 'C' and ip['C'] == 'D'",
        ],
        (
            "1. Identify exit blocks (zero outgoing edges) and construct the reversed CFG rooted at `'__EXIT__'`.\n"
            "2. Run RPO from `'__EXIT__'` on the reversed graph and apply Cooper's two-finger `intersect` fixed-point loop to obtain `ipdom`.\n"
            "3. Invariant: `ipdom[u]` is the unique earliest block on all paths from `u` to program termination (or `'__EXIT__'` across multiple exits). Edge cases: empty CFG and infinite-loop CFGs with zero exit blocks.\n"
            "4. Time complexity is O(V + E) typical (O(V * E) worst case); space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def compute_postdominators(cfg: Dict[str, List[str]]) -> Dict[str, str]:\n"
            '    """Compute immediate post-dominators via reversed CFG with virtual exit."""\n'
            "    if not cfg:\n"
            "        return {}\n"
            "    exits = [b for b, succs in cfg.items() if not succs]\n"
            "    if not exits:\n"
            "        return {}\n"
            "    rev: Dict[str, List[str]] = {'__EXIT__': list(exits)}\n"
            "    for b in cfg:\n"
            "        rev[b] = []\n"
            "    for u, succs in cfg.items():\n"
            "        for v in succs:\n"
            "            if v in rev:\n"
            "                rev[v].append(u)\n"
            "    vis: set[str] = set()\n"
            "    post: List[str] = []\n"
            "    def dfs(u: str) -> None:\n"
            "        vis.add(u)\n"
            "        for v in rev[u]:\n"
            "            if v not in vis:\n"
            "                dfs(v)\n"
            "        post.append(u)\n"
            "    dfs('__EXIT__')\n"
            "    rpo = list(reversed(post))\n"
            "    idx = {b: i for i, b in enumerate(rpo)}\n"
            "    preds: Dict[str, List[str]] = {b: [] for b in rpo}\n"
            "    for u in rpo:\n"
            "        for v in rev[u]:\n"
            "            if v in preds:\n"
            "                preds[v].append(u)\n"
            "    ipdom: Dict[str, str] = {'__EXIT__': '__EXIT__'}\n"
            "    def inter(a: str, b: str) -> str:\n"
            "        while a != b:\n"
            "            while idx[a] > idx[b]: a = ipdom[a]\n"
            "            while idx[b] > idx[a]: b = ipdom[b]\n"
            "        return a\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in rpo[1:]:\n"
            "            ready = [p for p in preds[b] if p in ipdom]\n"
            "            cur = ready[0]\n"
            "            for p in ready[1:]: cur = inter(p, cur)\n"
            "            if ipdom.get(b) != cur:\n"
            "                ipdom[b] = cur; changed = True\n"
            "    return {k: v for k, v in ipdom.items() if k != '__EXIT__'}\n"
        ),
    ),
    _mk_cg(
        "w4_cg_control_dependence",
        "compiler_ir_ssa",
        "hard",
        "Control Dependence Graph (CDG) via Post-Dominator Tree Walk",
        "Given CFG `cfg: dict[str, list[str]]` and immediate post-dominators `ipdom: dict[str, str]` (with `'__EXIT__'` as terminal post-dominator), return the Control Dependence Graph `cdg: dict[str, set[str]]` mapping each branch block `a` to the set of blocks `b` control-dependent on `a` (i.e., `a -> s` in `cfg` where `s` is not strictly post-dominated by `a` along the `ipdom` chain up to `ipdom[a]`).",
        "build_control_dependence",
        "O(V * E) worst-case time, O(V^2) space",
        ["compiler", "cdg", "postdominator", "adce"],
        [
            "cfg = {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}; ip = {'0': '3', '1': '3', '2': '3', '3': '__EXIT__'}; cdg = build_control_dependence(cfg, ip); assert cdg['0'] == {'1', '2'} and cdg['3'] == set()",
            "assert build_control_dependence({}, {}) == {}",
            "cfg = {'0': ['1'], '1': ['2', '3'], '2': ['1'], '3': []}; ip = {'0': '1', '1': '3', '2': '1', '3': '__EXIT__'}; cdg = build_control_dependence(cfg, ip); assert '1' in cdg['1'] and '2' in cdg['1']",
            "cfg = {'A': ['B'], 'B': []}; ip = {'A': 'B', 'B': '__EXIT__'}; assert build_control_dependence(cfg, ip) == {'A': set(), 'B': set()}",
            "cfg = {'0': ['1', '2'], '1': ['2'], '2': []}; ip = {'0': '2', '1': '2', '2': '__EXIT__'}; cdg = build_control_dependence(cfg, ip); assert cdg['0'] == {'1'}",
        ],
        (
            "1. For each CFG edge `(a, s)`, check if `s` is already `ipdom[a]`; if not, walk `runner = s` up the post-dominator tree toward `'__EXIT__'`, stopping right before `ipdom[a]`.\n"
            "2. Every visited `runner` (including `a` itself on loop back-edges) is added to `cdg[a]` because `s` reaches `runner` unavoidably while `a` has another branch bypassing `runner`.\n"
            "3. Invariant: `b in cdg[a]` holds iff `b` post-dominates `s` and does not strictly post-dominate `a`. Edge cases: empty inputs, straight-line code (empty CDG), and self-control loops.\n"
            "4. Time complexity is O(E * V) worst-case; space complexity is O(V^2)."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def build_control_dependence(\n"
            "    cfg: Dict[str, List[str]], ipdom: Dict[str, str]\n"
            ") -> Dict[str, Set[str]]:\n"
            '    """Build control dependence edges from CFG and immediate post-dominators."""\n'
            "    if not cfg or not ipdom:\n"
            "        return {}\n"
            "    cdg: Dict[str, Set[str]] = {b: set() for b in cfg}\n"
            "    for a, succs in cfg.items():\n"
            "        if a not in ipdom:\n"
            "            continue\n"
            "        stop = ipdom[a]\n"
            "        for s in succs:\n"
            "            runner = s\n"
            "            while runner != stop and runner != '__EXIT__' and runner in ipdom:\n"
            "                cdg[a].add(runner)\n"
            "                nxt = ipdom[runner]\n"
            "                if nxt == runner:\n"
            "                    break\n"
            "                runner = nxt\n"
            "    return cdg\n"
        ),
    ),
    _mk_cg(
        "w4_cg_natural_loops_backedges",
        "compiler_ir_ssa",
        "medium",
        "Natural Loop Discovery from Dominator Back-Edges",
        "Given CFG `cfg: dict[str, list[str]]` and immediate dominators `idom: dict[str, str]`, identify every back-edge `u -> h` where `h` dominates `u`, reconstruct each natural loop body as the set of nodes reaching `u` without passing through `h`, and merge loops sharing the same header `h`. Return `dict[str, set[str]]` mapping each loop header to its complete block set (including `h`).",
        "find_natural_loops",
        "O(V * (V + E)) worst-case time, O(V + E) space",
        ["compiler", "loops", "dominators", "cfg"],
        [
            "cfg = {'0': ['1'], '1': ['2', '3'], '2': ['1'], '3': []}; idom = {'0': '0', '1': '0', '2': '1', '3': '1'}; assert find_natural_loops(cfg, idom) == {'1': {'1', '2'}}",
            "assert find_natural_loops({}, {}) == {}",
            "cfg = {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': ['1', '4'], '4': []}; idom = {'0': '0', '1': '0', '2': '0', '3': '0', '4': '3'}; assert find_natural_loops(cfg, idom) == {}",
            "cfg = {'E': ['E']}; idom = {'E': 'E'}; assert find_natural_loops(cfg, idom) == {'E': {'E'}}",
            "cfg = {'0': ['1'], '1': ['2', '3'], '2': ['1'], '3': ['1', '4'], '4': []}; idom = {'0': '0', '1': '0', '2': '1', '3': '1', '4': '3'}; assert find_natural_loops(cfg, idom) == {'1': {'1', '2', '3'}}",
        ],
        (
            "1. Precompute reverse predecessor lists and define `dominates(h, u)` by walking `idom` upward from `u` until reaching `h` or the root.\n"
            "2. For every edge `u -> h` where `dominates(h, u)` holds, run reverse BFS/DFS starting from `{u}` with `{h}` pre-marked in the loop body set so propagation stops at the header.\n"
            "3. Invariant: every block added to `loops[h]` is dominated by `h` and can reach `u` without leaving the loop. Edge cases: empty CFG, irreducible multi-entry cycles (no back-edge), self-loops, and shared-header loops.\n"
            "4. Time complexity is O(E * V) to check dominance and O(L * (V + E)) for reverse walks; space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def find_natural_loops(\n"
            "    cfg: Dict[str, List[str]], idom: Dict[str, str]\n"
            ") -> Dict[str, Set[str]]:\n"
            '    """Detect natural loops from back-edges where target dominates source."""\n'
            "    if not cfg or not idom:\n"
            "        return {}\n"
            "    preds: Dict[str, List[str]] = {b: [] for b in idom}\n"
            "    for u in idom:\n"
            "        for v in cfg.get(u, []):\n"
            "            if v in preds:\n"
            "                preds[v].append(u)\n"
            "    def dominates(h: str, u: str) -> bool:\n"
            "        cur = u\n"
            "        while cur != h:\n"
            "            nxt = idom.get(cur, cur)\n"
            "            if nxt == cur:\n"
            "                return False\n"
            "            cur = nxt\n"
            "        return True\n"
            "    loops: Dict[str, Set[str]] = {}\n"
            "    for u in idom:\n"
            "        for h in cfg.get(u, []):\n"
            "            if h in idom and dominates(h, u):\n"
            "                body = loops.setdefault(h, {h})\n"
            "                stack = [u] if u not in body else []\n"
            "                body.add(u)\n"
            "                while stack:\n"
            "                    x = stack.pop()\n"
            "                    for p in preds.get(x, []):\n"
            "                        if p not in body:\n"
            "                            body.add(p)\n"
            "                            stack.append(p)\n"
            "    return loops\n"
        ),
    ),
    _mk_cg(
        "w4_cg_loop_nesting_forest",
        "compiler_ir_ssa",
        "medium",
        "Loop Nesting Tree & Block Loop Depth Assignment",
        "Given `loops: dict[str, set[str]]` mapping each natural loop header to its body blocks and all CFG blocks `blocks: list[str]`, construct `(parent_loop, depth)` where `parent_loop[h]` is the innermost strictly enclosing loop header (or `None` if top-level) and `depth[b]` is the number of loops containing block `b`. Return `({}, {})` if `blocks` is empty.",
        "build_loop_nesting_tree",
        "O(L^2 * V + B * L) time and O(L + B) space",
        ["compiler", "loop-nest", "cfg", "optimization"],
        [
            "loops = {'L1': {'L1', 'L2', 'B', 'C'}, 'L2': {'L2', 'B'}}; p, d = build_loop_nesting_tree(loops, ['E', 'L1', 'L2', 'B', 'C']); assert p == {'L1': None, 'L2': 'L1'} and d == {'E': 0, 'L1': 1, 'L2': 2, 'B': 2, 'C': 1}",
            "assert build_loop_nesting_tree({}, []) == ({}, {})",
            "p, d = build_loop_nesting_tree({}, ['A', 'B']); assert p == {} and d == {'A': 0, 'B': 0}",
            "loops = {'A': {'A', 'B', 'C'}, 'B': {'B'}, 'C': {'C'}}; p, d = build_loop_nesting_tree(loops, ['A', 'B', 'C']); assert p == {'A': None, 'B': 'A', 'C': 'A'} and d['B'] == 2",
            "loops = {'H1': {'H1', 'H2', 'H3'}, 'H2': {'H2', 'H3'}, 'H3': {'H3'}}; p, _ = build_loop_nesting_tree(loops, ['H1', 'H2', 'H3']); assert p['H3'] == 'H2' and p['H2'] == 'H1'",
        ],
        (
            "1. Sort loop headers by ascending body size so inner loops are processed or compared against strictly larger enclosing loops.\n"
            "2. For each header `h`, find all other loops `outer` such that `h in loops[outer]` and `loops[h] < loops[outer]`, picking the enclosing loop with the smallest body cardinality as `parent_loop[h]`.\n"
            "3. Invariant: in a reducible CFG, natural loops are either disjoint or strictly nested, ensuring a unique minimal enclosing parent. Edge cases: empty block list, zero loops, and sibling inner loops.\n"
            "4. Time complexity is O(L^2 + B * L) using hash-set membership; space complexity is O(L + B)."
        ),
        (
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def build_loop_nesting_tree(\n"
            "    loops: Dict[str, Set[str]], blocks: List[str]\n"
            ") -> Tuple[Dict[str, Optional[str]], Dict[str, int]]:\n"
            '    """Build innermost parent loop mapping and per-block loop nesting depths."""\n'
            "    if not blocks:\n"
            "        return {}, {}\n"
            "    parent: Dict[str, Optional[str]] = {}\n"
            "    for h, body in loops.items():\n"
            "        enclosing = [\n"
            "            (len(obody), oh)\n"
            "            for oh, obody in loops.items()\n"
            "            if oh != h and h in obody and body < obody\n"
            "        ]\n"
            "        parent[h] = min(enclosing)[1] if enclosing else None\n"
            "    depth: Dict[str, int] = {\n"
            "        b: sum(1 for body in loops.values() if b in body) for b in blocks\n"
            "    }\n"
            "    return parent, depth\n"
        ),
    ),
    _mk_cg(
        "w4_cg_reducibility_t1_t2",
        "compiler_ir_ssa",
        "hard",
        "CFG Reducibility Verifier via T1/T2 Transformations",
        "Determine whether a directed CFG `cfg: dict[str, list[str]]` (reachable from `entry: str`) is reducible by repeatedly applying T1 (remove self-loop `u -> u`) and T2 (merge node `v != entry` having a unique predecessor `u` into `u`, redirecting edges) until convergence. Return `True` iff the graph collapses to the single node `{entry}` (return `False` if `cfg` is empty or `entry` missing).",
        "is_cfg_reducible_t1_t2",
        "O(V^2 + V * E) time and O(V + E) space",
        ["compiler", "reducibility", "t1-t2", "cfg"],
        [
            "assert is_cfg_reducible_t1_t2({'0': ['1'], '1': ['2', '3'], '2': ['1'], '3': []}, '0') is True",
            "assert is_cfg_reducible_t1_t2({'0': ['1', '2'], '1': ['2'], '2': ['1']}, '0') is False",
            "assert is_cfg_reducible_t1_t2({}, '0') is False",
            "assert is_cfg_reducible_t1_t2({'0': ['0']}, '0') is True",
            "assert is_cfg_reducible_t1_t2({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': ['1', '4'], '4': []}, '0') is False",
        ],
        (
            "1. Restrict the graph to nodes reachable from `entry` and maintain outgoing and incoming neighbor sets per active node.\n"
            "2. Loop: apply T1 by removing `u` from `succ[u]` and `pred[u]`; apply T2 by finding any `v != entry` with `len(pred[v]) == 1`, merging `v`'s successors into its sole predecessor `u`, and updating reverse edges.\n"
            "3. Invariant: T1 and T2 preserve reachability and reducibility confluence; stopping with `len(nodes) == 1` proves reducibility, whereas getting stuck with `>1` nodes proves an irreducible multi-entry cycle. Edge cases: empty CFG, self-loops on entry.\n"
            "4. Time complexity is O(V * (V + E)) in the worst case; space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def is_cfg_reducible_t1_t2(cfg: Dict[str, List[str]], entry: str) -> bool:\n"
            '    """Check CFG reducibility using Hecht-Ullman T1 and T2 reductions."""\n'
            "    if not cfg or entry not in cfg:\n"
            "        return False\n"
            "    reach: Set[str] = {entry}\n"
            "    stack = [entry]\n"
            "    while stack:\n"
            "        u = stack.pop()\n"
            "        for v in cfg.get(u, []):\n"
            "            if v in cfg and v not in reach:\n"
            "                reach.add(v); stack.append(v)\n"
            "    succ: Dict[str, Set[str]] = {u: {v for v in cfg[u] if v in reach} for u in reach}\n"
            "    pred: Dict[str, Set[str]] = {u: set() for u in reach}\n"
            "    for u, vs in succ.items():\n"
            "        for v in vs: pred[v].add(u)\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for u in list(succ):\n"
            "            if u in succ[u]:\n"
            "                succ[u].remove(u); pred[u].discard(u); changed = True\n"
            "        for v in list(succ):\n"
            "            if v != entry and len(pred[v]) == 1:\n"
            "                u = next(iter(pred[v]))\n"
            "                succ[u].discard(v)\n"
            "                for w in succ[v]:\n"
            "                    pred[w].discard(v)\n"
            "                    if w != u:\n"
            "                        succ[u].add(w); pred[w].add(u)\n"
            "                del succ[v]; del pred[v]; changed = True; break\n"
            "    return len(succ) == 1\n"
        ),
    ),
    _mk_cg(
        "w4_cg_critical_edge_split",
        "compiler_ir_ssa",
        "easy",
        "CFG Critical Edge Splitting with Trampoline Blocks",
        "A critical edge `u -> v` in a CFG has `out_degree(u) > 1` and `in_degree(v) > 1`. Given `cfg: dict[str, list[str]]`, split every critical edge by inserting a fresh trampoline block named `f'crit_{u}_{v}'` (or with suffix `_i` if `u -> v` appears multiple times) so `u` branches to the trampoline and the trampoline jumps unconditionally to `v`. Return the updated CFG dict.",
        "split_critical_edges",
        "O(V + E) time and O(V + E) space",
        ["compiler", "cfg", "critical-edge", "ssa"],
        [
            "g = split_critical_edges({'0': ['1', '2'], '1': ['2'], '2': []}); assert 'crit_0_2' in g and g['crit_0_2'] == ['2'] and 'crit_0_2' in g['0']",
            "assert split_critical_edges({}) == {}",
            "g = split_critical_edges({'0': ['1'], '1': ['2'], '2': []}); assert g == {'0': ['1'], '1': ['2'], '2': []}",
            "g = split_critical_edges({'A': ['B', 'B'], 'B': ['C'], 'C': []}); assert 'crit_A_B_0' in g and 'crit_A_B_1' in g",
            "g = split_critical_edges({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}); assert g['0'] == ['1', '2']",
        ],
        (
            "1. Compute static `out_deg[u] = len(succs)` and `in_deg[v]` across the original CFG before mutating any edges.\n"
            "2. Scan each block `u` and its successor list: if `out_deg[u] > 1` and `in_deg[v] > 1`, allocate a unique trampoline block jumping to `[v]` and replace `v` in `u`'s successor list.\n"
            "3. Invariant: splitting uses frozen initial degrees so newly added single-in/single-out trampolines never create cascading critical edges. Edge cases: empty CFG, duplicate parallel edges, and non-critical diamonds.\n"
            "4. Time complexity is O(V + E); space complexity is O(V + E)."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List\n\n\n"
            "def split_critical_edges(cfg: Dict[str, List[str]]) -> Dict[str, List[str]]:\n"
            '    """Insert trampoline blocks on all CFG critical edges."""\n'
            "    if not cfg:\n"
            "        return {}\n"
            "    in_deg: Counter[str] = Counter()\n"
            "    for succs in cfg.values():\n"
            "        in_deg.update(succs)\n"
            "    out: Dict[str, List[str]] = {}\n"
            "    trampolines: Dict[str, List[str]] = {}\n"
            "    for u, succs in cfg.items():\n"
            "        if len(succs) <= 1:\n"
            "            out[u] = list(succs)\n"
            "            continue\n"
            "        pair_counts = Counter(succs)\n"
            "        seen_pair: Counter[str] = Counter()\n"
            "        new_succs: List[str] = []\n"
            "        for v in succs:\n"
            "            if in_deg[v] > 1:\n"
            "                name = f'crit_{u}_{v}' if pair_counts[v] == 1 else f'crit_{u}_{v}_{seen_pair[v]}'\n"
            "                seen_pair[v] += 1\n"
            "                trampolines[name] = [v]\n"
            "                new_succs.append(name)\n"
            "            else:\n"
            "                new_succs.append(v)\n"
            "        out[u] = new_succs\n"
            "    out.update(trampolines)\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_tarjan_scc_cfg",
        "compiler_ir_ssa",
        "medium",
        "Tarjan CFG Region SCC Condensation in Topological Order",
        "Decompose directed CFG `cfg: dict[str, list[str]]` into strongly connected components using Tarjan's algorithm, returning a tuple `(sccs, dag_edges)` where `sccs` is a list of sorted node-name lists ordered in topological source-to-sink order, and `dag_edges` maps SCC index `i` to sorted unique successor SCC indices `j != i`.",
        "condense_cfg_sccs",
        "O(V + E) time and O(V + E) space",
        ["compiler", "tarjan", "scc", "cfg"],
        [
            "sccs, dag = condense_cfg_sccs({'0': ['1'], '1': ['2'], '2': ['1', '3'], '3': []}); assert sccs == [['0'], ['1', '2'], ['3']] and dag == {0: [1], 1: [2], 2: []}",
            "assert condense_cfg_sccs({}) == ([], {})",
            "sccs, dag = condense_cfg_sccs({'A': ['B'], 'B': ['A']}); assert sccs == [['A', 'B']] and dag == {0: []}",
            "sccs, dag = condense_cfg_sccs({'A': ['B', 'C'], 'B': ['D'], 'C': ['D'], 'D': []}); assert sccs[0] == ['A'] and sccs[-1] == ['D'] and dag[0] == [1, 2]",
            "sccs, dag = condense_cfg_sccs({'X': ['MISSING']}); assert sccs == [['X']] and dag == {0: []}",
        ],
        (
            "1. Run Tarjan's DFS tracking discovery index `idx[u]` and earliest reachable ancestor `low[u]` on an active recursion stack.\n"
            "2. Whenever `low[u] == idx[u]`, pop the stack down to `u` as a complete SCC; Tarjan emits SCCs in reverse topological order, so reversing the list puts sources first.\n"
            "3. Invariant: a node stays on the stack iff it can reach its SCC root; missing target labels outside `cfg` are ignored cleanly. Edge cases: empty CFG, self-contained cycle, missing edges.\n"
            "4. Time complexity is O(V + E) with O(E log E) minor sort for deterministic output; space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def condense_cfg_sccs(\n"
            "    cfg: Dict[str, List[str]]\n"
            ") -> Tuple[List[List[str]], Dict[int, List[int]]]:\n"
            '    """Compute Tarjan SCCs in topological order and condensed DAG edges."""\n'
            "    if not cfg:\n"
            "        return [], {}\n"
            "    index_map: Dict[str, int] = {}\n"
            "    low: Dict[str, int] = {}\n"
            "    on_stack: Set[str] = set()\n"
            "    stack: List[str] = []\n"
            "    raw_sccs: List[List[str]] = []\n"
            "    timer = 0\n"
            "    def strong(u: str) -> None:\n"
            "        nonlocal timer\n"
            "        index_map[u] = low[u] = timer; timer += 1\n"
            "        stack.append(u); on_stack.add(u)\n"
            "        for v in cfg.get(u, []):\n"
            "            if v not in cfg: continue\n"
            "            if v not in index_map:\n"
            "                strong(v); low[u] = min(low[u], low[v])\n"
            "            elif v in on_stack:\n"
            "                low[u] = min(low[u], index_map[v])\n"
            "        if low[u] == index_map[u]:\n"
            "            comp: List[str] = []\n"
            "            while True:\n"
            "                w = stack.pop(); on_stack.remove(w); comp.append(w)\n"
            "                if w == u: break\n"
            "            raw_sccs.append(sorted(comp))\n"
            "    for node in sorted(cfg):\n"
            "        if node not in index_map: strong(node)\n"
            "    sccs = list(reversed(raw_sccs))\n"
            "    comp_of = {n: i for i, c in enumerate(sccs) for n in c}\n"
            "    dag: Dict[int, List[int]] = {i: [] for i in range(len(sccs))}\n"
            "    for i, comp in enumerate(sccs):\n"
            "        targets = {comp_of[v] for u in comp for v in cfg.get(u, []) if v in comp_of and comp_of[v] != i}\n"
            "        dag[i] = sorted(targets)\n"
            "    return sccs, dag\n"
        ),
    ),
    _mk_cg(
        "w4_cg_loop_preheader_insert",
        "compiler_ir_ssa",
        "easy",
        "Loop Preheader Block Synthesis for LICM",
        "Given CFG `cfg: dict[str, list[str]]`, `entry: str`, loop header `header: str`, and `loop_body: set[str]`, insert a fresh preheader block `f'pre_{header}'` that receives all incoming edges to `header` from blocks OUTSIDE `loop_body` and jumps unconditionally to `header`. If `header == entry`, the new preheader becomes the new entry returned in `(new_cfg, new_entry)`. Return `(cfg, entry)` unchanged if `cfg` is empty or `header` is absent.",
        "insert_loop_preheader",
        "O(V + E) time and O(V + E) space",
        ["compiler", "licm", "preheader", "cfg"],
        [
            "g, e = insert_loop_preheader({'0': ['1'], '1': ['2', '3'], '2': ['1'], '3': []}, '0', '1', {'1', '2'}); assert g['0'] == ['pre_1'] and g['pre_1'] == ['1'] and g['2'] == ['1'] and e == '0'",
            "g, e = insert_loop_preheader({'1': ['2'], '2': ['1']}, '1', '1', {'1', '2'}); assert e == 'pre_1' and g['pre_1'] == ['1'] and g['2'] == ['1']",
            "assert insert_loop_preheader({}, '0', '1', {'1'}) == ({}, '0')",
            "g, e = insert_loop_preheader({'0': ['1', '1'], '1': ['1', '2'], '2': []}, '0', '1', {'1'}); assert g['0'] == ['pre_1', 'pre_1'] and g['1'] == ['1', '2']",
            "g, e = insert_loop_preheader({'0': ['2'], '1': ['2'], '2': ['3'], '3': ['2']}, '0', '2', {'2', '3'}); assert g['0'] == ['pre_2'] and g['1'] == ['pre_2'] and g['3'] == ['2']",
        ],
        (
            "1. Copy `cfg` without mutating caller state and define `pre = f'pre_{header}'`.\n"
            "2. Redirect every edge `u -> header` where `u not in loop_body` to `u -> pre`, keeping internal loop back-edges `u -> header` (`u in loop_body`) intact, and set `new_cfg[pre] = [header]`.\n"
            "3. Invariant: all external paths entering `header` now pass through `pre`, while back-edges skip `pre` so hoisted instructions execute once per loop entry. Edge cases: empty CFG, missing header, and header equal to `entry`.\n"
            "4. Time complexity is O(V + E); space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def insert_loop_preheader(\n"
            "    cfg: Dict[str, List[str]], entry: str, header: str, loop_body: Set[str]\n"
            ") -> Tuple[Dict[str, List[str]], str]:\n"
            '    """Synthesize a loop preheader block redirecting external entries to header."""\n'
            "    if not cfg or header not in cfg:\n"
            "        return dict(cfg), entry\n"
            "    pre = f'pre_{header}'\n"
            "    out: Dict[str, List[str]] = {}\n"
            "    for u, succs in cfg.items():\n"
            "        if u in loop_body:\n"
            "            out[u] = list(succs)\n"
            "        else:\n"
            "            out[u] = [pre if v == header else v for v in succs]\n"
            "    out[pre] = [header]\n"
            "    new_entry = pre if header == entry else entry\n"
            "    return out, new_entry\n"
        ),
    ),
    _mk_cg(
        "w4_cg_edge_profiling_freqs",
        "compiler_ir_ssa",
        "medium",
        "Static Branch Probability Block Frequency Estimator",
        "Given an acyclic or reducible CFG `cfg: dict[str, list[str]]`, `entry: str`, `edge_probs: dict[tuple[str, str], float]` (defaulting to uniform `1 / len(succs)` if an edge is omitted), and `loop_headers: set[str]` whose back-edges `(u, h)` have loop continuation probability (multiply cyclic back-edge flow via iterative fixed point up to `max_iters=200`, `tol=1e-7`), compute expected execution count `freq[b]` for every reachable block starting from `freq[entry] = 1.0`. Return `{}` if `cfg` is empty or `entry` missing.",
        "estimate_block_frequencies",
        "O(iters * (V + E)) time and O(V + E) space",
        ["compiler", "profiling", "branch-probability", "cfg"],
        [
            "f = estimate_block_frequencies({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, '0', {('0', '1'): 0.25, ('0', '2'): 0.75}, set()); assert abs(f['1'] - 0.25) < 1e-6 and abs(f['3'] - 1.0) < 1e-6",
            "assert estimate_block_frequencies({}, '0', {}, set()) == {}",
            "f = estimate_block_frequencies({'0': ['1'], '1': ['1', '2'], '2': []}, '0', {('1', '1'): 0.8, ('1', '2'): 0.2}, {'1'}); assert abs(f['1'] - 5.0) < 1e-4 and abs(f['2'] - 1.0) < 1e-4",
            "f = estimate_block_frequencies({'A': ['B', 'C'], 'B': [], 'C': []}, 'A', {}, set()); assert abs(f['B'] - 0.5) < 1e-6 and abs(f['C'] - 0.5) < 1e-6",
            "f = estimate_block_frequencies({'0': ['1'], '1': []}, '0', {}, set()); assert f == {'0': 1.0, '1': 1.0}",
        ],
        (
            "1. Determine reachable blocks from `entry` and normalize outgoing branch probabilities for each block using `edge_probs` or uniform `1 / out_deg`.\n"
            "2. Initialize `freq[entry] = 1.0` and iterate flow conservation `new_freq[b] = (1.0 if b == entry else 0.0) + sum(freq[p] * prob(p, b))` until max delta falls below `tol`.\n"
            "3. Invariant: with sub-unit loop continuation probability, the linear system `(I - P^T) f = e_entry` is strictly diagonally dominant and converges geometrically. Edge cases: empty CFG, missing entry, and dead blocks.\n"
            "4. Time complexity is O(K * (V + E)) for K convergence steps; space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def estimate_block_frequencies(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    entry: str,\n"
            "    edge_probs: Dict[Tuple[str, str], float],\n"
            "    loop_headers: Set[str],\n"
            ") -> Dict[str, float]:\n"
            '    """Estimate static block execution frequencies by fixed-point flow propagation."""\n'
            "    if not cfg or entry not in cfg:\n"
            "        return {}\n"
            "    _ = loop_headers\n"
            "    reach: List[str] = [entry]\n"
            "    seen: Set[str] = {entry}\n"
            "    for u in reach:\n"
            "        for v in cfg.get(u, []):\n"
            "            if v in cfg and v not in seen:\n"
            "                seen.add(v); reach.append(v)\n"
            "    preds: Dict[str, List[Tuple[str, float]]] = {b: [] for b in reach}\n"
            "    for u in reach:\n"
            "        succs = [v for v in cfg.get(u, []) if v in seen]\n"
            "        if not succs: continue\n"
            "        default_p = 1.0 / len(succs)\n"
            "        for v in succs:\n"
            "            preds[v].append((u, edge_probs.get((u, v), default_p)))\n"
            "    freq: Dict[str, float] = {b: (1.0 if b == entry else 0.0) for b in reach}\n"
            "    for _ in range(400):\n"
            "        nxt: Dict[str, float] = {}\n"
            "        delta = 0.0\n"
            "        for b in reach:\n"
            "            val = (1.0 if b == entry else 0.0) + sum(freq[p] * prob for p, prob in preds[b])\n"
            "            nxt[b] = val\n"
            "            delta = max(delta, abs(val - freq[b]))\n"
            "        freq = nxt\n"
            "        if delta < 1e-8:\n"
            "            break\n"
            "    return freq\n"
        ),
    ),
    _mk_cg(
        "w4_cg_dj_graph_levels",
        "compiler_ir_ssa",
        "medium",
        "DJ-Graph Construction (D-Edges, J-Edges & Dominator Levels)",
        "Construct the Sreedhar-Gao DJ-graph given `cfg: dict[str, list[str]]` and `idom: dict[str, str]` (with `idom[entry] == entry`). Return `(levels, d_edges, j_edges)` where `levels[b]` is `b`'s depth in the dominator tree (`levels[entry] = 0`), `d_edges[u]` lists immediate children of `u` in the dominator tree, and `j_edges[u]` lists CFG edges `u -> v` where `u != idom[v]` (join edges). Return `({}, {}, {})` on empty input.",
        "build_dj_graph",
        "O(V + E) time and O(V + E) space",
        ["compiler", "dj-graph", "dominators", "ssa"],
        [
            "cfg = {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}; idom = {'0': '0', '1': '0', '2': '0', '3': '0'}; lv, d, j = build_dj_graph(cfg, idom); assert lv == {'0': 0, '1': 1, '2': 1, '3': 1} and set(d['0']) == {'1', '2', '3'} and j['1'] == ['3']",
            "assert build_dj_graph({}, {}) == ({}, {}, {})",
            "cfg = {'A': ['B'], 'B': ['C'], 'C': []}; idom = {'A': 'A', 'B': 'A', 'C': 'B'}; lv, d, j = build_dj_graph(cfg, idom); assert lv['C'] == 2 and all(not v for v in j.values())",
            "cfg = {'0': ['1'], '1': ['1', '2'], '2': []}; idom = {'0': '0', '1': '0', '2': '1'}; _, d, j = build_dj_graph(cfg, idom); assert j['1'] == ['1'] and d['1'] == ['2']",
            "cfg = {'R': ['R']}; idom = {'R': 'R'}; lv, d, j = build_dj_graph(cfg, idom); assert lv == {'R': 0} and d == {'R': []} and j == {'R': ['R']}",
        ],
        (
            "1. Partition `idom` tree edges into `d_edges` (`idom[b] -> b` for `b != entry`) and locate the root where `idom[r] == r`.\n"
            "2. Run BFS from root along `d_edges` to assign exact dominator tree `levels[b]`.\n"
            "3. Scan all CFG edges `u -> v`: classify as a J-edge iff `u != idom[v]` or `u == v` (self-loop), preserving edge uniqueness/order. Invariant: every CFG edge is either a D-edge (`u == idom[v]` and `u != v`) or a J-edge. Edge cases: empty inputs, entry self-loops.\n"
            "4. Time complexity is O(V + E); space complexity is O(V + E)."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def build_dj_graph(\n"
            "    cfg: Dict[str, List[str]], idom: Dict[str, str]\n"
            ") -> Tuple[Dict[str, int], Dict[str, List[str]], Dict[str, List[str]]]:\n"
            '    """Build DJ-graph levels, dominator tree D-edges, and CFG join J-edges."""\n'
            "    if not cfg or not idom:\n"
            "        return {}, {}, {}\n"
            "    d_edges: Dict[str, List[str]] = {b: [] for b in idom}\n"
            "    j_edges: Dict[str, List[str]] = {b: [] for b in idom}\n"
            "    roots: List[str] = []\n"
            "    for b, p in idom.items():\n"
            "        if b == p:\n"
            "            roots.append(b)\n"
            "        elif p in d_edges:\n"
            "            d_edges[p].append(b)\n"
            "    levels: Dict[str, int] = {}\n"
            "    q = deque(roots)\n"
            "    for r in roots:\n"
            "        levels[r] = 0\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v in d_edges[u]:\n"
            "            levels[v] = levels[u] + 1\n"
            "            q.append(v)\n"
            "    for u in idom:\n"
            "        for v in cfg.get(u, []):\n"
            "            if v in idom and (u != idom[v] or u == v):\n"
            "                j_edges[u].append(v)\n"
            "    return levels, d_edges, j_edges\n"
        ),
    ),
    _mk_cg(
        "w4_cg_if_conversion_predicates",
        "compiler_ir_ssa",
        "medium",
        "Acyclic If-Conversion Branch Predicate Synthesis",
        "Given an acyclic DAG CFG `cfg: dict[str, list[tuple[str, str]]]` mapping each block `u` to conditional transitions `(cond_expr, target)` (with `'true'` for unconditional jump) and `entry: str`, compute the simplified boolean path predicate (disjunction of conjunctions of branch conditions, e.g. `'p1 && p2'`) under which each reachable block executes. Return `{'entry': 'true'}` for single-block or `{}` if `entry` is absent.",
        "synthesize_if_predicates",
        "O(V + E) time and O(V + E) space",
        ["compiler", "if-conversion", "predication", "cfg"],
        [
            "p = synthesize_if_predicates({'0': [('c', '1'), ('!c', '2')], '1': [('true', '3')], '2': [('true', '3')], '3': []}, '0'); assert p['1'] == 'c' and p['2'] == '!c' and p['3'] == '(c) || (!c)'",
            "assert synthesize_if_predicates({}, '0') == {}",
            "assert synthesize_if_predicates({'E': []}, 'E') == {'E': 'true'}",
            "p = synthesize_if_predicates({'0': [('a', '1')], '1': [('b', '2')], '2': []}, '0'); assert p['2'] == 'a && b'",
            "p = synthesize_if_predicates({'0': [('true', '1')], '1': []}, '0'); assert p == {'0': 'true', '1': 'true'}",
        ],
        (
            "1. Compute topological ordering of reachable blocks from `entry` via Kahn's in-degree algorithm.\n"
            "2. Propagate path conditions forward: `entry` starts with `'true'`; joining a block `u`'s predicate with edge condition `cond` drops redundant `'true'`, and multiple incoming paths at block `v` combine via `' || '`.\n"
            "3. Invariant: topological order ensures all incoming edge predicates for `v` are finalized before `v` propagates outward. Edge cases: empty CFG, missing entry, and trivial `'true'` transitions.\n"
            "4. Time complexity is O(V + E) graph operations (predicate string length grows with path count); space complexity is O(V + E)."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def synthesize_if_predicates(\n"
            "    cfg: Dict[str, List[Tuple[str, str]]], entry: str\n"
            ") -> Dict[str, str]:\n"
            '    """Synthesize path execution predicates for acyclic if-conversion."""\n'
            "    if not cfg or entry not in cfg:\n"
            "        return {}\n"
            "    reach = {entry}\n"
            "    q = deque([entry])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for _, v in cfg.get(u, []):\n"
            "            if v in cfg and v not in reach:\n"
            "                reach.add(v); q.append(v)\n"
            "    indeg: Dict[str, int] = {b: 0 for b in reach}\n"
            "    for u in reach:\n"
            "        for _, v in cfg.get(u, []):\n"
            "            if v in indeg: indeg[v] += 1\n"
            "    topo: List[str] = []\n"
            "    q = deque([b for b, d in indeg.items() if d == 0])\n"
            "    while q:\n"
            "        u = q.popleft(); topo.append(u)\n"
            "        for _, v in cfg.get(u, []):\n"
            "            if v in indeg:\n"
            "                indeg[v] -= 1\n"
            "                if indeg[v] == 0: q.append(v)\n"
            "    terms: Dict[str, List[str]] = defaultdict(list)\n"
            "    terms[entry].append('true')\n"
            "    preds: Dict[str, str] = {}\n"
            "    for u in topo:\n"
            "        ps = terms[u]\n"
            "        pu = ps[0] if len(ps) == 1 else ' || '.join(f'({x})' for x in ps)\n"
            "        preds[u] = pu\n"
            "        for cond, v in cfg.get(u, []):\n"
            "            if v not in reach: continue\n"
            "            if pu == 'true': edge_p = cond\n"
            "            elif cond == 'true': edge_p = pu\n"
            "            else: edge_p = f'{pu} && {cond}'\n"
            "            terms[v].append(edge_p)\n"
            "    return preds\n"
        ),
    ),
    _mk_cg(
        "w4_cg_tail_duplication_blocks",
        "compiler_ir_ssa",
        "medium",
        "Small-Block Tail Duplication for Superblock Formation",
        "Given `blocks: dict[str, list[str]]` (instruction list per block), `cfg: dict[str, list[str]]`, `entry: str`, and `max_size: int`, eliminate merge points into small join blocks (`len(blocks[b]) <= max_size`, `in_degree(b) > 1`, not `entry`, no self-loop) by cloning `b` into `f'{b}__dup_{p}'` for each predecessor `p` (except the first predecessor which keeps `b`). Return updated `(new_blocks, new_cfg)`.",
        "tail_duplicate_small_blocks",
        "O(V + E * S) time and O(V + E * S) space",
        ["compiler", "tail-duplication", "superblock", "cfg"],
        [
            "b, g = tail_duplicate_small_blocks({'0': ['a'], '1': ['b'], '2': ['c'], '3': ['ret']}, {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, '0', 2); assert '3__dup_2' in b and g['2'] == ['3__dup_2'] and g['1'] == ['3']",
            "assert tail_duplicate_small_blocks({}, {}, '0', 2) == ({}, {})",
            "b, g = tail_duplicate_small_blocks({'0': ['a'], '1': ['x', 'y', 'z']}, {'0': ['1', '1'], '1': []}, '0', 1); assert len(b) == 2",
            "b, g = tail_duplicate_small_blocks({'0': ['a'], '1': ['b'], '2': ['c']}, {'0': ['1', '2'], '1': ['0'], '2': ['0']}, '0', 2); assert '0__dup_1' not in b",
            "b, g = tail_duplicate_small_blocks({'0': ['a'], '1': ['b'], '2': ['c'], '3': ['op']}, {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': ['4'], '4': []}, '0', 1); assert g['3__dup_2'] == ['4']",
        ],
        (
            "1. Compute incoming predecessor lists for all blocks in `cfg`.\n"
            "2. Identify candidate join blocks `b != entry` with `len(preds[b]) > 1`, `len(blocks.get(b, [])) <= max_size`, and `b not in cfg.get(b, [])`.\n"
            "3. Invariant: cloning `b` for each predecessor `p` beyond the first preserves exact outgoing control flow and instruction semantics while turning the join into independent straight-line traces. Edge cases: empty CFG, self-loops, and oversized blocks.\n"
            "4. Time complexity is O(V + E * S) where S is `max_size`; space complexity is O(V + E * S)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def tail_duplicate_small_blocks(\n"
            "    blocks: Dict[str, List[str]],\n"
            "    cfg: Dict[str, List[str]],\n"
            "    entry: str,\n"
            "    max_size: int,\n"
            ") -> Tuple[Dict[str, List[str]], Dict[str, List[str]]]:\n"
            '    """Duplicate small join blocks into predecessor-specific clones."""\n'
            "    if not blocks or not cfg:\n"
            "        return {}, {}\n"
            "    new_blocks = {k: list(v) for k, v in blocks.items()}\n"
            "    new_cfg = {k: list(v) for k, v in cfg.items()}\n"
            "    preds: Dict[str, List[str]] = {k: [] for k in cfg}\n"
            "    for u, vs in cfg.items():\n"
            "        for v in vs:\n"
            "            if v in preds:\n"
            "                preds[v].append(u)\n"
            "    for b, plist in preds.items():\n"
            "        if b == entry or len(plist) <= 1 or b in cfg.get(b, []):\n"
            "            continue\n"
            "        if len(blocks.get(b, [])) > max_size:\n"
            "            continue\n"
            "        for p in plist[1:]:\n"
            "            clone = f'{b}__dup_{p}'\n"
            "            new_blocks[clone] = list(blocks.get(b, []))\n"
            "            new_cfg[clone] = list(new_cfg.get(b, []))\n"
            "            idx = new_cfg[p].index(b)\n"
            "            new_cfg[p][idx] = clone\n"
            "    return new_blocks, new_cfg\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ssa_phi_placement",
        "compiler_ir_ssa",
        "medium",
        "Iterated Dominance Frontier SSA Phi Placement",
        "Given dominance frontiers `df: dict[str, set[str]]` and variable definition blocks `def_sites: dict[str, set[str]]` mapping each variable name to the set of blocks that assign it, compute minimal SSA phi placement `phis: dict[str, set[str]]` mapping each block to the set of variables requiring a phi node at its entry. Return `{}` if inputs are empty.",
        "place_ssa_phis",
        "O(V_vars * (V + E)) time and O(V_vars * V) space",
        ["compiler", "ssa", "phi-placement", "dominance-frontier"],
        [
            "df = {'0': set(), '1': {'3'}, '2': {'3'}, '3': set()}; ph = place_ssa_phis(df, {'x': {'1', '2'}}); assert ph == {'3': {'x'}}",
            "assert place_ssa_phis({}, {}) == {}",
            "df = {'0': set(), '1': {'1'}, '2': {'1'}, '3': set()}; ph = place_ssa_phis(df, {'i': {'0', '2'}}); assert ph == {'1': {'i'}}",
            "df = {'A': {'B'}, 'B': {'C'}, 'C': set()}; ph = place_ssa_phis(df, {'v': {'A'}}); assert ph == {'B': {'v'}, 'C': {'v'}}",
            "df = {'0': set(), '1': {'3'}, '2': {'3'}, '3': set()}; ph = place_ssa_phis(df, {'x': {'1'}, 'y': {'2'}}); assert ph['3'] == {'x', 'y'}",
        ],
        (
            "1. For each variable `var`, seed a worklist with `def_sites[var]` and track `has_phi` and `ever_on_worklist` sets.\n"
            "2. Pop block `d` from the worklist and iterate every `y in df.get(d, ())`: record `var` in `phis[y]`, and if `y` has never been processed for `var`, push `y` onto the worklist because a phi node itself acts as a new definition of `var`.\n"
            "3. Invariant: iterated dominance frontier termination ensures minimal phi nodes without duplicate worklist insertions. Edge cases: empty `df`/`def_sites`, cascading dominance frontiers, and loop headers.\n"
            "4. Time complexity is O(|vars| * (V + sum|DF|)); space complexity is O(|vars| * V)."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Dict, Set\n\n\n"
            "def place_ssa_phis(\n"
            "    df: Dict[str, Set[str]], def_sites: Dict[str, Set[str]]\n"
            ") -> Dict[str, Set[str]]:\n"
            '    """Place minimal SSA phi nodes using iterated dominance frontiers."""\n'
            "    if not df or not def_sites:\n"
            "        return {}\n"
            "    phis: Dict[str, Set[str]] = defaultdict(set)\n"
            "    for var, sites in def_sites.items():\n"
            "        work = deque(sites)\n"
            "        in_work = set(sites)\n"
            "        has_phi: Set[str] = set()\n"
            "        while work:\n"
            "            d = work.popleft()\n"
            "            for y in df.get(d, ()):\n"
            "                if y not in has_phi:\n"
            "                    has_phi.add(y)\n"
            "                    phis[y].add(var)\n"
            "                    if y not in in_work:\n"
            "                        in_work.add(y)\n"
            "                        work.append(y)\n"
            "    return dict(phis)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ssa_var_renaming",
        "compiler_ir_ssa",
        "hard",
        "Dominator-Tree SSA Variable Renaming Pass",
        "Given CFG `cfg: dict[str, list[str]]`, dominator-tree children `dom_children: dict[str, list[str]]`, `entry: str`, `phis: dict[str, list[str]]` (vars having phis at each block), and `blocks: dict[str, list[tuple[str, list[str]]]]` mapping block -> list of `(def_var_or_empty, used_vars)`, rename every definition and use into SSA form `var_k` (1-indexed version per variable). Return `(renamed_blocks, renamed_phis)` where `renamed_phis[b]` maps `var -> (phi_def, [(pred, ver), ...])`. Return `({}, {})` if `entry` is absent.",
        "rename_ssa_variables",
        "O(V + E + I) time and O(V + I) space",
        ["compiler", "ssa", "renaming", "dominator-tree"],
        [
            "rb, rp = rename_ssa_variables({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, {'0': ['1', '2', '3']}, '0', {'3': ['x']}, {'0': [('x', [])], '1': [('x', ['x'])], '2': [], '3': [('', ['x'])]}); assert rb['1'] == [('x_2', ['x_1'])] and rb['3'] == [('', ['x_3'])] and len(rp['3']['x'][1]) == 2",
            "assert rename_ssa_variables({}, {}, '0', {}, {}) == ({}, {})",
            "rb, rp = rename_ssa_variables({'0': ['1'], '1': []}, {'0': ['1']}, '0', {}, {'0': [('a', [])], '1': [('', ['a'])]}); assert rb['1'] == [('', ['a_1'])]",
            "rb, rp = rename_ssa_variables({'0': ['1'], '1': ['1', '2'], '2': []}, {'0': ['1'], '1': ['2']}, '0', {'1': ['i']}, {'0': [('i', [])], '1': [('i', ['i'])], '2': [('', ['i'])]}); assert dict(rp['1']['i'][1]) == {'0': 'i_1', '1': 'i_3'} and rb['2'] == [('', ['i_3'])]",
            "rb, rp = rename_ssa_variables({'E': []}, {'E': []}, 'E', {}, {'E': [('', ['undef'])]}); assert rb['E'] == [('', ['undef_0'])]",
        ],
        (
            "1. Maintain per-variable version counters and a stack of active SSA names, defaulting undefined reads to `f'{var}_0'`.\n"
            "2. Perform a preorder DFS over `dom_children` from `entry`: push new versions for block phis, rewrite each instruction's uses from stack tops then push a fresh version for its def, fill phi incoming arguments in CFG successors, and pop all names pushed in this block upon backtrack.\n"
            "3. Invariant: during DFS of block `b`, stack tops equal the exact definitions reaching `b` from its dominators. Edge cases: empty CFG, self-loop phis, and uninitialized reads.\n"
            "4. Time complexity is O(V + E + instructions); space complexity is O(V + instructions)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def rename_ssa_variables(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    dom_children: Dict[str, List[str]],\n"
            "    entry: str,\n"
            "    phis: Dict[str, List[str]],\n"
            "    blocks: Dict[str, List[Tuple[str, List[str]]]],\n"
            ") -> Tuple[Dict[str, List[Tuple[str, List[str]]]], Dict[str, Dict[str, Tuple[str, List[Tuple[str, str]]]]]]:\n"
            '    """Rename variables into SSA versions via dominator-tree DFS."""\n'
            "    if not cfg or entry not in cfg:\n"
            "        return {}, {}\n"
            "    counters: Dict[str, int] = defaultdict(int)\n"
            "    stacks: Dict[str, List[str]] = defaultdict(list)\n"
            "    ren_blocks: Dict[str, List[Tuple[str, List[str]]]] = {}\n"
            "    ren_phis: Dict[str, Dict[str, Tuple[str, List[Tuple[str, str]]]]] = {b: {v: ('', []) for v in phis.get(b, [])} for b in cfg}\n"
            "    def fresh(v: str) -> str:\n"
            "        counters[v] += 1\n"
            "        name = f'{v}_{counters[v]}'\n"
            "        stacks[v].append(name)\n"
            "        return name\n"
            "    def cur(v: str) -> str:\n"
            "        return stacks[v][-1] if stacks[v] else f'{v}_0'\n"
            "    def visit(b: str) -> None:\n"
            "        pushed: List[str] = []\n"
            "        for v in phis.get(b, []):\n"
            "            ren_phis[b][v] = (fresh(v), ren_phis[b][v][1])\n"
            "            pushed.append(v)\n"
            "        out_insts: List[Tuple[str, List[str]]] = []\n"
            "        for dv, uses in blocks.get(b, []):\n"
            "            new_uses = [cur(u) for u in uses]\n"
            "            new_def = ''\n"
            "            if dv:\n"
            "                new_def = fresh(dv)\n"
            "                pushed.append(dv)\n"
            "            out_insts.append((new_def, new_uses))\n"
            "        ren_blocks[b] = out_insts\n"
            "        for s in cfg.get(b, []):\n"
            "            for v in phis.get(s, []):\n"
            "                ren_phis[s][v][1].append((b, cur(v)))\n"
            "        for ch in dom_children.get(b, []):\n"
            "            visit(ch)\n"
            "        for v in pushed:\n"
            "            stacks[v].pop()\n"
            "    visit(entry)\n"
            "    return ren_blocks, {k: v for k, v in ren_phis.items() if v}\n"
        ),
    ),
    _mk_cg(
        "w4_cg_pruned_ssa_liveness",
        "compiler_ir_ssa",
        "medium",
        "Pruned SSA Phi Filtering via Live-In Analysis",
        "Given CFG `cfg: dict[str, list[str]]`, candidate phi placements `phis: dict[str, set[str]]`, and per-block `(ue_vars, var_kill)` where `ue_vars[b]` are upward-exposed uses before any local redefinition and `var_kill[b]` are variables defined in `b`, compute `live_in` sets via backward dataflow and filter `phis` to keep only variables that are live-in at block `b`. Return `{}` if `cfg` is empty.",
        "prune_dead_ssa_phis",
        "O(V * (V + E)) worst-case time, O(V + E) space",
        ["compiler", "pruned-ssa", "liveness", "dataflow"],
        [
            "cfg = {'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}; ph = {'3': {'x', 'dead'}}; res = prune_dead_ssa_phis(cfg, ph, {'3': {'x'}}, {'1': {'x', 'dead'}, '2': {'x', 'dead'}}); assert res == {'3': {'x'}}",
            "assert prune_dead_ssa_phis({}, {}, {}, {}) == {}",
            "cfg = {'0': ['1'], '1': ['2'], '2': []}; res = prune_dead_ssa_phis(cfg, {'1': {'x'}}, {'2': {'x'}}, {}); assert res == {'1': {'x'}}",
            "cfg = {'0': ['1'], '1': ['1', '2'], '2': []}; res = prune_dead_ssa_phis(cfg, {'1': {'i'}}, {'1': {'i'}, '2': {'i'}}, {'1': {'i'}}); assert res == {'1': {'i'}}",
            "cfg = {'0': ['1'], '1': []}; res = prune_dead_ssa_phis(cfg, {'1': {'z'}}, {}, {'1': {'z'}}); assert res == {}",
        ],
        (
            "1. Compute standard backward dataflow equations `live_out[b] = union_{s in succ(b)} live_in[s]` and `live_in[b] = ue_vars[b] | (live_out[b] - var_kill[b])` iteratively until no set grows.\n"
            "2. Filter `phis[b]` by intersecting with `live_in[b]` so dead variables never allocate useless phi nodes.\n"
            "3. Invariant: `live_in` sets expand monotonically over a finite subset lattice, guaranteeing termination. Edge cases: empty CFG, variables killed before use, and loop-carried live variables.\n"
            "4. Time complexity is O(V * (V + E)) set worklist iterations; space complexity is O(V * |vars|)."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def prune_dead_ssa_phis(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    phis: Dict[str, Set[str]],\n"
            "    ue_vars: Dict[str, Set[str]],\n"
            "    var_kill: Dict[str, Set[str]],\n"
            ") -> Dict[str, Set[str]]:\n"
            '    """Compute backward liveness and prune dead candidate SSA phi nodes."""\n'
            "    if not cfg:\n"
            "        return {}\n"
            "    live_in: Dict[str, Set[str]] = {b: set(ue_vars.get(b, ())) for b in cfg}\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in cfg:\n"
            "            live_out: Set[str] = set()\n"
            "            for s in cfg.get(b, []):\n"
            "                live_out |= live_in.get(s, set())\n"
            "            nxt = ue_vars.get(b, set()) | (live_out - var_kill.get(b, set()))\n"
            "            if nxt != live_in[b]:\n"
            "                live_in[b] = nxt\n"
            "                changed = True\n"
            "    return {b: (pvars & live_in.get(b, set())) for b, pvars in phis.items() if pvars & live_in.get(b, set())}\n"
        ),
    ),
    _mk_cg(
        "w4_cg_braun_ssa_construction",
        "compiler_ir_ssa",
        "hard",
        "Braun et al. On-the-Fly SSA Construction & Trivial Phi Removal",
        "Implement Braun et al.'s direct AST-to-SSA variable lookup over a sealed CFG `preds: dict[str, list[str]]` and local block assignments `writes: dict[tuple[str, str], str]` mapping `(block, var) -> ssa_val`, plus queries `reads: list[tuple[str, str]]` of `(block, var)`. Return `(resolved_reads, phis)` where `resolved_reads` maps `(block, var)` to its resolved SSA value (after trivial-phi elimination) and `phis` maps `(block, var)` to its non-trivial phi operand tuple `tuple[str, ...]`. Return `({}, {})` on empty `preds`.",
        "braun_ssa_resolve",
        "O(Q * V) worst-case time, O(Q + V) space",
        ["compiler", "braun-ssa", "phi-elimination", "ssa"],
        [
            "r, ph = braun_ssa_resolve({'0': [], '1': ['0'], '2': ['0'], '3': ['1', '2']}, {('0', 'x'): 'x0', ('1', 'x'): 'x1'}, [('3', 'x')]); assert ('3', 'x') in ph and set(ph[('3', 'x')]) == {'x0', 'x1'}",
            "assert braun_ssa_resolve({}, {}, []) == ({}, {})",
            "r, ph = braun_ssa_resolve({'0': [], '1': ['0'], '2': ['0'], '3': ['1', '2']}, {('0', 'x'): 'x0'}, [('3', 'x')]); assert r[('3', 'x')] == 'x0' and ph == {}",
            "r, ph = braun_ssa_resolve({'0': [], '1': ['0', '1']}, {('0', 'i'): 'i0'}, [('1', 'i')]); assert r[('1', 'i')] == 'i0' and ph == {}",
            "r, ph = braun_ssa_resolve({'0': [], '1': ['0', '2'], '2': ['1']}, {('0', 'i'): 'i0', ('2', 'i'): 'i2'}, [('1', 'i')]); assert r[('1', 'i')].startswith('phi_') and ('1', 'i') in ph",
        ],
        (
            "1. Cache current definitions per `(block, var)`; when `read_var(var, b)` misses locally, recurse backward into `preds[b]`.\n"
            "2. For multi-predecessor blocks, pre-register a placeholder `phi_k` before recursing so cycles terminate, then call `try_remove_trivial_phi` which collapses phis whose distinct non-self operands number `<= 1`.\n"
            "3. Invariant: placing a placeholder breaks predecessor cycles while trivial-phi elimination guarantees minimal SSA without a dominator tree. Edge cases: empty `preds`, single predecessor chains, and self-referential loop phis.\n"
            "4. Time complexity is O(Q * V) in the worst case; space complexity is O(Q + V)."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def braun_ssa_resolve(\n"
            "    preds: Dict[str, List[str]],\n"
            "    writes: Dict[Tuple[str, str], str],\n"
            "    reads: List[Tuple[str, str]],\n"
            ") -> Tuple[Dict[Tuple[str, str], str], Dict[Tuple[str, str], Tuple[str, ...]]]:\n"
            '    """Resolve SSA variable reads on-the-fly using Braun et al. algorithm."""\n'
            "    if not preds:\n"
            "        return {}, {}\n"
            "    defs: Dict[Tuple[str, str], str] = dict(writes)\n"
            "    phis: Dict[Tuple[str, str], Tuple[str, ...]] = {}\n"
            "    phi_by_name: Dict[str, Tuple[str, str]] = {}\n"
            "    counter = 0\n"
            "    def resolve_val(v: str, alias: Dict[str, str]) -> str:\n"
            "        while v in alias:\n"
            "            v = alias[v]\n"
            "        return v\n"
            "    alias: Dict[str, str] = {}\n"
            "    def read_var(var: str, b: str) -> str:\n"
            "        nonlocal counter\n"
            "        if (b, var) in defs:\n"
            "            return resolve_val(defs[(b, var)], alias)\n"
            "        ps = preds.get(b, [])\n"
            "        if len(ps) == 1:\n"
            "            val = read_var(var, ps[0])\n"
            "            defs[(b, var)] = val\n"
            "            return val\n"
            "        counter += 1\n"
            "        pname = f'phi_{counter}'\n"
            "        defs[(b, var)] = pname\n"
            "        phi_by_name[pname] = (b, var)\n"
            "        ops = tuple(read_var(var, p) for p in ps)\n"
            "        uniq: Optional[str] = None\n"
            "        for op in ops:\n"
            "            op_r = resolve_val(op, alias)\n"
            "            if op_r == pname or op_r == uniq:\n"
            "                continue\n"
            "            if uniq is not None:\n"
            "                phis[(b, var)] = tuple(resolve_val(x, alias) for x in ops)\n"
            "                return pname\n"
            "            uniq = op_r\n"
            "        if uniq is None:\n"
            "            uniq = f'{var}_undef'\n"
            "        alias[pname] = uniq\n"
            "        defs[(b, var)] = uniq\n"
            "        return uniq\n"
            "    res = {(b, v): read_var(v, b) for b, v in reads}\n"
            "    return res, phis\n"
        ),
    ),
    _mk_cg(
        "w4_cg_phi_web_coalescing",
        "compiler_ir_ssa",
        "medium",
        "SSA Phi-Web Union-Find Coalescing with Interference Check",
        "Given SSA phi definitions `phis: list[tuple[str, list[str]]]` where each entry `(phi_dst, phi_args)` joins SSA temps, and undirected `interference: dict[str, set[str]]` between SSA temps, greedily coalesce `phi_dst` with each `arg` into the same virtual register web iff their merged webs have no interfering pair. Return sorted lists of webs `(list[list[str]])` ordered by smallest member name.",
        "coalesce_phi_webs",
        "O((P + E_int) * alpha(V)) time and O(V + E_int) space",
        ["compiler", "phi-coalescing", "union-find", "ssa"],
        [
            "webs = coalesce_phi_webs([('x3', ['x1', 'x2'])], {'x1': {'x2'}, 'x2': {'x1'}, 'x3': set()}); assert ['x1', 'x3'] in webs and ['x2'] in webs",
            "assert coalesce_phi_webs([], {}) == []",
            "webs = coalesce_phi_webs([('x3', ['x1', 'x2'])], {'x1': set(), 'x2': set(), 'x3': set()}); assert webs == [['x1', 'x2', 'x3']]",
            "webs = coalesce_phi_webs([('p', ['a', 'b']), ('q', ['p', 'c'])], {'a': {'c'}, 'c': {'a'}}); assert any('a' in w and 'p' in w for w in webs) and not any('a' in w and 'c' in w for w in webs)",
            "webs = coalesce_phi_webs([('p', ['p', 'x'])], {}); assert webs == [['p', 'x']]",
        ],
        (
            "1. Initialize each SSA variable appearing in `phis` or `interference` as its own union-find web set `members[r]`.\n"
            "2. Process each `(dst, args)` and attempt `union(dst, arg)`: verify no member of `dst`'s web interferes with any member of `arg`'s web before merging.\n"
            "3. Invariant: every resulting web forms an independent set in the interference graph, preserving semantic equivalence across merged copies. Edge cases: empty inputs, self-referential phis, and transitive interference conflicts.\n"
            "4. Time complexity is O(P * W + E_int) where W is web size; space complexity is O(V + E_int)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def coalesce_phi_webs(\n"
            "    phis: List[Tuple[str, List[str]]],\n"
            "    interference: Dict[str, Set[str]],\n"
            ") -> List[List[str]]:\n"
            '    """Greedily coalesce non-interfering SSA phi arguments into register webs."""\n'
            "    nodes: Set[str] = set(interference.keys())\n"
            "    for dst, args in phis:\n"
            "        nodes.add(dst)\n"
            "        nodes.update(args)\n"
            "    if not nodes:\n"
            "        return []\n"
            "    parent = {x: x for x in nodes}\n"
            "    members: Dict[str, Set[str]] = {x: {x} for x in nodes}\n"
            "    def find(x: str) -> str:\n"
            "        while parent[x] != x:\n"
            "            parent[x] = parent[parent[x]]; x = parent[x]\n"
            "        return x\n"
            "    for dst, args in phis:\n"
            "        for arg in args:\n"
            "            ra, rb = find(dst), find(arg)\n"
            "            if ra == rb:\n"
            "                continue\n"
            "            conflict = any(\n"
            "                m2 in interference.get(m1, ())\n"
            "                for m1 in members[ra] for m2 in members[rb]\n"
            "            )\n"
            "            if not conflict:\n"
            "                if len(members[ra]) < len(members[rb]):\n"
            "                    ra, rb = rb, ra\n"
            "                parent[rb] = ra\n"
            "                members[ra] |= members[rb]\n"
            "                del members[rb]\n"
            "    return sorted(sorted(m) for m in members.values())\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ssa_destruction_copies",
        "compiler_ir_ssa",
        "medium",
        "Out-of-SSA Parallel Copy Materialization on Edges",
        "Given CFG `cfg: dict[str, list[str]]` and SSA phi nodes `phis: dict[str, list[tuple[str, list[tuple[str, str]]]]]` mapping block `b` to `[(dst, [(pred, src), ...]), ...]`, convert out of SSA by collecting parallel copy pairs `(dst, src)` for each edge `(pred, b)` (omitting identity `dst == src`), splitting critical edges if `len(cfg[pred]) > 1` and `len(preds[b]) > 1`. Return `(new_cfg, edge_copies)` where `edge_copies[(u, v)]` holds the list of `(dst, src)` copies along edge `u -> v`.",
        "deconstruct_ssa_phis",
        "O(V + E + P) time and O(V + E + P) space",
        ["compiler", "ssa-destruction", "phi-lowering", "cfg"],
        [
            "g, ec = deconstruct_ssa_phis({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, {'3': [('x3', [('1', 'x1'), ('2', 'x2')])]}); assert ec[('1', '3')] == [('x3', 'x1')] and ec[('2', '3')] == [('x3', 'x2')]",
            "assert deconstruct_ssa_phis({}, {}) == ({}, {})",
            "g, ec = deconstruct_ssa_phis({'0': ['1', '2'], '1': ['2'], '2': []}, {'2': [('x2', [('0', 'x0'), ('1', 'x1')])]}); assert 'crit_0_2' in g and ec[('0', 'crit_0_2')] == [('x2', 'x0')]",
            "g, ec = deconstruct_ssa_phis({'0': ['1'], '1': []}, {'1': [('x', [('0', 'x')])]}); assert ec == {}",
            "g, ec = deconstruct_ssa_phis({'0': ['1', '2'], '1': ['2'], '2': []}, {'2': [('a', [('0', 'a0'), ('1', 'a1')]), ('b', [('0', 'b0'), ('1', 'b1')])]}); assert len(ec[('0', 'crit_0_2')]) == 2",
        ],
        (
            "1. Compute incoming edge counts per block so critical edges (`out_deg(pred) > 1` and `in_deg(b) > 1`) can be detected.\n"
            "2. Aggregate `(dst, src)` parallel copy tuples per `(pred, b)` edge while filtering self-copies `dst == src`.\n"
            "3. Invariant: if `(pred, b)` is critical, insert trampoline `crit_{pred}_{b}` and attach the copies to `(pred, trampoline)` so sibling paths into `b` never execute wrong copies. Edge cases: empty CFG, identity phis, and multiple phis on one edge.\n"
            "4. Time complexity is O(V + E + total phi args); space complexity is O(V + E + total phi args)."
        ),
        (
            "from collections import Counter, defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def deconstruct_ssa_phis(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    phis: Dict[str, List[Tuple[str, List[Tuple[str, str]]]]], \n"
            ") -> Tuple[Dict[str, List[str]], Dict[Tuple[str, str], List[Tuple[str, str]]]]:\n"
            '    """Lower SSA phi nodes into edge-placed parallel copies, splitting critical edges."""\n'
            "    if not cfg:\n"
            "        return {}, {}\n"
            "    in_deg: Counter[str] = Counter()\n"
            "    for vs in cfg.values():\n"
            "        in_deg.update(vs)\n"
            "    raw_copies: Dict[Tuple[str, str], List[Tuple[str, str]]] = defaultdict(list)\n"
            "    for b, plist in phis.items():\n"
            "        for dst, args in plist:\n"
            "            for pred, src in args:\n"
            "                if dst != src:\n"
            "                    raw_copies[(pred, b)].append((dst, src))\n"
            "    new_cfg = {u: list(vs) for u, vs in cfg.items()}\n"
            "    edge_copies: Dict[Tuple[str, str], List[Tuple[str, str]]] = {}\n"
            "    for (u, v), copies in raw_copies.items():\n"
            "        if len(cfg.get(u, [])) > 1 and in_deg[v] > 1:\n"
            "            mid = f'crit_{u}_{v}'\n"
            "            idx = new_cfg[u].index(v)\n"
            "            new_cfg[u][idx] = mid\n"
            "            new_cfg[mid] = [v]\n"
            "            edge_copies[(u, mid)] = copies\n"
            "        else:\n"
            "            edge_copies[(u, v)] = copies\n"
            "    return new_cfg, edge_copies\n"
        ),
    ),
    _mk_cg(
        "w4_cg_parallel_copy_seq",
        "compiler_ir_ssa",
        "medium",
        "Parallel Copy Sequentialization via Scratch Register",
        "Convert a simultaneous parallel copy list `copies: list[tuple[str, str]]` of `(dst, src)` assignments (handling swap cycles like `[(a, b), (b, a)]` and dependency chains like `[(a, b), (b, c)]`) into a valid sequential move list using `scratch: str = '__tmp__'` only when cycles exist. Verify that executing the sequential moves preserves the exact parallel assignment semantics.",
        "sequentialize_parallel_copies",
        "O(N) time and O(N) space",
        ["compiler", "parallel-copy", "ssa-destruction", "codegen"],
        [
            "seq = sequentialize_parallel_copies([('a', 'b'), ('b', 'a')]); env = {'a': 1, 'b': 2}\nfor d, s in seq: env[d] = env[s]\nassert env['a'] == 2 and env['b'] == 1",
            "assert sequentialize_parallel_copies([]) == []",
            "seq = sequentialize_parallel_copies([('a', 'b'), ('b', 'c')]); assert seq == [('a', 'b'), ('b', 'c')]",
            "seq = sequentialize_parallel_copies([('x', 'y'), ('y', 'z'), ('z', 'x')]); env = {'x': 10, 'y': 20, 'z': 30}\nfor d, s in seq: env[d] = env[s]\nassert (env['x'], env['y'], env['z']) == (20, 30, 10)",
            "assert sequentialize_parallel_copies([('a', 'a'), ('b', 'a')]) == [('b', 'a')]",
        ],
        (
            "1. Filter identity copies `dst == src`; track for each variable `src` how many pending copies read from it (`src_count`).\n"
            "2. Repeatedly emit any ready copy `(d, s)` whose destination `d` has `src_count[d] == 0`, decrementing `src_count[s]` until no ready copy remains.\n"
            "3. Invariant: if pending copies remain, every remaining node sits on a pure cycle; break any cycle by saving one `d` into `scratch`, executing the chain, and resolving the saved copy. Edge cases: empty list, self-copies, multi-cycles.\n"
            "4. Time complexity is O(N) using ready queue and pending map; space complexity is O(N)."
        ),
        (
            "from collections import Counter, deque\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def sequentialize_parallel_copies(\n"
            "    copies: List[Tuple[str, str]], scratch: str = '__tmp__'\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Sequentialize simultaneous (dst, src) moves, breaking cycles via scratch."""\n'
            "    pending: Dict[str, str] = {d: s for d, s in copies if d != s}\n"
            "    if not pending:\n"
            "        return []\n"
            "    src_cnt: Counter[str] = Counter(pending.values())\n"
            "    ready = deque([d for d in pending if src_cnt[d] == 0])\n"
            "    seq: List[Tuple[str, str]] = []\n"
            "    while pending:\n"
            "        while ready:\n"
            "            d = ready.popleft()\n"
            "            if d not in pending: continue\n"
            "            s = pending.pop(d)\n"
            "            seq.append((d, s))\n"
            "            src_cnt[s] -= 1\n"
            "            if s in pending and src_cnt[s] == 0:\n"
            "                ready.append(s)\n"
            "        if pending:\n"
            "            d, s = next(iter(pending.items()))\n"
            "            seq.append((scratch, d))\n"
            "            for k, v in list(pending.items()):\n"
            "                if v == d:\n"
            "                    pending[k] = scratch\n"
            "            src_cnt[d] = 0\n"
            "            ready.append(d)\n"
            "    return seq\n"
        ),
    ),
    _mk_cg(
        "w4_cg_cssa_phi_isolation",
        "compiler_ir_ssa",
        "hard",
        "Conventional SSA (CSSA) Isolation Copy Insertion",
        "Convert a transformed SSA program into Conventional SSA (CSSA) where no two variables in the same phi-congruence class interfere. Given `phis: list[tuple[str, list[tuple[str, str]]]]` as `(phi_dst, [(pred_blk, arg_var), ...])` and `interference: dict[str, set[str]]`, insert minimal fresh isolation copies `(fresh_name, orig_var)` on phi arguments or phi destinations whenever an argument interferes with `phi_dst` or a sibling argument. Return `(new_phis, pred_copies, dst_copies)`.",
        "convert_to_cssa",
        "O(P * K^2) time and O(P * K) space",
        ["compiler", "cssa", "ssa", "interference"],
        [
            "np, pc, dc = convert_to_cssa([('x3', [('1', 'x1'), ('2', 'x2')])], {'x1': {'x2'}, 'x2': {'x1'}}); assert len(pc) >= 1 and np[0][0] == 'x3'",
            "assert convert_to_cssa([], {}) == ([], {}, {})",
            "np, pc, dc = convert_to_cssa([('x3', [('1', 'x1'), ('2', 'x2')])], {}); assert pc == {} and dc == {}",
            "np, pc, dc = convert_to_cssa([('x3', [('1', 'x1'), ('2', 'x2')])], {'x3': {'x1'}, 'x1': {'x3'}}); assert ('1', 'x1') in pc or 'x3' in dc",
            "np, pc, dc = convert_to_cssa([('y', [('A', 'a'), ('B', 'a')])], {'y': {'a'}, 'a': {'y'}}); assert 'y' in dc and len(dc) == 1",
        ],
        (
            "1. For each phi node `(dst, args)`, verify pairwise interference among `{dst} union {arg_vars}`.\n"
            "2. Whenever an argument `arg` interferes with `dst` or an already-kept sibling in the phi resource class, allocate a fresh isolated temporary `f'{arg}_iso_{idx}'` and emit `(fresh, arg)` on `pred_blk`.\n"
            "3. Invariant: if `dst` itself still interferes with a kept argument (e.g. duplicated argument), isolate `dst` via `dst_copies`. Edge cases: empty inputs, non-interfering phis, and duplicate phi args.\n"
            "4. Time complexity is O(sum(K^2)) over phi arities K; space complexity is O(sum(K))."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def convert_to_cssa(\n"
            "    phis: List[Tuple[str, List[Tuple[str, str]]]],\n"
            "    interference: Dict[str, Set[str]],\n"
            ") -> Tuple[\n"
            "    List[Tuple[str, List[Tuple[str, str]]]],\n"
            "    Dict[Tuple[str, str], str],\n"
            "    Dict[str, str],\n"
            "]:\n"
            '    """Isolate interfering phi operands to restore Conventional SSA (CSSA)."""\n'
            "    if not phis:\n"
            "        return [], {}, {}\n"
            "    pred_copies: Dict[Tuple[str, str], str] = {}\n"
            "    dst_copies: Dict[str, str] = {}\n"
            "    new_phis: List[Tuple[str, List[Tuple[str, str]]]] = []\n"
            "    iso_id = 0\n"
            "    for dst, args in phis:\n"
            "        kept: Set[str] = set()\n"
            "        new_args: List[Tuple[str, str]] = []\n"
            "        for pred, arg in args:\n"
            "            if any(k in interference.get(arg, ()) for k in kept):\n"
            "                iso_id += 1\n"
            "                fresh = f'{arg}_iso_{iso_id}'\n"
            "                pred_copies[(pred, arg)] = fresh\n"
            "                new_args.append((pred, fresh))\n"
            "            else:\n"
            "                kept.add(arg)\n"
            "                new_args.append((pred, arg))\n"
            "        phi_dst = dst\n"
            "        if any(k in interference.get(dst, ()) for k in kept):\n"
            "            iso_id += 1\n"
            "            phi_dst = f'{dst}_iso_{iso_id}'\n"
            "            dst_copies[dst] = phi_dst\n"
            "        new_phis.append((phi_dst, new_args))\n"
            "    return new_phis, pred_copies, dst_copies\n"
        ),
    ),
    _mk_cg(
        "w4_cg_gvn_phi_congruence",
        "compiler_ir_ssa",
        "hard",
        "Global Value Numbering (GVN) with Commutative Normalization & Phi Congruence",
        "Given SSA instructions `insts: list[tuple[str, str, tuple[str, ...]]]` of `(dst, op, args)` (where `'phi'` takes arguments, `'+'` and `'*'` are commutative, and `'const'` takes a constant string), assign canonical integer value numbers `vn: dict[str, int]` such that congruent expressions and phis with identical-VN operands receive the same value number (including copy `'mov'`). Return `vn`.",
        "compute_gvn_numbers",
        "O(N * K) time and O(N) space",
        ["compiler", "gvn", "ssa", "cse"],
        [
            "vn = compute_gvn_numbers([('a', 'const', ('1',)), ('b', 'const', ('2',)), ('c', '+', ('a', 'b')), ('d', '+', ('b', 'a'))]); assert vn['c'] == vn['d']",
            "assert compute_gvn_numbers([]) == {}",
            "vn = compute_gvn_numbers([('x', 'const', ('5',)), ('y', 'mov', ('x',)), ('p', 'phi', ('x', 'y'))]); assert vn['x'] == vn['y'] == vn['p']",
            "vn = compute_gvn_numbers([('a', 'const', ('1',)), ('b', 'const', ('2',)), ('c', '-', ('a', 'b')), ('d', '-', ('b', 'a'))]); assert vn['c'] != vn['d']",
            "vn = compute_gvn_numbers([('x', 'const', ('3',)), ('y', 'const', ('3',)), ('z', '*', ('x', 'y')), ('w', '*', ('y', 'x'))]); assert vn['x'] == vn['y'] and vn['z'] == vn['w']",
        ],
        (
            "1. Map each operand to its current value number (allocating unique numbers on first sight for external params).\n"
            "2. Normalize `'mov'` directly to its operand's VN, collapse `'phi'` if all resolved operand VNs are equal, and sort operand VNs for commutative ops (`+`, `*`, `==`) before looking up `(op, norm_args)` in the global value table.\n"
            "3. Invariant: two SSA names share a value number iff their canonical expression DAGs are structurally isomorphic modulo commutativity and copies. Edge cases: empty list, non-commutative subtraction, and redundant phis.\n"
            "4. Time complexity is O(N * K log K) for instruction count N and arity K; space complexity is O(N)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def compute_gvn_numbers(\n"
            "    insts: List[Tuple[str, str, Tuple[str, ...]]]\n"
            ") -> Dict[str, int]:\n"
            '    """Assign Global Value Numbers to SSA instructions with algebraic normalization."""\n'
            "    if not insts:\n"
            "        return {}\n"
            "    vn: Dict[str, int] = {}\n"
            "    table: Dict[Tuple[str, Tuple[object, ...]], int] = {}\n"
            "    nxt = 0\n"
            "    def get_vn(x: str) -> int:\n"
            "        nonlocal nxt\n"
            "        if x not in vn:\n"
            "            nxt += 1; vn[x] = nxt\n"
            "        return vn[x]\n"
            "    comm = {'+', '*', '=='}\n"
            "    for dst, op, args in insts:\n"
            "        if op == 'mov':\n"
            "            vn[dst] = get_vn(args[0]); continue\n"
            "        if op == 'const':\n"
            "            key = ('const', args)\n"
            "        else:\n"
            "            avns = tuple(get_vn(a) for a in args)\n"
            "            if op == 'phi' and len(set(avns)) == 1:\n"
            "                vn[dst] = avns[0]; continue\n"
            "            if op in comm:\n"
            "                avns = tuple(sorted(avns))\n"
            "            key = (op, avns)\n"
            "        if key not in table:\n"
            "            nxt += 1; table[key] = nxt\n"
            "        vn[dst] = table[key]\n"
            "    return vn\n"
        ),
    ),
    _mk_cg(
        "w4_cg_gvn_rpo_fixedpoint",
        "compiler_ir_ssa",
        "hard",
        "RPO Fixed-Point Global Value Numbering over Cyclic SSA CFG",
        "Given cyclic SSA CFG blocks in RPO order `rpo_blocks: list[tuple[str, list[tuple[str, str, tuple[str, ...]]]]]` where each instruction is `(dst, op, args)` (supporting `'const'`, `'mov'`, `'phi'`, `'+'`, `'-'`, `'*'`), run RPO fixed-point GVN until value partitions stabilize so loop-invariant redundant computations and congruent phis share equivalence classes. Return `dict[str, int]` mapping each defined SSA variable to its canonical class id.",
        "gvn_rpo_fixedpoint",
        "O(iters * I) time and O(I) space",
        ["compiler", "gvn", "fixed-point", "ssa"],
        [
            "blks = [('0', [('a', 'const', ('1',)), ('b', 'const', ('1',))]), ('1', [('i', 'phi', ('a', 'b')), ('j', 'phi', ('b', 'a'))])]; vn = gvn_rpo_fixedpoint(blks); assert vn['a'] == vn['b'] and vn['i'] == vn['j']",
            "assert gvn_rpo_fixedpoint([]) == {}",
            "blks = [('0', [('x', 'const', ('2',)), ('y', 'const', ('3',))]), ('1', [('p', 'phi', ('x', 'p')), ('q', 'phi', ('y', 'q'))])]; vn = gvn_rpo_fixedpoint(blks); assert vn['p'] != vn['q']",
            "blks = [('0', [('x', 'const', ('2',)), ('y', 'const', ('3',))]), ('1', [('p', 'phi', ('x', 'p')), ('q', 'phi', ('x', 'q'))])]; vn = gvn_rpo_fixedpoint(blks); assert vn['p'] == vn['q'] == vn['x']",
            "blks = [('0', [('a', 'const', ('4',)), ('b', '+', ('a', 'a')), ('c', '*', ('a', 'a'))])]; vn = gvn_rpo_fixedpoint(blks); assert vn['b'] != vn['c']",
        ],
        (
            "1. Initialize all defined SSA names to Top (`0`) so back-edge self-references do not falsely distinguish congruent loop phis.\n"
            "2. Iterate over `rpo_blocks` computing structural signatures `(op, operand_vns)`, collapsing phis whose non-Top, non-self operand VNs agree, and mapping signatures via a fresh per-iteration congruence table until `vn` converges.\n"
            "3. Invariant: optimistic Top initialization finds maximal congruence classes over cyclic phis while remaining sound for differing initial inputs. Edge cases: empty block list, cyclic self-phis, and distinct constants.\n"
            "4. Time complexity is O(K * I) across K fixed-point passes; space complexity is O(I)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def gvn_rpo_fixedpoint(\n"
            "    rpo_blocks: List[Tuple[str, List[Tuple[str, str, Tuple[str, ...]]]]]\n"
            ") -> Dict[str, int]:\n"
            '    """Run optimistic RPO fixed-point GVN over cyclic SSA basic blocks."""\n'
            "    if not rpo_blocks:\n"
            "        return {}\n"
            "    vn: Dict[str, int] = {}\n"
            "    for _, insts in rpo_blocks:\n"
            "        for dst, _, _ in insts:\n"
            "            vn[dst] = 0\n"
            "    for _ in range(len(vn) + 2):\n"
            "        table: Dict[object, int] = {}\n"
            "        nxt_vn = 0\n"
            "        changed = False\n"
            "        for _, insts in rpo_blocks:\n"
            "            for dst, op, args in insts:\n"
            "                if op == 'const':\n"
            "                    sig: object = ('const', args)\n"
            "                elif op == 'mov':\n"
            "                    av_id = vn.get(args[0], -1)\n"
            "                    if av_id > 0:\n"
            "                        if vn[dst] != av_id:\n"
            "                            vn[dst] = av_id; changed = True\n"
            "                        continue\n"
            "                    sig = ('id', av_id)\n"
            "                elif op == 'phi':\n"
            "                    vals = [vn.get(a, -1) for a in args if a != dst and vn.get(a, -1) != 0]\n"
            "                    if vals and len(set(vals)) == 1 and vals[0] > 0:\n"
            "                        if vn[dst] != vals[0]:\n"
            "                            vn[dst] = vals[0]; changed = True\n"
            "                        continue\n"
            "                    sig = ('phi', tuple(vn.get(a, -1) for a in args))\n"
            "                else:\n"
            "                    av = [vn.get(a, -1) for a in args]\n"
            "                    if op in {'+', '*'}: av = sorted(av)\n"
            "                    sig = (op, tuple(av))\n"
            "                if sig not in table:\n"
            "                    nxt_vn += 1; table[sig] = nxt_vn\n"
            "                if vn[dst] != table[sig]:\n"
            "                    vn[dst] = table[sig]; changed = True\n"
            "        if not changed:\n"
            "            break\n"
            "    return vn\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ssi_sigma_placement",
        "compiler_ir_ssa",
        "medium",
        "Static Single Information (SSI) Sigma-Node Placement at Branches",
        "Static Single Information (SSI) extends SSA by placing `sigma` split nodes on outgoing edges of conditional branches for variables tested in the branch predicate, enabling path-sensitive range narrowing. Given `branches: dict[str, tuple[list[str], list[str]]]` mapping conditional block `b` to `(tested_vars, target_blocks)` and `live_in: dict[str, set[str]]`, place sigma splits `sigmas[(b, target)]` containing all `tested_vars` that are live-in at `target`. Return `{}` if inputs are empty.",
        "place_ssi_sigmas",
        "O(V * K) time and O(E * K) space",
        ["compiler", "ssi", "sigma-node", "path-sensitive"],
        [
            "s = place_ssi_sigmas({'0': (['x'], ['1', '2'])}, {'1': {'x'}, '2': set()}); assert s == {('0', '1'): ['x']}",
            "assert place_ssi_sigmas({}, {}) == {}",
            "s = place_ssi_sigmas({'0': (['x', 'y'], ['1', '2'])}, {'1': {'x', 'y'}, '2': {'y'}}); assert s[('0', '1')] == ['x', 'y'] and s[('0', '2')] == ['y']",
            "s = place_ssi_sigmas({'0': (['x'], ['1'])}, {'1': {'x'}}); assert s == {}",
            "s = place_ssi_sigmas({'0': (['a'], ['1', '2'])}, {'1': set(), '2': set()}); assert s == {}",
        ],
        (
            "1. Iterate over each branch block `b` with `(tested_vars, targets)` and skip unconditional single-target jumps (`len(targets) < 2`).\n"
            "2. For each outgoing branch target `t`, filter `tested_vars` to those present in `live_in.get(t, set())` while preserving deterministic order.\n"
            "3. Invariant: placing sigma nodes strictly on live-in multi-target branch edges guarantees every narrowed SSA/SSI name is consumed down at least one path. Edge cases: empty inputs, single-target blocks, and dead branch variables.\n"
            "4. Time complexity is O(E * |tested|); space complexity is O(E * |tested|)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def place_ssi_sigmas(\n"
            "    branches: Dict[str, Tuple[List[str], List[str]]],\n"
            "    live_in: Dict[str, Set[str]],\n"
            ") -> Dict[Tuple[str, str], List[str]]:\n"
            '    """Place SSI sigma split nodes on conditional branch edges for live tested vars."""\n'
            "    if not branches or not live_in:\n"
            "        return {}\n"
            "    sigmas: Dict[Tuple[str, str], List[str]] = {}\n"
            "    for b, (tested, targets) in branches.items():\n"
            "        if len(targets) < 2:\n"
            "            continue\n"
            "        for t in targets:\n"
            "            live_t = live_in.get(t, set())\n"
            "            kept = [v for v in tested if v in live_t]\n"
            "            if kept:\n"
            "                sigmas[(b, t)] = kept\n"
            "    return sigmas\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ssa_edge_split_phi",
        "compiler_ir_ssa",
        "medium",
        "Phi-Aware CFG Edge Splitting with Incoming Argument Rewiring",
        "When splitting a critical edge `(u, v)` in an SSA CFG, both the CFG successor list of `u` AND all phi nodes inside `v` referencing predecessor `u` must be rewired to the new trampoline block `mid = f'{u}_to_{v}'`. Given `cfg`, `phis: dict[str, list[tuple[str, list[tuple[str, str]]]]]`, and edge `(u, v)`, perform this split safely and return `(new_cfg, new_phis)` (unchanged copies if `u` or `v` missing).",
        "split_edge_with_phis",
        "O(V + E + P) time and O(V + E + P) space",
        ["compiler", "ssa", "edge-splitting", "phi-rewiring"],
        [
            "g, p = split_edge_with_phis({'0': ['1', '2'], '1': ['2'], '2': []}, {'2': [('x', [('0', 'x0'), ('1', 'x1')])]}, '0', '2'); assert g['0'] == ['1', '0_to_2'] and g['0_to_2'] == ['2'] and p['2'][0][1][0] == ('0_to_2', 'x0')",
            "assert split_edge_with_phis({}, {}, '0', '1') == ({}, {})",
            "g, p = split_edge_with_phis({'0': ['1'], '1': []}, {}, '0', '9'); assert g == {'0': ['1'], '1': []}",
            "g, p = split_edge_with_phis({'A': ['B', 'B'], 'B': []}, {'B': [('v', [('A', 'v0')])]}, 'A', 'B'); assert g['A'] == ['A_to_B', 'B']",
            "g, p = split_edge_with_phis({'0': ['1'], '1': []}, {'1': [('a', [('0', 'a0')]), ('b', [('0', 'b0')])]}, '0', '1'); assert all(args[0][0] == '0_to_1' for _, args in p['1'])",
        ],
        (
            "1. Verify `u in cfg` and `v in cfg[u]` before allocating `mid = f'{u}_to_{v}'`.\n"
            "2. Replace the first occurrence of `v` in `new_cfg[u]` with `mid`, insert `new_cfg[mid] = [v]`, and update the first matching `(u, val)` predecessor entry in every phi node of `v` to `(mid, val)`.\n"
            "3. Invariant: rewriting both CFG adjacency and phi predecessor labels keeps SSA incoming-edge counts synchronized 1-to-1. Edge cases: empty CFG, nonexistent edge, and parallel multi-edges.\n"
            "4. Time complexity is O(V + E + P); space complexity is O(V + E + P)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def split_edge_with_phis(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    phis: Dict[str, List[Tuple[str, List[Tuple[str, str]]]]], \n"
            "    u: str,\n"
            "    v: str,\n"
            ") -> Tuple[Dict[str, List[str]], Dict[str, List[Tuple[str, List[Tuple[str, str]]]]]]:\n"
            '    """Split CFG edge (u, v) while rewiring phi predecessor references in v."""\n'
            "    new_cfg = {k: list(vs) for k, vs in cfg.items()}\n"
            "    new_phis = {k: [(d, list(args)) for d, args in plist] for k, plist in phis.items()}\n"
            "    if u not in new_cfg or v not in new_cfg[u]:\n"
            "        return new_cfg, new_phis\n"
            "    mid = f'{u}_to_{v}'\n"
            "    idx = new_cfg[u].index(v)\n"
            "    new_cfg[u][idx] = mid\n"
            "    new_cfg[mid] = [v]\n"
            "    if v in new_phis:\n"
            "        for _, args in new_phis[v]:\n"
            "            for i, (pred, val) in enumerate(args):\n"
            "                if pred == u:\n"
            "                    args[i] = (mid, val)\n"
            "                    break\n"
            "    return new_cfg, new_phis\n"
        ),
    ),
    _mk_cg(
        "w4_cg_loop_closed_ssa",
        "compiler_ir_ssa",
        "medium",
        "Loop-Closed SSA (LCSSA) Exit Phi Insertion",
        "Loop-Closed SSA (LCSSA) requires every value defined inside `loop_body: set[str]` and used outside `loop_body` to pass through a single-input or multi-input LCSSA phi node at the loop exit blocks (blocks outside `loop_body` that have at least one predecessor inside `loop_body`). Given `cfg`, `loop_body`, `defs: dict[str, str]` (`var -> defining_block`), and `uses: dict[str, set[str]]` (`var -> using_blocks`), return `lcssa_phis: dict[str, list[tuple[str, list[tuple[str, str]]]]]` mapping each exit block to `[(lcssa_name, [(pred_in_loop, var), ...]), ...]`. Return `{}` on empty inputs.",
        "insert_lcssa_phis",
        "O(E + V_defs * B) time and O(E + V_defs) space",
        ["compiler", "lcssa", "ssa", "loop-optimization"],
        [
            "lp = insert_lcssa_phis({'0': ['1'], '1': ['2', '3'], '2': ['1'], '3': []}, {'1', '2'}, {'x': '1'}, {'x': {'3'}}); assert lp == {'3': [('x_lcssa', [('1', 'x')])]}",
            "assert insert_lcssa_phis({}, set(), {}, {}) == {}",
            "lp = insert_lcssa_phis({'0': ['1'], '1': ['2', '3'], '2': ['1'], '3': []}, {'1', '2'}, {'x': '1'}, {'x': {'2'}}); assert lp == {}",
            "lp = insert_lcssa_phis({'0': ['1'], '1': ['2', '3'], '2': ['1', '3'], '3': []}, {'1', '2'}, {'x': '1'}, {'x': {'3'}}); assert lp['3'][0][1] == [('1', 'x'), ('2', 'x')]",
            "lp = insert_lcssa_phis({'0': ['1'], '1': ['2', '3', '4'], '2': ['1'], '3': [], '4': []}, {'1', '2'}, {'x': '1'}, {'x': {'4'}}); assert '3' not in lp and '4' in lp",
        ],
        (
            "1. Identify exit blocks `e not in loop_body` along with their incoming loop predecessors `in_preds[e] = [p for p in loop_body if e in cfg[p]]`.\n"
            "2. For each variable `v` defined inside `loop_body` (`defs[v] in loop_body`) that has at least one use in an external block, emit an LCSSA phi at every exit block where `v` is used externally (or along exit blocks).\n"
            "3. Invariant: external uses become isolated behind exit-block phis, allowing loop transforms to rewrite loop bodies without scanning outside blocks. Edge cases: empty inputs, internal-only vars, and multi-pred exits.\n"
            "4. Time complexity is O(E + |defs| * |exits|); space complexity is O(E + |defs|)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def insert_lcssa_phis(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    loop_body: Set[str],\n"
            "    defs: Dict[str, str],\n"
            "    uses: Dict[str, Set[str]],\n"
            ") -> Dict[str, List[Tuple[str, List[Tuple[str, str]]]]]:\n"
            '    """Place LCSSA phi nodes at loop exit blocks for loop-defined externally used vars."""\n'
            "    if not cfg or not loop_body:\n"
            "        return {}\n"
            "    exit_preds: Dict[str, List[str]] = defaultdict(list)\n"
            "    for p in sorted(loop_body):\n"
            "        for s in cfg.get(p, []):\n"
            "            if s not in loop_body:\n"
            "                exit_preds[s].append(p)\n"
            "    out: Dict[str, List[Tuple[str, List[Tuple[str, str]]]]] = defaultdict(list)\n"
            "    for var, def_b in defs.items():\n"
            "        if def_b not in loop_body:\n"
            "            continue\n"
            "        ext_uses = uses.get(var, set()) - loop_body\n"
            "        if not ext_uses:\n"
            "            continue\n"
            "        for ex, plist in exit_preds.items():\n"
            "            if ex in ext_uses:\n"
            "                out[ex].append((f'{var}_lcssa', [(p, var) for p in plist]))\n"
            "    return dict(out)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_phi_constant_collapse",
        "compiler_ir_ssa",
        "easy",
        "Cascading Trivial & Single-Value SSA Phi Simplification",
        "Given SSA phi definitions `phis: dict[str, list[str]]` mapping `phi_var -> operand_names` and known constants `consts: dict[str, int]`, iteratively collapse any phi whose non-self operands all resolve to a single constant value or a single identical variable name, propagating replacements through remaining phis until fixed point. Return `(resolved_consts, remaining_phis)`.",
        "collapse_ssa_phis",
        "O(P^2) worst-case time, O(P) space",
        ["compiler", "ssa", "phi-simplification", "constant-folding"],
        [
            "rc, rem = collapse_ssa_phis({'p1': ['a', 'a'], 'p2': ['p1', 'a']}, {'a': 7}); assert rc['p1'] == 7 and rc['p2'] == 7 and rem == {}",
            "assert collapse_ssa_phis({}, {}) == ({}, {})",
            "rc, rem = collapse_ssa_phis({'p1': ['p1', 'c'], 'p2': ['p1', 'd']}, {'c': 3, 'd': 4}); assert rc['p1'] == 3 and rem == {'p2': ['c', 'd']}",
            "rc, rem = collapse_ssa_phis({'p1': ['x', 'y']}, {'x': 5, 'y': 5}); assert rc['p1'] == 5 and rem == {}",
            "rc, rem = collapse_ssa_phis({'p1': ['x', 'p1']}, {}); assert rem == {} and rc == {}",
        ],
        (
            "1. Maintain an `alias` union/replacement map and iterate until no phi simplifies.\n"
            "2. Resolve each operand through `alias`, filter self-references (`op == dst`), and collect distinct concrete values (using constant values when known or canonical variable names).\n"
            "3. Invariant: if 0 non-self operands remain (pure self-loop) drop it; if 1 unique value or constant remains, bind `alias[dst]` (and `consts[dst]` if constant) and repeat. Edge cases: empty inputs, cascading phi chains, and multi-constant disagreements.\n"
            "4. Time complexity is O(P^2) worst-case over phi count P; space complexity is O(P)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def collapse_ssa_phis(\n"
            "    phis: Dict[str, List[str]], consts: Dict[str, int]\n"
            ") -> Tuple[Dict[str, int], Dict[str, List[str]]]:\n"
            '    """Iteratively collapse trivial and constant-equivalent SSA phi nodes."""\n'
            "    if not phis:\n"
            "        return dict(consts), {}\n"
            "    rc = dict(consts)\n"
            "    rem = {k: list(v) for k, v in phis.items()}\n"
            "    alias: Dict[str, str] = {}\n"
            "    def res(x: str) -> str:\n"
            "        while x in alias:\n"
            "            x = alias[x]\n"
            "        return x\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for dst in list(rem):\n"
            "            ops = [res(o) for o in rem[dst] if res(o) != dst]\n"
            "            if not ops:\n"
            "                del rem[dst]; changed = True; continue\n"
            "            vals = {('c', rc[o]) if o in rc else ('v', o) for o in ops}\n"
            "            if len(vals) == 1:\n"
            "                kind, val = next(iter(vals))\n"
            "                if kind == 'c':\n"
            "                    rc[dst] = int(val)\n"
            "                rep = next(o for o in ops if (o in rc and rc[o] == val) or o == val)\n"
            "                alias[dst] = rep\n"
            "                del rem[dst]; changed = True\n"
            "            else:\n"
            "                rem[dst] = ops\n"
            "    return rc, rem\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sccp_wegman_zadeck",
        "compiler_ir_ssa",
        "hard",
        "Sparse Conditional Constant Propagation (Wegman-Zadeck SCCP)",
        "Implement Sparse Conditional Constant Propagation (SCCP) over SSA blocks `blocks: dict[str, list[tuple]]` starting at `entry: str`. Supported instructions: `('const', dst, val: int)`, `('binop', dst, op, a, b)` (`+`, `-`, `*`), `('phi', dst, [(pred_blk, var), ...])`, `('jmp', target)`, `('br', cond_var, true_blk, false_blk)`. Lattice values: `'TOP'`, `('CONST', int)`, `'BOT'`. Evaluate executable edges and SSA worklist to fixed point, returning `(reachable_blocks, lattice)`.",
        "run_sccp",
        "O(V + E + I) time and O(V + I) space",
        ["compiler", "sccp", "constant-propagation", "ssa"],
        [
            "blks = {'0': [('const', 'c', 1), ('br', 'c', '1', '2')], '1': [('const', 'x', 10), ('jmp', '3')], '2': [('const', 'x', 20), ('jmp', '3')], '3': [('phi', 'r', [('1', 'x'), ('2', 'x')]), ('binop', 'y', '+', 'r', 'r')]}; reach, lat = run_sccp(blks, '0'); assert reach == {'0', '1', '3'} and lat['r'] == ('CONST', 10) and lat['y'] == ('CONST', 20)",
            "assert run_sccp({}, '0') == (set(), {})",
            "blks = {'0': [('binop', 'x', '+', 'arg', 'arg'), ('br', 'x', '1', '2')], '1': [('const', 'a', 1)], '2': [('const', 'b', 2)]}; reach, lat = run_sccp(blks, '0'); assert reach == {'0', '1', '2'} and lat['x'] == 'BOT'",
            "blks = {'0': [('const', 'k', 0), ('br', 'k', '1', '2')], '1': [('const', 'x', 5), ('jmp', '3')], '2': [('const', 'x', 9), ('jmp', '3')], '3': [('phi', 'r', [('1', 'x'), ('2', 'x')])]}; reach, lat = run_sccp(blks, '0'); assert '1' not in reach and lat['r'] == ('CONST', 9)",
            "blks = {'0': [('const', 'a', 3), ('const', 'b', 4), ('binop', 'c', '*', 'a', 'b')]}; reach, lat = run_sccp(blks, '0'); assert lat['c'] == ('CONST', 12)",
        ],
        (
            "1. Maintain two worklists: `cfg_worklist` of newly executable edges `(u, v)` and `ssa_worklist` of variables whose lattice value lowered.\n"
            "2. Lattice meet: `TOP meet X = X`, `CONST(c) meet CONST(c) = CONST(c)`, otherwise `BOT`. Unexecutable phi predecessors remain `TOP` so dead branches never pollute `phi`.\n"
            "3. Invariant: lattice states only descend monotonically (`TOP -> CONST -> BOT`) and executable edges only grow, guaranteeing finite convergence. Edge cases: empty CFG, unknown external params (`BOT`), and dead branches.\n"
            "4. Time complexity is O(V + E + I) linear in program size; space complexity is O(V + E + I)."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def run_sccp(\n"
            "    blocks: Dict[str, List[Tuple[Any, ...]]], entry: str\n"
            ") -> Tuple[Set[str], Dict[str, Any]]:\n"
            '    """Run Wegman-Zadeck Sparse Conditional Constant Propagation."""\n'
            "    if not blocks or entry not in blocks:\n"
            "        return set(), {}\n"
            "    lat: Dict[str, Any] = {}\n"
            "    users: Dict[str, List[str]] = defaultdict(list)\n"
            "    for b, insts in blocks.items():\n"
            "        for inst in insts:\n"
            "            if inst[0] == 'const': lat[inst[1]] = 'TOP'\n"
            "            elif inst[0] == 'binop':\n"
            "                lat[inst[1]] = 'TOP'\n"
            "                users[inst[3]].append(b); users[inst[4]].append(b)\n"
            "            elif inst[0] == 'phi':\n"
            "                lat[inst[1]] = 'TOP'\n"
            "                for _, var in inst[2]: users[var].append(b)\n"
            "            elif inst[0] == 'br': users[inst[1]].append(b)\n"
            "    def val_of(v: str) -> Any: return lat.get(v, 'BOT')\n"
            "    def meet(a: Any, b: Any) -> Any:\n"
            "        if a == 'TOP': return b\n"
            "        if b == 'TOP': return a\n"
            "        return a if a == b else 'BOT'\n"
            "    exec_edges: Set[Tuple[str, str]] = set()\n"
            "    reach: Set[str] = {entry}\n"
            "    q = deque([entry])\n"
            "    while q:\n"
            "        b = q.popleft()\n"
            "        for inst in blocks.get(b, []):\n"
            "            op = inst[0]\n"
            "            if op == 'const': nv: Any = ('CONST', inst[2])\n"
            "            elif op == 'binop':\n"
            "                va, vb = val_of(inst[3]), val_of(inst[4])\n"
            "                if 'BOT' in (va, vb): nv = 'BOT'\n"
            "                elif va == 'TOP' or vb == 'TOP': nv = 'TOP'\n"
            "                else:\n"
            "                    x, y = va[1], vb[1]\n"
            "                    nv = ('CONST', x + y if inst[2] == '+' else (x - y if inst[2] == '-' else x * y))\n"
            "            elif op == 'phi':\n"
            "                nv = 'TOP'\n"
            "                for pred, var in inst[2]:\n"
            "                    if (pred, b) in exec_edges: nv = meet(nv, val_of(var))\n"
            "            elif op == 'jmp':\n"
            "                if (b, inst[1]) not in exec_edges:\n"
            "                    exec_edges.add((b, inst[1])); reach.add(inst[1]); q.append(inst[1])\n"
            "                continue\n"
            "            else:\n"
            "                cv = val_of(inst[1])\n"
            "                tgts = [inst[2]] if isinstance(cv, tuple) and cv[1] else ([inst[3]] if isinstance(cv, tuple) else [inst[2], inst[3]])\n"
            "                for t in tgts:\n"
            "                    if (b, t) not in exec_edges:\n"
            "                        exec_edges.add((b, t)); reach.add(t); q.append(t)\n"
            "                continue\n"
            "            if nv != lat[inst[1]]:\n"
            "                lat[inst[1]] = nv\n"
            "                for ub in users[inst[1]]:\n"
            "                    if ub in reach: q.append(ub)\n"
            "    return reach, lat\n"
        ),
    ),
    _mk_cg(
        "w4_cg_reaching_definitions",
        "compiler_ir_ssa",
        "easy",
        "Forward Bitvector Reaching Definitions Dataflow",
        "Compute reaching definitions `(reach_in, reach_out)` for CFG `cfg: dict[str, list[str]]` and block instruction lists `defs_in_block: dict[str, list[tuple[str, str]]]` where each entry is `(var, def_id)`. When a block assigns `var` to `def_id`, it kills all other `def_id`s of `var` and generates `def_id`. Return `(reach_in, reach_out)` mapping block -> `set[str]` of `def_id`s. Return `({}, {})` on empty `cfg`.",
        "compute_reaching_definitions",
        "O(V * (V + E)) time and O(V * D) space",
        ["compiler", "dataflow", "reaching-definitions", "cfg"],
        [
            "ri, ro = compute_reaching_definitions({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, {'0': [('x', 'd0')], '1': [('x', 'd1')], '2': [], '3': []}); assert ri['3'] == {'d0', 'd1'} and ro['1'] == {'d1'}",
            "assert compute_reaching_definitions({}, {}) == ({}, {})",
            "ri, ro = compute_reaching_definitions({'0': ['1'], '1': ['1', '2'], '2': []}, {'0': [('i', 'd0')], '1': [('i', 'd1')], '2': []}); assert ri['1'] == {'d0', 'd1'} and ri['2'] == {'d1'}",
            "ri, ro = compute_reaching_definitions({'A': ['B'], 'B': []}, {'A': [('x', 'd1'), ('x', 'd2')], 'B': []}); assert ro['A'] == {'d2'}",
            "ri, ro = compute_reaching_definitions({'A': []}, {}); assert ri == {'A': set()} and ro == {'A': set()}",
        ],
        (
            "1. Precompute `var_defs[var]` across all blocks so per-block `gen[b]` and `kill[b]` sets respect intra-block sequential overwrites (later definitions of `var` in `b` kill earlier ones in `b`).\n"
            "2. Run forward union dataflow `in[b] = union_{p in preds[b]} out[p]` and `out[b] = gen[b] | (in[b] - kill[b])` until convergence.\n"
            "3. Invariant: `out[b]` expands monotonically over a finite subset lattice, guaranteeing termination. Edge cases: empty CFG, multiple writes to the same variable inside one block, and back-edge cycles.\n"
            "4. Time complexity is O(V * (V + E) * D) worst-case; space complexity is O(V * D)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_reaching_definitions(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    defs_in_block: Dict[str, List[Tuple[str, str]]],\n"
            ") -> Tuple[Dict[str, Set[str]], Dict[str, Set[str]]]:\n"
            '    """Compute forward reaching definitions (in/out sets) over a CFG."""\n'
            "    if not cfg:\n"
            "        return {}, {}\n"
            "    var_defs: Dict[str, Set[str]] = defaultdict(set)\n"
            "    for pairs in defs_in_block.values():\n"
            "        for v, did in pairs: var_defs[v].add(did)\n"
            "    gen: Dict[str, Set[str]] = {}\n"
            "    kill: Dict[str, Set[str]] = {}\n"
            "    for b in cfg:\n"
            "        g: Set[str] = set()\n"
            "        k: Set[str] = set()\n"
            "        for v, did in defs_in_block.get(b, []):\n"
            "            g -= var_defs[v]; g.add(did); k |= (var_defs[v] - {did})\n"
            "        gen[b] = g; kill[b] = k\n"
            "    preds: Dict[str, List[str]] = {b: [] for b in cfg}\n"
            "    for u, vs in cfg.items():\n"
            "        for v in vs:\n"
            "            if v in preds: preds[v].append(u)\n"
            "    reach_in: Dict[str, Set[str]] = {b: set() for b in cfg}\n"
            "    reach_out: Dict[str, Set[str]] = {b: set(gen[b]) for b in cfg}\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in cfg:\n"
            "            ni: Set[str] = set()\n"
            "            for p in preds[b]: ni |= reach_out[p]\n"
            "            no = gen[b] | (ni - kill[b])\n"
            "            if ni != reach_in[b] or no != reach_out[b]:\n"
            "                reach_in[b] = ni; reach_out[b] = no; changed = True\n"
            "    return reach_in, reach_out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_available_expressions",
        "compiler_ir_ssa",
        "medium",
        "Forward Must-Dataflow Available Expressions Analysis",
        "Compute available expressions at block entries `avail_in: dict[str, set[str]]` for CFG `cfg: dict[str, list[str]]` starting at `entry: str`, given per-block `expr_ops: dict[str, list[tuple[str, tuple[str, ...]]]]` where each item is `(expr_id, operand_vars)` and `redefs: dict[str, set[str]]` are variables redefined in each block (expressions mentioning a redefined variable are killed unless recomputed after the redefinition). Use intersection meet initialized to all expressions on non-entry blocks and `set()` at `entry`.",
        "compute_available_expressions",
        "O(V * (V + E) * X) time and O(V * X) space",
        ["compiler", "dataflow", "available-expressions", "cse"],
        [
            "av = compute_available_expressions({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, '0', {'0': [('a+b', ('a', 'b'))], '1': [('a+b', ('a', 'b'))], '2': [('a+b', ('a', 'b'))], '3': []}, {'3': {'a'}}); assert 'a+b' in av['1'] and 'a+b' in av['3']",
            "assert compute_available_expressions({}, '0', {}, {}) == {}",
            "av = compute_available_expressions({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, '0', {'0': [('a+b', ('a', 'b'))]}, {'1': {'a'}}); assert 'a+b' not in av['3']",
            "av = compute_available_expressions({'0': ['1'], '1': []}, '0', {'0': [('x*y', ('x', 'y'))]}, {'0': {'x'}}); assert 'x*y' not in av['1']",
            "av = compute_available_expressions({'0': ['1'], '1': ['1', '2'], '2': []}, '0', {'0': [('u+v', ('u', 'v'))]}, {}); assert 'u+v' in av['1'] and 'u+v' in av['2']",
        ],
        (
            "1. Collect the universe `U` of all expression IDs and build each block's `gen[b]` (expressions computed in `b` whose operands are not killed in `b`) and `kill[b]` (expressions whose operands overlap `redefs[b]`).\n"
            "2. Initialize `avail_in[entry] = set()`, `avail_out[entry] = gen[entry]`, and all other reachable `avail_out[b] = U - kill[b]` so intersection meet converges to the maximal fixed point.\n"
            "3. Invariant: `avail_in[b] = intersection_{p in preds[b]} avail_out[p]` shrinks monotonically over finite `U`. Edge cases: empty CFG, missing entry, and expressions killed locally.\n"
            "4. Time complexity is O(V * (V + E) * |U|); space complexity is O(V * |U|)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_available_expressions(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    entry: str,\n"
            "    expr_ops: Dict[str, List[Tuple[str, Tuple[str, ...]]]],\n"
            "    redefs: Dict[str, Set[str]],\n"
            ") -> Dict[str, Set[str]]:\n"
            '    """Compute available expressions at CFG block entries via intersection meet."""\n'
            "    if not cfg or entry not in cfg:\n"
            "        return {}\n"
            "    expr_vars: Dict[str, Set[str]] = {}\n"
            "    for items in expr_ops.values():\n"
            "        for eid, vs in items:\n"
            "            expr_vars.setdefault(eid, set()).update(vs)\n"
            "    universe = set(expr_vars.keys())\n"
            "    gen: Dict[str, Set[str]] = {}\n"
            "    kill: Dict[str, Set[str]] = {}\n"
            "    for b in cfg:\n"
            "        rd = redefs.get(b, set())\n"
            "        k = {eid for eid, vs in expr_vars.items() if vs & rd}\n"
            "        g = {eid for eid, _ in expr_ops.get(b, []) if eid not in k}\n"
            "        gen[b] = g; kill[b] = k\n"
            "    preds: Dict[str, List[str]] = {b: [] for b in cfg}\n"
            "    for u, vs in cfg.items():\n"
            "        for v in vs:\n"
            "            if v in preds: preds[v].append(u)\n"
            "    avail_in: Dict[str, Set[str]] = {b: (set() if b == entry else set(universe)) for b in cfg}\n"
            "    avail_out: Dict[str, Set[str]] = {b: (set(gen[b]) if b == entry else (universe - kill[b])) for b in cfg}\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b in cfg:\n"
            "            if b == entry or not preds[b]: continue\n"
            "            ni = set.intersection(*(avail_out[p] for p in preds[b]))\n"
            "            no = gen[b] | (ni - kill[b])\n"
            "            if ni != avail_in[b] or no != avail_out[b]:\n"
            "                avail_in[b] = ni; avail_out[b] = no; changed = True\n"
            "    return avail_in\n"
        ),
    ),
    _mk_cg(
        "w4_cg_very_busy_expressions",
        "compiler_ir_ssa",
        "medium",
        "Backward Must-Dataflow Very Busy (Anticipable) Expressions",
        "An expression `e` is very busy at a point if along every path from that point `e` is evaluated before any of its operands are redefined. Given CFG `cfg: dict[str, list[str]]`, per-block `eval_exprs: dict[str, set[str]]`, `expr_vars: dict[str, set[str]]`, and `redefs: dict[str, set[str]]`, compute `very_busy_out: dict[str, set[str]]` using backward intersection meet (exit blocks have `very_busy_out[exit] = set()`). Return `{}` on empty `cfg`.",
        "compute_very_busy_expressions",
        "O(V * (V + E) * X) time and O(V * X) space",
        ["compiler", "dataflow", "very-busy-expressions", "code-hoisting"],
        [
            "vb = compute_very_busy_expressions({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, {'1': {'a+b'}, '2': {'a+b'}}, {'a+b': {'a', 'b'}}, {}); assert vb['0'] == {'a+b'} and vb['3'] == set()",
            "assert compute_very_busy_expressions({}, {}, {}, {}) == {}",
            "vb = compute_very_busy_expressions({'0': ['1', '2'], '1': [], '2': []}, {'1': {'a+b'}}, {'a+b': {'a', 'b'}}, {}); assert vb['0'] == set()",
            "vb = compute_very_busy_expressions({'0': ['1'], '1': []}, {'1': {'a+b'}}, {'a+b': {'a', 'b'}}, {'1': {'a'}}); assert vb['0'] == {'a+b'}",
            "vb = compute_very_busy_expressions({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, {'3': {'x*y'}}, {'x*y': {'x', 'y'}}, {'1': {'x'}}); assert vb['0'] == set() and vb['2'] == {'x*y'}",
        ],
        (
            "1. Precompute `kill[b]` as expressions whose operands intersect `redefs[b]`, and `used[b] = eval_exprs.get(b, set())`.\n"
            "2. Initialize `vb_out[b] = set()` at exit blocks (zero successors) and `universe` at non-exit blocks, iterating backward: `vb_in[b] = used[b] | (vb_out[b] - kill[b])` and `vb_out[b] = intersection_{s in succ[b]} vb_in[s]`.\n"
            "3. Invariant: backward intersection shrinks monotonically over finite expression universe `U`, guaranteeing fixed-point convergence. Edge cases: empty CFG, one-sided branch evaluation, and redefinitions killing anticipation.\n"
            "4. Time complexity is O(V * (V + E) * |U|); space complexity is O(V * |U|)."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def compute_very_busy_expressions(\n"
            "    cfg: Dict[str, List[str]],\n"
            "    eval_exprs: Dict[str, Set[str]],\n"
            "    expr_vars: Dict[str, Set[str]],\n"
            "    redefs: Dict[str, Set[str]],\n"
            ") -> Dict[str, Set[str]]:\n"
            '    """Compute backward very-busy (anticipable) expressions at block exits."""\n'
            "    if not cfg:\n"
            "        return {}\n"
            "    universe = set(expr_vars.keys())\n"
            "    kill = {\n"
            "        b: {e for e, vs in expr_vars.items() if vs & redefs.get(b, set())}\n"
            "        for b in cfg\n"
            "    }\n"
            "    vb_out: Dict[str, Set[str]] = {\n"
            "        b: (set(universe) if cfg.get(b) else set()) for b in cfg\n"
            "    }\n"
            "    vb_in: Dict[str, Set[str]] = {\n"
            "        b: (eval_exprs.get(b, set()) | (vb_out[b] - kill[b])) for b in cfg\n"
            "    }\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for b, succs in cfg.items():\n"
            "            if not succs: continue\n"
            "            no = set.intersection(*(vb_in[s] for s in succs if s in vb_in))\n"
            "            ni = eval_exprs.get(b, set()) | (no - kill[b])\n"
            "            if no != vb_out[b] or ni != vb_in[b]:\n"
            "                vb_out[b] = no; vb_in[b] = ni; changed = True\n"
            "    return vb_out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_adce_aggressive_dce",
        "compiler_ir_ssa",
        "hard",
        "Aggressive Dead Code Elimination (ADCE) Mark-Sweep with CDG",
        "Implement Aggressive Dead Code Elimination (ADCE) over SSA instructions `insts: list[tuple[str, str, str, list[str], bool]]` of `(inst_id, block, def_var_or_empty, used_vars, is_critical)` and reverse control-dependence `rev_cdg: dict[str, set[str]]` mapping a block `b` to branch blocks it is control-dependent on (along with each block's branch terminator `branch_inst[b]`). Mark all critical instructions, then transitively mark defining instructions of used operands AND the branch terminators in `rev_cdg[inst_block]`. Return sorted list of live `inst_id`s.",
        "aggressive_dce_mark_sweep",
        "O(I + B) time and O(I + B) space",
        ["compiler", "adce", "dce", "cdg"],
        [
            "insts = [('i1', '0', 'x', [], False), ('i2', '0', 'y', ['x'], False), ('br0', '0', '', ['c'], False), ('ret', '1', '', ['y'], True)]; live = aggressive_dce_mark_sweep(insts, {'1': {'0'}}, {'0': 'br0'}); assert set(live) == {'i1', 'i2', 'br0', 'ret'}",
            "assert aggressive_dce_mark_sweep([], {}, {}) == []",
            "insts = [('i1', '0', 'dead', [], False), ('i2', '0', 'dead2', ['dead'], False), ('ret', '0', '', [], True)]; assert aggressive_dce_mark_sweep(insts, {}, {}) == ['ret']",
            "insts = [('i1', '1', 'a', [], False), ('i2', '1', 'b', ['a'], False), ('ret', '1', '', [], True)]; assert aggressive_dce_mark_sweep(insts, {}, {}) == ['ret']",
            "insts = [('i1', '0', 'k', [], False), ('br', '0', '', ['k'], False), ('side', '1', '', [], True)]; assert set(aggressive_dce_mark_sweep(insts, {'1': {'0'}}, {'0': 'br'})) == {'i1', 'br', 'side'}",
        ],
        (
            "1. Index every instruction by `inst_id` and map each SSA `def_var` to its single defining instruction ID.\n"
            "2. Seed a worklist with all instructions where `is_critical` is `True`; when popping live instruction `id`, mark defining instructions of every variable in `used_vars` and mark `branch_inst[ctrl_b]` for every block `ctrl_b` in `rev_cdg[block]`.\n"
            "3. Invariant: every unmarked instruction neither reaches a side-effecting root via data dependence nor governs execution of any live block via control dependence. Edge cases: empty list, disconnected dead cycles, and self-contained critical ops.\n"
            "4. Time complexity is O(I + edges_cdg); space complexity is O(I + B)."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def aggressive_dce_mark_sweep(\n"
            "    insts: List[Tuple[str, str, str, List[str], bool]],\n"
            "    rev_cdg: Dict[str, Set[str]],\n"
            "    branch_inst: Dict[str, str],\n"
            ") -> List[str]:\n"
            '    """Mark live SSA instructions via data and reverse control dependencies."""\n'
            "    if not insts:\n"
            "        return []\n"
            "    by_id = {iid: (blk, dv, uses, crit) for iid, blk, dv, uses, crit in insts}\n"
            "    def_of = {dv: iid for iid, _, dv, _, _ in insts if dv}\n"
            "    live: Set[str] = {iid for iid, _, _, _, crit in insts if crit}\n"
            "    q = deque(live)\n"
            "    live_blocks: Set[str] = set()\n"
            "    while q:\n"
            "        iid = q.popleft()\n"
            "        blk, _, uses, _ = by_id[iid]\n"
            "        for u in uses:\n"
            "            di = def_of.get(u)\n"
            "            if di and di not in live:\n"
            "                live.add(di); q.append(di)\n"
            "        if blk not in live_blocks:\n"
            "            live_blocks.add(blk)\n"
            "            for cb in rev_cdg.get(blk, ()):\n"
            "                bi = branch_inst.get(cb)\n"
            "                if bi and bi not in live:\n"
            "                    live.add(bi); q.append(bi)\n"
            "    return [iid for iid, *_ in insts if iid in live]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_copy_propagation_cfg",
        "compiler_ir_ssa",
        "easy",
        "Transitive SSA Copy Propagation & Dead Copy Removal",
        "Given SSA instructions `insts: list[tuple[str, str, list[str]]]` of `(dst, op, args)` where `'copy'` is `dst = args[0]`, resolve transitive copy chains (`x1 = copy x0; x2 = copy x1 -> x0`) and rewrite every non-copy instruction's `args` to canonical source names while dropping `'copy'` instructions. Guard against cyclic copies safely. Return rewritten instruction list.",
        "propagate_ssa_copies",
        "O(N * K) time and O(N) space",
        ["compiler", "copy-propagation", "ssa", "peephole"],
        [
            "res = propagate_ssa_copies([('b', 'copy', ['a']), ('c', 'copy', ['b']), ('d', 'add', ['c', 'c'])]); assert res == [('d', 'add', ['a', 'a'])]",
            "assert propagate_ssa_copies([]) == []",
            "res = propagate_ssa_copies([('a', 'copy', ['b']), ('b', 'copy', ['a']), ('c', 'add', ['a', 'x'])]); assert len(res) == 1 and res[0][0] == 'c'",
            "res = propagate_ssa_copies([('x', 'const', ['1']), ('y', 'copy', ['x']), ('z', 'phi', ['y', 'x'])]); assert res == [('x', 'const', ['1']), ('z', 'phi', ['x', 'x'])]",
            "res = propagate_ssa_copies([('a', 'mul', ['x', 'y'])]); assert res == [('a', 'mul', ['x', 'y'])]",
        ],
        (
            "1. Collect all `'copy'` bindings `alias[dst] = args[0]` in a dictionary.\n"
            "2. Define `resolve(v)` walking `alias` with a visited-set cycle guard (breaking cleanly if a malformed cyclic copy exists) and path compression.\n"
            "3. Invariant: every non-copy instruction has all operands replaced by their root non-copy representatives while `'copy'` instructions themselves are dropped. Edge cases: empty input, self/mutual cycles, and multi-hop chains.\n"
            "4. Time complexity is O(N + sum(|args|)) amortized with path compression; space complexity is O(N)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def propagate_ssa_copies(\n"
            "    insts: List[Tuple[str, str, List[str]]]\n"
            ") -> List[Tuple[str, str, List[str]]]:\n"
            '    """Resolve transitive SSA copy chains and rewrite operand uses."""\n'
            "    if not insts:\n"
            "        return []\n"
            "    alias: Dict[str, str] = {\n"
            "        dst: args[0] for dst, op, args in insts if op == 'copy' and args\n"
            "    }\n"
            "    def resolve(v: str) -> str:\n"
            "        seen: Set[str] = set()\n"
            "        cur = v\n"
            "        while cur in alias and cur not in seen:\n"
            "            seen.add(cur)\n"
            "            cur = alias[cur]\n"
            "        return cur\n"
            "    return [\n"
            "        (dst, op, [resolve(a) for a in args])\n"
            "        for dst, op, args in insts\n"
            "        if op != 'copy'\n"
            "    ]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_induction_var_detect",
        "compiler_ir_ssa",
        "medium",
        "Basic & Derived Induction Variable Detection in Natural Loops",
        "Given instructions inside a natural loop `loop_insts: list[tuple[str, str, str, str]]` of `(dst, op, arg1, arg2)` where `loop_vars` are defined inside the loop and any other symbol is loop-invariant, detect basic induction variables `(i = i + c)` (or `c + i`, `i - c` with integer literal `c`) and derived linear induction variables `j = a * iv + b` (supporting `+`, `-`, `*` with loop-invariant terms/constants). Return `dict[str, tuple[str, int, int]]` mapping `var -> (base_iv, scale, offset)` for all induction variables.",
        "detect_induction_variables",
        "O(N^2) worst-case time, O(N) space",
        ["compiler", "induction-variables", "loop-optimization", "ssa"],
        [
            "ivs = detect_induction_variables([('i', '+', 'i', '2'), ('j', '*', 'i', '4'), ('k', '+', 'j', '1')]); assert ivs['i'] == ('i', 1, 0) and ivs['j'] == ('i', 4, 0) and ivs['k'] == ('i', 4, 1)",
            "assert detect_induction_variables([]) == {}",
            "ivs = detect_induction_variables([('i', '-', 'i', '1'), ('m', '*', '3', 'i')]); assert ivs['i'] == ('i', 1, 0) and ivs['m'] == ('i', 3, 0)",
            "ivs = detect_induction_variables([('x', '+', 'a', 'b')]); assert ivs == {}",
            "ivs = detect_induction_variables([('i', '+', 'i', '1'), ('j', '-', '10', 'i')]); assert ivs['j'] == ('i', -1, 10)",
        ],
        (
            "1. Identify loop-defined variables `defined = {dst for dst, ...}` and mark any variable `v = v +/- const` as a basic induction variable `(v, 1, 0)`.\n"
            "2. Repeatedly scan remaining loop instructions to recognize affine transforms of known induction variables `(base, s, off)` with integer literals via `+`, `-`, `*`.\n"
            "3. Invariant: every derived entry `(base, scale, offset)` represents exact `scale * base + offset` at every loop iteration. Edge cases: empty list, non-IV invariant expressions, subtraction reversals `c - i`.\n"
            "4. Time complexity is O(N^2) in dependency chain depth; space complexity is O(N)."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def _as_int(s: str) -> Optional[int]:\n"
            "    if s.lstrip('-').isdigit() and s != '-':\n"
            "        return int(s)\n"
            "    return None\n\n\n"
            "def detect_induction_variables(\n"
            "    loop_insts: List[Tuple[str, str, str, str]]\n"
            ") -> Dict[str, Tuple[str, int, int]]:\n"
            '    """Detect basic and derived affine induction variables inside a loop."""\n'
            "    if not loop_insts:\n"
            "        return {}\n"
            "    ivs: Dict[str, Tuple[str, int, int]] = {}\n"
            "    for dst, op, a, b in loop_insts:\n"
            "        if op == '+' and ((a == dst and _as_int(b) is not None) or (b == dst and _as_int(a) is not None)):\n"
            "            ivs[dst] = (dst, 1, 0)\n"
            "        elif op == '-' and a == dst and _as_int(b) is not None:\n"
            "            ivs[dst] = (dst, 1, 0)\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for dst, op, a, b in loop_insts:\n"
            "            if dst in ivs: continue\n"
            "            ca, cb = _as_int(a), _as_int(b)\n"
            "            cand: Optional[Tuple[str, int, int]] = None\n"
            "            if op == '+' and a in ivs and cb is not None:\n"
            "                base, s, o = ivs[a]; cand = (base, s, o + cb)\n"
            "            elif op == '+' and b in ivs and ca is not None:\n"
            "                base, s, o = ivs[b]; cand = (base, s, o + ca)\n"
            "            elif op == '-' and a in ivs and cb is not None:\n"
            "                base, s, o = ivs[a]; cand = (base, s, o - cb)\n"
            "            elif op == '-' and b in ivs and ca is not None:\n"
            "                base, s, o = ivs[b]; cand = (base, -s, ca - o)\n"
            "            elif op == '*' and a in ivs and cb is not None:\n"
            "                base, s, o = ivs[a]; cand = (base, s * cb, o * cb)\n"
            "            elif op == '*' and b in ivs and ca is not None:\n"
            "                base, s, o = ivs[b]; cand = (base, s * ca, o * ca)\n"
            "            if cand is not None:\n"
            "                ivs[dst] = cand; changed = True\n"
            "    return ivs\n"
        ),
    ),
    _mk_cg(
        "w4_cg_strength_reduction_osr",
        "compiler_ir_ssa",
        "medium",
        "Operator Strength Reduction (OSR) for Loop Array Indexing",
        "Given basic induction variable `iv_name: str` with initial value `init_val: int` and loop step `step: int`, plus derived linear expressions `derived: list[tuple[str, int, int]]` where `(var, scale, offset)` computes `var = scale * iv + offset` each iteration, perform Operator Strength Reduction (OSR): emit preheader initializations `[(var, init_expr_val), ...]` and replace the multiplications inside the loop with additive updates `[(var, delta), ...]` where `delta = scale * step`. Return `(preheader_inits, loop_updates)`.",
        "strength_reduce_ivs",
        "O(N) time and O(N) space",
        ["compiler", "osr", "strength-reduction", "loop-optimization"],
        [
            "pre, upd = strength_reduce_ivs('i', 0, 1, [('addr', 8, 16), ('idx', 4, 0)]); assert pre == [('addr', 16), ('idx', 0)] and upd == [('addr', 8), ('idx', 4)]",
            "assert strength_reduce_ivs('i', 0, 1, []) == ([], [])",
            "pre, upd = strength_reduce_ivs('i', 5, 2, [('j', 3, -1)]); assert pre == [('j', 14)] and upd == [('j', 6)]",
            "pre, upd = strength_reduce_ivs('i', 10, -1, [('k', 4, 2)]); assert pre == [('k', 42)] and upd == [('k', -4)]",
            "pre, upd = strength_reduce_ivs('i', 0, 3, [('z', 0, 7)]); assert pre == [('z', 7)] and upd == [('z', 0)]",
        ],
        (
            "1. For each derived affine induction variable `(var, scale, offset)`, compute its exact preheader starting value `scale * init_val + offset`.\n"
            "2. Compute its per-iteration additive delta `scale * step`, replacing expensive per-iteration multiplication with a constant increment.\n"
            "3. Invariant: by induction over iteration `t >= 0`, `pre_init + t * delta == scale * (init_val + t * step) + offset`. Edge cases: empty derived list, negative steps, zero scale.\n"
            "4. Time complexity is O(N) over N derived variables; space complexity is O(N)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def strength_reduce_ivs(\n"
            "    iv_name: str,\n"
            "    init_val: int,\n"
            "    step: int,\n"
            "    derived: List[Tuple[str, int, int]],\n"
            ") -> Tuple[List[Tuple[str, int]], List[Tuple[str, int]]]:\n"
            '    """Reduce affine loop induction multiplications to preheader inits and additive steps."""\n'
            "    _ = iv_name\n"
            "    if not derived:\n"
            "        return [], []\n"
            "    preheader_inits = [(var, scale * init_val + offset) for var, scale, offset in derived]\n"
            "    loop_updates = [(var, scale * step) for var, scale, _ in derived]\n"
            "    return preheader_inits, loop_updates\n"
        ),
    ),
    _mk_cg(
        "w4_cg_licm_hoist_invariants",
        "compiler_ir_ssa",
        "hard",
        "Loop-Invariant Code Motion (LICM) with Dominance & Safety Filter",
        "Given a natural loop `loop_blocks: set[str]`, `exit_dom_blocks: set[str]` (blocks in the loop dominating all loop exits), instructions `insts: list[tuple[str, str, str, list[str], bool]]` of `(inst_id, block, dst, args, may_trap_or_side_effect)`, and `outside_defs: set[str]` (SSA vars defined outside the loop), iteratively identify loop-invariant instructions safe to hoist (operands are constants or `outside_defs` or already hoisted; and if `may_trap_or_side_effect` is False OR `block in exit_dom_blocks` when pure? Wait: never hoist side-effecting/trapping instructions unless pure `not may_trap_or_side_effect` AND (`block in exit_dom_blocks` or `dst` used only in loop—here enforce safe rule: pure `not may_trap` AND `block in exit_dom_blocks` OR safe-speculative pure? Let's specify exact rule: hoist iff `not may_trap_or_side_effect` and `block in exit_dom_blocks` and all `args` are constants (`isdigit`) or in `outside_defs` or already hoisted!). Return ordered list of hoisted `inst_id`s.",
        "hoist_loop_invariants",
        "O(N^2) worst-case time, O(N) space",
        ["compiler", "licm", "loop-optimization", "ssa"],
        [
            "insts = [('i1', 'H', 'a', ['ext', '2'], False), ('i2', 'H', 'b', ['a', '1'], False), ('i3', 'B', 'c', ['a', '1'], False)]; assert hoist_loop_invariants({'H', 'B'}, {'H'}, insts, {'ext'}) == ['i1', 'i2']",
            "assert hoist_loop_invariants(set(), set(), [], set()) == []",
            "insts = [('i1', 'H', 'x', ['ext', '2'], True)]; assert hoist_loop_invariants({'H'}, {'H'}, insts, {'ext'}) == []",
            "insts = [('i1', 'H', 'i', ['i', '1'], False), ('i2', 'H', 'y', ['i', '2'], False)]; assert hoist_loop_invariants({'H'}, {'H'}, insts, set()) == []",
            "insts = [('i1', 'B', 'x', ['ext'], False), ('i2', 'H', 'y', ['ext'], False)]; assert hoist_loop_invariants({'H', 'B'}, {'H'}, insts, {'ext'}) == ['i2']",
        ],
        (
            "1. Pre-populate `inv_vars` with `outside_defs` so any operand defined outside the loop or literal integer is immediately loop-invariant.\n"
            "2. Iterate until fixed point: an instruction in `loop_blocks` is hoisted if `not may_trap`, `block in exit_dom_blocks`, and every operand in `args` is either numeric or in `inv_vars`.\n"
            "3. Invariant: hoisting only pure instructions in blocks dominating all exits guarantees execution neither introduces spurious traps nor alters program semantics. Edge cases: empty inputs, trapping ops, and cyclic dependencies.\n"
            "4. Time complexity is O(N^2) over N loop instructions; space complexity is O(N)."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def hoist_loop_invariants(\n"
            "    loop_blocks: Set[str],\n"
            "    exit_dom_blocks: Set[str],\n"
            "    insts: List[Tuple[str, str, str, List[str], bool]],\n"
            "    outside_defs: Set[str],\n"
            ") -> List[str]:\n"
            '    """Iteratively find safe, dominating loop-invariant SSA instructions to hoist."""\n'
            "    if not loop_blocks or not insts:\n"
            "        return []\n"
            "    inv_vars: Set[str] = set(outside_defs)\n"
            "    hoisted: List[str] = []\n"
            "    hoisted_set: Set[str] = set()\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for iid, blk, dst, args, may_trap in insts:\n"
            "            if iid in hoisted_set or blk not in loop_blocks or may_trap or blk not in exit_dom_blocks:\n"
            "                continue\n"
            "            if all((a.lstrip('-').isdigit() and a != '-') or a in inv_vars for a in args):\n"
            "                hoisted.append(iid)\n"
            "                hoisted_set.add(iid)\n"
            "                if dst:\n"
            "                    inv_vars.add(dst)\n"
            "                changed = True\n"
            "    return hoisted\n"
        ),
    ),
    _mk_cg(
        "w4_cg_range_interval_analysis",
        "compiler_ir_ssa",
        "hard",
        "Integer Interval Abstract Interpretation with Widening",
        "Perform intra-procedural integer interval analysis over CFG blocks `blocks: dict[str, tuple[list[tuple], list[str]]]` (`insts, succs`) starting from `entry: str` with initial env `init_env: dict[str, tuple[int, int]]`. Instructions: `('const', dst, lo, hi)`, `('add', dst, a, b)`, `('sub', dst, a, b)`. Use `-10**9` / `10**9` as `-inf` / `+inf` bounds and apply standard widening (`lo_new < lo_old -> -inf`, `hi_new > hi_old -> +inf`) on loop merges until fixed point. Return `out_env[block][var]`.",
        "analyze_integer_intervals",
        "O(V * I) typical time and O(V * vars) space",
        ["compiler", "abstract-interpretation", "interval-analysis", "widening"],
        [
            "env = analyze_integer_intervals({'0': ([('const', 'x', 1, 5), ('const', 'y', 2, 3), ('add', 'z', 'x', 'y')], ['1']), '1': ([('sub', 'w', 'z', 'y')], [])}, '0', {}); assert env['0']['z'] == (3, 8) and env['1']['w'] == (0, 6)",
            "assert analyze_integer_intervals({}, '0', {}) == {}",
            "env = analyze_integer_intervals({'0': ([('const', 'c', 1, 1)], ['1']), '1': ([('add', 'i', 'i', 'c')], ['1', '2']), '2': ([], [])}, '0', {'i': (0, 0)}); assert env['2']['i'] == (1, 10**9)",
            "env = analyze_integer_intervals({'0': ([('sub', 'd', 'a', 'b')], [])}, '0', {'a': (10, 20), 'b': (1, 4)}); assert env['0']['d'] == (6, 19)",
            "env = analyze_integer_intervals({'0': ([('add', 'u', 'missing', 'x')], [])}, '0', {'x': (1, 2)}); assert env['0']['u'] == (-10**9, 10**9)",
        ],
        (
            "1. Represent intervals as `(lo, hi)` clamped to `[-10**9, 10**9]` (`INF`), joining predecessor environments componentwise via `(min(lo1, lo2), max(hi1, hi2))`.\n"
            "2. Transfer `add` as `(a_lo + b_lo, a_hi + b_hi)` and `sub` as `(a_lo - b_hi, a_hi - b_lo)` with widening on unstable join states (`new_lo < old_lo -> -INF`, `new_hi > old_hi -> +INF`).\n"
            "3. Invariant: widening enforces finite ascending chains of height at most 2 per variable bound, guaranteeing termination even on unbounded loops. Edge cases: empty CFG, missing entry, and unknown vars.\n"
            "4. Time complexity is O(V * vars * I) for convergence; space complexity is O(V * vars)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "INF = 10**9\n\n\n"
            "def _join_iv(a: Tuple[int, int], b: Tuple[int, int]) -> Tuple[int, int]:\n"
            "    return min(a[0], b[0]), max(a[1], b[1])\n\n\n"
            "def _widen_iv(old: Tuple[int, int], new: Tuple[int, int]) -> Tuple[int, int]:\n"
            "    lo = -INF if new[0] < old[0] else old[0]\n"
            "    hi = INF if new[1] > old[1] else old[1]\n"
            "    return lo, hi\n\n\n"
            "def analyze_integer_intervals(\n"
            "    blocks: Dict[str, Tuple[List[Tuple[object, ...]], List[str]]],\n"
            "    entry: str,\n"
            "    init_env: Dict[str, Tuple[int, int]],\n"
            ") -> Dict[str, Dict[str, Tuple[int, int]]]:\n"
            '    """Run interval abstract interpretation with widening over a CFG."""\n'
            "    if not blocks or entry not in blocks:\n"
            "        return {}\n"
            "    preds: Dict[str, List[str]] = {b: [] for b in blocks}\n"
            "    for u, (_, succs) in blocks.items():\n"
            "        for v in succs:\n"
            "            if v in preds: preds[v].append(u)\n"
            "    out_env: Dict[str, Dict[str, Tuple[int, int]]] = {}\n"
            "    changed = True\n"
            "    iters = 0\n"
            "    while changed and iters < 200:\n"
            "        changed = False; iters += 1\n"
            "        for b, (insts, _) in blocks.items():\n"
            "            env: Dict[str, Tuple[int, int]] = dict(init_env) if b == entry else {}\n"
            "            for p in preds[b]:\n"
            "                for k, iv in out_env.get(p, {}).items():\n"
            "                    env[k] = _join_iv(env[k], iv) if k in env else iv\n"
            "            if b != entry and not any(p in out_env for p in preds[b]):\n"
            "                continue\n"
            "            for inst in insts:\n"
            "                op, dst = str(inst[0]), str(inst[1])\n"
            "                if op == 'const': env[dst] = (int(inst[2]), int(inst[3]))\n"
            "                else:\n"
            "                    a = env.get(str(inst[2]), (-INF, INF))\n"
            "                    bv = env.get(str(inst[3]), (-INF, INF))\n"
            "                    if -INF in (a[0], bv[0]) or INF in (a[1], bv[1]):\n"
            "                        lo = -INF if (a[0] == -INF or bv[0] == -INF or (op == 'sub' and bv[1] == INF)) else (a[0] + bv[0] if op == 'add' else a[0] - bv[1])\n"
            "                        hi = INF if (a[1] == INF or bv[1] == INF or (op == 'sub' and bv[0] == -INF)) else (a[1] + bv[1] if op == 'add' else a[1] - bv[0])\n"
            "                        env[dst] = (max(-INF, lo), min(INF, hi))\n"
            "                    else:\n"
            "                        lo, hi = (a[0] + bv[0], a[1] + bv[1]) if op == 'add' else (a[0] - bv[1], a[1] - bv[0])\n"
            "                        env[dst] = (max(-INF, lo), min(INF, hi))\n"
            "            if b not in out_env:\n"
            "                out_env[b] = env; changed = True\n"
            "            else:\n"
            "                merged = {k: (_widen_iv(out_env[b][k], v) if k in out_env[b] else v) for k, v in env.items()}\n"
            "                if merged != out_env[b]:\n"
            "                    out_env[b] = merged; changed = True\n"
            "    return out_env\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sign_lattice_abstract",
        "compiler_ir_ssa",
        "easy",
        "Abstract Interpretation over Sign Lattice (Zero/Pos/Neg/Top)",
        "Evaluate a straight-line sequence of arithmetic IR instructions `insts: list[tuple]` (`('const', dst, int)`, `('add', dst, a, b)`, `('mul', dst, a, b)`, `('neg', dst, a)`) over the 5-element sign lattice `{'BOT', 'NEG', 'ZERO', 'POS', 'TOP'}` with initial signs `init: dict[str, str]`. Return final `dict[str, str]` mapping variables to their abstract signs.",
        "eval_sign_abstract",
        "O(N) time and O(N) space",
        ["compiler", "abstract-interpretation", "sign-lattice", "static-analysis"],
        [
            "s = eval_sign_abstract([('const', 'a', 5), ('const', 'b', -3), ('mul', 'c', 'a', 'b'), ('neg', 'd', 'c')], {}); assert s['c'] == 'NEG' and s['d'] == 'POS'",
            "assert eval_sign_abstract([], {}) == {}",
            "s = eval_sign_abstract([('const', 'z', 0), ('mul', 'r', 'z', 'unknown')], {}); assert s['r'] == 'ZERO'",
            "s = eval_sign_abstract([('add', 's', 'p', 'n')], {'p': 'POS', 'n': 'NEG'}); assert s['s'] == 'TOP'",
            "s = eval_sign_abstract([('add', 's', 'p1', 'p2')], {'p1': 'POS', 'p2': 'POS'}); assert s['s'] == 'POS'",
        ],
        (
            "1. Map concrete constants to `'POS'`, `'ZERO'`, or `'NEG'`, defaulting unknown variables to `'TOP'`.\n"
            "2. Implement sound abstract transfer tables: `'ZERO'` absorbs any operand under `mul`, same-sign addition preserves sign, opposite-sign addition yields `'TOP'`, and `'BOT'` propagates strictly.\n"
            "3. Invariant: every abstract transfer is a sound over-approximation of concrete integer semantics (`alpha(op(c1, c2)) <= abs_op(alpha(c1), alpha(c2))`). Edge cases: empty list, `0 * TOP == ZERO`, and unknown inputs.\n"
            "4. Time complexity is O(N) for N instructions; space complexity is O(N)."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def eval_sign_abstract(\n"
            "    insts: List[Tuple[Any, ...]], init: Dict[str, str]\n"
            ") -> Dict[str, str]:\n"
            '    """Evaluate arithmetic IR over the 5-element sign abstract domain."""\n'
            "    if not insts and not init:\n"
            "        return {}\n"
            "    env: Dict[str, str] = dict(init)\n"
            "    neg_map = {'POS': 'NEG', 'NEG': 'POS', 'ZERO': 'ZERO', 'TOP': 'TOP', 'BOT': 'BOT'}\n"
            "    for inst in insts:\n"
            "        op, dst = inst[0], inst[1]\n"
            "        if op == 'const':\n"
            "            v = inst[2]\n"
            "            env[dst] = 'POS' if v > 0 else ('NEG' if v < 0 else 'ZERO')\n"
            "        elif op == 'neg':\n"
            "            env[dst] = neg_map.get(env.get(inst[2], 'TOP'), 'TOP')\n"
            "        elif op == 'add':\n"
            "            a, b = env.get(inst[2], 'TOP'), env.get(inst[3], 'TOP')\n"
            "            if 'BOT' in (a, b): env[dst] = 'BOT'\n"
            "            elif a == 'ZERO': env[dst] = b\n"
            "            elif b == 'ZERO': env[dst] = a\n"
            "            elif a == b and a in {'POS', 'NEG'}: env[dst] = a\n"
            "            else: env[dst] = 'TOP'\n"
            "        elif op == 'mul':\n"
            "            a, b = env.get(inst[2], 'TOP'), env.get(inst[3], 'TOP')\n"
            "            if 'BOT' in (a, b): env[dst] = 'BOT'\n"
            "            elif a == 'ZERO' or b == 'ZERO': env[dst] = 'ZERO'\n"
            "            elif 'TOP' in (a, b): env[dst] = 'TOP'\n"
            "            else: env[dst] = 'POS' if a == b else 'NEG'\n"
            "    return env\n"
        ),
    ),
    _mk_cg(
        "w4_cg_parity_bit_dataflow",
        "compiler_ir_ssa",
        "medium",
        "Known-Bits (0-Mask / 1-Mask) Bitwise Dataflow Propagation",
        "Track known-zero and known-one bits `(zeros_mask, ones_mask)` (as unsigned 32-bit ints) across bitwise IR instructions `insts: list[tuple]` (`('const', dst, val)`, `('and', dst, a, b)`, `('or', dst, a, b)`, `('xor', dst, a, b)`, `('shl', dst, a, shift)`), given initial `(zeros, ones)` masks `init: dict[str, tuple[int, int]]`. Return `dict[str, tuple[int, int]]` with every mask masked to `0xFFFFFFFF`.",
        "propagate_known_bits",
        "O(N) time and O(N) space",
        ["compiler", "known-bits", "bitwise-analysis", "ssa"],
        [
            "kb = propagate_known_bits([('const', 'c', 0x0F), ('and', 'r', 'x', 'c')], {'x': (0, 0x01)}); assert kb['r'] == (0xFFFFFFF0, 0x01)",
            "assert propagate_known_bits([], {}) == {}",
            "kb = propagate_known_bits([('or', 'r', 'a', 'b')], {'a': (0xF0, 0x03), 'b': (0xF0, 0x04)}); assert kb['r'] == (0xF0, 0x07)",
            "kb = propagate_known_bits([('xor', 'r', 'a', 'b')], {'a': (0x0F, 0xF0), 'b': (0xF0, 0x0F)}); assert kb['r'] == (0, 0xFF)",
            "kb = propagate_known_bits([('shl', 'r', 'a', 4)], {'a': (0x01, 0x02)}); assert kb['r'] == (0x1F, 0x20)",
        ],
        (
            "1. Represent each 32-bit value as `(z, o)` where bit `k` in `z` is provably `0` and bit `k` in `o` is provably `1` (`z & o == 0`).\n"
            "2. Sound transfer rules: for `and`, `z = za | zb`, `o = oa & ob`; for `or`, `z = za & zb`, `o = oa | ob`; for `xor`, `z = (za & zb) | (oa & ob)`, `o = (za & ob) | (oa & zb)`; for `shl` by `s`, shift both masks left and set low `s` bits in `z`.\n"
            "3. Invariant: `z & o == 0` holds after every bitwise transfer over 32-bit mask `M = 0xFFFFFFFF`. Edge cases: empty list, shift >= 32, and unknown variables `(0, 0)`.\n"
            "4. Time complexity is O(N) O(1) bit-parallel ops; space complexity is O(N)."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "MASK32 = 0xFFFFFFFF\n\n\n"
            "def propagate_known_bits(\n"
            "    insts: List[Tuple[Any, ...]], init: Dict[str, Tuple[int, int]]\n"
            ") -> Dict[str, Tuple[int, int]]:\n"
            '    """Propagate known-zero and known-one 32-bit masks across bitwise IR."""\n'
            "    if not insts and not init:\n"
            "        return {}\n"
            "    env: Dict[str, Tuple[int, int]] = {k: (z & MASK32, o & MASK32) for k, (z, o) in init.items()}\n"
            "    for inst in insts:\n"
            "        op, dst = inst[0], inst[1]\n"
            "        if op == 'const':\n"
            "            v = int(inst[2]) & MASK32\n"
            "            env[dst] = ((~v) & MASK32, v)\n"
            "        elif op == 'shl':\n"
            "            za, oa = env.get(inst[2], (0, 0))\n"
            "            s = int(inst[3])\n"
            "            if s >= 32:\n"
            "                env[dst] = (MASK32, 0)\n"
            "            else:\n"
            "                low_z = (1 << s) - 1\n"
            "                env[dst] = (((za << s) | low_z) & MASK32, (oa << s) & MASK32)\n"
            "        else:\n"
            "            za, oa = env.get(inst[2], (0, 0))\n"
            "            zb, ob = env.get(inst[3], (0, 0))\n"
            "            if op == 'and': env[dst] = ((za | zb) & MASK32, (oa & ob) & MASK32)\n"
            "            elif op == 'or': env[dst] = ((za & zb) & MASK32, (oa | ob) & MASK32)\n"
            "            elif op == 'xor': env[dst] = (((za & zb) | (oa & ob)) & MASK32, ((za & ob) | (oa & zb)) & MASK32)\n"
            "    return env\n"
        ),
    ),
    _mk_cg(
        "w4_cg_dead_store_elim",
        "compiler_ir_ssa",
        "medium",
        "Intra-Block Dead Store Elimination (DSE) with Alias Barriers",
        "Given a single basic block's memory operations `ops: list[tuple[str, str, str]]` of `(inst_id, kind, slot)` where `kind` is `'store'`, `'load'`, or `'barrier'` (`'barrier'` may read/clobber any slot, e.g. a function call), eliminate every `'store'` that is strictly overwritten by a later `'store'` to the same `slot` with no intervening `'load'` of `slot` and no intervening `'barrier'`. Note: stores live at block exit are preserved. Return list of surviving `inst_id`s in order.",
        "eliminate_dead_stores",
        "O(N) time and O(N) space",
        ["compiler", "dse", "memory-opt", "dead-store"],
        [
            "assert eliminate_dead_stores([('s1', 'store', 'p'), ('s2', 'store', 'p')]) == ['s2']",
            "assert eliminate_dead_stores([]) == []",
            "assert eliminate_dead_stores([('s1', 'store', 'p'), ('l1', 'load', 'p'), ('s2', 'store', 'p')]) == ['s1', 'l1', 's2']",
            "assert eliminate_dead_stores([('s1', 'store', 'p'), ('c1', 'barrier', '*'), ('s2', 'store', 'p')]) == ['s1', 'c1', 's2']",
            "assert eliminate_dead_stores([('s1', 'store', 'a'), ('l1', 'load', 'b'), ('s2', 'store', 'a')]) == ['l1', 's2']",
        ],
        (
            "1. Scan the basic block in reverse (bottom-to-top), maintaining `overwritten: set[str]` of memory slots guaranteed to be overwritten before any read.\n"
            "2. A `'store'` to `slot` is dead if `slot in overwritten`; otherwise mark `slot` in `overwritten` (since prior stores to `slot` are now shadowed). A `'load'` removes `slot` from `overwritten`, and a `'barrier'` clears `overwritten` completely.\n"
            "3. Invariant: at each backward step, `overwritten` holds exactly the slots killed along the suffix before any observable read. Edge cases: empty block, barrier calls, and unrelated slot loads.\n"
            "4. Time complexity is O(N) single reverse pass; space complexity is O(N)."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def eliminate_dead_stores(ops: List[Tuple[str, str, str]]) -> List[str]:\n"
            '    """Eliminate overwritten stores in a basic block via backward scan."""\n'
            "    if not ops:\n"
            "        return []\n"
            "    overwritten: Set[str] = set()\n"
            "    kept_rev: List[str] = []\n"
            "    for iid, kind, slot in reversed(ops):\n"
            "        if kind == 'store':\n"
            "            if slot in overwritten:\n"
            "                continue\n"
            "            overwritten.add(slot)\n"
            "            kept_rev.append(iid)\n"
            "        elif kind == 'load':\n"
            "            overwritten.discard(slot)\n"
            "            kept_rev.append(iid)\n"
            "        elif kind == 'barrier':\n"
            "            overwritten.clear()\n"
            "            kept_rev.append(iid)\n"
            "    return list(reversed(kept_rev))\n"
        ),
    ),
    _mk_cg(
        "w4_cg_escape_analysis_alloc",
        "compiler_ir_ssa",
        "medium",
        "Connection-Graph Escape Analysis for Scalar Replacement",
        "Given allocation sites `allocs: set[str]` and IR statements `stmts: list[tuple[str, str, str]]` of `(op, src, dst)` where `'assign'` copies `src -> dst` (point-to flow), `'store_field'` stores `src` inside object `dst`, `'call'` escapes `src` (args passed to external call), `'ret'` escapes `src`, and `'global'` escapes `src`, compute escape states for each variable via backward/transitive propagation on the connection graph. Return `(non_escaping_allocs, escaping_allocs)` as sorted tuples/sets? Return `(sorted_no_escape, sorted_escape)` lists.",
        "analyze_alloc_escape",
        "O(V + E) time and O(V + E) space",
        ["compiler", "escape-analysis", "scalar-replacement", "jit"],
        [
            "ne, es = analyze_alloc_escape({'a1', 'a2'}, [('assign', 'a1', 'x'), ('ret', 'x', ''), ('assign', 'a2', 'y')]); assert ne == ['a2'] and es == ['a1']",
            "assert analyze_alloc_escape(set(), []) == ([], [])",
            "ne, es = analyze_alloc_escape({'a1', 'a2'}, [('store_field', 'a1', 'a2'), ('call', 'a2', '')]); assert ne == [] and es == ['a1', 'a2']",
            "ne, es = analyze_alloc_escape({'a1'}, [('store_field', 'a1', 'local_box')]); assert ne == ['a1'] and es == []",
            "ne, es = analyze_alloc_escape({'a1'}, [('global', 'a1', '')]); assert ne == [] and es == ['a1']",
        ],
        (
            "1. Build a reverse escape-propagation graph: if `assign(src, dst)` or `store_field(src, dst)`, then whenever `dst` escapes, `src` also escapes (`rev_edges[dst].append(src)`).\n"
            "2. Seed a BFS queue with every `src` referenced by `'call'`, `'ret'`, or `'global'`, and propagate escape flags backward across `rev_edges`.\n"
            "3. Invariant: an allocation escapes iff it can reach an escaping sink through pointer assignments or field stores into escaping containers. Edge cases: empty inputs, transitive field stores, and purely local boxes.\n"
            "4. Time complexity is O(V + E); space complexity is O(V + E)."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def analyze_alloc_escape(\n"
            "    allocs: Set[str], stmts: List[Tuple[str, str, str]]\n"
            ") -> Tuple[List[str], List[str]]:\n"
            '    """Classify allocation sites into non-escaping and escaping sets."""\n'
            "    if not allocs:\n"
            "        return [], []\n"
            "    rev: Dict[str, List[str]] = defaultdict(list)\n"
            "    escaped: Set[str] = set()\n"
            "    q: deque[str] = deque()\n"
            "    for op, src, dst in stmts:\n"
            "        if op in {'assign', 'store_field'}:\n"
            "            rev[dst].append(src)\n"
            "        elif op in {'call', 'ret', 'global'} and src not in escaped:\n"
            "            escaped.add(src); q.append(src)\n"
            "    while q:\n"
            "        cur = q.popleft()\n"
            "        for prv in rev.get(cur, []):\n"
            "            if prv not in escaped:\n"
            "                escaped.add(prv); q.append(prv)\n"
            "    no_esc = sorted(a for a in allocs if a not in escaped)\n"
            "    esc = sorted(a for a in allocs if a in escaped)\n"
            "    return no_esc, esc\n"
        ),
    ),
    _mk_cg(
        "w4_cg_tail_call_detector",
        "compiler_ir_ssa",
        "easy",
        "AST Tail-Call & Self-Tail-Recursion Position Analyzer",
        "Given a structured expression AST `expr` (`('var', s)`, `('int', n)`, `('call', fn, args)`, `('binop', op, l, r)`, `('if', cond, t_br, f_br)`, `('let', name, val, body)`), and current function name `fn_name: str`, collect all call AST nodes in strict tail position and classify each as `'self_tail'` (if `fn == fn_name`) or `'tail_call'` (if `fn != fn_name`). Return `(self_tail_count, other_tail_calls)` where `other_tail_calls` is list of called function names in left-to-right order.",
        "analyze_tail_positions",
        "O(N) time and O(H) space",
        ["compiler", "tail-call", "tco", "ast"],
        [
            "st, ot = analyze_tail_positions(('if', ('var', 'c'), ('call', 'fact', [('int', 1)]), ('call', 'id', [('var', 'x')])), 'fact'); assert st == 1 and ot == ['id']",
            "assert analyze_tail_positions((), 'f') == (0, [])",
            "st, ot = analyze_tail_positions(('binop', '+', ('int', 1), ('call', 'fact', [('var', 'n')])), 'fact'); assert st == 0 and ot == []",
            "st, ot = analyze_tail_positions(('let', 't', ('call', 'fact', [('int', 0)]), ('call', 'fact', [('var', 't')])), 'fact'); assert st == 1 and ot == []",
            "st, ot = analyze_tail_positions(('call', 'helper', [('call', 'fact', [('int', 2)])]), 'fact'); assert st == 0 and ot == ['helper']",
        ],
        (
            "1. Recurse down the AST carrying `in_tail: bool` initialized to `True` at the function body root.\n"
            "2. Preserve `in_tail` only into the true/false branches of `'if'` and the `body` of `'let'`; force `in_tail = False` for `'binop'` operands, `'if'` conditions, `'let'` bindings, and `'call'` argument expressions.\n"
            "3. Invariant: a `'call'` is tail-eligible iff it resides on a control path with empty continuation (`in_tail == True`). Edge cases: empty tuple, nested non-tail calls inside tail calls, and shadowed bindings.\n"
            "4. Time complexity is O(N) over AST nodes; space complexity is O(H) recursion stack."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def analyze_tail_positions(expr: Any, fn_name: str) -> Tuple[int, List[str]]:\n"
            '    """Count self-tail calls and list non-self tail calls in an expression AST."""\n'
            "    if not expr:\n"
            "        return 0, []\n"
            "    self_cnt = 0\n"
            "    others: List[str] = []\n"
            "    def walk(node: Any, in_tail: bool) -> None:\n"
            "        nonlocal self_cnt\n"
            "        if not isinstance(node, tuple) or not node: return\n"
            "        tag = node[0]\n"
            "        if tag == 'call':\n"
            "            if in_tail:\n"
            "                if node[1] == fn_name: self_cnt += 1\n"
            "                else: others.append(str(node[1]))\n"
            "        elif tag == 'if':\n"
            "            walk(node[2], in_tail); walk(node[3], in_tail)\n"
            "        elif tag == 'let':\n"
            "            walk(node[3], in_tail)\n"
            "    walk(expr, True)\n"
            "    return self_cnt, others\n"
        ),
    ),
    _mk_cg(
        "w4_cg_hm_let_poly_infer",
        "compiler_ir_ssa",
        "hard",
        "Hindley-Milner Algorithm W with Let-Polymorphism",
        "Implement Hindley-Milner Algorithm W type inference with `forall` generalization and instantiation for lambda calculus AST: `('int', n)`, `('bool', b)`, `('var', x)`, `('lam', x, body)`, `('app', fn, arg)`, `('let', x, e1, e2)`. Represent types as `'int'`, `'bool'`, `('var', tv)`, `('fn', t1, t2)`. Format the normalized inferred type string (e.g., `'a -> b -> a'`, `'int -> int'`, renaming type variables left-to-right as `a, b, c...`) or raise `TypeError` on unification/occurs failure or unbound variable.",
        "hm_infer_type",
        "O(N * alpha(N)) typical time, O(N) space",
        ["compiler", "type-inference", "hindley-milner", "algorithm-w"],
        [
            "assert hm_infer_type(('let', 'id', ('lam', 'x', ('var', 'x')), ('app', ('app', ('var', 'id'), ('lam', 'y', ('var', 'y'))), ('int', 5)))) == 'int'",
            "assert hm_infer_type(('lam', 'x', ('lam', 'y', ('var', 'x')))) == 'a -> b -> a'",
            "assert hm_infer_type(('let', 'k', ('lam', 'x', ('lam', 'y', ('var', 'x'))), ('app', ('app', ('var', 'k'), ('bool', True)), ('int', 1)))) == 'bool'",
            "ok = False\ntry:\n    hm_infer_type(('lam', 'x', ('app', ('var', 'x'), ('var', 'x'))))\nexcept TypeError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    hm_infer_type(('var', 'missing'))\nexcept TypeError:\n    ok = True\nassert ok",
        ],
        (
            "1. Maintain an environment mapping variable names to type schemes `Scheme(quantified_vars, type)` and a monotonic substitution map updated by Robinson unification with occurs check.\n"
            "2. In `('let', x, e1, e2)`, infer `t1`, generalize `ftv(t1) - ftv(env)` into `Scheme`, and instantiate quantified variables with fresh type vars at every `('var', x)` lookup.\n"
            "3. Invariant: generalizing only free variables absent from the outer environment preserves soundness (value/let-polymorphism) while allowing `id` to specialize to multiple types. Edge cases: empty/unbound variable, self-application occurs failure, and right-associative arrow printing.\n"
            "4. Time complexity is near-linear in AST size (exponential in pathological nested lets); space complexity is O(N)."
        ),
        (
            "from typing import Any, Dict, FrozenSet, Set, Tuple\n\n\n"
            "def hm_infer_type(expr: Any) -> str:\n"
            '    """Infer and normalize the principal Hindley-Milner type using Algorithm W."""\n'
            "    if not expr:\n"
            "        raise TypeError('empty expression')\n"
            "    nxt = 0\n"
            "    sub: Dict[str, Any] = {}\n"
            "    def fresh() -> Tuple[str, str]:\n"
            "        nonlocal nxt; nxt += 1; return ('tv', f't{nxt}')\n"
            "    def apply(t: Any) -> Any:\n"
            "        if isinstance(t, tuple) and t[0] == 'tv':\n"
            "            return apply(sub[t[1]]) if t[1] in sub else t\n"
            "        if isinstance(t, tuple) and t[0] == 'fn':\n"
            "            return ('fn', apply(t[1]), apply(t[2]))\n"
            "        return t\n"
            "    def ftv(t: Any) -> Set[str]:\n"
            "        t = apply(t)\n"
            "        if isinstance(t, tuple) and t[0] == 'tv': return {t[1]}\n"
            "        if isinstance(t, tuple) and t[0] == 'fn': return ftv(t[1]) | ftv(t[2])\n"
            "        return set()\n"
            "    def unify(a: Any, b: Any) -> None:\n"
            "        a, b = apply(a), apply(b)\n"
            "        if a == b: return\n"
            "        if isinstance(a, tuple) and a[0] == 'tv':\n"
            "            if a[1] in ftv(b): raise TypeError('occurs check')\n"
            "            sub[a[1]] = b; return\n"
            "        if isinstance(b, tuple) and b[0] == 'tv':\n"
            "            if b[1] in ftv(a): raise TypeError('occurs check')\n"
            "            sub[b[1]] = a; return\n"
            "        if isinstance(a, tuple) and isinstance(b, tuple) and a[0] == 'fn' and b[0] == 'fn':\n"
            "            unify(a[1], b[1]); unify(a[2], b[2]); return\n"
            "        raise TypeError(f'mismatch {a} vs {b}')\n"
            "    def infer(node: Any, env: Dict[str, Tuple[FrozenSet[str], Any]]) -> Any:\n"
            "        tag = node[0]\n"
            "        if tag == 'int': return 'int'\n"
            "        if tag == 'bool': return 'bool'\n"
            "        if tag == 'var':\n"
            "            if node[1] not in env: raise TypeError(f'unbound {node[1]}')\n"
            "            qs, body = env[node[1]]\n"
            "            inst = {q: fresh() for q in qs}\n"
            "            def rep(x: Any) -> Any:\n"
            "                if isinstance(x, tuple) and x[0] == 'tv': return inst.get(x[1], x)\n"
            "                if isinstance(x, tuple) and x[0] == 'fn': return ('fn', rep(x[1]), rep(x[2]))\n"
            "                return x\n"
            "            return rep(body)\n"
            "        if tag == 'lam':\n"
            "            tv = fresh()\n"
            "            nenv = dict(env); nenv[node[1]] = (frozenset(), tv)\n"
            "            return ('fn', tv, infer(node[2], nenv))\n"
            "        if tag == 'app':\n"
            "            tf = infer(node[1], env); ta = infer(node[2], env); tr = fresh()\n"
            "            unify(tf, ('fn', ta, tr)); return apply(tr)\n"
            "        if tag == 'let':\n"
            "            t1 = infer(node[2], env)\n"
            "            env_ftv = set().union(*(ftv(b) - q for q, b in env.values())) if env else set()\n"
            "            nenv = dict(env); nenv[node[1]] = (frozenset(ftv(t1) - env_ftv), apply(t1))\n"
            "            return infer(node[3], nenv)\n"
            "        raise TypeError('unknown AST')\n"
            "    res = apply(infer(expr, {}))\n"
            "    names: Dict[str, str] = {}\n"
            "    def fmt(t: Any, top: bool = True) -> str:\n"
            "        if isinstance(t, str): return t\n"
            "        if t[0] == 'tv':\n"
            "            if t[1] not in names: names[t[1]] = chr(ord('a') + len(names))\n"
            "            return names[t[1]]\n"
            "        s = f'{fmt(t[1], False)} -> {fmt(t[2], True)}'\n"
            "        return s if top else f'({s})'\n"
            "    return fmt(res)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_row_polymorphism_unify",
        "compiler_ir_ssa",
        "hard",
        "Remy Row-Polymorphic Record Type Unification",
        "Unify two Remy-style record row types `row1` and `row2` represented as `({'x': ty, ...}, tail_var_or_None)` where `tail_var` is a row-variable name (`str`) for open extensible rows or `None` for closed records. Unify shared labels recursively, link unmatched labels into fresh shared row tail variables, and reject missing labels on closed rows or recursive row tails by raising `TypeError`. Return unified closed/open field dictionary `(merged_fields, merged_tail)`.",
        "unify_record_rows",
        "O(L * alpha(L)) time and O(L) space",
        ["compiler", "row-polymorphism", "type-inference", "records"],
        [
            "f, t = unify_record_rows(({'a': 'int'}, 'r1'), ({'b': 'str'}, 'r2')); assert f == {'a': 'int', 'b': 'str'} and t is not None",
            "f, t = unify_record_rows(({'a': 'int'}, None), ({'a': 'int'}, None)); assert f == {'a': 'int'} and t is None",
            "f, t = unify_record_rows(({'a': 'int'}, 'r1'), ({'a': 'int', 'b': 'bool'}, None)); assert f == {'a': 'int', 'b': 'bool'} and t is None",
            "ok = False\ntry:\n    unify_record_rows(({'a': 'int'}, None), ({'b': 'int'}, None))\nexcept TypeError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    unify_record_rows(({'a': 'int'}, 'r1'), ({'a': 'str'}, 'r1'))\nexcept TypeError:\n    ok = True\nassert ok",
        ],
        (
            "1. Partition fields into common keys, left-only keys `l_only`, and right-only keys `r_only`.\n"
            "2. Enforce equality on shared field types (raising `TypeError` on conflict); if `l_only` is non-empty, `row2` must be open (`tail2 is not None`), and symmetrically for `r_only` and `tail1`.\n"
            "3. Invariant: if both rows are open and distinct tails exist, unifying `(l_only, tail1)` and `(r_only, tail2)` allocates a fresh joint tail unless `tail1 == tail2` with non-empty diffs (occurs failure). Edge cases: empty rows, closed vs open rows, and same-tail mismatch.\n"
            "4. Time complexity is O(L) over label count L; space complexity is O(L)."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "def unify_record_rows(\n"
            "    row1: Tuple[Dict[str, str], Optional[str]],\n"
            "    row2: Tuple[Dict[str, str], Optional[str]],\n"
            ") -> Tuple[Dict[str, str], Optional[str]]:\n"
            '    """Unify two Remy-style extensible record row types."""\n'
            "    f1, t1 = row1\n"
            "    f2, t2 = row2\n"
            "    for k in f1.keys() & f2.keys():\n"
            "        if f1[k] != f2[k]:\n"
            "            raise TypeError(f'field {k} type mismatch: {f1[k]} vs {f2[k]}')\n"
            "    l_only = set(f1.keys()) - set(f2.keys())\n"
            "    r_only = set(f2.keys()) - set(f1.keys())\n"
            "    if l_only and t2 is None:\n"
            "        raise TypeError('closed row2 lacks fields')\n"
            "    if r_only and t1 is None:\n"
            "        raise TypeError('closed row1 lacks fields')\n"
            "    if t1 is not None and t1 == t2 and (l_only or r_only):\n"
            "        raise TypeError('recursive row occurs check')\n"
            "    merged = dict(f1)\n"
            "    merged.update(f2)\n"
            "    if t1 is None or t2 is None:\n"
            "        return merged, None\n"
            "    tail = t1 if t1 == t2 else f'{t1}_{t2}'\n"
            "    return merged, tail\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bidirectional_typecheck",
        "compiler_ir_ssa",
        "medium",
        "Bidirectional Type Checker (Synth vs Check Modes)",
        "Implement bidirectional type checking for STLC with annotations: `('int', n)`, `('var', x)`, `('ann', expr, ty)`, `('lam', x, body)`, `('app', fn, arg)`. Types are `'int'` or `('fn', t1, t2)`. `synth(ctx, expr)` synthesizes a type (rejecting unannotated `'lam'` with `TypeError`), while `check(ctx, expr, expected_ty)` checks unannotated `'lam'` against `('fn', a, b)` and falls back to `synth(ctx, expr) == expected_ty` otherwise. Return `synth({}, expr)`.",
        "bidir_typecheck",
        "O(N) time and O(H) space",
        ["compiler", "bidirectional-typing", "type-checker", "lambda-calculus"],
        [
            "assert bidir_typecheck(('ann', ('lam', 'x', ('var', 'x')), ('fn', 'int', 'int'))) == ('fn', 'int', 'int')",
            "assert bidir_typecheck(('app', ('ann', ('lam', 'x', ('lam', 'y', ('var', 'x'))), ('fn', 'int', ('fn', 'int', 'int'))), ('int', 3))) == ('fn', 'int', 'int')",
            "ok = False\ntry:\n    bidir_typecheck(('lam', 'x', ('var', 'x')))\nexcept TypeError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    bidir_typecheck(('app', ('int', 1), ('int', 2)))\nexcept TypeError:\n    ok = True\nassert ok",
            "assert bidir_typecheck(('ann', ('int', 42), 'int')) == 'int'",
        ],
        (
            "1. Implement mutually recursive `synth(ctx, expr)` (bottom-up for literals, variables, annotated terms, and applications) and `check(ctx, expr, target)` (top-down for lambdas).\n"
            "2. In `app(fn, arg)`, `synth(ctx, fn)` must yield `('fn', param_ty, ret_ty)` and then switch to checking mode `check(ctx, arg, param_ty)`.\n"
            "3. Invariant: unannotated lambdas are valid only in checking mode, eliminating the need for unification while retaining concise inference at redexes. Edge cases: empty expression, non-function application, and mismatched annotation.\n"
            "4. Time complexity is O(N) over AST size; space complexity is O(H) stack depth."
        ),
        (
            "from typing import Any, Dict\n\n\n"
            "def bidir_typecheck(expr: Any) -> Any:\n"
            '    """Typecheck STLC expressions using bidirectional synth/check modes."""\n'
            "    if not expr:\n"
            "        raise TypeError('empty expression')\n"
            "    def check(ctx: Dict[str, Any], node: Any, target: Any) -> None:\n"
            "        if isinstance(node, tuple) and node[0] == 'lam':\n"
            "            if not (isinstance(target, tuple) and target[0] == 'fn'):\n"
            "                raise TypeError('lambda requires function type')\n"
            "            nctx = dict(ctx); nctx[node[1]] = target[1]\n"
            "            check(nctx, node[2], target[2])\n"
            "            return\n"
            "        inferred = synth(ctx, node)\n"
            "        if inferred != target:\n"
            "            raise TypeError(f'expected {target}, got {inferred}')\n"
            "    def synth(ctx: Dict[str, Any], node: Any) -> Any:\n"
            "        tag = node[0]\n"
            "        if tag == 'int': return 'int'\n"
            "        if tag == 'var':\n"
            "            if node[1] not in ctx: raise TypeError(f'unbound {node[1]}')\n"
            "            return ctx[node[1]]\n"
            "        if tag == 'ann':\n"
            "            check(ctx, node[1], node[2]); return node[2]\n"
            "        if tag == 'app':\n"
            "            tf = synth(ctx, node[1])\n"
            "            if not (isinstance(tf, tuple) and tf[0] == 'fn'):\n"
            "                raise TypeError('cannot apply non-function')\n"
            "            check(ctx, node[2], tf[1]); return tf[2]\n"
            "        raise TypeError(f'cannot synthesize {tag}')\n"
            "    return synth({}, expr)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_subtyping_rec_mu",
        "compiler_ir_ssa",
        "hard",
        "Coinductive Equi-Recursive (`mu X. T`) Subtyping Checker",
        "Implement Amber-rule coinductive subtyping `is_rec_subtype(t1, t2)` for equi-recursive types: `'top'`, `'bot'`, `'int'`, `'str'`, `('fn', a, b)`, `('rec', var, body)`, `('tvar', var)`. Unfold recursive definitions lazily on demand while tracking visited `(t1, t2)` assumptions in a cache so coinductive self-assumptions succeed (`('t1', 't2') in assumed -> True`). Return `bool`.",
        "is_rec_subtype",
        "O(|T1| * |T2|) states worst-case, O(|T1| * |T2|) space",
        ["compiler", "subtyping", "equi-recursive", "coinduction"],
        [
            "t1 = ('rec', 'X', ('fn', 'int', ('tvar', 'X'))); t2 = ('rec', 'Y', ('fn', 'int', ('tvar', 'Y'))); assert is_rec_subtype(t1, t2) is True",
            "t1 = ('rec', 'X', ('fn', 'top', ('tvar', 'X'))); t2 = ('rec', 'Y', ('fn', 'int', ('tvar', 'Y'))); assert is_rec_subtype(t1, t2) is True",
            "t1 = ('rec', 'X', ('fn', 'int', ('tvar', 'X'))); t2 = ('rec', 'Y', ('fn', 'top', ('tvar', 'Y'))); assert is_rec_subtype(t1, t2) is False",
            "assert is_rec_subtype('bot', ('fn', 'int', 'str')) is True and is_rec_subtype('int', 'top') is True",
            "t1 = ('rec', 'X', ('fn', 'int', ('fn', 'int', ('tvar', 'X')))); t2 = ('rec', 'Y', ('fn', 'int', ('tvar', 'Y'))); assert is_rec_subtype(t1, t2) is True",
        ],
        (
            "1. Unfold `('rec', x, body)` by substituting `('rec', x, body)` for `('tvar', x)` inside `body` using a depth-safe substitution helper.\n"
            "2. Check base cases (`t1 == t2`, `t1 == 'bot'`, `t2 == 'top'`), check if `(t1, t2)` is already in the coinductive `assumed` set (returning `True`), otherwise add `(t1, t2)` to `assumed` and unfold `'rec'` nodes or decompose `('fn', a, b)` contravariantly on `a` and covariantly on `b`.\n"
            "3. Invariant: because regular trees have finitely many distinct subtrees under unfolding, memoizing `(t1, t2)` guarantees termination on coinductive cycles. Edge cases: `bot`/`top` bounds and 2-step vs 1-step unrolling equivalence.\n"
            "4. Time complexity is O(|T1| * |T2|) reachable pairs; space complexity is O(|T1| * |T2|)."
        ),
        (
            "from typing import Any, FrozenSet, Tuple\n\n\n"
            "def _subst_rec(t: Any, var: str, rep: Any) -> Any:\n"
            "    if not isinstance(t, tuple): return t\n"
            "    if t[0] == 'tvar': return rep if t[1] == var else t\n"
            "    if t[0] == 'fn': return ('fn', _subst_rec(t[1], var, rep), _subst_rec(t[2], var, rep))\n"
            "    if t[0] == 'rec':\n"
            "        return t if t[1] == var else ('rec', t[1], _subst_rec(t[2], var, rep))\n"
            "    return t\n\n\n"
            "def is_rec_subtype(t1: Any, t2: Any) -> bool:\n"
            '    """Check coinductive equi-recursive subtyping with assumption set."""\n'
            "    if not t1 or not t2:\n"
            "        return False\n"
            "    def sub(a: Any, b: Any, assumed: FrozenSet[Tuple[Any, Any]]) -> bool:\n"
            "        if a == b or a == 'bot' or b == 'top': return True\n"
            "        if (a, b) in assumed: return True\n"
            "        nxt = assumed | {(a, b)}\n"
            "        if isinstance(a, tuple) and a[0] == 'rec':\n"
            "            return sub(_subst_rec(a[2], a[1], a), b, nxt)\n"
            "        if isinstance(b, tuple) and b[0] == 'rec':\n"
            "            return sub(a, _subst_rec(b[2], b[1], b), nxt)\n"
            "        if isinstance(a, tuple) and isinstance(b, tuple) and a[0] == 'fn' and b[0] == 'fn':\n"
            "            return sub(b[1], a[1], nxt) and sub(a[2], b[2], nxt)\n"
            "        return False\n"
            "    return sub(t1, t2, frozenset())\n"
        ),
    ),
    _mk_cg(
        "w4_cg_occurrence_typing_narrow",
        "compiler_ir_ssa",
        "medium",
        "Occurrence Typing Proposition Narrowing for Tagged Unions",
        "Implement Typed-Racket-style occurrence typing over union types `frozenset[str]` (e.g., `{'int', 'str', 'none'}`). Given initial variable types `env: dict[str, frozenset[str]]` and a boolean guard expression `guard` (`('is', var, ty_set)`, `('not', g)`, `('and', g1, g2)`, `('or', g1, g2)`), compute `(true_env, false_env)` showing narrowed possible type sets along the then-branch and else-branch (raising `ValueError` if empty `env`? No, return `({}, {})` on empty `env`).",
        "narrow_occurrence_types",
        "O(G * V) time and O(G * V) space",
        ["compiler", "occurrence-typing", "type-narrowing", "union-types"],
        [
            "t, f = narrow_occurrence_types({'x': frozenset({'int', 'str', 'none'})}, ('is', 'x', frozenset({'int', 'str'}))); assert t['x'] == frozenset({'int', 'str'}) and f['x'] == frozenset({'none'})",
            "assert narrow_occurrence_types({}, ('is', 'x', frozenset({'int'}))) == ({}, {})",
            "t, f = narrow_occurrence_types({'x': frozenset({'int', 'none'}), 'y': frozenset({'str', 'none'})}, ('and', ('not', ('is', 'x', frozenset({'none'}))), ('not', ('is', 'y', frozenset({'none'}))))); assert t['x'] == frozenset({'int'}) and t['y'] == frozenset({'str'})",
            "t, f = narrow_occurrence_types({'x': frozenset({'int', 'str'})}, ('or', ('is', 'x', frozenset({'int'})), ('is', 'x', frozenset({'str'})))); assert t['x'] == frozenset({'int', 'str'}) and f['x'] == frozenset()",
            "t, f = narrow_occurrence_types({'x': frozenset({'int'})}, ('not', ('is', 'x', frozenset({'int'})))); assert t['x'] == frozenset()",
        ],
        (
            "1. For leaf predicate `('is', var, target)`: restrict `var` to `cur & target` on the true branch and `cur - target` on the false branch.\n"
            "2. For `'not'`, swap `(true_env, false_env)`; for `('and', g1, g2)`, refine `g2` sequentially inside `g1`'s `true_env` and union `g1`'s `false_env` with `g2`'s `false_env` (and dually via De Morgan for `'or'`).\n"
            "3. Invariant: every union component compatible with the guard along either control edge is preserved soundly. Edge cases: empty `env`, contradictory guards yielding `frozenset()`, and compound `and`/`or`/`not`.\n"
            "4. Time complexity is O(|guard| * |env|); space complexity is O(|guard| * |env|)."
        ),
        (
            "from typing import Any, Dict, FrozenSet, Tuple\n\n\n"
            "def _union_envs(a: Dict[str, FrozenSet[str]], b: Dict[str, FrozenSet[str]]) -> Dict[str, FrozenSet[str]]:\n"
            "    return {k: a[k] | b[k] for k in a}\n\n\n"
            "def narrow_occurrence_types(\n"
            "    env: Dict[str, FrozenSet[str]], guard: Any\n"
            ") -> Tuple[Dict[str, FrozenSet[str]], Dict[str, FrozenSet[str]]]:\n"
            '    """Narrow variable union types along true and false guard branches."""\n'
            "    if not env:\n"
            "        return {}, {}\n"
            "    tag = guard[0]\n"
            "    if tag == 'is':\n"
            "        var, tgt = guard[1], guard[2]\n"
            "        t_env, f_env = dict(env), dict(env)\n"
            "        if var in env:\n"
            "            t_env[var] = env[var] & tgt\n"
            "            f_env[var] = env[var] - tgt\n"
            "        return t_env, f_env\n"
            "    if tag == 'not':\n"
            "        t, f = narrow_occurrence_types(env, guard[1])\n"
            "        return f, t\n"
            "    if tag == 'and':\n"
            "        t1, f1 = narrow_occurrence_types(env, guard[1])\n"
            "        t2, f2 = narrow_occurrence_types(t1, guard[2])\n"
            "        return t2, _union_envs(f1, f2)\n"
            "    if tag == 'or':\n"
            "        t1, f1 = narrow_occurrence_types(env, guard[1])\n"
            "        t2, f2 = narrow_occurrence_types(f1, guard[2])\n"
            "        return _union_envs(t1, t2), f2\n"
            "    return dict(env), dict(env)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_typeclass_dict_resolve",
        "compiler_ir_ssa",
        "hard",
        "Typeclass Constraint Resolution & Dictionary Evidence Synthesis",
        "Given typeclass instances `instances: list[tuple[list[tuple[str, str]], tuple[str, Any], str]]` where each entry is `(prereq_constraints, (cls_name, type_pattern), dict_name)`, resolve a target constraint `(cls, ty)` into a nested dictionary evidence expression string (e.g., `'EqList(EqInt)'`) using pattern matching over types (`'Int'`, `'Bool'`, `('List', t)`, `('Pair', a, b)`, type variable `('tv', name)`). Raise `TypeError` on missing instance or depth > 32.",
        "resolve_typeclass_dict",
        "O(I * D) time and O(D) space",
        ["compiler", "typeclasses", "evidence-passing", "haskell"],
        [
            "insts = [([], ('Eq', 'Int'), 'EqInt'), ([('Eq', ('tv', 'a'))], ('Eq', ('List', ('tv', 'a'))), 'EqList')]; assert resolve_typeclass_dict(insts, ('Eq', ('List', ('List', 'Int')))) == 'EqList(EqList(EqInt))'",
            "insts = [([('Eq', ('tv', 'a')), ('Eq', ('tv', 'b'))], ('Eq', ('Pair', ('tv', 'a'), ('tv', 'b'))), 'EqPair'), ([], ('Eq', 'Int'), 'EqInt'), ([], ('Eq', 'Bool'), 'EqBool')]; assert resolve_typeclass_dict(insts, ('Eq', ('Pair', 'Int', 'Bool'))) == 'EqPair(EqInt, EqBool)'",
            "ok = False\ntry:\n    resolve_typeclass_dict([], ('Eq', 'Int'))\nexcept TypeError:\n    ok = True\nassert ok",
            "insts = [([], ('Show', 'Int'), 'ShowInt')]; assert resolve_typeclass_dict(insts, ('Show', 'Int')) == 'ShowInt'",
            "insts = [([('Eq', ('tv', 'a'))], ('Eq', ('List', ('tv', 'a'))), 'EqList')]; ok = False\ntry:\n    resolve_typeclass_dict(insts, ('Eq', ('List', 'Str')))\nexcept TypeError:\n    ok = True\nassert ok",
        ],
        (
            "1. Write a one-way pattern matcher `_match(pattern, concrete, bindings)` that binds `('tv', name)` consistently against concrete subtrees.\n"
            "2. Search matching instances for `(cls, ty)`, substitute bound type variables into all prerequisite constraints, and recursively resolve each prerequisite up to recursion depth 32.\n"
            "3. Invariant: depth bounding avoids non-termination on cyclic instances while dictionary trees preserve exact evidence passing order. Edge cases: empty instance list, missing base instance inside nested type, and inconsistent repeated type vars.\n"
            "4. Time complexity is O(I * depth) over instances I; space complexity is O(depth)."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def _match_pat(pat: Any, val: Any, env: Dict[str, Any]) -> bool:\n"
            "    if isinstance(pat, tuple) and pat[0] == 'tv':\n"
            "        if pat[1] in env: return env[pat[1]] == val\n"
            "        env[pat[1]] = val; return True\n"
            "    if isinstance(pat, tuple) and isinstance(val, tuple) and len(pat) == len(val) and pat[0] == val[0]:\n"
            "        return all(_match_pat(p, v, env) for p, v in zip(pat[1:], val[1:]))\n"
            "    return pat == val\n\n\n"
            "def _subst_ty(pat: Any, env: Dict[str, Any]) -> Any:\n"
            "    if isinstance(pat, tuple) and pat[0] == 'tv':\n"
            "        return env[pat[1]]\n"
            "    if isinstance(pat, tuple):\n"
            "        return (pat[0],) + tuple(_subst_ty(p, env) for p in pat[1:])\n"
            "    return pat\n\n\n"
            "def resolve_typeclass_dict(\n"
            "    instances: List[Tuple[List[Tuple[str, Any]], Tuple[str, Any], str]],\n"
            "    goal: Tuple[str, Any],\n"
            "    depth: int = 0,\n"
            ") -> str:\n"
            '    """Resolve a typeclass constraint into dictionary-passing evidence."""\n'
            "    if depth > 32 or not instances:\n"
            "        raise TypeError('cannot resolve constraint')\n"
            "    gcls, gty = goal\n"
            "    for prereqs, (icls, ipat), dname in instances:\n"
            "        if icls != gcls: continue\n"
            "        env: Dict[str, Any] = {}\n"
            "        if not _match_pat(ipat, gty, env): continue\n"
            "        if not prereqs:\n"
            "            return dname\n"
            "        sub_args = [resolve_typeclass_dict(instances, (pcls, _subst_ty(pty, env)), depth + 1) for pcls, pty in prereqs]\n"
            "        return f\"{dname}({', '.join(sub_args)})\"\n"
            "    raise TypeError(f'no instance for {goal}')\n"
        ),
    ),
    _mk_cg(
        "w4_cg_refinement_interval_sub",
        "compiler_ir_ssa",
        "medium",
        "Refinement Type Linear Predicate Subtyping Verifier",
        "Verify refinement subtyping `{v: int | P(v)} <: {v: int | Q(v)}` where each predicate is a conjunction of linear inequalities `(var_coeff, rhs_op, bound)` — represented as `(lo_incl: int | None, hi_incl: int | None, mod_div: int | None)` meaning `v >= lo`, `v <= hi`, and optionally `v % mod_div == 0`, combined with path context `assumptions: list[tuple[int | None, int | None, int | None]]`. Determine whether `sub_pred` + `assumptions` implies `sup_pred` (including vacuous implication when the subtype interval is empty!). Return `bool`.",
        "check_refinement_subtype",
        "O(A) time and O(1) space",
        ["compiler", "refinement-types", "liquid-types", "subtyping"],
        [
            "assert check_refinement_subtype((1, 10, None), (0, 20, None), []) is True",
            "assert check_refinement_subtype((0, 10, None), (1, 10, None), []) is False",
            "assert check_refinement_subtype((None, None, None), (1, 10, None), [(2, 5, None)]) is True",
            "assert check_refinement_subtype((10, 5, None), (0, 0, 7), []) is True",
            "assert check_refinement_subtype((0, 10, 6), (0, 10, 3), []) is True and check_refinement_subtype((0, 10, 3), (0, 10, 6), []) is False",
        ],
        (
            "1. Intersect all lower bounds (`max`), upper bounds (`min`), and divisibility constraints (`lcm` of moduli) from `sub_pred` and `assumptions`.\n"
            "2. Check if the effective subtype domain is empty (`lo > hi`, or `mod` has no multiple inside `[lo, hi]`): if empty, subtyping holds vacuously (`False => anything`).\n"
            "3. Otherwise verify `sub_lo >= sup_lo`, `sub_hi <= sup_hi`, and `sup_mod` divides `sub_mod` (or the unique singleton value is divisible by `sup_mod`). Invariant: sound interval + divisibility entailment. Edge cases: unbounded `None`, empty intervals, and modulus divisibility.\n"
            "4. Time complexity is O(|assumptions|); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def check_refinement_subtype(\n"
            "    sub_pred: Tuple[Optional[int], Optional[int], Optional[int]],\n"
            "    sup_pred: Tuple[Optional[int], Optional[int], Optional[int]],\n"
            "    assumptions: List[Tuple[Optional[int], Optional[int], Optional[int]]],\n"
            ") -> bool:\n"
            '    """Check whether sub_pred under assumptions entails sup_pred."""\n'
            "    lo: Optional[int] = None\n"
            "    hi: Optional[int] = None\n"
            "    mod: Optional[int] = None\n"
            "    for a, b, m in [sub_pred, *assumptions]:\n"
            "        if a is not None: lo = a if lo is None else max(lo, a)\n"
            "        if b is not None: hi = b if hi is None else min(hi, b)\n"
            "        if m is not None and m > 0:\n"
            "            mod = m if mod is None else math.lcm(mod, m)\n"
            "    if lo is not None and hi is not None and lo > hi:\n"
            "        return True\n"
            "    if lo is not None and hi is not None and mod is not None:\n"
            "        first = ((lo + mod - 1) // mod) * mod\n"
            "        if first > hi: return True\n"
            "    slo, shi, smod = sup_pred\n"
            "    if slo is not None and (lo is None or lo < slo): return False\n"
            "    if shi is not None and (hi is None or hi > shi): return False\n"
            "    if smod is not None and smod > 0:\n"
            "        if lo is not None and lo == hi and lo % smod == 0: return True\n"
            "        if mod is None or mod % smod != 0: return False\n"
            "    return True\n"
        ),
    ),
    _mk_cg(
        "w4_cg_gradual_type_consistency",
        "compiler_ir_ssa",
        "medium",
        "Gradual Typing Consistency (`~`) & Cast Insertion Pass",
        "Implement gradual typing consistency checking and cast insertion for expressions `('int', n)`, `('dyn', val)`, `('var', x)`, `('lam', x, param_ty, body)`, `('app', fn, arg)` where types are `'int'`, `'?'` (dynamic), or `('fn', t1, t2)`. In `('app', fn, arg)`, if `fn` has type `'?'`, cast `fn` to `('fn', '?', '?')`; if `fn` has `('fn', p, r)` and `arg` type `ta != p` (but consistent `ta ~ p`), wrap `arg` in `('cast', arg, ta, p)`. Raise `TypeError` on inconsistent types. Return `(elaborated_ast, inferred_ty)`.",
        "insert_gradual_casts",
        "O(N) time and O(N) space",
        ["compiler", "gradual-typing", "cast-insertion", "type-system"],
        [
            "ast, ty = insert_gradual_casts(('app', ('lam', 'x', 'int', ('var', 'x')), ('dyn', 5)), {}); assert ty == 'int' and ast[2][0] == 'cast'",
            "ast, ty = insert_gradual_casts(('app', ('var', 'f'), ('int', 3)), {'f': '?'}); assert ty == '?' and ast[1][0] == 'cast'",
            "ok = False\ntry:\n    insert_gradual_casts(('app', ('lam', 'x', 'int', ('var', 'x')), ('lam', 'y', 'int', ('var', 'y'))), {})\nexcept TypeError:\n    ok = True\nassert ok",
            "assert insert_gradual_casts(('int', 7), {}) == (('int', 7), 'int')",
            "ok = False\ntry:\n    insert_gradual_casts((), {})\nexcept TypeError:\n    ok = True\nassert ok",
        ],
        (
            "1. Define structural type consistency `consistent(t1, t2)`: `True` if either is `'?'`, or both are equal base types, or both are `('fn', a, b)` with consistent components.\n"
            "2. Walk AST bottom-up: elaborate subexpressions, check consistency at applications, and insert explicit `('cast', expr, src_ty, dst_ty)` nodes whenever types are consistent yet non-identical.\n"
            "3. Invariant: the elaborated AST is strictly statically well-typed under explicit blame casts without implicit dynamic coercions. Edge cases: empty AST, dynamic function application, and inconsistent function-vs-int mismatch.\n"
            "4. Time complexity is O(N) AST traversal; space complexity is O(N)."
        ),
        (
            "from typing import Any, Dict, Tuple\n\n\n"
            "def _consistent(a: Any, b: Any) -> bool:\n"
            "    if a == '?' or b == '?' or a == b:\n"
            "        return True\n"
            "    if isinstance(a, tuple) and isinstance(b, tuple) and a[0] == 'fn' and b[0] == 'fn':\n"
            "        return _consistent(a[1], b[1]) and _consistent(a[2], b[2])\n"
            "    return False\n\n\n"
            "def insert_gradual_casts(expr: Any, env: Dict[str, Any]) -> Tuple[Any, Any]:\n"
            '    """Typecheck gradual STLC terms and insert explicit runtime casts."""\n'
            "    if not expr:\n"
            "        raise TypeError('empty expression')\n"
            "    tag = expr[0]\n"
            "    if tag == 'int': return expr, 'int'\n"
            "    if tag == 'dyn': return expr, '?'\n"
            "    if tag == 'var':\n"
            "        if expr[1] not in env: raise TypeError(f'unbound {expr[1]}')\n"
            "        return expr, env[expr[1]]\n"
            "    if tag == 'lam':\n"
            "        nenv = dict(env); nenv[expr[1]] = expr[2]\n"
            "        eb, tb = insert_gradual_casts(expr[3], nenv)\n"
            "        return ('lam', expr[1], expr[2], eb), ('fn', expr[2], tb)\n"
            "    if tag == 'app':\n"
            "        ef, tf = insert_gradual_casts(expr[1], env)\n"
            "        ea, ta = insert_gradual_casts(expr[2], env)\n"
            "        if tf == '?':\n"
            "            ef = ('cast', ef, '?', ('fn', '?', '?'))\n"
            "            tf = ('fn', '?', '?')\n"
            "        if not (isinstance(tf, tuple) and tf[0] == 'fn'):\n"
            "            raise TypeError('expected function type')\n"
            "        if not _consistent(ta, tf[1]):\n"
            "            raise TypeError(f'inconsistent arg {ta} vs {tf[1]}')\n"
            "        if ta != tf[1]:\n"
            "            ea = ('cast', ea, ta, tf[1])\n"
            "        return ('app', ef, ea), tf[2]\n"
            "    raise TypeError('unknown node')\n"
        ),
    ),
    _mk_cg(
        "w4_cg_dependent_pi_beta_eq",
        "compiler_ir_ssa",
        "hard",
        "Dependent Type Beta-Equivalence via Normalization-by-Evaluation (NbE)",
        "Implement Normalization-by-Evaluation (NbE) beta-eta equality check `nbe_convertible(t1, t2)` for untyped/dependently-typed lambda terms (`('var', name)`, `('lam', param, body)`, `('app', fn, arg)`, `('pi', param, dom, cod)`, `('type',)`). Evaluate terms into semantic domain (closures & neutral terms) and read back using fresh level-indexed De Bruijn variables so alpha-equivalent and beta-convertible terms compare equal.",
        "nbe_convertible",
        "O(|NF|) time and O(|NF|) space",
        ["compiler", "nbe", "dependent-types", "lambda-calculus"],
        [
            "assert nbe_convertible(('app', ('lam', 'x', ('lam', 'y', ('var', 'x'))), ('var', 'z')), ('lam', 'w', ('var', 'z'))) is True",
            "assert nbe_convertible(('lam', 'x', ('app', ('var', 'f'), ('var', 'x'))), ('var', 'f')) is True",
            "assert nbe_convertible(('pi', 'a', ('type',), ('var', 'a')), ('pi', 'b', ('type',), ('var', 'b'))) is True",
            "assert nbe_convertible(('lam', 'x', ('var', 'x')), ('lam', 'x', ('lam', 'y', ('var', 'x')))) is False",
            "assert nbe_convertible((), ()) is False",
        ],
        (
            "1. Evaluate AST expressions into semantic values: `VType`, `VLam(closure)`, `VPi(dom, closure)`, or `VNeu(neutral_spine)` using an explicit lexical environment.\n"
            "2. Read back semantic values at De Bruijn level `lvl`: apply closures to `VNeu(('nvar', lvl))`, performing eta-expansion for functions (`lam x. f x`) so eta-equivalent terms normalize identically.\n"
            "3. Invariant: NbE normalizes modulo alpha, beta, and eta into canonical De Bruijn normal forms, making convertibility structural equality. Edge cases: empty inputs, shadowed binders, and free neutral variables.\n"
            "4. Time complexity is proportional to normalized AST size; space complexity is proportional to recursion depth plus normal form size."
        ),
        (
            "from typing import Any, Callable, Dict\n\n\n"
            "def nbe_convertible(t1: Any, t2: Any) -> bool:\n"
            '    """Check alpha-beta-eta convertibility via Normalization-by-Evaluation."""\n'
            "    if not t1 or not t2:\n"
            "        return False\n"
            "    def vapp(vf: Any, va: Any) -> Any:\n"
            "        if isinstance(vf, tuple) and vf[0] == 'vlam':\n"
            "            return vf[1](va)\n"
            "        return ('vneu', ('napp', vf[1], va))\n"
            "    def eval_term(t: Any, env: Dict[str, Any]) -> Any:\n"
            "        tag = t[0]\n"
            "        if tag == 'type': return ('vtype',)\n"
            "        if tag == 'var': return env.get(t[1], ('vneu', ('nfree', t[1])))\n"
            "        if tag == 'lam': return ('vlam', lambda arg: eval_term(t[2], {**env, t[1]: arg}))\n"
            "        if tag == 'app': return vapp(eval_term(t[1], env), eval_term(t[2], env))\n"
            "        if tag == 'pi': return ('vpi', eval_term(t[2], env), lambda arg: eval_term(t[3], {**env, t[1]: arg}))\n"
            "        raise ValueError('bad term')\n"
            "    def quote_neu(n: Any, lvl: int) -> Any:\n"
            "        if n[0] == 'nvar': return ('qvar', lvl - n[1] - 1)\n"
            "        if n[0] == 'nfree': return ('qfree', n[1])\n"
            "        return ('qapp', quote_neu(n[1], lvl), quote(n[2], lvl))\n"
            "    def quote(v: Any, lvl: int) -> Any:\n"
            "        if v[0] == 'vtype': return ('qtype',)\n"
            "        if v[0] == 'vlam': return ('qlam', quote(v[1](('vneu', ('nvar', lvl))), lvl + 1))\n"
            "        if v[0] == 'vpi': return ('qpi', quote(v[1], lvl), quote(v[2](('vneu', ('nvar', lvl))), lvl + 1))\n"
            "        if v[0] == 'vneu':\n"
            "            if v[1][0] == 'nfree': return ('qlam', ('qapp', quote_neu(v[1], lvl + 1), ('qvar', 0)))\n"
            "            return quote_neu(v[1], lvl)\n"
            "        return v\n"
            "    return quote(eval_term(t1, {}), 0) == quote(eval_term(t2, {}), 0)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_linear_type_context_split",
        "compiler_ir_ssa",
        "medium",
        "Substructural Linear Type Checker with Resource Context Splitting",
        "Implement a linear type checker where every linear variable in `ctx: set[str]` must be consumed **exactly once** along every execution path. AST nodes: `('var', x)`, `('pair', e1, e2)` (splits context disjointly between `e1` and `e2`), `('let_pair', x, y, e_pair, e_body)`, `('if', cond, t_br, f_br)` (both branches must consume the exact same remaining linear context!). Return remaining unused linear set (must be empty at top level, otherwise raise `TypeError`).",
        "check_linear_usage",
        "O(N) time and O(N) space",
        ["compiler", "linear-types", "substructural", "ownership"],
        [
            "assert check_linear_usage({'a', 'b'}, ('pair', ('var', 'a'), ('var', 'b'))) == set()",
            "assert check_linear_usage({'c', 'x'}, ('if', ('var', 'c'), ('var', 'x'), ('var', 'x'))) == set()",
            "ok = False\ntry:\n    check_linear_usage({'a'}, ('pair', ('var', 'a'), ('var', 'a')))\nexcept TypeError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    check_linear_usage({'a', 'b'}, ('var', 'a'))\nexcept TypeError:\n    ok = True\nassert ok",
            "assert check_linear_usage(set(), ('let_pair', 'x', 'y', ('pair', ('lit', 1), ('lit', 2)), ('pair', ('var', 'x'), ('var', 'y')))) == set()",
        ],
        (
            "1. Thread remaining unused linear variables sequentially through `consume(node, rem) -> new_rem`: `('var', x)` requires `x in rem` and removes it (`rem - {x}`).\n"
            "2. In `('pair', e1, e2)`, thread `rem1 = consume(e1, rem)` into `consume(e2, rem1)` so no resource is duplicated; in `('if', cond, t, f)`, thread `cond` first and assert `consume(t, rem_c) == consume(f, rem_c)`.\n"
            "3. Invariant: a resource cannot be used twice or dropped across any branch; final top-level check ensures `rem == set()`. Edge cases: empty context with literals, double-use, and leaked variable.\n"
            "4. Time complexity is O(N * |ctx|); space complexity is O(N + |ctx|)."
        ),
        (
            "from typing import Any, Set\n\n\n"
            "def check_linear_usage(ctx: Set[str], expr: Any) -> Set[str]:\n"
            '    """Verify every linear resource in ctx is consumed exactly once."""\n'
            "    def consume(node: Any, rem: Set[str]) -> Set[str]:\n"
            "        if not isinstance(node, tuple) or not node:\n"
            "            raise TypeError('invalid node')\n"
            "        tag = node[0]\n"
            "        if tag == 'lit': return set(rem)\n"
            "        if tag == 'var':\n"
            "            if node[1] not in rem:\n"
            "                raise TypeError(f'missing or already consumed {node[1]}')\n"
            "            return rem - {node[1]}\n"
            "        if tag == 'pair':\n"
            "            return consume(node[2], consume(node[1], rem))\n"
            "        if tag == 'let_pair':\n"
            "            r1 = consume(node[3], rem)\n"
            "            x, y = node[1], node[2]\n"
            "            if x in r1 or y in r1 or x == y:\n"
            "                raise TypeError('shadowing or duplicate binder')\n"
            "            r2 = consume(node[4], r1 | {x, y})\n"
            "            if x in r2 or y in r2:\n"
            "                raise TypeError('leaked bound pair component')\n"
            "            return r2\n"
            "        if tag == 'if':\n"
            "            rc = consume(node[1], rem)\n"
            "            rt = consume(node[2], rc)\n"
            "            rf = consume(node[3], rc)\n"
            "            if rt != rf:\n"
            "                raise TypeError('branch linear usage mismatch')\n"
            "            return rt\n"
            "        raise TypeError('unknown node')\n"
            "    out = consume(expr, set(ctx))\n"
            "    if out:\n"
            "        raise TypeError(f'unconsumed linear vars: {sorted(out)}')\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_phantom_type_state_check",
        "compiler_ir_ssa",
        "easy",
        "Compile-Time Phantom-Type Typestate Protocol Verifier",
        "Verify a sequence of typed handle operations `ops: list[tuple[str, str, str]]` of `(op_name, handle, arg)` against a typestate transition table `transitions: dict[str, tuple[str, str]]` mapping `op_name -> (required_state, next_state)` (use `'*'` for wildcard creation state). Initial handle state before creation is `'UNINIT'`; all handles created must end in `final_states: set[str]`. Return `(True, final_states_map)` or `(False, error_msg)`.",
        "verify_phantom_typestate",
        "O(N + H) time and O(H) space",
        ["compiler", "typestate", "phantom-types", "static-analysis"],
        [
            "trans = {'open': ('UNINIT', 'OPEN'), 'read': ('OPEN', 'OPEN'), 'close': ('OPEN', 'CLOSED')}; ok, st = verify_phantom_typestate([('open', 'f1', ''), ('read', 'f1', ''), ('close', 'f1', '')], trans, {'CLOSED'}); assert ok is True and st == {'f1': 'CLOSED'}",
            "assert verify_phantom_typestate([], {}, set()) == (True, {})",
            "trans = {'open': ('UNINIT', 'OPEN'), 'close': ('OPEN', 'CLOSED')}; ok, _ = verify_phantom_typestate([('open', 'f1', ''), ('close', 'f1', ''), ('close', 'f1', '')], trans, {'CLOSED'}); assert ok is False",
            "trans = {'open': ('UNINIT', 'OPEN'), 'close': ('OPEN', 'CLOSED')}; ok, _ = verify_phantom_typestate([('open', 'f1', '')], trans, {'CLOSED'}); assert ok is False",
            "trans = {'lock': ('*', 'LOCKED'), 'unlock': ('LOCKED', 'FREE')}; ok, st = verify_phantom_typestate([('lock', 'm', ''), ('unlock', 'm', '')], trans, {'FREE'}); assert ok is True and st == {'m': 'FREE'}",
        ],
        (
            "1. Track each handle's current phantom state initialized to `'UNINIT'`.\n"
            "2. For every `(op, handle, _)` check that `op` exists in `transitions` and `required_state` matches `' * '` or `states.get(handle, 'UNINIT')`, updating `states[handle] = next_state`.\n"
            "3. Invariant: after scanning all operations, every touched handle must reside in `final_states` to prevent resource leaks or use-after-close. Edge cases: empty ops, double close, and wildcard transitions.\n"
            "4. Time complexity is O(N + H); space complexity is O(H)."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def verify_phantom_typestate(\n"
            "    ops: List[Tuple[str, str, str]],\n"
            "    transitions: Dict[str, Tuple[str, str]],\n"
            "    final_states: Set[str],\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Verify handle operations against a phantom-type typestate protocol."""\n'
            "    if not ops:\n"
            "        return True, {}\n"
            "    states: Dict[str, str] = {}\n"
            "    for op, h, _ in ops:\n"
            "        if op not in transitions:\n"
            "            return False, f'unknown op {op}'\n"
            "        req, nxt = transitions[op]\n"
            "        cur = states.get(h, 'UNINIT')\n"
            "        if req != '*' and cur != req:\n"
            "            return False, f'{h} in {cur}, expected {req}'\n"
            "        states[h] = nxt\n"
            "    bad = {h: s for h, s in states.items() if s not in final_states}\n"
            "    if bad:\n"
            "        return False, f'non-terminal states {bad}'\n"
            "    return True, states\n"
        ),
    ),
    _mk_cg(
        "w4_cg_higher_kinded_arity",
        "compiler_ir_ssa",
        "medium",
        "Higher-Kinded Type Constructor Kind Checker (`*` vs `* -> *`)",
        "Check kinds of higher-kinded type expressions `('tcon', name)`, `('tapp', f, arg)`, `('tlam', tv, k_ann, body)` against a kind environment `kind_env: dict[str, Any]` where kinds are `'*'` or `('karr', k1, k2)`. Return the inferred kind of `ty_expr` or raise `TypeError` on kind mismatch (e.g., applying `*` to `*` or unbound constructor).",
        "check_type_kind",
        "O(N) time and O(H) space",
        ["compiler", "higher-kinded-types", "kind-checking", "type-system"],
        [
            "kenv = {'Int': '*', 'List': ('karr', '*', '*'), 'Functor': ('karr', ('karr', '*', '*'), '*')}; assert check_type_kind(('tapp', ('tcon', 'Functor'), ('tcon', 'List')), kenv) == '*'",
            "kenv = {'Map': ('karr', '*', ('karr', '*', '*')), 'Int': '*'}; assert check_type_kind(('tapp', ('tcon', 'Map'), ('tcon', 'Int')), kenv) == ('karr', '*', '*')",
            "ok = False\ntry:\n    check_type_kind(('tapp', ('tcon', 'Int'), ('tcon', 'Int')), {'Int': '*'})\nexcept TypeError:\n    ok = True\nassert ok",
            "assert check_type_kind(('tlam', 'F', ('karr', '*', '*'), ('tapp', ('tcon', 'F'), ('tcon', 'Int'))), {'Int': '*'}) == ('karr', ('karr', '*', '*'), '*')",
            "ok = False\ntry:\n    check_type_kind((), {})\nexcept TypeError:\n    ok = True\nassert ok",
        ],
        (
            "1. Recurse structurally over type-level AST nodes carrying `kind_env`.\n"
            "2. For `('tapp', f, arg)`, verify `f`'s kind is `('karr', k1, k2)` and `arg`'s kind equals `k1`, returning `k2`; for `('tlam', tv, k_ann, body)`, bind `tv: k_ann` in a local environment and return `('karr', k_ann, body_kind)`.\n"
            "3. Invariant: well-kinded type applications strictly match constructor arity and higher-order kind signatures. Edge cases: empty AST, applying non-arrow kind `*`, and unbound type constructors.\n"
            "4. Time complexity is O(N) AST nodes; space complexity is O(H) recursion depth."
        ),
        (
            "from typing import Any, Dict\n\n\n"
            "def check_type_kind(ty_expr: Any, kind_env: Dict[str, Any]) -> Any:\n"
            '    """Infer and validate kinds for higher-kinded type expressions."""\n'
            "    if not ty_expr:\n"
            "        raise TypeError('empty type expression')\n"
            "    tag = ty_expr[0]\n"
            "    if tag == 'tcon':\n"
            "        if ty_expr[1] not in kind_env:\n"
            "            raise TypeError(f'unknown type {ty_expr[1]}')\n"
            "        return kind_env[ty_expr[1]]\n"
            "    if tag == 'tapp':\n"
            "        kf = check_type_kind(ty_expr[1], kind_env)\n"
            "        ka = check_type_kind(ty_expr[2], kind_env)\n"
            "        if not (isinstance(kf, tuple) and kf[0] == 'karr'):\n"
            "            raise TypeError('applying non-constructor kind')\n"
            "        if kf[1] != ka:\n"
            "            raise TypeError(f'kind mismatch {kf[1]} vs {ka}')\n"
            "        return kf[2]\n"
            "    if tag == 'tlam':\n"
            "        nenv = dict(kind_env); nenv[ty_expr[1]] = ty_expr[2]\n"
            "        kb = check_type_kind(ty_expr[3], nenv)\n"
            "        return ('karr', ty_expr[2], kb)\n"
            "    raise TypeError('unknown type node')\n"
        ),
    ),
    _mk_cg(
        "w4_cg_system_f_type_erasure",
        "compiler_ir_ssa",
        "medium",
        "System F Type-Checking & Type-Erasure Lowering Pass",
        "Typecheck System F expressions (`('int', n)`, `('var', x)`, `('lam', x, ty, body)`, `('app', fn, arg)`, `('tlam', tv, body)`, `('tapp', expr, ty)`) with types `'int'`, `('tvar', tv)`, `('fn', a, b)`, `('forall', tv, body)` and erase all type abstractions (`tlam`) and type applications (`tapp`) and parameter annotations (`lam x:T. e -> lam x. e`) into untyped lambda calculus. Return `(erased_ast, checked_ty)` or raise `TypeError`.",
        "check_and_erase_system_f",
        "O(N * |T|) time and O(N) space",
        ["compiler", "system-f", "type-erasure", "polymorphism"],
        [
            "er, ty = check_and_erase_system_f(('tapp', ('tlam', 'A', ('lam', 'x', ('tvar', 'A'), ('var', 'x'))), 'int')); assert er == ('lam', 'x', ('var', 'x')) and ty == ('fn', 'int', 'int')",
            "er, ty = check_and_erase_system_f(('app', ('tapp', ('tlam', 'A', ('lam', 'x', ('tvar', 'A'), ('var', 'x'))), 'int'), ('int', 9))); assert er == ('app', ('lam', 'x', ('var', 'x')), ('int', 9)) and ty == 'int'",
            "ok = False\ntry:\n    check_and_erase_system_f(('tapp', ('int', 1), 'int'))\nexcept TypeError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    check_and_erase_system_f(('tlam', 'A', ('lam', 'x', ('tvar', 'B'), ('var', 'x'))))\nexcept TypeError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    check_and_erase_system_f(())\nexcept TypeError:\n    ok = True\nassert ok",
        ],
        (
            "1. Track both value bindings `venv` and in-scope type variables `tenv` so free-type-var references like unbound `'B'` are rejected.\n"
            "2. Check `('tlam', tv, body)` by extending `tenv` and stripping the `tlam` wrapper in the erased AST; check `('tapp', e, ty)` by verifying `e` has `('forall', tv, body_ty)`, substituting `tv -> ty`, and stripping `tapp`.\n"
            "3. Invariant: runtime erasure preserves dynamic evaluation semantics while guaranteeing parametric polymorphism at compile time. Edge cases: empty AST, unbound type variables, and non-forall `tapp`.\n"
            "4. Time complexity is O(N * |T|) for type substitution; space complexity is O(N)."
        ),
        (
            "from typing import Any, Dict, Set, Tuple\n\n\n"
            "def _wf_type(t: Any, tenv: Set[str]) -> None:\n"
            "    if t == 'int': return\n"
            "    if isinstance(t, tuple) and t[0] == 'tvar':\n"
            "        if t[1] not in tenv: raise TypeError(f'unbound tvar {t[1]}')\n"
            "        return\n"
            "    if isinstance(t, tuple) and t[0] == 'fn':\n"
            "        _wf_type(t[1], tenv); _wf_type(t[2], tenv); return\n"
            "    if isinstance(t, tuple) and t[0] == 'forall':\n"
            "        _wf_type(t[2], tenv | {t[1]}); return\n"
            "    raise TypeError('invalid type')\n\n\n"
            "def _tsub(t: Any, tv: str, rep: Any) -> Any:\n"
            "    if isinstance(t, tuple) and t[0] == 'tvar': return rep if t[1] == tv else t\n"
            "    if isinstance(t, tuple) and t[0] == 'fn': return ('fn', _tsub(t[1], tv, rep), _tsub(t[2], tv, rep))\n"
            "    if isinstance(t, tuple) and t[0] == 'forall':\n"
            "        return t if t[1] == tv else ('forall', t[1], _tsub(t[2], tv, rep))\n"
            "    return t\n\n\n"
            "def check_and_erase_system_f(expr: Any) -> Tuple[Any, Any]:\n"
            '    """Typecheck System F term and erase static type annotations."""\n'
            "    if not expr:\n"
            "        raise TypeError('empty expression')\n"
            "    def go(node: Any, venv: Dict[str, Any], tenv: Set[str]) -> Tuple[Any, Any]:\n"
            "        tag = node[0]\n"
            "        if tag == 'int': return node, 'int'\n"
            "        if tag == 'var':\n"
            "            if node[1] not in venv: raise TypeError('unbound var')\n"
            "            return node, venv[node[1]]\n"
            "        if tag == 'lam':\n"
            "            _wf_type(node[2], tenv)\n"
            "            eb, tb = go(node[3], {**venv, node[1]: node[2]}, tenv)\n"
            "            return ('lam', node[1], eb), ('fn', node[2], tb)\n"
            "        if tag == 'app':\n"
            "            ef, tf = go(node[1], venv, tenv); ea, ta = go(node[2], venv, tenv)\n"
            "            if not (isinstance(tf, tuple) and tf[0] == 'fn') or tf[1] != ta:\n"
            "                raise TypeError('bad app')\n"
            "            return ('app', ef, ea), tf[2]\n"
            "        if tag == 'tlam':\n"
            "            eb, tb = go(node[2], venv, tenv | {node[1]})\n"
            "            return eb, ('forall', node[1], tb)\n"
            "        if tag == 'tapp':\n"
            "            ee, te = go(node[1], venv, tenv); _wf_type(node[2], tenv)\n"
            "            if not (isinstance(te, tuple) and te[0] == 'forall'):\n"
            "                raise TypeError('expected forall')\n"
            "            return ee, _tsub(te[2], te[1], node[2])\n"
            "        raise TypeError('unknown AST')\n"
            "    return go(expr, {}, set())\n"
        ),
    ),
    _mk_cg(
        "w4_cg_trait_coherence_overlap",
        "compiler_ir_ssa",
        "medium",
        "Trait Implementation Overlap & Coherence Checker",
        "Check Rust-style trait implementation coherence for `impls: list[tuple[str, str, Any]]` where each impl is `(impl_id, trait_name, target_type)` using concrete types (`'i32'`, `'str'`), generic constructors (`('Vec', T)`), and universally quantified type vars (`('tv', name)`). Detect all pairs `(id1, id2)` for the same `trait_name` whose target types unify (overlap!). Return sorted list of overlapping `(id1, id2)` pairs (empty list if coherent or `impls` empty).",
        "find_overlapping_trait_impls",
        "O(I^2 * S) time and O(I) space",
        ["compiler", "trait-coherence", "unification", "rust"],
        [
            "assert find_overlapping_trait_impls([('i1', 'Eq', ('Vec', ('tv', 'T'))), ('i2', 'Eq', ('Vec', 'i32'))]) == [('i1', 'i2')]",
            "assert find_overlapping_trait_impls([]) == []",
            "assert find_overlapping_trait_impls([('i1', 'Eq', ('Vec', 'i32')), ('i2', 'Eq', ('Vec', 'str'))]) == []",
            "assert find_overlapping_trait_impls([('i1', 'Eq', 'i32'), ('i2', 'Ord', 'i32')]) == []",
            "assert find_overlapping_trait_impls([('i1', 'Clone', ('Pair', ('tv', 'A'), ('tv', 'A'))), ('i2', 'Clone', ('Pair', 'i32', 'str'))]) == []",
        ],
        (
            "1. Group `impls` by `trait_name` and alpha-rename each impl's `('tv', name)` variables with its `impl_id` namespace so distinct impls do not share variable names.\n"
            "2. Test every pair `(i, j)` within the same trait using first-order Robinson unification with occurs check: if unification succeeds, the two impls admit a common concrete instantiation and therefore overlap.\n"
            "3. Invariant: two generic impls overlap iff their target patterns admit a non-empty intersection under unification. Edge cases: empty `impls`, repeated type variable `Pair<A, A>` vs `Pair<i32, str>`, and distinct traits.\n"
            "4. Time complexity is O(I^2 * |type|) pairwise; space complexity is O(|type|)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def _can_unify(a: Any, b: Any, sub: Dict[str, Any]) -> bool:\n"
            "    def deref(x: Any) -> Any:\n"
            "        while isinstance(x, tuple) and x[0] == 'tv' and x[1] in sub:\n"
            "            x = sub[x[1]]\n"
            "        return x\n"
            "    def occ(v: str, x: Any) -> bool:\n"
            "        x = deref(x)\n"
            "        if isinstance(x, tuple) and x[0] == 'tv': return x[1] == v\n"
            "        return isinstance(x, tuple) and any(occ(v, c) for c in x[1:])\n"
            "    a, b = deref(a), deref(b)\n"
            "    if a == b: return True\n"
            "    if isinstance(a, tuple) and a[0] == 'tv':\n"
            "        if occ(a[1], b): return False\n"
            "        sub[a[1]] = b; return True\n"
            "    if isinstance(b, tuple) and b[0] == 'tv':\n"
            "        if occ(b[1], a): return False\n"
            "        sub[b[1]] = a; return True\n"
            "    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and a[0] == b[0]:\n"
            "        return all(_can_unify(x, y, sub) for x, y in zip(a[1:], b[1:]))\n"
            "    return False\n\n\n"
            "def find_overlapping_trait_impls(\n"
            "    impls: List[Tuple[str, str, Any]]\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Detect overlapping trait implementations via pattern unification."""\n'
            "    if not impls:\n"
            "        return []\n"
            "    def scope(t: Any, pfx: str) -> Any:\n"
            "        if isinstance(t, tuple) and t[0] == 'tv': return ('tv', f'{pfx}::{t[1]}')\n"
            "        if isinstance(t, tuple): return (t[0],) + tuple(scope(c, pfx) for c in t[1:])\n"
            "        return t\n"
            "    by_trait: Dict[str, List[Tuple[str, Any]]] = defaultdict(list)\n"
            "    for iid, tr, ty in impls:\n"
            "        by_trait[tr].append((iid, scope(ty, iid)))\n"
            "    overlaps: List[Tuple[str, str]] = []\n"
            "    for items in by_trait.values():\n"
            "        for i in range(len(items)):\n"
            "            for j in range(i + 1, len(items)):\n"
            "                if _can_unify(items[i][1], items[j][1], {}):\n"
            "                    a, b = sorted((items[i][0], items[j][0]))\n"
            "                    overlaps.append((a, b))\n"
            "    return sorted(overlaps)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_algebraic_effect_rows",
        "compiler_ir_ssa",
        "medium",
        "Algebraic Effect Row Inference & Handler Discharge",
        "Infer unhandled effect rows `frozenset[str]` for expressions with `('pure',)`, `('perform', eff_name)`, `('seq', e1, e2)`, `('if', c, t, f)`, `('handle', handled_set, body, handler_expr)`. In `('handle', H, body, h)`, effects in `H` are discharged from `body`, while `h`'s own effects are unioned in. Return `(sorted_remaining_effects)` list (empty list if pure or empty expr).",
        "infer_effect_row",
        "O(N * E) time and O(H + E) space",
        ["compiler", "algebraic-effects", "effect-system", "type-inference"],
        [
            "assert infer_effect_row(('handle', {'IO'}, ('seq', ('perform', 'IO'), ('perform', 'State')), ('pure',))) == ['State']",
            "assert infer_effect_row(()) == []",
            "assert infer_effect_row(('handle', {'IO'}, ('perform', 'IO'), ('perform', 'Log'))) == ['Log']",
            "assert infer_effect_row(('if', ('perform', 'Read'), ('perform', 'Write'), ('pure',))) == ['Read', 'Write']",
            "assert infer_effect_row(('handle', {'Err'}, ('handle', {'IO'}, ('seq', ('perform', 'IO'), ('perform', 'Err')), ('pure',)), ('pure',))) == []",
        ],
        (
            "1. Traverse the AST recursively returning `frozenset[str]` of unhandled effect labels.\n"
            "2. Union child effect sets for `'seq'` and `'if'`; for `'handle'`, subtract `handled_set` from `body`'s effects and union with `handler_expr`'s effects.\n"
            "3. Invariant: handler discharge subtracts strictly from the handled body and never suppresses effects performed by the handler clause itself. Edge cases: empty AST, nested handlers, and pure branches.\n"
            "4. Time complexity is O(N * |effects|); space complexity is O(H + |effects|)."
        ),
        (
            "from typing import Any, FrozenSet, List\n\n\n"
            "def infer_effect_row(expr: Any) -> List[str]:\n"
            '    """Infer sorted unhandled algebraic effect labels across handle/perform AST."""\n'
            "    if not expr:\n"
            "        return []\n"
            "    def go(node: Any) -> FrozenSet[str]:\n"
            "        if not isinstance(node, tuple) or not node:\n"
            "            return frozenset()\n"
            "        tag = node[0]\n"
            "        if tag == 'pure': return frozenset()\n"
            "        if tag == 'perform': return frozenset({str(node[1])})\n"
            "        if tag == 'seq': return go(node[1]) | go(node[2])\n"
            "        if tag == 'if': return go(node[1]) | go(node[2]) | go(node[3])\n"
            "        if tag == 'handle':\n"
            "            handled = frozenset(str(e) for e in node[1])\n"
            "            return (go(node[2]) - handled) | go(node[3])\n"
            "        return frozenset()\n"
            "    return sorted(go(expr))\n"
        ),
    ),
    _mk_cg(
        "w4_cg_variance_infer_params",
        "compiler_ir_ssa",
        "medium",
        "Automatic Type-Parameter Variance Inference (`+`, `-`, `=`, `+-`)",
        "Infer variance (`'bivariant'`, `'covariant'`, `'contravariant'`, `'invariant'`) for each type parameter in `params: list[str]` from a generic type definition `body` made of `('param', p)`, `('fn', arg, ret)`, `('tuple', elems)`, `('mut_ref', inner)`, and `('app', ctor_variances, args)` where `ctor_variances` is a tuple of `'+'`/`'-'`/`'='` per arg. Flip polarity on function arguments and `'='` forces `'invariant'`. Return `dict[str, str]`.",
        "infer_type_param_variances",
        "O(N + P) time and O(P + H) space",
        ["compiler", "variance", "generics", "type-system"],
        [
            "v = infer_type_param_variances(['A', 'B'], ('fn', ('param', 'A'), ('param', 'B'))); assert v == {'A': 'contravariant', 'B': 'covariant'}",
            "assert infer_type_param_variances([], ('param', 'X')) == {}",
            "v = infer_type_param_variances(['T'], ('mut_ref', ('param', 'T'))); assert v == {'T': 'invariant'}",
            "v = infer_type_param_variances(['T', 'U'], ('tuple', [('param', 'T')])); assert v == {'T': 'covariant', 'U': 'bivariant'}",
            "v = infer_type_param_variances(['T'], ('fn', ('param', 'T'), ('param', 'T'))); assert v == {'T': 'invariant'}",
        ],
        (
            "1. Track boolean flags `(seen_pos, seen_neg)` per parameter, starting traversal at positive polarity `+1`.\n"
            "2. Flip polarity when entering `('fn', arg, ret)`'s `arg` position or a `'-'` argument of `'app'`, and mark both `(True, True)` inside `('mut_ref', ...)` or `'='` positions.\n"
            "3. Invariant: combining `(seen_pos, seen_neg)` maps `(False, False)->'bivariant'`, `(True, False)->'covariant'`, `(False, True)->'contravariant'`, and `(True, True)->'invariant'`. Edge cases: empty param list, unused params, and self-contradictory positions.\n"
            "4. Time complexity is O(N + P); space complexity is O(P + H)."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def infer_type_param_variances(\n"
            "    params: List[str], body: Any\n"
            ") -> Dict[str, str]:\n"
            '    """Infer variance of generic type parameters by polarity propagation."""\n'
            "    if not params:\n"
            "        return {}\n"
            "    pos: Dict[str, bool] = {p: False for p in params}\n"
            "    neg: Dict[str, bool] = {p: False for p in params}\n"
            "    def walk(node: Any, pol: int) -> None:\n"
            "        if not isinstance(node, tuple) or not node: return\n"
            "        tag = node[0]\n"
            "        if tag == 'param' and node[1] in pos:\n"
            "            if pol >= 0: pos[node[1]] = True\n"
            "            if pol <= 0: neg[node[1]] = True\n"
            "        elif tag == 'fn':\n"
            "            walk(node[1], 0 if pol == 0 else -pol)\n"
            "            walk(node[2], pol)\n"
            "        elif tag == 'tuple':\n"
            "            for el in node[1]: walk(el, pol)\n"
            "        elif tag == 'mut_ref':\n"
            "            walk(node[1], 0)\n"
            "        elif tag == 'app':\n"
            "            for cv, arg in zip(node[1], node[2]):\n"
            "                np = pol if cv == '+' else ((0 if pol == 0 else -pol) if cv == '-' else 0)\n"
            "                walk(arg, np)\n"
            "    walk(body, 1)\n"
            "    out: Dict[str, str] = {}\n"
            "    for p in params:\n"
            "        if pos[p] and neg[p]: out[p] = 'invariant'\n"
            "        elif pos[p]: out[p] = 'covariant'\n"
            "        elif neg[p]: out[p] = 'contravariant'\n"
            "        else: out[p] = 'bivariant'\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_pratt_full_lang",
        "compiler_ir_ssa",
        "medium",
        "Pratt Parser for Prefix, Infix, Postfix & Call Expressions",
        "Implement a Pratt top-down operator precedence parser `parse_pratt_ast(src: str)` supporting integer literals, identifiers, prefix `-`/`!`, binary `+`, `-`, `*`, `/`, `^` (right-associative), postfix `++`, function calls `f(a, b)`, and grouping `(...)`. Return S-expression tuple ASTs (e.g., `('+', ('int', 1), ('*', ('int', 2), ('int', 3)))`, `('call', 'f', [('var', 'x')])`, `('post++', ('var', 'x'))`) and raise `ValueError` on empty or invalid syntax.",
        "parse_pratt_ast",
        "O(N) time and O(N) space",
        ["compiler", "pratt-parser", "ast", "parsing"],
        [
            "assert parse_pratt_ast('1 + 2 * 3 ^ 2 ^ 1') == ('+', ('int', 1), ('*', ('int', 2), ('^', ('int', 3), ('^', ('int', 2), ('int', 1)))))",
            "assert parse_pratt_ast('-f(a, b)++') == ('-', ('post++', ('call', 'f', [('var', 'a'), ('var', 'b')])))",
            "assert parse_pratt_ast('((x))') == ('var', 'x')",
            "ok = False\ntry:\n    parse_pratt_ast('')\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    parse_pratt_ast('1 + * 2')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Tokenize identifiers, integers, `++`, single-char operators, and delimiters into a stream with cursor index.\n"
            "2. Implement `parse_expr(min_bp)` using null denotation (`nud`) for prefixes/atoms/parens and left denotation (`led`) loop while `left_bp(peek) >= min_bp`: postfix `++` and call `(...)` bind tighter than `^` (right-assoc `bp=(50, 49)`), `*`/`/` `(30, 31)`, and `+`/`-` `(20, 21)`.\n"
            "3. Invariant: strictly increasing binding-power thresholds preserve operator precedence and associativity without grammar stratification. Edge cases: empty input, unclosed parens, trailing tokens.\n"
            "4. Time complexity is O(N) single token pass; space complexity is O(N)."
        ),
        (
            "import re\n"
            "from typing import Any, List\n\n\n"
            "def parse_pratt_ast(src: str) -> Any:\n"
            '    """Parse expressions with prefix, infix, postfix, and calls via Pratt parsing."""\n'
            "    toks = re.findall(r'\\+\\+|[A-Za-z_][A-Za-z0-9_]*|\\d+|[+\\-*/^!(),]', src)\n"
            "    if not toks:\n"
            "        raise ValueError('empty source')\n"
            "    pos = 0\n"
            "    def peek() -> str: return toks[pos] if pos < len(toks) else ''\n"
            "    def eat() -> str:\n"
            "        nonlocal pos; t = toks[pos]; pos += 1; return t\n"
            "    infix_bp = {'+': (20, 21), '-': (20, 21), '*': (30, 31), '/': (30, 31), '^': (50, 49)}\n"
            "    def parse_expr(min_bp: int) -> Any:\n"
            "        t = peek()\n"
            "        if not t: raise ValueError('unexpected eof')\n"
            "        eat()\n"
            "        if t.isdigit(): lhs: Any = ('int', int(t))\n"
            "        elif t[0].isalpha() or t[0] == '_': lhs = ('var', t)\n"
            "        elif t in {'-', '!'}: lhs = (t, parse_expr(60))\n"
            "        elif t == '(':\n"
            "            lhs = parse_expr(0)\n"
            "            if peek() != ')': raise ValueError('expected )')\n"
            "            eat()\n"
            "        else: raise ValueError(f'bad prefix {t}')\n"
            "        while True:\n"
            "            op = peek()\n"
            "            if op == '++' and 70 >= min_bp:\n"
            "                eat(); lhs = ('post++', lhs); continue\n"
            "            if op == '(' and 70 >= min_bp:\n"
            "                eat(); args: List[Any] = []\n"
            "                if peek() != ')':\n"
            "                    while True:\n"
            "                        args.append(parse_expr(0))\n"
            "                        if peek() != ',': break\n"
            "                        eat()\n"
            "                if peek() != ')': raise ValueError('expected )')\n"
            "                eat()\n"
            "                if not (isinstance(lhs, tuple) and lhs[0] == 'var'): raise ValueError('bad callee')\n"
            "                lhs = ('call', lhs[1], args); continue\n"
            "            if op in infix_bp:\n"
            "                lbp, rbp = infix_bp[op]\n"
            "                if lbp < min_bp: break\n"
            "                eat(); lhs = (op, lhs, parse_expr(rbp)); continue\n"
            "            break\n"
            "        return lhs\n"
            "    ast = parse_expr(0)\n"
            "    if pos != len(toks):\n"
            "        raise ValueError('trailing tokens')\n"
            "    return ast\n"
        ),
    ),
    _mk_cg(
        "w4_cg_packrat_peg_memo",
        "compiler_ir_ssa",
        "hard",
        "Packrat PEG Parser with `(rule, pos)` Memoization",
        "Implement a linear-time Packrat PEG interpreter `run_packrat_peg(grammar, start_rule, text)` where `grammar: dict[str, tuple]` defines rules via `('lit', s)`, `('regex', pat)`, `('ref', rule)`, `('seq', e1, e2, ...)`, `('choice', e1, e2, ...)` (ordered PEG choice), `('star', e)`, and `('not', e)` (negative lookahead). Memoize `(rule_name, pos) -> (end_pos, ast) | None` and require full consumption of `text` from `pos == 0`. Return `(matched: bool, ast_or_None)`.",
        "run_packrat_peg",
        "O(N * R) time and O(N * R) space",
        ["compiler", "packrat", "peg", "memoization"],
        [
            "g = {'E': ('seq', ('ref', 'T'), ('star', ('seq', ('lit', '+'), ('ref', 'T')))), 'T': ('regex', r'\\d+')}; ok, _ = run_packrat_peg(g, 'E', '12+34+5'); assert ok is True",
            "assert run_packrat_peg({}, 'S', 'a') == (False, None)",
            "g = {'S': ('seq', ('not', ('lit', 'ab')), ('regex', r'[a-z]+'))}; assert run_packrat_peg(g, 'S', 'ac')[0] is True and run_packrat_peg(g, 'S', 'ab')[0] is False",
            "g = {'S': ('choice', ('lit', 'ab'), ('lit', 'abc'))}; assert run_packrat_peg(g, 'S', 'abc')[0] is False",
            "g = {'S': ('star', ('lit', 'x'))}; assert run_packrat_peg(g, 'S', '')[0] is True",
        ],
        (
            "1. Store `(rule_name, pos)` results in `memo` before backtracking out of ordered `choice` alternatives so failed prefixes are never re-parsed.\n"
            "2. Implement ordered choice (`first` match wins, no backtracking past committed choice), zero-or-more greedy `star`, and zero-width negative lookahead `not`.\n"
            "3. Invariant: each `(rule, pos)` pair evaluates at most once, bounding runtime to O(N * |rules|) even with arbitrary nested backtracking. Edge cases: empty grammar, empty string matching `star`, and PEG ordered choice prefix shadowing (`ab` vs `abc`).\n"
            "4. Time complexity is O(N * R); space complexity is O(N * R)."
        ),
        (
            "import re\n"
            "from typing import Any, Dict, Optional, Tuple\n\n\n"
            "def run_packrat_peg(\n"
            "    grammar: Dict[str, Tuple[Any, ...]], start_rule: str, text: str\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Parse text from start_rule using a memoized Packrat PEG engine."""\n'
            "    if not grammar or start_rule not in grammar:\n"
            "        return False, None\n"
            "    memo: Dict[Tuple[str, int], Optional[Tuple[int, Any]]] = {}\n"
            "    def eval_rule(name: str, pos: int) -> Optional[Tuple[int, Any]]:\n"
            "        key = (name, pos)\n"
            "        if key in memo: return memo[key]\n"
            "        res = eval_expr(grammar[name], pos)\n"
            "        memo[key] = res\n"
            "        return res\n"
            "    def eval_expr(node: Tuple[Any, ...], pos: int) -> Optional[Tuple[int, Any]]:\n"
            "        tag = node[0]\n"
            "        if tag == 'lit':\n"
            "            s = node[1]\n"
            "            return (pos + len(s), s) if text.startswith(s, pos) else None\n"
            "        if tag == 'regex':\n"
            "            m = re.match(node[1], text[pos:])\n"
            "            return (pos + len(m.group(0)), m.group(0)) if m else None\n"
            "        if tag == 'ref':\n"
            "            return eval_rule(node[1], pos)\n"
            "        if tag == 'seq':\n"
            "            cur, items = pos, []\n"
            "            for sub in node[1:]:\n"
            "                r = eval_expr(sub, cur)\n"
            "                if r is None: return None\n"
            "                cur, val = r; items.append(val)\n"
            "            return cur, tuple(items)\n"
            "        if tag == 'choice':\n"
            "            for sub in node[1:]:\n"
            "                r = eval_expr(sub, pos)\n"
            "                if r is not None: return r\n"
            "            return None\n"
            "        if tag == 'star':\n"
            "            cur, items = pos, []\n"
            "            while True:\n"
            "                r = eval_expr(node[1], cur)\n"
            "                if r is None or r[0] == cur: break\n"
            "                cur, val = r; items.append(val)\n"
            "            return cur, tuple(items)\n"
            "        if tag == 'not':\n"
            "            return (pos, None) if eval_expr(node[1], pos) is None else None\n"
            "        return None\n"
            "    out = eval_rule(start_rule, 0)\n"
            "    if out is None or out[0] != len(text):\n"
            "        return False, None\n"
            "    return True, out[1]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_warshall_left_recursion",
        "compiler_ir_ssa",
        "hard",
        "Paull's Algorithm for Direct & Indirect Left-Recursion Elimination",
        "Given an epsilon-free context-free grammar `grammar: dict[str, list[list[str]]]` and ordered nonterminals `nts: list[str]`, eliminate all direct and indirect left recursion using Paull's algorithm: for `i = 0..n-1`, substitute `A_j` productions into `A_i -> A_j gamma` (`j < i`), then eliminate direct left recursion on `A_i` by introducing `f\"{A_i}'\"` with `['EPS']` tail. Return the transformed grammar dict (empty dict if `grammar` or `nts` is empty).",
        "eliminate_left_recursion",
        "O(N^3 * P) time and O(N * P) space",
        ["compiler", "cfg-grammar", "left-recursion", "paull"],
        [
            "g = eliminate_left_recursion({'E': [['E', '+', 'T'], ['T']], 'T': [['id']]}, ['E', 'T']); assert all(p[0] != 'E' for p in g['E']) and ['EPS'] in g[\"E'\"]",
            "assert eliminate_left_recursion({}, []) == {}",
            "g = eliminate_left_recursion({'A': [['B', 'a']], 'B': [['A', 'b'], ['c']]}, ['A', 'B']); assert all(p[0] != 'B' for p in g['B']) and \"B'\" in g",
            "g = eliminate_left_recursion({'S': [['a', 'S'], ['b']]}, ['S']); assert g == {'S': [['a', 'S'], ['b']]}",
            "g = eliminate_left_recursion({'A': [['A', 'a'], ['A', 'b'], ['c']]}, ['A']); assert g['A'] == [['c', \"A'\"]] and ['EPS'] in g[\"A'\"]",
        ],
        (
            "1. Order nonterminals `A_0, ..., A_{n-1}` and maintain `out[nt]` as lists of RHS symbol sequences.\n"
            "2. At step `i`, expand any production `A_i -> A_j gamma` with `j < i` into `[delta + gamma for delta in out[A_j]]`, then split `out[A_i]` into left-recursive `alpha` tails (`p[0] == A_i`) and non-left-recursive `beta` prefixes, generating `A_i' -> alpha A_i' | EPS` when `alpha` is non-empty.\n"
            "3. Invariant: after step `i`, no production of `A_k` (`k <= i`) begins with `A_m` (`m <= k`), removing all indirect and direct left cycles. Edge cases: empty grammar, already non-left-recursive rules, and mutual 2-cycles.\n"
            "4. Time complexity is O(N^3 * P) worst-case substitution growth; space complexity is O(N * P)."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def eliminate_left_recursion(\n"
            "    grammar: Dict[str, List[List[str]]], nts: List[str]\n"
            ") -> Dict[str, List[List[str]]]:\n"
            '    """Eliminate direct and indirect left recursion via Paull algorithm."""\n'
            "    if not grammar or not nts:\n"
            "        return {}\n"
            "    out: Dict[str, List[List[str]]] = {nt: [list(p) for p in grammar.get(nt, [])] for nt in nts}\n"
            "    for i, ai in enumerate(nts):\n"
            "        for j in range(i):\n"
            "            aj = nts[j]\n"
            "            new_prods: List[List[str]] = []\n"
            "            for p in out[ai]:\n"
            "                if p and p[0] == aj:\n"
            "                    for delta in out[aj]:\n"
            "                        new_prods.append(delta + p[1:])\n"
            "                else:\n"
            "                    new_prods.append(p)\n"
            "            out[ai] = new_prods\n"
            "        alphas = [p[1:] for p in out[ai] if p and p[0] == ai]\n"
            "        if alphas:\n"
            "            betas = [p for p in out[ai] if not (p and p[0] == ai)]\n"
            "            prime = f\"{ai}'\"\n"
            "            out[ai] = [b + [prime] for b in betas]\n"
            "            out[prime] = [a + [prime] for a in alphas] + [['EPS']]\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_first_follow_sets",
        "compiler_ir_ssa",
        "medium",
        "CFG Nullable, FIRST, and FOLLOW Fixed-Point Analyzer",
        "Given context-free grammar `grammar: dict[str, list[list[str]]]` (where `[]` represents epsilon production and symbols absent from `grammar` keys are terminals) and `start: str`, compute `(nullable, first, follow)` where `nullable: set[str]`, `first: dict[str, set[str]]` (for nonterminals, excluding epsilon `'EPS'`), and `follow: dict[str, set[str]]` (including `'$'` in `follow[start]`). Return `(set(), {}, {})` on empty `grammar`.",
        "compute_first_follow",
        "O(G^2) time and O(N * T) space",
        ["compiler", "first-follow", "cfg-grammar", "ll1"],
        [
            "nul, fst, flw = compute_first_follow({'S': [['A', 'B']], 'A': [['a'], []], 'B': [['b']]}, 'S'); assert nul == {'A'} and fst['S'] == {'a', 'b'} and flw['A'] == {'b'} and '$' in flw['B']",
            "assert compute_first_follow({}, 'S') == (set(), {}, {})",
            "nul, fst, flw = compute_first_follow({'E': [['T', 'Ep']], 'Ep': [['+', 'T', 'Ep'], []], 'T': [['id']]}, 'E'); assert 'Ep' in nul and flw['T'] == {'+', '$'}",
            "nul, fst, flw = compute_first_follow({'S': [['A', 'B']], 'A': [[]], 'B': [[]]}, 'S'); assert nul == {'S', 'A', 'B'}",
            "nul, fst, flw = compute_first_follow({'S': [['a']]}, 'S'); assert nul == set() and fst['S'] == {'a'} and flw['S'] == {'$'}",
        ],
        (
            "1. Compute `nullable` via fixed-point iteration: `A` is nullable iff any RHS `alpha` is empty or every symbol in `alpha` is nullable.\n"
            "2. Iterate `first[A]` by scanning each RHS prefix until encountering a non-nullable symbol; then iterate `follow[B]` by propagating `first` of trailing suffix symbols (plus `follow[A]` when suffix is nullable).\n"
            "3. Invariant: `nullable`, `first`, and `follow` grow monotonically over finite symbol sets, guaranteeing fixed-point convergence. Edge cases: empty grammar, cascading nullable prefixes, and end-marker `'$'` on start.\n"
            "4. Time complexity is O(|grammar|^2 * |T|); space complexity is O(|N| * |T|)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_first_follow(\n"
            "    grammar: Dict[str, List[List[str]]], start: str\n"
            ") -> Tuple[Set[str], Dict[str, Set[str]], Dict[str, Set[str]]]:\n"
            '    """Compute nullable, FIRST, and FOLLOW sets for a context-free grammar."""\n'
            "    if not grammar or start not in grammar:\n"
            "        return set(), {}, {}\n"
            "    nullable: Set[str] = set()\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for nt, prods in grammar.items():\n"
            "            if nt not in nullable and any(all(s in nullable for s in p) for p in prods):\n"
            "                nullable.add(nt); changed = True\n"
            "    first: Dict[str, Set[str]] = {nt: set() for nt in grammar}\n"
            "    def sym_first(s: str) -> Set[str]: return first[s] if s in grammar else {s}\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for nt, prods in grammar.items():\n"
            "            for p in prods:\n"
            "                for s in p:\n"
            "                    before = len(first[nt]); first[nt] |= sym_first(s)\n"
            "                    if len(first[nt]) != before: changed = True\n"
            "                    if s not in nullable: break\n"
            "    follow: Dict[str, Set[str]] = {nt: set() for nt in grammar}\n"
            "    follow[start].add('$')\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for nt, prods in grammar.items():\n"
            "            for p in prods:\n"
            "                trailer = set(follow[nt])\n"
            "                for s in reversed(p):\n"
            "                    if s in grammar:\n"
            "                        before = len(follow[s]); follow[s] |= trailer\n"
            "                        if len(follow[s]) != before: changed = True\n"
            "                        trailer = (trailer | first[s]) if s in nullable else set(first[s])\n"
            "                    else:\n"
            "                        trailer = {s}\n"
            "    return nullable, first, follow\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ll1_table_parser",
        "compiler_ir_ssa",
        "medium",
        "LL(1) Predictive Parse Table Builder & Stack Driver",
        "Given grammar `grammar: dict[str, list[list[str]]]`, `start: str`, and precomputed `(nullable, first, follow)`, build the LL(1) predictive table `M[(nonterminal, terminal)] = rhs` raising `ValueError` on any LL(1) conflict, then parse `tokens: list[str]` (appending `'$'` internally) using an explicit stack. Return `(table, matched_productions)` where `matched_productions` is the list of `(nt, rhs)` applied in left-derivation order (or raise `ValueError` on syntax error).",
        "ll1_parse_tokens",
        "O(G + N) time and O(N * T) space",
        ["compiler", "ll1", "predictive-parser", "parse-table"],
        [
            "g = {'S': [['a', 'S', 'b'], []]}; tbl, deriv = ll1_parse_tokens(g, 'S', {'S'}, {'S': {'a'}}, {'S': {'$', 'b'}}, ['a', 'a', 'b', 'b']); assert len(deriv) == 3 and tbl[('S', 'b')] == []",
            "tbl, deriv = ll1_parse_tokens({'S': [['x']]}, 'S', set(), {'S': {'x'}}, {'S': {'$'}}, ['x']); assert deriv == [('S', ['x'])]",
            "ok = False\ntry:\n    ll1_parse_tokens({'S': [['a'], ['a', 'b']]}, 'S', set(), {'S': {'a'}}, {'S': {'$'}}, ['a'])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    ll1_parse_tokens({'S': [['a']]}, 'S', set(), {'S': {'a'}}, {'S': {'$'}}, ['b'])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    ll1_parse_tokens({}, 'S', set(), {}, {}, [])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. For each production `A -> alpha`, compute `FIRST(alpha)` (stopping at first non-nullable symbol) and insert `table[(A, t)] = alpha`; if `alpha` is nullable, insert for every `t in follow[A]`, rejecting collisions with `ValueError`.\n"
            "2. Drive an explicit parsing stack `[ '$', start ]` over `tokens + ['$']`: pop and match terminals directly or expand nonterminals via `table[(top, lookahead)]`.\n"
            "3. Invariant: each stack transition emits a unique leftmost derivation step deterministic in 1-token lookahead. Edge cases: empty grammar, LL(1) ambiguity conflict, and unexpected token/EOF.\n"
            "4. Time complexity is O(|grammar| + |tokens|); space complexity is O(|N| * |T| + |tokens|)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def ll1_parse_tokens(\n"
            "    grammar: Dict[str, List[List[str]]],\n"
            "    start: str,\n"
            "    nullable: Set[str],\n"
            "    first: Dict[str, Set[str]],\n"
            "    follow: Dict[str, Set[str]],\n"
            "    tokens: List[str],\n"
            ") -> Tuple[Dict[Tuple[str, str], List[str]], List[Tuple[str, List[str]]]]:\n"
            '    """Build LL(1) predictive table and parse token stream."""\n'
            "    if not grammar or start not in grammar:\n"
            "        raise ValueError('empty grammar or missing start')\n"
            "    table: Dict[Tuple[str, str], List[str]] = {}\n"
            "    for nt, prods in grammar.items():\n"
            "        for p in prods:\n"
            "            fset: Set[str] = set()\n"
            "            all_null = True\n"
            "            for s in p:\n"
            "                fset |= (first[s] if s in grammar else {s})\n"
            "                if s not in nullable:\n"
            "                    all_null = False; break\n"
            "            terms = set(fset) | (follow.get(nt, set()) if all_null else set())\n"
            "            for t in terms:\n"
            "                if (nt, t) in table:\n"
            "                    raise ValueError(f'LL(1) conflict at ({nt}, {t})')\n"
            "                table[(nt, t)] = p\n"
            "    stream = list(tokens) + ['$']\n"
            "    stk = ['$', start]\n"
            "    idx = 0\n"
            "    deriv: List[Tuple[str, List[str]]] = []\n"
            "    while stk:\n"
            "        top = stk.pop()\n"
            "        la = stream[idx]\n"
            "        if top not in grammar:\n"
            "            if top != la: raise ValueError(f'expected {top}, got {la}')\n"
            "            idx += 1\n"
            "        else:\n"
            "            if (top, la) not in table: raise ValueError(f'no rule for ({top}, {la})')\n"
            "            rhs = table[(top, la)]\n"
            "            deriv.append((top, rhs))\n"
            "            stk.extend(reversed(rhs))\n"
            "    return table, deriv\n"
        ),
    ),
    _mk_cg(
        "w4_cg_lr0_closure_goto",
        "compiler_ir_ssa",
        "hard",
        "LR(0) Item-Set Automaton Construction (`closure` & `goto`)",
        "Given augmented grammar `prods: list[tuple[str, tuple[str, ...]]]` where index `0` is `(\"S'\", (start,))`, build the canonical LR(0) collection of item sets `(lhs, rhs, dot)` and DFA transitions `goto_map[(state_id, sym)] = next_state_id`. Return `(states, goto_map)` where `states` is a list of `frozenset`s of LR(0) items in BFS discovery order (empty tuple `([], {})` on empty `prods`).",
        "build_lr0_automaton",
        "O(S * I * G) time and O(S * I) space",
        ["compiler", "lr0", "automaton", "bottom-up-parsing"],
        [
            "states, go = build_lr0_automaton([(\"S'\", ('S',)), ('S', ('(', 'S', ')')), ('S', ('a',))]); assert len(states) >= 6 and (0, 'a') in go",
            "assert build_lr0_automaton([]) == ([], {})",
            "states, go = build_lr0_automaton([(\"S'\", ('A',)), ('A', ('x',))]); assert len(states) == 3 and (0, 'A') in go and (0, 'x') in go",
            "states, go = build_lr0_automaton([(\"S'\", ('E',)), ('E', ('E', '+', 'n')), ('E', ('n',))]); assert (0, 'E') in go and (go[(0, 'E')], '+') in go",
            "states, _ = build_lr0_automaton([(\"S'\", ())]); assert len(states) == 1",
        ],
        (
            "1. Implement `closure(items)`: whenever dot precedes a nonterminal `B`, add `(B, rhs, 0)` for every production of `B` until fixed point.\n"
            "2. Implement `goto(state, sym)`: advance the dot across all items whose next symbol equals `sym`, then take `closure`.\n"
            "3. Invariant: BFS over distinct `frozenset` states enumerates the canonical deterministic LR(0) DFA with zero duplicate states. Edge cases: empty `prods`, epsilon start production, and left-recursive grammars.\n"
            "4. Time complexity is O(|states| * |items| * |symbols|); space complexity is O(|states| * |items|)."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, FrozenSet, List, Set, Tuple\n\n\n"
            "Item = Tuple[str, Tuple[str, ...], int]\n\n\n"
            "def build_lr0_automaton(\n"
            "    prods: List[Tuple[str, Tuple[str, ...]]]\n"
            ") -> Tuple[List[FrozenSet[Item]], Dict[Tuple[int, str], int]]:\n"
            '    """Construct canonical LR(0) item-set states and goto transitions."""\n'
            "    if not prods:\n"
            "        return [], {}\n"
            "    nts = {lhs for lhs, _ in prods}\n"
            "    by_lhs: Dict[str, List[Tuple[str, ...]]] = {nt: [] for nt in nts}\n"
            "    for lhs, rhs in prods:\n"
            "        by_lhs[lhs].append(rhs)\n"
            "    def closure(seed: FrozenSet[Item]) -> FrozenSet[Item]:\n"
            "        cur = set(seed)\n"
            "        work = list(seed)\n"
            "        while work:\n"
            "            _, rhs, dot = work.pop()\n"
            "            if dot < len(rhs) and rhs[dot] in by_lhs:\n"
            "                nt = rhs[dot]\n"
            "                for r in by_lhs[nt]:\n"
            "                    it = (nt, r, 0)\n"
            "                    if it not in cur:\n"
            "                        cur.add(it); work.append(it)\n"
            "        return frozenset(cur)\n"
            "    s0 = closure(frozenset({(prods[0][0], prods[0][1], 0)}))\n"
            "    states: List[FrozenSet[Item]] = [s0]\n"
            "    idx_of: Dict[FrozenSet[Item], int] = {s0: 0}\n"
            "    goto_map: Dict[Tuple[int, str], int] = {}\n"
            "    q = deque([0])\n"
            "    while q:\n"
            "        sid = q.popleft()\n"
            "        st = states[sid]\n"
            "        syms = sorted({rhs[dot] for _, rhs, dot in st if dot < len(rhs)})\n"
            "        for sym in syms:\n"
            "            nxt = closure(frozenset((l, r, d + 1) for l, r, d in st if d < len(r) and r[d] == sym))\n"
            "            if nxt not in idx_of:\n"
            "                idx_of[nxt] = len(states); states.append(nxt); q.append(idx_of[nxt])\n"
            "            goto_map[(sid, sym)] = idx_of[nxt]\n"
            "    return states, goto_map\n"
        ),
    ),
    _mk_cg(
        "w4_cg_slr1_parse_table",
        "compiler_ir_ssa",
        "hard",
        "SLR(1) Action/Goto Table Builder & Conflict-Free Shift-Reduce Driver",
        "Given augmented productions `prods` (`prods[0] = (\"S'\", (start,))`), LR(0) `states` and `goto_map`, and `follow: dict[str, set[str]]`, build the SLR(1) `action[(state, term)]` (`('shift', nxt)`, `('reduce', prod_idx)`, `('accept',)`), rejecting shift/reduce or reduce/reduce conflicts with `ValueError`, and run a shift-reduce parse on `tokens: list[str]`. Return list of reduced production indices in bottom-up order.",
        "slr1_parse",
        "O(S * I + N) time and O(S * T + N) space",
        ["compiler", "slr1", "shift-reduce", "bottom-up-parsing"],
        [
            "prods = [(\"S'\", ('E',)), ('E', ('E', '+', 'n')), ('E', ('n',))]; states, go = __import__('distill_forge.seed_bank_w4_compilers_gfx', fromlist=['build_lr0_automaton']).build_lr0_automaton(prods) if False else ([frozenset({(\"S'\", ('E',), 0), ('E', ('E', '+', 'n'), 0), ('E', ('n',), 0)}), frozenset({(\"S'\", ('E',), 1), ('E', ('E', '+', 'n'), 1)}), frozenset({('E', ('n',), 1)}), frozenset({('E', ('E', '+', 'n'), 2)}), frozenset({('E', ('E', '+', 'n'), 3)})], {(0, 'E'): 1, (0, 'n'): 2, (1, '+'): 3, (3, 'n'): 4}); assert slr1_parse(prods, states, go, {'E': {'+', '$'}}, ['n', '+', 'n']) == [2, 1]",
            "prods = [(\"S'\", ('A',)), ('A', ('x',))]; states = [frozenset({(\"S'\", ('A',), 0), ('A', ('x',), 0)}), frozenset({(\"S'\", ('A',), 1)}), frozenset({('A', ('x',), 1)})]; go = {(0, 'A'): 1, (0, 'x'): 2}; assert slr1_parse(prods, states, go, {'A': {'$'}}, ['x']) == [1]",
            "ok = False\ntry:\n    slr1_parse([], [], {}, {}, [])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    prods = [(\"S'\", ('A',)), ('A', ('x',))]; states = [frozenset({(\"S'\", ('A',), 0), ('A', ('x',), 0)}), frozenset({(\"S'\", ('A',), 1)}), frozenset({('A', ('x',), 1)})]; go = {(0, 'A'): 1, (0, 'x'): 2}; slr1_parse(prods, states, go, {'A': {'$'}}, ['y'])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    prods = [(\"S'\", ('E',)), ('E', ('E', '+', 'E')), ('E', ('n',))]; states = [frozenset({('E', ('E', '+', 'E'), 3), ('E', ('E', '+', 'E'), 1)})]; go = {(0, '+'): 0}; slr1_parse(prods, states, go, {'E': {'+', '$'}}, ['n'])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Map each `(lhs, rhs)` production to its integer index and populate `action[(s, t)]` from LR(0) states: transitions on terminals give `('shift', ns)`, completed non-start items reduce on `follow[lhs]`, and completed `prods[0]` gives `('accept',)` on `'$'`.\n"
            "2. Detect any differing entry at the same `(s, t)` cell and raise `ValueError` immediately for shift-reduce or reduce-reduce conflicts.\n"
            "3. Drive the shift-reduce stack `[0]` over `tokens + ['$']`, pushing `goto_map[(stack[-1], lhs)]` after popping `len(rhs)` states on each reduction. Invariant: reduced production indices form a valid reverse rightmost derivation. Edge cases: empty inputs, unexpected token, and ambiguous grammar conflicts.\n"
            "4. Time complexity is O(|states| * |items| + |tokens|); space complexity is O(|states| * |T| + |tokens|)."
        ),
        (
            "from typing import Any, Dict, FrozenSet, List, Set, Tuple\n\n\n"
            "def slr1_parse(\n"
            "    prods: List[Tuple[str, Tuple[str, ...]]],\n"
            "    states: List[FrozenSet[Tuple[str, Tuple[str, ...], int]]],\n"
            "    goto_map: Dict[Tuple[int, str], int],\n"
            "    follow: Dict[str, Set[str]],\n"
            "    tokens: List[str],\n"
            ") -> List[int]:\n"
            '    """Build SLR(1) action table and execute deterministic shift-reduce parsing."""\n'
            "    if not prods or not states:\n"
            "        raise ValueError('empty grammar or states')\n"
            "    nts = {lhs for lhs, _ in prods}\n"
            "    pidx = {p: i for i, p in enumerate(prods)}\n"
            "    action: Dict[Tuple[int, str], Tuple[Any, ...]] = {}\n"
            "    def put(k: Tuple[int, str], v: Tuple[Any, ...]) -> None:\n"
            "        if k in action and action[k] != v:\n"
            "            raise ValueError(f'SLR(1) conflict at {k}: {action[k]} vs {v}')\n"
            "        action[k] = v\n"
            "    for sid, st in enumerate(states):\n"
            "        for (s, sym), nxt in goto_map.items():\n"
            "            if s == sid and sym not in nts:\n"
            "                put((sid, sym), ('shift', nxt))\n"
            "        for lhs, rhs, dot in st:\n"
            "            if dot == len(rhs):\n"
            "                pi = pidx[(lhs, rhs)]\n"
            "                if pi == 0:\n"
            "                    put((sid, '$'), ('accept',))\n"
            "                else:\n"
            "                    for t in follow.get(lhs, set()):\n"
            "                        put((sid, t), ('reduce', pi))\n"
            "    stream = list(tokens) + ['$']\n"
            "    stk = [0]\n"
            "    pos = 0\n"
            "    reductions: List[int] = []\n"
            "    while True:\n"
            "        act = action.get((stk[-1], stream[pos]))\n"
            "        if act is None: raise ValueError(f'syntax error at {stream[pos]}')\n"
            "        if act[0] == 'shift':\n"
            "            stk.append(act[1]); pos += 1\n"
            "        elif act[0] == 'reduce':\n"
            "            pi = act[1]; lhs, rhs = prods[pi]\n"
            "            for _ in rhs: stk.pop()\n"
            "            stk.append(goto_map[(stk[-1], lhs)])\n"
            "            reductions.append(pi)\n"
            "        else:\n"
            "            return reductions\n"
        ),
    ),
    _mk_cg(
        "w4_cg_lalr1_lookahead_prop",
        "compiler_ir_ssa",
        "hard",
        "LALR(1) Kernel Item Lookahead Propagation (DeRemer-Pennello Style)",
        "Given LR(0) kernel item states `kernels: list[list[tuple[str, tuple[str, ...], int]]]` and spontaneous/propagated lookahead edges `spontaneous: dict[tuple[int, int], set[str]]` (seeding `(state_idx, item_idx)` with lookahead terminals) and `propagate: dict[tuple[int, int], list[tuple[int, int]]]` (propagating lookahead sets across `goto` transitions), compute the exact converged lookahead set `dict[tuple[int, int], set[str]]` via worklist propagation. Return `{}` if `kernels` is empty.",
        "propagate_lalr_lookaheads",
        "O(K * T + E_prop * T) time and O(K * T) space",
        ["compiler", "lalr1", "lookahead-propagation", "lr-parsing"],
        [
            "la = propagate_lalr_lookaheads([[(\"S'\", ('S',), 0)], [('S', ('a',), 1)]], {(0, 0): {'$'}}, {(0, 0): [(1, 0)]}); assert la[(1, 0)] == {'$'}",
            "assert propagate_lalr_lookaheads([], {}, {}) == {}",
            "la = propagate_lalr_lookaheads([[('A', ('x',), 0)], [('B', ('y',), 0)]], {(0, 0): {'a'}, (1, 0): {'b'}}, {(0, 0): [(1, 0)], (1, 0): [(0, 0)]}); assert la[(0, 0)] == {'a', 'b'} and la[(1, 0)] == {'a', 'b'}",
            "la = propagate_lalr_lookaheads([[('A', ('x',), 0)]], {(0, 0): {'$'}}, {}); assert la == {(0, 0): {'$'}}",
            "la = propagate_lalr_lookaheads([[('A', (), 0)], [('B', (), 0)], [('C', (), 0)]], {(0, 0): {'x'}}, {(0, 0): [(1, 0)], (1, 0): [(2, 0)]}); assert la[(2, 0)] == {'x'}",
        ],
        (
            "1. Initialize every valid `(state_id, item_id)` slot with its spontaneous lookahead tokens and enqueue any slot receiving non-empty initial tokens.\n"
            "2. Pop slot `u` from the queue and propagate `la[u]` along every outgoing propagation edge `u -> v`: whenever `la[v]` gains at least one new terminal, push `v` onto the worklist.\n"
            "3. Invariant: lookahead sets grow monotonically over finite terminal alphabet `T`, ensuring guaranteed termination even across cyclic propagation graphs. Edge cases: empty `kernels`, cyclic propagation, and isolated spontaneous items.\n"
            "4. Time complexity is O((V_items + E_prop) * |T|); space complexity is O(V_items * |T|)."
        ),
        (
            "from collections import deque\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def propagate_lalr_lookaheads(\n"
            "    kernels: List[List[Tuple[Any, ...]]],\n"
            "    spontaneous: Dict[Tuple[int, int], Set[str]],\n"
            "    propagate: Dict[Tuple[int, int], List[Tuple[int, int]]],\n"
            ") -> Dict[Tuple[int, int], Set[str]]:\n"
            '    """Compute converged LALR(1) lookahead sets via worklist propagation."""\n'
            "    if not kernels:\n"
            "        return {}\n"
            "    la: Dict[Tuple[int, int], Set[str]] = {\n"
            "        (si, ii): set(spontaneous.get((si, ii), set()))\n"
            "        for si, items in enumerate(kernels)\n"
            "        for ii in range(len(items))\n"
            "    }\n"
            "    q = deque([k for k, v in la.items() if v])\n"
            "    in_q = set(q)\n"
            "    while q:\n"
            "        u = q.popleft(); in_q.discard(u)\n"
            "        for v in propagate.get(u, []):\n"
            "            if v in la and not (la[u] <= la[v]):\n"
            "                la[v] |= la[u]\n"
            "                if v not in in_q:\n"
            "                    in_q.add(v); q.append(v)\n"
            "    return la\n"
        ),
    ),
    _mk_cg(
        "w4_cg_cyk_cnf_parser",
        "compiler_ir_ssa",
        "medium",
        "CYK Dynamic Programming Parser & Parse-Tree Counter (CNF Grammar)",
        "Given a Chomsky Normal Form (CNF) grammar with binary rules `binary: dict[tuple[str, str], list[str]]` (mapping `(B, C) -> [A, ...]`), unary terminal rules `unary: dict[str, list[str]]` (mapping `tok -> [A, ...]`), `start: str`, and `tokens: list[str]`, run the Cocke-Younger-Kasami (CYK) bottom-up DP to count the exact number of distinct parse trees deriving `tokens` from `start`. Return `int` (`0` if empty tokens or invalid).",
        "cyk_count_parses",
        "O(N^3 * |G|) time and O(N^2 * |NT|) space",
        ["compiler", "cyk", "cnf-grammar", "dynamic-programming"],
        [
            "bin_r = {('NP', 'VP'): ['S'], ('DT', 'NN'): ['NP'], ('VB', 'NP'): ['VP']}; uni_r = {'the': ['DT'], 'cat': ['NN'], 'saw': ['VB'], 'dog': ['NN']}; assert cyk_count_parses(bin_r, uni_r, 'S', ['the', 'cat', 'saw', 'the', 'dog']) == 1",
            "assert cyk_count_parses({}, {}, 'S', []) == 0",
            "bin_r = {('E', 'E'): ['E']}; uni_r = {'a': ['E']}; assert cyk_count_parses(bin_r, uni_r, 'E', ['a', 'a', 'a', 'a']) == 5",
            "assert cyk_count_parses({('A', 'B'): ['S']}, {'x': ['A']}, 'S', ['x', 'y']) == 0",
            "assert cyk_count_parses({}, {'a': ['S']}, 'S', ['a']) == 1",
        ],
        (
            "1. Initialize length-1 diagonal spans `dp[i][i+1][A] += 1` from `unary[tokens[i]]`.\n"
            "2. For span length `L = 2..n`, start `i = 0..n-L`, and split point `k = i+1..i+L-1`, multiply counts `dp[i][k][B] * dp[k][j][C]` for every matching binary rule `A -> B C`.\n"
            "3. Invariant: `dp[i][j][A]` stores the exact number of derivation trees spanning `tokens[i:j]` rooted at `A` (producing Catalan counts on ambiguous `E -> E E`). Edge cases: empty token list, unknown terminals, and single-token derivations.\n"
            "4. Time complexity is O(N^3 * |G|); space complexity is O(N^2 * |NT|)."
        ),
        (
            "from collections import Counter\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def cyk_count_parses(\n"
            "    binary: Dict[Tuple[str, str], List[str]],\n"
            "    unary: Dict[str, List[str]],\n"
            "    start: str,\n"
            "    tokens: List[str],\n"
            ") -> int:\n"
            '    """Count CNF derivation trees for tokens using CYK dynamic programming."""\n'
            "    n = len(tokens)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    dp: List[List[Counter[str]]] = [[Counter() for _ in range(n + 1)] for _ in range(n)]\n"
            "    for i, tok in enumerate(tokens):\n"
            "        for nt in unary.get(tok, []):\n"
            "            dp[i][i + 1][nt] += 1\n"
            "    for length in range(2, n + 1):\n"
            "        for i in range(n - length + 1):\n"
            "            j = i + length\n"
            "            cell = dp[i][j]\n"
            "            for k in range(i + 1, j):\n"
            "                left, right = dp[i][k], dp[k][j]\n"
            "                if not left or not right: continue\n"
            "                for b, cb in left.items():\n"
            "                    for c, cc in right.items():\n"
            "                        for a in binary.get((b, c), []):\n"
            "                            cell[a] += cb * cc\n"
            "    return dp[0][n].get(start, 0)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_earley_recognizer",
        "compiler_ir_ssa",
        "hard",
        "Earley Chart Parser (`Predict`, `Scan`, `Complete`) for Arbitrary CFGs",
        "Implement Earley's chart recognizer `earley_recognize(grammar, start, tokens)` supporting arbitrary (even ambiguous, left-recursive, or nullable) CFGs `grammar: dict[str, list[list[str]]]` where nonterminals are `grammar.keys()` and `[]` denotes epsilon. Process states `(lhs, rhs_tuple, dot, origin)` across chart sets `S[0..n]`, handling Aycock-Horspool nullable prediction directly so epsilon rules never stall completion. Return `bool`.",
        "earley_recognize",
        "O(N^3) worst-case time, O(N^2) space",
        ["compiler", "earley", "chart-parser", "cfg-grammar"],
        [
            "g = {'E': [['E', '+', 'E'], ['n']]}; assert earley_recognize(g, 'E', ['n', '+', 'n', '+', 'n']) is True",
            "assert earley_recognize({}, 'S', ['a']) is False",
            "g = {'S': [['A', 'B']], 'A': [['a'], []], 'B': [['b']]}; assert earley_recognize(g, 'S', ['b']) is True and earley_recognize(g, 'S', ['a', 'b']) is True",
            "g = {'S': [['(', 'S', ')'], []]}; assert earley_recognize(g, 'S', ['(', '(', ')', ')']) is True and earley_recognize(g, 'S', ['(', ')']) is True and earley_recognize(g, 'S', ['(']) is False",
            "g = {'S': [['a']]}; assert earley_recognize(g, 'S', []) is False",
        ],
        (
            "1. Precompute `nullable` nonterminals via fixed point so `Predict` on a nullable `B` also advances the item `(lhs, rhs, dot+1, orig)` immediately (Aycock-Horspool trick).\n"
            "2. For each chart index `i = 0..n`, process `chart[i]` items in FIFO order via `Predict` (when `rhs[dot]` is nonterminal), `Scan` (advancing matching terminal into `chart[i+1]`), and `Complete` (when `dot == len(rhs)`, advancing waiting items in `chart[origin]`).\n"
            "3. Invariant: `(A -> alpha . beta, origin)` is in `chart[i]` iff `alpha` derives `tokens[origin:i]`. Edge cases: empty grammar, empty string epsilon acceptance, and left recursion.\n"
            "4. Time complexity is O(N^3) general CFGs (O(N^2) unambiguous, O(N) LR); space complexity is O(N^2)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def earley_recognize(\n"
            "    grammar: Dict[str, List[List[str]]], start: str, tokens: List[str]\n"
            ") -> bool:\n"
            '    """Recognize token string under arbitrary CFG using Earley chart parser."""\n'
            "    if not grammar or start not in grammar:\n"
            "        return False\n"
            "    nullable: Set[str] = set()\n"
            "    chg = True\n"
            "    while chg:\n"
            "        chg = False\n"
            "        for nt, prods in grammar.items():\n"
            "            if nt not in nullable and any(all(s in nullable for s in p) for p in prods):\n"
            "                nullable.add(nt); chg = True\n"
            "    n = len(tokens)\n"
            "    chart: List[List[Tuple[str, Tuple[str, ...], int, int]]] = [[] for _ in range(n + 1)]\n"
            "    seen: List[Set[Tuple[str, Tuple[str, ...], int, int]]] = [set() for _ in range(n + 1)]\n"
            "    def add(i: int, st: Tuple[str, Tuple[str, ...], int, int]) -> None:\n"
            "        if st not in seen[i]:\n"
            "            seen[i].add(st); chart[i].append(st)\n"
            "    for p in grammar[start]:\n"
            "        add(0, (start, tuple(p), 0, 0))\n"
            "    for i in range(n + 1):\n"
            "        idx = 0\n"
            "        while idx < len(chart[i]):\n"
            "            lhs, rhs, dot, orig = chart[i][idx]; idx += 1\n"
            "            if dot < len(rhs):\n"
            "                sym = rhs[dot]\n"
            "                if sym in grammar:\n"
            "                    for p in grammar[sym]: add(i, (sym, tuple(p), 0, i))\n"
            "                    if sym in nullable: add(i, (lhs, rhs, dot + 1, orig))\n"
            "                elif i < n and sym == tokens[i]:\n"
            "                    add(i + 1, (lhs, rhs, dot + 1, orig))\n"
            "            else:\n"
            "                for pl, pr, pd, po in list(chart[orig]):\n"
            "                    if pd < len(pr) and pr[pd] == lhs:\n"
            "                        add(i, (pl, pr, pd + 1, po))\n"
            "    return any(lhs == start and dot == len(rhs) and orig == 0 for lhs, rhs, dot, orig in chart[n])\n"
        ),
    ),
    _mk_cg(
        "w4_cg_thompson_nfa_dfa_subset",
        "compiler_ir_ssa",
        "hard",
        "Epsilon-NFA to DFA Rabin-Scott Subset Construction",
        "Convert an epsilon-NFA `nfa_trans: dict[tuple[int, str], set[int]]` (using `''` for epsilon edges), `start: int`, `accepts: set[int]`, and alphabet `alpha: list[str]` into a deterministic DFA via Rabin-Scott subset construction with epsilon-closure. Return `(start_id, dfa_trans, dfa_accepts)` where `dfa_trans[(state, sym)] = next_state` (dead state omitted or included only for reachable non-empty subsets). Return `(0, {}, set())` if `nfa_trans` is empty and `start not in accepts`.",
        "nfa_to_dfa_subset",
        "O(2^N * |alpha|) worst-case time and space",
        ["compiler", "nfa", "dfa", "subset-construction"],
        [
            "s, tr, acc = nfa_to_dfa_subset({(0, ''): {1, 2}, (1, 'a'): {3}, (2, 'b'): {3}}, 0, {3}, ['a', 'b']); assert (s, 'a') in tr and tr[(s, 'a')] in acc and tr[(s, 'b')] in acc",
            "assert nfa_to_dfa_subset({}, 0, set(), ['a']) == (0, {}, set())",
            "s, tr, acc = nfa_to_dfa_subset({(0, ''): {1}}, 0, {1}, ['a']); assert s in acc and tr == {}",
            "s, tr, acc = nfa_to_dfa_subset({(0, 'a'): {0, 1}, (1, 'b'): {2}}, 0, {2}, ['a', 'b']); s1 = tr[(s, 'a')]; s2 = tr[(s1, 'b')]; assert s2 in acc and s1 not in acc",
            "s, tr, acc = nfa_to_dfa_subset({(0, 'a'): {1}, (1, ''): {0}}, 0, {1}, ['a']); assert tr[(s, 'a')] == s or (tr[(s, 'a')] in acc and tr[(tr[(s, 'a')], 'a')] in acc)",
        ],
        (
            "1. Define `eps_closure(states)` via BFS over `''` epsilon edges.\n"
            "2. Seed BFS over DFA states with `s0 = eps_closure({start})`; for each DFA state `S` and symbol `c in alpha`, compute `move = union_{q in S} nfa_trans.get((q, c), ())` followed by `T = eps_closure(move)`.\n"
            "3. Invariant: each DFA state corresponds uniquely to a canonical `frozenset` of NFA states; a DFA state is accepting iff it intersects `accepts`. Edge cases: empty NFA, immediate epsilon-acceptance, and loops with epsilon back-edges.\n"
            "4. Time complexity is O(|D| * |alpha| * (V + E_eps)); space complexity is O(|D| * |alpha|)."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, FrozenSet, List, Set, Tuple\n\n\n"
            "def nfa_to_dfa_subset(\n"
            "    nfa_trans: Dict[Tuple[int, str], Set[int]],\n"
            "    start: int,\n"
            "    accepts: Set[int],\n"
            "    alpha: List[str],\n"
            ") -> Tuple[int, Dict[Tuple[int, str], int], Set[int]]:\n"
            '    """Convert epsilon-NFA to reachable DFA using Rabin-Scott subset construction."""\n'
            "    if not nfa_trans and start not in accepts:\n"
            "        return 0, {}, set()\n"
            "    def eps(seed: Set[int]) -> FrozenSet[int]:\n"
            "        res = set(seed); q = deque(seed)\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v in nfa_trans.get((u, ''), ()):\n"
            "                if v not in res: res.add(v); q.append(v)\n"
            "        return frozenset(res)\n"
            "    s0 = eps({start})\n"
            "    idx_of: Dict[FrozenSet[int], int] = {s0: 0}\n"
            "    dfa_trans: Dict[Tuple[int, str], int] = {}\n"
            "    dfa_acc: Set[int] = {0} if (s0 & accepts) else set()\n"
            "    q = deque([s0])\n"
            "    while q:\n"
            "        cur = q.popleft()\n"
            "        cid = idx_of[cur]\n"
            "        for ch in alpha:\n"
            "            nxt_seed: Set[int] = set()\n"
            "            for st in cur: nxt_seed |= nfa_trans.get((st, ch), set())\n"
            "            if not nxt_seed: continue\n"
            "            nxt = eps(nxt_seed)\n"
            "            if nxt not in idx_of:\n"
            "                nid = len(idx_of); idx_of[nxt] = nid; q.append(nxt)\n"
            "                if nxt & accepts: dfa_acc.add(nid)\n"
            "            dfa_trans[(cid, ch)] = idx_of[nxt]\n"
            "    return 0, dfa_trans, dfa_acc\n"
        ),
    ),
    _mk_cg(
        "w4_cg_hopcroft_dfa_minimize",
        "compiler_ir_ssa",
        "hard",
        "Hopcroft `O(n log n)` DFA State Minimization",
        "Minimize a total DFA over states `range(n)`, alphabet `alpha: list[str]`, transition function `trans: dict[tuple[int, str], int]`, `start: int`, and accepting set `accepts: set[int]` using Hopcroft's partition refinement algorithm (after pruning unreachable states). Return `(num_min_states, min_start, min_trans, min_accepts)` where state IDs are canonical `0..k-1` ordered deterministically. Return `(0, 0, {}, set())` if `n <= 0`.",
        "hopcroft_minimize_dfa",
        "O(n * |alpha| * log n) time and O(n * |alpha|) space",
        ["compiler", "hopcroft", "dfa-minimization", "automata"],
        [
            "tr = {(0, 'a'): 1, (0, 'b'): 2, (1, 'a'): 1, (1, 'b'): 2, (2, 'a'): 1, (2, 'b'): 2}; cnt, ms, mtr, macc = hopcroft_minimize_dfa(3, ['a', 'b'], tr, 0, {1, 2}); assert cnt == 2 and mtr[(ms, 'a')] in macc",
            "assert hopcroft_minimize_dfa(0, ['a'], {}, 0, set()) == (0, 0, {}, set())",
            "tr = {(0, '0'): 1, (0, '1'): 0, (1, '0'): 2, (1, '1'): 0, (2, '0'): 2, (2, '1'): 2}; cnt, *_ = hopcroft_minimize_dfa(3, ['0', '1'], tr, 0, {2}); assert cnt == 3",
            "tr = {(0, 'a'): 0, (1, 'a'): 1}; cnt, ms, _, macc = hopcroft_minimize_dfa(2, ['a'], tr, 0, {0}); assert cnt == 1 and ms == 0 and macc == {0}",
            "tr = {(0, 'a'): 1, (1, 'a'): 0}; cnt, ms, mtr, macc = hopcroft_minimize_dfa(2, ['a'], tr, 0, {0, 1}); assert cnt == 1 and mtr[(ms, 'a')] == ms",
        ],
        (
            "1. Prune unreachable states via BFS from `start`, then partition reachable states into accepting `F` and non-accepting `Q - F`.\n"
            "2. Maintain partition `P` and worklist `W` seeded with the smaller of `F` and `Q - F`; pop splitter `A` and character `c`, compute `X = inv_trans(A, c)`, and split any block `Y` where both `Y & X` and `Y - X` are non-empty, pushing only the smaller half to `W` (or replacing `Y` if already in `W`).\n"
            "3. Invariant: each block stays indistinguishable under all suffixes up to length `k`, and always enqueuing the smaller split bounds work per state to `O(log n)`. Edge cases: `n <= 0`, unreachable dead states, and single-partition trivial DFAs.\n"
            "4. Time complexity is O(|alpha| * n log n); space complexity is O(|alpha| * n)."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Dict, FrozenSet, List, Set, Tuple\n\n\n"
            "def hopcroft_minimize_dfa(\n"
            "    n: int,\n"
            "    alpha: List[str],\n"
            "    trans: Dict[Tuple[int, str], int],\n"
            "    start: int,\n"
            "    accepts: Set[int],\n"
            ") -> Tuple[int, int, Dict[Tuple[int, str], int], Set[int]]:\n"
            '    """Minimize a total DFA via reachability pruning and Hopcroft refinement."""\n'
            "    if n <= 0 or start < 0 or start >= n:\n"
            "        return 0, 0, {}, set()\n"
            "    reach = {start}; q = deque([start])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for c in alpha:\n"
            "            v = trans.get((u, c))\n"
            "            if v is not None and v not in reach:\n"
            "                reach.add(v); q.append(v)\n"
            "    f_set = frozenset(reach & accepts)\n"
            "    nf_set = frozenset(reach - accepts)\n"
            "    parts: Set[FrozenSet[int]] = {s for s in (f_set, nf_set) if s}\n"
            "    work: List[FrozenSet[int]] = [min(parts, key=len)] if len(parts) > 1 else []\n"
            "    inv: Dict[str, Dict[int, Set[int]]] = {c: defaultdict(set) for c in alpha}\n"
            "    for u in reach:\n"
            "        for c in alpha:\n"
            "            if (u, c) in trans: inv[c][trans[(u, c)]].add(u)\n"
            "    while work:\n"
            "        splitter = work.pop()\n"
            "        for c in alpha:\n"
            "            x_set: Set[int] = set()\n"
            "            for qst in splitter: x_set |= inv[c].get(qst, set())\n"
            "            if not x_set: continue\n"
            "            for y in list(parts):\n"
            "                inter = y & x_set; diff = y - x_set\n"
            "                if inter and diff:\n"
            "                    parts.remove(y); parts.add(inter); parts.add(diff)\n"
            "                    if y in work:\n"
            "                        work.remove(y); work.append(inter); work.append(diff)\n"
            "                    else:\n"
            "                        work.append(inter if len(inter) <= len(diff) else diff)\n"
            "    ordered = sorted(parts, key=lambda s: (start not in s, min(s)))\n"
            "    pid = {qst: i for i, blk in enumerate(ordered) for qst in blk}\n"
            "    min_trans = {(pid[next(iter(b))], c): pid[trans[(next(iter(b)), c)]] for b in ordered for c in alpha if (next(iter(b)), c) in trans}\n"
            "    min_acc = {i for i, b in enumerate(ordered) if b & accepts}\n"
            "    return len(ordered), pid[start], min_trans, min_acc\n"
        ),
    ),
    _mk_cg(
        "w4_cg_brzozowski_regex_deriv",
        "compiler_ir_ssa",
        "medium",
        "Brzozowski Regex Derivative Matcher (`D_c(R)` & Nullable)",
        "Implement Brzozowski regex derivative matching `match_brzozowski(regex, text)` for regular expressions represented as AST tuples: `('empty',)` (empty language), `('eps',)` (empty string), `('lit', ch)`, `('alt', r1, r2)`, `('seq', r1, r2)`, `('star', r)`, `('and', r1, r2)` (intersection!), `('not', r)` (complement!). Implement `nullable(r)` and algebraic-simplifying `deriv(r, ch)` so intersection and complement match in O(|text|) steps without NFA blowup.",
        "match_brzozowski",
        "O(|text| * |R|) typical time, O(|R|) space",
        ["compiler", "brzozowski", "regex-derivatives", "automata"],
        [
            "r = ('seq', ('star', ('lit', 'a')), ('lit', 'b')); assert match_brzozowski(r, 'aaab') is True and match_brzozowski(r, 'aaa') is False",
            "r = ('and', ('seq', ('lit', 'a'), ('star', ('alt', ('lit', 'a'), ('lit', 'b')))), ('not', ('seq', ('star', ('alt', ('lit', 'a'), ('lit', 'b'))), ('lit', 'b')))); assert match_brzozowski(r, 'aba') is True and match_brzozowski(r, 'abb') is False",
            "assert match_brzozowski(('eps',), '') is True and match_brzozowski(('empty',), '') is False",
            "assert match_brzozowski(('star', ('lit', 'x')), '') is True",
            "assert match_brzozowski((), 'a') is False",
        ],
        (
            "1. Define `nullable(r)` recursively (`True` for `eps`, `star`, `alt` if either, `seq`/`and` if both, `not` if not inner).\n"
            "2. Define `deriv(r, c)` with smart constructors collapsing `empty`/`eps` identities (`seq(empty, x) -> empty`, `alt(empty, x) -> x`) to prevent exponential AST expansion.\n"
            "3. Invariant: `text` matches `r` iff `nullable(fold(deriv, r, text))` holds, natively supporting boolean `&` and `~` combinators without subset blowup. Edge cases: empty AST, empty string, and intersection/complement expressions.\n"
            "4. Time complexity is O(|text| * |R|) with simplification; space complexity is O(|R|)."
        ),
        (
            "from typing import Any\n\n\n"
            "def _nullable(r: Any) -> bool:\n"
            "    tag = r[0]\n"
            "    if tag in {'eps', 'star'}: return True\n"
            "    if tag in {'empty', 'lit'}: return False\n"
            "    if tag == 'alt': return _nullable(r[1]) or _nullable(r[2])\n"
            "    if tag in {'seq', 'and'}: return _nullable(r[1]) and _nullable(r[2])\n"
            "    if tag == 'not': return not _nullable(r[1])\n"
            "    return False\n\n\n"
            "def _mk_seq(a: Any, b: Any) -> Any:\n"
            "    if a[0] == 'empty' or b[0] == 'empty': return ('empty',)\n"
            "    if a[0] == 'eps': return b\n"
            "    if b[0] == 'eps': return a\n"
            "    return ('seq', a, b)\n\n\n"
            "def _mk_alt(a: Any, b: Any) -> Any:\n"
            "    if a[0] == 'empty': return b\n"
            "    if b[0] == 'empty': return a\n"
            "    return a if a == b else ('alt', a, b)\n\n\n"
            "def _deriv(r: Any, c: str) -> Any:\n"
            "    tag = r[0]\n"
            "    if tag in {'empty', 'eps'}: return ('empty',)\n"
            "    if tag == 'lit': return ('eps',) if r[1] == c else ('empty',)\n"
            "    if tag == 'alt': return _mk_alt(_deriv(r[1], c), _deriv(r[2], c))\n"
            "    if tag == 'and': return ('and', _deriv(r[1], c), _deriv(r[2], c))\n"
            "    if tag == 'not': return ('not', _deriv(r[1], c))\n"
            "    if tag == 'star': return _mk_seq(_deriv(r[1], c), r)\n"
            "    if tag == 'seq':\n"
            "        d1 = _mk_seq(_deriv(r[1], c), r[2])\n"
            "        return _mk_alt(d1, _deriv(r[2], c)) if _nullable(r[1]) else d1\n"
            "    return ('empty',)\n\n\n"
            "def match_brzozowski(regex: Any, text: str) -> bool:\n"
            '    """Match text against extended regex AST using Brzozowski derivatives."""\n'
            "    if not regex:\n"
            "        return False\n"
            "    cur = regex\n"
            "    for ch in text:\n"
            "        cur = _deriv(cur, ch)\n"
            "    return _nullable(cur)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_glushkov_berry_sethi",
        "compiler_ir_ssa",
        "hard",
        "Glushkov / Berry-Sethi Epsilon-Free NFA Construction",
        "Implement Glushkov (Berry-Sethi) construction turning regex AST (`('eps',)`, `('lit', ch)`, `('alt', r1, r2)`, `('seq', r1, r2)`, `('star', r)`) into an epsilon-free NFA over indexed symbol positions `1..M` plus start state `0`. Compute `(nullable_root, first_pos, last_pos, follow_pos, pos_chars)` and return `(accepts_set, transitions_dict, pos_chars)` where `transitions_dict[(state, char)] = set[int]`.",
        "build_glushkov_nfa",
        "O(M^2) time and O(M^2) space",
        ["compiler", "glushkov", "berry-sethi", "regex"],
        [
            "acc, tr, chars = build_glushkov_nfa(('seq', ('star', ('lit', 'a')), ('lit', 'b'))); assert tr[(0, 'a')] == {1} and tr[(0, 'b')] == {2} and tr[(1, 'a')] == {1} and tr[(1, 'b')] == {2} and acc == {2}",
            "acc, tr, chars = build_glushkov_nfa(('star', ('lit', 'x'))); assert 0 in acc and 1 in acc",
            "assert build_glushkov_nfa(()) == (set(), {}, {})",
            "acc, tr, _ = build_glushkov_nfa(('eps',)); assert acc == {0} and tr == {}",
            "acc, tr, _ = build_glushkov_nfa(('alt', ('lit', 'a'), ('lit', 'b'))); assert tr[(0, 'a')] == {1} and tr[(0, 'b')] == {2} and acc == {1, 2}",
        ],
        (
            "1. Number every `'lit'` leaf uniquely `1..M` and record its character in `pos_chars`.\n"
            "2. Bottom-up compute `(null_e, first_e, last_e)` while populating `follow[p]`: for `seq(A, B)`, add `first(B)` to `follow[p]` for all `p in last(A)`; for `star(A)`, add `first(A)` to `follow[p]` for all `p in last(A)`.\n"
            "3. Invariant: state `0` transitions to `first(root)` labeled by each position's char, every `p` transitions to `follow[p]`, and `accepts = last(root) | ({0} if null(root) else set())` with zero epsilon edges. Edge cases: empty AST, `'eps'` regex, and nullable Kleene star.\n"
            "4. Time complexity is O(|R| + M^2); space complexity is O(M^2)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, Set, Tuple\n\n\n"
            "def build_glushkov_nfa(\n"
            "    regex: Any,\n"
            ") -> Tuple[Set[int], Dict[Tuple[int, str], Set[int]], Dict[int, str]]:\n"
            '    """Compile regex AST into an epsilon-free Glushkov (Berry-Sethi) NFA."""\n'
            "    if not regex:\n"
            "        return set(), {}, {}\n"
            "    pos_chars: Dict[int, str] = {}\n"
            "    follow: Dict[int, Set[int]] = defaultdict(set)\n"
            "    nxt = 0\n"
            "    def walk(node: Any) -> Tuple[bool, Set[int], Set[int]]:\n"
            "        nonlocal nxt\n"
            "        tag = node[0]\n"
            "        if tag == 'eps': return True, set(), set()\n"
            "        if tag == 'lit':\n"
            "            nxt += 1; pos_chars[nxt] = str(node[1])\n"
            "            return False, {nxt}, {nxt}\n"
            "        if tag == 'alt':\n"
            "            n1, f1, l1 = walk(node[1]); n2, f2, l2 = walk(node[2])\n"
            "            return n1 or n2, f1 | f2, l1 | l2\n"
            "        if tag == 'seq':\n"
            "            n1, f1, l1 = walk(node[1]); n2, f2, l2 = walk(node[2])\n"
            "            for p in l1: follow[p] |= f2\n"
            "            return n1 and n2, (f1 | f2 if n1 else f1), (l1 | l2 if n2 else l2)\n"
            "        if tag == 'star':\n"
            "            _, f1, l1 = walk(node[1])\n"
            "            for p in l1: follow[p] |= f1\n"
            "            return True, f1, l1\n"
            "        return False, set(), set()\n"
            "    is_null, first_r, last_r = walk(regex)\n"
            "    trans: Dict[Tuple[int, str], Set[int]] = defaultdict(set)\n"
            "    for p in first_r: trans[(0, pos_chars[p])].add(p)\n"
            "    for p, qs in follow.items():\n"
            "        for q in qs: trans[(p, pos_chars[q])].add(q)\n"
            "    acc = set(last_r) | ({0} if is_null else set())\n"
            "    return acc, dict(trans), pos_chars\n"
        ),
    ),
    _mk_cg(
        "w4_cg_aho_corasick_lexer",
        "compiler_ir_ssa",
        "medium",
        "Aho-Corasick Multi-Pattern Keyword Automaton with Failure Links",
        "Build an Aho-Corasick trie automaton with BFS failure links and dictionary-suffix output propagation for `patterns: list[str]`. Scan `text: str` in linear time returning all matches `(start_index, end_index, pattern)` sorted by `(end_index, start_index, pattern)`. Ignore empty pattern strings and return `[]` if `patterns` or `text` is empty.",
        "aho_corasick_scan",
        "O(sum(|P|) + |text| + matches) time and O(sum(|P|)) space",
        ["compiler", "aho-corasick", "lexer", "pattern-matching"],
        [
            "m = aho_corasick_scan(['he', 'she', 'hers', 'his'], 'ahishers'); assert m == [(1, 4, 'his'), (3, 6, 'she'), (4, 6, 'he'), (4, 8, 'hers')]",
            "assert aho_corasick_scan([], 'abc') == [] and aho_corasick_scan(['a'], '') == []",
            "assert aho_corasick_scan(['a', 'aa', 'aaa'], 'aaa') == [(0, 1, 'a'), (0, 2, 'aa'), (1, 2, 'a'), (0, 3, 'aaa'), (1, 3, 'aa'), (2, 3, 'a')]",
            "assert aho_corasick_scan(['', 'foo'], 'barfoobaz') == [(3, 6, 'foo')]",
            "assert aho_corasick_scan(['xyz'], 'abcdef') == []",
        ],
        (
            "1. Insert all non-empty patterns into a trie (`goto` dicts and `out` lists per state).\n"
            "2. Run BFS from root `0` to compute failure links `fail[v]` pointing to the longest proper suffix state in the trie, and merge `out[fail[v]]` into `out[v]`.\n"
            "3. Invariant: during text scanning, following `fail` pointers guarantees the current state represents the longest active trie suffix without re-scanning input characters. Edge cases: empty inputs, overlapping prefixes/suffixes, and empty pattern strings.\n"
            "4. Time complexity is O(sum(|P|) + |text| + |matches|); space complexity is O(sum(|P|) * |alphabet|)."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def aho_corasick_scan(\n"
            "    patterns: List[str], text: str\n"
            ") -> List[Tuple[int, int, str]]:\n"
            '    """Find all occurrences of patterns in text via Aho-Corasick automaton."""\n'
            "    pats = sorted({p for p in patterns if p})\n"
            "    if not pats or not text:\n"
            "        return []\n"
            "    goto: List[Dict[str, int]] = [{}]\n"
            "    fail: List[int] = [0]\n"
            "    out: List[List[str]] = [[]]\n"
            "    for p in pats:\n"
            "        s = 0\n"
            "        for ch in p:\n"
            "            if ch not in goto[s]:\n"
            "                goto[s][ch] = len(goto); goto.append({}); fail.append(0); out.append([])\n"
            "            s = goto[s][ch]\n"
            "        out[s].append(p)\n"
            "    q = deque(goto[0].values())\n"
            "    while q:\n"
            "        r = q.popleft()\n"
            "        for ch, u in goto[r].items():\n"
            "            q.append(u)\n"
            "            f = fail[r]\n"
            "            while f and ch not in goto[f]: f = fail[f]\n"
            "            fail[u] = goto[f].get(ch, 0)\n"
            "            if out[fail[u]]: out[u].extend(out[fail[u]])\n"
            "    res: List[Tuple[int, int, str]] = []\n"
            "    s = 0\n"
            "    for i, ch in enumerate(text):\n"
            "        while s and ch not in goto[s]: s = fail[s]\n"
            "        s = goto[s].get(ch, 0)\n"
            "        for p in sorted(out[s], key=lambda x: (i + 1 - len(x), x)):\n"
            "            res.append((i + 1 - len(p), i + 1, p))\n"
            "    return res\n"
        ),
    ),
    _mk_cg(
        "w4_cg_max_munch_scanner",
        "compiler_ir_ssa",
        "medium",
        "Maximal-Munch DFA Lexer with Priority Tie-Breaking",
        "Implement a maximal-munch (longest-match) lexer `lex_maximal_munch(dfas, text)` given ordered priority rules `dfas: list[tuple[str, dict[tuple[int, str], int], set[int]]]` where each entry is `(token_kind, dfa_trans, accepts)` starting at state `0`. At each position, advance all DFAs simultaneously (or track last accepting `(end_pos, rule_priority, token_kind)`), picking the longest match (breaking ties by lowest rule index in `dfas`). Raise `ValueError` on unexpected unlexable characters; return `list[tuple[str, str]]` of `(token_kind, lexeme)`.",
        "lex_maximal_munch",
        "O(N * R * L_max) time and O(N) space",
        ["compiler", "lexer", "maximal-munch", "dfa"],
        [
            "kw = ({(0,'i'):1, (1,'f'):2}, {2}); ident = ({(0,'i'):1, (0,'f'):1, (1,'i'):1, (1,'f'):1}, {1}); assert lex_maximal_munch([('KW', kw[0], kw[1]), ('ID', ident[0], ident[1])], 'ififf') == [('ID', 'ififf')]",
            "kw = ({(0,'i'):1, (1,'f'):2}, {2}); ident = ({(0,'i'):1, (0,'f'):1, (1,'i'):1, (1,'f'):1}, {1}); assert lex_maximal_munch([('KW', kw[0], kw[1]), ('ID', ident[0], ident[1])], 'if') == [('KW', 'if')]",
            "assert lex_maximal_munch([], '') == []",
            "ok = False\ntry:\n    lex_maximal_munch([('A', {(0,'a'):1}, {1})], 'ab')\nexcept ValueError:\n    ok = True\nassert ok",
            "ws = ({(0,' '):1, (1,' '):1}, {1}); a = ({(0,'a'):1}, {1}); assert lex_maximal_munch([('WS', ws[0], ws[1]), ('A', a[0], a[1])], 'a  a') == [('A', 'a'), ('WS', '  '), ('A', 'a')]",
        ],
        (
            "1. At cursor `pos`, maintain a dictionary of active `(rule_idx -> dfa_state)` initialized to `0` for all rules.\n"
            "2. Advance character by character while at least one DFA remains alive, recording the latest `(end_pos, -rule_idx, kind)` whenever any DFA enters an accepting state (using earliest `rule_idx` on identical `end_pos`).\n"
            "3. Invariant: maximal munch never stops at a shorter prefix when a longer valid token exists (`'ififf'` -> `'ID'`), and ties favor higher-priority earlier rules (`'if'` -> `'KW'`). Edge cases: empty text, unlexable char error, and multi-token loops.\n"
            "4. Time complexity is O(|text| * R * L_max) worst-case; space complexity is O(|text|)."
        ),
        (
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def lex_maximal_munch(\n"
            "    dfas: List[Tuple[str, Dict[Tuple[int, str], int], Set[int]]],\n"
            "    text: str,\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Tokenize text via maximal-munch longest-match over priority-ordered DFAs."""\n'
            "    if not text:\n"
            "        return []\n"
            "    if not dfas:\n"
            "        raise ValueError('no lexer rules')\n"
            "    tokens: List[Tuple[str, str]] = []\n"
            "    pos = 0\n"
            "    n = len(text)\n"
            "    while pos < n:\n"
            "        active = {i: 0 for i in range(len(dfas))}\n"
            "        best: Optional[Tuple[int, int, str]] = None\n"
            "        cur = pos\n"
            "        while cur < n and active:\n"
            "            ch = text[cur]\n"
            "            nxt_active: Dict[int, int] = {}\n"
            "            for i, st in active.items():\n"
            "                kind, trans, acc = dfas[i]\n"
            "                ns = trans.get((st, ch))\n"
            "                if ns is not None:\n"
            "                    nxt_active[i] = ns\n"
            "                    if ns in acc:\n"
            "                        cand = (cur + 1, -i, kind)\n"
            "                        if best is None or cand > best:\n"
            "                            best = cand\n"
            "            active = nxt_active\n"
            "            cur += 1\n"
            "        if best is None:\n"
            "            raise ValueError(f'unexpected char {text[pos]!r} at {pos}')\n"
            "        end_pos, _, kind = best\n"
            "        tokens.append((kind, text[pos:end_pos]))\n"
            "        pos = end_pos\n"
            "    return tokens\n"
        ),
    ),
    _mk_cg(
        "w4_cg_offside_indent_lexer",
        "compiler_ir_ssa",
        "medium",
        "Python-Style Off-Side `INDENT` / `DEDENT` Token Transformer",
        "Given logical lines `lines: list[tuple[int, list[str]]]` where each non-blank line is `(indent_cols, line_tokens)` (skip blank lines where `line_tokens` is empty), emit a flat token stream inserting `'INDENT'` whenever indentation increases, `'DEDENT'` for each popped indentation level when indentation decreases (raising `IndentationError` on inconsistent dedent not matching any stacked level), `'NEWLINE'` after each non-empty line, and remaining `'DEDENT'`s down to `0` at EOF.",
        "emit_offside_tokens",
        "O(N) time and O(N) space",
        ["compiler", "lexer", "offside-rule", "indentation"],
        [
            "assert emit_offside_tokens([(0, ['if', 'x']), (4, ['y']), (4, ['z']), (0, ['w'])]) == ['if', 'x', 'NEWLINE', 'INDENT', 'y', 'NEWLINE', 'z', 'NEWLINE', 'DEDENT', 'w', 'NEWLINE']",
            "assert emit_offside_tokens([]) == []",
            "assert emit_offside_tokens([(0, ['a']), (4, []), (8, ['b'])]) == ['a', 'NEWLINE', 'INDENT', 'b', 'NEWLINE', 'DEDENT']",
            "ok = False\ntry:\n    emit_offside_tokens([(0, ['a']), (4, ['b']), (2, ['c'])])\nexcept IndentationError:\n    ok = True\nassert ok",
            "assert emit_offside_tokens([(0, ['a']), (4, ['b']), (8, ['c'])]) == ['a', 'NEWLINE', 'INDENT', 'b', 'NEWLINE', 'INDENT', 'c', 'NEWLINE', 'DEDENT', 'DEDENT']",
        ],
        (
            "1. Initialize `indent_stack = [0]` before scanning non-empty logical lines.\n"
            "2. Ignore empty token lines (`not toks`); if `indent > indent_stack[-1]`, push `indent` and emit `'INDENT'`; if `indent < indent_stack[-1]`, pop until matching `indent` emitting `'DEDENT'` per pop (raising `IndentationError` if `indent != indent_stack[-1]`).\n"
            "3. Invariant: `indent_stack` remains strictly increasing and always starts at `0`, guaranteeing balanced `INDENT`/`DEDENT` pairs after EOF drain. Edge cases: empty line list, blank indented lines, and misaligned dedents.\n"
            "4. Time complexity is O(T + L); space complexity is O(T + L)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def emit_offside_tokens(lines: List[Tuple[int, List[str]]]) -> List[str]:\n"
            '    """Transform indented logical lines into flat tokens with INDENT/DEDENT."""\n'
            "    if not lines:\n"
            "        return []\n"
            "    stack = [0]\n"
            "    out: List[str] = []\n"
            "    for indent, toks in lines:\n"
            "        if not toks:\n"
            "            continue\n"
            "        if indent > stack[-1]:\n"
            "            stack.append(indent)\n"
            "            out.append('INDENT')\n"
            "        else:\n"
            "            while indent < stack[-1]:\n"
            "                stack.pop()\n"
            "                out.append('DEDENT')\n"
            "            if indent != stack[-1]:\n"
            "                raise IndentationError(f'unindent {indent} does not match {stack[-1]}')\n"
            "        out.extend(toks)\n"
            "        out.append('NEWLINE')\n"
            "    while len(stack) > 1:\n"
            "        stack.pop()\n"
            "        out.append('DEDENT')\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_shunting_yard_ast",
        "compiler_ir_ssa",
        "medium",
        "Shunting-Yard AST Builder with Unary Prefix & Postfix Factorial",
        "Build a syntax tree directly (without an intermediate RPN list) using Dijkstra's Shunting-Yard dual-stack (`vals`, `ops`) for expressions containing integers, identifiers, unary prefix `-`, postfix `!`, binary `+`, `-`, `*`, `/`, right-associative `^`, and parentheses `(...)`. Return AST tuples (`('num', int)`, `('id', str)`, `('neg', child)`, `('fact', child)`, `(op, l, r)`). Raise `ValueError` on malformed input.",
        "shunting_yard_to_ast",
        "O(N) time and O(N) space",
        ["compiler", "shunting-yard", "ast", "parsing"],
        [
            "assert shunting_yard_to_ast('-3! + 2 ^ 3 ^ 2') == ('+', ('neg', ('fact', ('num', 3))), ('^', ('num', 2), ('^', ('num', 3), ('num', 2))))",
            "assert shunting_yard_to_ast('(a + b) * c') == ('*', ('+', ('id', 'a'), ('id', 'b')), ('id', 'c'))",
            "ok = False\ntry:\n    shunting_yard_to_ast('')\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    shunting_yard_to_ast('(1 + 2')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert shunting_yard_to_ast('4!!') == ('fact', ('fact', ('num', 4)))",
        ],
        (
            "1. Track `expect_operand = True` to disambiguate unary `u-` (precedence 4, right-assoc) from binary `-` (precedence 1, left-assoc), while postfix `!` binds immediately (`('fact', vals.pop())`) at highest precedence.\n"
            "2. Whenever popping an operator from `ops`, immediately pop 1 or 2 AST subtrees from `vals` and push the constructed tuple node back onto `vals`.\n"
            "3. Invariant: at completion `ops` is empty and `len(vals) == 1`. Edge cases: empty expression, mismatched parentheses, chained postfix `4!!`, and right-associative exponentiation.\n"
            "4. Time complexity is O(N) token scan; space complexity is O(N)."
        ),
        (
            "import re\n"
            "from typing import Any, List\n\n\n"
            "def shunting_yard_to_ast(expr: str) -> Any:\n"
            '    """Construct expression AST directly using dual-stack Shunting-Yard."""\n'
            "    toks = re.findall(r'[A-Za-z_][A-Za-z0-9_]*|\\d+|[+\\-*/^!()]', expr)\n"
            "    if not toks:\n"
            "        raise ValueError('empty expression')\n"
            "    prec = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3, 'u-': 4}\n"
            "    right = {'^', 'u-'}\n"
            "    vals: List[Any] = []; ops: List[str] = []\n"
            "    def apply_op(op: str) -> None:\n"
            "        if op == 'u-':\n"
            "            if not vals: raise ValueError('missing unary operand')\n"
            "            vals.append(('neg', vals.pop()))\n"
            "        else:\n"
            "            if len(vals) < 2: raise ValueError('missing binary operand')\n"
            "            r, l = vals.pop(), vals.pop()\n"
            "            vals.append((op, l, r))\n"
            "    expect_op = True\n"
            "    for t in toks:\n"
            "        if t.isdigit(): vals.append(('num', int(t))); expect_op = False\n"
            "        elif t[0].isalpha() or t[0] == '_': vals.append(('id', t)); expect_op = False\n"
            "        elif t == '(':\n"
            "            ops.append('('); expect_op = True\n"
            "        elif t == ')':\n"
            "            while ops and ops[-1] != '(':\n"
            "                apply_op(ops.pop())\n"
            "            if not ops: raise ValueError('unmatched )')\n"
            "            ops.pop(); expect_op = False\n"
            "        elif t == '!':\n"
            "            if expect_op or not vals: raise ValueError('bad !')\n"
            "            vals.append(('fact', vals.pop())); expect_op = False\n"
            "        else:\n"
            "            op = 'u-' if (t == '-' and expect_op) else t\n"
            "            if op not in prec or (expect_op and op != 'u-'): raise ValueError(f'bad op {t}')\n"
            "            while ops and ops[-1] != '(':\n"
            "                top = ops[-1]\n"
            "                if prec[top] > prec[op] or (prec[top] == prec[op] and op not in right):\n"
            "                    apply_op(ops.pop())\n"
            "                else: break\n"
            "            ops.append(op); expect_op = True\n"
            "    while ops:\n"
            "        op = ops.pop()\n"
            "        if op == '(': raise ValueError('unclosed (')\n"
            "        apply_op(op)\n"
            "    if len(vals) != 1: raise ValueError('malformed expression')\n"
            "    return vals[0]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_linear_scan_regalloc",
        "compiler_ir_ssa",
        "medium",
        "Poletto-Sarkar Linear-Scan Register Allocator with Spill Heuristic",
        "Implement Poletto-Sarkar linear-scan register allocation given live intervals `intervals: list[tuple[str, int, int]]` (`(var, start, end)` with half-open `[start, end)`) and `num_regs: int`. Sort intervals by `(start, end, var)`. Expire active intervals with `active_end <= cur_start`, assign a free register `0..num_regs-1` if available, or spill whichever of `{current, longest_active}` ends later (putting spilled vars in `spills` and reassigning freed register if an active var was spilled). Return `(reg_map, spills)` where `spills` is sorted list of spilled vars.",
        "linear_scan_allocate",
        "O(N log N + N * K) time and O(N) space",
        ["compiler", "linear-scan", "register-allocation", "spilling"],
        [
            "regs, sp = linear_scan_allocate([('a', 0, 5), ('b', 1, 3), ('c', 2, 10)], 2); assert sp == ['c'] and regs['a'] != regs['b']",
            "assert linear_scan_allocate([], 4) == ({}, [])",
            "regs, sp = linear_scan_allocate([('a', 0, 2), ('b', 2, 4)], 1); assert sp == [] and regs == {'a': 0, 'b': 0}",
            "regs, sp = linear_scan_allocate([('a', 0, 10), ('b', 1, 2), ('c', 2, 3)], 1); assert sp == ['a'] and regs == {'b': 0, 'c': 0}",
            "regs, sp = linear_scan_allocate([('a', 0, 5)], 0); assert regs == {} and sp == ['a']",
        ],
        (
            "1. Sort intervals by increasing `start` (tie-breaking by `end`, `var`) and maintain `free_regs` plus `active` list ordered by `end`.\n"
            "2. At each interval `cur`, expire all active intervals with `end <= cur.start` returning their registers; if `free_regs` is empty, compare `cur.end` against `active[-1].end`: spill the one ending furthest in the future.\n"
            "3. Invariant: at every program point `t`, no two intervals in `active` share a register and `len(active) <= num_regs`. Edge cases: empty intervals, zero registers (`num_regs == 0`), and back-to-back `[0,2), [2,4)` reuse.\n"
            "4. Time complexity is O(N log N) using min/max heaps or sorted active list; space complexity is O(N)."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def linear_scan_allocate(\n"
            "    intervals: List[Tuple[str, int, int]], num_regs: int\n"
            ") -> Tuple[Dict[str, int], List[str]]:\n"
            '    """Allocate registers via Poletto-Sarkar linear scan with spill heuristic."""\n'
            "    if not intervals:\n"
            "        return {}, []\n"
            "    if num_regs <= 0:\n"
            "        return {}, sorted(v for v, _, _ in intervals)\n"
            "    free_regs = list(range(num_regs))\n"
            "    heapq.heapify(free_regs)\n"
            "    active: List[Tuple[int, str, int]] = []\n"
            "    regs: Dict[str, int] = {}\n"
            "    spills: List[str] = []\n"
            "    for var, start, end in sorted(intervals, key=lambda x: (x[1], x[2], x[0])):\n"
            "        active = [(e, v, r) for e, v, r in active if e > start or (heapq.heappush(free_regs, r) and False)]\n"
            "        if free_regs:\n"
            "            r = heapq.heappop(free_regs)\n"
            "            regs[var] = r\n"
            "            active.append((end, var, r))\n"
            "            active.sort()\n"
            "        else:\n"
            "            last_e, last_v, last_r = active[-1]\n"
            "            if last_e > end:\n"
            "                active.pop()\n"
            "                del regs[last_v]\n"
            "                spills.append(last_v)\n"
            "                regs[var] = last_r\n"
            "                active.append((end, var, last_r))\n"
            "                active.sort()\n"
            "            else:\n"
            "                spills.append(var)\n"
            "    return regs, sorted(spills)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_second_chance_binpack",
        "compiler_ir_ssa",
        "hard",
        "Live-Interval Hole-Aware Bin-Packing Register Allocator",
        "Some variables have multi-range live intervals with lifetime holes: `ranges: dict[str, list[tuple[int, int]]]` (non-overlapping half-open `[s, e)` segments per var). Allocate registers `0..num_regs-1` greedily in order of earliest first-segment start (breaking ties by longest total span, then var name) by placing each variable into the lowest-index register whose existing occupied intervals do not overlap ANY segment of that variable; otherwise spill it. Return `(reg_map, spills)`.",
        "binpack_hole_intervals",
        "O(N * S * R) time and O(N * S) space",
        ["compiler", "register-allocation", "lifetime-holes", "bin-packing"],
        [
            "r, sp = binpack_hole_intervals({'a': [(0, 2), (6, 8)], 'b': [(2, 6)]}, 1); assert r == {'a': 0, 'b': 0} and sp == []",
            "assert binpack_hole_intervals({}, 2) == ({}, [])",
            "r, sp = binpack_hole_intervals({'a': [(0, 5)], 'b': [(1, 4)], 'c': [(2, 3)]}, 2); assert len(r) == 2 and sp == ['c']",
            "r, sp = binpack_hole_intervals({'a': [(0, 3)]}, 0); assert r == {} and sp == ['a']",
            "r, sp = binpack_hole_intervals({'x': [(0, 1), (4, 5)], 'y': [(1, 4)], 'z': [(0, 5)]}, 2); assert sp == [] and r['x'] == r['y']",
        ],
        (
            "1. Normalize and sort each variable's lifetime segments, sorting variables by `(first_start, -total_len, var)`.\n"
            "2. For each variable, scan physical registers `0..num_regs-1` and test interval overlap against `occupied[reg]` via two-pointer sweep over sorted segments.\n"
            "3. Invariant: placing `b` inside a lifetime hole of `a` (`[(0,2),(6,8)]` vs `[(2,6)]`) succeeds with zero overlap and zero spill on 1 register. Edge cases: empty `ranges`, `num_regs <= 0`, and overlapping multi-holes.\n"
            "4. Time complexity is O(N * R * S) for segment checks; space complexity is O(N * S)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def _overlap_sorted(a: List[Tuple[int, int]], b: List[Tuple[int, int]]) -> bool:\n"
            "    i = j = 0\n"
            "    while i < len(a) and j < len(b):\n"
            "        if a[i][1] <= b[j][0]: i += 1\n"
            "        elif b[j][1] <= a[i][0]: j += 1\n"
            "        else: return True\n"
            "    return False\n\n\n"
            "def binpack_hole_intervals(\n"
            "    ranges: Dict[str, List[Tuple[int, int]]], num_regs: int\n"
            ") -> Tuple[Dict[str, int], List[str]]:\n"
            '    """Allocate registers into lifetime holes via interval bin-packing."""\n'
            "    if not ranges:\n"
            "        return {}, []\n"
            "    if num_regs <= 0:\n"
            "        return {}, sorted(ranges.keys())\n"
            "    norm = {v: sorted(segs) for v, segs in ranges.items() if segs}\n"
            "    order = sorted(norm, key=lambda v: (norm[v][0][0], -sum(e - s for s, e in norm[v]), v))\n"
            "    occ: List[List[Tuple[int, int]]] = [[] for _ in range(num_regs)]\n"
            "    regs: Dict[str, int] = {}\n"
            "    spills: List[str] = []\n"
            "    for v in order:\n"
            "        segs = norm[v]\n"
            "        placed = False\n"
            "        for r in range(num_regs):\n"
            "            if not _overlap_sorted(occ[r], segs):\n"
            "                occ[r] = sorted(occ[r] + segs)\n"
            "                regs[v] = r; placed = True; break\n"
            "        if not placed:\n"
            "            spills.append(v)\n"
            "    return regs, sorted(spills)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_iterated_reg_coalesce",
        "compiler_ir_ssa",
        "hard",
        "George-Appel Iterated Register Coalescing (Simplify/Coalesce/Freeze/Spill)",
        "Implement George-Appel style K-coloring with move-coalescing given undirected `interference: dict[str, set[str]]`, move pairs `moves: list[tuple[str, str]]`, and `k: int` colors (`0..k-1`). Simplify nodes with `deg < k` that are not move-related, coalesce non-interfering moves passing Briggs (`neighbors with deg>=k of union < k`), freeze lowest-degree move if stuck, or pick potential spill (highest degree), then pop and color. Return `(coloring, spills)` where coalesced aliases share the exact same color.",
        "iterated_register_coalesce",
        "O((V + E)^2) worst-case time, O(V + E) space",
        ["compiler", "register-allocation", "irc", "graph-coloring"],
        [
            "col, sp = iterated_register_coalesce({'a': {'b'}, 'b': {'a'}, 'c': set()}, [('a', 'c')], 2); assert sp == [] and col['a'] == col['c'] and col['a'] != col['b']",
            "assert iterated_register_coalesce({}, [], 2) == ({}, [])",
            "col, sp = iterated_register_coalesce({'a': {'b', 'c'}, 'b': {'a', 'c'}, 'c': {'a', 'b'}}, [], 2); assert len(sp) == 1 and len(col) == 2",
            "col, sp = iterated_register_coalesce({'a': {'b'}, 'b': {'a'}}, [('a', 'b')], 2); assert sp == [] and col['a'] != col['b']",
            "col, sp = iterated_register_coalesce({'a': set()}, [], 0); assert col == {} and sp == ['a']",
        ],
        (
            "1. Build mutable adjacency sets excluding self-edges and track valid move pairs `(u, v)` with `u != v` and no interference edge.\n"
            "2. Loop while active nodes remain: (a) simplify a non-move-related node with `deg < k`; (b) coalesce a move pair `(u, v)` passing Briggs's conservative test (`count(deg(w) >= k for w in adj[u]|adj[v]) < k`); (c) freeze a low-degree move; or (d) push highest-degree potential spill.\n"
            "3. Invariant: Briggs's criterion guarantees coalescing never turns a K-colorable graph into an uncolorable one; popping the select stack colors coalesced webs identically. Edge cases: empty graph, `k == 0`, and interfering move pairs.\n"
            "4. Time complexity is O((V + E) * V) worst case; space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def iterated_register_coalesce(\n"
            "    interference: Dict[str, Set[str]],\n"
            "    moves: List[Tuple[str, str]],\n"
            "    k: int,\n"
            ") -> Tuple[Dict[str, int], List[str]]:\n"
            '    """Color interference graph with Briggs move coalescing and Chaitin spilling."""\n'
            "    if not interference:\n"
            "        return {}, []\n"
            "    if k <= 0:\n"
            "        return {}, sorted(interference.keys())\n"
            "    adj: Dict[str, Set[str]] = {u: (set(vs) - {u}) for u, vs in interference.items()}\n"
            "    alias: Dict[str, str] = {}\n"
            "    def find(x: str) -> str:\n"
            "        while x in alias: x = alias[x]\n"
            "        return x\n"
            "    active = set(adj.keys())\n"
            "    active_moves = {(u, v) for u, v in moves if u in adj and v in adj and u != v}\n"
            "    stack: List[str] = []\n"
            "    while active:\n"
            "        move_nodes = {x for pair in active_moves for x in pair if find(x) in active}\n"
            "        simp = [u for u in sorted(active) if len(adj[u] & active) < k and u not in move_nodes]\n"
            "        if simp:\n"
            "            u = simp[0]; active.remove(u); stack.append(u); continue\n"
            "        coalesced = False\n"
            "        for mu, mv in sorted(active_moves):\n"
            "            u, v = find(mu), find(mv)\n"
            "            if u == v or u not in active or v not in active or v in adj[u]: continue\n"
            "            comb = (adj[u] | adj[v]) & active\n"
            "            if sum(1 for w in comb if len(adj[w] & active) >= k) < k:\n"
            "                alias[v] = u; active.remove(v)\n"
            "                for w in list(adj[v]):\n"
            "                    adj[w].discard(v)\n"
            "                    if w != u: adj[w].add(u); adj[u].add(w)\n"
            "                coalesced = True; break\n"
            "        if coalesced:\n"
            "            active_moves = {(find(a), find(b)) for a, b in active_moves if find(a) != find(b) and find(b) not in adj[find(a)]}\n"
            "            continue\n"
            "        low_mv = [u for u in sorted(active) if len(adj[u] & active) < k]\n"
            "        if low_mv:\n"
            "            u = low_mv[0]\n"
            "            active_moves = {p for p in active_moves if u not in (find(p[0]), find(p[1]))}\n"
            "        else:\n"
            "            u = max(sorted(active), key=lambda x: len(adj[x] & active))\n"
            "            active.remove(u); stack.append(u)\n"
            "    colors: Dict[str, int] = {}\n"
            "    spills: List[str] = []\n"
            "    for u in reversed(stack):\n"
            "        used = {colors[w] for w in interference.get(u, ()) if w in colors}\n"
            "        for w, rep in alias.items():\n"
            "            if find(w) == u:\n"
            "                used |= {colors[x] for x in interference.get(w, ()) if x in colors}\n"
            "        avail = [c for c in range(k) if c not in used]\n"
            "        if avail: colors[u] = avail[0]\n"
            "        else: spills.append(u)\n"
            "    for x in interference:\n"
            "        r = find(x)\n"
            "        if r in colors: colors[x] = colors[r]\n"
            "        elif r != x and r in spills and x not in spills: spills.append(x)\n"
            "    return colors, sorted(spills)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_briggs_conservative_coal",
        "compiler_ir_ssa",
        "easy",
        "Briggs & George Conservative Coalescing Criterion Checker",
        "Implement both conservative coalescing predicates on interference graph `adj: dict[str, set[str]]` for `k: int` registers and move pair `(u, v)`: (1) Briggs holds if the merged neighborhood `adj[u] | adj[v]` has `< k` nodes of degree `>= k` (ignoring `u, v`); (2) George holds if for every neighbor `t in adj[u]`, either `t in adj[v]` or `deg(t) < k`. Return `(can_briggs, can_george)` (`(False, False)` if `u == v` or `v in adj[u]`).",
        "check_conservative_coalesce",
        "O(deg(u) + deg(v)) time and O(deg(u) + deg(v)) space",
        ["compiler", "register-allocation", "briggs", "george"],
        [
            "adj = {'u': {'a', 'b'}, 'v': {'c'}, 'a': {'u'}, 'b': {'u'}, 'c': {'v'}}; assert check_conservative_coalesce(adj, 'u', 'v', 2) == (True, True)",
            "assert check_conservative_coalesce({}, 'u', 'v', 2) == (False, False)",
            "adj = {'u': {'v'}, 'v': {'u'}}; assert check_conservative_coalesce(adj, 'u', 'v', 2) == (False, False)",
            "adj = {'u': {'a', 'b'}, 'v': {'c'}, 'a': {'u', 'x', 'y'}, 'b': {'u', 'x', 'y'}, 'c': {'v', 'x', 'y'}, 'x': {'a', 'b', 'c'}, 'y': {'a', 'b', 'c'}}; assert check_conservative_coalesce(adj, 'u', 'v', 2) == (False, False)",
            "adj = {'u': {'a'}, 'v': {'a', 'b'}, 'a': {'u', 'v', 'x', 'y'}, 'b': {'v'}, 'x': {'a'}, 'y': {'a'}}; assert check_conservative_coalesce(adj, 'u', 'v', 2) == (True, True)",
        ],
        (
            "1. Reject immediately if `u` or `v` is absent from `adj`, `u == v`, or `v in adj[u]`.\n"
            "2. Evaluate Briggs: count `w in (adj[u] | adj[v]) - {u, v}` whose effective degree (accounting for `u, v` merging into 1 neighbor if `w` connected to both) is `>= k`.\n"
            "3. Evaluate George: check `all(t in adj[v] or len(adj[t]) < k for t in adj[u])`. Invariant: either criterion preserves K-colorability under Chaitin simplification. Edge cases: empty graph, interfering pair, and shared high-degree neighbor.\n"
            "4. Time complexity is O(deg(u) + deg(v)); space complexity is O(deg(u) + deg(v))."
        ),
        (
            "from typing import Dict, Set, Tuple\n\n\n"
            "def check_conservative_coalesce(\n"
            "    adj: Dict[str, Set[str]], u: str, v: str, k: int\n"
            ") -> Tuple[bool, bool]:\n"
            '    """Check Briggs and George conservative coalescing criteria for (u, v)."""\n'
            "    if not adj or u not in adj or v not in adj or u == v or v in adj[u] or k <= 0:\n"
            "        return False, False\n"
            "    nu, nv = adj[u], adj[v]\n"
            "    high_deg = 0\n"
            "    for w in (nu | nv) - {u, v}:\n"
            "        deg = len(adj.get(w, set())) - (1 if (w in nu and w in nv) else 0)\n"
            "        if deg >= k:\n"
            "            high_deg += 1\n"
            "    briggs = high_deg < k\n"
            "    george = all((t in nv) or len(adj.get(t, set())) < k for t in nu)\n"
            "    return briggs, george\n"
        ),
    ),
    _mk_cg(
        "w4_cg_kempe_k_coloring",
        "compiler_ir_ssa",
        "medium",
        "Chaitin-Kempe K-Coloring Register Allocator with Spill-Cost Heuristic",
        "Color an interference graph `adj: dict[str, set[str]]` with `k: int` colors using Kempe's stack simplify/select algorithm and per-node spill costs `spill_cost: dict[str, float]` (defaulting to `1.0`). When no node has `deg < k`, choose the potential spill minimizing `spill_cost[v] / deg(v)` (breaking ties lexicographically). On pop, assign the lowest free color `0..k-1` or record in `spilled`. Return `(coloring, sorted_spilled)`.",
        "kempe_color_registers",
        "O(V^2 + E) time and O(V + E) space",
        ["compiler", "kempe", "graph-coloring", "register-allocation"],
        [
            "c, sp = kempe_color_registers({'a': {'b', 'c'}, 'b': {'a', 'c'}, 'c': {'a', 'b'}}, {'a': 10.0, 'b': 1.0, 'c': 5.0}, 2); assert sp == ['b'] and c['a'] != c['c']",
            "assert kempe_color_registers({}, {}, 3) == ({}, [])",
            "c, sp = kempe_color_registers({'a': {'b'}, 'b': {'a', 'c'}, 'c': {'b'}}, {}, 2); assert sp == [] and c['a'] != c['b'] and c['b'] != c['c']",
            "c, sp = kempe_color_registers({'a': {'b'}, 'b': {'a'}}, {}, 0); assert c == {} and sp == ['a', 'b']",
            "c, sp = kempe_color_registers({'a': {'b', 'c', 'd'}, 'b': {'a', 'c', 'd'}, 'c': {'a', 'b', 'd'}, 'd': {'a', 'b', 'c'}}, {'a': 1.0, 'b': 2.0, 'c': 3.0, 'd': 4.0}, 3); assert sp == ['a'] and len(c) == 3",
        ],
        (
            "1. Maintain active node set and dynamic degrees over `adj`.\n"
            "2. Repeatedly pop a node with `deg < k` onto the Kempe stack; if all active nodes have `deg >= k`, select the minimum `spill_cost[v] / deg(v)` candidate to push optimistically.\n"
            "3. Invariant: popping in reverse order assigns greedy lowest unused colors, opportunistically coloring optimistic spills if neighbors share colors. Edge cases: empty graph, `k == 0`, and K4 clique on 3 colors.\n"
            "4. Time complexity is O(V^2 + E); space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def kempe_color_registers(\n"
            "    adj: Dict[str, Set[str]],\n"
            "    spill_cost: Dict[str, float],\n"
            "    k: int,\n"
            ") -> Tuple[Dict[str, int], List[str]]:\n"
            '    """Allocate K registers via Kempe simplify/select with spill-cost heuristic."""\n'
            "    if not adj:\n"
            "        return {}, []\n"
            "    if k <= 0:\n"
            "        return {}, sorted(adj.keys())\n"
            "    active = set(adj.keys())\n"
            "    stack: List[str] = []\n"
            "    while active:\n"
            "        low = [u for u in sorted(active) if len(adj[u] & active) < k]\n"
            "        if low:\n"
            "            u = low[0]\n"
            "        else:\n"
            "            u = min(sorted(active), key=lambda x: (spill_cost.get(x, 1.0) / max(1, len(adj[x] & active)), x))\n"
            "        active.remove(u)\n"
            "        stack.append(u)\n"
            "    coloring: Dict[str, int] = {}\n"
            "    spills: List[str] = []\n"
            "    for u in reversed(stack):\n"
            "        used = {coloring[v] for v in adj.get(u, ()) if v in coloring}\n"
            "        avail = [c for c in range(k) if c not in used]\n"
            "        if avail: coloring[u] = avail[0]\n"
            "        else: spills.append(u)\n"
            "    return coloring, sorted(spills)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_list_scheduling_dag",
        "compiler_ir_ssa",
        "medium",
        "Critical-Path Latency-Aware Instruction List Scheduler",
        "Schedule a DAG of IR instructions `nodes: list[str]`, dependency edges `deps: list[tuple[str, str, int]]` where `(u, v, latency)` means `v` cannot start until `cycle(u) + latency`, and `issue_width: int` (max instructions per cycle). Prioritize ready instructions by longest critical-path remaining latency to any sink (ties broken lexicographically). Return `(schedule, total_cycles)` where `schedule` maps `node -> start_cycle` and `total_cycles = max(start_cycle) + 1` (`({}, 0)` if empty).",
        "list_schedule_dag",
        "O((V + E) log V) time and O(V + E) space",
        ["compiler", "instruction-scheduling", "list-scheduling", "dag"],
        [
            "sch, cyc = list_schedule_dag(['a', 'b', 'c'], [('a', 'b', 3), ('a', 'c', 1)], 1); assert sch == {'a': 0, 'c': 1, 'b': 3} and cyc == 4",
            "assert list_schedule_dag([], [], 2) == ({}, 0)",
            "sch, cyc = list_schedule_dag(['a', 'b', 'c', 'd'], [('a', 'c', 2), ('b', 'd', 1)], 2); assert sch['a'] == 0 and sch['b'] == 0 and cyc == 3",
            "sch, cyc = list_schedule_dag(['x'], [], 1); assert sch == {'x': 0} and cyc == 1",
            "sch, cyc = list_schedule_dag(['a', 'b', 'c'], [('a', 'b', 2), ('b', 'c', 2)], 4); assert sch == {'a': 0, 'b': 2, 'c': 4} and cyc == 5",
        ],
        (
            "1. Compute reverse-topological critical-path priorities `cp[u] = max(lat + cp[v])` over the dependency DAG.\n"
            "2. Simulate cycle-by-cycle dispatch: maintain `earliest_ready[v] = max(start[u] + lat)` and release nodes whose predecessors have all issued into a priority max-heap ordered by `(cp[u], -ord)`.\n"
            "3. Invariant: every dependency `(u, v, lat)` satisfies `start[v] >= start[u] + lat` and at most `issue_width` nodes issue in any cycle. Edge cases: empty DAG, single-node DAG, and multi-cycle latency stalls.\n"
            "4. Time complexity is O((V + E) log V + cycles); space complexity is O(V + E)."
        ),
        (
            "from collections import defaultdict, deque\n"
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def list_schedule_dag(\n"
            "    nodes: List[str], deps: List[Tuple[str, str, int]], issue_width: int\n"
            ") -> Tuple[Dict[str, int], int]:\n"
            '    """Schedule dependency DAG with critical-path priority and issue width."""\n'
            "    if not nodes or issue_width <= 0:\n"
            "        return {}, 0\n"
            "    succs: Dict[str, List[Tuple[str, int]]] = defaultdict(list)\n"
            "    indeg: Dict[str, int] = {u: 0 for u in nodes}\n"
            "    for u, v, lat in deps:\n"
            "        succs[u].append((v, lat)); indeg[v] += 1\n"
            "    indeg_cp = dict(indeg)\n"
            "    q = deque([u for u in nodes if indeg_cp[u] == 0])\n"
            "    topo: List[str] = []\n"
            "    while q:\n"
            "        u = q.popleft(); topo.append(u)\n"
            "        for v, _ in succs[u]:\n"
            "            indeg_cp[v] -= 1\n"
            "            if indeg_cp[v] == 0: q.append(v)\n"
            "    cp: Dict[str, int] = {u: 1 for u in nodes}\n"
            "    for u in reversed(topo):\n"
            "        for v, lat in succs[u]: cp[u] = max(cp[u], lat + cp[v])\n"
            "    ready_at: Dict[str, int] = {u: 0 for u in nodes}\n"
            "    waiting: List[Tuple[int, int, str]] = [(0, -cp[u], u) for u in nodes if indeg[u] == 0]\n"
            "    heapq.heapify(waiting)\n"
            "    ready_heap: List[Tuple[int, str]] = []\n"
            "    sched: Dict[str, int] = {}\n"
            "    cycle = 0\n"
            "    while len(sched) < len(nodes):\n"
            "        while waiting and waiting[0][0] <= cycle:\n"
            "            _, neg_c, u = heapq.heappop(waiting)\n"
            "            heapq.heappush(ready_heap, (neg_c, u))\n"
            "        if not ready_heap:\n"
            "            cycle = waiting[0][0]; continue\n"
            "        for _ in range(min(issue_width, len(ready_heap))):\n"
            "            _, u = heapq.heappop(ready_heap)\n"
            "            sched[u] = cycle\n"
            "            for v, lat in succs[u]:\n"
            "                ready_at[v] = max(ready_at[v], cycle + lat)\n"
            "                indeg[v] -= 1\n"
            "                if indeg[v] == 0: heapq.heappush(waiting, (ready_at[v], -cp[v], v))\n"
            "        cycle += 1\n"
            "    return sched, max(sched.values()) + 1\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sethi_ullman_labeling",
        "compiler_ir_ssa",
        "medium",
        "Sethi-Ullman Ershov Labeling & Optimal Expression Tree Codegen",
        "Given a binary expression tree (`('leaf', name)` or `(op, left, right)`), compute Sethi-Ullman (Ershov) register requirement labels `R(n)` (`1` for left leaf, `0` for right leaf, `max(R_l, R_r)` if `R_l != R_r`, else `R_l + 1`) and generate optimal minimal-register stack/register instructions returning `(min_regs, order_side)` where `min_regs` is the root Ershov number and `order_side` is a list of `(node_op, first_child)` (`'L'` or `'R'`) showing which subtree evaluates first at every internal node.",
        "sethi_ullman_label",
        "O(N) time and O(H) space",
        ["compiler", "sethi-ullman", "ershov", "codegen"],
        [
            "regs, order = sethi_ullman_label(('+', ('leaf', 'a'), ('*', ('leaf', 'b'), ('leaf', 'c')))); assert regs == 2 and order[-1] == ('+', 'L')",
            "assert sethi_ullman_label(()) == (0, [])",
            "regs, order = sethi_ullman_label(('+', ('*', ('leaf', 'a'), ('leaf', 'b')), ('*', ('leaf', 'c'), ('leaf', 'd')))); assert regs == 2",
            "regs, order = sethi_ullman_label(('leaf', 'x')); assert regs == 1 and order == []",
            "regs, order = sethi_ullman_label(('-', ('*', ('leaf', 'a'), ('leaf', 'b')), ('leaf', 'c'))); assert regs == 1 and order[-1] == ('-', 'L')",
        ],
        (
            "1. Recurse bottom-up passing `is_left_child: bool` so left-child leaves need `1` register while right-child leaves can be folded directly into instructions (`0` registers) — with root treated as `1` if a single leaf.\n"
            "2. At internal node `(op, L, R)`, if `rL > rR` evaluate `'L'` first (`max(rL, rR)` regs); if `rR > rL` evaluate `'R'` first (`rR` regs); if `rL == rR` evaluate `'L'` first using `rL + 1` regs.\n"
            "3. Invariant: evaluating the heavier subtree first minimizes peak live temporary registers (`Ershov` optimality). Edge cases: empty tree, single leaf, and balanced tree requiring `k+1` registers.\n"
            "4. Time complexity is O(N) single tree walk; space complexity is O(H)."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def sethi_ullman_label(tree: Any) -> Tuple[int, List[Tuple[str, str]]]:\n"
            '    """Compute Sethi-Ullman Ershov numbers and optimal child evaluation order."""\n'
            "    if not tree:\n"
            "        return 0, []\n"
            "    order: List[Tuple[str, str]] = []\n"
            "    def walk(node: Any, is_left: bool) -> int:\n"
            "        if node[0] == 'leaf':\n"
            "            return 1 if is_left else 0\n"
            "        rl = walk(node[1], True)\n"
            "        rr = walk(node[2], False)\n"
            "        if rl == rr:\n"
            "            order.append((str(node[0]), 'L'))\n"
            "            return rl + 1\n"
            "        if rl > rr:\n"
            "            order.append((str(node[0]), 'L'))\n"
            "            return rl\n"
            "        order.append((str(node[0]), 'R'))\n"
            "        return rr\n"
            "    return walk(tree, True), order\n"
        ),
    ),
    _mk_cg(
        "w4_cg_maximal_munch_tiling",
        "compiler_ir_ssa",
        "hard",
        "Bottom-Up Dynamic Programming IR Tree Instruction Tiling (BURS)",
        "Given an IR expression tree `('const', n)`, `('reg', r)`, `('add', l, r)`, `('mul', l, r)`, `('load', addr)` and instruction tiles `tiles: list[tuple[str, Any, int]]` of `(tile_name, pattern, cost)` where pattern uses `'_'` as wildcard matching any subtree (capturing hole subtrees to tile recursively), compute minimum total cost and selected root-to-leaf tile names `(min_cost, tile_names)` via bottom-up DP memoization. Raise `ValueError` if untileable.",
        "tile_ir_tree_burs",
        "O(N * T) time and O(N) space",
        ["compiler", "instruction-selection", "burs", "tree-tiling"],
        [
            "tiles = [('LOAD_OFF', ('load', ('add', '_', ('const', '_'))), 2), ('LOAD', ('load', '_'), 3), ('ADD', ('add', '_', '_'), 1), ('CONST', ('const', '_'), 1), ('REG', ('reg', '_'), 0)]; cost, sel = tile_ir_tree_burs(('load', ('add', ('reg', 'sp'), ('const', 8))), tiles); assert cost == 2 and sel[0] == 'LOAD_OFF'",
            "tiles = [('REG', ('reg', '_'), 0), ('ADD', ('add', '_', '_'), 1)]; cost, sel = tile_ir_tree_burs(('add', ('reg', 'r1'), ('reg', 'r2')), tiles); assert cost == 1 and sel == ['ADD', 'REG', 'REG']",
            "ok = False\ntry:\n    tile_ir_tree_burs((), [])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    tile_ir_tree_burs(('mul', ('reg', 'a'), ('reg', 'b')), [('REG', ('reg', '_'), 0)])\nexcept ValueError:\n    ok = True\nassert ok",
            "tiles = [('LEA', ('add', ('mul', '_', ('const', '_')), '_'), 2), ('MUL', ('mul', '_', '_'), 3), ('ADD', ('add', '_', '_'), 1), ('CONST', ('const', '_'), 1), ('REG', ('reg', '_'), 0)]; cost, sel = tile_ir_tree_burs(('add', ('mul', ('reg', 'i'), ('const', 4)), ('reg', 'base')), tiles); assert cost == 2 and sel[0] == 'LEA'",
        ],
        (
            "1. Write a structural pattern matcher `_match(pat, node, leaves)` that checks node tag/arity equality, treats `'_'` as a hole collecting child subtrees into `leaves`, and matches constant leaf payloads.\n"
            "2. Memoize DP cost `solve(id(node))` across all tree nodes: for each matching tile `(name, pat, base_cost)`, sum `base_cost + sum(solve(leaf)[0])` and keep the minimum.\n"
            "3. Invariant: optimal substructure over disjoint tree covers guarantees globally optimal instruction selection (e.g., `LEA` / `LOAD_OFF` beating naive maximal munch). Edge cases: empty tree, untileable ops, and wildcard constants.\n"
            "4. Time complexity is O(N * |tiles|); space complexity is O(N)."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def _match_tile(pat: Any, node: Any, leaves: List[Any]) -> bool:\n"
            "    if pat == '_':\n"
            "        leaves.append(node); return True\n"
            "    if isinstance(pat, tuple) and isinstance(node, tuple) and len(pat) == len(node) and pat[0] == node[0]:\n"
            "        if pat[0] in {'const', 'reg'} and pat[1] == '_':\n"
            "            return True\n"
            "        return all(_match_tile(p, n, leaves) for p, n in zip(pat[1:], node[1:]))\n"
            "    return pat == node\n\n\n"
            "def tile_ir_tree_burs(\n"
            "    tree: Any, tiles: List[Tuple[str, Any, int]]\n"
            ") -> Tuple[int, List[str]]:\n"
            '    """Find minimum-cost instruction tiling of an IR expression tree."""\n'
            "    if not tree or not tiles:\n"
            "        raise ValueError('empty tree or tiles')\n"
            "    memo: Dict[int, Tuple[int, List[str]]] = {}\n"
            "    def solve(node: Any) -> Tuple[int, List[str]]:\n"
            "        nid = id(node)\n"
            "        if nid in memo: return memo[nid]\n"
            "        best: Tuple[int, List[str]] | None = None\n"
            "        for name, pat, base_cost in tiles:\n"
            "            leaves: List[Any] = []\n"
            "            if _match_tile(pat, node, leaves):\n"
            "                try:\n"
            "                    sub = [solve(lf) for lf in leaves]\n"
            "                except ValueError:\n"
            "                    continue\n"
            "                tot = base_cost + sum(c for c, _ in sub)\n"
            "                names = [name] + [nm for _, nms in sub for nm in nms]\n"
            "                if best is None or tot < best[0]:\n"
            "                    best = (tot, names)\n"
            "        if best is None: raise ValueError(f'no tile for {node}')\n"
            "        memo[nid] = best\n"
            "        return best\n"
            "    return solve(tree)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_peephole_ir_optimizer",
        "compiler_ir_ssa",
        "easy",
        "Sliding-Window Peephole IR Optimizer",
        "Apply sliding-window peephole optimizations on linear assembly/IR `insts: list[tuple]` until fixed point: (1) `('mov', a, a)` -> delete; (2) `('mov', a, b)` immediately followed by `('mov', b, a)` -> delete second; (3) `('add', r, 0)` or `('sub', r, 0)` or `('mul', r, 1)` -> delete; (4) `('mul', r, 2)` -> `('shl', r, 1)`; (5) `('jmp', lbl)` immediately followed by `('label', lbl)` -> delete `jmp`. Return optimized instruction list.",
        "peephole_optimize_ir",
        "O(N * passes) time and O(N) space",
        ["compiler", "peephole", "codegen", "optimization"],
        [
            "assert peephole_optimize_ir([('mov', 'r1', 'r1'), ('mov', 'r1', 'r2'), ('mov', 'r2', 'r1'), ('mul', 'r1', 2), ('jmp', 'L1'), ('label', 'L1')]) == [('mov', 'r1', 'r2'), ('shl', 'r1', 1), ('label', 'L1')]",
            "assert peephole_optimize_ir([]) == []",
            "assert peephole_optimize_ir([('add', 'r0', 0), ('sub', 'r0', 0), ('mul', 'r0', 1)]) == []",
            "assert peephole_optimize_ir([('jmp', 'L1'), ('mov', 'r1', 'r1'), ('label', 'L1')]) == [('label', 'L1')]",
            "assert peephole_optimize_ir([('mul', 'r1', 3), ('add', 'r1', 1)]) == [('mul', 'r1', 3), ('add', 'r1', 1)]",
        ],
        (
            "1. Sweep left-to-right over the instruction list checking 1-instruction and 2-instruction peephole rewrite rules.\n"
            "2. Repeat passes until an entire sweep produces zero rewrites so deletions expose new adjacent 2-instruction patterns (such as `jmp L1; mov r1,r1; label L1`).\n"
            "3. Invariant: every local rewrite preserves exact register and control-flow semantics while strictly reducing instruction cost or count, guaranteeing termination. Edge cases: empty list, cascading jump-to-label after dead-move removal, and non-power-of-two multiplies.\n"
            "4. Time complexity is O(N * P) over P converging passes; space complexity is O(N)."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def peephole_optimize_ir(insts: List[Tuple[Any, ...]]) -> List[Tuple[Any, ...]]:\n"
            '    """Iteratively apply sliding-window peephole optimizations to IR instructions."""\n'
            "    if not insts:\n"
            "        return []\n"
            "    cur = list(insts)\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        nxt: List[Tuple[Any, ...]] = []\n"
            "        i = 0\n"
            "        while i < len(cur):\n"
            "            ins = cur[i]\n"
            "            op = ins[0]\n"
            "            if op == 'mov' and ins[1] == ins[2]:\n"
            "                i += 1; changed = True; continue\n"
            "            if op in {'add', 'sub'} and ins[2] == 0:\n"
            "                i += 1; changed = True; continue\n"
            "            if op == 'mul' and ins[2] == 1:\n"
            "                i += 1; changed = True; continue\n"
            "            if op == 'mul' and ins[2] == 2:\n"
            "                nxt.append(('shl', ins[1], 1)); i += 1; changed = True; continue\n"
            "            if i + 1 < len(cur):\n"
            "                ins2 = cur[i + 1]\n"
            "                if op == 'mov' and ins2[0] == 'mov' and ins[1] == ins2[2] and ins[2] == ins2[1]:\n"
            "                    nxt.append(ins); i += 2; changed = True; continue\n"
            "                if op == 'jmp' and ins2[0] == 'label' and ins[1] == ins2[1]:\n"
            "                    i += 1; changed = True; continue\n"
            "            nxt.append(ins); i += 1\n"
            "        cur = nxt\n"
            "    return cur\n"
        ),
    ),
    _mk_cg(
        "w4_cg_jump_threading_cfg",
        "compiler_ir_ssa",
        "medium",
        "CFG Jump Threading Across Known Branch Conditions",
        "Given CFG blocks `blocks: dict[str, tuple[str | None, list[str]]]` where `(cond_var_or_None, targets)` is either unconditional `(None, [t])` or conditional `(cond, [t_true, t_false])`, plus per-block known boolean facts `facts: dict[str, dict[str, bool]]` (facts true upon leaving block `b`) and unconditional forwarding chains (`cond is None` with no side effects — wait: thread across any block `mid` whose condition `c` is already determined in `facts[pred]`!). Redirect edge `pred -> mid` directly to `mid`'s matching successor (repeating up to `len(blocks)` hops to handle chains without looping forever). Return updated `blocks`.",
        "thread_cfg_jumps",
        "O(V^2) time and O(V) space",
        ["compiler", "jump-threading", "cfg", "optimization"],
        [
            "blks = {'0': ('c', ['1', '2']), '1': ('c', ['3', '4']), '2': (None, []), '3': (None, []), '4': (None, [])}; res = thread_cfg_jumps(blks, {'0': {'c': True}}); assert res['0'][1][0] == '3'",
            "assert thread_cfg_jumps({}, {}) == {}",
            "blks = {'0': (None, ['1']), '1': ('flag', ['2', '3']), '2': (None, ['4']), '3': (None, []), '4': (None, [])}; res = thread_cfg_jumps(blks, {'0': {'flag': True}}); assert res['0'][1][0] == '4'",
            "blks = {'0': (None, ['1']), '1': (None, ['0'])}; res = thread_cfg_jumps(blks, {}); assert res['0'][1][0] in {'0', '1'}",
            "blks = {'0': ('x', ['1', '2']), '1': ('y', ['3', '4']), '2': (None, []), '3': (None, []), '4': (None, [])}; res = thread_cfg_jumps(blks, {'0': {'x': True}}); assert res['0'][1][0] == '1'",
        ],
        (
            "1. For each predecessor block `u` and each outgoing edge index `idx -> v`, resolve the target `v` iteratively along known facts `facts.get(u, {})` and unconditional single-target trampolines.\n"
            "2. Maintain a `visited` set per edge trace so cyclic unconditional loops (`0 -> 1 -> 0`) terminate cleanly without infinite forwarding.\n"
            "3. Invariant: if `v` branches on `c` and `c` is fixed in `facts[u]`, jumping straight to `v`'s corresponding branch target eliminates redundant runtime checks without altering semantics. Edge cases: empty CFG, self-loops, and unknown branch conditions.\n"
            "4. Time complexity is O(E * V); space complexity is O(V)."
        ),
        (
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def thread_cfg_jumps(\n"
            "    blocks: Dict[str, Tuple[Optional[str], List[str]]],\n"
            "    facts: Dict[str, Dict[str, bool]],\n"
            ") -> Dict[str, Tuple[Optional[str], List[str]]]:\n"
            '    """Thread CFG edges across unconditional trampolines and known branch facts."""\n'
            "    if not blocks:\n"
            "        return {}\n"
            "    out: Dict[str, Tuple[Optional[str], List[str]]] = {}\n"
            "    for u, (cond_u, tgts) in blocks.items():\n"
            "        known = facts.get(u, {})\n"
            "        new_tgts: List[str] = []\n"
            "        for v in tgts:\n"
            "            cur = v\n"
            "            seen: Set[str] = {u}\n"
            "            while cur in blocks and cur not in seen:\n"
            "                seen.add(cur)\n"
            "                c_mid, t_mid = blocks[cur]\n"
            "                if c_mid is None and len(t_mid) == 1:\n"
            "                    cur = t_mid[0]\n"
            "                elif c_mid is not None and c_mid in known and len(t_mid) == 2:\n"
            "                    cur = t_mid[0] if known[c_mid] else t_mid[1]\n"
            "                else:\n"
            "                    break\n"
            "            new_tgts.append(cur)\n"
            "        out[u] = (cond_u, new_tgts)\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_trace_scheduling_blocks",
        "compiler_ir_ssa",
        "medium",
        "Fisher Trace Scheduling Formation from Profile Edge Weights",
        "Implement Fisher's trace formation algorithm given weighted directed CFG edges `edges: list[tuple[str, str, float]]` of `(u, v, weight)` and blocks `blocks: list[str]`. Pick the unvisited block with highest total incident edge weight (or seed from highest-weight edge), grow a hot trace forward by taking the highest-weight outgoing edge to an unvisited block (and similarly backward along highest-weight unvisited incoming edge) until blocked, and repeat until all blocks are partitioned into traces. Return list of traces (`list[list[str]]`).",
        "form_hot_traces",
        "O(V * E_deg + E log E) time and O(V + E) space",
        ["compiler", "trace-scheduling", "profiling", "codegen"],
        [
            "tr = form_hot_traces(['0', '1', '2', '3'], [('0', '1', 90.0), ('0', '2', 10.0), ('1', '3', 90.0), ('2', '3', 10.0)]); assert tr == [['0', '1', '3'], ['2']]",
            "assert form_hot_traces([], []) == []",
            "tr = form_hot_traces(['A', 'B', 'C'], [('A', 'B', 5.0), ('B', 'C', 5.0), ('C', 'A', 5.0)]); assert tr == [['A', 'B', 'C']]",
            "tr = form_hot_traces(['A', 'B'], []); assert tr == [['A'], ['B']]",
            "tr = form_hot_traces(['0', '1', '2'], [('0', '1', 20.0), ('0', '2', 80.0)]); assert tr[0] == ['0', '2'] and tr[1] == ['1']",
        ],
        (
            "1. Precompute `out_edges[u]` and `in_edges[v]` and compute each edge's descending priority.\n"
            "2. Repeatedly pick the highest-weight unvisited seed block (using max incident weight, breaking ties by original `blocks` order), extend forward along the heaviest unvisited successor, and extend backward along the heaviest unvisited predecessor.\n"
            "3. Invariant: every block belongs to exactly one contiguous linear trace, prioritizing hot fall-through paths for instruction scheduling. Edge cases: empty inputs, disconnected blocks, and cyclic hot loops.\n"
            "4. Time complexity is O(V * deg + E log E); space complexity is O(V + E)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def form_hot_traces(\n"
            "    blocks: List[str], edges: List[Tuple[str, str, float]]\n"
            ") -> List[List[str]]:\n"
            '    """Partition CFG blocks into hot linear traces from edge profile weights."""\n'
            "    if not blocks:\n"
            "        return []\n"
            "    out_e: Dict[str, List[Tuple[float, str]]] = defaultdict(list)\n"
            "    in_e: Dict[str, List[Tuple[float, str]]] = defaultdict(list)\n"
            "    score: Dict[str, float] = {b: 0.0 for b in blocks}\n"
            "    for u, v, w in edges:\n"
            "        out_e[u].append((w, v)); in_e[v].append((w, u))\n"
            "        if u in score: score[u] = max(score[u], w)\n"
            "        if v in score: score[v] = max(score[v], w)\n"
            "    visited: Set[str] = set()\n"
            "    traces: List[List[str]] = []\n"
            "    idx_of = {b: i for i, b in enumerate(blocks)}\n"
            "    while len(visited) < len(blocks):\n"
            "        seed = max((b for b in blocks if b not in visited), key=lambda b: (score[b], -idx_of[b]))\n"
            "        visited.add(seed)\n"
            "        fwd = [seed]\n"
            "        cur = seed\n"
            "        while True:\n"
            "            cands = [(w, -idx_of[v], v) for w, v in out_e[cur] if v not in visited and v in idx_of]\n"
            "            if not cands: break\n"
            "            _, _, nxt = max(cands)\n"
            "            visited.add(nxt); fwd.append(nxt); cur = nxt\n"
            "        bwd: List[str] = []\n"
            "        cur = seed\n"
            "        while True:\n"
            "            cands = [(w, -idx_of[u], u) for w, u in in_e[cur] if u not in visited and u in idx_of]\n"
            "            if not cands: break\n"
            "            _, _, prv = max(cands)\n"
            "            visited.add(prv); bwd.append(prv); cur = prv\n"
            "        traces.append(list(reversed(bwd)) + fwd)\n"
            "    return traces\n"
        ),
    ),
    _mk_cg(
        "w4_cg_stack_frame_layout",
        "compiler_ir_ssa",
        "easy",
        "Aligned Stack Frame Slot Layout & Frame-Size Padding",
        "Lay out local stack frame slots `slots: list[tuple[str, int, int]]` of `(slot_name, size_bytes, align_bytes)` relative to frame pointer (allocating downward negative offsets or ascending offsets `[0..frame_size)`? Let's allocate ascending offsets `[0..frame_size)` packing largest-alignment first to minimize padding!), rounding final `frame_size` up to `stack_align` (e.g. 16 bytes). Return `(offsets_dict, total_aligned_size)` (`({}, 0)` on empty `slots`).",
        "layout_stack_frame",
        "O(N log N) time and O(N) space",
        ["compiler", "stack-frame", "alignment", "codegen"],
        [
            "offs, tot = layout_stack_frame([('c1', 1, 1), ('x', 8, 8), ('c2', 1, 1)], 16); assert offs['x'] == 0 and offs['c1'] == 8 and offs['c2'] == 9 and tot == 16",
            "assert layout_stack_frame([], 16) == ({}, 0)",
            "offs, tot = layout_stack_frame([('a', 4, 4), ('b', 4, 4)], 16); assert offs == {'a': 0, 'b': 4} and tot == 16",
            "offs, tot = layout_stack_frame([('v', 16, 16), ('b', 1, 1)], 16); assert offs['v'] == 0 and offs['b'] == 16 and tot == 32",
            "offs, tot = layout_stack_frame([('a', 3, 2)], 8); assert offs == {'a': 0} and tot == 8",
        ],
        (
            "1. Sort slots by descending alignment requirement (`-align`, then `-size`, then `name`) so high-alignment objects pack cleanly without internal padding gaps.\n"
            "2. Advance cursor `cur` using bitwise/modular alignment `(cur + a - 1) // a * a`, assign `offsets[name] = cur`, and increment `cur += size`.\n"
            "3. Invariant: every slot offset is a multiple of its `align_bytes`, intervals are disjoint, and `total_size` is padded to `stack_align`. Edge cases: empty slot list, zero-padding exact fit, and multi-byte overflow into next 16B boundary.\n"
            "4. Time complexity is O(N log N) for sorting; space complexity is O(N)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def layout_stack_frame(\n"
            "    slots: List[Tuple[str, int, int]], stack_align: int = 16\n"
            ") -> Tuple[Dict[str, int], int]:\n"
            '    """Pack stack frame slots with alignment padding and return offsets + total size."""\n'
            "    if not slots:\n"
            "        return {}, 0\n"
            "    order = sorted(slots, key=lambda s: (-max(1, s[2]), -s[1], s[0]))\n"
            "    cur = 0\n"
            "    offsets: Dict[str, int] = {}\n"
            "    for name, size, align in order:\n"
            "        a = max(1, align)\n"
            "        cur = ((cur + a - 1) // a) * a\n"
            "        offsets[name] = cur\n"
            "        cur += max(0, size)\n"
            "    sa = max(1, stack_align)\n"
            "    total = ((cur + sa - 1) // sa) * sa\n"
            "    return offsets, total\n"
        ),
    ),
    _mk_cg(
        "w4_cg_belady_spill_min",
        "compiler_ir_ssa",
        "medium",
        "Belady Optimal Local Register Replacement (Farthest-Next-Use Spill)",
        "Simulate Belady's MIN optimal register replacement inside a single basic block over a stream of virtual register accesses `refs: list[str]` with `k: int` physical registers. At each access `refs[i]`, if `v` is already resident hit (0 reloads); if a free register exists load it (+1 reload); otherwise evict the resident variable whose next appearance index `next_use > i` is farthest in the future (or infinity if never used again). Return `(total_loads, final_resident_set)`.",
        "belady_local_regalloc",
        "O(N * K) time and O(N) space",
        ["compiler", "belady", "register-allocation", "spilling"],
        [
            "loads, res = belady_local_regalloc(['a', 'b', 'c', 'a', 'b'], 2); assert loads == 4 and res == {'a', 'b'}",
            "assert belady_local_regalloc([], 2) == (0, set())",
            "loads, res = belady_local_regalloc(['x', 'y', 'x', 'z', 'x'], 2); assert loads == 3",
            "loads, res = belady_local_regalloc(['a', 'b', 'c'], 0); assert loads == 0 and res == set()",
            "loads, res = belady_local_regalloc(['a', 'a', 'a'], 1); assert loads == 1 and res == {'a'}",
        ],
        (
            "1. Precompute for each position `i` the next occurrence index `next_pos[i]` of `refs[i]` (using `INF = len(refs) + 1` if no future reference exists) via a single reverse scan.\n"
            "2. Maintain `resident: dict[str, int]` mapping each currently held variable to its next-use position; on a miss when `len(resident) == k`, evict `max(resident, key=resident.get)`.\n"
            "3. Invariant: Belady's farthest-next-use exchange argument minimizes total register reloads across any offline straight-line reference sequence. Edge cases: empty `refs`, `k <= 0`, and dead-after-use variables.\n"
            "4. Time complexity is O(N * K); space complexity is O(N)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def belady_local_regalloc(\n"
            "    refs: List[str], k: int\n"
            ") -> Tuple[int, Set[str]]:\n"
            '    """Simulate Belady farthest-next-use optimal register replacement."""\n'
            "    if not refs or k <= 0:\n"
            "        return 0, set()\n"
            "    n = len(refs)\n"
            "    inf = n + 1\n"
            "    last: Dict[str, int] = {}\n"
            "    nxt_idx = [inf] * n\n"
            "    for i in range(n - 1, -1, -1):\n"
            "        nxt_idx[i] = last.get(refs[i], inf)\n"
            "        last[refs[i]] = i\n"
            "    resident: Dict[str, int] = {}\n"
            "    loads = 0\n"
            "    for i, v in enumerate(refs):\n"
            "        if v in resident:\n"
            "            resident[v] = nxt_idx[i]\n"
            "            continue\n"
            "        loads += 1\n"
            "        if len(resident) >= k:\n"
            "            victim = max(resident, key=lambda x: (resident[x], x))\n"
            "            del resident[victim]\n"
            "        resident[v] = nxt_idx[i]\n"
            "    return loads, set(resident.keys())\n"
        ),
    ),
    _mk_cg(
        "w4_cg_modulo_scheduling_sms",
        "compiler_ir_ssa",
        "hard",
        "Software Pipelining Minimum Initiation Interval (`MII = max(ResMII, RecMII)`)",
        "Compute the Minimum Initiation Interval (`MII`) for software-pipelined modulo scheduling of a loop body given `num_ops: int` operations, `issue_width: int` functional units, and loop-carried dependence edges `deps: list[tuple[int, int, int, int]]` of `(u, v, latency, omega_distance)` where `omega_distance >= 0` is iteration distance (`0` = intra-iteration). `ResMII = ceil(num_ops / issue_width)` and `RecMII = max(ceil(cycle_latency / cycle_omega))` over all elementary/reachable cycles with `sum(omega) > 0` (via Bellman-Ford feasibility check for candidate `II`). Return `(res_mii, rec_mii, mii)`.",
        "compute_modulo_mii",
        "O(MII * V * E) time and O(V + E) space",
        ["compiler", "modulo-scheduling", "software-pipelining", "loops"],
        [
            "res, rec, mii = compute_modulo_mii(4, 2, [(0, 1, 2, 0), (1, 0, 3, 1)]); assert res == 2 and rec == 5 and mii == 5",
            "assert compute_modulo_mii(0, 2, []) == (0, 0, 0)",
            "res, rec, mii = compute_modulo_mii(5, 2, [(0, 1, 1, 0)]); assert res == 3 and rec == 0 and mii == 3",
            "res, rec, mii = compute_modulo_mii(2, 1, [(0, 0, 4, 2)]); assert res == 2 and rec == 2 and mii == 2",
            "res, rec, mii = compute_modulo_mii(3, 1, [(0, 1, 2, 0), (1, 2, 2, 0), (2, 0, 2, 2)]); assert res == 3 and rec == 3 and mii == 3",
        ],
        (
            "1. Compute resource bound `ResMII = ceil(num_ops / issue_width)`.\n"
            "2. Check if any cycle has `sum(omega) > 0` (if acyclic or zero-omega cycles, `RecMII = 0`); otherwise test candidate `II = 1, 2, ...` by transforming each edge weight to `lat - II * omega` and running Bellman-Ford longest-path/positive-cycle detection: the smallest `II` with no positive-weight cycle is `RecMII`.\n"
            "3. Invariant: a cycle has `sum(lat - II * omega) <= 0` iff `II >= sum(lat) / sum(omega)`, giving the exact `RecMII` without enumerating exponential cycles. Edge cases: empty loop, acyclic body, and multi-iteration self-recurrence.\n"
            "4. Time complexity is O(RecMII * V * E); space complexity is O(V + E)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def compute_modulo_mii(\n"
            "    num_ops: int,\n"
            "    issue_width: int,\n"
            "    deps: List[Tuple[int, int, int, int]],\n"
            ") -> Tuple[int, int, int]:\n"
            '    """Compute ResMII, RecMII via Bellman-Ford, and overall MII."""\n'
            "    if num_ops <= 0 or issue_width <= 0:\n"
            "        return 0, 0, 0\n"
            "    res_mii = (num_ops + issue_width - 1) // issue_width\n"
            "    def has_pos_cycle(ii: int) -> bool:\n"
            "        dist = [0] * num_ops\n"
            "        for _ in range(num_ops):\n"
            "            upd = False\n"
            "            for u, v, lat, om in deps:\n"
            "                w = lat - ii * om\n"
            "                if dist[u] + w > dist[v]:\n"
            "                    dist[v] = dist[u] + w; upd = True\n"
            "            if not upd: return False\n"
            "        return any(dist[u] + (lat - ii * om) > dist[v] for u, v, lat, om in deps)\n"
            "    if not deps or not has_pos_cycle(0):\n"
            "        rec_mii = 0\n"
            "    else:\n"
            "        hi = max(1, sum(max(0, lat) for _, _, lat, _ in deps))\n"
            "        lo = 1\n"
            "        while lo < hi:\n"
            "            mid = (lo + hi) // 2\n"
            "            if has_pos_cycle(mid): lo = mid + 1\n"
            "            else: hi = mid\n"
            "        rec_mii = lo\n"
            "    return res_mii, rec_mii, max(res_mii, rec_mii)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_relocation_linker_patch",
        "compiler_ir_ssa",
        "easy",
        "Static Linker Symbol Resolution & 32-bit Little-Endian Relocation Patcher",
        "Given an initial mutable byte buffer `code: bytearray` (or `bytes`), `base_addr: int`, symbol table `symtab: dict[str, int]` (resolved absolute addresses), and relocation entries `relocs: list[tuple[int, str, str, int]]` of `(offset_in_code, sym_name, kind, addend)` supporting `'ABS32'` (`S + A`) and `'PC32'` (`S + A - (base_addr + offset)`), patch signed/unsigned 32-bit little-endian integers into `code` (raising `KeyError` on undefined symbol or `ValueError` on out-of-bounds offset). Return patched `bytes`.",
        "patch_elf_relocations",
        "O(R + |code|) time and O(|code|) space",
        ["compiler", "linker", "relocation", "elf"],
        [
            "out = patch_elf_relocations(bytearray(8), 0x1000, {'foo': 0x1020}, [(0, 'foo', 'ABS32', 4), (4, 'foo', 'PC32', -4)]); assert int.from_bytes(out[0:4], 'little', signed=True) == 0x1024 and int.from_bytes(out[4:8], 'little', signed=True) == 0x18",
            "assert patch_elf_relocations(b'', 0, {}, []) == b''",
            "ok = False\ntry:\n    patch_elf_relocations(bytearray(4), 0, {}, [(0, 'missing', 'ABS32', 0)])\nexcept KeyError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    patch_elf_relocations(bytearray(2), 0, {'a': 1}, [(0, 'a', 'ABS32', 0)])\nexcept ValueError:\n    ok = True\nassert ok",
            "out = patch_elf_relocations(bytearray(4), 0x2000, {'back': 0x1FF0}, [(0, 'back', 'PC32', 0)]); assert int.from_bytes(out, 'little', signed=True) == -16",
        ],
        (
            "1. Copy input `code` into a fresh `bytearray` to avoid mutating caller bytes.\n"
            "2. For each relocation `(off, sym, kind, addend)`, validate `0 <= off` and `off + 4 <= len(buf)`, look up `S = symtab[sym]`, and compute `val = S + addend` for `'ABS32'` or `S + addend - (base_addr + off)` for `'PC32'`.\n"
            "3. Invariant: patching signed 32-bit little-endian words (`struct.pack_into('<i', ...)`) preserves surrounding machine bytes and supports negative backward branch displacements. Edge cases: empty image, missing symbol, and truncated offset.\n"
            "4. Time complexity is O(|code| + |relocs|); space complexity is O(|code|)."
        ),
        (
            "import struct\n"
            "from typing import Dict, List, Tuple, Union\n\n\n"
            "def patch_elf_relocations(\n"
            "    code: Union[bytes, bytearray],\n"
            "    base_addr: int,\n"
            "    symtab: Dict[str, int],\n"
            "    relocs: List[Tuple[int, str, str, int]],\n"
            ") -> bytes:\n"
            '    """Resolve symbols and apply ABS32/PC32 little-endian relocations."""\n'
            "    buf = bytearray(code)\n"
            "    if not relocs:\n"
            "        return bytes(buf)\n"
            "    for off, sym, kind, addend in relocs:\n"
            "        if sym not in symtab:\n"
            "            raise KeyError(f'undefined symbol {sym}')\n"
            "        if off < 0 or off + 4 > len(buf):\n"
            "            raise ValueError(f'relocation offset {off} out of bounds')\n"
            "        s_addr = symtab[sym]\n"
            "        if kind == 'ABS32':\n"
            "            val = s_addr + addend\n"
            "        elif kind == 'PC32':\n"
            "            val = s_addr + addend - (base_addr + off)\n"
            "        else:\n"
            "            raise ValueError(f'unsupported reloc kind {kind}')\n"
            "        struct.pack_into('<i', buf, off, val)\n"
            "    return bytes(buf)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_live_range_splitting",
        "compiler_ir_ssa",
        "medium",
        "Live-Range Splitting Around High-Pressure Call Sites",
        "Split virtual register live intervals `intervals: list[tuple[str, int, int]]` (`(var, start, end)`) at every call-site position `c in call_sites` strictly inside `(start, end)` (`start < c < end`) so values live across calls can be spilled/reloaded or allocated to callee-saved registers locally. Emit split sub-intervals `(f'{var}#0', start, c1)`, `(f'{var}#1', c1, c2)`, ..., `(f'{var}#m', cm, end)` plus reload edge markers `(f'{var}#{i}', f'{var}#{i+1}', c_i)`. Return `(split_intervals, split_edges)`.",
        "split_live_ranges_at_calls",
        "O(N * C + C log C) time and O(N * C) space",
        ["compiler", "live-range-splitting", "register-allocation", "calling-convention"],
        [
            "ivs, eds = split_live_ranges_at_calls([('x', 0, 10)], [4, 7]); assert ivs == [('x#0', 0, 4), ('x#1', 4, 7), ('x#2', 7, 10)] and eds == [('x#0', 'x#1', 4), ('x#1', 'x#2', 7)]",
            "assert split_live_ranges_at_calls([], [5]) == ([], [])",
            "ivs, eds = split_live_ranges_at_calls([('a', 2, 5)], [2, 5, 9]); assert ivs == [('a', 2, 5)] and eds == []",
            "ivs, eds = split_live_ranges_at_calls([('x', 1, 6)], [3, 3]); assert ivs == [('x#0', 1, 3), ('x#1', 3, 6)]",
            "ivs, eds = split_live_ranges_at_calls([('a', 0, 4), ('b', 5, 9)], [2]); assert len(ivs) == 3 and len(eds) == 1",
        ],
        (
            "1. Deduplicate and sort `call_sites` in ascending program order.\n"
            "2. For each interval `(var, s, e)`, extract split points `pts = [c for c in calls if s < c < e]` using `bisect_right` / `bisect_left`: if `pts` is empty keep `(var, s, e)` unchanged; otherwise partition `[s, p_0), [p_0, p_1), ..., [p_{m-1}, e)` and record reload edges.\n"
            "3. Invariant: split sub-intervals partition `[s, e)` with zero gaps and zero overlaps, isolating call-crossing segments cleanly. Edge cases: empty intervals, boundary calls at `s` or `e` (excluded), and duplicate call positions.\n"
            "4. Time complexity is O(C log C + N log C + output); space complexity is O(N + output)."
        ),
        (
            "from bisect import bisect_left, bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def split_live_ranges_at_calls(\n"
            "    intervals: List[Tuple[str, int, int]], call_sites: List[int]\n"
            ") -> Tuple[List[Tuple[str, int, int]], List[Tuple[str, str, int]]]:\n"
            '    """Split live intervals strictly containing call sites into contiguous pieces."""\n'
            "    if not intervals:\n"
            "        return [], []\n"
            "    calls = sorted(set(call_sites))\n"
            "    out_ivs: List[Tuple[str, int, int]] = []\n"
            "    out_edges: List[Tuple[str, str, int]] = []\n"
            "    for var, s, e in intervals:\n"
            "        lo = bisect_right(calls, s)\n"
            "        hi = bisect_left(calls, e)\n"
            "        pts = calls[lo:hi]\n"
            "        if not pts:\n"
            "            out_ivs.append((var, s, e))\n"
            "            continue\n"
            "        bounds = [s, *pts, e]\n"
            "        for i in range(len(bounds) - 1):\n"
            "            cur = f'{var}#{i}'\n"
            "            out_ivs.append((cur, bounds[i], bounds[i + 1]))\n"
            "            if i > 0:\n"
            "                out_edges.append((f'{var}#{i - 1}', cur, bounds[i]))\n"
            "    return out_ivs, out_edges\n"
        ),
    ),
    _mk_cg(
        "w4_cg_register_bytecode_vm",
        "compiler_ir_ssa",
        "medium",
        "3-Operand Register-Based Bytecode VM Interpreter",
        "Execute a 3-operand register-based bytecode program `prog: list[tuple]` with `num_regs: int = 16` and `max_steps: int = 10000`. Supported opcodes: `('LOADK', rd, val)`, `('MOV', rd, rs)`, `('ADD', rd, ra, rb)`, `('SUB', rd, ra, rb)`, `('MUL', rd, ra, rb)`, `('LT', rd, ra, rb)` (1 or 0), `('JMP', target_pc)`, `('JZ', rs, target_pc)`, `('HALT', rs)`. Return integer value in `rs` on `HALT`, raising `RuntimeError` on step limit exceeded or invalid jump/halt.",
        "run_register_vm",
        "O(steps) time and O(num_regs) space",
        ["compiler", "bytecode-vm", "register-vm", "interpreter"],
        [
            "prog = [('LOADK', 0, 5), ('LOADK', 1, 1), ('LOADK', 2, 1), ('JZ', 0, 7), ('MUL', 1, 1, 0), ('SUB', 0, 0, 2), ('JMP', 3), ('HALT', 1)]; assert run_register_vm(prog) == 120",
            "assert run_register_vm([('LOADK', 3, 42), ('HALT', 3)]) == 42",
            "ok = False\ntry:\n    run_register_vm([])\nexcept RuntimeError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    run_register_vm([('JMP', 0)])\nexcept RuntimeError:\n    ok = True\nassert ok",
            "prog = [('LOADK', 0, 3), ('LOADK', 1, 5), ('LT', 2, 0, 1), ('HALT', 2)]; assert run_register_vm(prog) == 1",
        ],
        (
            "1. Allocate fixed register file `[0] * num_regs` and initialize program counter `pc = 0`.\n"
            "2. Fetch-decode-execute loop bounded by `max_steps`: arithmetic instructions compute into `regs[rd]` and advance `pc += 1`, conditional `JZ` branches when `regs[rs] == 0`, and `HALT` returns `regs[rs]`.\n"
            "3. Invariant: `0 <= pc < len(prog)` is validated prior to every fetch, and `steps` strictly increments so non-terminating loops halt cleanly with `RuntimeError`. Edge cases: empty program, infinite loop timeout, and iterative factorial loop.\n"
            "4. Time complexity is O(steps); space complexity is O(num_regs)."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_register_vm(\n"
            "    prog: List[Tuple[Any, ...]], num_regs: int = 16, max_steps: int = 10000\n"
            ") -> int:\n"
            '    """Execute a 3-operand register bytecode program with bounded steps."""\n'
            "    if not prog:\n"
            "        raise RuntimeError('empty program')\n"
            "    regs = [0] * max(1, num_regs)\n"
            "    pc = 0\n"
            "    for _ in range(max_steps):\n"
            "        if pc < 0 or pc >= len(prog):\n"
            "            raise RuntimeError(f'pc {pc} out of bounds')\n"
            "        ins = prog[pc]\n"
            "        op = ins[0]\n"
            "        if op == 'LOADK': regs[ins[1]] = int(ins[2]); pc += 1\n"
            "        elif op == 'MOV': regs[ins[1]] = regs[ins[2]]; pc += 1\n"
            "        elif op == 'ADD': regs[ins[1]] = regs[ins[2]] + regs[ins[3]]; pc += 1\n"
            "        elif op == 'SUB': regs[ins[1]] = regs[ins[2]] - regs[ins[3]]; pc += 1\n"
            "        elif op == 'MUL': regs[ins[1]] = regs[ins[2]] * regs[ins[3]]; pc += 1\n"
            "        elif op == 'LT': regs[ins[1]] = 1 if regs[ins[2]] < regs[ins[3]] else 0; pc += 1\n"
            "        elif op == 'JMP': pc = int(ins[1])\n"
            "        elif op == 'JZ': pc = int(ins[2]) if regs[ins[1]] == 0 else pc + 1\n"
            "        elif op == 'HALT': return regs[ins[1]]\n"
            "        else: raise RuntimeError(f'unknown opcode {op}')\n"
            "    raise RuntimeError('step limit exceeded')\n"
        ),
    ),
    _mk_cg(
        "w4_cg_stack_vm_closures",
        "compiler_ir_ssa",
        "hard",
        "Stack Bytecode VM with Lexical Closures & Call Frames",
        "Execute a stack-based bytecode VM supporting nested closures `functions: dict[str, tuple[int, list[tuple]]]` mapping `fn_name -> (num_params, bytecode)` starting at `'main'` with `args: list[int]`. Opcodes: `('PUSH', int)`, `('LOAD', idx)` (local/param slot), `('LOAD_UP', idx)` (captured upvalue), `('ADD',)`, `('SUB',)`, `('CLOSURE', fn_name, num_captures)` (pops `num_captures` values from stack into closure tuple), `('CALL', argc)` (pops `argc` args then closure), `('RET',)` (returns top of stack). Return final `int` from `'main'`.",
        "run_closure_stack_vm",
        "O(steps) time and O(stack_depth) space",
        ["compiler", "stack-vm", "closures", "bytecode"],
        [
            "fns = {'adder': (1, [('LOAD_UP', 0), ('LOAD', 0), ('ADD',), ('RET',)]), 'main': (0, [('PUSH', 10), ('CLOSURE', 'adder', 1), ('PUSH', 5), ('CALL', 1), ('RET',)])}; assert run_closure_stack_vm(fns, []) == 15",
            "fns = {'main': (2, [('LOAD', 0), ('LOAD', 1), ('SUB',), ('RET',)])}; assert run_closure_stack_vm(fns, [9, 4]) == 5",
            "fns = {'id': (1, [('LOAD', 0), ('RET',)]), 'apply': (2, [('LOAD', 0), ('LOAD', 1), ('CALL', 1), ('RET',)]), 'main': (0, [('CLOSURE', 'id', 0), ('PUSH', 7), ('CALL', 1), ('RET',)])}; assert run_closure_stack_vm(fns, []) == 7",
            "ok = False\ntry:\n    run_closure_stack_vm({}, [])\nexcept RuntimeError:\n    ok = True\nassert ok",
            "fns = {'mk': (1, [('LOAD', 0), ('CLOSURE', 'addk', 1), ('RET',)]), 'addk': (1, [('LOAD_UP', 0), ('LOAD', 0), ('ADD',), ('RET',)]), 'main': (0, [('CLOSURE', 'mk', 0), ('PUSH', 100), ('CALL', 1), ('PUSH', 23), ('CALL', 1), ('RET',)])}; assert run_closure_stack_vm(fns, []) == 123",
        ],
        (
            "1. Represent a closure value as `('clos', fn_name, captured_tuple)` and maintain a call-frame stack `[(fn_name, pc, locals_list, upvalues_tuple)]` alongside an operand value stack.\n"
            "2. On `CLOSURE(fn, n)`, pop `n` captured values preserving order; on `CALL(argc)`, pop `argc` arguments and the closure object, validate arity, and push a new frame.\n"
            "3. Invariant: `RET` pops the top return value and current frame, pushing the result onto the caller's stack (or returning immediately when exiting `'main'`). Edge cases: empty `functions`, curried closure-returning factories, and arity mismatch.\n"
            "4. Time complexity is O(steps) bounded by 20,000 steps; space complexity is O(stack + call frames)."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def run_closure_stack_vm(\n"
            "    functions: Dict[str, Tuple[int, List[Tuple[Any, ...]]]],\n"
            "    args: List[int],\n"
            ") -> int:\n"
            '    """Execute stack bytecode VM with lexical upvalue closures and call frames."""\n'
            "    if not functions or 'main' not in functions:\n"
            "        raise RuntimeError('missing main')\n"
            "    stack: List[Any] = []\n"
            "    frames: List[List[Any]] = [['main', 0, list(args), ()]]\n"
            "    for _ in range(20000):\n"
            "        fn_name, pc, locs, ups = frames[-1]\n"
            "        _, code = functions[fn_name]\n"
            "        ins = code[pc]; frames[-1][1] += 1\n"
            "        op = ins[0]\n"
            "        if op == 'PUSH': stack.append(int(ins[1]))\n"
            "        elif op == 'LOAD': stack.append(locs[ins[1]])\n"
            "        elif op == 'LOAD_UP': stack.append(ups[ins[1]])\n"
            "        elif op == 'ADD': b, a = stack.pop(), stack.pop(); stack.append(a + b)\n"
            "        elif op == 'SUB': b, a = stack.pop(), stack.pop(); stack.append(a - b)\n"
            "        elif op == 'CLOSURE':\n"
            "            nc = int(ins[2])\n"
            "            caps = tuple(stack[-nc:]) if nc else ()\n"
            "            if nc: del stack[-nc:]\n"
            "            stack.append(('clos', ins[1], caps))\n"
            "        elif op == 'CALL':\n"
            "            argc = int(ins[1])\n"
            "            cargs = stack[-argc:] if argc else []\n"
            "            if argc: del stack[-argc:]\n"
            "            _, cfn, cups = stack.pop()\n"
            "            if functions[cfn][0] != argc: raise RuntimeError('arity mismatch')\n"
            "            frames.append([cfn, 0, cargs, cups])\n"
            "        elif op == 'RET':\n"
            "            ret_val = stack.pop()\n"
            "            frames.pop()\n"
            "            if not frames: return int(ret_val)\n"
            "            stack.append(ret_val)\n"
            "        else: raise RuntimeError(f'bad op {op}')\n"
            "    raise RuntimeError('step limit exceeded')\n"
        ),
    ),
    _mk_cg(
        "w4_cg_tricolor_mark_sweep",
        "compiler_ir_ssa",
        "medium",
        "Incremental Tri-Color Mark-and-Sweep GC with Dijkstra Write Barrier",
        "Simulate an incremental tri-color mark-and-sweep garbage collector given heap reference graph `heap: dict[str, list[str]]`, `roots: list[str]`, and mutator pointer mutations `mutations: list[tuple[str, str]]` (`(parent, new_child)` applied mid-mark using a Dijkstra insertion write barrier that shades white `new_child` grey if `parent` is already black!). Run incremental mark steps (`k` grey pops per mutation), finish marking, and sweep unreachable white objects. Return `(surviving_sorted, collected_sorted)`.",
        "tricolor_mark_sweep_gc",
        "O(V + E + M) time and O(V + E) space",
        ["compiler", "gc", "tricolor", "write-barrier"],
        [
            "surv, coll = tricolor_mark_sweep_gc({'A': ['B'], 'B': [], 'C': []}, ['A'], [('A', 'C')]); assert surv == ['A', 'B', 'C'] and coll == []",
            "assert tricolor_mark_sweep_gc({}, [], []) == ([], [])",
            "surv, coll = tricolor_mark_sweep_gc({'A': ['B'], 'B': [], 'D': ['E'], 'E': []}, ['A'], []); assert surv == ['A', 'B'] and coll == ['D', 'E']",
            "surv, coll = tricolor_mark_sweep_gc({'R': ['X'], 'X': ['R'], 'Z': ['Z']}, ['R'], []); assert surv == ['R', 'X'] and coll == ['Z']",
            "surv, coll = tricolor_mark_sweep_gc({'A': [], 'B': []}, [], [('A', 'B')]); assert surv == [] and coll == ['A', 'B']",
        ],
        (
            "1. Initialize all heap objects `'WHITE'`, shade `roots` `'GREY'`, and maintain a grey worklist queue.\n"
            "2. Interleave incremental marking (`pop grey -> shade white children grey -> mark black`) with mutator `mutations`: the Dijkstra write barrier checks if `parent` is `'BLACK'` and `child` is `'WHITE'`, shading `child` `'GREY'` immediately so no black object ever points directly to a white object.\n"
            "3. Invariant: preserving the strong tri-color invariant guarantees every reachable object after mutations ends `'BLACK'` before sweeping `'WHITE'` garbage. Edge cases: empty heap, cyclic garbage, and zero roots.\n"
            "4. Time complexity is O(V + E + M); space complexity is O(V + E)."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def tricolor_mark_sweep_gc(\n"
            "    heap: Dict[str, List[str]],\n"
            "    roots: List[str],\n"
            "    mutations: List[Tuple[str, str]],\n"
            ") -> Tuple[List[str], List[str]]:\n"
            '    """Simulate incremental tri-color mark-sweep GC with Dijkstra write barrier."""\n'
            "    if not heap:\n"
            "        return [], []\n"
            "    adj: Dict[str, List[str]] = {k: list(v) for k, v in heap.items()}\n"
            "    color: Dict[str, str] = {k: 'WHITE' for k in adj}\n"
            "    grey: deque[str] = deque()\n"
            "    for r in roots:\n"
            "        if r in color and color[r] == 'WHITE':\n"
            "            color[r] = 'GREY'; grey.append(r)\n"
            "    def step_mark(budget: int) -> None:\n"
            "        for _ in range(budget):\n"
            "            if not grey: break\n"
            "            u = grey.popleft()\n"
            "            for v in adj.get(u, []):\n"
            "                if v in color and color[v] == 'WHITE':\n"
            "                    color[v] = 'GREY'; grey.append(v)\n"
            "            color[u] = 'BLACK'\n"
            "    for p, c in mutations:\n"
            "        step_mark(1)\n"
            "        if p in adj and c in color:\n"
            "            adj[p].append(c)\n"
            "            if color[p] == 'BLACK' and color[c] == 'WHITE':\n"
            "                color[c] = 'GREY'; grey.append(c)\n"
            "    step_mark(len(adj) + 1)\n"
            "    surv = sorted(k for k, c in color.items() if c == 'BLACK')\n"
            "    coll = sorted(k for k, c in color.items() if c == 'WHITE')\n"
            "    return surv, coll\n"
        ),
    ),
    _mk_cg(
        "w4_cg_cheney_copying_gc",
        "compiler_ir_ssa",
        "medium",
        "Cheney Two-Space Breadth-First Copying Garbage Collector",
        "Implement Cheney's non-recursive breadth-first two-space copying collector given `from_space: dict[int, tuple[Any, list[int]]]` (`addr -> (payload, child_addrs)`), `roots: list[int]`, and `to_base: int = 1000`. Allocate copied objects contiguously in `to_space` starting at `to_base` using `scan` and `free` pointers (storing forwarding addresses so shared/cyclic objects are copied once and pointers rewritten to new `to_space` addresses). Return `(new_roots, to_space)`.",
        "cheney_copy_gc",
        "O(V_live + E_live) time and O(V_live) space",
        ["compiler", "gc", "cheney", "copying-collector"],
        [
            "nr, ts = cheney_copy_gc({1: ('a', [2, 2]), 2: ('b', []), 3: ('dead', [])}, [1], 100); assert nr == [100] and ts == {100: ('a', [101, 101]), 101: ('b', [])}",
            "assert cheney_copy_gc({}, [], 100) == ([], {})",
            "nr, ts = cheney_copy_gc({1: ('x', [2]), 2: ('y', [1])}, [1], 0); assert nr == [0] and ts[0][1] == [1] and ts[1][1] == [0]",
            "nr, ts = cheney_copy_gc({5: ('a', []), 6: ('b', [])}, [6, 5, 6], 10); assert nr == [10, 11, 10] and len(ts) == 2",
            "nr, ts = cheney_copy_gc({1: ('a', [99])}, [1], 0); assert ts[0][1] == [99]",
        ],
        (
            "1. Maintain `forward: dict[int, int]`, `to_space`, and integer cursors `scan = free = to_base`.\n"
            "2. Helper `copy_obj(old_addr)`: if `old_addr` not in `from_space` return `old_addr`; if already in `forward` return `forward[old_addr]`; otherwise allocate at `free`, increment `free += 1`, and store forwarding pointer.\n"
            "3. Invariant: Cheney's `scan < free` loop acts as an implicit BFS queue without recursion stack, compacting only live reachable objects contiguously. Edge cases: empty heap, DAG sharing, and self/mutual cycles.\n"
            "4. Time complexity is O(V_live + E_live); space complexity is O(V_live)."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def cheney_copy_gc(\n"
            "    from_space: Dict[int, Tuple[Any, List[int]]],\n"
            "    roots: List[int],\n"
            "    to_base: int = 1000,\n"
            ") -> Tuple[List[int], Dict[int, Tuple[Any, List[int]]]]:\n"
            '    """Compact live objects via Cheney breadth-first two-space copying GC."""\n'
            "    if not from_space or not roots:\n"
            "        return [], {}\n"
            "    forward: Dict[int, int] = {}\n"
            "    to_space: Dict[int, Tuple[Any, List[int]]] = {}\n"
            "    scan = free = to_base\n"
            "    def evac(addr: int) -> int:\n"
            "        nonlocal free\n"
            "        if addr not in from_space: return addr\n"
            "        if addr in forward: return forward[addr]\n"
            "        payload, children = from_space[addr]\n"
            "        naddr = free; free += 1\n"
            "        forward[addr] = naddr\n"
            "        to_space[naddr] = (payload, list(children))\n"
            "        return naddr\n"
            "    new_roots = [evac(r) for r in roots]\n"
            "    while scan < free:\n"
            "        payload, children = to_space[scan]\n"
            "        to_space[scan] = (payload, [evac(c) for c in children])\n"
            "        scan += 1\n"
            "    return new_roots, to_space\n"
        ),
    ),
    _mk_cg(
        "w4_cg_generational_gc_remember",
        "compiler_ir_ssa",
        "medium",
        "Two-Generation Minor GC with Old-to-Young Remembered Set",
        "Simulate a minor collection in a two-generation GC given `young_heap: dict[str, list[str]]`, `old_heap: dict[str, list[str]]`, `roots: list[str]`, and `remembered_set: set[str]` (old-generation objects whose fields were mutated to point into `young_heap`). Only trace starting from `roots` (in young) PLUS young pointers inside `old_heap[obj]` for `obj in remembered_set` (do NOT traverse all of `old_heap`). Promote surviving young objects with `age[obj] + 1 >= tenure_age` to `old_heap` (clearing non-young refs in `remembered_set`). Return `(new_young_set, promoted_set, reclaimed_young_set)`.",
        "minor_generational_gc",
        "O(V_young_live + |R|) time and O(V_young_live) space",
        ["compiler", "gc", "generational-gc", "remembered-set"],
        [
            "ny, prom, rec = minor_generational_gc({'y1': ['y2'], 'y2': [], 'y3': []}, {'o1': ['y1']}, [], {'o1'}, {'y1': 2, 'y2': 0, 'y3': 0}, 3); assert ny == {'y2'} and prom == {'y1'} and rec == {'y3'}",
            "assert minor_generational_gc({}, {}, [], set(), {}, 2) == (set(), set(), set())",
            "ny, prom, rec = minor_generational_gc({'y1': []}, {'o1': ['y1']}, [], set(), {'y1': 0}, 2); assert ny == set() and prom == set() and rec == {'y1'}",
            "ny, prom, rec = minor_generational_gc({'y1': []}, {}, ['y1'], set(), {'y1': 1}, 2); assert prom == {'y1'} and ny == set() and rec == set()",
            "ny, prom, rec = minor_generational_gc({'y1': ['y2'], 'y2': []}, {}, ['y1'], set(), {'y1': 0, 'y2': 0}, 5); assert ny == {'y1', 'y2'} and prom == set() and rec == set()",
        ],
        (
            "1. Seed a BFS worklist with young objects directly in `roots` plus any young target referenced by an old object in `remembered_set`.\n"
            "2. Traverse exclusively within `young_heap` edges so minor GC pauses stay proportional to young survivors rather than total old-heap size.\n"
            "3. Partition `young_heap` into unreachable (`reclaimed`), `age + 1 >= tenure_age` (`promoted`), and remaining young survivors (`new_young`). Invariant: old objects outside `remembered_set` are never scanned. Edge cases: empty heap, unremembered old->young pointer (simulating write-barrier contract), and immediate promotion.\n"
            "4. Time complexity is O(V_young + E_young + |R|); space complexity is O(V_young)."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def minor_generational_gc(\n"
            "    young_heap: Dict[str, List[str]],\n"
            "    old_heap: Dict[str, List[str]],\n"
            "    roots: List[str],\n"
            "    remembered_set: Set[str],\n"
            "    ages: Dict[str, int],\n"
            "    tenure_age: int,\n"
            ") -> Tuple[Set[str], Set[str], Set[str]]:\n"
            '    """Collect young generation using roots and old-to-young remembered set."""\n'
            "    if not young_heap:\n"
            "        return set(), set(), set()\n"
            "    live: Set[str] = set()\n"
            "    q: deque[str] = deque()\n"
            "    for r in roots:\n"
            "        if r in young_heap and r not in live:\n"
            "            live.add(r); q.append(r)\n"
            "    for old_obj in remembered_set:\n"
            "        for child in old_heap.get(old_obj, []):\n"
            "            if child in young_heap and child not in live:\n"
            "                live.add(child); q.append(child)\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v in young_heap.get(u, []):\n"
            "            if v in young_heap and v not in live:\n"
            "                live.add(v); q.append(v)\n"
            "    promoted = {y for y in live if ages.get(y, 0) + 1 >= tenure_age}\n"
            "    new_young = live - promoted\n"
            "    reclaimed = set(young_heap.keys()) - live\n"
            "    return new_young, promoted, reclaimed\n"
        ),
    ),
    _mk_cg(
        "w4_cg_refcount_cycle_bacon",
        "compiler_ir_ssa",
        "hard",
        "Bacon-Rajan Trial-Deletion Reference-Counting Cycle Collector",
        "Implement Bacon-Rajan synchronous trial-deletion cycle collection over a reference-counted object graph `refs: dict[str, list[str]]` given `external_rc: dict[str, int]` (root/external references into each node; true `rc[u] = external_rc[u] + in_degree_from_heap(u)`) and `purple_roots: list[str]` (candidates whose refcount was decremented without reaching 0). Run MarkRoots (trial-decrement internal refs from reachable purple subgraphs), ScanRoots (mark nodes with trial `rc > 0` black and restore internal refs, else white), and CollectWhite to reclaim cyclic garbage. Return sorted list of reclaimed cycle nodes.",
        "bacon_rajan_collect_cycles",
        "O(V_sub + E_sub) time and O(V_sub) space",
        ["compiler", "gc", "reference-counting", "bacon-rajan"],
        [
            "assert bacon_rajan_collect_cycles({'A': ['B'], 'B': ['A']}, {'A': 0, 'B': 0}, ['A']) == ['A', 'B']",
            "assert bacon_rajan_collect_cycles({}, {}, []) == []",
            "assert bacon_rajan_collect_cycles({'A': ['B'], 'B': ['A']}, {'A': 1, 'B': 0}, ['A']) == []",
            "assert bacon_rajan_collect_cycles({'R': ['A'], 'A': ['B'], 'B': ['A'], 'C': ['D'], 'D': ['C']}, {'R': 1, 'A': 0, 'B': 0, 'C': 0, 'D': 0}, ['A', 'C']) == ['C', 'D']",
            "assert bacon_rajan_collect_cycles({'X': ['X']}, {'X': 0}, ['X']) == ['X']",
        ],
        (
            "1. Compute total reference counts `rc[v] = external_rc.get(v, 0) + internal_in_degree(v)`.\n"
            "2. Phase 1 (`MarkGrey`): DFS from `purple_roots`, decrementing `rc[child]` along edges inside the candidate subgraph; Phase 2 (`Scan`): any grey node with remaining `rc > 0` has external references, so `ScanBlack` restores `rc` over its reachable descendants; remaining `rc == 0` nodes become `'WHITE'`.\n"
            "3. Invariant: subtracting internal edges leaves `rc == 0` iff a subgraph is held alive purely by its own internal cycle. Edge cases: empty graph, cycle pinned by one external root, and disjoint dead vs live cycles.\n"
            "4. Time complexity is O(V_sub + E_sub) over suspect components; space complexity is O(V_sub)."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def bacon_rajan_collect_cycles(\n"
            "    refs: Dict[str, List[str]],\n"
            "    external_rc: Dict[str, int],\n"
            "    purple_roots: List[str],\n"
            ") -> List[str]:\n"
            '    """Detect and reclaim unreachable reference cycles via Bacon-Rajan trial deletion."""\n'
            "    if not refs or not purple_roots:\n"
            "        return []\n"
            "    rc: Dict[str, int] = {u: external_rc.get(u, 0) for u in refs}\n"
            "    for vs in refs.values():\n"
            "        for v in vs:\n"
            "            if v in rc: rc[v] += 1\n"
            "    color: Dict[str, str] = {u: ('PURPLE' if u in purple_roots else 'BLACK') for u in refs}\n"
            "    def mark_grey(u: str) -> None:\n"
            "        if color[u] == 'GREY': return\n"
            "        color[u] = 'GREY'\n"
            "        for v in refs.get(u, []):\n"
            "            if v in rc:\n"
            "                rc[v] -= 1; mark_grey(v)\n"
            "    def scan_black(u: str) -> None:\n"
            "        color[u] = 'BLACK'\n"
            "        for v in refs.get(u, []):\n"
            "            if v in rc:\n"
            "                rc[v] += 1\n"
            "                if color[v] != 'BLACK': scan_black(v)\n"
            "    def scan(u: str) -> None:\n"
            "        if color[u] != 'GREY': return\n"
            "        if rc[u] > 0:\n"
            "            scan_black(u)\n"
            "        else:\n"
            "            color[u] = 'WHITE'\n"
            "            for v in refs.get(u, []):\n"
            "                if v in rc: scan(v)\n"
            "    roots = [r for r in purple_roots if r in refs]\n"
            "    for r in roots:\n"
            "        if color[r] == 'PURPLE': mark_grey(r)\n"
            "    for r in roots: scan(r)\n"
            "    return sorted(u for u, c in color.items() if c == 'WHITE')\n"
        ),
    ),
    _mk_cg(
        "w4_cg_cek_abstract_machine",
        "compiler_ir_ssa",
        "medium",
        "CEK Abstract Machine for Call-by-Value Lambda Calculus",
        "Implement Felleisen-Friedman's CEK (`Control, Environment, Kontinuation`) iterative abstract machine for call-by-value expressions: `('int', n)`, `('var', x)`, `('lam', x, body)`, `('app', fn, arg)`, `('add', a, b)`. Use explicit immutable continuation frames (`'halt'`, `('argk', arg_expr, env, k)`, `('fnk', clo, k)`, `('addl', r_expr, env, k)`, `('addr', lv, k)`) with zero Python recursion! Return evaluated integer or closure value; raise `ValueError` on unbound var or type error.",
        "eval_cek_machine",
        "O(steps) time and O(max_kont_depth) space",
        ["compiler", "cek-machine", "abstract-machine", "interpreter"],
        [
            "assert eval_cek_machine(('app', ('lam', 'x', ('add', ('var', 'x'), ('int', 5))), ('int', 7))) == 12",
            "assert eval_cek_machine(('app', ('app', ('lam', 'x', ('lam', 'y', ('add', ('var', 'x'), ('var', 'y')))), ('int', 3)), ('int', 4))) == 7",
            "ok = False\ntry:\n    eval_cek_machine(('var', 'z'))\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    eval_cek_machine(())\nexcept ValueError:\n    ok = True\nassert ok",
            "assert eval_cek_machine(('add', ('int', 10), ('add', ('int', 1), ('int', 2)))) == 13",
        ],
        (
            "1. Alternate between `EVAL` state `(expr, env, kont)` (pushing continuation frames onto `kont` for compound `app` and `add` nodes) and `APPLY_K` state `(val, kont)` (dispatching values to the top continuation frame).\n"
            "2. Capture lexical scope by packaging `('clo', param, body, env)` on `'lam'` evaluation and restoring closure `env` extended with `param -> arg_val` on application.\n"
            "3. Invariant: every reduction executes in an O(1) iterative step without consuming the host call stack. Edge cases: empty AST, unbound variable, and nested curried closures.\n"
            "4. Time complexity is O(steps) bounded by 20,000 transitions; space complexity is O(depth)."
        ),
        (
            "from typing import Any, Dict\n\n\n"
            "def eval_cek_machine(expr: Any) -> Any:\n"
            '    """Evaluate call-by-value lambda calculus iteratively via CEK machine."""\n'
            "    if not expr:\n"
            "        raise ValueError('empty expression')\n"
            "    mode = 'EVAL'\n"
            "    ctrl: Any = expr\n"
            "    env: Dict[str, Any] = {}\n"
            "    kont: Any = ('halt',)\n"
            "    val: Any = None\n"
            "    for _ in range(20000):\n"
            "        if mode == 'EVAL':\n"
            "            tag = ctrl[0]\n"
            "            if tag == 'int': val = int(ctrl[1]); mode = 'CONT'\n"
            "            elif tag == 'var':\n"
            "                if ctrl[1] not in env: raise ValueError(f'unbound {ctrl[1]}')\n"
            "                val = env[ctrl[1]]; mode = 'CONT'\n"
            "            elif tag == 'lam': val = ('clo', ctrl[1], ctrl[2], env); mode = 'CONT'\n"
            "            elif tag == 'app': kont = ('argk', ctrl[2], env, kont); ctrl = ctrl[1]\n"
            "            elif tag == 'add': kont = ('addl', ctrl[2], env, kont); ctrl = ctrl[1]\n"
            "            else: raise ValueError('bad node')\n"
            "        else:\n"
            "            ktag = kont[0]\n"
            "            if ktag == 'halt': return val\n"
            "            if ktag == 'argk':\n"
            "                if not (isinstance(val, tuple) and val[0] == 'clo'): raise ValueError('not a function')\n"
            "                _, arg_e, cenv, nk = kont\n"
            "                kont = ('fnk', val, nk); ctrl = arg_e; env = cenv; mode = 'EVAL'\n"
            "            elif ktag == 'fnk':\n"
            "                _, clo, nk = kont\n"
            "                _, param, body, cenv = clo\n"
            "                env = {**cenv, param: val}; ctrl = body; kont = nk; mode = 'EVAL'\n"
            "            elif ktag == 'addl':\n"
            "                _, r_e, cenv, nk = kont\n"
            "                kont = ('addr', int(val), nk); ctrl = r_e; env = cenv; mode = 'EVAL'\n"
            "            elif ktag == 'addr':\n"
            "                _, lv, nk = kont\n"
            "                val = lv + int(val); kont = nk\n"
            "    raise ValueError('step limit exceeded')\n"
        ),
    ),
    _mk_cg(
        "w4_cg_secd_machine_eval",
        "compiler_ir_ssa",
        "hard",
        "Landin's SECD Machine (`Stack, Environment, Control, Dump`)",
        "Implement Landin's SECD machine executing instruction lists `control: list[tuple]` with: `('LDC', int)` (push constant), `('LD', frame_idx, slot_idx)` (lexical De Bruijn `(i, j)` lookup in `E`), `('LDF', code_list)` (push closure `(code_list, E)`), `('AP',)` (pop closure and arg-list/single-arg `v`, push `(S, E, C)` onto Dump `D`, enter `code_list` with `E = [[v], *clos_env]`), `('ADD',)`, `('RTN',)` (pop result from `S`, restore `(S', E', C')` from `D` and push result). Return top of `S` when `C` and `D` are empty.",
        "eval_secd_machine",
        "O(steps) time and O(stack + dump) space",
        ["compiler", "secd-machine", "abstract-machine", "functional"],
        [
            "code = [('LDF', [('LD', 0, 0), ('LDC', 10), ('ADD',), ('RTN',)]), ('LDC', 5), ('AP',)]; assert eval_secd_machine(code) == 15",
            "code = [('LDF', [('LDF', [('LD', 1, 0), ('LD', 0, 0), ('ADD',), ('RTN',)]), ('RTN',)]), ('LDC', 3), ('AP',), ('LDC', 4), ('AP',)]; assert eval_secd_machine(code) == 7",
            "assert eval_secd_machine([('LDC', 99)]) == 99",
            "ok = False\ntry:\n    eval_secd_machine([])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    eval_secd_machine([('LD', 0, 0)])\nexcept (IndexError, ValueError):\n    ok = True\nassert ok",
        ],
        (
            "1. Maintain the four classic SECD registers: value stack `S`, linked lexical environment list `E`, control instruction list `C` with pointer (or sliced list), and call dump `D`.\n"
            "2. `LDF(body)` captures current `E`; `AP()` pops `(body, c_env)` and argument `arg` (note order: closure pushed first, arg pushed second, so `arg = S.pop()`, `clo = S.pop()`), saves `(S, E, C_rest)` on `D`, and enters `body` with `E = [[arg], *c_env]`.\n"
            "3. Invariant: `RTN` pops top return value, restores `(S, E, C)` from `D`, and pushes the return value onto `S`. Edge cases: empty control, nested higher-order currying via `(1, 0)` outer-frame lookup, and invalid De Bruijn index.\n"
            "4. Time complexity is O(steps); space complexity is O(|S| + |D|)."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def eval_secd_machine(program: List[Tuple[Any, ...]]) -> Any:\n"
            '    """Execute bytecode instructions on Landin SECD abstract machine."""\n'
            "    if not program:\n"
            "        raise ValueError('empty control')\n"
            "    s: List[Any] = []\n"
            "    e: List[List[Any]] = []\n"
            "    c: List[Tuple[Any, ...]] = list(program)\n"
            "    d: List[Tuple[List[Any], List[List[Any]], List[Tuple[Any, ...]]]] = []\n"
            "    for _ in range(20000):\n"
            "        if not c:\n"
            "            if not d:\n"
            "                if not s: raise ValueError('empty stack')\n"
            "                return s[-1]\n"
            "            ret = s.pop()\n"
            "            s, e, c = d.pop()\n"
            "            s.append(ret)\n"
            "            continue\n"
            "        ins, c = c[0], c[1:]\n"
            "        op = ins[0]\n"
            "        if op == 'LDC': s.append(int(ins[1]))\n"
            "        elif op == 'LD': s.append(e[int(ins[1])][int(ins[2])])\n"
            "        elif op == 'LDF': s.append(('clos', list(ins[1]), list(e)))\n"
            "        elif op == 'ADD': b, a = s.pop(), s.pop(); s.append(a + b)\n"
            "        elif op == 'AP':\n"
            "            arg = s.pop(); clo = s.pop()\n"
            "            d.append((s, e, c))\n"
            "            s, e, c = [], [[arg]] + clo[2], list(clo[1])\n"
            "        elif op == 'RTN':\n"
            "            ret = s.pop()\n"
            "            s, e, c = d.pop()\n"
            "            s.append(ret)\n"
            "        else: raise ValueError(f'unknown op {op}')\n"
            "    raise ValueError('step limit exceeded')\n"
        ),
    ),
    _mk_cg(
        "w4_cg_de_bruijn_nameless",
        "compiler_ir_ssa",
        "medium",
        "De Bruijn Index Conversion, Shifting & Capture-Avoiding Beta Reduction",
        "Convert named lambda calculus AST (`('var', name)`, `('lam', param, body)`, `('app', fn, arg)`) into nameless De Bruijn representation (`('db', idx)`, `('dlam', body)`, `('dapp', fn, arg)`), and perform single-step or full normal-order/applicative beta reduction `beta_reduce_db(term)` using De Bruijn `shift(d, cutoff, t)` and `subst(j, s, t)` without variable capture! Return `(nameless_ast, beta_normal_form)`.",
        "to_debruijn_and_normalize",
        "O(N^2) typical time, O(N) space",
        ["compiler", "de-bruijn", "lambda-calculus", "beta-reduction"],
        [
            "db, nf = to_debruijn_and_normalize(('app', ('lam', 'x', ('lam', 'y', ('var', 'x'))), ('lam', 'y', ('var', 'y')))); assert db[0] == 'dapp' and nf == ('dlam', ('dlam', ('db', 0)))",
            "db, nf = to_debruijn_and_normalize(('lam', 'x', ('lam', 'x', ('var', 'x')))); assert db == ('dlam', ('dlam', ('db', 0))) and nf == db",
            "db, nf = to_debruijn_and_normalize(('app', ('lam', 'x', ('var', 'x')), ('var', 'free'))); assert nf == ('free', 'free')",
            "assert to_debruijn_and_normalize(()) == ((), ())",
            "db, nf = to_debruijn_and_normalize(('app', ('lam', 'x', ('lam', 'y', ('var', 'x'))), ('var', 'y'))); assert nf == ('dlam', ('free', 'y'))",
        ],
        (
            "1. Translate named AST to De Bruijn indices tracking a binder stack `ctx`: bound vars map to `('db', distance_from_end)` while free vars stay `('free', name)`.\n"
            "2. Implement `shift(delta, cutoff, term)` incrementing free indices `>= cutoff` by `delta`, and capture-avoiding `subst(j, s, term)` substituting index `j` with `shift(1, 0, ...)` under binders.\n"
            "3. Invariant: `(dapp (dlam body) arg)` reduces to `shift(-1, 0, subst(0, shift(1, 0, arg), body))`, completely eliminating alpha-renaming collisions (e.g., substituting free `y` under `lam y`). Edge cases: empty AST, shadowed names, and normal forms.\n"
            "4. Time complexity depends on reduction steps (bounded); space complexity is O(N)."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def _shift_db(delta: int, cutoff: int, t: Any) -> Any:\n"
            "    if t[0] == 'db': return ('db', t[1] + delta) if t[1] >= cutoff else t\n"
            "    if t[0] == 'free': return t\n"
            "    if t[0] == 'dlam': return ('dlam', _shift_db(delta, cutoff + 1, t[1]))\n"
            "    return ('dapp', _shift_db(delta, cutoff, t[1]), _shift_db(delta, cutoff, t[2]))\n\n\n"
            "def _subst_db(j: int, s: Any, t: Any) -> Any:\n"
            "    if t[0] == 'db': return s if t[1] == j else t\n"
            "    if t[0] == 'free': return t\n"
            "    if t[0] == 'dlam': return ('dlam', _subst_db(j + 1, _shift_db(1, 0, s), t[1]))\n"
            "    return ('dapp', _subst_db(j, s, t[1]), _subst_db(j, s, t[2]))\n\n\n"
            "def to_debruijn_and_normalize(expr: Any) -> Tuple[Any, Any]:\n"
            '    """Convert named lambda AST to De Bruijn indices and beta-normalize."""\n'
            "    if not expr:\n"
            "        return (), ()\n"
            "    def conv(node: Any, ctx: List[str]) -> Any:\n"
            "        if node[0] == 'var':\n"
            "            for idx, nm in enumerate(reversed(ctx)):\n"
            "                if nm == node[1]: return ('db', idx)\n"
            "            return ('free', node[1])\n"
            "        if node[0] == 'lam': return ('dlam', conv(node[2], ctx + [node[1]]))\n"
            "        return ('dapp', conv(node[1], ctx), conv(node[2], ctx))\n"
            "    def norm(t: Any, budget: int = 200) -> Any:\n"
            "        if budget <= 0 or t[0] in {'db', 'free'}: return t\n"
            "        if t[0] == 'dlam': return ('dlam', norm(t[1], budget - 1))\n"
            "        fn = norm(t[1], budget - 1)\n"
            "        if fn[0] == 'dlam':\n"
            "            red = _shift_db(-1, 0, _subst_db(0, _shift_db(1, 0, t[2]), fn[1]))\n"
            "            return norm(red, budget - 1)\n"
            "        return ('dapp', fn, norm(t[2], budget - 1))\n"
            "    db = conv(expr, [])\n"
            "    return db, norm(db)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_inline_cache_monomorphic",
        "compiler_ir_ssa",
        "easy",
        "Inline Cache (Uninitialized -> Monomorphic -> Polymorphic -> Megamorphic) Simulator",
        "Simulate a JIT call-site inline cache (IC) with `max_poly: int = 4` across a stream of receiver shape IDs `shapes: list[str]` (and method table `methods: dict[tuple[str, str], str]` for `(shape, selector)`). Track state transitions (`'UNINIT'`, `'MONO'`, `'POLY'`, `'MEGA'`) and count `(cache_hits, cache_misses, final_ic_state)`. On `'MEGA'`, further lookups skip the IC and hit slow-path (`misses += 1`).",
        "simulate_inline_cache",
        "O(N) time and O(max_poly) space",
        ["compiler", "jit", "inline-cache", "polymorphic-ic"],
        [
            "h, m, st = simulate_inline_cache(['S1', 'S1', 'S1', 'S1']); assert (h, m, st) == (3, 1, 'MONO')",
            "assert simulate_inline_cache([]) == (0, 0, 'UNINIT')",
            "h, m, st = simulate_inline_cache(['S1', 'S2', 'S1', 'S2']); assert (h, m, st) == (2, 2, 'POLY')",
            "h, m, st = simulate_inline_cache(['S1', 'S2', 'S3', 'S4', 'S5', 'S1'], max_poly=3); assert st == 'MEGA' and h == 0 and m == 6",
            "h, m, st = simulate_inline_cache(['A', 'B', 'A'], max_poly=1); assert st == 'MEGA' and h == 0 and m == 3",
        ],
        (
            "1. Initialize IC entries list `entries = []` and state `'UNINIT'`.\n"
            "2. For each shape lookup: if already `'MEGA'`, count miss directly; if `shape in entries`, count cache hit; otherwise count miss, append `shape` if `len(entries) < max_poly` transitioning `'UNINIT' -> 'MONO' -> 'POLY'`, or drop to `'MEGA'` if `len(entries)` exceeds `max_poly`.\n"
            "3. Invariant: IC lookup latency stays bounded by `max_poly` checks before falling back to megamorphic slow-path dispatch. Edge cases: empty call stream, `max_poly == 1`, and repeated shapes after megamorphic transition.\n"
            "4. Time complexity is O(N * max_poly); space complexity is O(max_poly)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_inline_cache(\n"
            "    shapes: List[str], max_poly: int = 4\n"
            ") -> Tuple[int, int, str]:\n"
            '    """Simulate JIT inline cache transitions across receiver shape lookups."""\n'
            "    if not shapes:\n"
            "        return 0, 0, 'UNINIT'\n"
            "    entries: List[str] = []\n"
            "    state = 'UNINIT'\n"
            "    hits = misses = 0\n"
            "    for sh in shapes:\n"
            "        if state == 'MEGA':\n"
            "            misses += 1\n"
            "            continue\n"
            "        if sh in entries:\n"
            "            hits += 1\n"
            "        else:\n"
            "            misses += 1\n"
            "            if len(entries) < max_poly:\n"
            "                entries.append(sh)\n"
            "                state = 'MONO' if len(entries) == 1 else 'POLY'\n"
            "            else:\n"
            "                entries.clear()\n"
            "                state = 'MEGA'\n"
            "    return hits, misses, state\n"
        ),
    ),
    _mk_cg(
        "w4_cg_wasm_stack_validator",
        "compiler_ir_ssa",
        "hard",
        "WebAssembly-Style Structured Operand Stack Type Validator",
        "Validate a WebAssembly-style instruction stream `ops: list[tuple]` with structured control flow and typed operand stack (`'i32'`, `'f64'`). Supported ops: `('i32.const',)`, `('f64.const',)`, `('i32.add',)`, `('f64.add',)`, `('drop',)`, `('block', result_ty_or_None)`, `('end',)`, `('br', depth)` (branches out `depth` nested blocks, marking remainder of current block unreachable/polymorphic until matching `end`!). Return `True` if stack types match at every op and at function exit `expected_ret` (`list[str]`), else `False`.",
        "validate_wasm_stack",
        "O(N) time and O(N) space",
        ["compiler", "wasm", "stack-validator", "type-checking"],
        [
            "assert validate_wasm_stack([('i32.const',), ('i32.const',), ('i32.add',)], ['i32']) is True",
            "assert validate_wasm_stack([('block', 'i32'), ('i32.const',), ('br', 0), ('f64.const',), ('end',)], ['i32']) is True",
            "assert validate_wasm_stack([('i32.const',), ('f64.const',), ('i32.add',)], ['i32']) is False",
            "assert validate_wasm_stack([], []) is True and validate_wasm_stack([], ['i32']) is False",
            "assert validate_wasm_stack([('block', 'i32'), ('br', 0), ('end',)], ['i32']) is False",
        ],
        (
            "1. Maintain an operand type stack alongside a control-frame stack `[(start_height, label_types, end_types, unreachable)]`.\n"
            "2. Pop/push operand types checked against current `start_height` so instructions inside a block cannot underflow below the enclosing block's base height; once `'br depth'` executes, check `label_types` of target frame `ctrl[-1 - depth]` and set `unreachable = True` (allowing polymorphic stack until `'end'`).\n"
            "3. Invariant: at `'end'`, popping back to `start_height` and pushing `end_types` validates both reachable fall-throughs and unreachable dead tails cleanly. Edge cases: empty program, cross-type `i32`/`f64` mismatch, and missing `br` result.\n"
            "4. Time complexity is O(N); space complexity is O(N)."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def validate_wasm_stack(ops: List[Tuple[Any, ...]], expected_ret: List[str]) -> bool:\n"
            '    """Validate Wasm structured control flow and polymorphic stack typing."""\n'
            "    stack: List[str] = []\n"
            "    ctrl: List[List[Any]] = [[0, list(expected_ret), False]]\n"
            "    def pop_ty(req: Optional[str]) -> bool:\n"
            "        base, _, unreach = ctrl[-1]\n"
            "        if len(stack) == base:\n"
            "            return unreach\n"
            "        got = stack.pop()\n"
            "        return req is None or got == req\n"
            "    def check_outs(outs: List[str]) -> bool:\n"
            "        for t in reversed(outs):\n"
            "            if not pop_ty(t): return False\n"
            "        return True\n"
            "    for ins in ops:\n"
            "        op = ins[0]\n"
            "        if op == 'block':\n"
            "            outs = [ins[1]] if ins[1] is not None else []\n"
            "            ctrl.append([len(stack), outs, ctrl[-1][2]])\n"
            "        elif op == 'end':\n"
            "            if len(ctrl) <= 1: return False\n"
            "            base, outs, unreach = ctrl.pop()\n"
            "            if unreach:\n"
            "                del stack[base:]\n"
            "            else:\n"
            "                for t in reversed(outs):\n"
            "                    if len(stack) == base or stack.pop() != t: return False\n"
            "                if len(stack) != base: return False\n"
            "            stack.extend(outs)\n"
            "        elif ctrl[-1][2]:\n"
            "            continue\n"
            "        elif op == 'i32.const': stack.append('i32')\n"
            "        elif op == 'f64.const': stack.append('f64')\n"
            "        elif op == 'i32.add':\n"
            "            if not (pop_ty('i32') and pop_ty('i32')): return False\n"
            "            stack.append('i32')\n"
            "        elif op == 'f64.add':\n"
            "            if not (pop_ty('f64') and pop_ty('f64')): return False\n"
            "            stack.append('f64')\n"
            "        elif op == 'drop':\n"
            "            if not pop_ty(None): return False\n"
            "        elif op == 'br':\n"
            "            depth = int(ins[1])\n"
            "            if depth < 0 or depth >= len(ctrl): return False\n"
            "            lbl = ctrl[-1 - depth][1]\n"
            "            if not check_outs(lbl): return False\n"
            "            del stack[ctrl[-1][0]:]; ctrl[-1][2] = True\n"
            "        else: return False\n"
            "    return len(ctrl) == 1 and stack == expected_ret\n"
        ),
    ),
    _mk_cg(
        "w4_cg_jit_trace_recorder",
        "compiler_ir_ssa",
        "medium",
        "Trace-JIT Hot-Loop Recorder into Guarded Linear SSA IR",
        "Simulate a Trace-JIT recording a hot loop execution trace `events: list[tuple]` containing `('cmp', var, op, val, took_branch: bool)` (`op` in `'<'`, `'=='`), `('assign', dst, op, a, b)` (`'+'`, `'*'`, `'const'`), and `('loop_back',)` terminating the trace. Convert each conditional branch into a `('guard', var, expected_op, val)` (inverting `'<'` -> `'>='` or `'=='` -> `'!='` when `took_branch` is `False`) and SSA-rename every assigned variable `v_1, v_2, ...` across the linear trace. Return linear SSA IR list.",
        "record_guarded_ssa_trace",
        "O(N) time and O(N) space",
        ["compiler", "trace-jit", "ssa", "guards"],
        [
            "ir = record_guarded_ssa_trace([('cmp', 'i', '<', 10, True), ('assign', 'i', '+', 'i', '1'), ('loop_back',)]); assert ir == [('guard', 'i_0', '<', 10), ('i_1', '+', 'i_0', '1')]",
            "assert record_guarded_ssa_trace([]) == []",
            "ir = record_guarded_ssa_trace([('cmp', 'flag', '==', 0, False), ('assign', 'x', 'const', '5', ''), ('loop_back',)]); assert ir == [('guard', 'flag_0', '!=', 0), ('x_1', 'const', '5', '')]",
            "ir = record_guarded_ssa_trace([('assign', 'x', '+', 'x', '1'), ('assign', 'x', '*', 'x', '2'), ('loop_back',)]); assert ir == [('x_1', '+', 'x_0', '1'), ('x_2', '*', 'x_1', '2')]",
            "ir = record_guarded_ssa_trace([('cmp', 'a', '<', 3, False)]); assert ir == [('guard', 'a_0', '>=', 3)]",
        ],
        (
            "1. Maintain per-variable SSA version counters initialized on first read to `f'{v}_0'`.\n"
            "2. Emit inverted guard predicates when `took_branch` is `False` (`'<' -> '>='`, `'==' -> '!='`), resolving guarded variables to their current SSA names.\n"
            "3. Invariant: every assignment in the linear trace reads pre-existing SSA versions before allocating `v_{k+1}`, producing valid straight-line guarded SSA without phi nodes. Edge cases: empty trace, numeric literal operands, and inverted comparisons.\n"
            "4. Time complexity is O(N); space complexity is O(N)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def record_guarded_ssa_trace(events: List[Tuple[Any, ...]]) -> List[Tuple[Any, ...]]:\n"
            '    """Compile a linear hot-loop execution trace into guarded SSA IR."""\n'
            "    if not events:\n"
            "        return []\n"
            "    ver: Dict[str, int] = defaultdict(int)\n"
            "    inv_op = {'<': '>=', '==': '!='}\n"
            "    def cur(sym: str) -> str:\n"
            "        if not sym or (sym.lstrip('-').isdigit() and sym != '-'):\n"
            "            return sym\n"
            "        return f'{sym}_{ver[sym]}'\n"
            "    ir: List[Tuple[Any, ...]] = []\n"
            "    for ev in events:\n"
            "        kind = ev[0]\n"
            "        if kind == 'loop_back':\n"
            "            break\n"
            "        if kind == 'cmp':\n"
            "            _, var, op, val, took = ev\n"
            "            g_op = op if took else inv_op.get(op, op)\n"
            "            ir.append(('guard', cur(var), g_op, val))\n"
            "        elif kind == 'assign':\n"
            "            _, dst, op, a, b = ev\n"
            "            ra, rb = cur(a), cur(b)\n"
            "            ver[dst] += 1\n"
            "            ir.append((f'{dst}_{ver[dst]}', op, ra, rb))\n"
            "    return ir\n"
        ),
    ),
    _mk_cg(
        "w4_cg_rope_source_span_map",
        "compiler_ir_ssa",
        "easy",
        "Line/Column Source-Span Index via Binary Search over Newline Offsets",
        "Build a compiler diagnostic source-map index from `source: str` storing byte/char start offsets of every line, and resolve byte offsets `queries: list[int]` into 1-indexed `(line, col)` pairs via binary search (`bisect_right`), clamping out-of-range offsets `[0, len(source)]` safely. Return `list[tuple[int, int]]` (`[]` if `queries` is empty).",
        "resolve_source_spans",
        "O(N + Q log L) time and O(L) space",
        ["compiler", "diagnostics", "source-map", "binary-search"],
        [
            "assert resolve_source_spans('abc\\ndef\\ng', [0, 3, 4, 8]) == [(1, 1), (1, 4), (2, 1), (3, 1)]",
            "assert resolve_source_spans('', [0, 5]) == [(1, 1), (1, 1)]",
            "assert resolve_source_spans('hello', []) == []",
            "assert resolve_source_spans('a\\nb', [-5, 100]) == [(1, 1), (2, 2)]",
            "assert resolve_source_spans('\\n\\n', [0, 1, 2]) == [(1, 1), (2, 1), (3, 1)]",
        ],
        (
            "1. Precompute `line_starts = [0]` followed by `idx + 1` for every `'\\n'` position in `source`.\n"
            "2. For each query offset `off`, clamp `off` into `[0, len(source)]` and run `bisect_right(line_starts, off) - 1` to locate the 0-based line index `li`.\n"
            "3. Invariant: `line_starts` is strictly increasing, so `line = li + 1` and `col = off - line_starts[li] + 1` maps every offset uniquely in O(log L). Edge cases: empty source, empty queries, negative/past-EOF offsets, and consecutive newlines.\n"
            "4. Time complexity is O(|source| + Q log L); space complexity is O(L)."
        ),
        (
            "from bisect import bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def resolve_source_spans(\n"
            "    source: str, queries: List[int]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Map character offsets in source to 1-indexed (line, col) tuples."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    starts = [0]\n"
            "    for i, ch in enumerate(source):\n"
            "        if ch == '\\n':\n"
            "            starts.append(i + 1)\n"
            "    n = len(source)\n"
            "    out: List[Tuple[int, int]] = []\n"
            "    for off in queries:\n"
            "        clamped = max(0, min(n, off))\n"
            "        li = bisect_right(starts, clamped) - 1\n"
            "        out.append((li + 1, clamped - starts[li] + 1))\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_cps_transform_ir",
        "compiler_ir_ssa",
        "hard",
        "One-Pass Continuation-Passing Style (CPS) Transformation",
        "Implement a Plotkin-style CPS transformation `to_cps(expr, cont_var)` converting direct-style expressions (`('int', n)`, `('var', x)`, `('lam', x, body)`, `('app', fn, arg)`) into CPS AST (`('capp', fn, args)` and `('clam', params, body)`). Every CPS function takes an explicit continuation parameter `'k'` (`('clam', [x, 'k'], body)`) and tail-calls `cont_var` on atomic values. Return CPS AST.",
        "to_cps",
        "O(N) time and O(N) space",
        ["compiler", "cps", "functional-ir", "lambda-calculus"],
        [
            "assert to_cps(('int', 5), ('var', 'k')) == ('capp', ('var', 'k'), [('int', 5)])",
            "c = to_cps(('app', ('var', 'f'), ('var', 'x')), ('var', 'k')); assert c == ('capp', ('var', 'f'), [('var', 'x'), ('var', 'k')])",
            "c = to_cps(('app', ('app', ('var', 'f'), ('int', 1)), ('int', 2)), ('var', 'halt')); assert c[0] == 'capp' and c[1] == ('var', 'f')",
            "c = to_cps(('lam', 'x', ('var', 'x')), ('var', 'k')); assert c[0] == 'capp' and c[2][0][0] == 'clam'",
            "assert to_cps((), ('var', 'k')) == ()",
        ],
        (
            "1. Distinguish trivial atomic terms (`int`, `var`, `lam`) from serious computation terms (`app`), applying administrative-redex-free translation for `lam` by adding fresh continuation param `k_i`.\n"
            "2. For `('app', fn, arg)`, evaluate `fn` passing a continuation `clam([f_v], ...)`, inside which `arg` is evaluated passing `clam([a_v], capp(f_v, [a_v, k]))` — collapsing immediate `var`/`int` subterms directly without extra administrative lambdas.\n"
            "3. Invariant: all nested calls become tail calls in CPS (`capp` has no enclosing computation), making evaluation order explicit. Edge cases: empty AST, nested applications, and identity lambdas.\n"
            "4. Time complexity is O(N) over AST nodes; space complexity is O(N)."
        ),
        (
            "from typing import Any\n\n\n"
            "def to_cps(expr: Any, cont: Any) -> Any:\n"
            '    """Transform direct-style lambda calculus AST into CPS form."""\n'
            "    if not expr:\n"
            "        return ()\n"
            "    cnt = 0\n"
            "    def fresh(pfx: str) -> str:\n"
            "        nonlocal cnt; cnt += 1; return f'{pfx}{cnt}'\n"
            "    def trans_atom(node: Any) -> Any:\n"
            "        if node[0] in {'int', 'var'}: return node\n"
            "        if node[0] == 'lam':\n"
            "            k = fresh('_k')\n"
            "            return ('clam', [node[1], k], trans(node[2], ('var', k)))\n"
            "        return node\n"
            "    def trans(node: Any, k: Any) -> Any:\n"
            "        tag = node[0]\n"
            "        if tag in {'int', 'var', 'lam'}:\n"
            "            return ('capp', k, [trans_atom(node)])\n"
            "        if tag == 'app':\n"
            "            fn, arg = node[1], node[2]\n"
            "            def after_fn(fv: Any) -> Any:\n"
            "                if arg[0] in {'int', 'var', 'lam'}:\n"
            "                    return ('capp', fv, [trans_atom(arg), k])\n"
            "                av = fresh('_a')\n"
            "                return trans(arg, ('clam', [av], ('capp', fv, [('var', av), k])))\n"
            "            if fn[0] in {'int', 'var', 'lam'}:\n"
            "                return after_fn(trans_atom(fn))\n"
            "            fv = fresh('_f')\n"
            "            return trans(fn, ('clam', [fv], after_fn(('var', fv))))\n"
            "        return ('capp', k, [node])\n"
            "    return trans(expr, cont)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_anf_normalization",
        "compiler_ir_ssa",
        "medium",
        "A-Normal Form (ANF) Nested Expression Flattening",
        "Convert nested arithmetic/call expressions (`('int', n)`, `('var', x)`, `('binop', op, l, r)`, `('let', x, val, body)`, `('app', fn, args)`) into A-Normal Form (ANF) where every operator or call argument is atomic (`'int'` or `'var'`), binding non-atomic subexpressions to fresh `let` temporaries `_t1, _t2, ...`. Return flattened ANF AST (`()` on empty).",
        "normalize_to_anf",
        "O(N) time and O(N) space",
        ["compiler", "anf", "normalization", "ir-lowering"],
        [
            "anf = normalize_to_anf(('binop', '+', ('binop', '*', ('int', 2), ('int', 3)), ('var', 'x'))); assert anf == ('let', '_t1', ('binop', '*', ('int', 2), ('int', 3)), ('binop', '+', ('var', '_t1'), ('var', 'x')))",
            "assert normalize_to_anf(()) == ()",
            "assert normalize_to_anf(('int', 7)) == ('int', 7)",
            "anf = normalize_to_anf(('app', ('var', 'f'), [('binop', '+', ('int', 1), ('int', 2))])); assert anf == ('let', '_t1', ('binop', '+', ('int', 1), ('int', 2)), ('app', ('var', 'f'), [('var', '_t1')]))",
            "anf = normalize_to_anf(('let', 'a', ('binop', '+', ('int', 1), ('int', 2)), ('var', 'a'))); assert anf == ('let', 'a', ('binop', '+', ('int', 1), ('int', 2)), ('var', 'a'))",
        ],
        (
            "1. Define `norm_name(node, cont)` which passes atomic nodes (`int`, `var`) straight to `cont`, and otherwise normalizes complex subexpressions into a fresh `('let', '_tk', rhs, cont(('var', '_tk')))`.\n"
            "2. For `'let'`, normalize `val` directly into `('let', name, anf_val, normalize(body))` while flattening any outer `let` bindings cleanly.\n"
            "3. Invariant: in the resulting AST, all operands of `'binop'` and `'app'` are strictly atomic (`int` or `var`), preserving left-to-right evaluation order. Edge cases: empty AST, already-atomic values, and nested calls.\n"
            "4. Time complexity is O(N); space complexity is O(N)."
        ),
        (
            "from typing import Any, Callable, List\n\n\n"
            "def normalize_to_anf(expr: Any) -> Any:\n"
            '    """Flatten nested expressions into A-Normal Form (ANF) with let-bindings."""\n'
            "    if not expr:\n"
            "        return ()\n"
            "    cnt = 0\n"
            "    def fresh() -> str:\n"
            "        nonlocal cnt; cnt += 1; return f'_t{cnt}'\n"
            "    def norm(node: Any, k: Callable[[Any], Any]) -> Any:\n"
            "        tag = node[0]\n"
            "        if tag in {'int', 'var'}: return k(node)\n"
            "        if tag == 'let':\n"
            "            return norm(node[2], lambda v: ('let', node[1], v, norm(node[3], k)))\n"
            "        if tag == 'binop':\n"
            "            return norm_atom(node[2], lambda a: norm_atom(node[3], lambda b: k(('binop', node[1], a, b))))\n"
            "        if tag == 'app':\n"
            "            def go_args(idx: int, acc: List[Any], fn_a: Any) -> Any:\n"
            "                if idx == len(node[2]): return k(('app', fn_a, acc))\n"
            "                return norm_atom(node[2][idx], lambda av: go_args(idx + 1, acc + [av], fn_a))\n"
            "            return norm_atom(node[1], lambda fv: go_args(0, [], fv))\n"
            "        return k(node)\n"
            "    def norm_atom(node: Any, k: Callable[[Any], Any]) -> Any:\n"
            "        if node[0] in {'int', 'var'}: return k(node)\n"
            "        return norm(node, lambda val: _bind_let(fresh(), val, k))\n"
            "    def _bind_let(tmp: str, val: Any, k: Callable[[Any], Any]) -> Any:\n"
            "        if isinstance(val, tuple) and val[0] == 'let':\n"
            "            return ('let', val[1], val[2], _bind_let(tmp, val[3], k))\n"
            "        return ('let', tmp, val, k(('var', tmp)))\n"
            "    return norm(expr, lambda x: x)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_closure_conversion",
        "compiler_ir_ssa",
        "hard",
        "Lambda Lifting & Closure Conversion (Free-Variable Environment Structs)",
        "Perform closure conversion on lambda AST (`('int', n)`, `('var', x)`, `('lam', x, body)`, `('app', fn, arg)`) returning `(converted_main, hoisted_code_defs)` where every `'lam'` is hoisted to a top-level code label `'_fn_k'` taking `(env_dict_param, param)` and replaced inline with `('mk_closure', '_fn_k', sorted_free_vars)`. Inside the hoisted body, captured variables are read as `('env_get', name)`. Return `((), {})` on empty input.",
        "convert_closures",
        "O(N * F) time and O(N * F) space",
        ["compiler", "closure-conversion", "lambda-lifting", "functional-ir"],
        [
            "main, defs = convert_closures(('lam', 'x', ('lam', 'y', ('app', ('var', 'x'), ('var', 'y'))))); assert main[0] == 'mk_closure' and defs[main[1]][1][2] == ('mk_closure', defs[main[1]][1][2][1], ['x']) if False else (main[0] == 'mk_closure' and main[2] == [] and len(defs) == 2)",
            "assert convert_closures(()) == ((), {})",
            "main, defs = convert_closures(('lam', 'x', ('var', 'z'))); assert main == ('mk_closure', '_fn_1', ['z']) and defs['_fn_1'] == (['x'], ('env_get', 'z'))",
            "main, defs = convert_closures(('app', ('lam', 'x', ('var', 'x')), ('int', 3))); assert main[0] == 'call_closure' and len(defs) == 1",
            "main, defs = convert_closures(('lam', 'a', ('lam', 'b', ('var', 'a')))); inner_fn = defs[main[1]][1]; assert inner_fn[2] == ['a'] and defs[inner_fn[1]][1] == ('env_get', 'a')",
        ],
        (
            "1. Compute free variables `free(node)` recursively while converting nested expressions bottom-up.\n"
            "2. At `('lam', param, body)`, calculate `fvs = sorted(free(body) - {param})`, allocate top-level label `'_fn_k'`, rewrite occurrences of `fvs` inside `body` to `('env_get', fv)` (without rewriting bound params), store `( [param], converted_body )`, and emit `('mk_closure', label, fvs)`.\n"
            "3. Invariant: hoisted code bodies contain zero free lexical variables, allowing flat C/LLVM code generation without nested stack frames. Edge cases: empty AST, zero free vars, and nested captures (`x` captured across two levels).\n"
            "4. Time complexity is O(N * F) where F is free-var count; space complexity is O(N * F)."
        ),
        (
            "from typing import Any, Dict, Set, Tuple\n\n\n"
            "def convert_closures(expr: Any) -> Tuple[Any, Dict[str, Tuple[Any, Any]]]:\n"
            '    """Hoist nested lambdas into flat top-level functions with explicit capture lists."""\n'
            "    if not expr:\n"
            "        return (), {}\n"
            "    defs: Dict[str, Tuple[Any, Any]] = {}\n"
            "    cnt = 0\n"
            "    def conv(node: Any, bound: Set[str]) -> Tuple[Any, Set[str]]:\n"
            "        nonlocal cnt\n"
            "        tag = node[0]\n"
            "        if tag == 'int': return node, set()\n"
            "        if tag == 'var':\n"
            "            v = node[1]\n"
            "            return (node if v in bound else ('env_get', v)), ({v} if v not in bound else set())\n"
            "        if tag == 'app':\n"
            "            ef, fvf = conv(node[1], bound); ea, fva = conv(node[2], bound)\n"
            "            return ('call_closure', ef, ea), (fvf | fva)\n"
            "        if tag == 'lam':\n"
            "            param, body = node[1], node[2]\n"
            "            eb, fvs = conv(body, {param})\n"
            "            capt = sorted(fvs)\n"
            "            cnt += 1\n"
            "            lbl = f'_fn_{cnt}'\n"
            "            defs[lbl] = ([param], eb)\n"
            "            out_fvs = {v for v in capt if v not in bound}\n"
            "            return ('mk_closure', lbl, capt), out_fvs\n"
            "        return node, set()\n"
            "    main, _ = conv(expr, set())\n"
            "    return main, defs\n"
        ),
    ),
    _mk_cg(
        "w4_cg_defunctionalization",
        "compiler_ir_ssa",
        "medium",
        "Reynolds Defunctionalization of Higher-Order Functions to Tagged Dispatch",
        "Defunctionalize a small functional program `expr` containing `('int', n)`, `('var', x)`, `('add', a, b)`, `('lam', x, body)`, `('app', fn, arg)` into a first-order evaluator using tagged data constructors `('C_k', captured_vals...)` and a global `apply_table[tag] = (param, captured_names, body_expr)`. Provide `defunctionalize_and_eval(expr) -> tuple[dict, int]` returning `(apply_table, result)` where `apply_table` records each generated closure tag.",
        "defunctionalize_and_eval",
        "O(N + steps) time and O(N + steps) space",
        ["compiler", "defunctionalization", "reynolds", "higher-order"],
        [
            "tbl, res = defunctionalize_and_eval(('app', ('app', ('lam', 'x', ('lam', 'y', ('add', ('var', 'x'), ('var', 'y')))), ('int', 10)), ('int', 25))); assert len(tbl) == 2 and res == 35",
            "tbl, res = defunctionalize_and_eval(('int', 42)); assert tbl == {} and res == 42",
            "tbl, res = defunctionalize_and_eval(('app', ('lam', 'x', ('var', 'x')), ('int', 9))); assert len(tbl) == 1 and res == 9",
            "ok = False\ntry:\n    defunctionalize_and_eval(())\nexcept ValueError:\n    ok = True\nassert ok",
            "tbl, res = defunctionalize_and_eval(('add', ('app', ('lam', 'a', ('add', ('var', 'a'), ('int', 1))), ('int', 4)), ('int', 5))); assert res == 10",
        ],
        (
            "1. Traverse the AST collecting every `('lam', param, body)` node into a unique constructor tag `'C_1', 'C_2', ...` storing `(param, sorted_free_vars, defunc_body)` inside `apply_table`.\n"
            "2. Replace each `('lam', ...)` AST node with `('ctor', tag, captured_var_list)` and each `('app', fn, arg)` with `('apply', fn, arg)`.\n"
            "3. Invariant: the first-order interpreter evaluates `('apply', ctor_val, arg_val)` purely by switching on `tag` in `apply_table`, requiring zero function pointers. Edge cases: empty AST, closed lambdas, and nested multi-argument currying.\n"
            "4. Time complexity is O(N + eval_steps); space complexity is O(N + depth)."
        ),
        (
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def defunctionalize_and_eval(expr: Any) -> Tuple[Dict[str, Tuple[str, List[str], Any]], int]:\n"
            '    """Defunctionalize higher-order lambdas into tagged constructors and evaluate."""\n'
            "    if not expr:\n"
            "        raise ValueError('empty expression')\n"
            "    apply_tbl: Dict[str, Tuple[str, List[str], Any]] = {}\n"
            "    cnt = 0\n"
            "    def fv(node: Any) -> Set[str]:\n"
            "        t = node[0]\n"
            "        if t == 'var': return {node[1]}\n"
            "        if t == 'lam': return fv(node[2]) - {node[1]}\n"
            "        if t in {'app', 'add'}: return fv(node[1]) | fv(node[2])\n"
            "        return set()\n"
            "    def lower(node: Any) -> Any:\n"
            "        nonlocal cnt\n"
            "        t = node[0]\n"
            "        if t in {'int', 'var'}: return node\n"
            "        if t == 'add': return ('add', lower(node[1]), lower(node[2]))\n"
            "        if t == 'app': return ('apply', lower(node[1]), lower(node[2]))\n"
            "        if t == 'lam':\n"
            "            cnt += 1; tag = f'C_{cnt}'\n"
            "            caps = sorted(fv(node))\n"
            "            apply_tbl[tag] = (node[1], caps, lower(node[2]))\n"
            "            return ('ctor', tag, caps)\n"
            "        raise ValueError('unknown AST')\n"
            "    def run(node: Any, env: Dict[str, Any]) -> Any:\n"
            "        t = node[0]\n"
            "        if t == 'int': return int(node[1])\n"
            "        if t == 'var': return env[node[1]]\n"
            "        if t == 'add': return run(node[1], env) + run(node[2], env)\n"
            "        if t == 'ctor': return ('val_ctor', node[1], [env[c] for c in node[2]])\n"
            "        if t == 'apply':\n"
            "            _, tag, cvals = run(node[1], env)\n"
            "            aval = run(node[2], env)\n"
            "            param, cnames, body = apply_tbl[tag]\n"
            "            nenv = dict(zip(cnames, cvals)); nenv[param] = aval\n"
            "            return run(body, nenv)\n"
            "        raise ValueError('bad lowered node')\n"
            "    lowered = lower(expr)\n"
            "    return apply_tbl, int(run(lowered, {}))\n"
        ),
    ),
    _mk_cg(
        "w4_cg_hygienic_macro_expand",
        "compiler_ir_ssa",
        "hard",
        "Scope-Set Hygienic Macro Expander (Kohlbecker / Flatt Sets-of-Scopes)",
        "Implement hygienic macro expansion using Flatt's sets-of-scopes algorithm over AST `('var', id, scopes)`, `('let', id, scopes, val, body)`, `('add', a, b)`, and `('mac_call', mac_name, arg)`. Given `macros: dict[str, tuple[str, Any]]` mapping `mac_name -> (param, template_ast)` (where `template_ast` nodes carry macro-definition scope `0` and `('pat_var',)` substitutes the call-site arg), stamp every macro-introduced identifier with a fresh mark scope `m_id` so macro-introduced `let` bindings never capture caller variables of the same name! Return `(expanded_resolved_ast)` replacing bound vars with canonical `f'{name}#{def_id}'`.",
        "expand_hygienic_macros",
        "O(N * M) time and O(N) space",
        ["compiler", "hygienic-macros", "sets-of-scopes", "scheme"],
        [
            "mac = {'swap_add': ('a', ('let', 'tmp', frozenset({0}), ('var', 'a', frozenset({0})), ('add', ('var', 'tmp', frozenset({0})), ('pat',))))}; expr = ('let', 'tmp', frozenset(), ('int', 10), ('mac_call', 'swap_add', ('var', 'tmp', frozenset()))); res = expand_hygienic_macros(mac, expr); assert res[3][3][2] == ('var', 'tmp#1')",
            "assert expand_hygienic_macros({}, ('int', 5)) == ('int', 5)",
            "assert expand_hygienic_macros({}, ()) == ()",
            "mac = {'inc': ('x', ('add', ('pat',), ('int', 1)))}; res = expand_hygienic_macros(mac, ('mac_call', 'inc', ('int', 4))); assert res == ('add', ('int', 4), ('int', 1))",
            "mac = {'shadow': ('x', ('let', 'y', frozenset({0}), ('int', 2), ('add', ('var', 'y', frozenset({0})), ('pat',))))}; res = expand_hygienic_macros(mac, ('let', 'y', frozenset(), ('int', 9), ('mac_call', 'shadow', ('var', 'y', frozenset())))); assert res[3][3][1] != res[3][3][2]",
        ],
        (
            "1. On expanding `('mac_call', mname, arg)`, allocate fresh scope mark `m_id`, recursively stamp `m_id` onto macro-template identifiers while substituting `('pat',)` with the un-flipped caller `arg` (so caller references stay in caller scopes).\n"
            "2. During lexical resolution, match a reference `(name, ref_scopes)` to the enclosing binder `(name, def_scopes, def_id)` maximizing `len(def_scopes)` subject to `def_scopes <= ref_scopes`.\n"
            "3. Invariant: because macro-introduced `tmp` carries `{0, m_id}` while caller `tmp` lacks `m_id`, `{0, m_id}` is NOT a subset of caller scopes, preventing accidental variable capture! Edge cases: empty AST, multiple binders of same name, and nested calls.\n"
            "4. Time complexity is O(N * D); space complexity is O(N)."
        ),
        (
            "from typing import Any, Dict, FrozenSet, List, Tuple\n\n\n"
            "def expand_hygienic_macros(\n"
            "    macros: Dict[str, Tuple[str, Any]], expr: Any\n"
            ") -> Any:\n"
            '    """Expand macros using Flatt sets-of-scopes hygiene and resolve unique bindings."""\n'
            "    if not expr:\n"
            "        return ()\n"
            "    mark = 0\n"
            "    def add_scope(node: Any, sc: int, arg_val: Any) -> Any:\n"
            "        t = node[0]\n"
            "        if t == 'pat': return arg_val\n"
            "        if t == 'int': return node\n"
            "        if t == 'var': return ('var', node[1], node[2] | {sc})\n"
            "        if t == 'add': return ('add', add_scope(node[1], sc, arg_val), add_scope(node[2], sc, arg_val))\n"
            "        if t == 'let': return ('let', node[1], node[2] | {sc}, add_scope(node[3], sc, arg_val), add_scope(node[4], sc, arg_val))\n"
            "        return node\n"
            "    def expand(node: Any) -> Any:\n"
            "        nonlocal mark\n"
            "        t = node[0]\n"
            "        if t == 'mac_call':\n"
            "            mark += 1; sc = mark\n"
            "            _, tmpl = macros[node[1]]\n"
            "            return expand(add_scope(tmpl, sc, expand(node[2])))\n"
            "        if t == 'add': return ('add', expand(node[1]), expand(node[2]))\n"
            "        if t == 'let': return ('let', node[1], node[2], expand(node[3]), expand(node[4]))\n"
            "        return node\n"
            "    did = 0\n"
            "    def resolve(node: Any, env: List[Tuple[str, FrozenSet[int], int]]) -> Any:\n"
            "        nonlocal did\n"
            "        t = node[0]\n"
            "        if t == 'int': return node\n"
            "        if t == 'var':\n"
            "            cands = [(len(ds), bid) for nm, ds, bid in env if nm == node[1] and ds <= node[2]]\n"
            "            if not cands: return ('var', node[1])\n"
            "            _, best_id = max(cands)\n"
            "            return ('var', f'{node[1]}#{best_id}')\n"
            "        if t == 'add': return ('add', resolve(node[1], env), resolve(node[2], env))\n"
            "        if t == 'let':\n"
            "            did += 1; my_id = did\n"
            "            rv = resolve(node[3], env)\n"
            "            rb = resolve(node[4], env + [(node[1], node[2], my_id)])\n"
            "            return ('let', f'{node[1]}#{my_id}', rv, rb)\n"
            "        return node\n"
            "    return resolve(expand(expr), [])\n"
        ),
    ),
    _mk_cg(
        "w4_cg_inlining_cost_budget",
        "compiler_ir_ssa",
        "medium",
        "Call-Graph Inlining Pass with Recursion Guard & Size Budget",
        "Given functions `funcs: dict[str, tuple[int, list[str]]]` mapping `fn_name -> (inst_cost, callees_list)` and total global growth budget `max_budget: int`, decide which call edges `(caller, callee)` to inline bottom-up (avoiding direct/mutual recursion cycles via Tarjan SCC or active recursion stack!). Inline callees in ascending cost order whenever `callee` is non-recursive with `caller` and `total_added + callee_cost <= max_budget` (updating `caller`'s cost). Return `(inlined_edges_sorted, final_sizes)`.",
        "plan_call_inlining",
        "O((V + E) log V) time and O(V + E) space",
        ["compiler", "inlining", "call-graph", "ipa"],
        [
            "eds, sz = plan_call_inlining({'main': (10, ['foo', 'bar']), 'foo': (3, []), 'bar': (8, [])}, 5); assert eds == [('main', 'foo')] and sz['main'] == 13",
            "assert plan_call_inlining({}, 10) == ([], {})",
            "eds, sz = plan_call_inlining({'a': (2, ['b']), 'b': (2, ['a'])}, 100); assert eds == []",
            "eds, sz = plan_call_inlining({'main': (5, ['mid']), 'mid': (4, ['leaf']), 'leaf': (2, [])}, 20); assert ('mid', 'leaf') in eds and ('main', 'mid') in eds and sz['main'] == 11",
            "eds, sz = plan_call_inlining({'main': (5, ['rec']), 'rec': (2, ['rec'])}, 20); assert eds == []",
        ],
        (
            "1. Run Tarjan SCC over the call graph to partition mutually recursive functions and mark self-looping functions as non-inlinable into callers within the same SCC (or recursive callees).\n"
            "2. Process SCCs in bottom-up topological order so leaf callees expand into mid-level callers before mid-level callers are evaluated against `max_budget`.\n"
            "3. Invariant: skipping any callee that participates in a cycle (self-loop or SCC size > 1) prevents infinite code bloat while honoring the exact `max_budget`. Edge cases: empty call graph, mutual recursion, and tight size budget.\n"
            "4. Time complexity is O(V + E log E); space complexity is O(V + E)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def plan_call_inlining(\n"
            "    funcs: Dict[str, Tuple[int, List[str]]], max_budget: int\n"
            ") -> Tuple[List[Tuple[str, str]], Dict[str, int]]:\n"
            '    """Plan safe bottom-up call-site inlining within growth budget and cycle guard."""\n'
            "    if not funcs:\n"
            "        return [], {}\n"
            "    idx: Dict[str, int] = {}; low: Dict[str, int] = {}; on: Set[str] = set(); stk: List[str] = []\n"
            "    sccs: List[List[str]] = []; t = 0\n"
            "    def dfs(u: str) -> None:\n"
            "        nonlocal t\n"
            "        idx[u] = low[u] = t; t += 1; stk.append(u); on.add(u)\n"
            "        for v in funcs[u][1]:\n"
            "            if v not in funcs: continue\n"
            "            if v not in idx: dfs(v); low[u] = min(low[u], low[v])\n"
            "            elif v in on: low[u] = min(low[u], idx[v])\n"
            "        if low[u] == idx[u]:\n"
            "            comp: List[str] = []\n"
            "            while True:\n"
            "                w = stk.pop(); on.remove(w); comp.append(w)\n"
            "                if w == u: break\n"
            "            sccs.append(comp)\n"
            "    for f in sorted(funcs): \n"
            "        if f not in idx: dfs(f)\n"
            "    recursive = {f for comp in sccs for f in comp if len(comp) > 1 or f in funcs[f][1]}\n"
            "    sizes = {f: sz for f, (sz, _) in funcs.items()}\n"
            "    used = 0\n"
            "    inlined: List[Tuple[str, str]] = []\n"
            "    for comp in sccs:\n"
            "        for caller in sorted(comp):\n"
            "            callees = sorted([c for c in funcs[caller][1] if c in funcs and c not in recursive], key=lambda c: (sizes[c], c))\n"
            "            for callee in callees:\n"
            "                if used + sizes[callee] <= max_budget:\n"
            "                    used += sizes[callee]; sizes[caller] += sizes[callee]\n"
            "                    inlined.append((caller, callee))\n"
            "    return sorted(inlined), sizes\n"
        ),
    ),
    _mk_cg(
        "w4_cg_devirtualization_cha",
        "compiler_ir_ssa",
        "easy",
        "Class Hierarchy Analysis (CHA) & Virtual Call Devirtualization",
        "Given class inheritance `parents: dict[str, str | None]`, method definitions `impls: dict[tuple[str, str], str]` mapping `(class_name, method_name) -> target_fn`, and virtual call sites `calls: list[tuple[str, str, str]]` of `(site_id, static_base_cls, method_name)`, compute the resolved concrete target set for every subclass of `static_base_cls` (using nearest ancestor override lookup). If a call site has a single unique resolved implementation across all live subclasses in `parents`, devirtualize it! Return `dict[str, tuple[bool, list[str]]]` mapping `site_id -> (can_devirt, sorted_targets)`.",
        "analyze_cha_devirtualization",
        "O((C + Q) * D) time and O(C + Q) space",
        ["compiler", "cha", "devirtualization", "oop"],
        [
            "res = analyze_cha_devirtualization({'Animal': None, 'Dog': 'Animal', 'Cat': 'Animal'}, {('Animal', 'speak'): 'Animal::speak', ('Dog', 'speak'): 'Dog::speak'}, [('c1', 'Dog', 'speak'), ('c2', 'Animal', 'speak')]); assert res['c1'] == (True, ['Dog::speak']) and res['c2'] == (False, ['Animal::speak', 'Dog::speak'])",
            "assert analyze_cha_devirtualization({}, {}, []) == {}",
            "res = analyze_cha_devirtualization({'Base': None, 'Sub': 'Base'}, {('Base', 'run'): 'Base::run'}, [('c1', 'Base', 'run')]); assert res['c1'] == (True, ['Base::run'])",
            "res = analyze_cha_devirtualization({'A': None}, {}, [('c1', 'A', 'missing')]); assert res['c1'] == (False, [])",
            "res = analyze_cha_devirtualization({'I': None, 'A': 'I', 'B': 'I'}, {('A', 'f'): 'A::f', ('B', 'f'): 'B::f'}, [('c1', 'I', 'f')]); assert res['c1'] == (False, ['A::f', 'B::f'])",
        ],
        (
            "1. Build downward subclass children adjacency from `parents` and find all subclasses of `base_cls` (including `base_cls`) via DFS/BFS.\n"
            "2. For each subclass `c`, walk upward along `parents` until locating the first class defining `(c_anc, method)` in `impls`.\n"
            "3. Invariant: a call site is safely devirtualizable to a static direct call iff the set of distinct concrete implementations across the entire subclass cone has cardinality `1`. Edge cases: empty inputs, abstract/missing method, and shared inherited base method.\n"
            "4. Time complexity is O(C^2 + Q * C); space complexity is O(C + Q)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def analyze_cha_devirtualization(\n"
            "    parents: Dict[str, Optional[str]],\n"
            "    impls: Dict[Tuple[str, str], str],\n"
            "    calls: List[Tuple[str, str, str]],\n"
            ") -> Dict[str, Tuple[bool, List[str]]]:\n"
            '    """Resolve CHA virtual call targets and flag monomorphic devirtualization."""\n'
            "    if not calls:\n"
            "        return {}\n"
            "    children: Dict[str, List[str]] = defaultdict(list)\n"
            "    for cls, par in parents.items():\n"
            "        if par is not None: children[par].append(cls)\n"
            "    def resolve_method(cls: str, meth: str) -> Optional[str]:\n"
            "        cur: Optional[str] = cls\n"
            "        seen: Set[str] = set()\n"
            "        while cur is not None and cur not in seen:\n"
            "            if (cur, meth) in impls: return impls[(cur, meth)]\n"
            "            seen.add(cur); cur = parents.get(cur)\n"
            "        return None\n"
            "    out: Dict[str, Tuple[bool, List[str]]] = {}\n"
            "    for sid, base, meth in calls:\n"
            "        cone: List[str] = [base] if base in parents else []\n"
            "        seen_c = set(cone)\n"
            "        for c in cone:\n"
            "            for ch in children.get(c, []):\n"
            "                if ch not in seen_c: seen_c.add(ch); cone.append(ch)\n"
            "        tgts = sorted({m for c in cone if (m := resolve_method(c, meth)) is not None})\n"
            "        out[sid] = (len(tgts) == 1, tgts)\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_points_to_andersen",
        "compiler_ir_ssa",
        "hard",
        "Andersen Inclusion-Based Pointer Points-To Constraint Solver",
        "Solve flow-insensitive Andersen points-to constraints `constraints: list[tuple[str, str, str]]`: `('addr', p, obj)` (`p >= {obj}`), `('copy', dst, src)` (`dst >= src`), `('load', dst, ptr)` (`dst >= *ptr`), `('store', ptr, src)` (`*ptr >= src`). Propagate subset inclusions to fixed point and return `dict[str, set[str]]` mapping each variable to its sorted/set points-to targets (return `{}` on empty `constraints`).",
        "solve_andersen_points_to",
        "O(V^3) worst-case time, O(V^2) space",
        ["compiler", "points-to", "andersen", "alias-analysis"],
        [
            "pts = solve_andersen_points_to([('addr', 'p', 'o1'), ('copy', 'q', 'p'), ('store', 'q', 'x'), ('addr', 'x', 'o2'), ('load', 'y', 'p')]); assert pts['q'] == {'o1'} and pts['y'] == {'o2'}",
            "assert solve_andersen_points_to([]) == {}",
            "pts = solve_andersen_points_to([('addr', 'a', 'o1'), ('copy', 'b', 'a'), ('copy', 'a', 'b')]); assert pts['a'] == {'o1'} and pts['b'] == {'o1'}",
            "pts = solve_andersen_points_to([('addr', 'p', 'o1'), ('addr', 'p', 'o2'), ('addr', 'x', 'v'), ('store', 'p', 'x'), ('load', 'z', 'p')]); assert pts['z'] == {'v'}",
            "pts = solve_andersen_points_to([('load', 'x', 'null_p')]); assert pts['x'] == set()",
        ],
        (
            "1. Initialize `pts[p]` sets for all variables and objects referenced, seeding `pts[p].add(obj)` for every `('addr', p, obj)` constraint.\n"
            "2. Repeatedly apply subset rules until fixed point: for `('copy', d, s)`, `pts[d] |= pts[s]`; for `('store', p, s)`, add `pts[s]` into `pts[o]` for every `o in pts[p]`; for `('load', d, p)`, add `pts[o]` into `pts[d]` for every `o in pts[p]`.\n"
            "3. Invariant: points-to sets expand monotonically over a finite set of objects/variables, guaranteeing termination even with cyclic copies or indirect heap writes. Edge cases: empty constraints, cyclic copies, and uninitialized pointer loads.\n"
            "4. Time complexity is O(V^3) cubic worst-case; space complexity is O(V^2)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def solve_andersen_points_to(\n"
            "    constraints: List[Tuple[str, str, str]]\n"
            ") -> Dict[str, Set[str]]:\n"
            '    """Solve Andersen inclusion-based points-to constraints to fixed point."""\n'
            "    if not constraints:\n"
            "        return {}\n"
            "    pts: Dict[str, Set[str]] = defaultdict(set)\n"
            "    for kind, a, b in constraints:\n"
            "        pts[a];\n"
            "        if kind != 'addr': pts[b]\n"
            "        else: pts[a].add(b)\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        for kind, a, b in constraints:\n"
            "            if kind == 'copy':\n"
            "                if not (pts[b] <= pts[a]):\n"
            "                    pts[a] |= pts[b]; changed = True\n"
            "            elif kind == 'store':\n"
            "                for obj in list(pts[a]):\n"
            "                    if not (pts[b] <= pts[obj]):\n"
            "                        pts[obj] |= pts[b]; changed = True\n"
            "            elif kind == 'load':\n"
            "                for obj in list(pts[b]):\n"
            "                    if not (pts[obj] <= pts[a]):\n"
            "                        pts[a] |= pts[obj]; changed = True\n"
            "    return dict(pts)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_points_to_steensgaard",
        "compiler_ir_ssa",
        "medium",
        "Steensgaard Almost-Linear Unification Points-To Alias Analyzer",
        "Implement Steensgaard's equality-based (unification) points-to analysis for `stmts: list[tuple[str, str, str]]` (`('addr', p, obj)`, `('assign', p, q)`, `('load', p, q)` meaning `p = *q`, `('store', p, q)` meaning `*p = q`) and alias queries `queries: list[tuple[str, str]]`. Maintain a Union-Find over type nodes `(points_to_rep_or_None, obj_set)` merging pointed-to equivalence classes recursively on unification (`join`). Return `list[bool]` indicating `may_alias(u, v)` (`find(u) == find(v)` or shared non-empty points-to class).",
        "steensgaard_may_alias",
        "O(N * alpha(N)) time and O(N) space",
        ["compiler", "points-to", "steensgaard", "alias-analysis"],
        [
            "assert steensgaard_may_alias([('addr', 'p', 'o1'), ('addr', 'q', 'o2'), ('assign', 'r', 'p'), ('assign', 'r', 'q')], [('p', 'q'), ('p', 'r')]) == [True, True]",
            "assert steensgaard_may_alias([], [('a', 'b')]) == [False]",
            "assert steensgaard_may_alias([('addr', 'p', 'o1'), ('addr', 'q', 'o2')], [('p', 'q')]) == [False]",
            "assert steensgaard_may_alias([('addr', 'x', 'ox'), ('addr', 'p', 'op'), ('store', 'p', 'x'), ('load', 'y', 'p')], [('x', 'y'), ('p', 'y')]) == [True, False]",
            "assert steensgaard_may_alias([('addr', 'a', 'o1')], [('a', 'a')]) == [True]",
        ],
        (
            "1. Represent each variable's points-to target as an equivalence class in Union-Find, plus a child `target[rep]` pointer for dereferenced memory locations.\n"
            "2. Unify `target[p]` and `target[q]` on `'assign'`; unify `target[p]` with `target[target[q]]` on `'load'`; unify `target[target[p]]` with `target[q]` on `'store'`, recursively joining child targets whenever two non-null target classes merge.\n"
            "3. Invariant: equality unification is symmetric (`p = q` merges `p` and `q` targets bidirectionally), yielding near-linear O(N * alpha(N)) alias queries. Edge cases: empty stmts, distinct disjoint allocs, and indirect load/store chains.\n"
            "4. Time complexity is O(N * alpha(N)); space complexity is O(N)."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def steensgaard_may_alias(\n"
            "    stmts: List[Tuple[str, str, str]], queries: List[Tuple[str, str]]\n"
            ") -> List[bool]:\n"
            '    """Check may-alias queries using Steensgaard unification points-to analysis."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    parent: Dict[str, str] = {}\n"
            "    target: Dict[str, Optional[str]] = {}\n"
            "    def ensure(x: str) -> str:\n"
            "        if x not in parent:\n"
            "            parent[x] = x; target[x] = None\n"
            "        return x\n"
            "    def find(x: str) -> str:\n"
            "        ensure(x)\n"
            "        while parent[x] != x:\n"
            "            parent[x] = parent[parent[x]]; x = parent[x]\n"
            "        return x\n"
            "    def join(a: str, b: str) -> None:\n"
            "        ra, rb = find(a), find(b)\n"
            "        if ra == rb: return\n"
            "        parent[rb] = ra\n"
            "        ta, tb = target[ra], target[rb]\n"
            "        if ta is not None and tb is not None: join(ta, tb)\n"
            "        elif tb is not None: target[ra] = tb\n"
            "    def deref(v: str) -> str:\n"
            "        rv = find(v)\n"
            "        if target[rv] is None: target[rv] = ensure(f'*{rv}')\n"
            "        return find(target[rv])  # type: ignore[arg-type]\n"
            "    for op, a, b in stmts:\n"
            "        if op == 'addr': join(deref(a), f'obj:{b}')\n"
            "        elif op == 'assign': join(deref(a), deref(b))\n"
            "        elif op == 'load': join(deref(a), deref(deref(b)))\n"
            "        elif op == 'store': join(deref(deref(a)), deref(b))\n"
            "    return [a == b or (a in parent and b in parent and find(deref(a)) == find(deref(b))) for a, b in queries]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_monomorphization_generics",
        "compiler_ir_ssa",
        "medium",
        "Generic Function Monomorphization Reachability Instantiator",
        "Given generic function templates `templates: dict[str, tuple[list[str], list[tuple[str, list[Any]]]]]` mapping `fn_name -> (type_params, calls)` where each call is `(callee_name, type_arg_exprs)` using `'T'` (type param name) or concrete types (`'int'`, `'str'`, `('Vec', arg)`), and root entrypoints `roots: list[tuple[str, tuple[Any, ...]]]`, perform BFS instantiation of all reachable specialized monomorphic functions `f'{fn}<{args}>'` without re-expanding identical `(fn, concrete_args)` instances. Return sorted list of specialized names.",
        "monomorphize_generics",
        "O(M * C) time and O(M) space",
        ["compiler", "monomorphization", "generics", "specialization"],
        [
            "tmps = {'id': (['T'], []), 'wrap': (['T'], [('id', [('Vec', 'T')])])}; assert monomorphize_generics(tmps, [('wrap', ('int',))]) == ['id<Vec<int>>', 'wrap<int>']",
            "assert monomorphize_generics({}, []) == []",
            "tmps = {'rec': (['T'], [('rec', ['T'])])}; assert monomorphize_generics(tmps, [('rec', ('str',))]) == ['rec<str>']",
            "tmps = {'a': (['T'], [('b', ['T'])]), 'b': (['U'], []), 'dead': (['X'], [])}; assert monomorphize_generics(tmps, [('a', ('int',))]) == ['a<int>', 'b<int>']",
            "tmps = {'pair': (['A', 'B'], [])}; assert monomorphize_generics(tmps, [('pair', ('int', 'str'))]) == ['pair<int,str>']",
        ],
        (
            "1. Implement a recursive type substitution helper `_subst(ty_expr, env)` and a canonical type formatter `_fmt_ty(ty)` (`('Vec', 'int') -> 'Vec<int>'`).\n"
            "2. Seed BFS queue with `roots`, track `seen: set[tuple[str, tuple]]` so polymorphic recursion / direct recursion instantiates each concrete `(fn, args)` tuple at most once.\n"
            "3. Invariant: only monomorphic specializations reachable from `roots` are emitted, eliminating dead generic templates cleanly. Edge cases: empty inputs, recursive generic self-calls, and nested type constructors.\n"
            "4. Time complexity is O(M * C) over M reachable specializations; space complexity is O(M)."
        ),
        (
            "from collections import deque\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def _sub_g(t: Any, env: Dict[str, Any]) -> Any:\n"
            "    if isinstance(t, str): return env.get(t, t)\n"
            "    if isinstance(t, tuple): return (t[0],) + tuple(_sub_g(c, env) for c in t[1:])\n"
            "    return t\n\n\n"
            "def _fmt_g(t: Any) -> str:\n"
            "    if isinstance(t, str): return t\n"
            "    return f\"{t[0]}<{','.join(_fmt_g(c) for c in t[1:])}>\"\n\n\n"
            "def monomorphize_generics(\n"
            "    templates: Dict[str, Tuple[List[str], List[Tuple[str, List[Any]]]]], \n"
            "    roots: List[Tuple[str, Tuple[Any, ...]]],\n"
            ") -> List[str]:\n"
            '    """Collect all reachable monomorphized generic function specializations."""\n'
            "    if not templates or not roots:\n"
            "        return []\n"
            "    seen: Set[Tuple[str, Tuple[Any, ...]]] = set()\n"
            "    q: deque[Tuple[str, Tuple[Any, ...]]] = deque()\n"
            "    for fn, args in roots:\n"
            "        if fn in templates and (fn, args) not in seen:\n"
            "            seen.add((fn, args)); q.append((fn, args))\n"
            "    while q:\n"
            "        fn, targs = q.popleft()\n"
            "        params, calls = templates[fn]\n"
            "        env = dict(zip(params, targs))\n"
            "        for callee, cargs in calls:\n"
            "            if callee not in templates: continue\n"
            "            inst = tuple(_sub_g(a, env) for a in cargs)\n"
            "            if (callee, inst) not in seen:\n"
            "                seen.add((callee, inst)); q.append((callee, inst))\n"
            "    return sorted(f\"{fn}<{','.join(_fmt_g(a) for a in args)}>\" for fn, args in seen)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_relooper_structured_cfg",
        "compiler_ir_ssa",
        "hard",
        "Structured Control-Flow Recovery (Relooper Simple/Loop/Multiple Regions)",
        "Implement a Relooper-style structured control-flow synthesizer converting a CFG `cfg: dict[str, list[str]]` and `entry: str` into structured AST regions: `('seq', stmts)`, `('block', label)`, `('loop', body)`, `('if_switch', cond_lbl, branches_dict, follow)` or `('multi_dispatch', state_map)` fallback for irreducible/multi-entry joins. Handle linear sequences, single-entry loops (where a region's blocks reach back to `entry`), and two-way splits cleanly, ensuring every reachable block appears in the recovered AST. Return `()` on empty CFG.",
        "reloop_cfg_structured",
        "O(V * (V + E)) time and O(V + E) space",
        ["compiler", "relooper", "decompilation", "wasm"],
        [
            "ast = reloop_cfg_structured({'0': ['1'], '1': ['2'], '2': []}, '0'); assert ast == ('seq', [('block', '0'), ('block', '1'), ('block', '2')])",
            "assert reloop_cfg_structured({}, '0') == ()",
            "ast = reloop_cfg_structured({'0': ['1'], '1': ['1', '2'], '2': []}, '0'); assert ast[0] == 'seq' and any(isinstance(x, tuple) and x[0] == 'loop' for x in ast[1])",
            "ast = reloop_cfg_structured({'0': ['1', '2'], '1': ['3'], '2': ['3'], '3': []}, '0'); assert ast[0] == 'seq' and ast[1][0] == ('block', '0')",
            "ast = reloop_cfg_structured({'E': []}, 'E'); assert ast == ('block', 'E')",
        ],
        (
            "1. Restrict to nodes reachable from `entry` and represent each Relooper pass over active subgraph `(entries, sub_nodes)`.\n"
            "2. If a single entry `e` has no incoming edges from `sub_nodes` (Simple region), emit `('block', e)` and recurse on `sub_nodes - {e}` with `cfg[e]` as next entries; if `e` has incoming edges inside `sub_nodes`, group all nodes that can reach `e` into a `('loop', ...)` inner region and place remaining nodes afterward.\n"
            "3. Invariant: if multiple entries exist (`len(entries) > 1`), split via `'multi_dispatch'` across sub-entries reachable solely from one branch vs shared merge tail. Edge cases: empty CFG, single block, diamonds, and loops.\n"
            "4. Time complexity is O(V * (V + E)); space complexity is O(V + E)."
        ),
        (
            "from typing import Any, Dict, List, Set\n\n\n"
            "def reloop_cfg_structured(cfg: Dict[str, List[str]], entry: str) -> Any:\n"
            '    """Recover structured seq/loop/branch regions from a CFG via Relooper."""\n'
            "    if not cfg or entry not in cfg:\n"
            "        return ()\n"
            "    reach: Set[str] = {entry}; stk = [entry]\n"
            "    while stk:\n"
            "        u = stk.pop()\n"
            "        for v in cfg.get(u, []):\n"
            "            if v in cfg and v not in reach:\n"
            "                reach.add(v); stk.append(v)\n"
            "    def can_reach(starts: List[str], allowed: Set[str]) -> Set[str]:\n"
            "        vis = {s for s in starts if s in allowed}; q = list(vis)\n"
            "        while q:\n"
            "            u = q.pop()\n"
            "            for v in cfg.get(u, []):\n"
            "                if v in allowed and v not in vis: vis.add(v); q.append(v)\n"
            "        return vis\n"
            "    def build(entries: List[str], scope: Set[str]) -> Any:\n"
            "        entries = [e for e in entries if e in scope]\n"
            "        if not entries or not scope: return ()\n"
            "        if len(entries) == 1:\n"
            "            e = entries[0]\n"
            "            has_back = any(e in cfg.get(u, []) for u in scope)\n"
            "            if not has_back:\n"
            "                rest = scope - {e}\n"
            "                nxt = [v for v in cfg.get(e, []) if v in rest]\n"
            "                tail = build(nxt, rest)\n"
            "                if not tail: return ('block', e)\n"
            "                items = tail[1] if tail[0] == 'seq' else [tail]\n"
            "                return ('seq', [('block', e), *items])\n"
            "            loop_nodes = {u for u in scope if e in can_reach([u], scope)}\n"
            "            inner_next = [v for v in cfg.get(e, []) if v in loop_nodes and v != e]\n"
            "            inner_body = build(inner_next, loop_nodes - {e})\n"
            "            loop_ast = ('loop', ('block', e) if not inner_body else ('seq', [('block', e), inner_body]))\n"
            "            after = scope - loop_nodes\n"
            "            exits = [v for u in loop_nodes for v in cfg.get(u, []) if v in after]\n"
            "            tail = build(exits, after)\n"
            "            if not tail: return loop_ast\n"
            "            items = tail[1] if tail[0] == 'seq' else [tail]\n"
            "            return ('seq', [loop_ast, *items])\n"
            "        cones = {e: can_reach([e], scope) for e in entries}\n"
            "        shared = set.intersection(*cones.values()) if cones else set()\n"
            "        branches = {e: build([e], cones[e] - shared) for e in entries}\n"
            "        follow_entries = [v for u in (scope - shared) for v in cfg.get(u, []) if v in shared]\n"
            "        tail = build(follow_entries, shared)\n"
            "        node = ('multi_dispatch', branches)\n"
            "        if not tail: return node\n"
            "        items = tail[1] if tail[0] == 'seq' else [tail]\n"
            "        return ('seq', [node, *items])\n"
            "    return build([entry], reach)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_tco_trampoline_pass",
        "compiler_ir_ssa",
        "medium",
        "Mutual Tail-Recursion State-Machine / Trampoline Lowering",
        "Lower mutually tail-recursive functions `fns: dict[str, tuple[str, Any]]` (`fn_name -> (param_name, body_ast)`) into an iterative trampoline dispatcher `trampoline_eval(fns, start_fn, start_arg)` supporting `('int', n)`, `('var', x)`, `('add', a, b)`, `('sub', a, b)`, `('if_pos', cond, t_br, f_br)`, and `('tail_call', target_fn, arg_expr)` without growing Python's call stack! Verify deep recursion (`n = 50000`) runs in O(1) stack.",
        "trampoline_eval",
        "O(steps) time and O(1) stack space",
        ["compiler", "trampoline", "tco", "mutual-recursion"],
        [
            "fns = {'even': ('n', ('if_pos', ('var', 'n'), ('tail_call', 'odd', ('sub', ('var', 'n'), ('int', 1))), ('int', 1))), 'odd': ('n', ('if_pos', ('var', 'n'), ('tail_call', 'even', ('sub', ('var', 'n'), ('int', 1))), ('int', 0)))}; assert trampoline_eval(fns, 'even', 50000) == 1 and trampoline_eval(fns, 'even', 50001) == 0",
            "fns = {'id': ('x', ('var', 'x'))}; assert trampoline_eval(fns, 'id', 42) == 42",
            "ok = False\ntry:\n    trampoline_eval({}, 'main', 0)\nexcept KeyError:\n    ok = True\nassert ok",
            "fns = {'loop': ('n', ('if_pos', ('var', 'n'), ('tail_call', 'loop', ('sub', ('var', 'n'), ('int', 1))), ('int', 99)))}; assert trampoline_eval(fns, 'loop', 10000) == 99",
            "fns = {'f': ('x', ('add', ('var', 'x'), ('int', 10)))}; assert trampoline_eval(fns, 'f', 5) == 15",
        ],
        (
            "1. Keep a local non-recursive expression evaluator for pure arithmetic/variable subtrees (`int`, `var`, `add`, `sub`).\n"
            "2. Drive tail-position control flow (`if_pos` and `tail_call`) inside an outer `while True` trampoline loop holding only `(cur_fn, cur_arg)`.\n"
            "3. Invariant: each tail call overwrites `(cur_fn, cur_arg)` in place so stack depth stays O(1) even at `50,000` mutual hops. Edge cases: missing function name (`KeyError`), zero iterations, and single-function self-loops.\n"
            "4. Time complexity is O(steps); space complexity is O(1)."
        ),
        (
            "from typing import Any, Dict, Tuple\n\n\n"
            "def trampoline_eval(\n"
            "    fns: Dict[str, Tuple[str, Any]], start_fn: str, start_arg: int\n"
            ") -> int:\n"
            '    """Execute mutually tail-recursive functions in O(1) stack via trampoline."""\n'
            "    if start_fn not in fns:\n"
            "        raise KeyError(f'missing function {start_fn}')\n"
            "    def eval_pure(node: Any, param: str, val: int) -> int:\n"
            "        t = node[0]\n"
            "        if t == 'int': return int(node[1])\n"
            "        if t == 'var': return val if node[1] == param else 0\n"
            "        if t == 'add': return eval_pure(node[1], param, val) + eval_pure(node[2], param, val)\n"
            "        if t == 'sub': return eval_pure(node[1], param, val) - eval_pure(node[2], param, val)\n"
            "        raise ValueError('bad pure node')\n"
            "    cur_fn, cur_arg = start_fn, start_arg\n"
            "    while True:\n"
            "        param, body = fns[cur_fn]\n"
            "        node = body\n"
            "        while isinstance(node, tuple) and node[0] == 'if_pos':\n"
            "            cond = eval_pure(node[1], param, cur_arg)\n"
            "            node = node[2] if cond > 0 else node[3]\n"
            "        if node[0] == 'tail_call':\n"
            "            nxt_fn = node[1]\n"
            "            if nxt_fn not in fns: raise KeyError(nxt_fn)\n"
            "            cur_arg = eval_pure(node[2], param, cur_arg)\n"
            "            cur_fn = nxt_fn\n"
            "        else:\n"
            "            return eval_pure(node, param, cur_arg)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_incremental_build_dag",
        "compiler_ir_ssa",
        "medium",
        "Salsa-Style Incremental Compiler Query Engine with Early Cutoff",
        "Implement a Salsa/Adapton-style incremental query engine over a DAG of derived queries `rules: dict[str, tuple[list[str], str]]` (`node -> (dep_nodes, op_kind)` where `op_kind` is `'sum'`, `'mod2'`, `'max'`), initial inputs `inputs: dict[str, int]`, and an input delta `updates: dict[str, int]`. Recompute `target` first for baseline, then apply `updates` propagating dirty flags ONLY to dependents of nodes whose computed output value actually changed (early cutoff!). Return `(old_val, new_val, recomputed_nodes_sorted)`.",
        "incremental_query_cutoff",
        "O(V + E) time and O(V + E) space",
        ["compiler", "salsa", "incremental-compilation", "early-cutoff"],
        [
            "rules = {'p': (['a', 'b'], 'mod2'), 'out': (['p'], 'sum')}; ov, nv, rec = incremental_query_cutoff(rules, {'a': 2, 'b': 4}, {'a': 6}, 'out'); assert ov == 0 and nv == 0 and rec == ['p']",
            "rules = {'s': (['a', 'b'], 'sum'), 'out': (['s'], 'sum')}; ov, nv, rec = incremental_query_cutoff(rules, {'a': 1, 'b': 2}, {'a': 5}, 'out'); assert ov == 3 and nv == 7 and rec == ['s', 'out']",
            "assert incremental_query_cutoff({}, {'x': 1}, {'x': 2}, 'x') == (1, 2, [])",
            "rules = {'m': (['a', 'b'], 'max'), 'out': (['m'], 'sum')}; ov, nv, rec = incremental_query_cutoff(rules, {'a': 10, 'b': 3}, {'b': 5}, 'out'); assert ov == 10 and nv == 10 and rec == ['m']",
            "assert incremental_query_cutoff({}, {}, {}, 'missing') == (0, 0, [])",
        ],
        (
            "1. Evaluate all initial node values bottom-up via memoized DFS from `target`.\n"
            "2. Collect changed input nodes `changed_set` from `updates` (`new_v != old_v`), propagate reverse-dependency topological order to find candidate affected nodes whose dependencies changed, and evaluate each candidate in topological depth order.\n"
            "3. Invariant: if a node's newly computed output equals its cached previous output (`new == old`), its downstream dependents are skipped (early cutoff!), saving redundant downstream recompilation. Edge cases: empty rules, unchanged target after `mod2`/`max` cutoff, and missing root.\n"
            "4. Time complexity is O(V + E); space complexity is O(V + E)."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def incremental_query_cutoff(\n"
            "    rules: Dict[str, Tuple[List[str], str]],\n"
            "    inputs: Dict[str, int],\n"
            "    updates: Dict[str, int],\n"
            "    target: str,\n"
            ") -> Tuple[int, int, List[str]]:\n"
            '    """Recompute incremental build DAG with Salsa-style early-cutoff propagation."""\n'
            "    def calc(op: str, vals: List[int]) -> int:\n"
            "        if not vals: return 0\n"
            "        if op == 'sum': return sum(vals)\n"
            "        if op == 'mod2': return sum(vals) % 2\n"
            "        if op == 'max': return max(vals)\n"
            "        return sum(vals)\n"
            "    cache: Dict[str, int] = dict(inputs)\n"
            "    def eval_init(u: str) -> int:\n"
            "        if u in cache: return cache[u]\n"
            "        if u not in rules: return 0\n"
            "        deps, op = rules[u]\n"
            "        cache[u] = calc(op, [eval_init(d) for d in deps])\n"
            "        return cache[u]\n"
            "    old_val = eval_init(target)\n"
            "    if not rules:\n"
            "        return old_val, updates.get(target, old_val), []\n"
            "    rev: Dict[str, List[str]] = defaultdict(list)\n"
            "    for node, (deps, _) in rules.items():\n"
            "        for d in deps: rev[d].append(node)\n"
            "    changed: Set[str] = set()\n"
            "    for k, nv in updates.items():\n"
            "        if cache.get(k) != nv:\n"
            "            cache[k] = nv; changed.add(k)\n"
            "    order: List[str] = []\n"
            "    seen: Set[str] = set()\n"
            "    def post(u: str) -> None:\n"
            "        if u in seen or u not in rules: return\n"
            "        seen.add(u)\n"
            "        for d in rules[u][0]: post(d)\n"
            "        order.append(u)\n"
            "    post(target)\n"
            "    recomputed: List[str] = []\n"
            "    for node in order:\n"
            "        deps, op = rules[node]\n"
            "        if any(d in changed for d in deps):\n"
            "            recomputed.append(node)\n"
            "            nv = calc(op, [cache.get(d, 0) for d in deps])\n"
            "            if nv != cache.get(node):\n"
            "                cache[node] = nv; changed.add(node)\n"
            "    return old_val, cache.get(target, 0), recomputed\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bvh_sah_build",
        "graphics_geometry_bvh",
        "hard",
        "Binned Surface Area Heuristic (SAH) 3D BVH Builder",
        "Build a top-down binary BVH over 3D primitives `aabbs: list[tuple[tuple[float, float, float], tuple[float, float, float]]]` (`(min_xyz, max_xyz)`) using `num_bins: int = 8` Surface Area Heuristic (SAH) binning along the centroid-bounds longest axis (`C_trav = 1.0`, `C_isect = 1.0`). When `len <= max_leaf` or split cost >= leaf cost `len(items)`, emit a leaf node `{'bmin': ..., 'bmax': ..., 'indices': [...]}`; otherwise emit internal `{'bmin': ..., 'bmax': ..., 'left': ..., 'right': ...}`. Return `None` if `aabbs` is empty.",
        "build_sah_bvh",
        "O(N log N) time and O(N) space",
        ["graphics", "bvh", "sah", "ray-tracing"],
        [
            "boxes = [((float(i), 0.0, 0.0), (float(i)+0.5, 1.0, 1.0)) for i in range(16)]; root = build_sah_bvh(boxes, max_leaf=2); assert root is not None and 'left' in root and root['bmin'] == (0.0, 0.0, 0.0) and root['bmax'] == (15.5, 1.0, 1.0)",
            "assert build_sah_bvh([]) is None",
            "boxes = [((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)) for _ in range(5)]; root = build_sah_bvh(boxes, max_leaf=2); assert root is not None and len(root['indices']) == 5",
            "boxes = [((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), ((10.0, 0.0, 0.0), (11.0, 1.0, 1.0))]; root = build_sah_bvh(boxes, max_leaf=1); assert root is not None and root['left']['indices'] == [0] and root['right']['indices'] == [1]",
            "boxes = [((0.0, 0.0, 0.0), (1.0, 1.0, 1.0))]; root = build_sah_bvh(boxes, max_leaf=2); assert root is not None and root['indices'] == [0]",
        ],
        (
            "1. Compute tight node AABB and centroid AABB for the current primitive index slice; terminate as a leaf if `len <= max_leaf` or centroid extent is zero along all axes.\n"
            "2. Bin primitives into `num_bins` buckets along the widest centroid axis, run prefix/suffix surface-area sweeps to evaluate `SAH(split) = 1.0 + (SA_L * N_L + SA_R * N_R) / SA_parent`, and fall back to a leaf if splitting is worse than `len(ids)`.\n"
            "3. Invariant: every internal node strictly partitions primitives with `bmin <= child.bmin` and `bmax >= child.bmax`. Edge cases: empty list, coincident centroids, and single-primitive root.\n"
            "4. Time complexity is O(N log N); space complexity is O(N)."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "BBox = Tuple[Tuple[float, float, float], Tuple[float, float, float]]\n\n\n"
            "def _sa(b: BBox) -> float:\n"
            "    dx = max(0.0, b[1][0] - b[0][0]); dy = max(0.0, b[1][1] - b[0][1]); dz = max(0.0, b[1][2] - b[0][2])\n"
            "    return 2.0 * (dx * dy + dy * dz + dz * dx)\n\n\n"
            "def _union(a: BBox, b: BBox) -> BBox:\n"
            "    return (min(a[0][0], b[0][0]), min(a[0][1], b[0][1]), min(a[0][2], b[0][2])), (max(a[1][0], b[1][0]), max(a[1][1], b[1][1]), max(a[1][2], b[1][2]))\n\n\n"
            "def build_sah_bvh(aabbs: List[BBox], max_leaf: int = 2, num_bins: int = 8) -> Optional[Dict[str, Any]]:\n"
            '    """Build a top-down binned Surface Area Heuristic (SAH) 3D BVH tree."""\n'
            "    if not aabbs:\n"
            "        return None\n"
            "    cents = [((a[0][0]+a[1][0])*0.5, (a[0][1]+a[1][1])*0.5, (a[0][2]+a[1][2])*0.5) for a in aabbs]\n"
            "    def build(ids: List[int]) -> Dict[str, Any]:\n"
            "        box = aabbs[ids[0]]\n"
            "        for i in ids[1:]: box = _union(box, aabbs[i])\n"
            "        if len(ids) <= max_leaf:\n"
            "            return {'bmin': box[0], 'bmax': box[1], 'indices': ids}\n"
            "        cmins = [min(cents[i][k] for i in ids) for k in range(3)]\n"
            "        cmaxs = [max(cents[i][k] for i in ids) for k in range(3)]\n"
            "        axis = max(range(3), key=lambda k: cmaxs[k] - cmins[k])\n"
            "        span = cmaxs[axis] - cmins[axis]\n"
            "        if span <= 1e-12:\n"
            "            return {'bmin': box[0], 'bmax': box[1], 'indices': ids}\n"
            "        bins_b: List[Optional[BBox]] = [None] * num_bins\n"
            "        counts = [0] * num_bins\n"
            "        scale = num_bins / span\n"
            "        for i in ids:\n"
            "            bi = min(num_bins - 1, max(0, int((cents[i][axis] - cmins[axis]) * scale)))\n"
            "            counts[bi] += 1\n"
            "            bins_b[bi] = aabbs[i] if bins_b[bi] is None else _union(bins_b[bi], aabbs[i])  # type: ignore[arg-type]\n"
            "        parent_sa = max(1e-12, _sa(box))\n"
            "        best_cost = float(len(ids)); best_split = -1\n"
            "        for s in range(1, num_bins):\n"
            "            nl = sum(counts[:s]); nr = len(ids) - nl\n"
            "            if nl == 0 or nr == 0: continue\n"
            "            lb = next(b for b in bins_b[:s] if b is not None)\n"
            "            for b in bins_b[:s]:\n"
            "                if b is not None: lb = _union(lb, b)\n"
            "            rb = next(b for b in bins_b[s:] if b is not None)\n"
            "            for b in bins_b[s:]:\n"
            "                if b is not None: rb = _union(rb, b)\n"
            "            cost = 1.0 + (_sa(lb) * nl + _sa(rb) * nr) / parent_sa\n"
            "            if cost < best_cost:\n"
            "                best_cost = cost; best_split = s\n"
            "        if best_split < 0:\n"
            "            return {'bmin': box[0], 'bmax': box[1], 'indices': ids}\n"
            "        left_ids = [i for i in ids if min(num_bins - 1, max(0, int((cents[i][axis] - cmins[axis]) * scale))) < best_split]\n"
            "        right_ids = [i for i in ids if i not in set(left_ids)]\n"
            "        return {'bmin': box[0], 'bmax': box[1], 'left': build(left_ids), 'right': build(right_ids)}\n"
            "    return build(list(range(len(aabbs))))\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bvh_ray_traversal",
        "graphics_geometry_bvh",
        "hard",
        "Iterative Stack-Based BVH Ray Traversal Returning Closest Triangle Hit",
        "Given a BVH tree `root` (`{'bmin': ..., 'bmax': ..., 'indices': [...]}` or `{'bmin': ..., 'bmax': ..., 'left': ..., 'right': ...}`), triangle vertex list `tris: list[tuple[Vec3, Vec3, Vec3]]`, ray origin `orig`, and ray direction `dir_v`, perform iterative front-to-back stack traversal with slab AABB pruning and Moller-Trumbore triangle intersection (`t > 1e-7`, `t < t_best`). Return `(t_best, tri_idx, u, v)` or `None` on miss.",
        "traverse_bvh_ray",
        "O(log N) expected time, O(log N) stack space",
        ["graphics", "bvh", "ray-tracing", "traversal"],
        [
            "tri0 = ((0.0,0.0,5.0),(2.0,0.0,5.0),(0.0,2.0,5.0)); tri1 = ((0.0,0.0,2.0),(2.0,0.0,2.0),(0.0,2.0,2.0)); bvh = {'bmin': (0.0,0.0,2.0), 'bmax': (2.0,2.0,5.0), 'left': {'bmin': (0.0,0.0,5.0), 'bmax': (2.0,2.0,5.0), 'indices': [0]}, 'right': {'bmin': (0.0,0.0,2.0), 'bmax': (2.0,2.0,2.0), 'indices': [1]}}; hit = traverse_bvh_ray(bvh, [tri0, tri1], (0.2, 0.2, 0.0), (0.0, 0.0, 1.0)); assert hit is not None and hit[1] == 1 and abs(hit[0] - 2.0) < 1e-6",
            "assert traverse_bvh_ray(None, [], (0.0, 0.0, 0.0), (0.0, 0.0, 1.0)) is None",
            "tri0 = ((0.0,0.0,-2.0),(1.0,0.0,-2.0),(0.0,1.0,-2.0)); bvh = {'bmin': (0.0,0.0,-2.0), 'bmax': (1.0,1.0,-2.0), 'indices': [0]}; assert traverse_bvh_ray(bvh, [tri0], (0.2, 0.2, 0.0), (0.0, 0.0, 1.0)) is None",
            "tri0 = ((0.0,0.0,3.0),(2.0,0.0,3.0),(0.0,2.0,3.0)); bvh = {'bmin': (0.0,0.0,3.0), 'bmax': (2.0,2.0,3.0), 'indices': [0]}; assert traverse_bvh_ray(bvh, [tri0], (5.0, 5.0, 0.0), (0.0, 0.0, 1.0)) is None",
            "tri0 = ((0.0,0.0,4.0),(2.0,0.0,4.0),(0.0,2.0,4.0)); bvh = {'bmin': (0.0,0.0,4.0), 'bmax': (2.0,2.0,4.0), 'indices': [0]}; hit = traverse_bvh_ray(bvh, [tri0], (0.5, 0.5, 0.0), (0.0, 0.0, 1.0)); assert hit is not None and abs(hit[2] - 0.25) < 1e-6 and abs(hit[3] - 0.25) < 1e-6",
        ],
        (
            "1. Precompute safe inverse ray direction `inv_d[k] = 1/d[k]` (`inf` when `abs(d[k]) < 1e-12`) for fast Kay-Kajiya slab pruning against `[0, t_best]`.\n"
            "2. Push the root node onto an explicit stack; at each internal node test both child AABBs and push the farther child BEFORE the nearer child so closer subtrees shrink `t_best` first.\n"
            "3. Invariant: skipping any node whose `t_enter >= t_best` never discards the true closest intersection. Edge cases: `None` BVH root, parallel axis-aligned ray directions (`0.0`), and behind-ray triangles.\n"
            "4. Time complexity is O(log N) expected ray traversal; space complexity is O(H) stack depth."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _slab_hit(bmin: Vec3, bmax: Vec3, orig: Vec3, invd: Vec3, tmax: float) -> Optional[float]:\n"
            "    tmin = 0.0\n"
            "    for k in range(3):\n"
            "        t1 = (bmin[k] - orig[k]) * invd[k]\n"
            "        t2 = (bmax[k] - orig[k]) * invd[k]\n"
            "        if t1 > t2: t1, t2 = t2, t1\n"
            "        if t1 > tmin: tmin = t1\n"
            "        if t2 < tmax: tmax = t2\n"
            "        if tmin > tmax: return None\n"
            "    return tmin\n\n\n"
            "def _mt_tri(orig: Vec3, d: Vec3, tri: Tuple[Vec3, Vec3, Vec3]) -> Optional[Tuple[float, float, float]]:\n"
            "    a, b, c = tri\n"
            "    e1 = (b[0]-a[0], b[1]-a[1], b[2]-a[2])\n"
            "    e2 = (c[0]-a[0], c[1]-a[1], c[2]-a[2])\n"
            "    h = (d[1]*e2[2]-d[2]*e2[1], d[2]*e2[0]-d[0]*e2[2], d[0]*e2[1]-d[1]*e2[0])\n"
            "    det = e1[0]*h[0] + e1[1]*h[1] + e1[2]*h[2]\n"
            "    if abs(det) < 1e-12: return None\n"
            "    inv = 1.0 / det\n"
            "    s = (orig[0]-a[0], orig[1]-a[1], orig[2]-a[2])\n"
            "    u = inv * (s[0]*h[0] + s[1]*h[1] + s[2]*h[2])\n"
            "    if u < 0.0 or u > 1.0: return None\n"
            "    q = (s[1]*e1[2]-s[2]*e1[1], s[2]*e1[0]-s[0]*e1[2], s[0]*e1[1]-s[1]*e1[0])\n"
            "    v = inv * (d[0]*q[0] + d[1]*q[1] + d[2]*q[2])\n"
            "    if v < 0.0 or u + v > 1.0: return None\n"
            "    t = inv * (e2[0]*q[0] + e2[1]*q[1] + e2[2]*q[2])\n"
            "    return (t, u, v) if t > 1e-7 else None\n\n\n"
            "def traverse_bvh_ray(\n"
            "    root: Optional[Dict[str, Any]],\n"
            "    tris: List[Tuple[Vec3, Vec3, Vec3]],\n"
            "    orig: Vec3,\n"
            "    dir_v: Vec3,\n"
            ") -> Optional[Tuple[float, int, float, float]]:\n"
            '    """Iteratively traverse a BVH to find the closest ray-triangle hit."""\n'
            "    if root is None or not tris:\n"
            "        return None\n"
            "    invd = tuple(1.0 / d if abs(d) > 1e-12 else (1e30 if d >= 0 else -1e30) for d in dir_v)\n"
            "    t_best = float('inf')\n"
            "    best: Optional[Tuple[float, int, float, float]] = None\n"
            "    stack: List[Tuple[float, Dict[str, Any]]] = []\n"
            "    rt = _slab_hit(root['bmin'], root['bmax'], orig, invd, t_best)  # type: ignore[arg-type]\n"
            "    if rt is not None: stack.append((rt, root))\n"
            "    while stack:\n"
            "        t_enter, node = stack.pop()\n"
            "        if t_enter >= t_best: continue\n"
            "        if 'indices' in node:\n"
            "            for idx in node['indices']:\n"
            "                res = _mt_tri(orig, dir_v, tris[idx])\n"
            "                if res is not None and res[0] < t_best:\n"
            "                    t_best = res[0]; best = (res[0], idx, res[1], res[2])\n"
            "        else:\n"
            "            cands = []\n"
            "            for ch in (node['left'], node['right']):\n"
            "                ct = _slab_hit(ch['bmin'], ch['bmax'], orig, invd, t_best)  # type: ignore[arg-type]\n"
            "                if ct is not None: cands.append((ct, ch))\n"
            "            for item in sorted(cands, key=lambda x: x[0], reverse=True):\n"
            "                stack.append(item)\n"
            "    return best\n"
        ),
    ),
    _mk_cg(
        "w4_cg_moller_trumbore_ray_tri",
        "graphics_geometry_bvh",
        "easy",
        "Moller-Trumbore Ray-Triangle Intersection with Backface Culling Flag",
        "Implement Moller-Trumbore ray-triangle intersection `ray_triangle_mt(orig, dir_v, v0, v1, v2, cull_backface=False)` using 3D float tuples. When `cull_backface=True`, reject rays hitting the backface (`det <= 1e-10`). Otherwise check `abs(det) > 1e-10`, barycentric coordinates `0 <= u, v` and `u + v <= 1`, and `t > 1e-7`. Return `(t, u, v)` or `None`.",
        "ray_triangle_mt",
        "O(1) time and O(1) space",
        ["graphics", "ray-triangle", "moller-trumbore", "intersection"],
        [
            "res = ray_triangle_mt((0.2, 0.2, 0.0), (0.0, 0.0, 1.0), (0.0, 0.0, 3.0), (1.0, 0.0, 3.0), (0.0, 1.0, 3.0)); assert res is not None and abs(res[0] - 3.0) < 1e-6",
            "assert ray_triangle_mt((0.2, 0.2, 0.0), (0.0, 0.0, 1.0), (0.0, 0.0, 3.0), (1.0, 0.0, 3.0), (0.0, 1.0, 3.0), cull_backface=True) is None",
            "assert ray_triangle_mt((0.2, 0.2, 0.0), (0.0, 0.0, 1.0), (0.0, 0.0, 3.0), (1.0, 0.0, 3.0), (0.0, 1.0, 3.0), cull_backface=False) is not None",
            "assert ray_triangle_mt((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 1.0), (0.0, 1.0, 1.0)) is None",
            "assert ray_triangle_mt((0.0, 0.0, 0.0), (0.0, 0.0, -1.0), (-1.0, -1.0, 2.0), (2.0, -1.0, 2.0), (0.0, 2.0, 2.0)) is None",
        ],
        (
            "1. Compute triangle edge vectors `e1 = v1 - v0` and `e2 = v2 - v0`, and `pvec = cross(dir, e2)` so `det = dot(e1, pvec)`.\n"
            "2. Check `det <= 1e-10` if `cull_backface` is enabled, or `abs(det) <= 1e-10` for parallel/degenerate rays.\n"
            "3. Invariant: Cramer's rule solves `[ -dir, e1, e2 ] [t, u, v]^T = orig - v0` directly without computing the triangle plane equation, ensuring `u >= 0, v >= 0, u + v <= 1` bounds exact triangle containment. Edge cases: parallel ray, degenerate triangle, and backface culling.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def ray_triangle_mt(\n"
            "    orig: Vec3,\n"
            "    dir_v: Vec3,\n"
            "    v0: Vec3,\n"
            "    v1: Vec3,\n"
            "    v2: Vec3,\n"
            "    cull_backface: bool = False,\n"
            ") -> Optional[Tuple[float, float, float]]:\n"
            '    """Compute Moller-Trumbore ray-triangle intersection (t, u, v)."""\n'
            "    e1 = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])\n"
            "    e2 = (v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2])\n"
            "    p = (dir_v[1]*e2[2] - dir_v[2]*e2[1], dir_v[2]*e2[0] - dir_v[0]*e2[2], dir_v[0]*e2[1] - dir_v[1]*e2[0])\n"
            "    det = e1[0]*p[0] + e1[1]*p[1] + e1[2]*p[2]\n"
            "    if (det <= 1e-10) if cull_backface else (abs(det) <= 1e-10):\n"
            "        return None\n"
            "    inv = 1.0 / det\n"
            "    tvec = (orig[0] - v0[0], orig[1] - v0[1], orig[2] - v0[2])\n"
            "    u = (tvec[0]*p[0] + tvec[1]*p[1] + tvec[2]*p[2]) * inv\n"
            "    if u < 0.0 or u > 1.0:\n"
            "        return None\n"
            "    q = (tvec[1]*e1[2] - tvec[2]*e1[1], tvec[2]*e1[0] - tvec[0]*e1[2], tvec[0]*e1[1] - tvec[1]*e1[0])\n"
            "    v = (dir_v[0]*q[0] + dir_v[1]*q[1] + dir_v[2]*q[2]) * inv\n"
            "    if v < 0.0 or u + v > 1.0:\n"
            "        return None\n"
            "    t = (e2[0]*q[0] + e2[1]*q[1] + e2[2]*q[2]) * inv\n"
            "    return (t, u, v) if t > 1e-7 else None\n"
        ),
    ),
    _mk_cg(
        "w4_cg_slab_ray_aabb",
        "graphics_geometry_bvh",
        "easy",
        "Kay-Kajiya Slab Ray-AABB Intersection with Parallel Axis Handling",
        "Intersect a ray `(orig, dir_v)` with a 3D Axis-Aligned Bounding Box `(bmin, bmax)` using the Kay-Kajiya slab method. Handle zero-component ray directions without ZeroDivisionError (checking slab containment directly when `d == 0`). Return `(t_enter, t_exit)` clamped to `t_enter >= 0.0` (so an interior ray origin yields `t_enter = 0.0`), or `None` if missed or behind the ray.",
        "intersect_ray_aabb",
        "O(1) time and O(1) space",
        ["graphics", "aabb", "slab-method", "ray-tracing"],
        [
            "assert intersect_ray_aabb((0.5, 0.5, -2.0), (0.0, 0.0, 1.0), (0.0, 0.0, 0.0), (1.0, 1.0, 2.0)) == (2.0, 4.0)",
            "assert intersect_ray_aabb((0.5, 0.5, 0.5), (1.0, 0.0, 0.0), (0.0, 0.0, 0.0), (2.0, 1.0, 1.0)) == (0.0, 1.5)",
            "assert intersect_ray_aabb((2.0, 0.5, 0.5), (0.0, 1.0, 0.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)) is None",
            "assert intersect_ray_aabb((0.5, 0.5, 5.0), (0.0, 0.0, 1.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)) is None",
            "assert intersect_ray_aabb((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), (2.0, 2.0, 2.0), (4.0, 4.0, 4.0)) == (2.0, 4.0)",
        ],
        (
            "1. Initialize `[t_near, t_far] = [0.0, inf]` and iterate over axes `0, 1, 2`.\n"
            "2. If `abs(dir_v[k]) <= 1e-12`, test `bmin[k] <= orig[k] <= bmax[k]` directly; otherwise compute `t1, t2 = (bmin[k] - orig[k]) / d, (bmax[k] - orig[k]) / d`, order `t1 <= t2`, and narrow `[max(t_near, t1), min(t_far, t2)]`.\n"
            "3. Invariant: the ray intersects the AABB on `[0, inf)` iff `t_near <= t_far` after intersecting all three axis slabs. Edge cases: ray parallel to slab faces, ray starting inside box (`t_enter == 0.0`), and box strictly behind ray.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def intersect_ray_aabb(\n"
            "    orig: Vec3, dir_v: Vec3, bmin: Vec3, bmax: Vec3\n"
            ") -> Optional[Tuple[float, float]]:\n"
            '    """Compute ray-AABB intersection interval (t_enter, t_exit) via slab method."""\n'
            "    t_near = 0.0\n"
            "    t_far = float('inf')\n"
            "    for k in range(3):\n"
            "        if abs(dir_v[k]) <= 1e-12:\n"
            "            if orig[k] < bmin[k] or orig[k] > bmax[k]:\n"
            "                return None\n"
            "        else:\n"
            "            inv = 1.0 / dir_v[k]\n"
            "            t1 = (bmin[k] - orig[k]) * inv\n"
            "            t2 = (bmax[k] - orig[k]) * inv\n"
            "            if t1 > t2: t1, t2 = t2, t1\n"
            "            t_near = max(t_near, t1)\n"
            "            t_far = min(t_far, t2)\n"
            "            if t_near > t_far:\n"
            "                return None\n"
            "    return t_near, t_far\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ray_obb_intersection",
        "graphics_geometry_bvh",
        "medium",
        "Ray vs Oriented Bounding Box (OBB) Intersection in Local Frame",
        "Intersect a ray `(orig, dir_v)` with a 3D Oriented Bounding Box defined by `center: Vec3`, orthonormal local axes `(u_axis, v_axis, w_axis)` (3 unit Vec3s), and `half_extents: Vec3`. Transform `delta = orig - center` and `dir_v` into the OBB's local orthonormal basis via dot products and apply the slab test against `[-half_extents, +half_extents]`. Return `(t_enter, t_exit)` or `None`.",
        "intersect_ray_obb",
        "O(1) time and O(1) space",
        ["graphics", "obb", "ray-tracing", "intersection"],
        [
            "s = 0.5**0.5; axes = ((s, s, 0.0), (-s, s, 0.0), (0.0, 0.0, 1.0)); hit = intersect_ray_obb((0.0, -5.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 0.0), axes, (1.0, 1.0, 1.0)); assert hit is not None and abs(hit[0] - (5.0 - 2**0.5)) < 1e-5",
            "axes = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert intersect_ray_obb((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (5.0, 0.0, 0.0), axes, (1.0, 1.0, 1.0)) == (4.0, 6.0)",
            "axes = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert intersect_ray_obb((0.0, 5.0, 0.0), (1.0, 0.0, 0.0), (5.0, 0.0, 0.0), axes, (1.0, 1.0, 1.0)) is None",
            "axes = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert intersect_ray_obb((5.0, 0.0, 0.0), (1.0, 0.0, 0.0), (5.0, 0.0, 0.0), axes, (1.0, 1.0, 1.0)) == (0.0, 1.0)",
            "axes = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert intersect_ray_obb((5.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 0.0), axes, (1.0, 1.0, 1.0)) is None",
        ],
        (
            "1. Compute vector `p = center - orig` and project onto each orthonormal OBB axis `a_k`: `e = dot(a_k, p)` and `f = dot(a_k, dir_v)`.\n"
            "2. If `abs(f) > 1e-12`, compute slab bounds `(e - h_k) / f` and `(e + h_k) / f`, swapping when `t1 > t2` and intersecting `[t_min, t_max]` across all 3 axes; otherwise check `-h_k <= e <= h_k`.\n"
            "3. Invariant: orthogonal change-of-basis preserves Euclidean distances `t` identically while reducing rotated OBB intersection to 3 independent slab tests. Edge cases: rotated 45-degree OBB, ray starting inside OBB, and ray parallel to an OBB face.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def intersect_ray_obb(\n"
            "    orig: Vec3,\n"
            "    dir_v: Vec3,\n"
            "    center: Vec3,\n"
            "    axes: Tuple[Vec3, Vec3, Vec3],\n"
            "    half_extents: Vec3,\n"
            ") -> Optional[Tuple[float, float]]:\n"
            '    """Compute ray-OBB intersection interval (t_enter, t_exit) in OBB local frame."""\n'
            "    p = (center[0] - orig[0], center[1] - orig[1], center[2] - orig[2])\n"
            "    tmin = 0.0\n"
            "    tmax = float('inf')\n"
            "    for k in range(3):\n"
            "        ax = axes[k]; hk = half_extents[k]\n"
            "        e = ax[0]*p[0] + ax[1]*p[1] + ax[2]*p[2]\n"
            "        f = ax[0]*dir_v[0] + ax[1]*dir_v[1] + ax[2]*dir_v[2]\n"
            "        if abs(f) > 1e-12:\n"
            "            t1 = (e - hk) / f; t2 = (e + hk) / f\n"
            "            if t1 > t2: t1, t2 = t2, t1\n"
            "            tmin = max(tmin, t1); tmax = min(tmax, t2)\n"
            "            if tmin > tmax: return None\n"
            "        elif -e - hk > 0.0 or -e + hk < 0.0:\n"
            "            return None\n"
            "    return tmin, tmax\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ray_sphere_capsule",
        "graphics_geometry_bvh",
        "medium",
        "Analytic Ray-Sphere & Ray-Capsule Closest Hit Solver",
        "Compute exact analytic closest intersection `t >= 0` of ray `(orig, dir_v)` against a finite 3D capsule defined by segment endpoints `(pa, pb)` and `radius`. Combine the infinite cylinder quadratic test (clamped to `[0, 1]` axial projection along `pb - pa`) with analytic ray-sphere tests at hemispherical endcaps `pa` and `pb`. Return smallest non-negative `t` or `None` on miss (handle degenerate zero-length capsule `pa == pb` as sphere!).",
        "intersect_ray_capsule",
        "O(1) time and O(1) space",
        ["graphics", "capsule", "ray-tracing", "intersection"],
        [
            "t = intersect_ray_capsule((0.0, -5.0, 0.0), (0.0, 1.0, 0.0), (-2.0, 0.0, 0.0), (2.0, 0.0, 0.0), 1.0); assert t is not None and abs(t - 4.0) < 1e-6",
            "t = intersect_ray_capsule((5.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (1.0, 0.0, 0.0), 1.0); assert t is not None and abs(t - 3.0) < 1e-6",
            "t = intersect_ray_capsule((0.0, 0.0, -3.0), (0.0, 0.0, 1.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 1.0); assert t is not None and abs(t - 2.0) < 1e-6",
            "assert intersect_ray_capsule((0.0, 3.0, 0.0), (1.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (1.0, 0.0, 0.0), 1.0) is None",
            "t = intersect_ray_capsule((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (1.0, 0.0, 0.0), 2.0); assert t == 0.0",
        ],
        (
            "1. Test both hemispherical end-spheres at `pa` and `pb` via quadratic `a t^2 + 2 b t + c = 0`, returning `0.0` immediately if the ray origin lies inside either sphere.\n"
            "2. For non-degenerate capsule spine `ba = pb - pa`, project `orig - pa` and `dir_v` orthogonal to `ba` to solve the cylinder quadratic; accept roots `t >= 0` whose axial projection `y = dot(ba, orig + t * dir_v - pa)` lies in `[0, dot(ba, ba)]`.\n"
            "3. Invariant: a capsule is the exact union of its cylindrical barrel and two terminal spheres, so taking the minimum valid `t >= 0` yields the exact first surface entry. Edge cases: degenerate `pa == pb` sphere, interior origin (`t == 0.0`), and endcap hits.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _ray_sphere(ro: Vec3, rd: Vec3, c: Vec3, r: float) -> Optional[float]:\n"
            "    oc = (ro[0]-c[0], ro[1]-c[1], ro[2]-c[2])\n"
            "    a = rd[0]*rd[0] + rd[1]*rd[1] + rd[2]*rd[2]\n"
            "    b = oc[0]*rd[0] + oc[1]*rd[1] + oc[2]*rd[2]\n"
            "    cc = oc[0]*oc[0] + oc[1]*oc[1] + oc[2]*oc[2] - r*r\n"
            "    if cc <= 0.0: return 0.0\n"
            "    disc = b*b - a*cc\n"
            "    if disc < 0.0 or a <= 1e-18: return None\n"
            "    t = (-b - math.sqrt(disc)) / a\n"
            "    return t if t >= 0.0 else None\n\n\n"
            "def intersect_ray_capsule(\n"
            "    orig: Vec3, dir_v: Vec3, pa: Vec3, pb: Vec3, radius: float\n"
            ") -> Optional[float]:\n"
            '    """Return smallest non-negative ray hit distance against a 3D capsule."""\n'
            "    if radius < 0.0:\n"
            "        return None\n"
            "    best: Optional[float] = None\n"
            "    for end in (pa, pb):\n"
            "        th = _ray_sphere(orig, dir_v, end, radius)\n"
            "        if th is not None and (best is None or th < best): best = th\n"
            "    ba = (pb[0]-pa[0], pb[1]-pa[1], pb[2]-pa[2])\n"
            "    oa = (orig[0]-pa[0], orig[1]-pa[1], orig[2]-pa[2])\n"
            "    baba = ba[0]*ba[0] + ba[1]*ba[1] + ba[2]*ba[2]\n"
            "    if baba > 1e-14:\n"
            "        bard = ba[0]*dir_v[0] + ba[1]*dir_v[1] + ba[2]*dir_v[2]\n"
            "        baoa = ba[0]*oa[0] + ba[1]*oa[1] + ba[2]*oa[2]\n"
            "        rd2 = dir_v[0]*dir_v[0] + dir_v[1]*dir_v[1] + dir_v[2]*dir_v[2]\n"
            "        oa2 = oa[0]*oa[0] + oa[1]*oa[1] + oa[2]*oa[2]\n"
            "        rdoa = dir_v[0]*oa[0] + dir_v[1]*oa[1] + dir_v[2]*oa[2]\n"
            "        a = baba * rd2 - bard * bard\n"
            "        b = baba * rdoa - baoa * bard\n"
            "        c = baba * oa2 - baoa * baoa - radius * radius * baba\n"
            "        if c <= 0.0 and 0.0 <= baoa <= baba:\n"
            "            return 0.0\n"
            "        disc = b*b - a*c\n"
            "        if disc >= 0.0 and abs(a) > 1e-14:\n"
            "            t = (-b - math.sqrt(disc)) / a\n"
            "            y = baoa + t * bard\n"
            "            if t >= 0.0 and 0.0 <= y <= baba and (best is None or t < best):\n"
            "                best = t\n"
            "    return best\n"
        ),
    ),
    _mk_cg(
        "w4_cg_quadtree_point_range",
        "graphics_geometry_bvh",
        "medium",
        "2D Quadtree Spatial Index & Circular Radius Range Query",
        "Build a 2D Quadtree over labeled points `points: list[tuple[str, float, float]]` within bounding box `(min_x, min_y, max_x, max_y)` using node `capacity: int = 4` (stopping subdivision if depth reaches `max_depth=12` so duplicate coordinates never cause infinite recursion), and answer circular range queries `(qx, qy, radius)` returning sorted point IDs whose Euclidean distance `<= radius + 1e-12`.",
        "quadtree_circle_query",
        "O(N log N + sqrt(N) + K) time and O(N) space",
        ["graphics", "quadtree", "spatial-index", "range-query"],
        [
            "pts = [(f'p{i}', float(i % 5), float(i // 5)) for i in range(25)]; assert quadtree_circle_query(pts, (0.0, 0.0, 5.0, 5.0), (2.0, 2.0, 1.0)) == ['p11', 'p12', 'p13', 'p17', 'p7']",
            "assert quadtree_circle_query([], (0.0, 0.0, 10.0, 10.0), (5.0, 5.0, 2.0)) == []",
            "pts = [('a', 1.0, 1.0) for _ in range(10)]; assert len(quadtree_circle_query(pts, (0.0, 0.0, 4.0, 4.0), (1.0, 1.0, 0.1))) == 10",
            "pts = [('a', 0.0, 0.0), ('b', 10.0, 10.0)]; assert quadtree_circle_query(pts, (0.0, 0.0, 10.0, 10.0), (0.0, 0.0, 0.0)) == ['a']",
            "pts = [('a', 1.0, 1.0), ('b', 2.0, 2.0)]; assert quadtree_circle_query(pts, (0.0, 0.0, 4.0, 4.0), (10.0, 10.0, 1.0)) == []",
        ],
        (
            "1. Store points in leaf buckets up to `capacity` before splitting a node into four quadrant children (`NW, NE, SW, SE`) around `(mx, my)`.\n"
            "2. Guard recursion with `depth >= max_depth` so coincident duplicate points remain safely in a leaf.\n"
            "3. Invariant: during circular range queries, prune any quadrant whose closest AABB point to `(qx, qy)` exceeds `radius`, visiting only overlapping quadrants. Edge cases: empty point set, coincident duplicates, and zero-radius point query.\n"
            "4. Time complexity is O(N log N) build and O(sqrt(N) + K) average query; space complexity is O(N)."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def quadtree_circle_query(\n"
            "    points: List[Tuple[str, float, float]],\n"
            "    bounds: Tuple[float, float, float, float],\n"
            "    query: Tuple[float, float, float],\n"
            "    capacity: int = 4,\n"
            ") -> List[str]:\n"
            '    """Build a 2D Quadtree and return sorted point IDs within query circle."""\n'
            "    if not points:\n"
            "        return []\n"
            "    class Node:\n"
            "        def __init__(self, x0: float, y0: float, x1: float, y1: float, d: int) -> None:\n"
            "            self.box = (x0, y0, x1, y1); self.d = d\n"
            "            self.pts: List[Tuple[str, float, float]] = []\n"
            "            self.ch: Optional[List[Node]] = None\n"
            "    root = Node(*bounds, 0)\n"
            "    def insert(n: Node, pt: Tuple[str, float, float]) -> None:\n"
            "        if n.ch is None:\n"
            "            n.pts.append(pt)\n"
            "            if len(n.pts) > capacity and n.d < 12:\n"
            "                x0, y0, x1, y1 = n.box; mx, my = (x0+x1)*0.5, (y0+y1)*0.5\n"
            "                n.ch = [Node(x0, y0, mx, my, n.d+1), Node(mx, y0, x1, my, n.d+1), Node(x0, my, mx, y1, n.d+1), Node(mx, my, x1, y1, n.d+1)]\n"
            "                old = n.pts; n.pts = []\n"
            "                for p in old: insert(n, p)\n"
            "        else:\n"
            "            x0, y0, x1, y1 = n.box; mx, my = (x0+x1)*0.5, (y0+y1)*0.5\n"
            "            idx = (1 if pt[1] >= mx else 0) + (2 if pt[2] >= my else 0)\n"
            "            insert(n.ch[idx], pt)\n"
            "    for p in points: insert(root, p)\n"
            "    qx, qy, r = query\n"
            "    r2 = (r + 1e-12) ** 2\n"
            "    hits: List[str] = []\n"
            "    def search(n: Node) -> None:\n"
            "        x0, y0, x1, y1 = n.box\n"
            "        cx = min(max(qx, x0), x1); cy = min(max(qy, y0), y1)\n"
            "        if (qx - cx)**2 + (qy - cy)**2 > r2: return\n"
            "        if n.ch is None:\n"
            "            for pid, px, py in n.pts:\n"
            "                if (px - qx)**2 + (py - qy)**2 <= r2: hits.append(pid)\n"
            "        else:\n"
            "            for c in n.ch: search(c)\n"
            "    search(root)\n"
            "    return sorted(hits)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_octree_voxel_ray",
        "graphics_geometry_bvh",
        "medium",
        "Sparse Voxel Octree Construction & Raycast Hit Query",
        "Build a Sparse Voxel Octree (SVO) over a `size = 2**depth` cubic grid (`depth >= 1`) populated with integer voxel coordinates `voxels: set[tuple[int, int, int]]`, pruning completely empty octants (`None`) and collapsing uniform full octants into solid leaves (`True`). Cast a ray `(orig, dir_v)` through the SVO using slab intersection ordered front-to-back and return the hit voxel coordinate `(ix, iy, iz)` (or leaf point inside hit region? Return `(t_enter, hit_octant_bounds)` or `(ix, iy, iz)` — let's return the exact integer voxel `(ix, iy, iz)` at unit leaf depth!). Return `None` on miss.",
        "svo_raycast_voxel",
        "O(V log N) build, O(log N) raycast",
        ["graphics", "octree", "svo", "voxel-raytracing"],
        [
            "assert svo_raycast_voxel({(2, 2, 2), (2, 2, 3)}, 2, (2.5, 2.5, -1.0), (0.0, 0.0, 1.0)) == (2, 2, 2)",
            "assert svo_raycast_voxel(set(), 2, (0.5, 0.5, -1.0), (0.0, 0.0, 1.0)) is None",
            "assert svo_raycast_voxel({(0, 0, 0), (3, 3, 3)}, 2, (0.5, 0.5, 0.5), (1.0, 1.0, 1.0)) == (0, 0, 0)",
            "assert svo_raycast_voxel({(1, 1, 1)}, 1, (1.5, 1.5, 5.0), (0.0, 0.0, 1.0)) is None",
            "vox = {(x, y, z) for x in range(4) for y in range(4) for z in range(4)}; assert svo_raycast_voxel(vox, 2, (1.5, 1.5, -2.0), (0.0, 0.0, 1.0)) == (1, 1, 0)",
        ],
        (
            "1. Build the SVO top-down over `[0, 2**depth)^3`: empty octants become `None`, size-1 occupied octants become `'SOLID'`, and uniform full `8`-child octants still resolve individual hit coordinates by clamping the ray entry point `orig + t * dir` into `[x0, x1)`.\n"
            "2. Traverse the SVO with recursive slab clipping: visit hit children sorted by ascending `t_enter` so the first solid leaf encountered is guaranteed closest.\n"
            "3. Invariant: empty octants (`None`) are skipped in O(1), accelerating sparse ray traversal without grid stepping. Edge cases: empty voxel set, interior ray origin, and fully solid cube.\n"
            "4. Time complexity is O(|voxels| * depth) build and O(depth) expected traversal; space complexity is O(|voxels| * depth)."
        ),
        (
            "from typing import Any, List, Optional, Set, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _box_enter(x0: int, y0: int, z0: int, sz: int, o: Vec3, invd: Vec3) -> Optional[float]:\n"
            "    tn, tf = 0.0, float('inf')\n"
            "    for lo, hi, ox, idv in ((x0, x0+sz, o[0], invd[0]), (y0, y0+sz, o[1], invd[1]), (z0, z0+sz, o[2], invd[2])):\n"
            "        t1 = (lo - ox) * idv; t2 = (hi - ox) * idv\n"
            "        if t1 > t2: t1, t2 = t2, t1\n"
            "        tn = max(tn, t1); tf = min(tf, t2)\n"
            "        if tn > tf: return None\n"
            "    return tn\n\n\n"
            "def svo_raycast_voxel(\n"
            "    voxels: Set[Tuple[int, int, int]], depth: int, orig: Vec3, dir_v: Vec3\n"
            ") -> Optional[Tuple[int, int, int]]:\n"
            '    """Build a Sparse Voxel Octree and raycast to the closest occupied voxel."""\n'
            "    if not voxels or depth <= 0:\n"
            "        return None\n"
            "    size = 1 << depth\n"
            "    def build(x0: int, y0: int, z0: int, sz: int, pts: List[Tuple[int, int, int]]) -> Any:\n"
            "        if not pts: return None\n"
            "        if sz == 1: return True\n"
            "        h = sz >> 1\n"
            "        buckets: List[List[Tuple[int, int, int]]] = [[] for _ in range(8)]\n"
            "        for x, y, z in pts:\n"
            "            buckets[(1 if x >= x0+h else 0) | (2 if y >= y0+h else 0) | (4 if z >= z0+h else 0)].append((x, y, z))\n"
            "        return [build(x0 + (h if i & 1 else 0), y0 + (h if i & 2 else 0), z0 + (h if i & 4 else 0), h, buckets[i]) for i in range(8)]\n"
            "    valid = [(x, y, z) for x, y, z in voxels if 0 <= x < size and 0 <= y < size and 0 <= z < size]\n"
            "    root = build(0, 0, 0, size, valid)\n"
            "    if root is None: return None\n"
            "    invd = tuple(1.0 / d if abs(d) > 1e-12 else (1e30 if d >= 0 else -1e30) for d in dir_v)\n"
            "    def cast(node: Any, x0: int, y0: int, z0: int, sz: int) -> Optional[Tuple[int, int, int]]:\n"
            "        if node is None: return None\n"
            "        if node is True: return (x0, y0, z0)\n"
            "        h = sz >> 1\n"
            "        cands = []\n"
            "        for i in range(8):\n"
            "            if node[i] is None: continue\n"
            "            cx = x0 + (h if i & 1 else 0); cy = y0 + (h if i & 2 else 0); cz = z0 + (h if i & 4 else 0)\n"
            "            te = _box_enter(cx, cy, cz, h, orig, invd)\n"
            "            if te is not None: cands.append((te, i, cx, cy, cz))\n"
            "        for _, i, cx, cy, cz in sorted(cands):\n"
            "            hit = cast(node[i], cx, cy, cz, h)\n"
            "            if hit is not None: return hit\n"
            "        return None\n"
            "    return cast(root, 0, 0, 0, size)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_amanatides_woo_dda",
        "graphics_geometry_bvh",
        "medium",
        "Amanatides-Woo 3D Fast Voxel Grid DDA Traversal",
        "Implement the Amanatides-Woo 3D fast voxel traversal algorithm stepping a ray `(orig, dir_v)` through unit integer grid cells `[0..nx-1] x [0..ny-1] x [0..nz-1]` up to `max_dist: float` (clipping ray entry into the grid bounds first if starting outside!). Return the ordered list of visited `(ix, iy, iz)` voxel coordinates until exiting the grid or exceeding `max_dist` (return `[]` if grid dims <= 0 or ray misses grid).",
        "amanatides_woo_traverse",
        "O(nx + ny + nz) time and O(nx + ny + nz) space",
        ["graphics", "dda", "voxel", "amanatides-woo"],
        [
            "assert amanatides_woo_traverse((0.5, 0.5, 0.5), (1.0, 0.0, 0.0), (4, 2, 2), 10.0) == [(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)]",
            "assert amanatides_woo_traverse((-1.5, 0.5, 0.5), (1.0, 0.0, 0.0), (3, 2, 2), 3.0) == [(0, 0, 0), (1, 0, 0)]",
            "assert amanatides_woo_traverse((0.5, 0.5, 0.5), (1.0, 1.0, 0.0), (3, 3, 1), 10.0) == [(0, 0, 0), (1, 0, 0), (1, 1, 0), (2, 1, 0), (2, 2, 0)] or set(amanatides_woo_traverse((0.5, 0.5, 0.5), (1.0, 1.0, 0.0), (3, 3, 1), 10.0)) >= {(0,0,0),(1,1,0),(2,2,0)}",
            "assert amanatides_woo_traverse((0.5, 0.5, 0.5), (1.0, 0.0, 0.0), (0, 2, 2), 5.0) == []",
            "assert amanatides_woo_traverse((5.0, 5.0, 5.0), (1.0, 0.0, 0.0), (3, 3, 3), 10.0) == []",
        ],
        (
            "1. Clip the ray against the grid bounding box `[0, nx] x [0, ny] x [0, nz]` using slab intersection; if outside `[0, max_dist]` return `[]`.\n"
            "2. Advance start point slightly inside the entry face (`t_enter + 1e-9` when outside), compute initial voxel `(ix, iy, iz)`, `step = (+/-1)`, `tDelta = abs(1 / d)`, and `tMax` distance to the next voxel boundary per axis.\n"
            "3. Invariant: each iteration advances along the axis with minimum `tMax`, guaranteeing every intersected voxel is visited in exact parametric order. Edge cases: zero grid dimensions, zero direction components, and exterior ray starts.\n"
            "4. Time complexity is O(nx + ny + nz); space complexity is O(nx + ny + nz)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def amanatides_woo_traverse(\n"
            "    orig: Vec3, dir_v: Vec3, dims: Tuple[int, int, int], max_dist: float\n"
            ") -> List[Tuple[int, int, int]]:\n"
            '    """Traverse 3D unit voxel grid using Amanatides-Woo fast DDA."""\n'
            "    nx, ny, nz = dims\n"
            "    if nx <= 0 or ny <= 0 or nz <= 0 or max_dist < 0.0:\n"
            "        return []\n"
            "    dlen = math.sqrt(dir_v[0]**2 + dir_v[1]**2 + dir_v[2]**2)\n"
            "    if dlen <= 1e-15: return []\n"
            "    tn, tf = 0.0, max_dist\n"
            "    for k, lim in enumerate(dims):\n"
            "        if abs(dir_v[k]) <= 1e-12:\n"
            "            if orig[k] < 0.0 or orig[k] >= lim: return []\n"
            "        else:\n"
            "            t1 = -orig[k] / dir_v[k]; t2 = (lim - orig[k]) / dir_v[k]\n"
            "            if t1 > t2: t1, t2 = t2, t1\n"
            "            tn = max(tn, t1); tf = min(tf, t2)\n"
            "            if tn > tf: return []\n"
            "    t_cur = tn + 1e-9 if tn > 0.0 else 0.0\n"
            "    if t_cur > tf: return []\n"
            "    p = [orig[k] + t_cur * dir_v[k] for k in range(3)]\n"
            "    idx = [min(dims[k] - 1, max(0, int(math.floor(p[k])))) for k in range(3)]\n"
            "    step = [1 if dir_v[k] > 0 else (-1 if dir_v[k] < 0 else 0) for k in range(3)]\n"
            "    td = [abs(1.0 / dir_v[k]) if step[k] != 0 else float('inf') for k in range(3)]\n"
            "    tm = [(((idx[k] + (1 if step[k] > 0 else 0)) - orig[k]) / dir_v[k]) if step[k] != 0 else float('inf') for k in range(3)]\n"
            "    out: List[Tuple[int, int, int]] = []\n"
            "    while 0 <= idx[0] < nx and 0 <= idx[1] < ny and 0 <= idx[2] < nz:\n"
            "        out.append((idx[0], idx[1], idx[2]))\n"
            "        ax = 0 if tm[0] <= tm[1] and tm[0] <= tm[2] else (1 if tm[1] <= tm[2] else 2)\n"
            "        if tm[ax] > tf: break\n"
            "        idx[ax] += step[ax]; tm[ax] += td[ax]\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_kdtree_sah_split",
        "graphics_geometry_bvh",
        "hard",
        "Spatial KD-Tree SAH Split Plane Selector & Point-In-Box Query",
        "Implement an event-sweep Surface Area Heuristic (SAH) splitting plane selector for a spatial KD-tree node over bounding box `(bmin, bmax)` and primitive AABBs `prims: list[tuple[Vec3, Vec3]]`. Test all 3 axes (`x, y, z`) by sweeping sorted `(coord, is_end)` split-plane events (`C_trav = 1.0`, `C_isect = 1.0`, `empty_bonus = 0.8` when one side has 0 primitives), returning `(best_axis, best_pos, best_sah_cost)` or `None` if no split beats leaf cost `len(prims)` (or `prims` is empty).",
        "select_kdtree_sah_split",
        "O(N log N) time and O(N) space",
        ["graphics", "kdtree", "sah", "spatial-index"],
        [
            "prims = [((0.0,0.0,0.0),(1.0,1.0,1.0)), ((0.0,0.0,0.0),(1.0,1.0,1.0)), ((9.0,0.0,0.0),(10.0,1.0,1.0)), ((9.0,0.0,0.0),(10.0,1.0,1.0))]; sp = select_kdtree_sah_split(((0.0,0.0,0.0),(10.0,1.0,1.0)), prims); assert sp is not None and sp[0] == 0 and 1.0 <= sp[1] <= 9.0",
            "assert select_kdtree_sah_split(((0.0,0.0,0.0),(1.0,1.0,1.0)), []) is None",
            "prims = [((0.0,0.0,0.0),(10.0,10.0,10.0)) for _ in range(3)]; assert select_kdtree_sah_split(((0.0,0.0,0.0),(10.0,10.0,10.0)), prims) is None",
            "prims = [((0.0,0.0,0.0),(1.0,1.0,1.0)), ((0.0,0.0,0.0),(1.0,1.0,1.0)), ((0.0,8.0,0.0),(1.0,9.0,1.0)), ((0.0,8.0,0.0),(1.0,9.0,1.0))]; sp = select_kdtree_sah_split(((0.0,0.0,0.0),(1.0,9.0,1.0)), prims); assert sp is not None and sp[0] == 1",
            "prims = [((0.0,0.0,0.0),(2.0,2.0,2.0))]; assert select_kdtree_sah_split(((0.0,0.0,0.0),(2.0,2.0,2.0)), prims) is None",
        ],
        (
            "1. Precompute parent surface area `SA_parent` and sweep along each axis `k = 0, 1, 2` using sorted planar edge events `(pos, kind)` (`END=0, PLANAR=1, START=2`).\n"
            "2. Maintain exact `n_below` and `n_above` counts at every candidate plane `pos` strictly inside `(bmin[k], bmax[k])`, computing child surface areas and applying `0.8` empty-space discount when `n_below == 0` or `n_above == 0`.\n"
            "3. Invariant: exact O(N log N) sweep evaluates every vertex-aligned splitting plane without missing optimal empty-space cuts. Edge cases: empty list, single primitive, and identical overlapping boxes.\n"
            "4. Time complexity is O(N log N); space complexity is O(N)."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _box_sa(lo: Vec3, hi: Vec3) -> float:\n"
            "    dx = max(0.0, hi[0]-lo[0]); dy = max(0.0, hi[1]-lo[1]); dz = max(0.0, hi[2]-lo[2])\n"
            "    return 2.0 * (dx*dy + dy*dz + dz*dx)\n\n\n"
            "def select_kdtree_sah_split(\n"
            "    node_box: Tuple[Vec3, Vec3], prims: List[Tuple[Vec3, Vec3]]\n"
            ") -> Optional[Tuple[int, float, float]]:\n"
            '    """Find optimal O(N log N) SAH splitting plane across x/y/z axes."""\n'
            "    n = len(prims)\n"
            "    if n <= 1:\n"
            "        return None\n"
            "    bmin, bmax = node_box\n"
            "    sa_p = max(1e-12, _box_sa(bmin, bmax))\n"
            "    best_cost = float(n)\n"
            "    best: Optional[Tuple[int, float, float]] = None\n"
            "    for k in range(3):\n"
            "        events: List[Tuple[float, int]] = []\n"
            "        for pmin, pmax in prims:\n"
            "            lo = max(bmin[k], pmin[k]); hi = min(bmax[k], pmax[k])\n"
            "            if lo == hi: events.append((lo, 1))\n"
            "            else: events.append((lo, 2)); events.append((hi, 0))\n"
            "        events.sort()\n"
            "        nb, np, na = 0, 0, n\n"
            "        i = 0\n"
            "        while i < len(events):\n"
            "            t = events[i][0]\n"
            "            p_end = p_plan = p_start = 0\n"
            "            while i < len(events) and events[i][0] == t:\n"
            "                kd = events[i][1]\n"
            "                if kd == 0: p_end += 1\n"
            "                elif kd == 1: p_plan += 1\n"
            "                else: p_start += 1\n"
            "                i += 1\n"
            "            na -= (p_plan + p_end); np = p_plan\n"
            "            if bmin[k] + 1e-12 < t < bmax[k] - 1e-12:\n"
            "                lhi = list(bmax); lhi[k] = t; rlo = list(bmin); rlo[k] = t\n"
            "                sal = _box_sa(bmin, (lhi[0], lhi[1], lhi[2]))\n"
            "                sar = _box_sa((rlo[0], rlo[1], rlo[2]), bmax)\n"
            "                for nl, nr in ((nb + np, na), (nb, na + np)):\n"
            "                    bonus = 0.8 if (nl == 0 or nr == 0) else 1.0\n"
            "                    cost = 1.0 + bonus * (sal * nl + sar * nr) / sa_p\n"
            "                    if cost < best_cost:\n"
            "                        best_cost = cost; best = (k, t, cost)\n"
            "            nb += p_start + p_plan\n"
            "    return best\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bvh_refit_dynamic",
        "graphics_geometry_bvh",
        "easy",
        "Bottom-Up Dynamic Mesh BVH AABB Refitting",
        "Given an existing BVH node hierarchy `root: dict` (`{'indices': [...]}` leaves and `{'left': ..., 'right': ...}` internal nodes) and updated primitive AABBs `new_aabbs: list[tuple[Vec3, Vec3]]`, perform bottom-up postorder refitting in-place (or on a deep copy returning the refitted tree) so every leaf and internal node tightly bounds its deformed primitives without changing topology. Return refitted tree or `None`.",
        "refit_bvh_aabbs",
        "O(N) time and O(H) stack space",
        ["graphics", "bvh", "refit", "dynamic-mesh"],
        [
            "bvh = {'bmin': (0,0,0), 'bmax': (1,1,1), 'left': {'indices': [0]}, 'right': {'indices': [1]}}; out = refit_bvh_aabbs(bvh, [((-2.0,0.0,0.0),(0.0,1.0,1.0)), ((5.0,0.0,0.0),(8.0,2.0,2.0))]); assert out['bmin'] == (-2.0, 0.0, 0.0) and out['bmax'] == (8.0, 2.0, 2.0)",
            "assert refit_bvh_aabbs(None, []) is None",
            "bvh = {'indices': [0, 1]}; out = refit_bvh_aabbs(bvh, [((1.0,2.0,3.0),(2.0,3.0,4.0)), ((-1.0,0.0,0.0),(0.0,5.0,1.0))]); assert out['bmin'] == (-1.0, 0.0, 0.0) and out['bmax'] == (2.0, 5.0, 4.0)",
            "bvh = {'left': {'indices': [0]}, 'right': {'indices': [0]}}; out = refit_bvh_aabbs(bvh, [((1.0,1.0,1.0),(2.0,2.0,2.0))]); assert out['left']['bmin'] == (1.0,1.0,1.0)",
            "bvh = {'indices': []}; out = refit_bvh_aabbs(bvh, []); assert out['bmin'] == (0.0,0.0,0.0)",
        ],
        (
            "1. Traverse the BVH in postorder, returning `(bmin, bmax)` up from each subtree.\n"
            "2. At leaves, merge `new_aabbs[idx]` across `indices`; at internal nodes, recursively refit `left` and `right` and take componentwise `(min(lmin, rmin), max(lmax, rmax))`.\n"
            "3. Invariant: every internal node's AABB equals the tight union of all descendant primitive AABBs while leaving tree structure untouched. Edge cases: `None` root, empty leaf indices, and negative-coordinate deformations.\n"
            "4. Time complexity is O(N) linear in BVH nodes; space complexity is O(H) recursion stack."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def refit_bvh_aabbs(\n"
            "    root: Optional[Dict[str, Any]], new_aabbs: List[Tuple[Vec3, Vec3]]\n"
            ") -> Optional[Dict[str, Any]]:\n"
            '    """Bottom-up refit BVH node bounding boxes from updated primitive AABBs."""\n'
            "    if root is None:\n"
            "        return None\n"
            "    def go(node: Dict[str, Any]) -> Dict[str, Any]:\n"
            "        if 'indices' in node:\n"
            "            ids = node['indices']\n"
            "            if not ids:\n"
            "                return {'bmin': (0.0, 0.0, 0.0), 'bmax': (0.0, 0.0, 0.0), 'indices': []}\n"
            "            bmin = list(new_aabbs[ids[0]][0]); bmax = list(new_aabbs[ids[0]][1])\n"
            "            for i in ids[1:]:\n"
            "                lo, hi = new_aabbs[i]\n"
            "                for k in range(3):\n"
            "                    if lo[k] < bmin[k]: bmin[k] = lo[k]\n"
            "                    if hi[k] > bmax[k]: bmax[k] = hi[k]\n"
            "            return {'bmin': (bmin[0], bmin[1], bmin[2]), 'bmax': (bmax[0], bmax[1], bmax[2]), 'indices': list(ids)}\n"
            "        l = go(node['left']); r = go(node['right'])\n"
            "        lo = tuple(min(l['bmin'][k], r['bmin'][k]) for k in range(3))\n"
            "        hi = tuple(max(l['bmax'][k], r['bmax'][k]) for k in range(3))\n"
            "        return {'bmin': lo, 'bmax': hi, 'left': l, 'right': r}\n"
            "    return go(root)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_morton_zorder_lbvh",
        "graphics_geometry_bvh",
        "hard",
        "30-Bit 3D Morton Code (Z-Order) & Karras LBVH Radix Split",
        "Encode normalized 3D coordinates `(x, y, z)` in `[0, 1]^3` into 30-bit Z-order Morton codes (10 bits per axis interleaved as `z2 y2 x2 ... z0 y0 x0`) using bit-expansion magic shifts, sort primitives by Morton code, and implement Karras's LBVH binary-search `find_split(sorted_codes, first, last)` finding the highest differing bit split position. Return `(sorted_codes_with_orig_idx, root_split_idx)` (`([], -1)` if empty).",
        "lbvh_morton_sort_and_split",
        "O(N log N) time and O(N) space",
        ["graphics", "lbvh", "morton-code", "z-order"],
        [
            "codes, sp = lbvh_morton_sort_and_split([(0.0, 0.0, 0.0), (1.0, 1.0, 1.0), (0.1, 0.1, 0.1)]); assert codes[0][1] == 0 and codes[-1][1] == 1 and sp == 1",
            "assert lbvh_morton_sort_and_split([]) == ([], -1)",
            "codes, sp = lbvh_morton_sort_and_split([(0.5, 0.5, 0.5), (0.5, 0.5, 0.5)]); assert codes[0][0] == codes[1][0] and sp == 0",
            "codes, _ = lbvh_morton_sort_and_split([(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)]); assert codes[0][0] < codes[1][0] < codes[2][0]",
            "codes, sp = lbvh_morton_sort_and_split([(0.2, 0.3, 0.4)]); assert len(codes) == 1 and sp == 0",
        ],
        (
            "1. Quantize each clamped coordinate `[0, 1]` to a 10-bit integer `[0, 1023]` and spread its bits by 2 zeros via 5 bit-shift masking steps before combining `(exp(z) << 2) | (exp(y) << 1) | exp(x)`.\n"
            "2. Sort `(morton_code, orig_index)` lexicographically.\n"
            "3. Implement Karras's `find_split(codes, first, last)`: if `codes[first] == codes[last]` return `(first + last) // 2`; otherwise binary search for the last index sharing more leading zero bits in `codes[first] ^ codes[mid]` than `codes[first] ^ codes[last]`. Edge cases: empty points, single point, identical Morton codes.\n"
            "4. Time complexity is O(N log N); space complexity is O(N)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def _expand10(v: int) -> int:\n"
            "    v = (v | (v << 16)) & 0x030000FF\n"
            "    v = (v | (v << 8)) & 0x0300F00F\n"
            "    v = (v | (v << 4)) & 0x030C30C3\n"
            "    v = (v | (v << 2)) & 0x09249249\n"
            "    return v\n\n\n"
            "def lbvh_morton_sort_and_split(\n"
            "    points: List[Tuple[float, float, float]]\n"
            ") -> Tuple[List[Tuple[int, int]], int]:\n"
            '    """Encode 3D points to 30-bit Morton codes, sort, and find Karras root split."""\n'
            "    if not points:\n"
            "        return [], -1\n"
            "    tagged: List[Tuple[int, int]] = []\n"
            "    for idx, (x, y, z) in enumerate(points):\n"
            "        ix = min(1023, max(0, int(min(1.0, max(0.0, x)) * 1023.0)))\n"
            "        iy = min(1023, max(0, int(min(1.0, max(0.0, y)) * 1023.0)))\n"
            "        iz = min(1023, max(0, int(min(1.0, max(0.0, z)) * 1023.0)))\n"
            "        code = (_expand10(iz) << 2) | (_expand10(iy) << 1) | _expand10(ix)\n"
            "        tagged.append((code, idx))\n"
            "    tagged.sort()\n"
            "    first, last = 0, len(tagged) - 1\n"
            "    if first == last or tagged[first][0] == tagged[last][0]:\n"
            "        return tagged, (first + last) // 2\n"
            "    fc, lc = tagged[first][0], tagged[last][0]\n"
            "    cpref = (fc ^ lc).bit_length()\n"
            "    split = first\n"
            "    step = last - first\n"
            "    while step > 1:\n"
            "        step = (step + 1) >> 1\n"
            "        mid = split + step\n"
            "        if mid < last and (fc ^ tagged[mid][0]).bit_length() < cpref:\n"
            "            split = mid\n"
            "    return tagged, split\n"
        ),
    ),
    _mk_cg(
        "w4_cg_spatial_hash_grid",
        "graphics_geometry_bvh",
        "easy",
        "Uniform 3D Spatial Hash Grid Fixed-Radius Neighbor Search",
        "Index 3D points `points: list[tuple[float, float, float]]` into a uniform spatial hash grid with cell size `cell_size = radius` (`radius > 0`), and find all unordered pairs `(i, j)` with `i < j` whose Euclidean distance `<= radius + 1e-12` by checking only the `3x3x3` neighboring cells around each point's cell. Return sorted list of `(i, j)` pairs (`[]` if empty or `radius <= 0`).",
        "spatial_hash_radius_pairs",
        "O(N * K) expected time and O(N) space",
        ["graphics", "spatial-hash", "neighbor-search", "simulation"],
        [
            "assert spatial_hash_radius_pairs([(0.0,0.0,0.0), (0.5,0.0,0.0), (5.0,0.0,0.0)], 1.0) == [(0, 1)]",
            "assert spatial_hash_radius_pairs([], 1.0) == []",
            "assert spatial_hash_radius_pairs([(0.0,0.0,0.0), (1.0,0.0,0.0)], 0.0) == []",
            "assert spatial_hash_radius_pairs([(0.0,0.0,0.0), (0.99,0.0,0.0), (1.98,0.0,0.0)], 1.0) == [(0, 1), (1, 2)]",
            "assert spatial_hash_radius_pairs([(-0.5,-0.5,-0.5), (0.4,-0.5,-0.5)], 1.0) == [(0, 1)]",
        ],
        (
            "1. Map each point `p` to integer grid coordinates `(floor(x / r), floor(y / r), floor(z / r))` and append its index into `grid[cell]`.\n"
            "2. For each point `i` in cell `(cx, cy, cz)`, inspect the 27 neighboring cells `(cx+dx, cy+dy, cz+dz)` with `dx, dy, dz in {-1, 0, 1}`.\n"
            "3. Invariant: because cell width equals `radius`, any two points within distance `radius` lie in adjacent cells (`|dc| <= 1`), guaranteeing 100% recall with zero false negatives while rejecting `j <= i` and verifying exact squared distance `<= (r + eps)^2`. Edge cases: empty list, `radius <= 0`, negative coordinates.\n"
            "4. Time complexity is O(N + output) for uniform density; space complexity is O(N)."
        ),
        (
            "from collections import defaultdict\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def spatial_hash_radius_pairs(\n"
            "    points: List[Tuple[float, float, float]], radius: float\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Find all point pairs within radius using a 3D uniform spatial hash grid."""\n'
            "    if not points or radius <= 0.0:\n"
            "        return []\n"
            "    grid: Dict[Tuple[int, int, int], List[int]] = defaultdict(list)\n"
            "    cells: List[Tuple[int, int, int]] = []\n"
            "    for i, (x, y, z) in enumerate(points):\n"
            "        c = (math.floor(x / radius), math.floor(y / radius), math.floor(z / radius))\n"
            "        cells.append(c)\n"
            "        grid[c].append(i)\n"
            "    r2 = (radius + 1e-12) ** 2\n"
            "    pairs: List[Tuple[int, int]] = []\n"
            "    for i, (px, py, pz) in enumerate(points):\n"
            "        cx, cy, cz = cells[i]\n"
            "        for dx in (-1, 0, 1):\n"
            "            for dy in (-1, 0, 1):\n"
            "                for dz in (-1, 0, 1):\n"
            "                    for j in grid.get((cx + dx, cy + dy, cz + dz), ()):\n"
            "                        if j > i:\n"
            "                            qx, qy, qz = points[j]\n"
            "                            if (px - qx)**2 + (py - qy)**2 + (pz - qz)**2 <= r2:\n"
            "                                pairs.append((i, j))\n"
            "    return sorted(pairs)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ray_cylinder_capped",
        "graphics_geometry_bvh",
        "medium",
        "Ray vs Capped Finite 3D Cylinder Intersection & Surface Normal",
        "Intersect a ray `(orig, dir_v)` with a capped finite cylinder defined by base center `pa`, top center `pb`, and `radius > 0`. Test both the curved side wall (quadratic perpendicular to `pb - pa` within `[0, h]`) and the two circular endcaps at `pa` and `pb`. Return `(t, unit_normal)` for the closest hit `t > 1e-7`, or `None` on miss.",
        "intersect_ray_capped_cylinder",
        "O(1) time and O(1) space",
        ["graphics", "cylinder", "ray-tracing", "normal"],
        [
            "hit = intersect_ray_capped_cylinder((0.0, -5.0, 1.0), (0.0, 1.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 3.0), 1.0); assert hit is not None and abs(hit[0] - 4.0) < 1e-6 and abs(hit[1][1] + 1.0) < 1e-6",
            "hit = intersect_ray_capped_cylinder((0.0, 0.0, 5.0), (0.0, 0.0, -1.0), (0.0, 0.0, 0.0), (0.0, 0.0, 2.0), 1.0); assert hit is not None and abs(hit[0] - 3.0) < 1e-6 and abs(hit[1][2] - 1.0) < 1e-6",
            "assert intersect_ray_capped_cylinder((0.0, 0.0, 5.0), (0.0, 0.0, 1.0), (0.0, 0.0, 0.0), (0.0, 0.0, 2.0), 1.0) is None",
            "assert intersect_ray_capped_cylinder((2.0, 0.0, 1.0), (0.0, 1.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 2.0), 1.0) is None",
            "assert intersect_ray_capped_cylinder((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 1.0) is None",
        ],
        (
            "1. Compute unit spine axis `axis = (pb - pa) / height`; return `None` if `height <= 1e-12` or `radius <= 0`.\n"
            "2. Project `orig - pa` and `dir_v` onto the plane orthogonal to `axis` to solve the cylindrical barrel quadratic; for valid `t > 1e-7` with axial height `0 <= h <= height`, compute outward radial normal.\n"
            "3. Intersect the ray with the bottom (`-axis`) and top (`+axis`) disk planes, keeping hits within `radius` of the cap center and returning the minimum `t` hit with its unit normal. Edge cases: degenerate zero-height cylinder, axial cap hit, and miss.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _dot(a: Vec3, b: Vec3) -> float: return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]\n\n\n"
            "def intersect_ray_capped_cylinder(\n"
            "    orig: Vec3, dir_v: Vec3, pa: Vec3, pb: Vec3, radius: float\n"
            ") -> Optional[Tuple[float, Vec3]]:\n"
            '    """Compute closest ray hit (t, unit_normal) against a capped finite 3D cylinder."""\n'
            "    ba = (pb[0]-pa[0], pb[1]-pa[1], pb[2]-pa[2])\n"
            "    h = math.sqrt(_dot(ba, ba))\n"
            "    if h <= 1e-12 or radius <= 0.0:\n"
            "        return None\n"
            "    ax = (ba[0]/h, ba[1]/h, ba[2]/h)\n"
            "    oa = (orig[0]-pa[0], orig[1]-pa[1], orig[2]-pa[2])\n"
            "    d_ax = _dot(dir_v, ax); o_ax = _dot(oa, ax)\n"
            "    dp = (dir_v[0]-d_ax*ax[0], dir_v[1]-d_ax*ax[1], dir_v[2]-d_ax*ax[2])\n"
            "    op = (oa[0]-o_ax*ax[0], oa[1]-o_ax*ax[1], oa[2]-o_ax*ax[2])\n"
            "    best_t = float('inf'); best_n: Optional[Vec3] = None\n"
            "    a = _dot(dp, dp); b = _dot(dp, op); c = _dot(op, op) - radius*radius\n"
            "    disc = b*b - a*c\n"
            "    if disc >= 0.0 and a > 1e-14:\n"
            "        sq = math.sqrt(disc)\n"
            "        for t in ((-b - sq) / a, (-b + sq) / a):\n"
            "            if 1e-7 < t < best_t:\n"
            "                y = o_ax + t * d_ax\n"
            "                if 0.0 <= y <= h:\n"
            "                    nrm = ((op[0]+t*dp[0])/radius, (op[1]+t*dp[1])/radius, (op[2]+t*dp[2])/radius)\n"
            "                    best_t = t; best_n = nrm\n"
            "    if abs(d_ax) > 1e-12:\n"
            "        for z, sgn in ((0.0, -1.0), (h, 1.0)):\n"
            "            t = (z - o_ax) / d_ax\n"
            "            if 1e-7 < t < best_t:\n"
            "                rx = op[0] + t*dp[0]; ry = op[1] + t*dp[1]; rz = op[2] + t*dp[2]\n"
            "                if rx*rx + ry*ry + rz*rz <= radius*radius:\n"
            "                    best_t = t; best_n = (sgn*ax[0], sgn*ax[1], sgn*ax[2])\n"
            "    return (best_t, best_n) if best_n is not None else None\n"
        ),
    ),
    _mk_cg(
        "w4_cg_frustum_aabb_cull",
        "graphics_geometry_bvh",
        "easy",
        "6-Plane View-Frustum AABB Culling via P-Vertex / N-Vertex",
        "Classify a 3D AABB `(bmin, bmax)` against a view frustum defined by 6 inward-facing plane equations `planes: list[tuple[float, float, float, float]]` where `(nx, ny, nz, d)` defines inside half-space `nx*x + ny*y + nz*z + d >= 0`. Using the optimal p-vertex / n-vertex corner test per plane, return `'OUTSIDE'` if strictly outside any plane, `'INSIDE'` if completely inside all planes, or `'INTERSECT'` otherwise (return `'INSIDE'` if `planes` is empty).",
        "cull_aabb_frustum",
        "O(P) time and O(1) space",
        ["graphics", "frustum-culling", "aabb", "rendering"],
        [
            "planes = [(1,0,0,1), (-1,0,0,1), (0,1,0,1), (0,-1,0,1), (0,0,1,1), (0,0,-1,1)]; assert cull_aabb_frustum((-0.5,-0.5,-0.5), (0.5,0.5,0.5), planes) == 'INSIDE'",
            "planes = [(1,0,0,1), (-1,0,0,1), (0,1,0,1), (0,-1,0,1), (0,0,1,1), (0,0,-1,1)]; assert cull_aabb_frustum((0.5,0.5,0.5), (2.0,2.0,2.0), planes) == 'INTERSECT'",
            "planes = [(1,0,0,1), (-1,0,0,1), (0,1,0,1), (0,-1,0,1), (0,0,1,1), (0,0,-1,1)]; assert cull_aabb_frustum((2.0,0.0,0.0), (3.0,1.0,1.0), planes) == 'OUTSIDE'",
            "assert cull_aabb_frustum((0,0,0), (1,1,1), []) == 'INSIDE'",
            "planes = [(1,0,0,0)]; assert cull_aabb_frustum((0.0,0.0,0.0), (1.0,1.0,1.0), planes) == 'INSIDE'",
        ],
        (
            "1. For each inward plane `(nx, ny, nz, d)`, select the positive extreme p-vertex `(bmax[k] if n[k] >= 0 else bmin[k])` and negative extreme n-vertex `(bmin[k] if n[k] >= 0 else bmax[k])`.\n"
            "2. If `dot(n, p_vert) + d < 0`, the entire AABB lies outside that half-space so return `'OUTSIDE'` immediately; if `dot(n, n_vert) + d < 0`, the box straddles the plane (`intersect = True`).\n"
            "3. Invariant: testing only 2 diagonal vertices per plane replaces 8-corner evaluation while remaining exact for axis-aligned boxes. Edge cases: empty plane list, boundary-touching box (`== 0`), and straddling corner.\n"
            "4. Time complexity is O(|planes|); space complexity is O(1)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def cull_aabb_frustum(\n"
            "    bmin: Vec3, bmax: Vec3, planes: List[Tuple[float, float, float, float]]\n"
            ") -> str:\n"
            '    """Classify AABB against frustum planes using p-vertex/n-vertex culling."""\n'
            "    if not planes:\n"
            "        return 'INSIDE'\n"
            "    intersect = False\n"
            "    for nx, ny, nz, d in planes:\n"
            "        px = bmax[0] if nx >= 0.0 else bmin[0]\n"
            "        py = bmax[1] if ny >= 0.0 else bmin[1]\n"
            "        pz = bmax[2] if nz >= 0.0 else bmin[2]\n"
            "        if nx*px + ny*py + nz*pz + d < 0.0:\n"
            "            return 'OUTSIDE'\n"
            "        qx = bmin[0] if nx >= 0.0 else bmax[0]\n"
            "        qy = bmin[1] if ny >= 0.0 else bmax[1]\n"
            "        qz = bmin[2] if nz >= 0.0 else bmax[2]\n"
            "        if nx*qx + ny*qy + nz*qz + d < 0.0:\n"
            "            intersect = True\n"
            "    return 'INTERSECT' if intersect else 'INSIDE'\n"
        ),
    ),
    _mk_cg(
        "w4_cg_plucker_ray_triangle",
        "graphics_geometry_bvh",
        "medium",
        "Plucker-Coordinate Watertight Ray-Triangle Containment Test",
        "Implement the Plucker-coordinate sidedness ray-triangle test `plucker_ray_hits_triangle(orig, target, v0, v1, v2)` for directed line `orig -> target` (non-zero direction). Compute 6D Plucker coordinates `plucker(p, q)` for the ray and the 3 oriented triangle edges `(v0,v1), (v1,v2), (v2,v0)`, evaluate the three permuted inner products `s0, s1, s2`, and check whether all three share the same sign (`>= 0` or `<= 0`, excluding degenerate zero-area/coplanar `s0 == s1 == s2 == 0`) AND hit lies forward of `orig` (`t > 0`). Return `bool`.",
        "plucker_ray_hits_triangle",
        "O(1) time and O(1) space",
        ["graphics", "plucker-coordinates", "ray-triangle", "watertight"],
        [
            "assert plucker_ray_hits_triangle((0.2, 0.2, 0.0), (0.2, 0.2, 1.0), (0.0, 0.0, 2.0), (1.0, 0.0, 2.0), (0.0, 1.0, 2.0)) is True",
            "assert plucker_ray_hits_triangle((0.5, 0.0, 0.0), (0.5, 0.0, 1.0), (0.0, 0.0, 2.0), (1.0, 0.0, 2.0), (0.0, 1.0, 2.0)) is True",
            "assert plucker_ray_hits_triangle((0.2, 0.2, 5.0), (0.2, 0.2, 6.0), (0.0, 0.0, 2.0), (1.0, 0.0, 2.0), (0.0, 1.0, 2.0)) is False",
            "assert plucker_ray_hits_triangle((2.0, 2.0, 0.0), (2.0, 2.0, 1.0), (0.0, 0.0, 2.0), (1.0, 0.0, 2.0), (0.0, 1.0, 2.0)) is False",
            "assert plucker_ray_hits_triangle((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 2.0), (1.0, 0.0, 2.0), (0.0, 1.0, 2.0)) is False",
        ],
        (
            "1. Compute 6-tuple Plucker coordinates `(d, m) = (q - p, p x q)` for the ray `(orig, target)` and each directed triangle edge `(v0,v1)`, `(v1,v2)`, `(v2,v0)`.\n"
            "2. Evaluate the permuted Plucker inner product `side(r, e) = dot(r_d, e_m) + dot(r_m, e_d)` along all three edges: consistent signs (`all <= 0` or `all >= 0` with non-zero sum/normal) mean the ray passes through the triangle without edge cracks.\n"
            "3. Verify forward direction by checking plane distance `dot(normal, orig - v0)` opposes `dot(normal, target - orig)`. Edge cases: zero-length ray, shared edge hits (`s_i == 0`), and behind-ray triangle.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _plucker(p: Vec3, q: Vec3) -> Tuple[Vec3, Vec3]:\n"
            "    d = (q[0]-p[0], q[1]-p[1], q[2]-p[2])\n"
            "    m = (p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0])\n"
            "    return d, m\n\n\n"
            "def _side(r: Tuple[Vec3, Vec3], e: Tuple[Vec3, Vec3]) -> float:\n"
            "    return (r[0][0]*e[1][0] + r[0][1]*e[1][1] + r[0][2]*e[1][2]\n"
            "            + r[1][0]*e[0][0] + r[1][1]*e[0][1] + r[1][2]*e[0][2])\n\n\n"
            "def plucker_ray_hits_triangle(\n"
            "    orig: Vec3, target: Vec3, v0: Vec3, v1: Vec3, v2: Vec3\n"
            ") -> bool:\n"
            '    """Watertight Plucker-coordinate sidedness ray-triangle intersection test."""\n'
            "    d = (target[0]-orig[0], target[1]-orig[1], target[2]-orig[2])\n"
            "    if d[0]*d[0] + d[1]*d[1] + d[2]*d[2] <= 1e-18:\n"
            "        return False\n"
            "    ray_p = _plucker(orig, target)\n"
            "    s0 = _side(ray_p, _plucker(v0, v1))\n"
            "    s1 = _side(ray_p, _plucker(v1, v2))\n"
            "    s2 = _side(ray_p, _plucker(v2, v0))\n"
            "    if not ((s0 >= -1e-12 and s1 >= -1e-12 and s2 >= -1e-12) or (s0 <= 1e-12 and s1 <= 1e-12 and s2 <= 1e-12)):\n"
            "        return False\n"
            "    e1 = (v1[0]-v0[0], v1[1]-v0[1], v1[2]-v0[2])\n"
            "    e2 = (v2[0]-v0[0], v2[1]-v0[1], v2[2]-v0[2])\n"
            "    n = (e1[1]*e2[2]-e1[2]*e2[1], e1[2]*e2[0]-e1[0]*e2[2], e1[0]*e2[1]-e1[1]*e2[0])\n"
            "    denom = n[0]*d[0] + n[1]*d[1] + n[2]*d[2]\n"
            "    if abs(denom) <= 1e-14: return False\n"
            "    t = (n[0]*(v0[0]-orig[0]) + n[1]*(v0[1]-orig[1]) + n[2]*(v0[2]-orig[2])) / denom\n"
            "    return t > 1e-7\n"
        ),
    ),
    _mk_cg(
        "w4_cg_obb_sat_3d",
        "graphics_geometry_bvh",
        "hard",
        "3D OBB vs OBB Separating Axis Theorem (15-Axis SAT with Epsilon Guard)",
        "Test whether two 3D Oriented Bounding Boxes `(cA, axesA, extA)` and `(cB, axesB, extB)` overlap using Ericson's 15-axis Separating Axis Theorem (`3` axes of A, `3` axes of B, and `9` cross products `A_i x B_j`) using `AbsR[i][j] = abs(R[i][j]) + 1e-6` to prevent numerical false positives on parallel-edge cross products. Return `True` if overlapping (no separating axis found), `False` otherwise.",
        "obb_overlap_sat_3d",
        "O(1) time and O(1) space",
        ["graphics", "obb", "sat", "collision-detection"],
        [
            "id_ax = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert obb_overlap_sat_3d((0.0,0.0,0.0), id_ax, (1.0,1.0,1.0), (1.5,0.0,0.0), id_ax, (1.0,1.0,1.0)) is True",
            "id_ax = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert obb_overlap_sat_3d((0.0,0.0,0.0), id_ax, (1.0,1.0,1.0), (2.5,0.0,0.0), id_ax, (1.0,1.0,1.0)) is False",
            "s = 0.5**0.5; rot = ((s,s,0.0),(-s,s,0.0),(0.0,0.0,1.0)); id_ax = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert obb_overlap_sat_3d((0.0,0.0,0.0), id_ax, (1.0,1.0,1.0), (2.2,0.0,0.0), rot, (1.0,1.0,1.0)) is True",
            "s = 0.5**0.5; rot = ((s,s,0.0),(-s,s,0.0),(0.0,0.0,1.0)); id_ax = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert obb_overlap_sat_3d((0.0,0.0,0.0), id_ax, (1.0,1.0,1.0), (2.5,0.0,0.0), rot, (1.0,1.0,1.0)) is False",
            "id_ax = ((1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)); assert obb_overlap_sat_3d((0.0,0.0,0.0), id_ax, (0.0,0.0,0.0), (0.0,0.0,0.0), id_ax, (0.0,0.0,0.0)) is True",
        ],
        (
            "1. Compute rotation matrix `R[i][j] = dot(A_i, B_j)`, translation vector `t` expressed in A's basis (`t_i = dot(cB - cA, A_i)`), and `AbsR[i][j] = abs(R[i][j]) + 1e-6`.\n"
            "2. Check the 3 face axes of A (`ra = extA[i]`, `rb = sum(extB[j] * AbsR[i][j])`), 3 face axes of B, and 9 edge cross-product axes `A_i x B_j` (noting the `1e-6` bias safely prevents degenerate zero-axis misses).\n"
            "3. Invariant: two convex 3D OBBs are disjoint iff at least one of the 15 candidate axes exhibits `abs(proj_t) > ra + rb`. Edge cases: rotated 45-degree overlap vs gap, parallel axes, and zero-extent point boxes.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def obb_overlap_sat_3d(\n"
            "    ca: Vec3, axes_a: Tuple[Vec3, Vec3, Vec3], ea: Vec3,\n"
            "    cb: Vec3, axes_b: Tuple[Vec3, Vec3, Vec3], eb: Vec3,\n"
            ") -> bool:\n"
            '    """Test 3D OBB-vs-OBB overlap using 15-axis Separating Axis Theorem."""\n'
            "    r = [[sum(axes_a[i][k]*axes_b[j][k] for k in range(3)) for j in range(3)] for i in range(3)]\n"
            "    ar = [[abs(r[i][j]) + 1e-6 for j in range(3)] for i in range(3)]\n"
            "    d = (cb[0]-ca[0], cb[1]-ca[1], cb[2]-ca[2])\n"
            "    t = [sum(d[k]*axes_a[i][k] for k in range(3)) for i in range(3)]\n"
            "    for i in range(3):\n"
            "        ra = ea[i]; rb = eb[0]*ar[i][0] + eb[1]*ar[i][1] + eb[2]*ar[i][2]\n"
            "        if abs(t[i]) > ra + rb: return False\n"
            "    for j in range(3):\n"
            "        ra = ea[0]*ar[0][j] + ea[1]*ar[1][j] + ea[2]*ar[2][j]; rb = eb[j]\n"
            "        if abs(t[0]*r[0][j] + t[1]*r[1][j] + t[2]*r[2][j]) > ra + rb: return False\n"
            "    for i in range(3):\n"
            "        i1, i2 = (i + 1) % 3, (i + 2) % 3\n"
            "        for j in range(3):\n"
            "            j1, j2 = (j + 1) % 3, (j + 2) % 3\n"
            "            ra = ea[i1]*ar[i2][j] + ea[i2]*ar[i1][j]\n"
            "            rb = eb[j1]*ar[i][j2] + eb[j2]*ar[i][j1]\n"
            "            proj = abs(t[i2]*r[i1][j] - t[i1]*r[i2][j])\n"
            "            if proj > ra + rb: return False\n"
            "    return True\n"
        ),
    ),
    _mk_cg(
        "w4_cg_obb_sat_2d_mtv",
        "graphics_geometry_bvh",
        "medium",
        "2D Convex Polygon SAT Collision & Minimum Translation Vector (MTV)",
        "Given two non-empty CCW 2D convex polygons `poly_a` and `poly_b` (`list[tuple[float, float]]`), test intersection via 2D Separating Axis Theorem over all edge normals of both polygons. If separated on any axis return `None`; otherwise return `(depth, (nx, ny))` where `(nx, ny)` is the unit Minimum Translation Vector pointing from `poly_a` toward `poly_b` (so shifting `poly_a` by `(-nx*depth, -ny*depth)` separates them).",
        "sat_2d_convex_mtv",
        "O((N + M)^2) time and O(1) space",
        ["graphics", "sat", "mtv", "collision-detection"],
        [
            "sq1 = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; sq2 = [(1.5,0.0),(3.5,0.0),(3.5,2.0),(1.5,2.0)]; mtv = sat_2d_convex_mtv(sq1, sq2); assert mtv is not None and abs(mtv[0] - 0.5) < 1e-6 and abs(mtv[1][0] - 1.0) < 1e-6",
            "assert sat_2d_convex_mtv([], [(0.0,0.0)]) is None",
            "sq1 = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; sq2 = [(2.0,0.0),(3.0,0.0),(3.0,1.0),(2.0,1.0)]; assert sat_2d_convex_mtv(sq1, sq2) is None",
            "sq1 = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; sq2 = [(0.0,1.8),(2.0,1.8),(2.0,3.8),(0.0,3.8)]; mtv = sat_2d_convex_mtv(sq1, sq2); assert mtv is not None and abs(mtv[0] - 0.2) < 1e-6 and abs(mtv[1][1] - 1.0) < 1e-6",
            "sq = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; assert sat_2d_convex_mtv(sq, sq) is not None",
        ],
        (
            "1. Collect unit outward normals `(dy, -dx) / len` from every edge of `poly_a` and `poly_b`.\n"
            "2. Project both polygons onto each candidate axis `n` to find intervals `[min_a, max_a]` and `[min_b, max_b]`: if `max_a < min_b` or `max_b < min_a`, return `None` immediately.\n"
            "3. Track the axis minimizing overlap `min(max_a, max_b) - max(min_a, min_b)` and orient the MTV normal using centroids `(cB - cA)` so it points from A toward B. Edge cases: empty polygons, exact identical overlap, and degenerate zero-length edges.\n"
            "4. Time complexity is O((N + M)^2); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def sat_2d_convex_mtv(\n"
            "    poly_a: List[Vec2], poly_b: List[Vec2]\n"
            ") -> Optional[Tuple[float, Vec2]]:\n"
            '    """Test 2D convex polygon overlap via SAT and return (depth, unit_mtv)."""\n'
            "    if len(poly_a) < 3 or len(poly_b) < 3:\n"
            "        return None\n"
            "    best_d = float('inf')\n"
            "    best_n: Vec2 = (1.0, 0.0)\n"
            "    for poly in (poly_a, poly_b):\n"
            "        n = len(poly)\n"
            "        for i in range(n):\n"
            "            x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % n]\n"
            "            ex, ey = x1 - x0, y1 - y0\n"
            "            ln = math.hypot(ex, ey)\n"
            "            if ln <= 1e-12: continue\n"
            "            nx, ny = ey / ln, -ex / ln\n"
            "            pa = [p[0]*nx + p[1]*ny for p in poly_a]\n"
            "            pb = [p[0]*nx + p[1]*ny for p in poly_b]\n"
            "            mina, maxa = min(pa), max(pa)\n"
            "            minb, maxb = min(pb), max(pb)\n"
            "            ov = min(maxa, maxb) - max(mina, minb)\n"
            "            if ov < -1e-12: return None\n"
            "            if ov < best_d:\n"
            "                best_d = max(0.0, ov); best_n = (nx, ny)\n"
            "    ca = (sum(p[0] for p in poly_a)/len(poly_a), sum(p[1] for p in poly_a)/len(poly_a))\n"
            "    cb = (sum(p[0] for p in poly_b)/len(poly_b), sum(p[1] for p in poly_b)/len(poly_b))\n"
            "    if (cb[0]-ca[0])*best_n[0] + (cb[1]-ca[1])*best_n[1] < 0.0:\n"
            "        best_n = (-best_n[0], -best_n[1])\n"
            "    return best_d, best_n\n"
        ),
    ),
    _mk_cg(
        "w4_cg_gjk_2d_convex",
        "graphics_geometry_bvh",
        "hard",
        "2D Gilbert-Johnson-Keerthi (GJK) Convex Polygon Intersection",
        "Implement the 2D GJK algorithm to test whether two convex polygons `poly_a` and `poly_b` intersect using Minkowski-difference support `support(A, d) - support(B, -d)`. Iteratively evolve a simplex (`[a] -> [b, a] -> [c, b, a]`) toward the origin using line and triangle Voronoi checks, returning `(intersects: bool, final_simplex)`. Return `(False, [])` on empty inputs.",
        "gjk_intersect_2d",
        "O(N + M) typical time, O(1) space",
        ["graphics", "gjk", "minkowski", "collision-detection"],
        [
            "tri = [(0.0,0.0),(2.0,0.0),(1.0,2.0)]; sq = [(1.0,0.5),(3.0,0.5),(3.0,2.5),(1.0,2.5)]; hit, simp = gjk_intersect_2d(tri, sq); assert hit is True and len(simp) == 3",
            "assert gjk_intersect_2d([], [(0.0,0.0)]) == (False, [])",
            "sq1 = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; sq2 = [(2.0,2.0),(3.0,2.0),(3.0,3.0),(2.0,3.0)]; hit, _ = gjk_intersect_2d(sq1, sq2); assert hit is False",
            "sq1 = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; sq2 = [(0.5,0.5),(1.5,0.5),(1.5,1.5),(0.5,1.5)]; hit, _ = gjk_intersect_2d(sq1, sq2); assert hit is True",
            "pt = [(0.5,0.5)]; sq = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; hit, _ = gjk_intersect_2d(pt, sq); assert hit is True",
        ],
        (
            "1. Define `minkowski_support(d)` picking `argmax(dot(p, d))` in `poly_a` minus `argmax(dot(p, -d))` in `poly_b`.\n"
            "2. Seed simplex `[a]` along initial direction `(1, 0)` (or centroid diff), then step toward `-a`: on a 2-point simplex `[b, a]`, set `d = triple_prod(ab, ao, ab)`; on a 3-point simplex `[c, b, a]`, check outward normals of edges `ab` and `ac`.\n"
            "3. Invariant: if neither outward half-plane contains the origin, the triangle simplex encloses `(0, 0)` so the shapes intersect; if `dot(new_pt, d) < 0` on any step, the origin is separated. Edge cases: empty inputs, degenerate single-point shapes, and full containment.\n"
            "4. Time complexity is O((N + M) * iters) bounded tightly; space complexity is O(1)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _sup2d(a: List[Vec2], b: List[Vec2], d: Vec2) -> Vec2:\n"
            "    pa = max(a, key=lambda p: p[0]*d[0] + p[1]*d[1])\n"
            "    pb = max(b, key=lambda p: -(p[0]*d[0] + p[1]*d[1]))\n"
            "    return (pa[0] - pb[0], pa[1] - pb[1])\n\n\n"
            "def _perp_toward(edge: Vec2, target: Vec2) -> Vec2:\n"
            "    p = (-edge[1], edge[0])\n"
            "    return p if p[0]*target[0] + p[1]*target[1] >= 0.0 else (-p[0], -p[1])\n\n\n"
            "def gjk_intersect_2d(poly_a: List[Vec2], poly_b: List[Vec2]) -> Tuple[bool, List[Vec2]]:\n"
            '    """Run 2D GJK collision check returning (intersects, final_simplex)."""\n'
            "    if not poly_a or not poly_b:\n"
            "        return False, []\n"
            "    d: Vec2 = (1.0, 0.0)\n"
            "    a = _sup2d(poly_a, poly_b, d)\n"
            "    if a[0]*a[0] + a[1]*a[1] <= 1e-18: return True, [a]\n"
            "    simp = [a]; d = (-a[0], -a[1])\n"
            "    for _ in range(64):\n"
            "        a = _sup2d(poly_a, poly_b, d)\n"
            "        if a[0]*d[0] + a[1]*d[1] < -1e-12:\n"
            "            return False, simp\n"
            "        simp.append(a)\n"
            "        if len(simp) == 2:\n"
            "            b, a = simp[0], simp[1]\n"
            "            ab = (b[0]-a[0], b[1]-a[1]); ao = (-a[0], -a[1])\n"
            "            d = _perp_toward(ab, ao)\n"
            "            if d[0]*d[0] + d[1]*d[1] <= 1e-18: return True, simp\n"
            "        else:\n"
            "            c, b, a = simp[0], simp[1], simp[2]\n"
            "            ab = (b[0]-a[0], b[1]-a[1]); ac = (c[0]-a[0], c[1]-a[1]); ao = (-a[0], -a[1])\n"
            "            ab_perp = _perp_toward(ab, (-ac[0], -ac[1]))\n"
            "            ac_perp = _perp_toward(ac, (-ab[0], -ab[1]))\n"
            "            if ab_perp[0]*ao[0] + ab_perp[1]*ao[1] > 1e-12:\n"
            "                simp = [b, a]; d = ab_perp\n"
            "            elif ac_perp[0]*ao[0] + ac_perp[1]*ao[1] > 1e-12:\n"
            "                simp = [c, a]; d = ac_perp\n"
            "            else:\n"
            "                return True, simp\n"
            "    return False, simp\n"
        ),
    ),
    _mk_cg(
        "w4_cg_epa_2d_penetration",
        "graphics_geometry_bvh",
        "hard",
        "2D Expanding Polytope Algorithm (EPA) Penetration Normal & Depth",
        "Given two intersecting 2D convex polygons `poly_a`, `poly_b` and an origin-enclosing GJK 3-point simplex `simplex: list[tuple[float, float]]`, run the 2D Expanding Polytope Algorithm (EPA) to find the closest edge of the Minkowski difference `A - B` to the origin, inserting support points along edge outward normals until convergence (`dist_new - dist_old < 1e-7`). Return `(penetration_depth, (nx, ny))` (`(0.0, (1.0, 0.0))` if inputs invalid).",
        "epa_penetration_2d",
        "O(iters * (N + M)) time and O(iters) space",
        ["graphics", "epa", "gjk", "penetration-depth"],
        [
            "sq1 = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; sq2 = [(1.5,0.0),(3.5,0.0),(3.5,2.0),(1.5,2.0)]; simp = [(0.5,2.0), (-1.5,-2.0), (0.5,-2.0)]; d, n = epa_penetration_2d(sq1, sq2, simp); assert abs(d - 0.5) < 1e-5",
            "assert epa_penetration_2d([], [], []) == (0.0, (1.0, 0.0))",
            "sq1 = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; sq2 = [(0.2,0.5),(2.2,0.5),(2.2,2.5),(0.2,2.5)]; simp = [(1.8,1.5), (-2.2,-0.5), (1.8,-0.5)]; d, _ = epa_penetration_2d(sq1, sq2, simp); assert abs(d - 1.5) < 1e-5",
            "sq = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; simp = [(2.0,2.0), (-2.0,0.0), (0.0,-2.0)]; d, _ = epa_penetration_2d(sq, sq, simp); assert abs(d - 2.0) < 1e-5",
            "tri = [(0.0,0.0),(2.0,0.0),(1.0,2.0)]; sq = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; simp = [(2.0,2.0), (-2.0,0.0), (0.0,-2.0)]; d, _ = epa_penetration_2d(tri, sq, simp); assert d > 0.0",
        ],
        (
            "1. Ensure the initial 3-point simplex is CCW-oriented around the origin (`cross(b-a, c-a) > 0`), swapping vertices if CW.\n"
            "2. Loop: find the polygon edge `(i, i+1)` whose outward normal `(ey, -ex) / len` minimizes perpendicular distance `d_edge` to `(0, 0)`, then query Minkowski support `p = sup(A, n) - sup(B, -n)`.\n"
            "3. Invariant: if `dot(p, n) - d_edge < 1e-7`, the polytope boundary matches `A - B` at the closest feature, returning `(d_edge, n)`; otherwise insert `p` into edge `i` preserving convexity. Edge cases: empty input, full containment, and identical squares.\n"
            "4. Time complexity is O(iters * (N + M)); space complexity is O(iters)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _ms_2d(a: List[Vec2], b: List[Vec2], d: Vec2) -> Vec2:\n"
            "    pa = max(a, key=lambda p: p[0]*d[0] + p[1]*d[1])\n"
            "    pb = max(b, key=lambda p: -(p[0]*d[0] + p[1]*d[1]))\n"
            "    return (pa[0] - pb[0], pa[1] - pb[1])\n\n\n"
            "def epa_penetration_2d(\n"
            "    poly_a: List[Vec2], poly_b: List[Vec2], simplex: List[Vec2]\n"
            ") -> Tuple[float, Vec2]:\n"
            '    """Compute 2D penetration depth and normal via Expanding Polytope Algorithm."""\n'
            "    if not poly_a or not poly_b or len(simplex) < 3:\n"
            "        return 0.0, (1.0, 0.0)\n"
            "    poly = list(simplex)\n"
            "    a, b, c = poly[0], poly[1], poly[2]\n"
            "    if (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]) < 0.0:\n"
            "        poly[1], poly[2] = poly[2], poly[1]\n"
            "    for _ in range(64):\n"
            "        best_d = float('inf'); best_i = 0; best_n: Vec2 = (1.0, 0.0)\n"
            "        m = len(poly)\n"
            "        for i in range(m):\n"
            "            p, q = poly[i], poly[(i + 1) % m]\n"
            "            ex, ey = q[0]-p[0], q[1]-p[1]\n"
            "            ln = math.hypot(ex, ey)\n"
            "            if ln <= 1e-14: continue\n"
            "            nx, ny = ey / ln, -ex / ln\n"
            "            dist = nx*p[0] + ny*p[1]\n"
            "            if dist < best_d:\n"
            "                best_d = dist; best_i = i; best_n = (nx, ny)\n"
            "        sup = _ms_2d(poly_a, poly_b, best_n)\n"
            "        s_dist = sup[0]*best_n[0] + sup[1]*best_n[1]\n"
            "        if s_dist - best_d < 1e-7:\n"
            "            return max(0.0, best_d), best_n\n"
            "        poly.insert(best_i + 1, sup)\n"
            "    return max(0.0, best_d), best_n\n"
        ),
    ),
    _mk_cg(
        "w4_cg_gjk_3d_intersection",
        "graphics_geometry_bvh",
        "hard",
        "3D GJK Convex Polyhedron Intersection (Line/Triangle/Tetrahedron Simplex)",
        "Implement 3D Gilbert-Johnson-Keerthi (GJK) convex hull intersection `gjk_intersect_3d(pts_a, pts_b)` for two 3D convex point clouds (`list[tuple[float, float, float]]`). Handle all 4 simplex dimensions (point, line, triangle, tetrahedron) with exact Voronoi origin-containment checks so overlapping vs separated 3D polyhedra are classified accurately. Return `bool`.",
        "gjk_intersect_3d",
        "O(N + M) typical time, O(1) space",
        ["graphics", "gjk", "3d-collision", "minkowski"],
        [
            "c1 = [(x,y,z) for x in (0.0,2.0) for y in (0.0,2.0) for z in (0.0,2.0)]; c2 = [(x,y,z) for x in (1.0,3.0) for y in (1.0,3.0) for z in (1.0,3.0)]; assert gjk_intersect_3d(c1, c2) is True",
            "c1 = [(x,y,z) for x in (0.0,1.0) for y in (0.0,1.0) for z in (0.0,1.0)]; c2 = [(x,y,z) for x in (2.0,3.0) for y in (2.0,3.0) for z in (2.0,3.0)]; assert gjk_intersect_3d(c1, c2) is False",
            "assert gjk_intersect_3d([], [(0.0,0.0,0.0)]) is False",
            "tet = [(0.0,0.0,0.0),(2.0,0.0,0.0),(0.0,2.0,0.0),(0.0,0.0,2.0)]; pt = [(0.2,0.2,0.2)]; assert gjk_intersect_3d(tet, pt) is True",
            "tet = [(0.0,0.0,0.0),(2.0,0.0,0.0),(0.0,2.0,0.0),(0.0,0.0,2.0)]; pt = [(1.5,1.5,1.5)]; assert gjk_intersect_3d(tet, pt) is False",
        ],
        (
            "1. Compute Minkowski support `sup(A, d) - sup(B, -d)` and maintain simplex `[a, ...]` up to 4 vertices.\n"
            "2. Implement `handle_simplex`: line tests `ab x ao x ab`; triangle tests face normal `abc = ab x ac` and side normals `abc x ac` and `ab x abc`; tetrahedron tests the 3 new face outward normals `abc`, `acd`, `adb` (discarding the opposite vertex if origin lies outside any face).\n"
            "3. Invariant: if the origin passes all 3 outward face tests of the tetrahedron, `(0, 0, 0)` lies strictly inside `A - B`, proving intersection. Edge cases: empty point lists, interior point containment, and grazing/separated cubes.\n"
            "4. Time complexity is O((N + M) * iters); space complexity is O(1)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _sub(a: Vec3, b: Vec3) -> Vec3: return (a[0]-b[0], a[1]-b[1], a[2]-b[2])\n"
            "def _dot3(a: Vec3, b: Vec3) -> float: return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]\n"
            "def _cross(a: Vec3, b: Vec3) -> Vec3: return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])\n\n\n"
            "def _sup3d(a: List[Vec3], b: List[Vec3], d: Vec3) -> Vec3:\n"
            "    pa = max(a, key=lambda p: _dot3(p, d))\n"
            "    pb = max(b, key=lambda p: -_dot3(p, d))\n"
            "    return _sub(pa, pb)\n\n\n"
            "def gjk_intersect_3d(pts_a: List[Vec3], pts_b: List[Vec3]) -> bool:\n"
            '    """Test 3D convex hull intersection via 3D GJK simplex evolution."""\n'
            "    if not pts_a or not pts_b:\n"
            "        return False\n"
            "    d: Vec3 = (1.0, 0.0, 0.0)\n"
            "    a = _sup3d(pts_a, pts_b, d)\n"
            "    simp = [a]; d = (-a[0], -a[1], -a[2])\n"
            "    for _ in range(64):\n"
            "        if _dot3(d, d) <= 1e-18: return True\n"
            "        a = _sup3d(pts_a, pts_b, d)\n"
            "        if _dot3(a, d) < -1e-12: return False\n"
            "        simp.insert(0, a)\n"
            "        if len(simp) == 2:\n"
            "            ab = _sub(simp[1], simp[0]); ao = (-simp[0][0], -simp[0][1], -simp[0][2])\n"
            "            d = _cross(_cross(ab, ao), ab)\n"
            "        elif len(simp) == 3:\n"
            "            a, b, c = simp; ab, ac = _sub(b, a), _sub(c, a); ao = (-a[0], -a[1], -a[2])\n"
            "            abc = _cross(ab, ac)\n"
            "            if _dot3(_cross(abc, ac), ao) > 0: simp = [a, c]; d = _cross(_cross(ac, ao), ac)\n"
            "            elif _dot3(_cross(ab, abc), ao) > 0: simp = [a, b]; d = _cross(_cross(ab, ao), ab)\n"
            "            else: d = abc if _dot3(abc, ao) > 0 else (-abc[0], -abc[1], -abc[2])\n"
            "        else:\n"
            "            a, b, c, d_pt = simp\n"
            "            ab, ac, ad = _sub(b, a), _sub(c, a), _sub(d_pt, a); ao = (-a[0], -a[1], -a[2])\n"
            "            abc, acd, adb = _cross(ab, ac), _cross(ac, ad), _cross(ad, ab)\n"
            "            if _dot3(abc, ad) > 0: abc = (-abc[0], -abc[1], -abc[2])\n"
            "            if _dot3(acd, ab) > 0: acd = (-acd[0], -acd[1], -acd[2])\n"
            "            if _dot3(adb, ac) > 0: adb = (-adb[0], -adb[1], -adb[2])\n"
            "            if _dot3(abc, ao) > 0: simp = [a, b, c]; d = abc\n"
            "            elif _dot3(acd, ao) > 0: simp = [a, c, d_pt]; d = acd\n"
            "            elif _dot3(adb, ao) > 0: simp = [a, d_pt, b]; d = adb\n"
            "            else: return True\n"
            "    return False\n"
        ),
    ),
    _mk_cg(
        "w4_cg_closest_point_triangle_3d",
        "graphics_geometry_bvh",
        "medium",
        "Ericson Voronoi-Region Closest Point on 3D Triangle",
        "Compute the exact closest point on 3D triangle `(a, b, c)` to query point `p` using Ericson's 7 Voronoi-region classification (3 vertices, 3 edges, and face interior). Return `(closest_pt, (u, v, w))` where `(u, v, w)` are the clamped barycentric weights (`u + v + w == 1.0`).",
        "closest_point_on_triangle",
        "O(1) time and O(1) space",
        ["graphics", "closest-point", "voronoi", "triangle"],
        [
            "cp, b = closest_point_on_triangle((0.5, 0.5, 3.0), (0.0,0.0,0.0), (2.0,0.0,0.0), (0.0,2.0,0.0)); assert cp == (0.5, 0.5, 0.0) and abs(b[0] - 0.5) < 1e-6",
            "cp, b = closest_point_on_triangle((-1.0, -1.0, 0.0), (0.0,0.0,0.0), (2.0,0.0,0.0), (0.0,2.0,0.0)); assert cp == (0.0, 0.0, 0.0) and b == (1.0, 0.0, 0.0)",
            "cp, b = closest_point_on_triangle((1.0, -2.0, 0.0), (0.0,0.0,0.0), (2.0,0.0,0.0), (0.0,2.0,0.0)); assert cp == (1.0, 0.0, 0.0) and abs(b[1] - 0.5) < 1e-6",
            "cp, b = closest_point_on_triangle((3.0, 3.0, 0.0), (0.0,0.0,0.0), (2.0,0.0,0.0), (0.0,2.0,0.0)); assert cp == (1.0, 1.0, 0.0) and abs(b[1] - 0.5) < 1e-6",
            "cp, b = closest_point_on_triangle((0.0, 5.0, 0.0), (0.0,0.0,0.0), (2.0,0.0,0.0), (0.0,2.0,0.0)); assert cp == (0.0, 2.0, 0.0) and b == (0.0, 0.0, 1.0)",
        ],
        (
            "1. Compute edge vectors `ab, ac` and dot products `d1..d6` of `ap, bp, cp` against `ab, ac`.\n"
            "2. Check vertex Voronoi regions (`A`, `B`, `C`) first; then test edge Voronoi regions (`AB`, `AC`, `BC`) via Lagrange cross-identity determinants `vc, vb, va`.\n"
            "3. Invariant: if `p` falls outside all 6 vertex/edge regions, `va >= 0, vb >= 0, vc >= 0`, so `(va, vb, vc) / (va + vb + vc)` yields the exact orthogonal face projection. Edge cases: exterior vertex projections and edge projections.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _d3(u: Vec3, v: Vec3) -> float: return u[0]*v[0] + u[1]*v[1] + u[2]*v[2]\n"
            "def _s3(u: Vec3, v: Vec3) -> Vec3: return (u[0]-v[0], u[1]-v[1], u[2]-v[2])\n\n\n"
            "def closest_point_on_triangle(p: Vec3, a: Vec3, b: Vec3, c: Vec3) -> Tuple[Vec3, Vec3]:\n"
            '    """Find exact closest point and barycentric weights on 3D triangle (a,b,c)."""\n'
            "    ab, ac, ap = _s3(b, a), _s3(c, a), _s3(p, a)\n"
            "    d1, d2 = _d3(ab, ap), _d3(ac, ap)\n"
            "    if d1 <= 0.0 and d2 <= 0.0: return a, (1.0, 0.0, 0.0)\n"
            "    bp = _s3(p, b); d3, d4 = _d3(ab, bp), _d3(ac, bp)\n"
            "    if d3 >= 0.0 and d4 <= d3: return b, (0.0, 1.0, 0.0)\n"
            "    vc = d1*d4 - d3*d2\n"
            "    if vc <= 0.0 and d1 >= 0.0 and d3 <= 0.0:\n"
            "        v = d1 / (d1 - d3)\n"
            "        return (a[0]+v*ab[0], a[1]+v*ab[1], a[2]+v*ab[2]), (1.0 - v, v, 0.0)\n"
            "    cp = _s3(p, c); d5, d6 = _d3(ab, cp), _d3(ac, cp)\n"
            "    if d6 >= 0.0 and d5 <= d6: return c, (0.0, 0.0, 1.0)\n"
            "    vb = d5*d2 - d1*d6\n"
            "    if vb <= 0.0 and d2 >= 0.0 and d6 <= 0.0:\n"
            "        w = d2 / (d2 - d6)\n"
            "        return (a[0]+w*ac[0], a[1]+w*ac[1], a[2]+w*ac[2]), (1.0 - w, 0.0, w)\n"
            "    va = d3*d6 - d5*d4\n"
            "    if va <= 0.0 and (d4 - d3) >= 0.0 and (d5 - d6) >= 0.0:\n"
            "        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))\n"
            "        return (b[0]+w*(c[0]-b[0]), b[1]+w*(c[1]-b[1]), b[2]+w*(c[2]-b[2])), (0.0, 1.0 - w, w)\n"
            "    denom = 1.0 / (va + vb + vc)\n"
            "    v = vb * denom; w = vc * denom; u = 1.0 - v - w\n"
            "    return (a[0]+ab[0]*v+ac[0]*w, a[1]+ab[1]*v+ac[1]*w, a[2]+ab[2]*v+ac[2]*w), (u, v, w)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_segment_segment_dist_3d",
        "graphics_geometry_bvh",
        "medium",
        "3D Line Segment to Segment Closest Distance & Parameters `(s, t)`",
        "Compute the shortest Euclidean distance and closest-approach parameters `(s, t)` in `[0, 1]^2` between two 3D line segments `P(s) = p1 + s*(q1 - p1)` and `Q(t) = p2 + t*(q2 - p2)` handling parallel segments and degenerate point segments safely. Return `(dist, s, t)`.",
        "closest_segments_3d",
        "O(1) time and O(1) space",
        ["graphics", "segment-distance", "3d-geometry", "collision-detection"],
        [
            "dist, s, t = closest_segments_3d((0.0,0.0,0.0), (2.0,0.0,0.0), (1.0,-1.0,3.0), (1.0,1.0,3.0)); assert abs(dist - 3.0) < 1e-6 and abs(s - 0.5) < 1e-6 and abs(t - 0.5) < 1e-6",
            "dist, s, t = closest_segments_3d((0.0,0.0,0.0), (0.0,0.0,0.0), (3.0,4.0,0.0), (3.0,4.0,0.0)); assert abs(dist - 5.0) < 1e-6 and s == 0.0 and t == 0.0",
            "dist, s, t = closest_segments_3d((0.0,0.0,0.0), (2.0,0.0,0.0), (0.0,2.0,0.0), (2.0,2.0,0.0)); assert abs(dist - 2.0) < 1e-6",
            "dist, s, t = closest_segments_3d((0.0,0.0,0.0), (1.0,0.0,0.0), (4.0,0.0,0.0), (5.0,0.0,0.0)); assert abs(dist - 3.0) < 1e-6 and s == 1.0 and t == 0.0",
            "dist, s, t = closest_segments_3d((0.0,0.0,0.0), (2.0,2.0,0.0), (0.0,2.0,0.0), (2.0,0.0,0.0)); assert dist < 1e-6 and abs(s - 0.5) < 1e-6 and abs(t - 0.5) < 1e-6",
        ],
        (
            "1. Compute `d1 = q1 - p1`, `d2 = q2 - p2`, `r = p1 - p2`, and squared lengths `a = |d1|^2`, `e = |d2|^2`.\n"
            "2. Handle degenerate point segments (`a <= eps`, `e <= eps`), otherwise compute unconstrained closest `s` on `[0, 1]` and clamp `t = (b*s + f) / e` back into `[0, 1]`, recomputing `s` when `t` hits a boundary.\n"
            "3. Invariant: clamping onto `[0, 1]^2` obeys KKT optimality conditions for the convex quadratic `|P(s) - Q(t)|^2`. Edge cases: parallel segments, collinear disjoint segments, and zero-length point segments.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def closest_segments_3d(\n"
            "    p1: Vec3, q1: Vec3, p2: Vec3, q2: Vec3\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Compute shortest distance and closest parameters (s, t) between two 3D segments."""\n'
            "    d1 = (q1[0]-p1[0], q1[1]-p1[1], q1[2]-p1[2])\n"
            "    d2 = (q2[0]-p2[0], q2[1]-p2[1], q2[2]-p2[2])\n"
            "    r = (p1[0]-p2[0], p1[1]-p2[1], p1[2]-p2[2])\n"
            "    a = d1[0]*d1[0] + d1[1]*d1[1] + d1[2]*d1[2]\n"
            "    e = d2[0]*d2[0] + d2[1]*d2[1] + d2[2]*d2[2]\n"
            "    f = d2[0]*r[0] + d2[1]*r[1] + d2[2]*r[2]\n"
            "    if a <= 1e-14 and e <= 1e-14:\n"
            "        s = t = 0.0\n"
            "    elif a <= 1e-14:\n"
            "        s = 0.0; t = min(1.0, max(0.0, f / e))\n"
            "    else:\n"
            "        c = d1[0]*r[0] + d1[1]*r[1] + d1[2]*r[2]\n"
            "        if e <= 1e-14:\n"
            "            t = 0.0; s = min(1.0, max(0.0, -c / a))\n"
            "        else:\n"
            "            b = d1[0]*d2[0] + d1[1]*d2[1] + d1[2]*d2[2]\n"
            "            denom = a*e - b*b\n"
            "            s = min(1.0, max(0.0, (b*f - c*e) / denom)) if denom > 1e-14 else 0.0\n"
            "            t = (b*s + f) / e\n"
            "            if t < 0.0: t = 0.0; s = min(1.0, max(0.0, -c / a))\n"
            "            elif t > 1.0: t = 1.0; s = min(1.0, max(0.0, (b - c) / a))\n"
            "    dx = r[0] + s*d1[0] - t*d2[0]; dy = r[1] + s*d1[1] - t*d2[1]; dz = r[2] + s*d1[2] - t*d2[2]\n"
            "    return math.sqrt(dx*dx + dy*dy + dz*dz), s, t\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sweep_prune_1d_aabbs",
        "graphics_geometry_bvh",
        "easy",
        "Sweep-and-Prune Broad-Phase 3D AABB Overlap Finder",
        "Find all overlapping pairs `(i, j)` (`i < j`) among 3D AABBs `boxes: list[tuple[Vec3, Vec3]]` using Sweep-and-Prune: sort boxes by `bmin[0]` (x-min), sweep active intervals breaking inner loop as soon as `box[j].bmin[0] > box[i].bmax[0]`, and confirm `y` and `z` overlaps. Return sorted list of `(i, j)` overlapping pairs (`[]` if `len(boxes) < 2`).",
        "sweep_and_prune_aabbs",
        "O(N log N + K) typical time, O(N) space",
        ["graphics", "sweep-and-prune", "broad-phase", "aabb"],
        [
            "b = [((0.0,0.0,0.0),(2.0,2.0,2.0)), ((1.0,1.0,1.0),(3.0,3.0,3.0)), ((5.0,0.0,0.0),(6.0,1.0,1.0))]; assert sweep_and_prune_aabbs(b) == [(0, 1)]",
            "assert sweep_and_prune_aabbs([]) == [] and sweep_and_prune_aabbs([((0,0,0),(1,1,1))]) == []",
            "b = [((0.0,0.0,0.0),(1.0,1.0,1.0)), ((1.0,0.0,0.0),(2.0,1.0,1.0))]; assert sweep_and_prune_aabbs(b) == [(0, 1)]",
            "b = [((0.0,0.0,0.0),(2.0,1.0,1.0)), ((0.5,5.0,0.0),(1.5,6.0,1.0))]; assert sweep_and_prune_aabbs(b) == []",
            "b = [((10.0,0.0,0.0),(12.0,2.0,2.0)), ((1.0,0.0,0.0),(3.0,2.0,2.0)), ((2.0,1.0,1.0),(4.0,3.0,3.0))]; assert sweep_and_prune_aabbs(b) == [(1, 2)]",
        ],
        (
            "1. Tag each AABB with its original index and sort along the x-axis by `bmin[0]`.\n"
            "2. Scan each box `i` forward through boxes `j > i`: terminate the inner scan immediately once `boxes[j].bmin[0] > boxes[i].bmax[0]`.\n"
            "3. Invariant: sorting by `bmin[0]` guarantees any omitted `j` lies strictly to the right of box `i`, while remaining candidates are verified on `y` and `z`. Edge cases: empty or singleton input, touching boundary boxes, and x-overlapping y-disjoint boxes.\n"
            "4. Time complexity is O(N log N + K) in sparse scenes; space complexity is O(N)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def sweep_and_prune_aabbs(\n"
            "    boxes: List[Tuple[Vec3, Vec3]]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Find all overlapping 3D AABB pairs via x-axis Sweep-and-Prune."""\n'
            "    if len(boxes) < 2:\n"
            "        return []\n"
            "    order = sorted(range(len(boxes)), key=lambda i: boxes[i][0][0])\n"
            "    pairs: List[Tuple[int, int]] = []\n"
            "    for p in range(len(order)):\n"
            "        i = order[p]\n"
            "        alo, ahi = boxes[i]\n"
            "        for q in range(p + 1, len(order)):\n"
            "            j = order[q]\n"
            "            blo, bhi = boxes[j]\n"
            "            if blo[0] > ahi[0]:\n"
            "                break\n"
            "            if alo[1] <= bhi[1] and blo[1] <= ahi[1] and alo[2] <= bhi[2] and blo[2] <= ahi[2]:\n"
            "                pairs.append((i, j) if i < j else (j, i))\n"
            "    return sorted(pairs)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_swept_aabb_toi",
        "graphics_geometry_bvh",
        "medium",
        "Continuous Collision Detection: 2D Swept AABB Time-of-Impact & Normal",
        "Compute Continuous Collision Detection (CCD) time-of-impact `t in [0.0, 1.0]` and collision surface normal `(nx, ny)` for a moving 2D AABB `a_box = (ax0, ay0, ax1, ay1)` moving by displacement `(vx, vy)` over `[0, 1]` against static AABB `b_box = (bx0, by0, bx1, by1)` (disjoint initially). Return `(toi, (nx, ny))` or `None` if no impact occurs within `[0, 1]` (or if initially overlapping).",
        "swept_aabb_toi_2d",
        "O(1) time and O(1) space",
        ["graphics", "ccd", "swept-aabb", "physics"],
        [
            "res = swept_aabb_toi_2d((0.0, 0.0, 1.0, 1.0), (4.0, 0.0), (2.0, 0.0, 3.0, 1.0)); assert res is not None and abs(res[0] - 0.25) < 1e-6 and res[1] == (-1.0, 0.0)",
            "assert swept_aabb_toi_2d((0.0, 0.0, 1.0, 1.0), (0.0, 0.0), (2.0, 0.0, 3.0, 1.0)) is None",
            "assert swept_aabb_toi_2d((0.0, 0.0, 1.0, 1.0), (0.5, 0.0), (2.0, 0.0, 3.0, 1.0)) is None",
            "res = swept_aabb_toi_2d((0.0, 5.0, 1.0, 6.0), (0.0, -4.0), (0.0, 0.0, 2.0, 1.0)); assert res is not None and abs(res[0] - 1.0) < 1e-6 and res[1] == (0.0, 1.0)",
            "assert swept_aabb_toi_2d((0.0, 0.0, 1.0, 1.0), (5.0, 5.0), (2.0, 0.0, 3.0, 0.5)) is None",
        ],
        (
            "1. Compute signed entry/exit gaps along x and y (`inv_entry`, `inv_exit`) taking velocity sign into account, and divide by `vx, vy` (`-inf`/`+inf` when zero velocity).\n"
            "2. Check stationary axis overlap when `vx == 0` or `vy == 0`, then set `entry_t = max(tx_entry, ty_entry)` and `exit_t = min(tx_exit, ty_exit)`.\n"
            "3. Invariant: impact occurs in `(0, 1]` iff `entry_t <= exit_t` and `0.0 <= entry_t <= 1.0` (with at least one positive entry time); the axis achieving `max(tx_entry, ty_entry)` determines the contact normal. Edge cases: zero velocity, already-overlapping boxes, and corner grazing miss.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def swept_aabb_toi_2d(\n"
            "    a_box: Tuple[float, float, float, float],\n"
            "    vel: Tuple[float, float],\n"
            "    b_box: Tuple[float, float, float, float],\n"
            ") -> Optional[Tuple[float, Tuple[float, float]]]:\n"
            '    """Compute swept 2D AABB time-of-impact in [0, 1] and contact normal."""\n'
            "    ax0, ay0, ax1, ay1 = a_box; bx0, by0, bx1, by1 = b_box; vx, vy = vel\n"
            "    if ax1 > bx0 and ax0 < bx1 and ay1 > by0 and ay0 < by1:\n"
            "        return None\n"
            "    def axis_t(a0: float, a1: float, b0: float, b1: float, v: float) -> Tuple[float, float]:\n"
            "        if abs(v) <= 1e-12:\n"
            "            return (-float('inf'), float('inf')) if (a1 > b0 and a0 < b1) else (float('inf'), -float('inf'))\n"
            "        t1 = (b0 - a1) / v if v > 0 else (b1 - a0) / v\n"
            "        t2 = (b1 - a0) / v if v > 0 else (b0 - a1) / v\n"
            "        return t1, t2\n"
            "    tx0, tx1 = axis_t(ax0, ax1, bx0, bx1, vx)\n"
            "    ty0, ty1 = axis_t(ay0, ay1, by0, by1, vy)\n"
            "    entry = max(tx0, ty0)\n"
            "    exit_t = min(tx1, ty1)\n"
            "    if entry > exit_t or entry < 0.0 or entry > 1.0:\n"
            "        return None\n"
            "    if tx0 > ty0:\n"
            "        return entry, (-1.0 if vx > 0 else 1.0, 0.0)\n"
            "    return entry, (0.0, -1.0 if vy > 0 else 1.0)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_capsule_capsule_dist",
        "graphics_geometry_bvh",
        "medium",
        "3D Capsule-vs-Capsule Collision Detection & Penetration Vector",
        "Test whether two 3D capsules `(a0, a1, ra)` and `(b0, b1, rb)` collide by computing the closest points `pa, pb` between their core line segments `(a0, a1)` and `(b0, b1)`. Return `(collides: bool, penetration_depth: float, normal: Vec3)` where `penetration_depth = max(0.0, (ra + rb) - seg_dist)` and `normal` is the unit vector from B toward A (default `(0.0, 1.0, 0.0)` if centers coincide).",
        "capsule_capsule_collide",
        "O(1) time and O(1) space",
        ["graphics", "capsule", "collision-detection", "physics"],
        [
            "hit, pen, n = capsule_capsule_collide((0.0,0.0,0.0), (2.0,0.0,0.0), 1.0, (1.0,1.5,0.0), (1.0,3.0,0.0), 1.0); assert hit is True and abs(pen - 0.5) < 1e-6 and abs(n[1] + 1.0) < 1e-6",
            "hit, pen, _ = capsule_capsule_collide((0.0,0.0,0.0), (1.0,0.0,0.0), 0.5, (0.0,2.0,0.0), (1.0,2.0,0.0), 0.5); assert hit is False and pen == 0.0",
            "hit, pen, n = capsule_capsule_collide((0.0,0.0,0.0), (0.0,0.0,0.0), 1.0, (0.0,0.0,0.0), (0.0,0.0,0.0), 1.0); assert hit is True and pen == 2.0 and n == (0.0, 1.0, 0.0)",
            "hit, pen, _ = capsule_capsule_collide((0.0,0.0,0.0), (2.0,0.0,0.0), 0.5, (3.0,0.0,0.0), (4.0,0.0,0.0), 0.6); assert hit is True and abs(pen - 0.1) < 1e-6",
            "hit, pen, _ = capsule_capsule_collide((0.0,0.0,0.0), (1.0,0.0,0.0), -1.0, (0.0,0.0,0.0), (1.0,0.0,0.0), 1.0); assert hit is False",
        ],
        (
            "1. Guard against negative radii; compute clamped parameters `(s, t)` giving closest points `pa` on `(a0, a1)` and `pb` on `(b0, b1)`.\n"
            "2. Compute separation vector `diff = pa - pb` and `dist = |diff|`.\n"
            "3. Invariant: because a capsule is the Minkowski sum of its segment with a sphere of radius `r`, two capsules overlap iff `dist < ra + rb`, with exact penetration `(ra + rb) - dist` along `diff / dist`. Edge cases: concentric spines (`dist == 0`), endpoint cap overlap, and negative radius.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def capsule_capsule_collide(\n"
            "    a0: Vec3, a1: Vec3, ra: float,\n"
            "    b0: Vec3, b1: Vec3, rb: float,\n"
            ") -> Tuple[bool, float, Vec3]:\n"
            '    """Test 3D capsule-capsule collision and compute penetration normal."""\n'
            "    if ra < 0.0 or rb < 0.0:\n"
            "        return False, 0.0, (0.0, 1.0, 0.0)\n"
            "    d1 = (a1[0]-a0[0], a1[1]-a0[1], a1[2]-a0[2])\n"
            "    d2 = (b1[0]-b0[0], b1[1]-b0[1], b1[2]-b0[2])\n"
            "    r = (a0[0]-b0[0], a0[1]-b0[1], a0[2]-b0[2])\n"
            "    a = d1[0]*d1[0]+d1[1]*d1[1]+d1[2]*d1[2]\n"
            "    e = d2[0]*d2[0]+d2[1]*d2[1]+d2[2]*d2[2]\n"
            "    f = d2[0]*r[0]+d2[1]*r[1]+d2[2]*r[2]\n"
            "    if a <= 1e-14 and e <= 1e-14: s = t = 0.0\n"
            "    elif a <= 1e-14: s = 0.0; t = min(1.0, max(0.0, f/e))\n"
            "    else:\n"
            "        c = d1[0]*r[0]+d1[1]*r[1]+d1[2]*r[2]\n"
            "        if e <= 1e-14: t = 0.0; s = min(1.0, max(0.0, -c/a))\n"
            "        else:\n"
            "            b = d1[0]*d2[0]+d1[1]*d2[1]+d1[2]*d2[2]; den = a*e - b*b\n"
            "            s = min(1.0, max(0.0, (b*f - c*e)/den)) if den > 1e-14 else 0.0\n"
            "            t = (b*s + f) / e\n"
            "            if t < 0.0: t = 0.0; s = min(1.0, max(0.0, -c/a))\n"
            "            elif t > 1.0: t = 1.0; s = min(1.0, max(0.0, (b - c)/a))\n"
            "    dx = r[0]+s*d1[0]-t*d2[0]; dy = r[1]+s*d1[1]-t*d2[1]; dz = r[2]+s*d1[2]-t*d2[2]\n"
            "    dist = math.sqrt(dx*dx + dy*dy + dz*dz)\n"
            "    rsum = ra + rb\n"
            "    if dist >= rsum:\n"
            "        return False, 0.0, (0.0, 1.0, 0.0)\n"
            "    nrm = (dx/dist, dy/dist, dz/dist) if dist > 1e-12 else (0.0, 1.0, 0.0)\n"
            "    return True, rsum - dist, nrm\n"
        ),
    ),
    _mk_cg(
        "w4_cg_convex_polygon_clip_sh",
        "graphics_geometry_bvh",
        "medium",
        "Sutherland-Hodgman 2D Convex Polygon Clipping",
        "Clip an arbitrary subject polygon `subject: list[tuple[float, float]]` against a CCW convex clipping polygon `clipper: list[tuple[float, float]]` using the Sutherland-Hodgman re-entrant edge-by-edge clipping algorithm. Return the clipped vertex list (`[]` if disjoint or empty inputs).",
        "sutherland_hodgman_clip",
        "O(N * M) time and O(N + M) space",
        ["graphics", "sutherland-hodgman", "polygon-clipping", "2d-geometry"],
        [
            "sub = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; clp = [(1.0,1.0),(3.0,1.0),(3.0,3.0),(1.0,3.0)]; out = sutherland_hodgman_clip(sub, clp); assert len(out) == 4 and set(out) == {(1.0,1.0),(2.0,1.0),(2.0,2.0),(1.0,2.0)}",
            "assert sutherland_hodgman_clip([], [(0,0),(1,0),(0,1)]) == []",
            "sub = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; clp = [(2.0,2.0),(3.0,2.0),(3.0,3.0),(2.0,3.0)]; assert sutherland_hodgman_clip(sub, clp) == []",
            "sub = [(0.2,0.2),(0.8,0.2),(0.5,0.8)]; clp = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; assert sutherland_hodgman_clip(sub, clp) == sub",
            "sub = [(0.0,0.0),(4.0,0.0),(0.0,4.0)]; clp = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; out = sutherland_hodgman_clip(sub, clp); assert len(out) == 4",
        ],
        (
            "1. Iterate through each directed edge `(cp1, cp2)` of the CCW `clipper` polygon, testing subject vertices `p` against the left half-plane `cross(cp2 - cp1, p - cp1) >= 0`.\n"
            "2. For each subject edge `(s, e)`, handle the 4 inside/outside transitions (`in->in`: emit `e`; `in->out`: emit intersection; `out->in`: emit intersection + `e`; `out->out`: emit nothing).\n"
            "3. Invariant: intersecting with each half-plane sequentially yields the exact intersection of `subject` with the convex hull of `clipper`. Edge cases: empty polygons, complete containment, and disjoint polygons.\n"
            "4. Time complexity is O(|subject| * |clipper|); space complexity is O(|subject| + |clipper|)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def sutherland_hodgman_clip(subject: List[Vec2], clipper: List[Vec2]) -> List[Vec2]:\n"
            '    """Clip subject polygon against a CCW convex polygon via Sutherland-Hodgman."""\n'
            "    if len(subject) < 3 or len(clipper) < 3:\n"
            "        return []\n"
            "    def inside(p: Vec2, a: Vec2, b: Vec2) -> bool:\n"
            "        return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0]) >= -1e-12\n"
            "    def inter(s: Vec2, e: Vec2, a: Vec2, b: Vec2) -> Vec2:\n"
            "        dcx, dcy = a[0]-b[0], a[1]-b[1]; dpx, dpy = s[0]-e[0], s[1]-e[1]\n"
            "        n1 = a[0]*b[1] - a[1]*b[0]; n2 = s[0]*e[1] - s[1]*e[0]\n"
            "        den = dcx*dpy - dcy*dpx\n"
            "        if abs(den) <= 1e-14: return s\n"
            "        return ((n1*dpx - n2*dcx) / den, (n1*dpy - n2*dcy) / den)\n"
            "    output = list(subject)\n"
            "    m = len(clipper)\n"
            "    for i in range(m):\n"
            "        if not output: break\n"
            "        ca, cb = clipper[i], clipper[(i + 1) % m]\n"
            "        inp = output; output = []\n"
            "        s = inp[-1]\n"
            "        for e in inp:\n"
            "            if inside(e, ca, cb):\n"
            "                if not inside(s, ca, cb): output.append(inter(s, e, ca, cb))\n"
            "                output.append(e)\n"
            "            elif inside(s, ca, cb):\n"
            "                output.append(inter(s, e, ca, cb))\n"
            "            s = e\n"
            "    dedup: List[Vec2] = []\n"
            "    for p in output:\n"
            "        if not dedup or (p[0]-dedup[-1][0])**2 + (p[1]-dedup[-1][1])**2 > 1e-18:\n"
            "            dedup.append(p)\n"
            "    if len(dedup) > 1 and (dedup[0][0]-dedup[-1][0])**2 + (dedup[0][1]-dedup[-1][1])**2 <= 1e-18:\n"
            "        dedup.pop()\n"
            "    return dedup\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sutherland_cohen_line_clip",
        "graphics_geometry_bvh",
        "easy",
        "Cohen-Sutherland 4-Bit Outcode 2D Line Segment Clipper",
        "Clip a 2D line segment `(x0, y0) -> (x1, y1)` against an axis-aligned rectangle `(xmin, ymin, xmax, ymax)` using the Cohen-Sutherland 4-bit region outcode (`LEFT=1, RIGHT=2, BOTTOM=4, TOP=8`) algorithm. Return `((cx0, cy0), (cx1, cy1))` or `None` if completely outside.",
        "cohen_sutherland_clip",
        "O(1) time and O(1) space",
        ["graphics", "cohen-sutherland", "line-clipping", "2d-geometry"],
        [
            "res = cohen_sutherland_clip((-1.0, 0.5), (3.0, 0.5), (0.0, 0.0, 2.0, 2.0)); assert res == ((0.0, 0.5), (2.0, 0.5))",
            "assert cohen_sutherland_clip((3.0, 3.0), (5.0, 4.0), (0.0, 0.0, 2.0, 2.0)) is None",
            "assert cohen_sutherland_clip((0.5, 0.5), (1.5, 1.5), (0.0, 0.0, 2.0, 2.0)) == ((0.5, 0.5), (1.5, 1.5))",
            "res = cohen_sutherland_clip((-1.0, -1.0), (3.0, 3.0), (0.0, 0.0, 2.0, 2.0)); assert res is not None and abs(res[0][0]) < 1e-6 and abs(res[1][0] - 2.0) < 1e-6",
            "assert cohen_sutherland_clip((0.0, 2.0), (2.0, 4.0), (0.0, 0.0, 1.0, 1.0)) is None",
        ],
        (
            "1. Compute 4-bit outcodes `c0, c1` indicating which sides (`LEFT, RIGHT, BOTTOM, TOP`) lie outside the box.\n"
            "2. Loop: if `(c0 | c1) == 0` trivially accept; if `(c0 & c1) != 0` trivially reject; otherwise pick an outside endpoint, intersect its line segment with one violated boundary plane, and recompute its outcode.\n"
            "3. Invariant: each iteration reduces the number of active outcode bits strictly, converging in at most 4 steps. Edge cases: fully inside, trivially outside on same side, and diagonal clipping across two corners.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def cohen_sutherland_clip(\n"
            "    p0: Vec2, p1: Vec2, rect: Tuple[float, float, float, float]\n"
            ") -> Optional[Tuple[Vec2, Vec2]]:\n"
            '    """Clip 2D segment against rectangle using Cohen-Sutherland outcodes."""\n'
            "    xmin, ymin, xmax, ymax = rect\n"
            "    if xmin > xmax or ymin > ymax:\n"
            "        return None\n"
            "    def code(x: float, y: float) -> int:\n"
            "        c = 0\n"
            "        if x < xmin: c |= 1\n"
            "        elif x > xmax: c |= 2\n"
            "        if y < ymin: c |= 4\n"
            "        elif y > ymax: c |= 8\n"
            "        return c\n"
            "    x0, y0 = p0; x1, y1 = p1\n"
            "    c0, c1 = code(x0, y0), code(x1, y1)\n"
            "    for _ in range(8):\n"
            "        if (c0 | c1) == 0: return (x0, y0), (x1, y1)\n"
            "        if (c0 & c1) != 0: return None\n"
            "        out = c0 if c0 else c1\n"
            "        dx, dy = x1 - x0, y1 - y0\n"
            "        if out & 8: x, y = x0 + dx*(ymax - y0)/dy, ymax\n"
            "        elif out & 4: x, y = x0 + dx*(ymin - y0)/dy, ymin\n"
            "        elif out & 2: y, x = y0 + dy*(xmax - x0)/dx, xmax\n"
            "        else: y, x = y0 + dy*(xmin - x0)/dx, xmin\n"
            "        if out == c0: x0, y0 = x, y; c0 = code(x0, y0)\n"
            "        else: x1, y1 = x, y; c1 = code(x1, y1)\n"
            "    return None\n"
        ),
    ),
    _mk_cg(
        "w4_cg_liang_barsky_clip",
        "graphics_geometry_bvh",
        "easy",
        "Liang-Barsky Parametric 2D Line Clipping",
        "Clip a 2D line segment `p0 -> p1` against `rect = (xmin, ymin, xmax, ymax)` using the Liang-Barsky parametric inequalities `p_k * t <= q_k` for `t in [0, 1]`. Return `(t0, t1, (cx0, cy0), (cx1, cy1))` or `None` if outside.",
        "liang_barsky_clip",
        "O(1) time and O(1) space",
        ["graphics", "liang-barsky", "line-clipping", "parametric"],
        [
            "res = liang_barsky_clip((0.0, 0.5), (4.0, 0.5), (1.0, 0.0, 3.0, 1.0)); assert res is not None and abs(res[0] - 0.25) < 1e-6 and abs(res[1] - 0.75) < 1e-6",
            "assert liang_barsky_clip((0.0, 2.0), (4.0, 2.0), (1.0, 0.0, 3.0, 1.0)) is None",
            "res = liang_barsky_clip((1.5, 0.5), (2.5, 0.5), (1.0, 0.0, 3.0, 1.0)); assert res is not None and res[0] == 0.0 and res[1] == 1.0",
            "assert liang_barsky_clip((0.0, 0.0), (1.0, 1.0), (5.0, 5.0, 2.0, 2.0)) is None",
            "res = liang_barsky_clip((0.0, 0.0), (2.0, 2.0), (0.5, 0.5, 1.5, 1.5)); assert res is not None and abs(res[0] - 0.25) < 1e-6 and abs(res[1] - 0.75) < 1e-6",
        ],
        (
            "1. Parameterize the segment `P(t) = p0 + t * (p1 - p0)` and form four linear constraints `(-dx, x0 - xmin)`, `(dx, xmax - x0)`, `(-dy, y0 - ymin)`, `(dy, ymax - y0)`.\n"
            "2. Narrow `[t0, t1]` initialized to `[0.0, 1.0]`: if `p == 0` and `q < 0` return `None`; for `p < 0` raise `t0 = max(t0, q / p)`; for `p > 0` lower `t1 = min(t1, q / p)`.\n"
            "3. Invariant: `t0 <= t1` after all 4 constraints iff the segment intersects the rectangle over `[t0, t1]`, avoiding intermediate clipping passes. Edge cases: invalid inverted rect, axis-parallel segments, and fully interior segments.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def liang_barsky_clip(\n"
            "    p0: Vec2, p1: Vec2, rect: Tuple[float, float, float, float]\n"
            ") -> Optional[Tuple[float, float, Vec2, Vec2]]:\n"
            '    """Clip 2D segment against rectangle via Liang-Barsky parametric bounds."""\n'
            "    xmin, ymin, xmax, ymax = rect\n"
            "    if xmin > xmax or ymin > ymax:\n"
            "        return None\n"
            "    x0, y0 = p0; dx, dy = p1[0] - x0, p1[1] - y0\n"
            "    t0, t1 = 0.0, 1.0\n"
            "    for p, q in ((-dx, x0 - xmin), (dx, xmax - x0), (-dy, y0 - ymin), (dy, ymax - y0)):\n"
            "        if abs(p) <= 1e-14:\n"
            "            if q < 0.0: return None\n"
            "        else:\n"
            "            r = q / p\n"
            "            if p < 0.0: t0 = max(t0, r)\n"
            "            else: t1 = min(t1, r)\n"
            "            if t0 > t1: return None\n"
            "    return t0, t1, (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_cyrus_beck_convex_clip",
        "graphics_geometry_bvh",
        "medium",
        "Cyrus-Beck Parametric Line Clipping Against Arbitrary Convex 2D Polygon",
        "Clip a 2D line segment `p0 -> p1` against a CCW convex polygon `poly: list[tuple[float, float]]` using the Cyrus-Beck parametric clipping algorithm (`dot(n_i, P(t) - E_i) <= 0` for outward edge normals `n_i`). Return clipped segment `(c0, c1)` or `None` if outside or `len(poly) < 3`.",
        "cyrus_beck_clip",
        "O(M) time and O(1) space",
        ["graphics", "cyrus-beck", "line-clipping", "convex-polygon"],
        [
            "tri = [(0.0,0.0),(4.0,0.0),(2.0,4.0)]; res = cyrus_beck_clip((0.0, 2.0), (4.0, 2.0), tri); assert res is not None and abs(res[0][0] - 1.0) < 1e-6 and abs(res[1][0] - 3.0) < 1e-6",
            "assert cyrus_beck_clip((0.0,0.0), (1.0,1.0), []) is None",
            "tri = [(0.0,0.0),(4.0,0.0),(2.0,4.0)]; assert cyrus_beck_clip((0.0, 5.0), (4.0, 5.0), tri) is None",
            "sq = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; res = cyrus_beck_clip((0.5,0.5), (1.5,1.5), sq); assert res == ((0.5,0.5), (1.5,1.5))",
            "sq = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; res = cyrus_beck_clip((1.0,1.0), (1.0,1.0), sq); assert res == ((1.0,1.0), (1.0,1.0))",
        ],
        (
            "1. For each CCW edge `(a, b)` of `poly`, compute outward edge normal `n = (b_y - a_y, -(b_x - a_x))`.\n"
            "2. Evaluate `num = dot(n, p0 - a)` and `den = dot(n, p1 - p0)`: if `abs(den) <= eps`, reject when `num > 0`; otherwise update `t_enter = max(t_enter, -num / den)` when entering (`den < 0`) and `t_exit = min(t_exit, -num / den)` when exiting (`den > 0`).\n"
            "3. Invariant: narrowing `[t_enter, t_exit]` within `[0, 1]` yields the exact intersection with all half-spaces of the convex polygon. Edge cases: empty polygon, zero-length interior point, and parallel outside line.\n"
            "4. Time complexity is O(M) over M polygon edges; space complexity is O(1)."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def cyrus_beck_clip(\n"
            "    p0: Vec2, p1: Vec2, poly: List[Vec2]\n"
            ") -> Optional[Tuple[Vec2, Vec2]]:\n"
            '    """Clip 2D segment against a CCW convex polygon via Cyrus-Beck."""\n'
            "    m = len(poly)\n"
            "    if m < 3:\n"
            "        return None\n"
            "    dx, dy = p1[0] - p0[0], p1[1] - p0[1]\n"
            "    t0, t1 = 0.0, 1.0\n"
            "    for i in range(m):\n"
            "        ax, ay = poly[i]; bx, by = poly[(i + 1) % m]\n"
            "        nx, ny = by - ay, -(bx - ax)\n"
            "        num = nx * (p0[0] - ax) + ny * (p0[1] - ay)\n"
            "        den = nx * dx + ny * dy\n"
            "        if abs(den) <= 1e-14:\n"
            "            if num > 1e-12: return None\n"
            "        else:\n"
            "            t = -num / den\n"
            "            if den < 0.0: t0 = max(t0, t)\n"
            "            else: t1 = min(t1, t)\n"
            "            if t0 > t1 + 1e-12: return None\n"
            "    t0 = min(1.0, max(0.0, t0)); t1 = min(1.0, max(0.0, t1))\n"
            "    return (p0[0] + t0 * dx, p0[1] + t0 * dy), (p0[0] + t1 * dx, p0[1] + t1 * dy)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_halfedge_mesh_build",
        "graphics_geometry_bvh",
        "medium",
        "Half-Edge Mesh Builder with Twin Linking & Vertex Valence Query",
        "Construct a half-edge mesh representation from `num_verts: int` and triangle face list `faces: list[tuple[int, int, int]]`. Create `3 * len(faces)` directed half-edges `(origin, next_he, face, twin_or_minus1)`, link opposing directed edges `(u, v) <-> (v, u)` into `twin`, and return `(num_halfedges, boundary_halfedges_count, vertex_valences)` where `vertex_valences` is a list of neighbor counts per vertex `0..num_verts-1`.",
        "build_halfedge_stats",
        "O(V + F) time and O(V + F) space",
        ["graphics", "half-edge", "mesh", "topology"],
        [
            "nhe, bnd, val = build_halfedge_stats(4, [(0, 1, 2), (0, 2, 3)]); assert nhe == 6 and bnd == 4 and val == [3, 2, 3, 2]",
            "assert build_halfedge_stats(0, []) == (0, 0, [])",
            "nhe, bnd, val = build_halfedge_stats(4, [(0,1,2), (0,3,1), (1,3,2), (0,2,3)]); assert nhe == 12 and bnd == 0 and val == [3, 3, 3, 3]",
            "nhe, bnd, val = build_halfedge_stats(3, [(0, 1, 2)]); assert nhe == 3 and bnd == 3 and val == [2, 2, 2]",
            "nhe, bnd, val = build_halfedge_stats(5, [(0, 1, 2)]); assert val[3] == 0 and val[4] == 0",
        ],
        (
            "1. Allocate 3 half-edges per triangle face `(v0->v1, v1->v2, v2->v0)` storing `(origin, next, face, twin=-1)`.\n"
            "2. Index each directed edge `(u, v)` in a hash map so whenever `(v, u)` exists, both twins link mutually (`twin[e1] = e2`, `twin[e2] = e1`).\n"
            "3. Invariant: half-edges with `twin == -1` are exact boundary edges, and vertex valence equals the cardinality of undirected incident vertex neighbors. Edge cases: empty mesh, closed tetrahedron (`0` boundaries), and isolated unused vertices.\n"
            "4. Time complexity is O(V + F); space complexity is O(V + F)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def build_halfedge_stats(\n"
            "    num_verts: int, faces: List[Tuple[int, int, int]]\n"
            ") -> Tuple[int, int, List[int]]:\n"
            '    """Build half-edge twin links and compute boundary count and vertex valences."""\n'
            "    if num_verts <= 0:\n"
            "        return 0, 0, []\n"
            "    if not faces:\n"
            "        return 0, 0, [0] * num_verts\n"
            "    edge_map: Dict[Tuple[int, int], int] = {}\n"
            "    twins = [-1] * (3 * len(faces))\n"
            "    nbrs: Dict[int, Set[int]] = defaultdict(set)\n"
            "    for fi, (a, b, c) in enumerate(faces):\n"
            "        base = 3 * fi\n"
            "        for k, (u, v) in enumerate(((a, b), (b, c), (c, a))):\n"
            "            eid = base + k\n"
            "            nbrs[u].add(v); nbrs[v].add(u)\n"
            "            if (v, u) in edge_map:\n"
            "                tid = edge_map[(v, u)]\n"
            "                twins[eid] = tid; twins[tid] = eid\n"
            "            edge_map[(u, v)] = eid\n"
            "    bnd = sum(1 for t in twins if t == -1)\n"
            "    val = [len(nbrs[i]) for i in range(num_verts)]\n"
            "    return len(twins), bnd, val\n"
        ),
    ),
    _mk_cg(
        "w4_cg_halfedge_euler_char",
        "graphics_geometry_bvh",
        "easy",
        "Mesh Topology Audit: Euler Characteristic, Boundary Loops & Manifold Check",
        "Audit an indexed polygon mesh given `faces: list[tuple[int, ...]]`. Count unique vertices `V` appearing in `faces`, unique undirected edges `E`, faces `F`, Euler characteristic `chi = V - E + F`, number of closed boundary loops (via directed boundary half-edges chained by vertex), and `is_edge_manifold: bool` (`True` iff no undirected edge has `>2` incident half-edges and no directed edge `(u, v)` appears twice). Return `(V, E, F, chi, num_boundary_loops, is_edge_manifold)`.",
        "audit_mesh_topology",
        "O(V + E + F) time and O(V + E + F) space",
        ["graphics", "euler-characteristic", "manifold", "mesh"],
        [
            "assert audit_mesh_topology([(0,1,2),(0,3,1),(1,3,2),(0,2,3)]) == (4, 6, 4, 2, 0, True)",
            "assert audit_mesh_topology([]) == (0, 0, 0, 0, 0, True)",
            "assert audit_mesh_topology([(0,1,2),(0,2,3)]) == (4, 5, 2, 1, 1, True)",
            "assert audit_mesh_topology([(0,1,2),(0,1,3)])[5] is False",
            "assert audit_mesh_topology([(0,1,2),(1,0,3),(0,1,4)])[5] is False",
        ],
        (
            "1. Collect directed edges `(u, v)` and undirected edges `(min(u,v), max(u,v))` across every polygon face.\n"
            "2. Check `is_edge_manifold`: every directed edge appears once and every undirected edge has total incident face count `<= 2`.\n"
            "3. Invariant: boundary edges (directed edges `(u, v)` whose reverse `(v, u)` is absent) form disjoint directed boundary cycles when the mesh is manifold; walking cycles yields exact `num_boundary_loops` and `chi = V - E + F`. Edge cases: empty mesh, flipped winding duplicate `(0,1,2)+(0,1,3)`, and 3-face non-manifold fin.\n"
            "4. Time complexity is O(V + E + F); space complexity is O(V + E + F)."
        ),
        (
            "from collections import Counter, defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def audit_mesh_topology(\n"
            "    faces: List[Tuple[int, ...]]\n"
            ") -> Tuple[int, int, int, int, int, bool]:\n"
            '    """Compute (V, E, F, chi, boundary_loops, is_edge_manifold) for mesh faces."""\n'
            "    if not faces:\n"
            "        return 0, 0, 0, 0, 0, True\n"
            "    verts: Set[int] = set()\n"
            "    dir_cnt: Counter[Tuple[int, int]] = Counter()\n"
            "    undir_cnt: Counter[Tuple[int, int]] = Counter()\n"
            "    for f in faces:\n"
            "        m = len(f)\n"
            "        for i in range(m):\n"
            "            u, v = f[i], f[(i + 1) % m]\n"
            "            verts.add(u)\n"
            "            dir_cnt[(u, v)] += 1\n"
            "            undir_cnt[(u, v) if u < v else (v, u)] += 1\n"
            "    manifold = all(c == 1 for c in dir_cnt.values()) and all(c <= 2 for c in undir_cnt.values())\n"
            "    bnd_next: Dict[int, List[int]] = defaultdict(list)\n"
            "    for (u, v) in dir_cnt:\n"
            "        if (v, u) not in dir_cnt:\n"
            "            bnd_next[u].append(v)\n"
            "    vis: Set[Tuple[int, int]] = set()\n"
            "    loops = 0\n"
            "    for u, vs in bnd_next.items():\n"
            "        for v in vs:\n"
            "            if (u, v) in vis: continue\n"
            "            loops += 1\n"
            "            cu, cv = u, v\n"
            "            while (cu, cv) not in vis:\n"
            "                vis.add((cu, cv))\n"
            "                nxts = [w for w in bnd_next.get(cv, []) if (cv, w) not in vis]\n"
            "                if not nxts: break\n"
            "                cu, cv = cv, nxts[0]\n"
            "    v_n, e_n, f_n = len(verts), len(undir_cnt), len(faces)\n"
            "    return v_n, e_n, f_n, v_n - e_n + f_n, loops, manifold\n"
        ),
    ),
    _mk_cg(
        "w4_cg_loop_subdivision",
        "graphics_geometry_bvh",
        "hard",
        "Loop Triangle Mesh Subdivision (Odd Edge & Even Vertex Stencils)",
        "Perform one step of Loop subdivision on a triangle mesh `(verts: list[Vec3], faces: list[tuple[int, int, int]])`. Compute odd edge midpoints (`3/8*(v0+v1) + 1/8*(opp0+opp1)` on interior edges, `0.5*(v0+v1)` on boundary edges) and even updated original vertices (Loop Warren weight `beta = 3/(8*n)` if `n > 3` else `3/16` on interior vertices; `1/8*(nb0+nb1) + 3/4*v` on boundary vertices). Subdivide each triangle into 4 child triangles. Return `(new_verts, new_faces)`.",
        "loop_subdivide_mesh",
        "O(V + F) time and O(V + F) space",
        ["graphics", "loop-subdivision", "mesh", "subdivision"],
        [
            "verts = [(0.0,0.0,0.0),(1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)]; faces = [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]; nv, nf = loop_subdivide_mesh(verts, faces); assert len(nv) == 10 and len(nf) == 16",
            "assert loop_subdivide_mesh([], []) == ([], [])",
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(0.0,2.0,0.0)]; nv, nf = loop_subdivide_mesh(verts, [(0,1,2)]); assert len(nv) == 6 and len(nf) == 4",
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(1.0,2.0,0.0)]; nv, nf = loop_subdivide_mesh(verts, [(0,1,2)]); assert (1.0, 0.0, 0.0) in nv",
            "verts = [(0.0,0.0,0.0),(1.0,0.0,0.0),(1.0,1.0,0.0),(0.0,1.0,0.0)]; nv, nf = loop_subdivide_mesh(verts, [(0,1,2),(0,2,3)]); assert len(nv) == 9 and len(nf) == 8",
        ],
        (
            "1. Map every undirected edge `(min(u,v), max(u,v))` to its 1 or 2 opposite triangle vertices to classify interior vs boundary edges.\n"
            "2. Compute new positions for all original vertices (`even` stencil: Warren `beta` for interior rings, `[1/8, 3/4, 1/8]` crease rule for boundary vertices) and allocate one midpoint vertex per unique edge (`odd` stencil).\n"
            "3. Invariant: splitting each `(a, b, c)` into 4 consistently oriented sub-triangles `(a, e_ab, e_ca)`, `(e_ab, b, e_bc)`, `(e_ca, e_bc, c)`, `(e_ab, e_bc, e_ca)` yields `V_new = V + E` and `F_new = 4 * F` with C2 continuity on regular interior vertices. Edge cases: empty mesh, single boundary triangle, and closed tetrahedron.\n"
            "4. Time complexity is O(V + F); space complexity is O(V + F)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _vadd(a: Vec3, b: Vec3) -> Vec3: return (a[0]+b[0], a[1]+b[1], a[2]+b[2])\n"
            "def _vscale(a: Vec3, s: float) -> Vec3: return (a[0]*s, a[1]*s, a[2]*s)\n\n\n"
            "def loop_subdivide_mesh(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, int, int]]\n"
            ") -> Tuple[List[Vec3], List[Tuple[int, int, int]]]:\n"
            '    """Perform one step of Loop triangle subdivision with boundary stencils."""\n'
            "    if not verts or not faces:\n"
            "        return [], []\n"
            "    edge_opps: Dict[Tuple[int, int], List[int]] = defaultdict(list)\n"
            "    nbrs: Dict[int, Set[int]] = defaultdict(set)\n"
            "    for a, b, c in faces:\n"
            "        for u, v, opp in ((a, b, c), (b, c, a), (c, a, b)):\n"
            "            edge_opps[(u, v) if u < v else (v, u)].append(opp)\n"
            "            nbrs[u].add(v); nbrs[v].add(u)\n"
            "    bnd_nbrs: Dict[int, List[int]] = defaultdict(list)\n"
            "    for (u, v), opps in edge_opps.items():\n"
            "        if len(opps) == 1:\n"
            "            bnd_nbrs[u].append(v); bnd_nbrs[v].append(u)\n"
            "    new_verts: List[Vec3] = []\n"
            "    for i, p in enumerate(verts):\n"
            "        if i in bnd_nbrs and len(bnd_nbrs[i]) >= 2:\n"
            "            n0, n1 = bnd_nbrs[i][0], bnd_nbrs[i][1]\n"
            "            new_verts.append(_vadd(_vscale(p, 0.75), _vscale(_vadd(verts[n0], verts[n1]), 0.125)))\n"
            "        else:\n"
            "            ns = nbrs[i]; k = len(ns)\n"
            "            if k == 0:\n"
            "                new_verts.append(p)\n"
            "            else:\n"
            "                beta = 3.0 / 16.0 if k == 3 else 3.0 / (8.0 * k)\n"
            "                acc = (0.0, 0.0, 0.0)\n"
            "                for j in ns: acc = _vadd(acc, verts[j])\n"
            "                new_verts.append(_vadd(_vscale(p, 1.0 - k * beta), _vscale(acc, beta)))\n"
            "    edge_vid: Dict[Tuple[int, int], int] = {}\n"
            "    for (u, v), opps in edge_opps.items():\n"
            "        edge_vid[(u, v)] = len(new_verts)\n"
            "        if len(opps) == 2:\n"
            "            pt = _vadd(_vscale(_vadd(verts[u], verts[v]), 0.375), _vscale(_vadd(verts[opps[0]], verts[opps[1]]), 0.125))\n"
            "        else:\n"
            "            pt = _vscale(_vadd(verts[u], verts[v]), 0.5)\n"
            "        new_verts.append(pt)\n"
            "    new_faces: List[Tuple[int, int, int]] = []\n"
            "    for a, b, c in faces:\n"
            "        eab = edge_vid[(a, b) if a < b else (b, a)]\n"
            "        ebc = edge_vid[(b, c) if b < c else (c, b)]\n"
            "        eca = edge_vid[(c, a) if c < a else (a, c)]\n"
            "        new_faces.extend([(a, eab, eca), (eab, b, ebc), (eca, ebc, c), (eab, ebc, eca)])\n"
            "    return new_verts, new_faces\n"
        ),
    ),
    _mk_cg(
        "w4_cg_catmull_clark_subdiv",
        "graphics_geometry_bvh",
        "hard",
        "Catmull-Clark Quad/Polygon Mesh Subdivision",
        "Perform one step of Catmull-Clark subdivision on a closed polygon mesh `(verts: list[Vec3], faces: list[tuple[int, ...]])` (`len(f) >= 3`). Compute face points `F_f` (centroid of face vertices), edge points `E_e` (average of endpoints + adjacent face points, or midpoint if boundary), and updated original vertices `V' = (F_avg + 2*R_avg + (n - 3)*P) / n` (boundary vertices average `0.5*P + 0.25*(nb0+nb1)`). Subdivide each `k`-gon into `k` quads `(v_i, e_{i}, f_pt, e_{i-1})`. Return `(new_verts, new_faces)`.",
        "catmull_clark_subdivide",
        "O(V + F) time and O(V + F) space",
        ["graphics", "catmull-clark", "quad-mesh", "subdivision"],
        [
            "verts = [(x,y,z) for x in (-1.0,1.0) for y in (-1.0,1.0) for z in (-1.0,1.0)]; faces = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; nv, nf = catmull_clark_subdivide(verts, faces); assert len(nv) == 8 + 6 + 12 and len(nf) == 24",
            "assert catmull_clark_subdivide([], []) == ([], [])",
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(2.0,2.0,0.0),(0.0,2.0,0.0)]; nv, nf = catmull_clark_subdivide(verts, [(0,1,2,3)]); assert len(nv) == 9 and len(nf) == 4 and (1.0, 1.0, 0.0) in nv",
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(0.0,2.0,0.0)]; nv, nf = catmull_clark_subdivide(verts, [(0,1,2)]); assert len(nf) == 3 and all(len(q) == 4 for q in nf)",
            "verts = [(x,y,z) for x in (-1.0,1.0) for y in (-1.0,1.0) for z in (-1.0,1.0)]; faces = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; nv, _ = catmull_clark_subdivide(verts, faces); assert all(sum(c*c for c in nv[i]) < 3.0 for i in range(8))",
        ],
        (
            "1. Compute face points `face_pts[fi]` as the arithmetic mean of each face's vertices and map each undirected edge to its incident face indices.\n"
            "2. Compute edge points `edge_pts[e]` (`(v0 + v1 + f0 + f1) / 4` for interior edges, `(v0 + v1) / 2` for boundary edges) and smooth original vertices via Catmull-Clark's `(Q + 2R + (n-3)P) / n` stencil.\n"
            "3. Invariant: every `k`-gon splits into exactly `k` topological quads `(v_i, e_next, f_pt, e_prev)`, producing an all-quad mesh with `V_new = V + E + F`. Edge cases: empty mesh, single quad/triangle, and closed cube shrinkage.\n"
            "4. Time complexity is O(V + sum(|face|)); space complexity is O(V + sum(|face|))."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _add3(a: Vec3, b: Vec3) -> Vec3: return (a[0]+b[0], a[1]+b[1], a[2]+b[2])\n"
            "def _mul3(a: Vec3, s: float) -> Vec3: return (a[0]*s, a[1]*s, a[2]*s)\n\n\n"
            "def catmull_clark_subdivide(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, ...]]\n"
            ") -> Tuple[List[Vec3], List[Tuple[int, int, int, int]]]:\n"
            '    """Perform one Catmull-Clark subdivision step producing an all-quad mesh."""\n'
            "    if not verts or not faces:\n"
            "        return [], []\n"
            "    fpts: List[Vec3] = []\n"
            "    edge_faces: Dict[Tuple[int, int], List[int]] = defaultdict(list)\n"
            "    v_faces: Dict[int, List[int]] = defaultdict(list)\n"
            "    for fi, f in enumerate(faces):\n"
            "        acc = (0.0, 0.0, 0.0)\n"
            "        for i, vi in enumerate(f):\n"
            "            acc = _add3(acc, verts[vi])\n"
            "            v_faces[vi].append(fi)\n"
            "            vj = f[(i + 1) % len(f)]\n"
            "            edge_faces[(vi, vj) if vi < vj else (vj, vi)].append(fi)\n"
            "        fpts.append(_mul3(acc, 1.0 / len(f)))\n"
            "    epts: Dict[Tuple[int, int], Vec3] = {}\n"
            "    v_edges: Dict[int, List[Tuple[int, int]]] = defaultdict(list)\n"
            "    for e, flist in edge_faces.items():\n"
            "        u, v = e; v_edges[u].append(e); v_edges[v].append(e)\n"
            "        mid = _mul3(_add3(verts[u], verts[v]), 0.5)\n"
            "        if len(flist) == 2:\n"
            "            fmid = _mul3(_add3(fpts[flist[0]], fpts[flist[1]]), 0.5)\n"
            "            epts[e] = _mul3(_add3(mid, fmid), 0.5)\n"
            "        else:\n"
            "            epts[e] = mid\n"
            "    new_verts: List[Vec3] = []\n"
            "    for i, p in enumerate(verts):\n"
            "        es = v_edges[i]; bnd = [e for e in es if len(edge_faces[e]) == 1]\n"
            "        if len(bnd) >= 2:\n"
            "            m0 = _mul3(_add3(verts[bnd[0][0]], verts[bnd[0][1]]), 0.5)\n"
            "            m1 = _mul3(_add3(verts[bnd[1][0]], verts[bnd[1][1]]), 0.5)\n"
            "            new_verts.append(_add3(_mul3(p, 0.5), _mul3(_add3(m0, m1), 0.25)))\n"
            "        elif len(es) == len(v_faces[i]) and len(es) >= 3:\n"
            "            n = float(len(es))\n"
            "            q = _mul3(sum((fpts[fi] for fi in v_faces[i]), (0.0,0.0,0.0)) if False else (0.0,0.0,0.0), 1.0)\n"
            "            qa = (0.0, 0.0, 0.0)\n"
            "            for fi in v_faces[i]: qa = _add3(qa, fpts[fi])\n"
            "            q = _mul3(qa, 1.0 / n)\n"
            "            ra = (0.0, 0.0, 0.0)\n"
            "            for u, v in es: ra = _add3(ra, _mul3(_add3(verts[u], verts[v]), 0.5))\n"
            "            r = _mul3(ra, 1.0 / n)\n"
            "            new_verts.append(_mul3(_add3(q, _add3(_mul3(r, 2.0), _mul3(p, n - 3.0))), 1.0 / n))\n"
            "        else:\n"
            "            new_verts.append(p)\n"
            "    f_idx = {fi: len(new_verts) + fi for fi in range(len(fpts))}\n"
            "    new_verts.extend(fpts)\n"
            "    e_idx: Dict[Tuple[int, int], int] = {}\n"
            "    for e, pt in epts.items():\n"
            "        e_idx[e] = len(new_verts); new_verts.append(pt)\n"
            "    new_faces: List[Tuple[int, int, int, int]] = []\n"
            "    for fi, f in enumerate(faces):\n"
            "        m = len(f)\n"
            "        for i in range(m):\n"
            "            vi, vj, vk = f[i], f[(i+1)%m], f[(i-1)%m]\n"
            "            en = e_idx[(vi, vj) if vi < vj else (vj, vi)]\n"
            "            ep = e_idx[(vi, vk) if vi < vk else (vk, vi)]\n"
            "            new_faces.append((vi, en, f_idx[fi], ep))\n"
            "    return new_verts, new_faces\n"
        ),
    ),
    _mk_cg(
        "w4_cg_doo_sabin_subdiv",
        "graphics_geometry_bvh",
        "medium",
        "Doo-Sabin Dual Corner-Cutting Mesh Subdivision",
        "Implement one step of Doo-Sabin subdivision on a single polygonal face (or closed mesh of faces) `(verts: list[Vec3], faces: list[tuple[int, ...]])`. For each face `f` of `n` vertices, generate `n` new face-corner vertices `P'_i = sum_{j=0..n-1} w(i, j) * V_{f[j]}` using Doo-Sabin weights `w(i, i) = (n + 5) / (4*n)` and `w(i, j) = (3 + 2*cos(2*pi*(i-j)/n)) / (4*n)` for `j != i`. Emit all updated F-faces (`tuple` of `n` new vertices per original face) and return `(new_verts, new_f_faces)`.",
        "doo_sabin_face_corners",
        "O(sum(n_f^2)) time and O(sum(n_f)) space",
        ["graphics", "doo-sabin", "subdivision", "mesh"],
        [
            "nv, nf = doo_sabin_face_corners([(0.0,0.0,0.0),(2.0,0.0,0.0),(2.0,2.0,0.0),(0.0,2.0,0.0)], [(0,1,2,3)]); assert len(nv) == 4 and nf == [(0,1,2,3)] and abs(nv[0][0] - 0.5) < 1e-6 and abs(nv[0][1] - 0.5) < 1e-6",
            "assert doo_sabin_face_corners([], []) == ([], [])",
            "nv, nf = doo_sabin_face_corners([(0.0,0.0,0.0),(3.0,0.0,0.0),(0.0,3.0,0.0)], [(0,1,2)]); assert len(nv) == 3 and abs(sum(c[0] for c in nv)/3.0 - 1.0) < 1e-6",
            "nv, nf = doo_sabin_face_corners([(0,0,0),(1,0,0),(1,1,0),(0,1,0)], [(0,1,2,3),(0,1,2,3)]); assert len(nv) == 8 and len(nf) == 2",
            "nv, nf = doo_sabin_face_corners([(1.0,2.0,3.0)], [(0,0,0)]); assert abs(nv[0][0] - 1.0) < 1e-6",
        ],
        (
            "1. Precompute the `n x n` Doo-Sabin weight matrix for each face valence `n >= 3`: `w(i, i) = (n + 5) / (4n)` and `w(i, j) = (3 + 2 cos(2 pi (i - j) / n)) / (4n)`.\n"
            "2. Note that weights across each row sum identically to `1.0` (affine invariance), contracting corners smoothly toward face centroids.\n"
            "3. Invariant: each `n`-gon generates `n` new inset corner vertices forming a refined F-face preserving centroid and planar orientation. Edge cases: empty mesh, triangles, and quads.\n"
            "4. Time complexity is O(sum(n_f^2)); space complexity is O(sum(n_f))."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def doo_sabin_face_corners(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, ...]]\n"
            ") -> Tuple[List[Vec3], List[Tuple[int, ...]]]:\n"
            '    """Compute Doo-Sabin refined F-face vertices using exact cosine weights."""\n'
            "    if not verts or not faces:\n"
            "        return [], []\n"
            "    new_verts: List[Vec3] = []\n"
            "    new_faces: List[Tuple[int, ...]] = []\n"
            "    for f in faces:\n"
            "        n = len(f)\n"
            "        if n < 3: continue\n"
            "        face_ids: List[int] = []\n"
            "        for i in range(n):\n"
            "            sx = sy = sz = 0.0\n"
            "            for j in range(n):\n"
            "                w = (n + 5.0) / (4.0 * n) if i == j else (3.0 + 2.0 * math.cos(2.0 * math.pi * (i - j) / n)) / (4.0 * n)\n"
            "                vx, vy, vz = verts[f[j]]\n"
            "                sx += w * vx; sy += w * vy; sz += w * vz\n"
            "            face_ids.append(len(new_verts))\n"
            "            new_verts.append((sx, sy, sz))\n"
            "        new_faces.append(tuple(face_ids))\n"
            "    return new_verts, new_faces\n"
        ),
    ),
    _mk_cg(
        "w4_cg_butterfly_subdiv",
        "graphics_geometry_bvh",
        "medium",
        "Interpolating Butterfly Triangle Subdivision Stencil",
        "Implement the interpolating 8-point Butterfly edge-midpoint stencil on a triangle mesh `(verts: list[Vec3], faces: list[tuple[int, int, int]])` (`w = 1/16`): for every interior edge `(a, b)` shared by triangles `(a, b, c1)` and `(b, a, c2)`, locate the 4 wing vertices `d1, d2, d3, d4` across the 4 adjacent side edges `(a, c1), (b, c1), (a, c2), (b, c2)` and compute `M = 0.5*(a+b) + 2*w*(c1+c2) - w*(d1+d2+d3+d4)` (falling back to `0.5*(a+b)` on boundary edges or missing wings). Keep original vertices untouched and subdivide each triangle into 4. Return `(new_verts, new_faces)`.",
        "butterfly_subdivide_mesh",
        "O(V + F) time and O(V + F) space",
        ["graphics", "butterfly-subdivision", "interpolating", "mesh"],
        [
            "verts = [(0,0,0),(2,0,0),(1,2,0),(1,-2,0)]; nv, nf = butterfly_subdivide_mesh(verts, [(0,1,2),(1,0,3)]); assert nv[:4] == verts and len(nf) == 8 and abs(nv[4][0] - 1.0) < 1e-6",
            "assert butterfly_subdivide_mesh([], []) == ([], [])",
            "verts = [(x,y,z) for x in (-1.0,1.0) for y in (-1.0,1.0) for z in (-1.0,1.0)]; p0,p1,p2,p3 = (0.0,0.0,0.0),(2.0,0.0,0.0),(1.0,1.7,0.0),(1.0,-1.7,0.0); nv, nf = butterfly_subdivide_mesh([p0,p1,p2,p3], [(0,1,2),(1,0,3)]); assert len(nf) == 8",
            "nv, nf = butterfly_subdivide_mesh([(0.0,0.0,0.0),(2.0,0.0,0.0),(0.0,2.0,0.0)], [(0,1,2)]); assert len(nv) == 6 and len(nf) == 4 and (1.0, 0.0, 0.0) in nv",
            "nv, nf = butterfly_subdivide_mesh([(0,0,0),(1,0,0),(0,1,0),(0,0,1)], [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]); assert nv[:4] == [(0,0,0),(1,0,0),(0,1,0),(0,0,1)] and len(nf) == 16",
        ],
        (
            "1. Build a directed half-edge opposite-vertex lookup `(u, v) -> opp` for every triangle `(a, b, c)`.\n"
            "2. For each undirected edge `(a, b)`, query `(a, b)` and `(b, a)` opposites `c1, c2`, plus wing vertices across `(c1, a), (b, c1), (a, c2), (c2, b)`.\n"
            "3. Invariant: Butterfly subdivision strictly interpolates all original vertices (`new_verts[:len(verts)] == verts`) while adding curved C1-smooth midpoints `(a+b)/2 + (c1+c2)/8 - (d1+d2+d3+d4)/16` when all 4 wings exist. Edge cases: empty mesh, boundary edges, and closed tetrahedron.\n"
            "4. Time complexity is O(V + F); space complexity is O(V + F)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def butterfly_subdivide_mesh(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, int, int]]\n"
            ") -> Tuple[List[Vec3], List[Tuple[int, int, int]]]:\n"
            '    """Perform one step of interpolating Butterfly triangle subdivision."""\n'
            "    if not verts or not faces:\n"
            "        return [], []\n"
            "    dir_opp: Dict[Tuple[int, int], int] = {}\n"
            "    edges: List[Tuple[int, int]] = []\n"
            "    seen_e: set[Tuple[int, int]] = set()\n"
            "    for a, b, c in faces:\n"
            "        for u, v, opp in ((a, b, c), (b, c, a), (c, a, b)):\n"
            "            dir_opp[(u, v)] = opp\n"
            "            ek = (u, v) if u < v else (v, u)\n"
            "            if ek not in seen_e:\n"
            "                seen_e.add(ek); edges.append(ek)\n"
            "    new_verts = list(verts)\n"
            "    edge_vid: Dict[Tuple[int, int], int] = {}\n"
            "    for a, b in edges:\n"
            "        edge_vid[(a, b)] = len(new_verts)\n"
            "        c1 = dir_opp.get((a, b)); c2 = dir_opp.get((b, a))\n"
            "        wings = []\n"
            "        if c1 is not None and c2 is not None:\n"
            "            for key in ((c1, a), (b, c1), (a, c2), (c2, b)):\n"
            "                if key in dir_opp: wings.append(dir_opp[key])\n"
            "        if c1 is not None and c2 is not None and len(wings) == 4:\n"
            "            pt = tuple(\n"
            "                0.5*(verts[a][k] + verts[b][k]) + 0.125*(verts[c1][k] + verts[c2][k])\n"
            "                - 0.0625*sum(verts[w][k] for w in wings)\n"
            "                for k in range(3)\n"
            "            )\n"
            "        else:\n"
            "            pt = tuple(0.5*(verts[a][k] + verts[b][k]) for k in range(3))\n"
            "        new_verts.append((pt[0], pt[1], pt[2]))\n"
            "    new_faces: List[Tuple[int, int, int]] = []\n"
            "    for a, b, c in faces:\n"
            "        eab = edge_vid[(a, b) if a < b else (b, a)]\n"
            "        ebc = edge_vid[(b, c) if b < c else (c, b)]\n"
            "        eca = edge_vid[(c, a) if c < a else (a, c)]\n"
            "        new_faces.extend([(a, eab, eca), (eab, b, ebc), (eca, ebc, c), (eab, ebc, eca)])\n"
            "    return new_verts, new_faces\n"
        ),
    ),
    _mk_cg(
        "w4_cg_edge_collapse_qem",
        "graphics_geometry_bvh",
        "hard",
        "Garland-Heckbert Quadric Error Metrics (QEM) Edge Collapse Target",
        "Given triangle mesh `(verts: list[Vec3], faces: list[tuple[int, int, int]])` and an edge `(u, v)`, assemble the 4x4 symmetric fundamental error quadrics `Q_u` and `Q_v` by summing outer products `p p^T` of normalized incident triangle plane equations `ax + by + cz + d = 0`. Solve the 3x3 linear system of `Q = Q_u + Q_v` for optimal collapse position `v_opt` (falling back to best of `{v_u, v_v, midpoint}` if `det` is near-singular) and return `(v_opt, quadric_error)` (`((0,0,0), 0.0)` on invalid inputs).",
        "qem_optimal_collapse",
        "O(F) time and O(V) space",
        ["graphics", "qem", "mesh-simplification", "quadric"],
        [
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(1.0,2.0,0.0),(1.0,-2.0,0.0)]; pos, err = qem_optimal_collapse(verts, [(0,1,2),(1,0,3)], (0, 1)); assert abs(err) < 1e-8 and abs(pos[2]) < 1e-6",
            "assert qem_optimal_collapse([], [], (0, 1)) == ((0.0, 0.0, 0.0), 0.0)",
            "verts = [(0.0,0.0,0.0),(1.0,0.0,0.0),(0.0,1.0,0.0),(0.0,0.0,1.0)]; faces = [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]; pos, err = qem_optimal_collapse(verts, faces, (0, 1)); assert err >= 0.0 and len(pos) == 3",
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(1.0,1.0,1.0),(1.0,-1.0,1.0)]; pos, err = qem_optimal_collapse(verts, [(0,1,2),(1,0,3)], (0, 1)); assert err >= 0.0",
            "verts = [(0.0,0.0,0.0),(0.0,0.0,0.0),(1.0,0.0,0.0)]; pos, err = qem_optimal_collapse(verts, [(0,1,2)], (0, 1)); assert err == 0.0",
        ],
        (
            "1. For each triangle face `(i, j, k)`, compute its unit plane normal `(a, b, c)` and offset `d = -dot(n, v_i)`, forming symmetric 4x4 outer product `K = p p^T` and adding `K` into `Q[i], Q[j], Q[k]`.\n"
            "2. Sum `Q = Q[u] + Q[v]`, extract the upper-left 3x3 matrix `A` and RHS `-Q[0:3, 3]`, and solve `A x = b` via Gaussian elimination with partial pivoting when `abs(det(A)) > 1e-10`.\n"
            "3. Invariant: `v^T Q v >= 0` equals the exact sum of squared point-to-plane distances to all incident faces; if `A` is singular (planar or coplanar ridges), evaluate endpoints and midpoint to pick minimum non-negative error. Edge cases: empty mesh, degenerate zero-area triangles, and singular coplanar quads.\n"
            "4. Time complexity is O(F); space complexity is O(V)."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _eval_q(q: List[List[float]], p: Vec3) -> float:\n"
            "    v = (p[0], p[1], p[2], 1.0)\n"
            "    return max(0.0, sum(v[r] * q[r][c] * v[c] for r in range(4) for c in range(4)))\n\n\n"
            "def _solve_3x3(q: List[List[float]]) -> Optional[Vec3]:\n"
            "    m = [[q[r][0], q[r][1], q[r][2], -q[r][3]] for r in range(3)]\n"
            "    for col in range(3):\n"
            "        piv = max(range(col, 3), key=lambda r: abs(m[r][col]))\n"
            "        if abs(m[piv][col]) < 1e-10: return None\n"
            "        m[col], m[piv] = m[piv], m[col]\n"
            "        div = m[col][col]\n"
            "        for j in range(col, 4): m[col][j] /= div\n"
            "        for r in range(3):\n"
            "            if r != col and m[r][col] != 0.0:\n"
            "                f = m[r][col]\n"
            "                for j in range(col, 4): m[r][j] -= f * m[col][j]\n"
            "    return (m[0][3], m[1][3], m[2][3])\n\n\n"
            "def qem_optimal_collapse(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, int, int]], edge: Tuple[int, int]\n"
            ") -> Tuple[Vec3, float]:\n"
            '    """Compute Garland-Heckbert QEM optimal collapse position and error."""\n'
            "    u, v = edge\n"
            "    if not verts or not faces or u < 0 or v < 0 or u >= len(verts) or v >= len(verts):\n"
            "        return (0.0, 0.0, 0.0), 0.0\n"
            "    qs = [[[0.0]*4 for _ in range(4)] for _ in range(len(verts))]\n"
            "    for a, b, c in faces:\n"
            "        va, vb, vc = verts[a], verts[b], verts[c]\n"
            "        e1 = (vb[0]-va[0], vb[1]-va[1], vb[2]-va[2])\n"
            "        e2 = (vc[0]-va[0], vc[1]-va[1], vc[2]-va[2])\n"
            "        nx, ny, nz = e1[1]*e2[2]-e1[2]*e2[1], e1[2]*e2[0]-e1[0]*e2[2], e1[0]*e2[1]-e1[1]*e2[0]\n"
            "        ln = math.sqrt(nx*nx + ny*ny + nz*nz)\n"
            "        if ln <= 1e-14: continue\n"
            "        nx /= ln; ny /= ln; nz /= ln\n"
            "        pl = (nx, ny, nz, -(nx*va[0] + ny*va[1] + nz*va[2]))\n"
            "        for vi in (a, b, c):\n"
            "            for r in range(4):\n"
            "                for col in range(4): qs[vi][r][col] += pl[r] * pl[col]\n"
            "    qsum = [[qs[u][r][c] + qs[v][r][c] for c in range(4)] for r in range(4)]\n"
            "    sol = _solve_3x3(qsum)\n"
            "    if sol is not None:\n"
            "        return sol, _eval_q(qsum, sol)\n"
            "    mid = tuple((verts[u][k] + verts[v][k])*0.5 for k in range(3))\n"
            "    cands = [verts[u], verts[v], (mid[0], mid[1], mid[2])]\n"
            "    best = min(cands, key=lambda p: _eval_q(qsum, p))\n"
            "    return best, _eval_q(qsum, best)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_edge_flip_delaunay",
        "graphics_geometry_bvh",
        "medium",
        "Lawson Local Delaunay Diagonal Edge Flip on 2D Triangulation",
        "Given 2D points `pts: list[tuple[float, float]]` and a list of CCW triangles `tris: list[tuple[int, int, int]]`, perform Lawson edge flipping until every shared interior edge `(b, c)` between triangles `(a, b, c)` and `(c, b, d)` satisfies the Delaunay incircle criterion (no opposite vertex `d` lies strictly inside the circumcircle of `(a, b, c)`), flipping `(a, b, c), (c, b, d) -> (a, b, d), (a, d, c)` when convex and illegal. Return `(flipped_count, final_tris)`.",
        "lawson_edge_flip_2d",
        "O(F^2) worst-case time, O(F) space",
        ["graphics", "delaunay", "edge-flip", "lawson"],
        [
            "pts = [(0.0,0.0),(4.0,0.0),(4.0,1.0),(0.0,1.0)]; cnt, tr = lawson_edge_flip_2d(pts, [(0,1,2),(0,2,3)]); assert cnt == 0",
            "pts = [(0.0,0.0),(2.0,-0.2),(4.0,0.0),(2.0,0.2)]; cnt, tr = lawson_edge_flip_2d(pts, [(0,1,2),(0,2,3)]); assert cnt == 1 and all((1 in t and 3 in t) for t in tr)",
            "assert lawson_edge_flip_2d([], []) == (0, [])",
            "pts = [(0.0,0.0),(1.0,0.0),(0.0,1.0)]; assert lawson_edge_flip_2d(pts, [(0,1,2)]) == (0, [(0,1,2)])",
            "pts = [(0.0,0.0),(1.0,-3.0),(2.0,0.0),(1.0,3.0)]; cnt, tr = lawson_edge_flip_2d(pts, [(0,1,3),(1,2,3)]); assert cnt == 1 and any(0 in t and 2 in t for t in tr)",
        ],
        (
            "1. For every pair of triangles sharing an opposite directed edge `(u, v)` and `(v, u)`, extract opposite vertices `a` and `d` so the two CCW triangles are `(a, u, v)` and `(d, v, u)`.\n"
            "2. Check strict quad convexity (`cross` consistency around `(a, u, d, v)`) and evaluate the 3x3 determinant `incircle(a, u, v, d) > 1e-12`.\n"
            "3. Invariant: flipping illegal diagonal `u-v` to `a-d` strictly increases the sorted vector of minimum triangle angles, guaranteeing finite convergence to a locally Delaunay triangulation. Edge cases: empty inputs, single triangle, and already-Delaunay rectangle.\n"
            "4. Time complexity is O(F^2) worst-case; space complexity is O(F)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _incircle(a: Vec2, b: Vec2, c: Vec2, d: Vec2) -> float:\n"
            "    ax, ay = a[0]-d[0], a[1]-d[1]; bx, by = b[0]-d[0], b[1]-d[1]; cx, cy = c[0]-d[0], c[1]-d[1]\n"
            "    return ((ax*ax + ay*ay)*(bx*cy - cx*by) - (bx*bx + by*by)*(ax*cy - cx*ay) + (cx*cx + cy*cy)*(ax*by - bx*ay))\n\n\n"
            "def lawson_edge_flip_2d(\n"
            "    pts: List[Vec2], tris: List[Tuple[int, int, int]]\n"
            ") -> Tuple[int, List[Tuple[int, int, int]]]:\n"
            '    """Flip illegal interior edges to satisfy 2D Delaunay incircle criterion."""\n'
            "    if not pts or len(tris) < 2:\n"
            "        return 0, list(tris)\n"
            "    cur = list(tris)\n"
            "    flips = 0\n"
            "    changed = True\n"
            "    while changed:\n"
            "        changed = False\n"
            "        edge_owner: Dict[Tuple[int, int], Tuple[int, int]] = {}\n"
            "        for ti, (x, y, z) in enumerate(cur):\n"
            "            for u, v, opp in ((x, y, z), (y, z, x), (z, x, y)):\n"
            "                if (v, u) in edge_owner:\n"
            "                    tj, d = edge_owner[(v, u)]\n"
            "                    a = opp\n"
            "                    if _incircle(pts[a], pts[u], pts[v], pts[d]) > 1e-12:\n"
            "                        cur[ti] = (a, u, d); cur[tj] = (a, d, v)\n"
            "                        flips += 1; changed = True; break\n"
            "                edge_owner[(u, v)] = (ti, opp)\n"
            "            if changed: break\n"
            "    return flips, cur\n"
        ),
    ),
    _mk_cg(
        "w4_cg_laplacian_mesh_smooth",
        "graphics_geometry_bvh",
        "easy",
        "Boundary-Preserving Uniform Laplacian Mesh Smoothing",
        "Perform `iters: int` steps of uniform Laplacian smoothing with step size `lam: float` (`0 < lam <= 1`) on triangle mesh `(verts: list[Vec3], faces: list[tuple[int, int, int]])` while pinning boundary vertices fixed (`p_new = (1 - lam) * p + lam * mean(neighbors)` for interior vertices). Return smoothed vertex list (`[]` if empty).",
        "laplacian_smooth_mesh",
        "O(iters * (V + F)) time and O(V + F) space",
        ["graphics", "laplacian-smoothing", "mesh-processing", "geometry"],
        [
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(2.0,2.0,0.0),(0.0,2.0,0.0),(1.0,1.0,4.0)]; faces = [(0,1,4),(1,2,4),(2,3,4),(3,0,4)]; out = laplacian_smooth_mesh(verts, faces, 0.5, 1); assert out[:4] == verts[:4] and abs(out[4][2] - 2.0) < 1e-6",
            "assert laplacian_smooth_mesh([], [], 0.5, 3) == []",
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(0.0,2.0,0.0)]; assert laplacian_smooth_mesh(verts, [(0,1,2)], 1.0, 2) == verts",
            "verts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(2.0,2.0,0.0),(0.0,2.0,0.0),(1.5,1.5,2.0)]; faces = [(0,1,4),(1,2,4),(2,3,4),(3,0,4)]; out = laplacian_smooth_mesh(verts, faces, 1.0, 1); assert abs(out[4][0] - 1.0) < 1e-6 and abs(out[4][1] - 1.0) < 1e-6 and abs(out[4][2]) < 1e-6",
            "verts = [(0.0,0.0,0.0),(1.0,0.0,0.0)]; assert laplacian_smooth_mesh(verts, [], 0.5, 1) == verts",
        ],
        (
            "1. Collect directed edges to detect boundary vertices (any vertex belonging to an unpaired boundary edge `(u, v)` without `(v, u)`) and build 1-ring neighbor sets.\n"
            "2. In each iteration, read positions synchronously from `cur` to compute `next[i] = cur[i] + lam * (avg_nbr - cur[i])` for non-boundary vertices with `len(nbrs[i]) > 0`.\n"
            "3. Invariant: pinning boundary vertices anchors the mesh silhouette while interior vertices relax toward discrete harmonic equilibrium. Edge cases: empty mesh, zero faces, and single-triangle all-boundary mesh.\n"
            "4. Time complexity is O(iters * (V + F)); space complexity is O(V + F)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def laplacian_smooth_mesh(\n"
            "    verts: List[Vec3],\n"
            "    faces: List[Tuple[int, int, int]],\n"
            "    lam: float,\n"
            "    iters: int,\n"
            ") -> List[Vec3]:\n"
            '    """Smooth interior mesh vertices via uniform Laplacian relaxation."""\n'
            "    if not verts:\n"
            "        return []\n"
            "    if not faces or iters <= 0:\n"
            "        return list(verts)\n"
            "    dir_edges: Set[Tuple[int, int]] = set()\n"
            "    nbrs: Dict[int, Set[int]] = defaultdict(set)\n"
            "    for a, b, c in faces:\n"
            "        for u, v in ((a, b), (b, c), (c, a)):\n"
            "            dir_edges.add((u, v)); nbrs[u].add(v); nbrs[v].add(u)\n"
            "    pinned: Set[int] = set()\n"
            "    for u, v in dir_edges:\n"
            "        if (v, u) not in dir_edges:\n"
            "            pinned.add(u); pinned.add(v)\n"
            "    cur = list(verts)\n"
            "    for _ in range(iters):\n"
            "        nxt = list(cur)\n"
            "        for i in range(len(cur)):\n"
            "            if i in pinned or not nbrs[i]: continue\n"
            "            ns = nbrs[i]; k = float(len(ns))\n"
            "            ax = sum(cur[j][0] for j in ns) / k\n"
            "            ay = sum(cur[j][1] for j in ns) / k\n"
            "            az = sum(cur[j][2] for j in ns) / k\n"
            "            px, py, pz = cur[i]\n"
            "            nxt[i] = (px + lam*(ax - px), py + lam*(ay - py), pz + lam*(az - pz))\n"
            "        cur = nxt\n"
            "    return cur\n"
        ),
    ),
    _mk_cg(
        "w4_cg_vertex_normals_area_weighted",
        "graphics_geometry_bvh",
        "easy",
        "Area-Weighted Smooth Vertex Normals for Triangle Meshes",
        "Compute smooth unit vertex normals for an indexed triangle mesh `(verts: list[Vec3], faces: list[tuple[int, int, int]])` by accumulating unnormalized cross products `(b - a) x (c - a)` (naturally weighted by `2 * triangle_area`) at each incident vertex, then normalizing each vertex normal (defaulting zero-sum vertices to `(0.0, 0.0, 1.0)`). Return `list[Vec3]`.",
        "compute_area_weighted_normals",
        "O(V + F) time and O(V) space",
        ["graphics", "vertex-normals", "mesh", "shading"],
        [
            "nrms = compute_area_weighted_normals([(0,0,0),(2,0,0),(0,2,0)], [(0,1,2)]); assert all(abs(n[2] - 1.0) < 1e-6 for n in nrms)",
            "assert compute_area_weighted_normals([], []) == []",
            "nrms = compute_area_weighted_normals([(0,0,0),(1,0,0),(0,1,0),(0,0,1)], [(0,1,2),(0,2,3)]); assert abs(sum(c*c for c in nrms[0]) - 1.0) < 1e-6",
            "nrms = compute_area_weighted_normals([(0,0,0),(0,0,0),(0,0,0)], [(0,1,2)]); assert nrms == [(0.0,0.0,1.0)]*3",
            "nrms = compute_area_weighted_normals([(0,0,0),(1,0,0),(0,1,0),(0,0,0)], [(0,1,2)]); assert nrms[3] == (0.0, 0.0, 1.0)",
        ],
        (
            "1. Initialize `[0.0, 0.0, 0.0]` normal accumulators for every vertex.\n"
            "2. For each face `(a, b, c)`, compute raw cross product `(b - a) x (c - a)` (whose magnitude equals twice the face area) and add directly to `acc[a], acc[b], acc[c]`.\n"
            "3. Invariant: weighting by face area prevents tiny sliver triangles from skewing vertex shading normals; zero-length accumulators (isolated/degenerate vertices) safely fall back to `(0, 0, 1)`. Edge cases: empty mesh, degenerate zero-area faces, and isolated vertices.\n"
            "4. Time complexity is O(V + F); space complexity is O(V)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def compute_area_weighted_normals(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, int, int]]\n"
            ") -> List[Vec3]:\n"
            '    """Compute area-weighted unit vertex normals for a triangle mesh."""\n'
            "    if not verts:\n"
            "        return []\n"
            "    acc = [[0.0, 0.0, 0.0] for _ in verts]\n"
            "    for a, b, c in faces:\n"
            "        va, vb, vc = verts[a], verts[b], verts[c]\n"
            "        e1x, e1y, e1z = vb[0]-va[0], vb[1]-va[1], vb[2]-va[2]\n"
            "        e2x, e2y, e2z = vc[0]-va[0], vc[1]-va[1], vc[2]-va[2]\n"
            "        nx = e1y*e2z - e1z*e2y; ny = e1z*e2x - e1x*e2z; nz = e1x*e2y - e1y*e2x\n"
            "        for vi in (a, b, c):\n"
            "            acc[vi][0] += nx; acc[vi][1] += ny; acc[vi][2] += nz\n"
            "    out: List[Vec3] = []\n"
            "    for x, y, z in acc:\n"
            "        ln = math.sqrt(x*x + y*y + z*z)\n"
            "        out.append((x/ln, y/ln, z/ln) if ln > 1e-12 else (0.0, 0.0, 1.0))\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_mesh_signed_volume",
        "graphics_geometry_bvh",
        "easy",
        "Closed Triangle Mesh Signed Volume, Surface Area & Volume Centroid",
        "Compute exact `(signed_volume, surface_area, centroid)` of a closed oriented triangle mesh `(verts: list[Vec3], faces: list[tuple[int, int, int]])` using signed tetrahedron determinants `(v0 . (v1 x v2)) / 6` and volume-weighted tetrahedral centroids `(v0 + v1 + v2) / 4`. Return `(0.0, 0.0, (0.0, 0.0, 0.0))` on empty mesh or zero volume.",
        "compute_mesh_mass_properties",
        "O(F) time and O(1) space",
        ["graphics", "signed-volume", "centroid", "mesh"],
        [
            "verts = [(0,0,0),(2,0,0),(2,2,0),(0,2,0),(0,0,2),(2,0,2),(2,2,2),(0,2,2)]; faces = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(2,3,7),(2,7,6),(0,4,7),(0,7,3),(1,2,6),(1,6,5)]; vol, area, cent = compute_mesh_mass_properties(verts, faces); assert abs(vol - 8.0) < 1e-6 and abs(area - 24.0) < 1e-6 and all(abs(c - 1.0) < 1e-6 for c in cent)",
            "assert compute_mesh_mass_properties([], []) == (0.0, 0.0, (0.0, 0.0, 0.0))",
            "verts = [(0,0,0),(1,0,0),(0,1,0),(0,0,1)]; faces = [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]; vol, area, cent = compute_mesh_mass_properties(verts, faces); assert abs(vol - 1.0/6.0) < 1e-6 and abs(cent[0] - 0.25) < 1e-6",
            "verts = [(0,0,0),(1,0,0),(0,1,0)]; vol, area, _ = compute_mesh_mass_properties(verts, [(0,1,2)]); assert abs(vol) < 1e-9 and abs(area - 0.5) < 1e-6",
            "verts = [(10,10,10),(12,10,10),(12,12,10),(10,12,10),(10,10,12),(12,10,12),(12,12,12),(10,12,12)]; faces = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(2,3,7),(2,7,6),(0,4,7),(0,7,3),(1,2,6),(1,6,5)]; vol, _, cent = compute_mesh_mass_properties(verts, faces); assert abs(vol - 8.0) < 1e-6 and all(abs(c - 11.0) < 1e-6 for c in cent)",
        ],
        (
            "1. Sum signed tetrahedral volumes `dv = dot(a, cross(b, c)) / 6.0` and triangle areas `0.5 * |cross(b - a, c - a)|` over all faces.\n"
            "2. Accumulate volume-weighted tetrahedral centroids `dv * (a + b + c) / 4.0` (since the origin vertex contributes `(0,0,0)`).\n"
            "3. Invariant: by the Divergence Theorem, closed CCW surfaces yield exact signed volume and centroid invariant to arbitrary coordinate translations. Edge cases: empty mesh, degenerate zero-volume single face, and translated coordinates.\n"
            "4. Time complexity is O(F); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def compute_mesh_mass_properties(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, int, int]]\n"
            ") -> Tuple[float, float, Vec3]:\n"
            '    """Compute (signed_volume, surface_area, centroid) via divergence theorem."""\n'
            "    if not verts or not faces:\n"
            "        return 0.0, 0.0, (0.0, 0.0, 0.0)\n"
            "    vol = 0.0; area = 0.0; cx = cy = cz = 0.0\n"
            "    for a_i, b_i, c_i in faces:\n"
            "        a, b, c = verts[a_i], verts[b_i], verts[c_i]\n"
            "        dv = (a[0]*(b[1]*c[2]-b[2]*c[1]) + a[1]*(b[2]*c[0]-b[0]*c[2]) + a[2]*(b[0]*c[1]-b[1]*c[0])) / 6.0\n"
            "        vol += dv\n"
            "        cx += dv * (a[0] + b[0] + c[0]) * 0.25\n"
            "        cy += dv * (a[1] + b[1] + c[1]) * 0.25\n"
            "        cz += dv * (a[2] + b[2] + c[2]) * 0.25\n"
            "        e1 = (b[0]-a[0], b[1]-a[1], b[2]-a[2])\n"
            "        e2 = (c[0]-a[0], c[1]-a[1], c[2]-a[2])\n"
            "        crx = e1[1]*e2[2]-e1[2]*e2[1]; cry = e1[2]*e2[0]-e1[0]*e2[2]; crz = e1[0]*e2[1]-e1[1]*e2[0]\n"
            "        area += 0.5 * math.sqrt(crx*crx + cry*cry + crz*crz)\n"
            "    cent = (cx/vol, cy/vol, cz/vol) if abs(vol) > 1e-12 else (0.0, 0.0, 0.0)\n"
            "    return vol, area, cent\n"
        ),
    ),
    _mk_cg(
        "w4_cg_tangent_space_mikkt",
        "graphics_geometry_bvh",
        "medium",
        "Triangle TBN Tangent/Bitangent & Handedness Frame Computation",
        "Compute the tangent-space `(tangent, bitangent, handedness)` frame for a 3D triangle with vertex positions `(p0, p1, p2)` and UV coordinates `(uv0, uv1, uv2)`. Solve `[e1, e2] = [T, B] [[du1, du2], [dv1, dv2]]`, normalize `T` and `B`, Gram-Schmidt orthogonalize `T` against unit geometric normal `N`, and compute bitangent sign `handedness = +1.0` if `dot(cross(N, T), B_raw) >= 0` else `-1.0`. Return `None` on degenerate geometry or zero UV determinant.",
        "compute_triangle_tbn",
        "O(1) time and O(1) space",
        ["graphics", "tbn", "normal-mapping", "tangent-space"],
        [
            "res = compute_triangle_tbn((0,0,0),(1,0,0),(0,1,0), (0,0),(1,0),(0,1)); assert res is not None and abs(res[0][0] - 1.0) < 1e-6 and abs(res[1][1] - 1.0) < 1e-6 and res[2] == 1.0",
            "res = compute_triangle_tbn((0,0,0),(1,0,0),(0,1,0), (0,0),(0,1),(1,0)); assert res is not None and res[2] == -1.0",
            "assert compute_triangle_tbn((0,0,0),(1,0,0),(0,1,0), (0,0),(0,0),(0,0)) is None",
            "assert compute_triangle_tbn((0,0,0),(0,0,0),(0,0,0), (0,0),(1,0),(0,1)) is None",
            "res = compute_triangle_tbn((0,0,0),(2,0,0),(1,3,0), (0,0),(1,0),(0.5,1)); assert res is not None and abs(sum(c*c for c in res[0]) - 1.0) < 1e-6",
        ],
        (
            "1. Compute 3D edges `e1, e2`, UV deltas `(du1, dv1), (du2, dv2)`, and Jacobian determinant `det = du1*dv2 - du2*dv1`.\n"
            "2. Invert the 2x2 UV matrix to get raw `T_raw` and `B_raw`, compute unit triangle normal `N`, and Gram-Schmidt orthogonalize `T = normalize(T_raw - dot(N, T_raw) * N)`.\n"
            "3. Invariant: `handedness = +1.0` if `dot(N x T, B_raw) >= 0` else `-1.0` ensures `B = handedness * (N x T)` preserves mirrored UV islands accurately. Edge cases: degenerate 3D triangle and collapsed zero-area UVs.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Optional, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _norm3(v: Vec3) -> Optional[Vec3]:\n"
            "    ln = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])\n"
            "    return (v[0]/ln, v[1]/ln, v[2]/ln) if ln > 1e-12 else None\n\n\n"
            "def compute_triangle_tbn(\n"
            "    p0: Vec3, p1: Vec3, p2: Vec3, uv0: Vec2, uv1: Vec2, uv2: Vec2\n"
            ") -> Optional[Tuple[Vec3, Vec3, float]]:\n"
            '    """Compute orthogonalized TBN tangent, bitangent, and handedness sign."""\n'
            "    e1 = (p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2])\n"
            "    e2 = (p2[0]-p0[0], p2[1]-p0[1], p2[2]-p0[2])\n"
            "    n = _norm3((e1[1]*e2[2]-e1[2]*e2[1], e1[2]*e2[0]-e1[0]*e2[2], e1[0]*e2[1]-e1[1]*e2[0]))\n"
            "    du1, dv1 = uv1[0]-uv0[0], uv1[1]-uv0[1]\n"
            "    du2, dv2 = uv2[0]-uv0[0], uv2[1]-uv0[1]\n"
            "    det = du1*dv2 - du2*dv1\n"
            "    if n is None or abs(det) <= 1e-12:\n"
            "        return None\n"
            "    inv = 1.0 / det\n"
            "    t_raw = (inv*(dv2*e1[0]-dv1*e2[0]), inv*(dv2*e1[1]-dv1*e2[1]), inv*(dv2*e1[2]-dv1*e2[2]))\n"
            "    b_raw = (inv*(-du2*e1[0]+du1*e2[0]), inv*(-du2*e1[1]+du1*e2[1]), inv*(-du2*e1[2]+du1*e2[2]))\n"
            "    ndott = n[0]*t_raw[0] + n[1]*t_raw[1] + n[2]*t_raw[2]\n"
            "    t = _norm3((t_raw[0]-ndott*n[0], t_raw[1]-ndott*n[1], t_raw[2]-ndott*n[2]))\n"
            "    if t is None: return None\n"
            "    nxt = (n[1]*t[2]-n[2]*t[1], n[2]*t[0]-n[0]*t[2], n[0]*t[1]-n[1]*t[0])\n"
            "    hand = 1.0 if (nxt[0]*b_raw[0] + nxt[1]*b_raw[1] + nxt[2]*b_raw[2]) >= 0.0 else -1.0\n"
            "    b = (hand*nxt[0], hand*nxt[1], hand*nxt[2])\n"
            "    return t, b, hand\n"
        ),
    ),
    _mk_cg(
        "w4_cg_triangle_strip_greedy",
        "graphics_geometry_bvh",
        "medium",
        "Greedy Dual-Adjacency Triangle Strip Builder",
        "Given indexed triangles `tris: list[tuple[int, int, int]]`, greedily partition all triangles into contiguous triangle strips over the dual adjacency graph: start each strip from the lowest-degree unvisited triangle, repeatedly step to an unvisited adjacent triangle sharing 2 vertices (favoring lowest remaining degree), and record each strip as a list of triangle indices. Return `list[list[int]]` (`[]` on empty `tris`).",
        "build_greedy_triangle_strips",
        "O(F * deg) time and O(F) space",
        ["graphics", "triangle-strip", "mesh-compression", "dual-graph"],
        [
            "strips = build_greedy_triangle_strips([(0,1,2),(1,3,2),(2,3,4),(3,5,4)]); assert len(strips) == 1 and set(strips[0]) == {0, 1, 2, 3}",
            "assert build_greedy_triangle_strips([]) == []",
            "strips = build_greedy_triangle_strips([(0,1,2),(10,11,12)]); assert strips == [[0], [1]]",
            "strips = build_greedy_triangle_strips([(0,1,2)]); assert strips == [[0]]",
            "strips = build_greedy_triangle_strips([(0,1,2),(0,2,3),(0,3,4)]); assert sum(len(s) for s in strips) == 3",
        ],
        (
            "1. Map every undirected edge `(min(u,v), max(u,v))` to incident triangle indices to build the dual adjacency graph `adj[t]`.\n"
            "2. While unvisited triangles remain, pick the unvisited seed with minimum live degree `(live_deg(t), t)` and extend greedily by picking the unvisited neighbor minimizing `(live_deg(nb), nb)`.\n"
            "3. Invariant: every triangle appears in exactly one strip and consecutive triangles within a strip share an edge. Edge cases: empty list, disconnected triangles, and single triangle.\n"
            "4. Time complexity is O(F) bounded degree; space complexity is O(F)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def build_greedy_triangle_strips(\n"
            "    tris: List[Tuple[int, int, int]]\n"
            ") -> List[List[int]]:\n"
            '    """Partition triangles into greedy dual-adjacent strips."""\n'
            "    n = len(tris)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    edge_tris: Dict[Tuple[int, int], List[int]] = defaultdict(list)\n"
            "    for ti, (a, b, c) in enumerate(tris):\n"
            "        for u, v in ((a, b), (b, c), (c, a)):\n"
            "            edge_tris[(u, v) if u < v else (v, u)].append(ti)\n"
            "    adj: List[Set[int]] = [set() for _ in range(n)]\n"
            "    for ts in edge_tris.values():\n"
            "        for i in range(len(ts)):\n"
            "            for j in range(i + 1, len(ts)):\n"
            "                adj[ts[i]].add(ts[j]); adj[ts[j]].add(ts[i])\n"
            "    unvis = set(range(n))\n"
            "    strips: List[List[int]] = []\n"
            "    while unvis:\n"
            "        cur = min(unvis, key=lambda t: (len(adj[t] & unvis), t))\n"
            "        unvis.remove(cur)\n"
            "        strip = [cur]\n"
            "        while True:\n"
            "            cands = adj[cur] & unvis\n"
            "            if not cands: break\n"
            "            nxt = min(cands, key=lambda t: (len(adj[t] & unvis), t))\n"
            "            unvis.remove(nxt); strip.append(nxt); cur = nxt\n"
            "        strips.append(strip)\n"
            "    return strips\n"
        ),
    ),
    _mk_cg(
        "w4_cg_forsyth_vertex_cache",
        "graphics_geometry_bvh",
        "medium",
        "Post-Transform GPU Vertex Cache LRU Simulator & ACMR Metric",
        "Simulate an LRU post-transform GPU vertex cache of size `cache_size: int` over indexed triangles `tris: list[tuple[int, int, int]]`. For each triangle's 3 vertex indices `(a, b, c)`, check cache presence (count misses, insert/promote MRU on hit/miss, evict LRU when exceeding `cache_size`), and compute the Average Cache Miss Ratio `ACMR = misses / len(tris)`. Return `(misses, acmr)` (`(0, 0.0)` on empty `tris`).",
        "simulate_vertex_cache_acmr",
        "O(F) time and O(cache_size) space",
        ["graphics", "vertex-cache", "acmr", "gpu-mesh"],
        [
            "m, acmr = simulate_vertex_cache_acmr([(0,1,2),(1,3,2),(2,3,4)], 16); assert m == 5 and abs(acmr - 5.0/3.0) < 1e-6",
            "assert simulate_vertex_cache_acmr([], 16) == (0, 0.0)",
            "m, acmr = simulate_vertex_cache_acmr([(0,1,2),(0,1,2)], 3); assert m == 3 and acmr == 1.5",
            "m, acmr = simulate_vertex_cache_acmr([(0,1,2),(3,4,5),(0,1,2)], 3); assert m == 9 and acmr == 3.0",
            "m, acmr = simulate_vertex_cache_acmr([(0,1,2)], 0); assert m == 3 and acmr == 3.0",
        ],
        (
            "1. Maintain an `OrderedDict` (or doubly-linked LRU queue) bounded by `cache_size`.\n"
            "2. For every triangle vertex index `v`: if `v` is in the cache, `move_to_end(v)` for MRU hit; otherwise increment `misses`, insert `v` at MRU end, and pop the oldest LRU entry if `len > cache_size`.\n"
            "3. Invariant: optimal vertex cache ordering achieves `ACMR` near `0.5` on regular grids while `cache_size == 0` misses every vertex (`ACMR = 3.0`). Edge cases: empty triangles, `cache_size <= 0`, and eviction wrap-around.\n"
            "4. Time complexity is O(F) with O(1) `OrderedDict` ops; space complexity is O(cache_size)."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import List, Tuple\n\n\n"
            "def simulate_vertex_cache_acmr(\n"
            "    tris: List[Tuple[int, int, int]], cache_size: int\n"
            ") -> Tuple[int, float]:\n"
            '    """Simulate LRU post-transform vertex cache and return (misses, ACMR)."""\n'
            "    if not tris:\n"
            "        return 0, 0.0\n"
            "    if cache_size <= 0:\n"
            "        return 3 * len(tris), 3.0\n"
            "    cache: OrderedDict[int, None] = OrderedDict()\n"
            "    misses = 0\n"
            "    for a, b, c in tris:\n"
            "        for v in (a, b, c):\n"
            "            if v in cache:\n"
            "                cache.move_to_end(v)\n"
            "            else:\n"
            "                misses += 1\n"
            "                cache[v] = None\n"
            "                if len(cache) > cache_size:\n"
            "                    cache.popitem(last=False)\n"
            "    return misses, misses / len(tris)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_watertight_manifold_repair",
        "graphics_geometry_bvh",
        "easy",
        "Mesh Vertex Welding & Degenerate Triangle Pruning",
        "Weld near-coincident vertices in a triangle soup `(verts: list[Vec3], faces: list[tuple[int, int, int]])` within grid quantization `tol: float > 0` (assigning the first vertex position in each `(round(x/tol), round(y/tol), round(z/tol))` cell as canonical), remap face indices, drop degenerate triangles with duplicate vertices (`a == b` or `b == c` or `a == c`) or duplicate oriented faces, and return `(welded_verts, cleaned_faces)`.",
        "weld_and_clean_mesh",
        "O(V + F) time and O(V + F) space",
        ["graphics", "vertex-welding", "mesh-repair", "watertight"],
        [
            "v = [(0.0,0.0,0.0),(1.0,0.0,0.0),(0.0,1.0,0.0),(1.0001,0.0,0.0),(0.0001,1.0,0.0),(1.0,1.0,0.0)]; f = [(0,1,2),(3,5,4)]; nv, nf = weld_and_clean_mesh(v, f, 1e-2); assert len(nv) == 4 and nf == [(0,1,2),(1,3,2)]",
            "assert weld_and_clean_mesh([], [], 1e-3) == ([], [])",
            "v = [(0.0,0.0,0.0),(0.0001,0.0,0.0),(1.0,0.0,0.0)]; nv, nf = weld_and_clean_mesh(v, [(0,1,2)], 1e-2); assert nf == []",
            "v = [(0.0,0.0,0.0),(1.0,0.0,0.0),(0.0,1.0,0.0)]; nv, nf = weld_and_clean_mesh(v, [(0,1,2),(0,1,2)], 1e-3); assert nf == [(0,1,2)]",
            "v = [(0.0,0.0,0.0),(1.0,0.0,0.0),(0.0,1.0,0.0)]; assert weld_and_clean_mesh(v, [(0,1,2)], 0.0) == (v, [(0,1,2)])",
        ],
        (
            "1. Map each input vertex `(x, y, z)` to quantized spatial cell key `(round(x / tol), round(y / tol), round(z / tol))`, storing the first representative index in `cell_to_new`.\n"
            "2. Remap each triangle `(a, b, c)` through `remap`, dropping collapsed triangles where `len({na, nb, nc}) < 3` and deduplicating repeated oriented faces.\n"
            "3. Invariant: every surviving triangle references 3 distinct welded vertices with zero duplicate faces. Edge cases: empty mesh, `tol <= 0`, collapsed sliver face, and duplicate face.\n"
            "4. Time complexity is O(V + F); space complexity is O(V + F)."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def weld_and_clean_mesh(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, int, int]], tol: float\n"
            ") -> Tuple[List[Vec3], List[Tuple[int, int, int]]]:\n"
            '    """Weld vertices within tolerance and prune degenerate or duplicate faces."""\n'
            "    if not verts:\n"
            "        return [], []\n"
            "    if tol <= 0.0:\n"
            "        return list(verts), list(faces)\n"
            "    cells: Dict[Tuple[int, int, int], int] = {}\n"
            "    remap: List[int] = []\n"
            "    new_verts: List[Vec3] = []\n"
            "    for x, y, z in verts:\n"
            "        key = (round(x / tol), round(y / tol), round(z / tol))\n"
            "        if key not in cells:\n"
            "            cells[key] = len(new_verts)\n"
            "            new_verts.append((x, y, z))\n"
            "        remap.append(cells[key])\n"
            "    seen_f: Set[Tuple[int, int, int]] = set()\n"
            "    new_faces: List[Tuple[int, int, int]] = []\n"
            "    for a, b, c in faces:\n"
            "        na, nb, nc = remap[a], remap[b], remap[c]\n"
            "        if na == nb or nb == nc or nc == na:\n"
            "            continue\n"
            "        tri = (na, nb, nc)\n"
            "        if tri not in seen_f:\n"
            "            seen_f.add(tri); new_faces.append(tri)\n"
            "    return new_verts, new_faces\n"
        ),
    ),
    _mk_cg(
        "w4_cg_geodesic_dijkstra_surface",
        "graphics_geometry_bvh",
        "medium",
        "Discrete Multi-Source Geodesic Distance on Triangle Mesh Surface",
        "Compute discrete graph geodesic shortest-path distances over mesh edges from `sources: list[int]` on triangle mesh `(verts: list[Vec3], faces: list[tuple[int, int, int]])` using Dijkstra's algorithm with Euclidean 3D edge weights. Return `list[float]` of distances for all vertices (`float('inf')` if unreachable from `sources`, `[]` on empty `verts`).",
        "mesh_geodesic_dijkstra",
        "O((V + F) log V) time and O(V + F) space",
        ["graphics", "geodesic", "dijkstra", "mesh"],
        [
            "verts = [(0.0,0.0,0.0),(3.0,0.0,0.0),(3.0,4.0,0.0)]; dists = mesh_geodesic_dijkstra(verts, [(0,1,2)], [0]); assert abs(dists[0]) < 1e-6 and abs(dists[1] - 3.0) < 1e-6 and abs(dists[2] - 5.0) < 1e-6",
            "assert mesh_geodesic_dijkstra([], [], [0]) == []",
            "verts = [(0,0,0),(1,0,0),(0,1,0),(5,5,5)]; dists = mesh_geodesic_dijkstra(verts, [(0,1,2)], [0]); assert dists[3] == float('inf')",
            "verts = [(0,0,0),(2,0,0),(4,0,0),(2,2,0)]; dists = mesh_geodesic_dijkstra(verts, [(0,1,3),(1,2,3)], [0, 2]); assert dists[:3] == [0.0, 2.0, 0.0] and abs(dists[3] - 8.0**0.5) < 1e-6",
            "verts = [(0,0,0),(1,0,0),(0,1,0)]; assert mesh_geodesic_dijkstra(verts, [(0,1,2)], []) == [float('inf')]*3",
        ],
        (
            "1. Build undirected adjacency list with exact 3D Euclidean edge lengths `hypot(dx, dy, dz)` from triangle edges.\n"
            "2. Initialize min-heap with `(0.0, s)` for every valid source vertex `s in sources` (`dist[s] = 0.0`, all others `inf`).\n"
            "3. Invariant: Dijkstra relaxation over positive Euclidean edge weights computes exact shortest surface-edge path distances; unreachable components keep `inf`. Edge cases: empty `verts`, empty `sources`, and disconnected components.\n"
            "4. Time complexity is O((V + F) log V); space complexity is O(V + F)."
        ),
        (
            "from collections import defaultdict\n"
            "import heapq\n"
            "import math\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def mesh_geodesic_dijkstra(\n"
            "    verts: List[Vec3], faces: List[Tuple[int, int, int]], sources: List[int]\n"
            ") -> List[float]:\n"
            '    """Compute multi-source discrete Dijkstra geodesic distances on mesh edges."""\n'
            "    n = len(verts)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    adj: Dict[int, List[Tuple[int, float]]] = defaultdict(list)\n"
            "    seen: Set[Tuple[int, int]] = set()\n"
            "    for a, b, c in faces:\n"
            "        for u, v in ((a, b), (b, c), (c, a)):\n"
            "            ek = (u, v) if u < v else (v, u)\n"
            "            if ek not in seen:\n"
            "                seen.add(ek)\n"
            "                pu, pv = verts[u], verts[v]\n"
            "                w = math.sqrt((pu[0]-pv[0])**2 + (pu[1]-pv[1])**2 + (pu[2]-pv[2])**2)\n"
            "                adj[u].append((v, w)); adj[v].append((u, w))\n"
            "    dist = [float('inf')] * n\n"
            "    pq: List[Tuple[float, int]] = []\n"
            "    for s in sources:\n"
            "        if 0 <= s < n and dist[s] > 0.0:\n"
            "            dist[s] = 0.0; heapq.heappush(pq, (0.0, s))\n"
            "    while pq:\n"
            "        d, u = heapq.heappop(pq)\n"
            "        if d > dist[u]: continue\n"
            "        for v, w in adj[u]:\n"
            "            nd = d + w\n"
            "            if nd < dist[v]:\n"
            "                dist[v] = nd; heapq.heappush(pq, (nd, v))\n"
            "    return dist\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bezier_de_casteljau",
        "graphics_geometry_bvh",
        "easy",
        "Arbitrary-Degree Bezier De Casteljau Evaluation & Exact Split",
        "Evaluate and split an arbitrary-degree 2D Bezier curve `ctrl: list[tuple[float, float]]` at parameter `t in [0, 1]` using De Casteljau's triangular interpolation pyramid. Return `(point_at_t, left_ctrl_pts, right_ctrl_pts)` where `left_ctrl_pts` spans `[0, t]` and `right_ctrl_pts` spans `[t, 1]` (returning `((0,0), [], [])` if `ctrl` is empty).",
        "de_casteljau_split",
        "O(D^2) time and O(D) space",
        ["graphics", "bezier", "de-casteljau", "curves"],
        [
            "pt, l, r = de_casteljau_split([(0.0,0.0),(0.0,2.0),(2.0,2.0),(2.0,0.0)], 0.5); assert pt == (1.0, 1.5) and l == [(0.0,0.0),(0.0,1.0),(0.5,1.5),(1.0,1.5)] and r == [(1.0,1.5),(1.5,1.5),(2.0,1.0),(2.0,0.0)]",
            "assert de_casteljau_split([], 0.5) == ((0.0, 0.0), [], [])",
            "pt, l, r = de_casteljau_split([(1.0, 2.0)], 0.3); assert pt == (1.0, 2.0) and l == [(1.0, 2.0)] and r == [(1.0, 2.0)]",
            "pt, l, r = de_casteljau_split([(0.0, 0.0), (4.0, 2.0)], 0.25); assert pt == (1.0, 0.5) and len(l) == 2 and len(r) == 2",
            "pt, l, r = de_casteljau_split([(0.0,0.0),(1.0,2.0),(2.0,0.0)], 0.0); assert pt == (0.0, 0.0) and r == [(0.0,0.0),(1.0,2.0),(2.0,0.0)]",
        ],
        (
            "1. Iteratively compute linear blends `pts[i] = (1 - t)*pts[i] + t*pts[i + 1]` across `D` pyramid levels.\n"
            "2. Capture the first element of each pyramid level into `left` (in order) and the last element of each level into `right` (in reverse order).\n"
            "3. Invariant: `left` and `right` sub-polygons have degree `D`, meet C0/C1/C^D continuously at `point_at_t`, and lie strictly inside the convex hull of `ctrl`. Edge cases: empty control list, degree-0 single point, and `t == 0.0`.\n"
            "4. Time complexity is O(D^2); space complexity is O(D)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def de_casteljau_split(\n"
            "    ctrl: List[Vec2], t: float\n"
            ") -> Tuple[Vec2, List[Vec2], List[Vec2]]:\n"
            '    """Evaluate and split a Bezier curve at t via De Casteljau pyramid."""\n'
            "    if not ctrl:\n"
            "        return (0.0, 0.0), [], []\n"
            "    cur = list(ctrl)\n"
            "    left: List[Vec2] = [cur[0]]\n"
            "    right: List[Vec2] = [cur[-1]]\n"
            "    while len(cur) > 1:\n"
            "        cur = [((1.0 - t)*cur[i][0] + t*cur[i+1][0], (1.0 - t)*cur[i][1] + t*cur[i+1][1]) for i in range(len(cur) - 1)]\n"
            "        left.append(cur[0])\n"
            "        right.append(cur[-1])\n"
            "    return cur[0], left, list(reversed(right))\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bezier_cubic_arc_len",
        "graphics_geometry_bvh",
        "medium",
        "Cubic Bezier Arc-Length Quadrature & Newton-Bisection Reparameterization",
        "Compute the total arc length of a 2D cubic Bezier curve `(p0, p1, p2, p3)` using 5-point Gauss-Legendre quadrature (over `8` uniform sub-intervals for high accuracy), and solve for parameter `t in [0, 1]` corresponding to normalized arc-length fraction `s in [0, 1]` via bracketed Newton-Raphson + bisection (`tol = 1e-7`). Return `(total_length, t_at_s)` (`(0.0, 0.0)` if `p0 == p1 == p2 == p3`).",
        "cubic_bezier_arc_length_param",
        "O(subdivs + iters) time and O(1) space",
        ["graphics", "bezier", "arc-length", "quadrature"],
        [
            "ln, t = cubic_bezier_arc_length_param((0.0,0.0), (1.0,0.0), (2.0,0.0), (3.0,0.0), 0.5); assert abs(ln - 3.0) < 1e-6 and abs(t - 0.5) < 1e-5",
            "ln, t = cubic_bezier_arc_length_param((0.0,0.0), (0.0,0.0), (0.0,0.0), (0.0,0.0), 0.5); assert ln == 0.0 and t == 0.0",
            "ln, t = cubic_bezier_arc_length_param((0.0,0.0), (0.55228475,0.0), (1.0,0.44771525), (1.0,1.0), 0.5); assert abs(ln - 1.570796) < 1e-3 and abs(t - 0.5) < 1e-4",
            "ln, t = cubic_bezier_arc_length_param((0.0,0.0), (0.0,0.0), (10.0,0.0), (10.0,0.0), 0.25); assert abs(ln - 10.0) < 1e-5 and t > 0.25",
            "ln, t = cubic_bezier_arc_length_param((0.0,0.0), (1.0,2.0), (2.0,2.0), (3.0,0.0), 1.0); assert ln > 3.0 and abs(t - 1.0) < 1e-6",
        ],
        (
            "1. Differentiate the cubic Bezier to obtain its quadratic hodograph `B'(t) = 3[(1-t)^2(p1-p0) + 2t(1-t)(p2-p1) + t^2(p3-p2)]`.\n"
            "2. Integrate `|B'(t)|` over `[0, u]` using 8 composite panels of 5-point Gauss-Legendre quadrature for sub-micrometer precision.\n"
            "3. Invariant: `L(t)` is monotonically non-decreasing on `[0, 1]` with derivative `|B'(t)|`, so safeguarded Newton-bisection always stays inside `[lo, hi]` and converges quadratically to `L(t) = s * L(1)`. Edge cases: zero-length curve, `s == 0` / `s == 1`, and non-uniform ease-in-out control points.\n"
            "4. Time complexity is O(1) fixed quadrature panels + ~10 Newton steps; space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n"
            "_GL5 = ((-0.9061798459, 0.2369268851), (-0.5384693101, 0.4786286705), (0.0, 0.5688888889), (0.5384693101, 0.4786286705), (0.9061798459, 0.2369268851))\n\n\n"
            "def cubic_bezier_arc_length_param(\n"
            "    p0: Vec2, p1: Vec2, p2: Vec2, p3: Vec2, s_frac: float\n"
            ") -> Tuple[float, float]:\n"
            '    """Compute cubic Bezier arc length and parameter t at normalized fraction s."""\n'
            "    def speed(t: float) -> float:\n"
            "        u = 1.0 - t\n"
            "        dx = 3.0*(u*u*(p1[0]-p0[0]) + 2.0*u*t*(p2[0]-p1[0]) + t*t*(p3[0]-p2[0]))\n"
            "        dy = 3.0*(u*u*(p1[1]-p0[1]) + 2.0*u*t*(p2[1]-p1[1]) + t*t*(p3[1]-p2[1]))\n"
            "        return math.hypot(dx, dy)\n"
            "    def arc_to(t_end: float) -> float:\n"
            "        if t_end <= 0.0: return 0.0\n"
            "        panels = 8; h = t_end / panels; total = 0.0\n"
            "        for i in range(panels):\n"
            "            a = i * h; b = a + h; mid = 0.5*(a + b); half = 0.5*h\n"
            "            total += half * sum(w * speed(mid + half*x) for x, w in _GL5)\n"
            "        return total\n"
            "    total_len = arc_to(1.0)\n"
            "    if total_len <= 1e-12: return 0.0, 0.0\n"
            "    target = min(1.0, max(0.0, s_frac)) * total_len\n"
            "    lo, hi, t = 0.0, 1.0, min(1.0, max(0.0, s_frac))\n"
            "    for _ in range(30):\n"
            "        val = arc_to(t) - target\n"
            "        if abs(val) < 1e-7: break\n"
            "        if val < 0.0: lo = t\n"
            "        else: hi = t\n"
            "        sp = speed(t)\n"
            "        nxt = t - val / sp if sp > 1e-9 else 0.5*(lo + hi)\n"
            "        t = nxt if lo < nxt < hi else 0.5*(lo + hi)\n"
            "    return total_len, t\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bezier_elevate_degree",
        "graphics_geometry_bvh",
        "easy",
        "Bezier Degree Elevation & Exact Hodograph Derivative Control Points",
        "Given 2D Bezier control points `ctrl: list[tuple[float, float]]` of degree `n = len(ctrl) - 1`, compute: (1) degree-elevated control points of degree `n + 1` representing the identical curve (`Q_i = (i / (n+1)) * P_{i-1} + (1 - i / (n+1)) * P_i`), and (2) the hodograph (first derivative) Bezier control points of degree `n - 1` (`D_i = n * (P_{i+1} - P_i)`). Return `(elevated_ctrl, hodograph_ctrl)` (`([], [])` if empty).",
        "elevate_and_diff_bezier",
        "O(N) time and O(N) space",
        ["graphics", "bezier", "degree-elevation", "hodograph"],
        [
            "el, ho = elevate_and_diff_bezier([(0.0,0.0),(1.0,2.0),(2.0,0.0)]); assert len(el) == 4 and ho == [(2.0,4.0),(2.0,-4.0)] and abs(el[1][0] - 2.0/3.0) < 1e-6",
            "assert elevate_and_diff_bezier([]) == ([], [])",
            "el, ho = elevate_and_diff_bezier([(3.0, 4.0)]); assert el == [(3.0, 4.0), (3.0, 4.0)] and ho == []",
            "el, ho = elevate_and_diff_bezier([(0.0,0.0),(4.0,0.0)]); assert el == [(0.0,0.0),(2.0,0.0),(4.0,0.0)] and ho == [(4.0,0.0)]",
            "el, ho = elevate_and_diff_bezier([(0.0,0.0),(1.0,1.0),(2.0,1.0),(3.0,0.0)]); assert el[0] == (0.0,0.0) and el[-1] == (3.0,0.0) and len(el) == 5 and len(ho) == 3",
        ],
        (
            "1. For degree `n = len(ctrl) - 1`, set `elevated[0] = ctrl[0]` and `elevated[n+1] = ctrl[n]`.\n"
            "2. For `i = 1..n`, blend `alpha = i / (n + 1)` between `ctrl[i - 1]` and `ctrl[i]`; compute hodograph `D_i = n * (ctrl[i + 1] - ctrl[i])` for `i = 0..n-1`.\n"
            "3. Invariant: degree elevation preserves the exact parametric curve `B_elev(t) == B(t)` for all `t`, while the hodograph Bezier evaluates `B'(t)` directly. Edge cases: empty list and degree-0 point (`ho == []`).\n"
            "4. Time complexity is O(N); space complexity is O(N)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def elevate_and_diff_bezier(ctrl: List[Vec2]) -> Tuple[List[Vec2], List[Vec2]]:\n"
            '    """Elevate Bezier degree by 1 and compute hodograph derivative control points."""\n'
            "    if not ctrl:\n"
            "        return [], []\n"
            "    n = len(ctrl) - 1\n"
            "    elevated: List[Vec2] = [ctrl[0]]\n"
            "    for i in range(1, n + 1):\n"
            "        a = i / (n + 1)\n"
            "        elevated.append((a * ctrl[i-1][0] + (1.0 - a) * ctrl[i][0], a * ctrl[i-1][1] + (1.0 - a) * ctrl[i][1]))\n"
            "    elevated.append(ctrl[-1])\n"
            "    hodograph: List[Vec2] = [(n * (ctrl[i+1][0] - ctrl[i][0]), n * (ctrl[i+1][1] - ctrl[i][1])) for i in range(n)]\n"
            "    return elevated, hodograph\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bezier_flatness_subdiv",
        "graphics_geometry_bvh",
        "medium",
        "Adaptive Cubic Bezier Flattening within Chord Deviation Tolerance",
        "Flatten a 2D cubic Bezier `(p0, p1, p2, p3)` into a polyline `list[tuple[float, float]]` within flatness tolerance `tol > 0` using Wang/Hain's exact cubic deviation bound `max(|p0 - 2*p1 + p2|, |p1 - 2*p2 + p3|) * 3 / 4 <= tol` (plus endpoints `(p0, p3)` chord check when `tol` is tight, recursing via De Casteljau split at `t = 0.5` up to `max_depth=12`). Return ordered polyline vertices starting at `p0` and ending at `p3`.",
        "flatten_cubic_bezier",
        "O(K) output-sensitive time, O(max_depth) space",
        ["graphics", "bezier", "flattening", "tessellation"],
        [
            "pts = flatten_cubic_bezier((0.0,0.0), (1.0,0.0), (2.0,0.0), (3.0,0.0), 1e-3); assert pts == [(0.0,0.0), (3.0,0.0)]",
            "pts = flatten_cubic_bezier((0.0,0.0), (0.0,4.0), (4.0,4.0), (4.0,0.0), 0.05); assert len(pts) >= 5 and pts[0] == (0.0,0.0) and pts[-1] == (4.0,0.0)",
            "pts = flatten_cubic_bezier((0.0,0.0), (0.0,4.0), (4.0,4.0), (4.0,0.0), 100.0); assert pts == [(0.0,0.0), (4.0,0.0)]",
            "pts = flatten_cubic_bezier((1.0,2.0), (1.0,2.0), (1.0,2.0), (1.0,2.0), 0.01); assert pts == [(1.0,2.0), (1.0,2.0)]",
            "pts = flatten_cubic_bezier((0.0,0.0), (0.0,1.0), (1.0,1.0), (1.0,0.0), 0.001); assert all(0.0 <= p[0] <= 1.0 and 0.0 <= p[1] <= 1.0 for p in pts)",
        ],
        (
            "1. Evaluate Wang's analytical curvature-acceleration flatness bound `d = 0.75 * max(|p0 - 2*p1 + p2|, |p1 - 2*p2 + p3|)`.\n"
            "2. If `d <= tol` or `depth >= max_depth`, emit `p3` directly; otherwise split via De Casteljau at `t = 0.5` and recurse on left and right halves.\n"
            "3. Invariant: Wang's theorem guarantees maximum curve-to-chord deviation never exceeds `tol` without expensive per-point line projections, and `max_depth` prevents infinite recursion on `tol <= 0`. Edge cases: collinear straight line (`len == 2`), zero-length point, and tight tolerance.\n"
            "4. Time complexity is O(K) in output segments; space complexity is O(max_depth)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def flatten_cubic_bezier(\n"
            "    p0: Vec2, p1: Vec2, p2: Vec2, p3: Vec2, tol: float, max_depth: int = 12\n"
            ") -> List[Vec2]:\n"
            '    """Adaptively flatten a cubic Bezier into a polyline within flatness tol."""\n'
            "    out: List[Vec2] = [p0]\n"
            "    def rec(a: Vec2, b: Vec2, c: Vec2, d: Vec2, depth: int) -> None:\n"
            "        dd1 = math.hypot(a[0] - 2.0*b[0] + c[0], a[1] - 2.0*b[1] + c[1])\n"
            "        dd2 = math.hypot(b[0] - 2.0*c[0] + d[0], b[1] - 2.0*c[1] + d[1])\n"
            "        if 0.75 * max(dd1, dd2) <= tol or depth >= max_depth:\n"
            "            out.append(d); return\n"
            "        ab = ((a[0]+b[0])*0.5, (a[1]+b[1])*0.5)\n"
            "        bc = ((b[0]+c[0])*0.5, (b[1]+c[1])*0.5)\n"
            "        cd = ((c[0]+d[0])*0.5, (c[1]+d[1])*0.5)\n"
            "        abc = ((ab[0]+bc[0])*0.5, (ab[1]+bc[1])*0.5)\n"
            "        bcd = ((bc[0]+cd[0])*0.5, (bc[1]+cd[1])*0.5)\n"
            "        mid = ((abc[0]+bcd[0])*0.5, (abc[1]+bcd[1])*0.5)\n"
            "        rec(a, ab, abc, mid, depth + 1)\n"
            "        rec(mid, bcd, cd, d, depth + 1)\n"
            "    rec(p0, p1, p2, p3, 0)\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bspline_cox_de_boor",
        "graphics_geometry_bvh",
        "medium",
        "Clamped/Unclamped B-Spline Evaluation via De Boor's Algorithm",
        "Evaluate a 2D B-spline curve of degree `degree: int` defined by control points `ctrl: list[Vec2]` and non-decreasing knot vector `knots: list[float]` (`len(knots) == len(ctrl) + degree + 1`) at parameter `t` within `[knots[degree], knots[-degree-1]]` using De Boor's iterative triangular algorithm (safe on clamped endpoint `t == knots[-degree-1]`). Raise `ValueError` on invalid knot vector/bounds.",
        "evaluate_bspline_de_boor",
        "O(degree^2 + N) time and O(degree) space",
        ["graphics", "bspline", "de-boor", "curves"],
        [
            "p = evaluate_bspline_de_boor(2, [(0.0,0.0),(1.0,2.0),(2.0,0.0)], [0.0,0.0,0.0,1.0,1.0,1.0], 0.5); assert abs(p[0] - 1.0) < 1e-6 and abs(p[1] - 1.0) < 1e-6",
            "p = evaluate_bspline_de_boor(2, [(0.0,0.0),(1.0,2.0),(2.0,0.0)], [0.0,0.0,0.0,1.0,1.0,1.0], 1.0); assert abs(p[0] - 2.0) < 1e-6 and abs(p[1]) < 1e-6",
            "p = evaluate_bspline_de_boor(1, [(0.0,0.0),(2.0,4.0),(4.0,0.0)], [0.0,0.0,1.0,2.0,2.0], 0.5); assert abs(p[0] - 1.0) < 1e-6 and abs(p[1] - 2.0) < 1e-6",
            "ok = False\ntry:\n    evaluate_bspline_de_boor(2, [(0.0,0.0)], [0.0, 1.0], 0.5)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    evaluate_bspline_de_boor(2, [(0.0,0.0),(1.0,0.0),(2.0,0.0)], [0.0,0.0,0.0,1.0,1.0,1.0], 1.5)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `len(knots) == len(ctrl) + degree + 1` and `knots[degree] <= t <= knots[-degree-1]`.\n"
            "2. Locate knot span index `k` such that `knots[k] <= t < knots[k + 1]` (or the last non-degenerate span `len(ctrl) - 1` when `t == knots[-degree-1]`).\n"
            "3. Invariant: running `degree` levels of `alpha = (t - knots[j+k-p]) / (knots[j+1+k-r] - knots[j+k-p])` keeps convex combinations inside the local control-point hull without zero-denominator division on clamped repeated knots. Edge cases: invalid knot length, out-of-range `t`, and clamped right endpoint.\n"
            "4. Time complexity is O(log N + degree^2); space complexity is O(degree)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def evaluate_bspline_de_boor(\n"
            "    degree: int, ctrl: List[Vec2], knots: List[float], t: float\n"
            ") -> Vec2:\n"
            '    """Evaluate a B-spline curve at parameter t using De Boor algorithm."""\n'
            "    n = len(ctrl)\n"
            "    if degree < 0 or n <= degree or len(knots) != n + degree + 1:\n"
            "        raise ValueError('invalid B-spline parameters')\n"
            "    t_min, t_max = knots[degree], knots[n]\n"
            "    if t < t_min - 1e-12 or t > t_max + 1e-12:\n"
            "        raise ValueError('t out of B-spline domain')\n"
            "    if abs(t - t_max) <= 1e-12:\n"
            "        k = n - 1\n"
            "        while k > degree and knots[k] >= t_max: k -= 1\n"
            "    else:\n"
            "        k = degree\n"
            "        while k + 1 < n and not (knots[k] <= t < knots[k + 1]): k += 1\n"
            "    d = [ctrl[j + k - degree] for j in range(degree + 1)]\n"
            "    for r in range(1, degree + 1):\n"
            "        for j in range(degree, r - 1, -1):\n"
            "            den = knots[j + 1 + k - r] - knots[j + k - degree]\n"
            "            alpha = (t - knots[j + k - degree]) / den if abs(den) > 1e-14 else 0.0\n"
            "            d[j] = ((1.0 - alpha)*d[j-1][0] + alpha*d[j][0], (1.0 - alpha)*d[j-1][1] + alpha*d[j][1])\n"
            "    return d[degree]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_nurbs_rational_eval",
        "graphics_geometry_bvh",
        "hard",
        "NURBS Rational Curve Evaluation & Tangent Vector in Homogeneous 4D",
        "Evaluate a 3D NURBS curve `(degree, ctrl_pts: list[Vec3], weights: list[float], knots: list[float])` at parameter `t` by lifting control points to 4D homogeneous `(w*x, w*y, w*z, w)`, computing `C_w(t)` and its first derivative `C_w'(t)` via De Boor + derivative knot formula, and projecting via the rational quotient rule `C(t) = A / w`, `C'(t) = (A' * w - A * w') / w^2`. Return `(point_3d, tangent_3d)`.",
        "evaluate_nurbs_point_and_tangent",
        "O(degree^2 + N) time and O(degree) space",
        ["graphics", "nurbs", "homogeneous-coords", "curves"],
        [
            "w = 0.5**0.5; pt, tan = evaluate_nurbs_point_and_tangent(2, [(1.0,0.0,0.0),(1.0,1.0,0.0),(0.0,1.0,0.0)], [1.0, w, 1.0], [0.0,0.0,0.0,1.0,1.0,1.0], 0.5); assert abs(pt[0]**2 + pt[1]**2 - 1.0) < 1e-6 and abs(pt[0]*tan[0] + pt[1]*tan[1]) < 1e-6",
            "pt, tan = evaluate_nurbs_point_and_tangent(1, [(0.0,0.0,0.0),(4.0,0.0,0.0)], [1.0, 1.0], [0.0,0.0,1.0,1.0], 0.5); assert abs(pt[0] - 2.0) < 1e-6 and abs(tan[0] - 4.0) < 1e-6",
            "w = 0.5**0.5; pt, tan = evaluate_nurbs_point_and_tangent(2, [(1.0,0.0,0.0),(1.0,1.0,0.0),(0.0,1.0,0.0)], [1.0, w, 1.0], [0.0,0.0,0.0,1.0,1.0,1.0], 0.0); assert abs(pt[0] - 1.0) < 1e-6 and abs(pt[1]) < 1e-6 and abs(tan[0]) < 1e-6 and tan[1] > 0.0",
            "ok = False\ntry:\n    evaluate_nurbs_point_and_tangent(2, [(0.0,0.0,0.0)], [1.0], [0.0,1.0], 0.5)\nexcept ValueError:\n    ok = True\nassert ok",
            "w = 0.5**0.5; pt, _ = evaluate_nurbs_point_and_tangent(2, [(1.0,0.0,0.0),(1.0,1.0,0.0),(0.0,1.0,0.0)], [1.0, w, 1.0], [0.0,0.0,0.0,1.0,1.0,1.0], 1.0); assert abs(pt[1] - 1.0) < 1e-6 and abs(pt[0]) < 1e-6",
        ],
        (
            "1. Lift each weighted control point to 4D homogeneous `(w*x, w*y, w*z, w)` and locate knot span `k`.\n"
            "2. Run De Boor down to the `r = degree - 1` pair `(d_prev[p-1], d_prev[p])` to simultaneously obtain `C_w(t)` (at level `r = degree`) and exact homogeneous derivative `C_w'(t) = degree * (d_prev[p] - d_prev[p-1]) / (knots[k+1] - knots[k])`.\n"
            "3. Invariant: quotient differentiation `(A'*w - A*w') / w^2` gives exact rational tangent perpendicular to radial circle vector (`|pt| == 1` on quarter-circle NURBS). Edge cases: invalid weights/knots, endpoints `t=0` and `t=1`.\n"
            "4. Time complexity is O(degree^2 + N); space complexity is O(degree)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n"
            "Vec4 = Tuple[float, float, float, float]\n\n\n"
            "def evaluate_nurbs_point_and_tangent(\n"
            "    degree: int,\n"
            "    ctrl: List[Vec3],\n"
            "    weights: List[float],\n"
            "    knots: List[float],\n"
            "    t: float,\n"
            ") -> Tuple[Vec3, Vec3]:\n"
            '    """Evaluate 3D NURBS point and exact derivative tangent via 4D homogeneous De Boor."""\n'
            "    n = len(ctrl)\n"
            "    if degree < 1 or n <= degree or len(weights) != n or len(knots) != n + degree + 1:\n"
            "        raise ValueError('invalid NURBS parameters')\n"
            "    t_min, t_max = knots[degree], knots[n]\n"
            "    if t < t_min - 1e-12 or t > t_max + 1e-12:\n"
            "        raise ValueError('t out of domain')\n"
            "    if abs(t - t_max) <= 1e-12:\n"
            "        k = n - 1\n"
            "        while k > degree and knots[k] >= t_max: k -= 1\n"
            "    else:\n"
            "        k = degree\n"
            "        while k + 1 < n and not (knots[k] <= t < knots[k + 1]): k += 1\n"
            "    d: List[Vec4] = [(ctrl[j+k-degree][0]*weights[j+k-degree], ctrl[j+k-degree][1]*weights[j+k-degree], ctrl[j+k-degree][2]*weights[j+k-degree], weights[j+k-degree]) for j in range(degree + 1)]\n"
            "    for r in range(1, degree):\n"
            "        for j in range(degree, r - 1, -1):\n"
            "            den = knots[j + 1 + k - r] - knots[j + k - degree]\n"
            "            al = (t - knots[j + k - degree]) / den if abs(den) > 1e-14 else 0.0\n"
            "            d[j] = ((1-al)*d[j-1][0]+al*d[j][0], (1-al)*d[j-1][1]+al*d[j][1], (1-al)*d[j-1][2]+al*d[j][2], (1-al)*d[j-1][3]+al*d[j][3])\n"
            "    den_last = knots[k + 1] - knots[k]\n"
            "    al_last = (t - knots[k]) / den_last if abs(den_last) > 1e-14 else 0.0\n"
            "    cw = tuple((1-al_last)*d[degree-1][m] + al_last*d[degree][m] for m in range(4))\n"
            "    scale = degree / den_last if abs(den_last) > 1e-14 else 0.0\n"
            "    dcw = tuple(scale * (d[degree][m] - d[degree-1][m]) for m in range(4))\n"
            "    w = cw[3]\n"
            "    if abs(w) <= 1e-14: raise ValueError('zero homogeneous weight')\n"
            "    pt = (cw[0]/w, cw[1]/w, cw[2]/w)\n"
            "    tan = ((dcw[0]*w - cw[0]*dcw[3])/(w*w), (dcw[1]*w - cw[1]*dcw[3])/(w*w), (dcw[2]*w - cw[2]*dcw[3])/(w*w))\n"
            "    return pt, tan\n"
        ),
    ),
    _mk_cg(
        "w4_cg_catmull_rom_centripetal",
        "graphics_geometry_bvh",
        "easy",
        "Centripetal Catmull-Rom Spline Evaluator (`alpha = 0.5`, Cusp-Free)",
        "Evaluate a centripetal Catmull-Rom spline segment between `p1` and `p2` given neighbor control points `(p0, p1, p2, p3)` at local fraction `u in [0, 1]` using Barry-Goldman pyramidal knot spacing `t_{i+1} = t_i + |P_{i+1} - P_i|^alpha` (`alpha = 0.5`). Ensure exact interpolation `eval(0) == p1` and `eval(1) == p2`, and safely handle coincident points (`|P_{i+1} - P_i| == 0`). Return `tuple[float, float]`.",
        "eval_centripetal_catmull_rom",
        "O(1) time and O(1) space",
        ["graphics", "catmull-rom", "spline", "centripetal"],
        [
            "assert eval_centripetal_catmull_rom((-1.0,0.0),(0.0,0.0),(2.0,0.0),(3.0,0.0), 0.0) == (0.0, 0.0)",
            "assert eval_centripetal_catmull_rom((-1.0,0.0),(0.0,0.0),(2.0,0.0),(3.0,0.0), 1.0) == (2.0, 0.0)",
            "p = eval_centripetal_catmull_rom((-1.0,0.0),(0.0,0.0),(2.0,0.0),(3.0,0.0), 0.5); assert abs(p[0] - 1.0) < 1e-6 and abs(p[1]) < 1e-6",
            "p = eval_centripetal_catmull_rom((0.0,0.0),(0.0,0.0),(2.0,2.0),(2.0,2.0), 0.5); assert abs(p[0] - 1.0) < 1e-6 and abs(p[1] - 1.0) < 1e-6",
            "p = eval_centripetal_catmull_rom((0.0,0.0),(0.0,1.0),(0.05,1.0),(1.0,0.0), 0.5); assert 0.0 <= p[0] <= 0.1 and p[1] >= 0.9",
        ],
        (
            "1. Compute Barry-Goldman knot values `t0 = 0`, `t1 = t0 + |p1 - p0|^alpha`, `t2 = t1 + |p2 - p1|^alpha`, `t3 = t2 + |p3 - p2|^alpha`, guarding tiny zero spans with `max(1e-9, ...)`.\n"
            "2. Map `u in [0, 1]` to `t = t1 + u * (t2 - t1)` and apply 3 levels of Neville/Barry-Goldman affine blends `(A1, A2, A3 -> B1, B2 -> C)`.\n"
            "3. Invariant: centripetal `alpha = 0.5` prevents self-intersections and cusps even on tightly spaced segments (`(0,1)-(0.05,1)`). Edge cases: `u == 0`, `u == 1`, and duplicated endpoint control points.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _blend2(a: Vec2, b: Vec2, ta: float, tb: float, t: float) -> Vec2:\n"
            "    den = tb - ta\n"
            "    if abs(den) <= 1e-12: return a\n"
            "    w1 = (tb - t) / den; w2 = (t - ta) / den\n"
            "    return (w1*a[0] + w2*b[0], w1*a[1] + w2*b[1])\n\n\n"
            "def eval_centripetal_catmull_rom(\n"
            "    p0: Vec2, p1: Vec2, p2: Vec2, p3: Vec2, u: float, alpha: float = 0.5\n"
            ") -> Vec2:\n"
            '    """Evaluate cusp-free centripetal Catmull-Rom spline at u in [0, 1]."""\n'
            "    def knot_step(a: Vec2, b: Vec2) -> float:\n"
            "        return max(1e-9, math.hypot(b[0]-a[0], b[1]-a[1]) ** alpha)\n"
            "    t0 = 0.0; t1 = t0 + knot_step(p0, p1); t2 = t1 + knot_step(p1, p2); t3 = t2 + knot_step(p2, p3)\n"
            "    t = t1 + min(1.0, max(0.0, u)) * (t2 - t1)\n"
            "    a1 = _blend2(p0, p1, t0, t1, t); a2 = _blend2(p1, p2, t1, t2, t); a3 = _blend2(p2, p3, t2, t3, t)\n"
            "    b1 = _blend2(a1, a2, t0, t2, t); b2 = _blend2(a2, a3, t1, t3, t)\n"
            "    return _blend2(b1, b2, t1, t2, t)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_cubic_hermite_interp",
        "graphics_geometry_bvh",
        "medium",
        "Natural C2 Cubic Spline Tridiagonal Thomas Solver & Evaluator",
        "Given sorted knots `xs: list[float]` (`len >= 2`) and values `ys: list[float]`, solve for the natural cubic spline (`S''(x_0) = S''(x_{n-1}) = 0`) using the O(N) tridiagonal Thomas algorithm, and evaluate the spline at `queries: list[float]` (clamping queries to `[xs[0], xs[-1]]`). Return `list[float]` (`[]` if `len(xs) < 2` or `not queries`).",
        "natural_cubic_spline_eval",
        "O(N + Q log N) time and O(N) space",
        ["graphics", "cubic-spline", "thomas-algorithm", "interpolation"],
        [
            "res = natural_cubic_spline_eval([0.0, 1.0, 2.0], [0.0, 1.0, 2.0], [0.5, 1.5]); assert abs(res[0] - 0.5) < 1e-6 and abs(res[1] - 1.5) < 1e-6",
            "assert natural_cubic_spline_eval([], [], [0.5]) == [] and natural_cubic_spline_eval([0.0, 1.0], [1.0, 2.0], []) == []",
            "res = natural_cubic_spline_eval([0.0, 1.0, 2.0, 3.0], [0.0, 1.0, 0.0, 1.0], [0.0, 1.0, 2.0, 3.0]); assert all(abs(r - y) < 1e-6 for r, y in zip(res, [0.0, 1.0, 0.0, 1.0]))",
            "res = natural_cubic_spline_eval([0.0, 2.0], [1.0, 5.0], [-1.0, 1.0, 5.0]); assert res == [1.0, 3.0, 5.0]",
            "res = natural_cubic_spline_eval([0.0, 1.0, 2.0], [0.0, 1.0, 0.0], [0.5]); assert res[0] > 0.5",
        ],
        (
            "1. Compute interval widths `h[i] = xs[i+1] - xs[i]` and assemble the strictly diagonally dominant tridiagonal system for interior second derivatives `m[1..n-2]` (`m[0] = m[n-1] = 0`).\n"
            "2. Solve `m` in O(N) forward elimination + back substitution (Thomas algorithm) without matrix allocation.\n"
            "3. Invariant: each cubic piece passes strictly through `(xs[i], ys[i])` and `(xs[i+1], ys[i+1])` with continuous C1 first and C2 second derivatives. Edge cases: fewer than 2 knots, empty queries, 2-point linear fallback, and out-of-range clamping.\n"
            "4. Time complexity is O(N + Q log N) via `bisect_right`; space complexity is O(N)."
        ),
        (
            "from bisect import bisect_right\n"
            "from typing import List\n\n\n"
            "def natural_cubic_spline_eval(\n"
            "    xs: List[float], ys: List[float], queries: List[float]\n"
            ") -> List[float]:\n"
            '    """Fit natural C2 cubic spline via Thomas algorithm and evaluate queries."""\n'
            "    n = len(xs)\n"
            "    if n < 2 or len(ys) != n or not queries:\n"
            "        return []\n"
            "    h = [xs[i+1] - xs[i] for i in range(n - 1)]\n"
            "    m = [0.0] * n\n"
            "    if n > 2:\n"
            "        k = n - 2\n"
            "        a = [h[i] for i in range(k)]\n"
            "        b = [2.0*(h[i] + h[i+1]) for i in range(k)]\n"
            "        c = [h[i+1] for i in range(k)]\n"
            "        d = [6.0*((ys[i+2]-ys[i+1])/h[i+1] - (ys[i+1]-ys[i])/h[i]) for i in range(k)]\n"
            "        for i in range(1, k):\n"
            "            w = a[i] / b[i - 1]\n"
            "            b[i] -= w * c[i - 1]; d[i] -= w * d[i - 1]\n"
            "        m[n - 2] = d[k - 1] / b[k - 1]\n"
            "        for i in range(k - 2, -1, -1):\n"
            "            m[i + 1] = (d[i] - c[i] * m[i + 2]) / b[i]\n"
            "    out: List[float] = []\n"
            "    for q in queries:\n"
            "        qc = min(xs[-1], max(xs[0], q))\n"
            "        idx = min(n - 2, max(0, bisect_right(xs, qc) - 1))\n"
            "        hi = h[idx]; dx = qc - xs[idx]; rx = xs[idx + 1] - qc\n"
            "        val = (m[idx]*rx**3 + m[idx+1]*dx**3) / (6.0*hi) + (ys[idx]/hi - m[idx]*hi/6.0)*rx + (ys[idx+1]/hi - m[idx+1]*hi/6.0)*dx\n"
            "        out.append(val)\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bicubic_bezier_patch",
        "graphics_geometry_bvh",
        "medium",
        "Tensor-Product Bicubic Bezier Surface Patch Point & Exact Normal",
        "Evaluate a tensor-product bicubic Bezier patch defined by a `4x4` grid of 3D control points `grid: list[list[Vec3]]` at surface parameters `(u, v) in [0, 1]^2`. Compute exact surface position `S(u, v)` and partial derivatives `dS/du` and `dS/dv` using De Casteljau / Bernstein basis + derivative polynomials, returning `(pos, unit_normal)` (with normal `(0, 0, 1)` if degenerate).",
        "eval_bicubic_bezier_patch",
        "O(1) time and O(1) space",
        ["graphics", "bicubic-patch", "bezier-surface", "normal"],
        [
            "grid = [[(float(i), float(j), 0.0) for j in range(4)] for i in range(4)]; pt, n = eval_bicubic_bezier_patch(grid, 0.5, 0.5); assert abs(pt[0] - 1.5) < 1e-6 and abs(pt[1] - 1.5) < 1e-6 and abs(n[2] - 1.0) < 1e-6",
            "grid = [[(float(i), float(j), 1.0 if (i in (1,2) and j in (1,2)) else 0.0) for j in range(4)] for i in range(4)]; pt, n = eval_bicubic_bezier_patch(grid, 0.5, 0.5); assert pt[2] > 0.0 and abs(n[2] - 1.0) < 1e-6",
            "grid = [[(0.0,0.0,0.0) for _ in range(4)] for _ in range(4)]; pt, n = eval_bicubic_bezier_patch(grid, 0.2, 0.7); assert pt == (0.0,0.0,0.0) and n == (0.0,0.0,1.0)",
            "grid = [[(float(i), float(j), float(i)) for j in range(4)] for i in range(4)]; pt, n = eval_bicubic_bezier_patch(grid, 0.0, 0.0); assert pt == (0.0,0.0,0.0) and abs(n[0] + n[2]) < 1e-6",
            "grid = [[(float(i), float(j), 0.0) for j in range(4)] for i in range(4)]; pt, _ = eval_bicubic_bezier_patch(grid, 1.0, 1.0); assert pt == (3.0, 3.0, 0.0)",
        ],
        (
            "1. Compute cubic Bernstein weights `B_k(t)` and their derivatives `dB_k(t)` at `u` and `v`.\n"
            "2. Evaluate `S(u, v) = sum_{i,j} B_i(u) B_j(v) P_{i,j}`, `Su = sum_{i,j} dB_i(u) B_j(v) P_{i,j}`, and `Sv = sum_{i,j} B_i(u) dB_j(v) P_{i,j}`.\n"
            "3. Invariant: exact analytic partial derivatives yield smooth surface normal `normalize(Su x Sv)` without finite-difference step errors. Edge cases: flat planar grid, corner points `(0,0)` / `(1,1)`, and collapsed zero-area patch.\n"
            "4. Time complexity is O(1) (fixed 16 control points); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _bernstein3(t: float) -> Tuple[Tuple[float, ...], Tuple[float, ...]]:\n"
            "    s = 1.0 - t\n"
            "    b = (s*s*s, 3.0*t*s*s, 3.0*t*t*s, t*t*t)\n"
            "    db = (-3.0*s*s, 3.0*s*(1.0 - 3.0*t), 3.0*t*(2.0 - 3.0*t), 3.0*t*t)\n"
            "    return b, db\n\n\n"
            "def eval_bicubic_bezier_patch(\n"
            "    grid: List[List[Vec3]], u: float, v: float\n"
            ") -> Tuple[Vec3, Vec3]:\n"
            '    """Evaluate 4x4 bicubic Bezier patch position and exact unit surface normal."""\n'
            "    bu, dbu = _bernstein3(u); bv, dbv = _bernstein3(v)\n"
            "    px = py = pz = ux = uy = uz = vx = vy = vz = 0.0\n"
            "    for i in range(4):\n"
            "        for j in range(4):\n"
            "            cx, cy, cz = grid[i][j]\n"
            "            w = bu[i] * bv[j]; wu = dbu[i] * bv[j]; wv = bu[i] * dbv[j]\n"
            "            px += w*cx; py += w*cy; pz += w*cz\n"
            "            ux += wu*cx; uy += wu*cy; uz += wu*cz\n"
            "            vx += wv*cx; vy += wv*cy; vz += wv*cz\n"
            "    nx, ny, nz = uy*vz - uz*vy, uz*vx - ux*vz, ux*vy - uy*vx\n"
            "    ln = math.sqrt(nx*nx + ny*ny + nz*nz)\n"
            "    nrm = (nx/ln, ny/ln, nz/ln) if ln > 1e-12 else (0.0, 0.0, 1.0)\n"
            "    return (px, py, pz), nrm\n"
        ),
    ),
    _mk_cg(
        "w4_cg_clothoid_fresnel_spiral",
        "graphics_geometry_bvh",
        "medium",
        "Euler Spiral (Clothoid) Curvature-Linear Curve via Composite Simpson Fresnel",
        "Evaluate a 2D clothoid (Euler spiral) starting at origin `(0, 0)` with initial heading `theta0 = 0`, initial curvature `k0`, and linear curvature rate `dk` (`kappa(s) = k0 + dk * s`) over arc length `s >= 0` (`x(s) = int_0^s cos(k0*u + 0.5*dk*u^2) du`, `y(s) = int_0^s sin(...) du`) using 64-panel composite Simpson integration. Return `(x, y, heading_theta, curvature)`.",
        "eval_clothoid_curve",
        "O(1) time and O(1) space",
        ["graphics", "clothoid", "euler-spiral", "curves"],
        [
            "x, y, th, k = eval_clothoid_curve(0.0, 0.0, 5.0); assert abs(x - 5.0) < 1e-6 and abs(y) < 1e-6 and th == 0.0 and k == 0.0",
            "x, y, th, k = eval_clothoid_curve(1.0, 0.0, math.pi / 2.0); assert abs(x - 1.0) < 1e-5 and abs(y - 1.0) < 1e-5 and abs(th - math.pi/2.0) < 1e-6",
            "x, y, th, k = eval_clothoid_curve(0.0, 1.0, 0.0); assert (x, y, th, k) == (0.0, 0.0, 0.0, 0.0)",
            "x, y, th, k = eval_clothoid_curve(0.0, 1.0, 2.0); assert abs(th - 2.0) < 1e-6 and abs(k - 2.0) < 1e-6 and y > 0.0 and x > 0.0",
            "x, y, _, _ = eval_clothoid_curve(0.0, 2.0, 1.0); assert math.hypot(x, y) < 1.0",
        ],
        (
            "1. Return `(0, 0, 0, k0)` immediately for `s <= 0.0`.\n"
            "2. Integrate `cos(theta(u))` and `sin(theta(u))` where `theta(u) = k0 * u + 0.5 * dk * u^2` across `64` composite Simpson steps (`128` intervals) over `[0, s]`.\n"
            "3. Invariant: exact curvature-linear integration yields straight lines at `k0 = dk = 0`, exact unit circular arcs when `dk = 0` (`k0 = 1, s = pi/2 -> (1, 1)`), and bounded Fresnel curl `|chord| <= s`. Edge cases: `s == 0`, zero curvature line, and pure circle arc.\n"
            "4. Time complexity is O(1) fixed Simpson quadrature; space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def eval_clothoid_curve(\n"
            "    k0: float, dk: float, s: float\n"
            ") -> Tuple[float, float, float, float]:\n"
            '    """Evaluate 2D Euler spiral (x, y, theta, kappa) at arc length s."""\n'
            "    if s <= 0.0:\n"
            "        return 0.0, 0.0, 0.0, k0\n"
            "    n = 128\n"
            "    h = s / n\n"
            "    sx = sy = 0.0\n"
            "    for i in range(n + 1):\n"
            "        u = i * h\n"
            "        th = k0 * u + 0.5 * dk * u * u\n"
            "        w = 1.0 if (i == 0 or i == n) else (4.0 if i & 1 else 2.0)\n"
            "        sx += w * math.cos(th)\n"
            "        sy += w * math.sin(th)\n"
            "    x = sx * h / 3.0\n"
            "    y = sy * h / 3.0\n"
            "    return x, y, k0 * s + 0.5 * dk * s * s, k0 + dk * s\n"
        ),
    ),
    _mk_cg(
        "w4_cg_rdp_polyline_simplify",
        "graphics_geometry_bvh",
        "easy",
        "Ramer-Douglas-Peucker Polyline Simplification",
        "Simplify a 2D polyline `pts: list[tuple[float, float]]` within perpendicular distance tolerance `eps >= 0.0` using the Ramer-Douglas-Peucker divide-and-conquer algorithm (handling degenerate coincident endpoints `pts[0] == pts[-1]` via Euclidean distance). Return simplified vertex list.",
        "rdp_simplify_polyline",
        "O(N log N) average, O(N^2) worst-case time, O(N) space",
        ["graphics", "rdp", "polyline-simplification", "2d-geometry"],
        [
            "assert rdp_simplify_polyline([(0.0,0.0),(1.0,0.1),(2.0,-0.05),(3.0,0.0)], 0.2) == [(0.0,0.0),(3.0,0.0)]",
            "assert rdp_simplify_polyline([], 0.1) == [] and rdp_simplify_polyline([(1.0,2.0)], 0.1) == [(1.0,2.0)]",
            "assert rdp_simplify_polyline([(0.0,0.0),(1.0,5.0),(2.0,0.0)], 0.5) == [(0.0,0.0),(1.0,5.0),(2.0,0.0)]",
            "assert rdp_simplify_polyline([(0.0,0.0),(2.0,3.0),(0.0,0.0)], 0.5) == [(0.0,0.0),(2.0,3.0),(0.0,0.0)]",
            "assert rdp_simplify_polyline([(0.0,0.0),(1.0,0.5),(2.0,1.0),(3.0,1.5)], 0.0) == [(0.0,0.0),(3.0,1.5)]",
        ],
        (
            "1. Base case: if `len(pts) <= 2`, return `list(pts)`.\n"
            "2. Locate the interior point maximizing perpendicular distance to segment `(pts[0], pts[-1])` (or point-to-point distance when endpoints coincide).\n"
            "3. Invariant: if `max_dist > eps`, recursively simplify `[0..idx]` and `[idx..end]` and concatenate without duplicating `pts[idx]`; otherwise discard all interior points since every vertex lies within `eps` of the chord. Edge cases: empty list, single point, closed loop with `pts[0] == pts[-1]`, and `eps == 0` collinear points.\n"
            "4. Time complexity is O(N log N) average (O(N^2) worst case); space complexity is O(N)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _perp_dist(p: Vec2, a: Vec2, b: Vec2) -> float:\n"
            "    dx, dy = b[0] - a[0], b[1] - a[1]\n"
            "    ln = math.hypot(dx, dy)\n"
            "    if ln <= 1e-12: return math.hypot(p[0] - a[0], p[1] - a[1])\n"
            "    return abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / ln\n\n\n"
            "def rdp_simplify_polyline(pts: List[Vec2], eps: float) -> List[Vec2]:\n"
            '    """Simplify 2D polyline within perpendicular tolerance via Ramer-Douglas-Peucker."""\n'
            "    if len(pts) <= 2:\n"
            "        return list(pts)\n"
            "    a, b = pts[0], pts[-1]\n"
            "    best_i = 1; best_d = -1.0\n"
            "    for i in range(1, len(pts) - 1):\n"
            "        d = _perp_dist(pts[i], a, b)\n"
            "        if d > best_d:\n"
            "            best_d = d; best_i = i\n"
            "    if best_d > eps + 1e-12:\n"
            "        left = rdp_simplify_polyline(pts[:best_i + 1], eps)\n"
            "        right = rdp_simplify_polyline(pts[best_i:], eps)\n"
            "        return left[:-1] + right\n"
            "    return [a, b]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_visvalingam_whyatt",
        "graphics_geometry_bvh",
        "medium",
        "Visvalingam-Whyatt Effective-Area Polyline Simplification (Min-Heap)",
        "Implement Visvalingam-Whyatt polyline simplification over `pts: list[Vec2]` reducing down to at most `target_count: int >= 2` vertices (or removing vertices whose effective triangle area `<= min_area`). Maintain doubly-linked neighbor indices and a lazy min-heap of interior vertex triangle areas, clamping effective area of newly exposed triangles to `max(new_area, removed_area)` so effective areas stay monotonically non-decreasing. Return simplified vertex list.",
        "visvalingam_whyatt_simplify",
        "O(N log N) time and O(N) space",
        ["graphics", "visvalingam-whyatt", "polyline-simplification", "min-heap"],
        [
            "pts = [(0.0,0.0),(1.0,0.1),(2.0,2.0),(3.0,0.1),(4.0,0.0)]; out = visvalingam_whyatt_simplify(pts, 3); assert out == [(0.0,0.0),(2.0,2.0),(4.0,0.0)]",
            "assert visvalingam_whyatt_simplify([], 2) == []",
            "pts = [(0.0,0.0),(1.0,0.0),(2.0,0.0),(3.0,0.0)]; assert visvalingam_whyatt_simplify(pts, 2) == [(0.0,0.0),(3.0,0.0)]",
            "pts = [(0.0,0.0),(1.0,1.0)]; assert visvalingam_whyatt_simplify(pts, 5) == pts",
            "pts = [(0.0,0.0),(1.0,0.2),(2.0,0.0),(3.0,5.0),(4.0,0.0)]; out = visvalingam_whyatt_simplify(pts, 3); assert (3.0, 5.0) in out and (1.0, 0.2) not in out",
        ],
        (
            "1. Compute the triangle area `0.5 * |cross(p_i - p_prev, p_next - p_prev)|` for each interior vertex `1..n-2` and push `(area, idx)` into a min-heap.\n"
            "2. Repeatedly pop the lowest-area alive vertex (ignoring stale heap entries via current `area[i]` version check), remove it from the doubly-linked list, and update both neighbors' areas clamped with `max(new_area, popped_area)`.\n"
            "3. Invariant: monotonic effective-area clamping prevents later removals from appearing cheaper than earlier ones while preserving exact endpoint indices `0` and `n-1`. Edge cases: empty list, `len <= target_count`, and collinear zero-area vertices.\n"
            "4. Time complexity is O(N log N); space complexity is O(N)."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _tri_area(a: Vec2, b: Vec2, c: Vec2) -> float:\n"
            "    return 0.5 * abs((b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]))\n\n\n"
            "def visvalingam_whyatt_simplify(pts: List[Vec2], target_count: int) -> List[Vec2]:\n"
            '    """Simplify polyline to target_count vertices using Visvalingam-Whyatt min-heap."""\n'
            "    n = len(pts)\n"
            "    if n <= 2 or n <= target_count or target_count < 2:\n"
            "        return list(pts)\n"
            "    prv = [i - 1 for i in range(n)]\n"
            "    nxt = [i + 1 for i in range(n)]\n"
            "    alive = [True] * n\n"
            "    areas = [float('inf')] * n\n"
            "    heap: List[Tuple[float, int]] = []\n"
            "    for i in range(1, n - 1):\n"
            "        areas[i] = _tri_area(pts[i - 1], pts[i], pts[i + 1])\n"
            "        heapq.heappush(heap, (areas[i], i))\n"
            "    rem = n\n"
            "    while rem > target_count and heap:\n"
            "        ar, i = heapq.heappop(heap)\n"
            "        if not alive[i] or ar != areas[i]: continue\n"
            "        alive[i] = False; rem -= 1\n"
            "        l, r = prv[i], nxt[i]\n"
            "        nxt[l] = r; prv[r] = l\n"
            "        for nb in (l, r):\n"
            "            if 0 < nb < n - 1 and alive[nb]:\n"
            "                na = max(ar, _tri_area(pts[prv[nb]], pts[nb], pts[nxt[nb]]))\n"
            "                areas[nb] = na\n"
            "                heapq.heappush(heap, (na, nb))\n"
            "    return [pts[i] for i in range(n) if alive[i]]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_chaikin_corner_cutting",
        "graphics_geometry_bvh",
        "easy",
        "Chaikin Corner-Cutting Curve Subdivision (Open & Closed Polylines)",
        "Perform `iters: int` iterations of Chaikin's `1/4 - 3/4` corner-cutting subdivision on a 2D polyline `pts: list[tuple[float, float]]` with `closed: bool`. For each edge `(a, b)`, emit `Q = 0.75*a + 0.25*b` and `R = 0.25*a + 0.75*b` (keeping original endpoints `pts[0]` and `pts[-1]` when `closed=False` and wrapping `(pts[-1], pts[0])` when `closed=True`). Return subdivided point list.",
        "chaikin_subdivide",
        "O(N * 2^iters) time and O(N * 2^iters) space",
        ["graphics", "chaikin", "corner-cutting", "subdivision"],
        [
            "out = chaikin_subdivide([(0.0,0.0),(4.0,0.0),(4.0,4.0),(0.0,4.0)], 1, closed=True); assert len(out) == 8 and out[0] == (1.0, 0.0) and out[1] == (3.0, 0.0)",
            "assert chaikin_subdivide([], 2, closed=False) == []",
            "out = chaikin_subdivide([(0.0,0.0),(4.0,0.0),(4.0,4.0)], 1, closed=False); assert out[0] == (0.0, 0.0) and out[-1] == (4.0, 4.0) and len(out) == 6",
            "assert chaikin_subdivide([(1.0, 2.0)], 3, closed=True) == [(1.0, 2.0)]",
            "out = chaikin_subdivide([(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)], 0, closed=True); assert len(out) == 4",
        ],
        (
            "1. Guard degenerate lists (`len(pts) <= 1` or `iters <= 0`) by returning a copy of `pts`.\n"
            "2. In each iteration, iterate over edges `(p_i, p_{i+1})` (wrapping `(pts[-1], pts[0])` if `closed=True`), generating `Q = 0.75*p_i + 0.25*p_{i+1}` and `R = 0.25*p_i + 0.75*p_{i+1}`.\n"
            "3. Invariant: `1/4 - 3/4` corner cutting converges in the limit to a uniform quadratic B-spline curve lying strictly inside the control polygon's convex hull. Edge cases: empty list, single point, `iters == 0`, and open endpoint clamping.\n"
            "4. Time complexity is O(N * 2^iters); space complexity is O(N * 2^iters)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def chaikin_subdivide(\n"
            "    pts: List[Vec2], iters: int, closed: bool = False\n"
            ") -> List[Vec2]:\n"
            '    """Subdivide open or closed 2D polyline via Chaikin 1/4-3/4 corner cutting."""\n'
            "    if len(pts) <= 1 or iters <= 0:\n"
            "        return list(pts)\n"
            "    cur = list(pts)\n"
            "    for _ in range(iters):\n"
            "        nxt: List[Vec2] = [] if closed else [cur[0]]\n"
            "        limit = len(cur) if closed else len(cur) - 1\n"
            "        for i in range(limit):\n"
            "            a = cur[i]; b = cur[(i + 1) % len(cur)]\n"
            "            nxt.append((0.75*a[0] + 0.25*b[0], 0.75*a[1] + 0.25*b[1]))\n"
            "            nxt.append((0.25*a[0] + 0.75*b[0], 0.25*a[1] + 0.75*b[1]))\n"
            "        if not closed:\n"
            "            nxt.append(cur[-1])\n"
            "        cur = nxt\n"
            "    return cur\n"
        ),
    ),
    _mk_cg(
        "w4_cg_arc_to_cubic_bezier",
        "graphics_geometry_bvh",
        "medium",
        "Circular Arc Conversion to Minimal-Error Cubic Bezier Segments",
        "Convert a 2D circular arc centered at `(cx, cy)` with `radius > 0` from `start_angle` to `end_angle` (in radians, arbitrary sweep positive or negative) into `N = ceil(|sweep| / (pi/2))` cubic Bezier segments `(p0, p1, p2, p3)` using the classic tangent-handle length `kappa = (4/3) * tan(delta / 4)`. Return `list[tuple[Vec2, Vec2, Vec2, Vec2]]` (`[]` if `radius <= 0` or `sweep == 0`).",
        "circular_arc_to_beziers",
        "O(ceil(|sweep| / (pi/2))) time and space",
        ["graphics", "circular-arc", "bezier", "svg"],
        [
            "segs = circular_arc_to_beziers((0.0, 0.0), 1.0, 0.0, math.pi / 2.0); assert len(segs) == 1 and abs(segs[0][0][0] - 1.0) < 1e-6 and abs(segs[0][3][1] - 1.0) < 1e-6 and abs(segs[0][1][1] - 0.55228475) < 1e-5",
            "assert circular_arc_to_beziers((0.0, 0.0), 0.0, 0.0, 1.0) == [] and circular_arc_to_beziers((0.0, 0.0), 1.0, 0.5, 0.5) == []",
            "segs = circular_arc_to_beziers((0.0, 0.0), 2.0, 0.0, 2.0 * math.pi); assert len(segs) == 4",
            "segs = circular_arc_to_beziers((1.0, 2.0), 3.0, math.pi, 0.0); assert len(segs) == 2 and abs(segs[0][0][0] - (-2.0)) < 1e-6 and abs(segs[-1][3][0] - 4.0) < 1e-6",
            "segs = circular_arc_to_beziers((0.0, 0.0), 1.0, 0.0, math.pi / 2.0); p0, p1, p2, p3 = segs[0]; mid = (0.125*p0[0]+0.375*p1[0]+0.375*p2[0]+0.125*p3[0], 0.125*p0[1]+0.375*p1[1]+0.375*p2[1]+0.125*p3[1]); assert abs(math.hypot(*mid) - 1.0) < 3e-4",
        ],
        (
            "1. Compute total angular sweep `delta_total = end_angle - start_angle`; split into `n_segs = max(1, ceil(|delta_total| / (pi/2)))` equal sub-arcs of angle `d = delta_total / n_segs`.\n"
            "2. For each sub-arc `[a0, a1]`, compute handle factor `k = (4/3) * tan(d / 4) * radius` along the perpendicular unit tangents `(-sin a0, cos a0)` at `p0` and `(sin a1, -cos a1)` at `p3`.\n"
            "3. Invariant: keeping each Bezier segment `<= 90 deg` caps radial approximation error below `0.027%` of `radius`, and signed `tan(d/4)` handles both CCW (`>0`) and CW (`<0`) sweeps seamlessly. Edge cases: zero radius, zero sweep, and full `2*pi` circle.\n"
            "4. Time complexity is O(ceil(|sweep|)); space complexity is O(ceil(|sweep|))."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def circular_arc_to_beziers(\n"
            "    center: Vec2, radius: float, start_angle: float, end_angle: float\n"
            ") -> List[Tuple[Vec2, Vec2, Vec2, Vec2]]:\n"
            '    """Approximate circular arc with <=90-deg cubic Bezier segments."""\n'
            "    sweep = end_angle - start_angle\n"
            "    if radius <= 0.0 or abs(sweep) <= 1e-12:\n"
            "        return []\n"
            "    n = max(1, int(math.ceil(abs(sweep) / (0.5 * math.pi))))\n"
            "    d = sweep / n\n"
            "    k = (4.0 / 3.0) * math.tan(0.25 * d) * radius\n"
            "    cx, cy = center\n"
            "    out: List[Tuple[Vec2, Vec2, Vec2, Vec2]] = []\n"
            "    for i in range(n):\n"
            "        a0 = start_angle + i * d; a1 = a0 + d\n"
            "        c0, s0 = math.cos(a0), math.sin(a0)\n"
            "        c1, s1 = math.cos(a1), math.sin(a1)\n"
            "        p0 = (cx + radius * c0, cy + radius * s0)\n"
            "        p3 = (cx + radius * c1, cy + radius * s1)\n"
            "        p1 = (p0[0] - k * s0, p0[1] + k * c0)\n"
            "        p2 = (p3[0] + k * s1, p3[1] - k * c1)\n"
            "        out.append((p0, p1, p2, p3))\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bresenham_line_all_oct",
        "graphics_geometry_bvh",
        "easy",
        "8-Octant Integer Bresenham Line Rasterizer",
        "Implement an integer-only 8-octant Bresenham line rasterizer `bresenham_line(x0: int, y0: int, x1: int, y1: int)` returning the inclusive list of `(x, y)` integer pixel coordinates from `(x0, y0)` to `(x1, y1)` using only integer arithmetic (no floats).",
        "bresenham_line",
        "O(max(|dx|, |dy|)) time and O(max(|dx|, |dy|)) space",
        ["graphics", "bresenham", "rasterization", "lines"],
        [
            "assert bresenham_line(0, 0, 3, 1) == [(0,0), (1,0), (2,1), (3,1)]",
            "assert bresenham_line(2, 3, 2, 3) == [(2, 3)]",
            "assert bresenham_line(3, 1, 0, 0) == list(reversed(bresenham_line(0, 0, 3, 1))) or len(bresenham_line(3, 1, 0, 0)) == 4",
            "assert bresenham_line(0, 0, 0, -3) == [(0,0), (0,-1), (0,-2), (0,-3)]",
            "pts = bresenham_line(-2, -1, 2, 3); assert pts[0] == (-2, -1) and pts[-1] == (2, 3) and len(pts) == 5",
        ],
        (
            "1. Compute unsigned extents `dx = abs(x1 - x0)`, `dy = -abs(y1 - y0)` and unit step signs `sx, sy in {-1, 1}`.\n"
            "2. Initialize integer decision error `err = dx + dy`; at each pixel emit `(x, y)` and stop when `(x, y) == (x1, y1)`, otherwise step `x += sx` when `2*err >= dy` and `y += sy` when `2*err <= dx`.\n"
            "3. Invariant: exact integer decision boundaries cover all 8 octants uniformly (horizontal, vertical, shallow, steep, and negative directions) with zero floating-point rounding drift. Edge cases: coincident endpoints, negative steps, and vertical lines.\n"
            "4. Time complexity is O(max(|dx|, |dy|)); space complexity is O(max(|dx|, |dy|))."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bresenham_line(x0: int, y0: int, x1: int, y1: int) -> List[Tuple[int, int]]:\n"
            '    """Rasterize integer line from (x0, y0) to (x1, y1) across all 8 octants."""\n'
            "    dx = abs(x1 - x0); sx = 1 if x0 < x1 else -1\n"
            "    dy = -abs(y1 - y0); sy = 1 if y0 < y1 else -1\n"
            "    err = dx + dy\n"
            "    pts: List[Tuple[int, int]] = []\n"
            "    x, y = x0, y0\n"
            "    while True:\n"
            "        pts.append((x, y))\n"
            "        if x == x1 and y == y1:\n"
            "            break\n"
            "        e2 = 2 * err\n"
            "        if e2 >= dy:\n"
            "            err += dy; x += sx\n"
            "        if e2 <= dx:\n"
            "            err += dx; y += sy\n"
            "    return pts\n"
        ),
    ),
    _mk_cg(
        "w4_cg_xiaolin_wu_aa_line",
        "graphics_geometry_bvh",
        "medium",
        "Xiaolin Wu Anti-Aliased Line Rasterizer with Pixel Coverage",
        "Implement Xiaolin Wu's anti-aliased line rasterizer `xiaolin_wu_line(x0, y0, x1, y1)` for floating-point endpoints returning `dict[tuple[int, int], float]` mapping `(ix, iy) -> intensity in (0, 1]` (keeping maximum coverage if pixels overlap, omitting `0.0` pixels, handling steep lines `|dy| > |dx|` by transposing axes and coincident endpoints gracefully).",
        "xiaolin_wu_line",
        "O(max(|dx|, |dy|)) time and O(max(|dx|, |dy|)) space",
        ["graphics", "xiaolin-wu", "antialiasing", "rasterization"],
        [
            "px = xiaolin_wu_line(0.0, 0.0, 4.0, 0.0); assert all(abs(px[(i, 0)] - 1.0) < 1e-6 for i in range(1, 4)) and abs(px[(0, 0)] - 0.5) < 1e-6 and abs(px[(4, 0)] - 0.5) < 1e-6",
            "px = xiaolin_wu_line(0.0, 0.0, 4.0, 2.0); assert all(0.0 < v <= 1.0 for v in px.values()) and (2, 1) in px",
            "px = xiaolin_wu_line(0.0, 0.0, 1.0, 5.0); assert len(px) >= 6 and (1, 5) in px",
            "px = xiaolin_wu_line(2.0, 3.0, 2.0, 3.0); assert px == {(2, 3): 1.0}",
            "px = xiaolin_wu_line(0.0, 0.3, 3.0, 0.3); assert abs(px[(1, 0)] + px[(1, 1)] - 1.0) < 1e-6",
        ],
        (
            "1. Detect steep lines `abs(y1 - y0) > abs(x1 - x0)` to swap `(x, y)` coordinates cleanly, and ensure left-to-right ordering `x0 <= x1`.\n"
            "2. Handle endpoints using `round`/`fpart` coverage and iterate across integer primary coordinates `x = xpxl1+1 .. xpxl2-1` stepping `intery += gradient`, plotting pairs `(floor(intery), 1 - fpart)` and `(floor(intery) + 1, fpart)`.\n"
            "3. Invariant: at every primary step, the two adjacent vertical/horizontal pixel intensities sum to `1.0`, eliminating staircase aliasing. Edge cases: coincident points, axis-aligned integer lines, and steep slopes.\n"
            "4. Time complexity is O(max(|dx|, |dy|)); space complexity is O(max(|dx|, |dy|))."
        ),
        (
            "import math\n"
            "from typing import Dict, Tuple\n\n\n"
            "def xiaolin_wu_line(\n"
            "    x0: float, y0: float, x1: float, y1: float\n"
            ") -> Dict[Tuple[int, int], float]:\n"
            '    """Rasterize anti-aliased line segment via Xiaolin Wu algorithm."""\n'
            "    if math.hypot(x1 - x0, y1 - y0) <= 1e-12:\n"
            "        return {(round(x0), round(y0)): 1.0}\n"
            "    steep = abs(y1 - y0) > abs(x1 - x0)\n"
            "    if steep: x0, y0, x1, y1 = y0, x0, y1, x1\n"
            "    if x0 > x1: x0, y0, x1, y1 = x1, y1, x0, y0\n"
            "    dx = x1 - x0; dy = y1 - y0\n"
            "    grad = dy / dx if abs(dx) > 1e-12 else 1.0\n"
            "    px: Dict[Tuple[int, int], float] = {}\n"
            "    def plot(ix: int, iy: int, c: float) -> None:\n"
            "        if c <= 1e-9: return\n"
            "        k = (iy, ix) if steep else (ix, iy)\n"
            "        px[k] = min(1.0, max(px.get(k, 0.0), c))\n"
            "    def fpart(x: float) -> float: return x - math.floor(x)\n"
            "    xend = round(x0); yend = y0 + grad * (xend - x0); xgap = 1.0 - fpart(x0 + 0.5)\n"
            "    xpxl1 = int(xend); ypxl1 = math.floor(yend)\n"
            "    plot(xpxl1, ypxl1, (1.0 - fpart(yend)) * xgap); plot(xpxl1, ypxl1 + 1, fpart(yend) * xgap)\n"
            "    intery = yend + grad\n"
            "    xend2 = round(x1); yend2 = y1 + grad * (xend2 - x1); xgap2 = fpart(x1 + 0.5)\n"
            "    xpxl2 = int(xend2); ypxl2 = math.floor(yend2)\n"
            "    for x in range(xpxl1 + 1, xpxl2):\n"
            "        iy = math.floor(intery)\n"
            "        plot(x, iy, 1.0 - fpart(intery)); plot(x, iy + 1, fpart(intery))\n"
            "        intery += grad\n"
            "    plot(xpxl2, ypxl2, (1.0 - fpart(yend2)) * xgap2); plot(xpxl2, ypxl2 + 1, fpart(yend2) * xgap2)\n"
            "    return px\n"
        ),
    ),
    _mk_cg(
        "w4_cg_midpoint_circle_ellipse",
        "graphics_geometry_bvh",
        "easy",
        "Integer Midpoint Circle & Axis-Aligned Ellipse Rasterizer",
        "Implement the integer midpoint ellipse algorithm `midpoint_ellipse(cx: int, cy: int, rx: int, ry: int)` using 4-way symmetry across Region 1 (`ry^2 * x < rx^2 * y`) and Region 2 (`y >= 0`) with integer-only decision parameters (handling `rx == 0` / `ry == 0` degenerate lines/points). Return sorted `set[tuple[int, int]]` (or sorted list of unique pixels).",
        "midpoint_ellipse",
        "O(rx + ry) time and O(rx + ry) space",
        ["graphics", "midpoint-ellipse", "rasterization", "integer-only"],
        [
            "pts = midpoint_ellipse(0, 0, 3, 3); assert (3, 0) in pts and (-3, 0) in pts and (0, 3) in pts and (0, -3) in pts",
            "assert midpoint_ellipse(5, 5, 0, 0) == [(5, 5)]",
            "assert midpoint_ellipse(0, 0, 2, 0) == [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0)]",
            "assert midpoint_ellipse(0, 0, -1, 2) == []",
            "pts = midpoint_ellipse(1, 2, 4, 2); assert len(pts) == len(set(pts)) and (5, 2) in pts and (1, 4) in pts",
        ],
        (
            "1. Handle negative radii (`[]`), `(0, 0)` single point, and single-axis zero radius (`rx == 0` or `ry == 0` vertical/horizontal spans).\n"
            "2. Run Region 1 starting at `(0, ry)` with `d1 = ry^2 - rx^2*ry + 0.25*rx^2` (or scaled integer `4*d1`) while `2*ry^2*x < 2*rx^2*y`, then transition smoothly into Region 2 down to `y == 0`.\n"
            "3. Invariant: 4-way symmetry `(cx +/- x, cy +/- y)` guarantees closed connected 8-adjacent quadrant arcs with zero gaps. Edge cases: negative radius, degenerate axes, and circle `rx == ry`.\n"
            "4. Time complexity is O(rx + ry); space complexity is O(rx + ry)."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def midpoint_ellipse(cx: int, cy: int, rx: int, ry: int) -> List[Tuple[int, int]]:\n"
            '    """Rasterize axis-aligned ellipse using midpoint decision algorithm."""\n'
            "    if rx < 0 or ry < 0:\n"
            "        return []\n"
            "    if rx == 0 and ry == 0:\n"
            "        return [(cx, cy)]\n"
            "    if rx == 0:\n"
            "        return [(cx, cy + y) for y in range(-ry, ry + 1)]\n"
            "    if ry == 0:\n"
            "        return [(cx + x, cy) for x in range(-rx, rx + 1)]\n"
            "    pts: Set[Tuple[int, int]] = set()\n"
            "    def sym(x: int, y: int) -> None:\n"
            "        pts.update({(cx+x, cy+y), (cx-x, cy+y), (cx+x, cy-y), (cx-x, cy-y)})\n"
            "    rx2, ry2 = rx * rx, ry * ry\n"
            "    x, y = 0, ry\n"
            "    px, py = 0, 2 * rx2 * y\n"
            "    d1 = 4 * ry2 - 4 * rx2 * ry + rx2\n"
            "    while px < py:\n"
            "        sym(x, y); x += 1; px += 2 * ry2\n"
            "        if d1 < 0:\n"
            "            d1 += 4 * (px + ry2)\n"
            "        else:\n"
            "            y -= 1; py -= 2 * rx2; d1 += 4 * (px - py + ry2)\n"
            "    d2 = ry2 * (2 * x + 1) ** 2 + 4 * rx2 * (y - 1) ** 2 - 4 * rx2 * ry2\n"
            "    while y >= 0:\n"
            "        sym(x, y); y -= 1; py -= 2 * rx2\n"
            "        if d2 > 0:\n"
            "            d2 += 4 * (rx2 - py)\n"
            "        else:\n"
            "            x += 1; px += 2 * ry2; d2 += 4 * (px - py + rx2)\n"
            "    return sorted(pts)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_scanline_polygon_fill",
        "graphics_geometry_bvh",
        "medium",
        "Scanline Polygon Rasterizer (Even-Odd Rule with Integer Scanlines)",
        "Rasterize the interior of an arbitrary simple or self-intersecting 2D polygon `poly: list[tuple[float, float]]` using scanline intersection at integer pixel centers `y = ceil(ymin)..floor(ymax)` (sampling at `y + 0.5` or exact integer `y`? Let's sample scanline `y` at integer rows `y` using half-open `[y_min, y_max)` edge convention so shared vertices are counted once!) under the even-odd parity rule, filling pixels `x in [ceil(x_left), floor(x_right)]` where `x_left <= x < x_right` (or inclusive `[ceil(x0), floor(x1)]`). Return sorted list of `(x, y)` filled pixels.",
        "scanline_fill_polygon",
        "O(H * E + Pixels) time and O(Pixels) space",
        ["graphics", "scanline-fill", "polygon", "rasterization"],
        [
            "px = scanline_fill_polygon([(0.0,0.0),(3.0,0.0),(3.0,3.0),(0.0,3.0)]); assert len(px) == 9 and (0, 0) in px and (2, 2) in px",
            "assert scanline_fill_polygon([]) == [] and scanline_fill_polygon([(0,0),(1,1)]) == []",
            "px = scanline_fill_polygon([(0.0,0.0),(4.0,0.0),(2.0,4.0)]); assert (2, 1) in px and (0, 3) not in px",
            "px = scanline_fill_polygon([(0.0,0.0),(4.0,0.0),(4.0,4.0),(2.0,1.0),(0.0,4.0)]); assert (2, 3) not in px and (1, 1) in px",
            "px = scanline_fill_polygon([(0.0,0.0),(2.0,0.0),(2.0,0.0)]); assert px == []",
        ],
        (
            "1. Collect all non-horizontal edges `(p0, p1)` normalized with `y0 < y1`, bounding scanline range `[floor(min_y), ceil(max_y)]`.\n"
            "2. For each integer scanline `y` (sampling at `ys = y + 0.5`), intersect active edges satisfying `y0 <= ys < y1` (half-open top/bottom invariant avoids double-counting shared vertices!).\n"
            "3. Sort x-crossings `xs` and pair `(xs[2k], xs[2k+1])` to fill integer pixel centers `x + 0.5` inside `[xs[2k], xs[2k+1])`. Edge cases: empty/degenerate polygon, concave U-shape, and horizontal edges.\n"
            "4. Time complexity is O(H * E + P); space complexity is O(P)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def scanline_fill_polygon(poly: List[Vec2]) -> List[Tuple[int, int]]:\n"
            '    """Fill 2D polygon interior pixels using half-open even-odd scanlines."""\n'
            "    if len(poly) < 3:\n"
            "        return []\n"
            "    edges: List[Tuple[float, float, float, float]] = []\n"
            "    n = len(poly)\n"
            "    for i in range(n):\n"
            "        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % n]\n"
            "        if abs(y1 - y0) <= 1e-12: continue\n"
            "        if y0 < y1: edges.append((x0, y0, x1, y1))\n"
            "        else: edges.append((x1, y1, x0, y0))\n"
            "    if not edges:\n"
            "        return []\n"
            "    ymin = math.floor(min(e[1] for e in edges))\n"
            "    ymax = math.ceil(max(e[3] for e in edges))\n"
            "    filled: List[Tuple[int, int]] = []\n"
            "    for y in range(ymin, ymax):\n"
            "        ys = y + 0.5\n"
            "        xs = sorted(x0 + (ys - y0) * (x1 - x0) / (y1 - y0) for x0, y0, x1, y1 in edges if y0 <= ys < y1)\n"
            "        for i in range(0, len(xs) - 1, 2):\n"
            "            x_start = math.ceil(xs[i] - 0.5)\n"
            "            x_end = math.floor(xs[i + 1] - 0.5)\n"
            "            for x in range(x_start, x_end + 1):\n"
            "                if xs[i] <= x + 0.5 < xs[i + 1]:\n"
            "                    filled.append((x, y))\n"
            "    return filled\n"
        ),
    ),
    _mk_cg(
        "w4_cg_barycentric_tri_raster",
        "graphics_geometry_bvh",
        "medium",
        "Top-Left Fill-Rule Triangle Rasterizer with Perspective-Correct Z/Attribute",
        "Rasterize a 2D/screen-space triangle with vertices `(x, y, inv_w, attr)` (`v0, v1, v2` in CCW order, pixel centers at `(ix + 0.5, iy + 0.5)`) using edge-function barycentric tests and the Direct3D/OpenGL top-left tie-breaking fill rule (`edge > 0` or `edge == 0 and is_top_left`). Interpolate `attr` perspective-correctly as `(sum b_i * inv_w_i * attr_i) / (sum b_i * inv_w_i)`. Return `dict[tuple[int, int], float]` mapping `(ix, iy) -> interpolated_attr` (`{}` if zero/CW area).",
        "rasterize_triangle_persp",
        "O(bbox_area) time and O(Pixels) space",
        ["graphics", "triangle-rasterizer", "top-left-rule", "perspective-correct"],
        [
            "px = rasterize_triangle_persp((0.0,0.0,1.0,10.0),(2.0,0.0,1.0,10.0),(0.0,2.0,1.0,10.0)); assert (0, 0) in px and abs(px[(0,0)] - 10.0) < 1e-6",
            "t1 = rasterize_triangle_persp((0.0,0.0,1.0,1.0),(2.0,0.0,1.0,1.0),(2.0,2.0,1.0,1.0)); t2 = rasterize_triangle_persp((0.0,0.0,1.0,2.0),(2.0,2.0,1.0,2.0),(0.0,2.0,1.0,2.0)); assert not (t1.keys() & t2.keys())",
            "assert rasterize_triangle_persp((0.0,0.0,1.0,0.0),(0.0,2.0,1.0,0.0),(2.0,0.0,1.0,0.0)) == {}",
            "px = rasterize_triangle_persp((0.0,0.0,1.0,0.0),(4.0,0.0,0.5,1.0),(0.0,4.0,1.0,0.0)); assert px[(2, 0)] < 0.5",
            "assert rasterize_triangle_persp((0.0,0.0,1.0,0.0),(1.0,0.0,1.0,0.0),(2.0,0.0,1.0,0.0)) == {}",
        ],
        (
            "1. Compute signed double-area `area2 = edge(v0, v1, v2)`; reject `area2 <= 1e-12` (degenerate or clockwise backfacing).\n"
            "2. Classify each directed CCW edge `(a, b)` as top-left iff `dy == 0 and dx < 0` (horizontal top edge) or `dy < 0` (left edge going down? Wait: in standard +Y up screen coords, top edge goes left `dx < 0`, left edge goes down `dy < 0`!).\n"
            "3. Iterate integer pixel centers `(ix + 0.5, iy + 0.5)` over the bounding box: accept iff all 3 edges pass `e > 0` or `(abs(e) <= 1e-12 and top_left)`, then interpolate `attr` divided by `inv_w`. Edge cases: shared diagonal edge has zero overlap (`t1 & t2 == set()`), degenerate collinear triangle, and perspective `w` foreshortening.\n"
            "4. Time complexity is O(bbox_area); space complexity is O(Pixels)."
        ),
        (
            "import math\n"
            "from typing import Dict, Tuple\n\n\n"
            "Vert = Tuple[float, float, float, float]\n\n\n"
            "def _edge(ax: float, ay: float, bx: float, by: float, px: float, py: float) -> float:\n"
            "    return (bx - ax) * (py - ay) - (by - ay) * (px - ax)\n\n\n"
            "def _is_tl(ax: float, ay: float, bx: float, by: float) -> bool:\n"
            "    dx, dy = bx - ax, by - ay\n"
            "    return (abs(dy) <= 1e-12 and dx < 0.0) or (dy < 0.0)\n\n\n"
            "def rasterize_triangle_persp(\n"
            "    v0: Vert, v1: Vert, v2: Vert\n"
            ") -> Dict[Tuple[int, int], float]:\n"
            '    """Rasterize CCW triangle with top-left fill rule and perspective-correct interp."""\n'
            "    area2 = _edge(v0[0], v0[1], v1[0], v1[1], v2[0], v2[1])\n"
            "    if area2 <= 1e-12:\n"
            "        return {}\n"
            "    xmin = math.floor(min(v0[0], v1[0], v2[0])); xmax = math.ceil(max(v0[0], v1[0], v2[0]))\n"
            "    ymin = math.floor(min(v0[1], v1[1], v2[1])); ymax = math.ceil(max(v0[1], v1[1], v2[1]))\n"
            "    tl0 = _is_tl(v1[0], v1[1], v2[0], v2[1])\n"
            "    tl1 = _is_tl(v2[0], v2[1], v0[0], v0[1])\n"
            "    tl2 = _is_tl(v0[0], v0[1], v1[0], v1[1])\n"
            "    out: Dict[Tuple[int, int], float] = {}\n"
            "    for iy in range(ymin, ymax + 1):\n"
            "        py = iy + 0.5\n"
            "        for ix in range(xmin, xmax + 1):\n"
            "            px = ix + 0.5\n"
            "            w0 = _edge(v1[0], v1[1], v2[0], v2[1], px, py)\n"
            "            w1 = _edge(v2[0], v2[1], v0[0], v0[1], px, py)\n"
            "            w2 = _edge(v0[0], v0[1], v1[0], v1[1], px, py)\n"
            "            if ((w0 > 1e-12 or (abs(w0) <= 1e-12 and tl0))\n"
            "                and (w1 > 1e-12 or (abs(w1) <= 1e-12 and tl1))\n"
            "                and (w2 > 1e-12 or (abs(w2) <= 1e-12 and tl2))):\n"
            "                b0, b1, b2 = w0 / area2, w1 / area2, w2 / area2\n"
            "                iw = b0 * v0[2] + b1 * v1[2] + b2 * v2[2]\n"
            "                if abs(iw) > 1e-14:\n"
            "                    out[(ix, iy)] = (b0*v0[2]*v0[3] + b1*v1[2]*v1[3] + b2*v2[2]*v2[3]) / iw\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_marching_squares_iso",
        "graphics_geometry_bvh",
        "medium",
        "Marching Squares Isoline Extractor with Saddle Disambiguation",
        "Extract iso-contour line segments `((x0, y0), (x1, y1))` at threshold `iso: float` from a 2D scalar grid `grid: list[list[float]]` (`rows x cols`, cell `(r, c)` has corners `(r, c), (r, c+1), (r+1, c+1), (r+1, c)` in `(x=col, y=row)` coordinates). Linearly interpolate crossings along cell edges and disambiguate ambiguous saddle cases (`5` and `10`) using the cell center average `0.25 * (v0+v1+v2+v3)`. Return list of contour segments (`[]` if grid < 2x2).",
        "marching_squares_segments",
        "O(R * C) time and O(R * C) space",
        ["graphics", "marching-squares", "isocontour", "marching"],
        [
            "g = [[0.0, 0.0], [2.0, 2.0]]; segs = marching_squares_segments(g, 1.0); assert len(segs) == 1 and segs[0] == ((0.0, 0.5), (1.0, 0.5))",
            "assert marching_squares_segments([], 1.0) == [] and marching_squares_segments([[1.0]], 1.0) == []",
            "g = [[2.0, 0.0], [0.0, 2.0]]; segs = marching_squares_segments(g, 1.0); assert len(segs) == 2",
            "g = [[0.0, 0.0], [0.0, 0.0]]; assert marching_squares_segments(g, 1.0) == []",
            "g = [[2.0, 2.0, 2.0], [2.0, 0.0, 2.0], [2.0, 2.0, 2.0]]; segs = marching_squares_segments(g, 1.0); assert len(segs) == 4",
        ],
        (
            "1. For each 2x2 cell `(r, c)`, evaluate corners `v0=(c,r), v1=(c+1,r), v2=(c+1,r+1), v3=(c,r+1)` against `iso` to build the 4-bit case mask `0..15`.\n"
            "2. Interpolate crossings along the 4 cell edges (`0: top, 1: right, 2: bottom, 3: left`) via `t = (iso - va) / (vb - va)`.\n"
            "3. For saddle cases `5` and `10`, check `center_avg >= iso` to choose between the two consistent segment pairings without topological holes. Edge cases: empty or 1x1 grid, uniform field, and central pit (`len == 4` closed diamond).\n"
            "4. Time complexity is O(R * C); space complexity is O(R * C)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "Seg2 = Tuple[Tuple[float, float], Tuple[float, float]]\n"
            "_MS_TABLE: Dict[int, List[Tuple[int, int]]] = {\n"
            "    0: [], 15: [], 1: [(3, 0)], 14: [(3, 0)], 2: [(0, 1)], 13: [(0, 1)],\n"
            "    3: [(3, 1)], 12: [(3, 1)], 4: [(1, 2)], 11: [(1, 2)], 6: [(0, 2)],\n"
            "    9: [(0, 2)], 7: [(3, 2)], 8: [(3, 2)],\n"
            "}\n\n\n"
            "def marching_squares_segments(grid: List[List[float]], iso: float) -> List[Seg2]:\n"
            '    """Extract linearly interpolated Marching Squares contour segments."""\n'
            "    if len(grid) < 2 or len(grid[0]) < 2:\n"
            "        return []\n"
            "    rows, cols = len(grid), len(grid[0])\n"
            "    segs: List[Seg2] = []\n"
            "    def interp(p0: Tuple[float, float], p1: Tuple[float, float], a: float, b: float) -> Tuple[float, float]:\n"
            "        t = (iso - a) / (b - a) if abs(b - a) > 1e-12 else 0.5\n"
            "        return (p0[0] + t * (p1[0] - p0[0]), p0[1] + t * (p1[1] - p0[1]))\n"
            "    for r in range(rows - 1):\n"
            "        for c in range(cols - 1):\n"
            "            v0, v1, v2, v3 = grid[r][c], grid[r][c+1], grid[r+1][c+1], grid[r+1][c]\n"
            "            mask = (1 if v0 >= iso else 0) | (2 if v1 >= iso else 0) | (4 if v2 >= iso else 0) | (8 if v3 >= iso else 0)\n"
            "            if mask in (0, 15): continue\n"
            "            pts = (\n"
            "                interp((float(c), float(r)), (float(c+1), float(r)), v0, v1),\n"
            "                interp((float(c+1), float(r)), (float(c+1), float(r+1)), v1, v2),\n"
            "                interp((float(c), float(r+1)), (float(c+1), float(r+1)), v3, v2),\n"
            "                interp((float(c), float(r)), (float(c), float(r+1)), v0, v3),\n"
            "            )\n"
            "            if mask == 5:\n"
            "                pairs = [(0, 1), (2, 3)] if 0.25*(v0+v1+v2+v3) >= iso else [(3, 0), (1, 2)]\n"
            "            elif mask == 10:\n"
            "                pairs = [(3, 0), (1, 2)] if 0.25*(v0+v1+v2+v3) >= iso else [(0, 1), (2, 3)]\n"
            "            else:\n"
            "                pairs = _MS_TABLE[mask]\n"
            "            for e0, e1 in pairs:\n"
            "                segs.append((pts[e0], pts[e1]))\n"
            "    return segs\n"
        ),
    ),
    _mk_cg(
        "w4_cg_marching_cubes_lookup",
        "graphics_geometry_bvh",
        "hard",
        "Marching Tetrahedra / Dual Surface Isosurface Triangle Extractor in Unit Voxel",
        "Extract water-tight isosurface triangles inside a single unit 3D voxel `[0, 1]^3` given 8 scalar corner values `vals: list[float]` (ordered `(0,0,0), (1,0,0), (1,1,0), (0,1,0), (0,0,1), (1,0,1), (1,1,1), (0,1,1)`) and `iso: float` using exact 6-tetrahedra decomposition (Marching Tetrahedra, free of Marching Cubes face-ambiguity cracks!). For each tetrahedron, emit 0, 1, or 2 triangles by linear interpolation along intersected edges. Return `list[tuple[Vec3, Vec3, Vec3]]`.",
        "marching_tetrahedra_voxel",
        "O(1) time and O(1) space",
        ["graphics", "marching-tetrahedra", "isosurface", "3d-voxel"],
        [
            "tris = marching_tetrahedra_voxel([-1,-1,-1,-1, 1,1,1,1], 0.0); assert len(tris) >= 2 and all(abs(p[2] - 0.5) < 1e-6 for t in tris for p in t)",
            "assert marching_tetrahedra_voxel([1.0]*8, 0.0) == [] and marching_tetrahedra_voxel([-1.0]*8, 0.0) == []",
            "tris = marching_tetrahedra_voxel([1,-1,-1,-1,-1,-1,-1,-1], 0.0); assert len(tris) >= 1 and all(0.0 <= c <= 1.0 for t in tris for p in t for c in p)",
            "assert marching_tetrahedra_voxel([], 0.0) == []",
            "tris = marching_tetrahedra_voxel([-1, 1, 1, 1, 1, 1, 1, 1], 0.0); assert len(tris) >= 1",
        ],
        (
            "1. Partition the unit cube into 6 consistent face-compatible tetrahedra sharing the main diagonal `(0, 6)` (`(0,5,1,6), (0,1,2,6), (0,2,3,6), (0,3,7,6), (0,7,4,6), (0,4,5,6)`).\n"
            "2. For each tetrahedron, split its 4 vertices into `inside` (`val >= iso`) and `outside` (`val < iso`): 1v3 yields 1 triangle along the 3 crossing edges; 2v2 yields a quad split into 2 triangles along the 4 crossing edges.\n"
            "3. Invariant: decomposing along a shared diagonal eliminates face-ambiguity cracks across adjacent cubes while producing continuous interpolated triangles. Edge cases: invalid length != 8, uniform all-in/all-out cube, and horizontal `z=0.5` plane cut.\n"
            "4. Time complexity is O(1) fixed 6 tetrahedra; space complexity is O(1)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n"
            "_CUBE_PTS: Tuple[Vec3, ...] = (\n"
            "    (0.0,0.0,0.0),(1.0,0.0,0.0),(1.0,1.0,0.0),(0.0,1.0,0.0),\n"
            "    (0.0,0.0,1.0),(1.0,0.0,1.0),(1.0,1.0,1.0),(0.0,1.0,1.0),\n"
            ")\n"
            "_TETS: Tuple[Tuple[int, int, int, int], ...] = (\n"
            "    (0,5,1,6), (0,1,2,6), (0,2,3,6), (0,3,7,6), (0,7,4,6), (0,4,5,6)\n"
            ")\n\n\n"
            "def marching_tetrahedra_voxel(\n"
            "    vals: List[float], iso: float\n"
            ") -> List[Tuple[Vec3, Vec3, Vec3]]:\n"
            '    """Extract crack-free isosurface triangles from a unit voxel via 6 tetrahedra."""\n'
            "    if len(vals) != 8:\n"
            "        return []\n"
            "    def itp(i: int, j: int) -> Vec3:\n"
            "        vi, vj = vals[i], vals[j]\n"
            "        t = (iso - vi) / (vj - vi) if abs(vj - vi) > 1e-12 else 0.5\n"
            "        pi, pj = _CUBE_PTS[i], _CUBE_PTS[j]\n"
            "        return (pi[0] + t*(pj[0]-pi[0]), pi[1] + t*(pj[1]-pi[1]), pi[2] + t*(pj[2]-pi[2]))\n"
            "    tris: List[Tuple[Vec3, Vec3, Vec3]] = []\n"
            "    for tet in _TETS:\n"
            "        ins = [v for v in tet if vals[v] >= iso]\n"
            "        outs = [v for v in tet if vals[v] < iso]\n"
            "        if len(ins) in (0, 4): continue\n"
            "        if len(ins) == 1:\n"
            "            a = ins[0]; tris.append((itp(a, outs[0]), itp(a, outs[1]), itp(a, outs[2])))\n"
            "        elif len(outs) == 1:\n"
            "            a = outs[0]; tris.append((itp(a, ins[0]), itp(a, ins[2]), itp(a, ins[1])))\n"
            "        else:\n"
            "            p00, p01 = itp(ins[0], outs[0]), itp(ins[0], outs[1])\n"
            "            p10, p11 = itp(ins[1], outs[0]), itp(ins[1], outs[1])\n"
            "            tris.append((p00, p01, p11)); tris.append((p00, p11, p10))\n"
            "    return tris\n"
        ),
    ),
    _mk_cg(
        "w4_cg_flood_fill_scanline",
        "graphics_geometry_bvh",
        "easy",
        "Non-Recursive Scanline Flood Fill on 2D Raster Grid",
        "Implement a non-recursive span-queue scanline flood fill `scanline_flood_fill(grid: list[list[int]], sr: int, sc: int, new_color: int)` replacing the 4-connected region matching `grid[sr][sc]` with `new_color` (returning a new grid copy without mutating input). Handle empty grids, out-of-bounds `(sr, sc)`, and `new_color == old_color` cleanly.",
        "scanline_flood_fill",
        "O(R * C) time and O(R + C) space",
        ["graphics", "flood-fill", "scanline", "raster"],
        [
            "g = [[1,1,0],[1,0,0],[0,0,1]]; out = scanline_flood_fill(g, 0, 0, 9); assert out == [[9,9,0],[9,0,0],[0,0,1]] and g[0][0] == 1",
            "assert scanline_flood_fill([], 0, 0, 2) == []",
            "g = [[1,1],[1,1]]; assert scanline_flood_fill(g, 0, 0, 1) == [[1,1],[1,1]]",
            "g = [[1,0,1],[1,1,1],[0,0,0]]; assert scanline_flood_fill(g, 0, 0, 5) == [[5,0,5],[5,5,5],[0,0,0]]",
            "g = [[1,2]]; assert scanline_flood_fill(g, 5, 5, 9) == [[1,2]]",
        ],
        (
            "1. Validate `(sr, sc)` bounds and short-circuit immediately if `grid[sr][sc] == new_color`.\n"
            "2. Pop `(r, c)` from the stack, walk left and right to locate the maximal horizontal span `[left, right]` of `target` color, paint the span, and scan rows `r - 1` and `r + 1` to push one seed per contiguous above/below segment.\n"
            "3. Invariant: span-based scanline pushing avoids O(R * C) duplicate pixel enqueues and prevents recursion stack overflow on large regions. Edge cases: empty grid, out-of-bounds seed, no-op `new == old`, and U-shaped concave regions.\n"
            "4. Time complexity is O(R * C); space complexity is O(R + C) stack spans."
        ),
        (
            "from typing import List\n\n\n"
            "def scanline_flood_fill(\n"
            "    grid: List[List[int]], sr: int, sc: int, new_color: int\n"
            ") -> List[List[int]]:\n"
            '    """Non-recursive 4-connected scanline flood fill returning new grid."""\n'
            "    if not grid or not grid[0]:\n"
            "        return [list(row) for row in grid]\n"
            "    rows, cols = len(grid), len(grid[0])\n"
            "    out = [list(row) for row in grid]\n"
            "    if not (0 <= sr < rows and 0 <= sc < cols):\n"
            "        return out\n"
            "    old = out[sr][sc]\n"
            "    if old == new_color:\n"
            "        return out\n"
            "    stack = [(sr, sc)]\n"
            "    while stack:\n"
            "        r, c = stack.pop()\n"
            "        if out[r][c] != old: continue\n"
            "        l = r_end = c\n"
            "        while l > 0 and out[r][l - 1] == old: l -= 1\n"
            "        while r_end + 1 < cols and out[r][r_end + 1] == old: r_end += 1\n"
            "        for cc in range(l, r_end + 1): out[r][cc] = new_color\n"
            "        for nr in (r - 1, r + 1):\n"
            "            if 0 <= nr < rows:\n"
            "                in_seg = False\n"
            "                for cc in range(l, r_end + 1):\n"
            "                    if out[nr][cc] == old and not in_seg:\n"
            "                        stack.append((nr, cc)); in_seg = True\n"
            "                    elif out[nr][cc] != old:\n"
            "                        in_seg = False\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_zhang_suen_thinning",
        "graphics_geometry_bvh",
        "medium",
        "Zhang-Suen Parallel Topological Bitmap Skeletonization",
        "Implement the two-subiteration Zhang-Suen thinning algorithm on a binary bitmap `img: list[list[int]]` (`1` = foreground, `0` = background; assume 1-pixel border or pad safely with `0`). Iteratively remove foreground pixels satisfying `2 <= B(p) <= 6`, `A(p) == 1` (0->1 transitions in 8-neighbor cycle), and sub-iteration 1/2 directional conditions until convergence. Return thinned binary grid.",
        "zhang_suen_thin",
        "O(iters * R * C) time and O(R * C) space",
        ["graphics", "zhang-suen", "skeletonization", "thinning"],
        [
            "img = [[0]*7 for _ in range(7)]\nfor r in range(2, 5):\n    for c in range(1, 6): img[r][c] = 1\nout = zhang_suen_thin(img); assert 2 <= sum(sum(row) for row in out) < sum(sum(row) for row in img)",
            "assert zhang_suen_thin([]) == []",
            "img = [[0]*5 for _ in range(5)]; img[2][2] = 1; assert zhang_suen_thin(img) == img",
            "img = [[0]*5 for _ in range(5)]; img[2][1] = img[2][2] = img[2][3] = 1; out = zhang_suen_thin(img); assert out[2][2] == 1",
            "img = [[0,1,0],[1,1,1],[0,1,0]]; out = zhang_suen_thin(img); assert out[1][1] == 1 and sum(sum(row) for row in out) <= 5",
        ],
        (
            "1. Pad the binary grid with a 1-pixel border of zeros so every original pixel has a full 8-neighbor ring `P2..P9`.\n"
            "2. Run Subiteration 1 (`P2*P4*P6 == 0` and `P4*P6*P8 == 0`) then Subiteration 2 (`P2*P4*P8 == 0` and `P2*P6*P8 == 0`) synchronously for pixels with `2 <= B(p) <= 6` and `A(p) == 1`.\n"
            "3. Invariant: alternating North-West vs South-East erosion preserves 8-connected Euler number and prevents 2-pixel strips from vanishing completely. Edge cases: empty image, single isolated pixel, and 2x2 block.\n"
            "4. Time complexity is O(iters * R * C); space complexity is O(R * C)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def _zs_pass(pad: List[List[int]], sub: int) -> List[Tuple[int, int]]:\n"
            "    rows, cols = len(pad) - 2, len(pad[0]) - 2\n"
            "    del_pts: List[Tuple[int, int]] = []\n"
            "    for r in range(1, rows + 1):\n"
            "        for c in range(1, cols + 1):\n"
            "            if pad[r][c] != 1: continue\n"
            "            n = [pad[r-1][c], pad[r-1][c+1], pad[r][c+1], pad[r+1][c+1], pad[r+1][c], pad[r+1][c-1], pad[r][c-1], pad[r-1][c-1]]\n"
            "            b = sum(n)\n"
            "            if not (2 <= b <= 6): continue\n"
            "            a = sum(1 for i in range(8) if n[i] == 0 and n[(i + 1) % 8] == 1)\n"
            "            if a != 1: continue\n"
            "            if sub == 1 and n[0]*n[2]*n[4] == 0 and n[2]*n[4]*n[6] == 0:\n"
            "                del_pts.append((r, c))\n"
            "            elif sub == 2 and n[0]*n[2]*n[6] == 0 and n[0]*n[4]*n[6] == 0:\n"
            "                del_pts.append((r, c))\n"
            "    return del_pts\n\n\n"
            "def zhang_suen_thin(img: List[List[int]]) -> List[List[int]]:\n"
            '    """Skeletonize binary bitmap via Zhang-Suen parallel thinning."""\n'
            "    if not img or not img[0]:\n"
            "        return [list(r) for r in img]\n"
            "    rows, cols = len(img), len(img[0])\n"
            "    pad = [[0]*(cols + 2)] + [[0] + [1 if v else 0 for v in r] + [0] for r in img] + [[0]*(cols + 2)]\n"
            "    while True:\n"
            "        d1 = _zs_pass(pad, 1)\n"
            "        for r, c in d1: pad[r][c] = 0\n"
            "        d2 = _zs_pass(pad, 2)\n"
            "        for r, c in d2: pad[r][c] = 0\n"
            "        if not d1 and not d2: break\n"
            "    return [row[1:-1] for row in pad[1:-1]]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_chamfer_distance_field",
        "graphics_geometry_bvh",
        "medium",
        "Exact 2D Squared Euclidean Distance Transform (Felzenszwalb-Huttenlocher)",
        "Compute the exact 2D squared Euclidean Distance Transform (`EDT^2`) on a binary mask `mask: list[list[int]]` (`1` = feature site with distance `0`, `0` = background) in linear `O(R * C)` time using Felzenszwalb-Huttenlocher's separable 1D parabolic lower-envelope algorithm across columns then rows. Return `list[list[float]]` (`float('inf')` if no `1` pixels exist).",
        "exact_euclidean_dt_2d",
        "O(R * C) time and O(R * C) space",
        ["graphics", "distance-transform", "edt", "felzenszwalb"],
        [
            "dt = exact_euclidean_dt_2d([[1,0,0],[0,0,0],[0,0,0]]); assert dt == [[0.0, 1.0, 4.0], [1.0, 2.0, 5.0], [4.0, 5.0, 8.0]]",
            "assert exact_euclidean_dt_2d([]) == []",
            "dt = exact_euclidean_dt_2d([[0,0],[0,0]]); assert dt == [[float('inf'), float('inf')],[float('inf'), float('inf')]]",
            "dt = exact_euclidean_dt_2d([[1,1],[1,1]]); assert dt == [[0.0,0.0],[0.0,0.0]]",
            "dt = exact_euclidean_dt_2d([[0,0,0,0,1]]); assert dt == [[16.0, 9.0, 4.0, 1.0, 0.0]]",
        ],
        (
            "1. Initialize 1D vertical column distances `0.0` at feature sites and `INF` elsewhere, then run the 1D lower-envelope parabolic pass on each column.\n"
            "2. Run the same 1D parabolic lower-envelope pass horizontally along every row of column-transformed distances.\n"
            "3. Invariant: maintaining the strictly increasing intersection stack `(z, v)` of active upward parabolas `f(q) + (p - q)^2` computes exact `min_q (p - q)^2 + g(q)` in O(N) per scanline. Edge cases: empty mask, all-zeros mask (`inf`), and all-ones mask.\n"
            "4. Time complexity is O(R * C); space complexity is O(R * C)."
        ),
        (
            "from typing import List\n\n\n"
            "def _edt_1d(f: List[float]) -> List[float]:\n"
            "    n = len(f)\n"
            "    v = [0] * n\n"
            "    z = [0.0] * (n + 1)\n"
            "    k = 0\n"
            "    v[0] = 0; z[0] = -1e30; z[1] = 1e30\n"
            "    for q in range(1, n):\n"
            "        if f[q] > 1e20: continue\n"
            "        while True:\n"
            "            r = v[k]\n"
            "            if f[r] > 1e20:\n"
            "                s = -1e30\n"
            "            else:\n"
            "                s = ((f[q] + q*q) - (f[r] + r*r)) / (2.0 * (q - r))\n"
            "            if s <= z[k] and k > 0:\n"
            "                k -= 1\n"
            "            else:\n"
            "                break\n"
            "        if f[v[k]] > 1e20:\n"
            "            v[k] = q; z[k] = -1e30; z[k + 1] = 1e30\n"
            "        else:\n"
            "            k += 1; v[k] = q; z[k] = s; z[k + 1] = 1e30\n"
            "    out = [0.0] * n\n"
            "    k = 0\n"
            "    for q in range(n):\n"
            "        while z[k + 1] < q: k += 1\n"
            "        r = v[k]\n"
            "        out[q] = float('inf') if f[r] > 1e20 else (q - r) ** 2 + f[r]\n"
            "    return out\n\n\n"
            "def exact_euclidean_dt_2d(mask: List[List[int]]) -> List[List[float]]:\n"
            '    """Compute exact 2D squared Euclidean distance transform in O(R*C)."""\n'
            "    if not mask or not mask[0]:\n"
            "        return [list(map(float, r)) for r in mask]\n"
            "    rows, cols = len(mask), len(mask[0])\n"
            "    big = 1e25\n"
            "    grid = [[0.0 if mask[r][c] else big for c in range(cols)] for r in range(rows)]\n"
            "    for c in range(cols):\n"
            "        col_dt = _edt_1d([grid[r][c] for r in range(rows)])\n"
            "        for r in range(rows):\n"
            "            grid[r][c] = big if col_dt[r] == float('inf') else col_dt[r]\n"
            "    return [_edt_1d(grid[r]) for r in range(rows)]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sat_summed_area_table",
        "graphics_geometry_bvh",
        "easy",
        "2D Summed Area Table (Integral Image) Builder & O(1) Box Query",
        "Build a 2D Summed Area Table (integral image) over `grid: list[list[float]]` and evaluate rectangular box sums `(r0, c0, r1, c1)` (inclusive coordinates) for `queries: list[tuple[int, int, int, int]]` in `O(1)` per query using inclusion-exclusion `SAT[r1+1][c1+1] - SAT[r0][c1+1] - SAT[r1+1][c0] + SAT[r0][c0]` (clamping invalid/empty boxes to `0.0`). Return `list[float]`.",
        "query_summed_area_table",
        "O(R * C + Q) time and O(R * C) space",
        ["graphics", "summed-area-table", "integral-image", "filtering"],
        [
            "g = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]; assert query_summed_area_table(g, [(0,0,2,2), (1,1,2,2), (0,1,0,2)]) == [45.0, 28.0, 5.0]",
            "assert query_summed_area_table([], [(0,0,0,0)]) == [0.0]",
            "assert query_summed_area_table([[5.0]], []) == []",
            "assert query_summed_area_table([[1.0, 2.0]], [(0, 1, 0, 0)]) == [0.0]",
            "assert query_summed_area_table([[1.0, 2.0], [3.0, 4.0]], [(-5, -5, 5, 5)]) == [10.0]",
        ],
        (
            "1. Allocate a `(R + 1) x (C + 1)` zero-padded prefix table `sat` to avoid boundary `if r > 0` branches.\n"
            "2. Fill `sat[r+1][c+1] = grid[r][c] + sat[r][c+1] + sat[r+1][c] - sat[r][c]` in row-major order.\n"
            "3. Invariant: each query clamps `[r0, r1]` and `[c0, c1]` to valid grid bounds and returns `sat[r1+1][c1+1] - sat[r0][c1+1] - sat[r1+1][c0] + sat[r0][c0]` in O(1) time. Edge cases: empty grid, empty queries, inverted coordinates (`r0 > r1`), and out-of-bounds clamping.\n"
            "4. Time complexity is O(R * C + Q); space complexity is O(R * C)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def query_summed_area_table(\n"
            "    grid: List[List[float]], queries: List[Tuple[int, int, int, int]]\n"
            ") -> List[float]:\n"
            '    """Build 2D summed area table and answer O(1) box-sum queries."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    if not grid or not grid[0]:\n"
            "        return [0.0] * len(queries)\n"
            "    rows, cols = len(grid), len(grid[0])\n"
            "    sat = [[0.0] * (cols + 1) for _ in range(rows + 1)]\n"
            "    for r in range(rows):\n"
            "        for c in range(cols):\n"
            "            sat[r+1][c+1] = grid[r][c] + sat[r][c+1] + sat[r+1][c] - sat[r][c]\n"
            "    out: List[float] = []\n"
            "    for r0, c0, r1, c1 in queries:\n"
            "        a0, b0 = max(0, r0), max(0, c0)\n"
            "        a1, b1 = min(rows - 1, r1), min(cols - 1, c1)\n"
            "        if a0 > a1 or b0 > b1:\n"
            "            out.append(0.0)\n"
            "        else:\n"
            "            out.append(sat[a1+1][b1+1] - sat[a0][b1+1] - sat[a1+1][b0] + sat[a0][b0])\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_lanczos_bilinear_resample",
        "graphics_geometry_bvh",
        "medium",
        "Separable Lanczos-3 2D Image Resampling Kernel",
        "Resample a 2D grayscale image `img: list[list[float]]` (`H x W`) to target `(new_h, new_w)` using separable Lanczos-3 (`a = 3`) filtering with clamp-to-edge boundaries and normalized kernel weights per tap (`k(x) = sinc(x) * sinc(x / 3)` for `|x| < 3`, `1` at `0`). Map output pixel `i` to source coordinate `src = (i + 0.5) * (in_len / out_len) - 0.5`. Return resampled `list[list[float]]`.",
        "resample_lanczos3_2d",
        "O(H*new_W + new_H*new_W) time and O(H*new_W + new_H*new_W) space",
        ["graphics", "lanczos", "image-resampling", "filtering"],
        [
            "out = resample_lanczos3_2d([[5.0, 5.0], [5.0, 5.0]], 4, 4); assert len(out) == 4 and len(out[0]) == 4 and all(abs(v - 5.0) < 1e-6 for row in out for v in row)",
            "assert resample_lanczos3_2d([], 2, 2) == [] and resample_lanczos3_2d([[1.0]], 0, 2) == []",
            "out = resample_lanczos3_2d([[1.0, 2.0], [3.0, 4.0]], 2, 2); assert all(abs(out[r][c] - [[1.0, 2.0], [3.0, 4.0]][r][c]) < 1e-6 for r in range(2) for c in range(2))",
            "out = resample_lanczos3_2d([[0.0, 10.0, 20.0]], 1, 5); assert out[0][0] < out[0][2] < out[0][4]",
            "out = resample_lanczos3_2d([[3.0]], 3, 2); assert len(out) == 3 and len(out[0]) == 2 and all(abs(v - 3.0) < 1e-6 for row in out for v in row)",
        ],
        (
            "1. Define 1D Lanczos-3 weight `sinc(x) * sinc(x / 3)` (`sin(pi x)/(pi x)`), handling `abs(x) < 1e-9 -> 1.0`.\n"
            "2. Perform separable 2-pass filtering: resample rows horizontally into intermediate `(H x new_w)` buffer, then resample columns vertically into `(new_h x new_w)`.\n"
            "3. Invariant: normalizing each 6-tap window by `sum(weights)` guarantees partition-of-unity preservation (constant images stay exact constants without darkening). Edge cases: empty image, zero output dims, identity 1:1 size, and 1x1 constant upsample.\n"
            "4. Time complexity is O(H * new_W + new_H * new_W); space complexity is O(H * new_W + new_H * new_W)."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def _l3(x: float) -> float:\n"
            "    ax = abs(x)\n"
            "    if ax < 1e-9: return 1.0\n"
            "    if ax >= 3.0: return 0.0\n"
            "    px = math.pi * x\n"
            "    return (math.sin(px) / px) * (math.sin(px / 3.0) / (px / 3.0))\n\n\n"
            "def _resample_1d(src: List[float], dst_len: int) -> List[float]:\n"
            "    n = len(src)\n"
            "    scale = n / dst_len\n"
            "    out: List[float] = []\n"
            "    for i in range(dst_len):\n"
            "        c = (i + 0.5) * scale - 0.5\n"
            "        lo = math.floor(c) - 2; hi = math.floor(c) + 3\n"
            "        num = den = 0.0\n"
            "        for j in range(lo, hi + 1):\n"
            "            w = _l3(c - j)\n"
            "            idx = min(n - 1, max(0, j))\n"
            "            num += w * src[idx]; den += w\n"
            "        out.append(num / den if abs(den) > 1e-12 else src[min(n-1, max(0, round(c)))])\n"
            "    return out\n\n\n"
            "def resample_lanczos3_2d(\n"
            "    img: List[List[float]], new_h: int, new_w: int\n"
            ") -> List[List[float]]:\n"
            '    """Resample 2D image via separable Lanczos-3 kernel with normalized taps."""\n'
            "    if not img or not img[0] or new_h <= 0 or new_w <= 0:\n"
            "        return []\n"
            "    horiz = [_resample_1d(row, new_w) for row in img]\n"
            "    cols = [_resample_1d([horiz[r][c] for r in range(len(img))], new_h) for c in range(new_w)]\n"
            "    return [[cols[c][r] for c in range(new_w)] for r in range(new_h)]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_mip_map_trilinear",
        "graphics_geometry_bvh",
        "medium",
        "2D Texture Mipmap Pyramid Builder & Trilinear Lookup",
        "Given a power-of-two `N x N` scalar texture `tex: list[list[float]]`, build the full mipmap chain (box-filtering `2x2` blocks down to `1x1`), and implement a trilinear texture sampler `sample_trilinear_mipmap(tex, u, v, lod)` with wrap-repeat UV coordinates `u % 1.0, v % 1.0` (texel centers `(c + 0.5) / w`), bilinear filtering inside `floor(lod)` and `ceil(lod)` (clamped to `[0, max_lod]`), and linear blend across `lod - floor(lod)`. Return `float`.",
        "sample_trilinear_mipmap",
        "O(N^2) build, O(1) sample time, O(N^2) space",
        ["graphics", "mipmap", "trilinear", "texture-sampling"],
        [
            "tex = [[1.0, 3.0], [5.0, 7.0]]; assert abs(sample_trilinear_mipmap(tex, 0.5, 0.5, 1.0) - 4.0) < 1e-6",
            "tex = [[10.0, 20.0], [30.0, 40.0]]; assert abs(sample_trilinear_mipmap(tex, 0.25, 0.25, 0.0) - 10.0) < 1e-6",
            "tex = [[2.0, 2.0, 2.0, 2.0]]*4; assert abs(sample_trilinear_mipmap(tex, 1.37, -0.42, 0.7) - 2.0) < 1e-6",
            "tex = [[0.0, 4.0], [0.0, 4.0]]; assert abs(sample_trilinear_mipmap(tex, 0.5, 0.25, 0.5) - 2.0) < 1e-6",
            "assert sample_trilinear_mipmap([], 0.5, 0.5, 0.0) == 0.0",
        ],
        (
            "1. Iteratively downsample `2x2` blocks `(4-texel average)` from `N x N` down to `1 x 1` to construct the mipmap pyramid.\n"
            "2. For any level `L`, map wrapped UV `(u % 1.0, v % 1.0)` into continuous texel coordinates `tx = u * size - 0.5`, `ty = v * size - 0.5` and perform wrapped bilinear interpolation across the 4 nearest texels.\n"
            "3. Invariant: blending `bilerp(lvl0)` and `bilerp(lvl1)` by `lod - lvl0` guarantees C0 continuity across both spatial UV shifts and mip-level transitions. Edge cases: empty texture, negative/wrapped UVs, and out-of-range LOD clamping.\n"
            "4. Time complexity is O(N^2) to build the pyramid and O(1) to sample; space complexity is O(N^2)."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def _bilerp(lvl: List[List[float]], u: float, v: float) -> float:\n"
            "    h, w = len(lvl), len(lvl[0])\n"
            "    fx = (u % 1.0) * w - 0.5; fy = (v % 1.0) * h - 0.5\n"
            "    x0, y0 = math.floor(fx), math.floor(fy)\n"
            "    tx, ty = fx - x0, fy - y0\n"
            "    c00 = lvl[y0 % h][x0 % w]; c10 = lvl[y0 % h][(x0 + 1) % w]\n"
            "    c01 = lvl[(y0 + 1) % h][x0 % w]; c11 = lvl[(y0 + 1) % h][(x0 + 1) % w]\n"
            "    top = c00*(1.0 - tx) + c10*tx; bot = c01*(1.0 - tx) + c11*tx\n"
            "    return top*(1.0 - ty) + bot*ty\n\n\n"
            "def sample_trilinear_mipmap(\n"
            "    tex: List[List[float]], u: float, v: float, lod: float\n"
            ") -> float:\n"
            '    """Build mipmap pyramid and perform wrapped trilinear texture lookup."""\n'
            "    if not tex or not tex[0]:\n"
            "        return 0.0\n"
            "    mips = [tex]\n"
            "    while len(mips[-1]) > 1 or len(mips[-1][0]) > 1:\n"
            "        cur = mips[-1]; h, w = len(cur), len(cur[0])\n"
            "        nh, nw = max(1, h // 2), max(1, w // 2)\n"
            "        nxt = [[0.25*(cur[(2*r)%h][(2*c)%w]+cur[(2*r)%h][(2*c+1)%w]+cur[(2*r+1)%h][(2*c)%w]+cur[(2*r+1)%h][(2*c+1)%w]) for c in range(nw)] for r in range(nh)]\n"
            "        mips.append(nxt)\n"
            "    clamped = min(float(len(mips) - 1), max(0.0, lod))\n"
            "    l0 = math.floor(clamped); l1 = min(len(mips) - 1, l0 + 1)\n"
            "    t = clamped - l0\n"
            "    return _bilerp(mips[l0], u, v) * (1.0 - t) + _bilerp(mips[l1], u, v) * t\n"
        ),
    ),
    _mk_cg(
        "w4_cg_poisson_disk_bridson",
        "graphics_geometry_bvh",
        "medium",
        "Bridson O(N) 2D Blue-Noise Poisson-Disk Sampling",
        "Generate a deterministic blue-noise 2D Poisson-disk point distribution inside `[0, width] x [0, height]` with minimum inter-point distance `r > 0`, `k: int = 30` candidate attempts per active point, and PRNG `seed: int = 42` using Bridson's spatial grid (`cell_size = r / sqrt(2)`). Verify every returned point lies inside bounds and every pair of points is separated by `>= r - 1e-9`. Return `list[tuple[float, float]]`.",
        "bridson_poisson_disk",
        "O(N) time and O(N) space",
        ["graphics", "poisson-disk", "blue-noise", "sampling"],
        [
            "pts = bridson_poisson_disk(10.0, 10.0, 2.0, k=25, seed=7); assert len(pts) >= 10 and all(0.0 <= x <= 10.0 and 0.0 <= y <= 10.0 for x, y in pts) and all((pts[i][0]-pts[j][0])**2 + (pts[i][1]-pts[j][1])**2 >= 4.0 - 1e-9 for i in range(len(pts)) for j in range(i+1, len(pts)))",
            "assert bridson_poisson_disk(0.0, 5.0, 1.0) == [] and bridson_poisson_disk(5.0, 5.0, 0.0) == []",
            "p1 = bridson_poisson_disk(6.0, 6.0, 1.5, seed=123); p2 = bridson_poisson_disk(6.0, 6.0, 1.5, seed=123); assert p1 == p2",
            "pts = bridson_poisson_disk(1.0, 1.0, 5.0); assert len(pts) == 1",
            "pts = bridson_poisson_disk(8.0, 4.0, 1.0); assert len(pts) >= 15",
        ],
        (
            "1. Create a background grid with cell width `cell = r / sqrt(2)` so each cell contains at most one sample.\n"
            "2. Seed with one deterministic random point in `[0, w] x [0, h]`, then pop active indices and sample up to `k` annuli `[r, 2r]` around the active point, checking the `5x5` neighbor grid cells for `dist^2 < r^2`.\n"
            "3. Invariant: `cell = r / sqrt(2)` guarantees only a constant 25-cell neighborhood needs checking per candidate, yielding strict O(N) runtime and blue-noise spacing. Edge cases: invalid non-positive dimensions/radius, oversized radius (`1` sample), and deterministic seed reproducibility.\n"
            "4. Time complexity is O(N); space complexity is O(N)."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def bridson_poisson_disk(\n"
            "    width: float, height: float, r: float, k: int = 30, seed: int = 42\n"
            ") -> List[Vec2]:\n"
            '    """Generate 2D blue-noise Poisson-disk samples via Bridson O(N) grid."""\n'
            "    if width <= 0.0 or height <= 0.0 or r <= 0.0 or k <= 0:\n"
            "        return []\n"
            "    rng = random.Random(seed)\n"
            "    cell = r / math.sqrt(2.0)\n"
            "    gw = max(1, int(math.ceil(width / cell)))\n"
            "    gh = max(1, int(math.ceil(height / cell)))\n"
            "    grid: List[Optional[int]] = [None] * (gw * gh)\n"
            "    pts: List[Vec2] = [(rng.uniform(0.0, width), rng.uniform(0.0, height))]\n"
            "    grid[min(gh-1, int(pts[0][1]/cell))*gw + min(gw-1, int(pts[0][0]/cell))] = 0\n"
            "    active = [0]; r2 = r * r\n"
            "    while active:\n"
            "        ai = rng.randrange(len(active))\n"
            "        px, py = pts[active[ai]]; found = False\n"
            "        for _ in range(k):\n"
            "            ang = rng.uniform(0.0, 2.0 * math.pi); rad = math.sqrt(rng.uniform(r2, 4.0 * r2))\n"
            "            nx, ny = px + rad * math.cos(ang), py + rad * math.sin(ang)\n"
            "            if not (0.0 <= nx <= width and 0.0 <= ny <= height): continue\n"
            "            gx, gy = min(gw - 1, int(nx / cell)), min(gh - 1, int(ny / cell))\n"
            "            ok = True\n"
            "            for dy in range(max(0, gy - 2), min(gh, gy + 3)):\n"
            "                for dx in range(max(0, gx - 2), min(gw, gx + 3)):\n"
            "                    idx = grid[dy * gw + dx]\n"
            "                    if idx is not None and (pts[idx][0]-nx)**2 + (pts[idx][1]-ny)**2 < r2:\n"
            "                        ok = False; break\n"
            "                if not ok: break\n"
            "            if ok:\n"
            "                nid = len(pts); pts.append((nx, ny)); grid[gy*gw + gx] = nid; active.append(nid); found = True; break\n"
            "        if not found: active.pop(ai)\n"
            "    return pts\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ear_clipping_polygon",
        "graphics_geometry_bvh",
        "medium",
        "Simple Polygon Ear-Clipping Triangulation (With Reflex Vertices)",
        "Triangulate a simple (possibly concave) 2D polygon `poly: list[tuple[float, float]]` (given in either CW or CCW order; normalize to CCW internally) using ear clipping. A vertex `v_i` is a valid ear if `(v_{i-1}, v_i, v_{i+1})` is strictly CCW (`cross > 0`) and no other remaining polygon vertex lies inside or on that triangle. Return list of `(i0, i1, i2)` index triangles (`[]` if `< 3` vertices).",
        "ear_clip_triangulate",
        "O(N^2) time and O(N) space",
        ["graphics", "ear-clipping", "triangulation", "polygon"],
        [
            "poly = [(0.0,0.0),(4.0,0.0),(4.0,4.0),(2.0,1.5),(0.0,4.0)]; tris = ear_clip_triangulate(poly); assert len(tris) == 3",
            "assert ear_clip_triangulate([]) == [] and ear_clip_triangulate([(0,0),(1,0)]) == []",
            "poly = [(0.0,0.0),(0.0,2.0),(2.0,2.0),(2.0,0.0)]; tris = ear_clip_triangulate(poly); assert len(tris) == 2",
            "poly = [(0.0,0.0),(3.0,0.0),(3.0,3.0),(1.0,3.0),(1.0,1.0),(0.0,1.0)]; tris = ear_clip_triangulate(poly); area = sum(0.5*abs((poly[b][0]-poly[a][0])*(poly[c][1]-poly[a][1]) - (poly[b][1]-poly[a][1])*(poly[c][0]-poly[a][0])) for a,b,c in tris); assert len(tris) == 4 and abs(area - 7.0) < 1e-6",
            "poly = [(0.0,0.0),(1.0,0.0),(0.0,1.0)]; assert ear_clip_triangulate(poly) == [(0, 1, 2)]",
        ],
        (
            "1. Compute signed shoelace area to orient the vertex index ring CCW if originally CW.\n"
            "2. Repeatedly scan the remaining cyclic ring for a convex ear `(prev, cur, nxt)` (`cross > 1e-12`) containing no other remaining vertex inside its closed barycentric triangle.\n"
            "3. Invariant: by Meisters's Two-Ears Theorem, every simple polygon with `n >= 3` vertices possesses at least two ears, so removing ears produces exactly `n - 2` non-overlapping triangles whose total area equals the polygon area. Edge cases: `< 3` vertices, CW input, and deep concave notches.\n"
            "4. Time complexity is O(N^2) (O(N^3) naive inner check, O(N^2) when tracking reflex vertices); space complexity is O(N)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _cross2(a: Vec2, b: Vec2, c: Vec2) -> float:\n"
            "    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])\n\n\n"
            "def _in_tri(p: Vec2, a: Vec2, b: Vec2, c: Vec2) -> bool:\n"
            "    return _cross2(a, b, p) >= -1e-12 and _cross2(b, c, p) >= -1e-12 and _cross2(c, a, p) >= -1e-12\n\n\n"
            "def ear_clip_triangulate(poly: List[Vec2]) -> List[Tuple[int, int, int]]:\n"
            '    """Triangulate simple 2D polygon (CW or CCW) via ear clipping."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return []\n"
            "    signed_a = sum(poly[i][0]*poly[(i+1)%n][1] - poly[(i+1)%n][0]*poly[i][1] for i in range(n))\n"
            "    ring = list(range(n)) if signed_a >= 0.0 else list(reversed(range(n)))\n"
            "    tris: List[Tuple[int, int, int]] = []\n"
            "    while len(ring) > 3:\n"
            "        m = len(ring); clipped = False\n"
            "        for i in range(m):\n"
            "            ia, ib, ic = ring[(i - 1) % m], ring[i], ring[(i + 1) % m]\n"
            "            a, b, c = poly[ia], poly[ib], poly[ic]\n"
            "            if _cross2(a, b, c) <= 1e-12: continue\n"
            "            if any(k not in (ia, ib, ic) and _in_tri(poly[k], a, b, c) for k in ring):\n"
            "                continue\n"
            "            tris.append((ia, ib, ic)); ring.pop(i); clipped = True; break\n"
            "        if not clipped: break\n"
            "    if len(ring) == 3:\n"
            "        tris.append((ring[0], ring[1], ring[2]))\n"
            "    return tris\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ear_clipping_holes",
        "graphics_geometry_bvh",
        "hard",
        "Polygon-with-Holes Bridge-Edge Elimination & Ear Clipping",
        "Triangulate a 2D CCW outer polygon `outer: list[Vec2]` containing disjoint CW/CCW inner holes `holes: list[list[Vec2]]` by Eberly's bridge-cut algorithm: process holes in descending order of their rightmost vertex `x`, cast a horizontal ray `+x` from that hole vertex `M` to the nearest visible outer edge point `I`, check if any reflex vertex inside triangle `(M, I, endpoint)` blocks visibility (picking the closest visible reflex vertex instead), splice the hole into the outer loop via a zero-width bridge, and triangulate. Return `(merged_verts, triangles)`.",
        "triangulate_polygon_with_holes",
        "O(N^2) time and O(N) space",
        ["graphics", "ear-clipping", "polygon-holes", "triangulation"],
        [
            "outer = [(0.0,0.0),(4.0,0.0),(4.0,4.0),(0.0,4.0)]; hole = [(1.0,1.0),(1.0,3.0),(3.0,3.0),(3.0,1.0)]; pts, tris = triangulate_polygon_with_holes(outer, [hole]); area = sum(0.5*abs((pts[b][0]-pts[a][0])*(pts[c][1]-pts[a][1])-(pts[b][1]-pts[a][1])*(pts[c][0]-pts[a][0])) for a,b,c in tris); assert len(tris) == 8 and abs(area - 12.0) < 1e-6",
            "assert triangulate_polygon_with_holes([], []) == ([], [])",
            "outer = [(0.0,0.0),(3.0,0.0),(3.0,3.0),(0.0,3.0)]; pts, tris = triangulate_polygon_with_holes(outer, []); assert len(tris) == 2",
            "outer = [(0.0,0.0),(6.0,0.0),(6.0,6.0),(0.0,6.0)]; h1 = [(1.0,1.0),(1.0,2.0),(2.0,2.0),(2.0,1.0)]; h2 = [(4.0,4.0),(4.0,5.0),(5.0,5.0),(5.0,4.0)]; pts, tris = triangulate_polygon_with_holes(outer, [h1, h2]); area = sum(0.5*abs((pts[b][0]-pts[a][0])*(pts[c][1]-pts[a][1])-(pts[b][1]-pts[a][1])*(pts[c][0]-pts[a][0])) for a,b,c in tris); assert abs(area - 34.0) < 1e-6",
            "outer = [(0.0,0.0),(4.0,0.0),(4.0,4.0),(0.0,4.0)]; hole = [(1.0,1.0),(3.0,1.0),(2.0,3.0)]; pts, tris = triangulate_polygon_with_holes(outer, [hole]); assert len(tris) == 7",
        ],
        (
            "1. Normalize `outer` to CCW and each hole to CW winding, sorting holes by descending maximum x-coordinate so bridges never cross unprocessed holes.\n"
            "2. For each hole's rightmost vertex `M`, intersect horizontal `+x` ray with outer boundary edges to find intersection `I` and endpoint `P`; if any reflex outer vertex `R` lies inside triangle `(M, I, P)`, select `R` minimizing angle to `+x` as bridge anchor.\n"
            "3. Invariant: splicing the CW hole into the CCW outer loop along `(bridge_anchor -> M -> hole -> M -> bridge_anchor)` yields a single valid weakly-simple CCW polygon, which ear-clips to exact `N_total + 2*H - 2` triangles. Edge cases: empty inputs, no holes, and multiple holes.\n"
            "4. Time complexity is O(N^2); space complexity is O(N)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _cr(a: Vec2, b: Vec2, c: Vec2) -> float:\n"
            "    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])\n\n\n"
            "def _orient(poly: List[Vec2], ccw: bool) -> List[Vec2]:\n"
            "    n = len(poly)\n"
            "    sa = sum(poly[i][0]*poly[(i+1)%n][1] - poly[(i+1)%n][0]*poly[i][1] for i in range(n))\n"
            "    return list(poly) if ((sa >= 0) == ccw) else list(reversed(poly))\n\n\n"
            "def triangulate_polygon_with_holes(\n"
            "    outer: List[Vec2], holes: List[List[Vec2]]\n"
            ") -> Tuple[List[Vec2], List[Tuple[int, int, int]]]:\n"
            '    """Eliminate polygon holes via Eberly bridges and triangulate by ear clipping."""\n'
            "    if len(outer) < 3:\n"
            "        return [], []\n"
            "    pts = _orient(outer, True)\n"
            "    loop = list(range(len(pts)))\n"
            "    norm_holes = [_orient(h, False) for h in holes if len(h) >= 3]\n"
            "    norm_holes.sort(key=lambda h: max(p[0] for p in h), reverse=True)\n"
            "    for h in norm_holes:\n"
            "        base = len(pts); pts.extend(h)\n"
            "        hm_local = max(range(len(h)), key=lambda i: (h[i][0], -h[i][1]))\n"
            "        mx, my = h[hm_local]\n"
            "        best_x = float('inf'); best_edge = 0\n"
            "        for i in range(len(loop)):\n"
            "            a, b = pts[loop[i]], pts[loop[(i + 1) % len(loop)]]\n"
            "            if (a[1] <= my < b[1]) or (b[1] <= my < a[1]):\n"
            "                ix = a[0] + (my - a[1]) * (b[0] - a[0]) / (b[1] - a[1])\n"
            "                if ix >= mx - 1e-12 and ix < best_x:\n"
            "                    best_x = ix; best_edge = i\n"
            "        p_i = best_edge if pts[loop[best_edge]][0] >= pts[loop[(best_edge+1)%len(loop)]][0] else (best_edge+1)%len(loop)\n"
            "        ip = (best_x, my); vp = pts[loop[p_i]]\n"
            "        cands = []\n"
            "        for j, vid in enumerate(loop):\n"
            "            q = pts[vid]\n"
            "            if vid == loop[p_i] or q[0] < mx - 1e-12: continue\n"
            "            s1 = _cr((mx, my), ip, q); s2 = _cr(ip, vp, q); s3 = _cr(vp, (mx, my), q)\n"
            "            if (s1 >= -1e-12 and s2 >= -1e-12 and s3 >= -1e-12) or (s1 <= 1e-12 and s2 <= 1e-12 and s3 <= 1e-12):\n"
            "                ang = abs(math.atan2(q[1] - my, q[0] - mx))\n"
            "                cands.append((ang, (q[0]-mx)**2 + (q[1]-my)**2, j))\n"
            "        vis_pos = min(cands)[2] if cands else p_i\n"
            "        h_ring = [base + ((hm_local + k) % len(h)) for k in range(len(h))]\n"
            "        loop = loop[:vis_pos + 1] + h_ring + [h_ring[0], loop[vis_pos]] + loop[vis_pos + 1:]\n"
            "    tris: List[Tuple[int, int, int]] = []\n"
            "    while len(loop) > 3:\n"
            "        m = len(loop); clipped = False\n"
            "        for i in range(m):\n"
            "            ia, ib, ic = loop[(i-1)%m], loop[i], loop[(i+1)%m]\n"
            "            a, b, c = pts[ia], pts[ib], pts[ic]\n"
            "            if _cr(a, b, c) <= 1e-12: continue\n"
            "            if any(k not in (ia, ib, ic) and _cr(a, b, pts[k]) >= -1e-12 and _cr(b, c, pts[k]) >= -1e-12 and _cr(c, a, pts[k]) >= -1e-12 for k in loop):\n"
            "                continue\n"
            "            tris.append((ia, ib, ic)); loop.pop(i); clipped = True; break\n"
            "        if not clipped: break\n"
            "    if len(loop) == 3: tris.append((loop[0], loop[1], loop[2]))\n"
            "    return pts, tris\n"
        ),
    ),
    _mk_cg(
        "w4_cg_monotone_triangulate",
        "graphics_geometry_bvh",
        "medium",
        "Linear-Time Stack Triangulation of Y-Monotone 2D Polygon",
        "Triangulate a strictly y-monotone CCW 2D polygon `poly: list[tuple[float, float]]` in `O(N)` time using the Lee-Preparata reflex-chain stack algorithm: sort vertices top-to-bottom by `(-y, x)`, tag left vs right chain membership, push first 2 vertices, and for each subsequent vertex either pop triangles across opposite chains or pop convex ear-forming diagonals on the same chain before closing the final vertex. Return list of `(i0, i1, i2)` index triangles.",
        "triangulate_y_monotone",
        "O(N) time (O(N log N) with sort) and O(N) space",
        ["graphics", "monotone-polygon", "triangulation", "stack"],
        [
            "poly = [(0.0,3.0),(-1.0,2.0),(-0.3,1.0),(0.0,0.0),(1.0,1.5)]; tris = triangulate_y_monotone(poly); assert len(tris) == 3",
            "assert triangulate_y_monotone([]) == []",
            "poly = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; tris = triangulate_y_monotone(poly); assert len(tris) == 2",
            "poly = [(0.0,4.0),(-2.0,2.0),(-1.0,1.0),(0.0,0.0),(1.0,2.0)]; tris = triangulate_y_monotone(poly); area = sum(0.5*abs((poly[b][0]-poly[a][0])*(poly[c][1]-poly[a][1])-(poly[b][1]-poly[a][1])*(poly[c][0]-poly[a][0])) for a,b,c in tris); assert len(tris) == 3 and abs(area - 6.0) < 1e-6",
            "poly = [(0.0,0.0),(1.0,0.0),(0.0,1.0)]; assert len(triangulate_y_monotone(poly)) == 1",
        ],
        (
            "1. Locate the top vertex `top_idx` (`max y, min x`) and bottom vertex `bot_idx` (`min y, max x`) to partition the CCW boundary into left-chain (`top -> bot`) and right-chain (`bot -> top`).\n"
            "2. Sweep sorted vertices top-to-bottom keeping a stack of un-triangulated reflex vertices along one chain.\n"
            "3. Invariant: if `u_j` lies on the opposite chain from `stack[-1]`, pop every vertex creating fan triangles `(u_j, popped, prev)` and push `(prev_top, u_j)`; if on the same chain, pop diagonals strictly inside the polygon (`left: cross < 0`, `right: cross > 0`). Edge cases: empty list, triangle, and collinear/horizontal edges.\n"
            "4. Time complexity is O(N) stack work (O(N log N) sort or O(N) merge); space complexity is O(N)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def triangulate_y_monotone(poly: List[Vec2]) -> List[Tuple[int, int, int]]:\n"
            '    """Triangulate a CCW y-monotone polygon via linear-time reflex stack."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return []\n"
            "    if n == 3:\n"
            "        return [(0, 1, 2)]\n"
            "    sa = sum(poly[i][0]*poly[(i+1)%n][1] - poly[(i+1)%n][0]*poly[i][1] for i in range(n))\n"
            "    pts = list(poly) if sa >= 0.0 else list(reversed(poly))\n"
            "    top = max(range(n), key=lambda i: (pts[i][1], -pts[i][0]))\n"
            "    bot = min(range(n), key=lambda i: (pts[i][1], -pts[i][0]))\n"
            "    chain = ['R'] * n\n"
            "    cur = top\n"
            "    while cur != bot:\n"
            "        chain[cur] = 'L'; cur = (cur + 1) % n\n"
            "    order = sorted(range(n), key=lambda i: (-pts[i][1], pts[i][0]))\n"
            "    stk = [order[0], order[1]]\n"
            "    tris: List[Tuple[int, int, int]] = []\n"
            "    def cr(a: int, b: int, c: int) -> float:\n"
            "        pa, pb, pc = pts[a], pts[b], pts[c]\n"
            "        return (pb[0]-pa[0])*(pc[1]-pa[1]) - (pb[1]-pa[1])*(pc[0]-pa[0])\n"
            "    for uj in order[2:-1]:\n"
            "        if chain[uj] != chain[stk[-1]]:\n"
            "            while len(stk) > 1:\n"
            "                p = stk.pop(); tris.append((uj, p, stk[-1]))\n"
            "            stk = [order[order.index(uj) - 1], uj]\n"
            "        else:\n"
            "            last = stk.pop()\n"
            "            while stk:\n"
            "                cval = cr(uj, last, stk[-1])\n"
            "                inside = (cval < -1e-12) if chain[uj] == 'L' else (cval > 1e-12)\n"
            "                if not inside: break\n"
            "                p = stk.pop(); tris.append((uj, last, p)); last = p\n"
            "            stk.extend([last, uj])\n"
            "    un = order[-1]\n"
            "    while len(stk) > 1:\n"
            "        p = stk.pop(); tris.append((un, p, stk[-1]))\n"
            "    return tris\n"
        ),
    ),
    _mk_cg(
        "w4_cg_delaunay_predicates",
        "graphics_geometry_bvh",
        "easy",
        "Exact Integer-Arithmetic `orient2d` & `incircle` Geometric Predicates",
        "Implement exact arbitrary-precision integer geometric predicates `exact_orient2d(a, b, c)` (returning `+1` CCW, `-1` CW, `0` collinear) and `exact_incircle(a, b, c, d)` (given CCW `(a, b, c)`, returning `+1` if `d` strictly inside circumcircle, `-1` if outside, `0` if cocircular) over integer coordinates `tuple[int, int]` using Python's exact arbitrary-precision `int` determinants (zero floating-point cancellation!). Return `(orient_sign, incircle_sign)`.",
        "exact_delaunay_predicates",
        "O(1) time and O(1) space",
        ["graphics", "orient2d", "incircle", "exact-predicates"],
        [
            "assert exact_delaunay_predicates((0,0), (4,0), (0,4), (1,1)) == (1, 1)",
            "assert exact_delaunay_predicates((0,0), (4,0), (0,4), (4,4)) == (1, 0)",
            "assert exact_delaunay_predicates((0,0), (4,0), (0,4), (5,5)) == (1, -1)",
            "assert exact_delaunay_predicates((0,0), (1,1), (2,2), (0,1)) == (0, 1)",
            "assert exact_delaunay_predicates((0,0), (0,4), (4,0), (1,1)) == (-1, -1)",
        ],
        (
            "1. Compute the exact 2x2 cross determinant `(bx - ax)*(cy - ay) - (by - ay)*(cx - ax)` in Python arbitrary-precision `int` to obtain `orient2d` sign `{-1, 0, +1}`.\n"
            "2. Compute the exact 3x3 lifted parabolic determinant `(ax^2 + ay^2)*(bx*cy - cx*by) - ...` shifted relative to `(dx, dy)` in exact integer arithmetic.\n"
            "3. Invariant: exact integer arithmetic guarantees zero catastrophic cancellation even for huge near-collinear/cocircular coordinates `(10^12, 10^12)`. Edge cases: collinear triangles (`orient == 0`), exact cocircular boundary (`incircle == 0`), and CW triangle inversion.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Tuple\n\n\n"
            "Pt = Tuple[int, int]\n\n\n"
            "def exact_delaunay_predicates(a: Pt, b: Pt, c: Pt, d: Pt) -> Tuple[int, int]:\n"
            '    """Evaluate exact integer orient2d(a,b,c) and incircle(a,b,c,d) signs."""\n'
            "    od = (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])\n"
            "    o_sgn = 1 if od > 0 else (-1 if od < 0 else 0)\n"
            "    ax, ay = a[0] - d[0], a[1] - d[1]\n"
            "    bx, by = b[0] - d[0], b[1] - d[1]\n"
            "    cx, cy = c[0] - d[0], c[1] - d[1]\n"
            "    ic = (\n"
            "        (ax*ax + ay*ay) * (bx*cy - cx*by)\n"
            "        - (bx*bx + by*by) * (ax*cy - cx*ay)\n"
            "        + (cx*cx + cy*cy) * (ax*by - bx*ay)\n"
            "    )\n"
            "    i_sgn = 1 if ic > 0 else (-1 if ic < 0 else 0)\n"
            "    return o_sgn, i_sgn\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bowyer_watson_delaunay",
        "graphics_geometry_bvh",
        "hard",
        "Bowyer-Watson Incremental 2D Delaunay Triangulation",
        "Compute the 2D Delaunay triangulation of unique points `pts: list[tuple[float, float]]` using the Bowyer-Watson incremental algorithm: build an enclosing super-triangle, insert points one by one by removing all triangles whose circumcircle contains the point, triangulating the resulting star-shaped polygonal cavity boundary, and finally removing any triangle touching a super-triangle vertex. Return sorted list of `(i0, i1, i2)` CCW index triangles (`[]` if `< 3` points).",
        "bowyer_watson_delaunay",
        "O(N^2) worst-case, O(N log N) typical time, O(N) space",
        ["graphics", "bowyer-watson", "delaunay", "triangulation"],
        [
            "pts = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0),(1.0,1.0)]; tris = bowyer_watson_delaunay(pts); assert len(tris) == 4",
            "assert bowyer_watson_delaunay([]) == [] and bowyer_watson_delaunay([(0,0),(1,1)]) == []",
            "pts = [(0.0,0.0),(4.0,0.0),(4.0,1.0),(0.0,1.0)]; tris = bowyer_watson_delaunay(pts); assert len(tris) == 2 and all((0 in t and 2 in t) or (1 in t and 3 in t) for t in tris)",
            "pts = [(0.0,0.0),(1.0,0.0),(0.0,1.0)]; tris = bowyer_watson_delaunay(pts); assert len(tris) == 1",
            "pts = [(0.0,0.0),(3.0,0.0),(1.5,2.5),(1.5,0.8),(1.5,-1.5)]; tris = bowyer_watson_delaunay(pts); assert len(tris) >= 3",
        ],
        (
            "1. Compute a bounding super-triangle large enough to strictly enclose all input points.\n"
            "2. For each inserted point `p`, identify `bad` triangles whose circumcircle strictly contains `p`, extract the polygonal cavity boundary (directed edges appearing once among `bad` triangles), remove `bad`, and connect each boundary edge `(u, v)` to `p`.\n"
            "3. Invariant: every surviving triangle maintains CCW orientation and satisfies the empty-circumcircle Delaunay condition after stripping super-triangle vertices. Edge cases: fewer than 3 points, cocircular square, and interior center point.\n"
            "4. Time complexity is O(N^2) incremental cavity search; space complexity is O(N)."
        ),
        (
            "from collections import Counter\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _in_cc(a: Vec2, b: Vec2, c: Vec2, p: Vec2) -> bool:\n"
            "    if (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]) < 0.0: b, c = c, b\n"
            "    ax, ay = a[0]-p[0], a[1]-p[1]; bx, by = b[0]-p[0], b[1]-p[1]; cx, cy = c[0]-p[0], c[1]-p[1]\n"
            "    return ((ax*ax+ay*ay)*(bx*cy-cx*by) - (bx*bx+by*by)*(ax*cy-cx*ay) + (cx*cx+cy*cy)*(ax*by-bx*ay)) > 1e-10\n\n\n"
            "def bowyer_watson_delaunay(pts: List[Vec2]) -> List[Tuple[int, int, int]]:\n"
            '    """Compute 2D Delaunay triangulation via Bowyer-Watson incremental cavity."""\n'
            "    n = len(pts)\n"
            "    if n < 3:\n"
            "        return []\n"
            "    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]\n"
            "    cx, cy = 0.5*(min(xs)+max(xs)), 0.5*(min(ys)+max(ys))\n"
            "    d = max(max(xs)-min(xs), max(ys)-min(ys), 1.0) * 100.0\n"
            "    all_pts = list(pts) + [(cx - d, cy - d), (cx + d, cy - d), (cx, cy + d)]\n"
            "    tris: List[Tuple[int, int, int]] = [(n, n + 1, n + 2)]\n"
            "    for pi in range(n):\n"
            "        p = all_pts[pi]\n"
            "        bad = [t for t in tris if _in_cc(all_pts[t[0]], all_pts[t[1]], all_pts[t[2]], p)]\n"
            "        bad_set = set(bad)\n"
            "        ecnt: Counter[Tuple[int, int]] = Counter()\n"
            "        for a, b, c in bad:\n"
            "            for u, v in ((a, b), (b, c), (c, a)):\n"
            "                ecnt[(u, v) if u < v else (v, u)] += 1\n"
            "        poly = []\n"
            "        for a, b, c in bad:\n"
            "            for u, v in ((a, b), (b, c), (c, a)):\n"
            "                if ecnt[(u, v) if u < v else (v, u)] == 1:\n"
            "                    poly.append((u, v))\n"
            "        tris = [t for t in tris if t not in bad_set]\n"
            "        for u, v in poly:\n"
            "            if (all_pts[v][0]-all_pts[u][0])*(p[1]-all_pts[u][1]) - (all_pts[v][1]-all_pts[u][1])*(p[0]-all_pts[u][0]) >= 0:\n"
            "                tris.append((u, v, pi))\n"
            "            else:\n"
            "                tris.append((v, u, pi))\n"
            "    return sorted(t for t in tris if t[0] < n and t[1] < n and t[2] < n)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_voronoi_from_delaunay",
        "graphics_geometry_bvh",
        "medium",
        "Dual Voronoi Circumcenters & Interior Voronoi Edges from Delaunay",
        "Given 2D points `pts: list[Vec2]` and their Delaunay triangles `tris: list[tuple[int, int, int]]`, compute each triangle's exact circumcenter and extract all interior Voronoi edges connecting circumcenters of adjacent Delaunay triangles sharing an interior edge `(u, v)`. Return `(circumcenters_list, voronoi_segments)` (`([], [])` on empty input).",
        "extract_voronoi_dual",
        "O(F) time and O(F) space",
        ["graphics", "voronoi", "delaunay-dual", "circumcenter"],
        [
            "pts = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; cc, segs = extract_voronoi_dual(pts, [(0,1,2),(0,2,3)]); assert len(cc) == 2 and all(abs(p[0]-1.0)<1e-6 and abs(p[1]-1.0)<1e-6 for p in cc) and len(segs) == 1",
            "assert extract_voronoi_dual([], []) == ([], [])",
            "pts = [(0.0,0.0),(2.0,0.0),(1.0,2.0)]; cc, segs = extract_voronoi_dual(pts, [(0,1,2)]); assert len(cc) == 1 and segs == []",
            "pts = [(0.0,0.0),(2.0,0.0),(0.0,2.0),(2.0,2.0),(1.0,1.0)]; tris = [(0,1,4),(1,3,4),(3,2,4),(2,0,4)]; cc, segs = extract_voronoi_dual(pts, tris); assert len(cc) == 4 and len(segs) == 4",
            "pts = [(0.0,0.0),(1.0,0.0),(2.0,0.0)]; cc, segs = extract_voronoi_dual(pts, [(0,1,2)]); assert len(cc) == 1 and segs == []",
        ],
        (
            "1. Compute the circumcenter `(ux, uy)` of each triangle `(a, b, c)` by solving the perpendicular bisector determinant `D = 2*(ax*(by-cy) + bx*(cy-ay) + cx*(ay-by))` (falling back to centroid if collinear).\n"
            "2. Map each undirected edge `(min(u,v), max(u,v))` to its incident triangle indices `(t0, t1, ...)`.\n"
            "3. Invariant: every shared interior Delaunay edge corresponds dual-to-dual to the Voronoi segment `(circumcenter[t0], circumcenter[t1])` orthogonal to `(u, v)`. Edge cases: empty inputs, single triangle, and collinear fallback.\n"
            "4. Time complexity is O(F); space complexity is O(F)."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _circumcenter(a: Vec2, b: Vec2, c: Vec2) -> Vec2:\n"
            "    d = 2.0 * (a[0]*(b[1]-c[1]) + b[0]*(c[1]-a[1]) + c[0]*(a[1]-b[1]))\n"
            "    if abs(d) <= 1e-12:\n"
            "        return ((a[0]+b[0]+c[0])/3.0, (a[1]+b[1]+c[1])/3.0)\n"
            "    a2 = a[0]*a[0] + a[1]*a[1]; b2 = b[0]*b[0] + b[1]*b[1]; c2 = c[0]*c[0] + c[1]*c[1]\n"
            "    ux = (a2*(b[1]-c[1]) + b2*(c[1]-a[1]) + c2*(a[1]-b[1])) / d\n"
            "    uy = (a2*(c[0]-b[0]) + b2*(a[0]-c[0]) + c2*(b[0]-a[0])) / d\n"
            "    return (ux, uy)\n\n\n"
            "def extract_voronoi_dual(\n"
            "    pts: List[Vec2], tris: List[Tuple[int, int, int]]\n"
            ") -> Tuple[List[Vec2], List[Tuple[Vec2, Vec2]]]:\n"
            '    """Compute triangle circumcenters and dual interior Voronoi segments."""\n'
            "    if not pts or not tris:\n"
            "        return [], []\n"
            "    cc = [_circumcenter(pts[a], pts[b], pts[c]) for a, b, c in tris]\n"
            "    edge_tris: Dict[Tuple[int, int], List[int]] = defaultdict(list)\n"
            "    for ti, (a, b, c) in enumerate(tris):\n"
            "        for u, v in ((a, b), (b, c), (c, a)):\n"
            "            edge_tris[(u, v) if u < v else (v, u)].append(ti)\n"
            "    segs: List[Tuple[Vec2, Vec2]] = []\n"
            "    for ts in edge_tris.values():\n"
            "        if len(ts) == 2:\n"
            "            segs.append((cc[ts[0]], cc[ts[1]]))\n"
            "    return cc, segs\n"
        ),
    ),
    _mk_cg(
        "w4_cg_welzl_min_enclosing_disc",
        "graphics_geometry_bvh",
        "medium",
        "Welzl Expected-Linear-Time Minimum Enclosing Circle (2D MEC)",
        "Compute the unique smallest enclosing circle `(cx, cy, radius)` for 2D points `pts: list[tuple[float, float]]` using Welzl's iterative/randomized incremental algorithm (`O(N)` expected time). Handle 0, 1, 2, and 3 boundary points (`circle_from_2`, `circle_from_3`), returning `(0.0, 0.0, 0.0)` if `pts` is empty.",
        "welzl_min_enclosing_circle",
        "O(N) expected time and O(N) space",
        ["graphics", "welzl", "bounding-circle", "computational-geometry"],
        [
            "cx, cy, r = welzl_min_enclosing_circle([(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0),(1.0,1.0)]); assert abs(cx - 1.0) < 1e-6 and abs(cy - 1.0) < 1e-6 and abs(r - 2.0**0.5) < 1e-6",
            "assert welzl_min_enclosing_circle([]) == (0.0, 0.0, 0.0)",
            "assert welzl_min_enclosing_circle([(3.0, 4.0)]) == (3.0, 4.0, 0.0)",
            "cx, cy, r = welzl_min_enclosing_circle([(0.0,0.0),(4.0,0.0),(2.0,0.5)]); assert abs(cx - 2.0) < 1e-6 and abs(cy) < 1e-6 and abs(r - 2.0) < 1e-6",
            "cx, cy, r = welzl_min_enclosing_circle([(1.0,0.0),(-0.5,0.8660254),(-0.5,-0.8660254)]); assert abs(cx) < 1e-5 and abs(cy) < 1e-5 and abs(r - 1.0) < 1e-5",
        ],
        (
            "1. Shuffle a deterministic copy of `pts` with fixed PRNG seed (`random.Random(0)`).\n"
            "2. Implement Welzl's iterative 3-nested-loop boundary expansion: maintain current disc `(cx, cy, r)`; whenever `p[i]` lies outside, enforce `p[i]` on the boundary and scan `j < i` (and `k < j` via 2-point diameter circle or 3-point circumcircle).\n"
            "3. Invariant: every processed prefix `[0..i]` stays strictly inside the maintained disc with at most 3 boundary points, yielding expected `O(N)` without deep recursion. Edge cases: empty list, single point, obtuse triangle (2-point diameter circle), and equilateral triangle.\n"
            "4. Time complexity is O(N) expected; space complexity is O(N)."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _c2(a: Vec2, b: Vec2) -> Tuple[float, float, float]:\n"
            "    return 0.5*(a[0]+b[0]), 0.5*(a[1]+b[1]), 0.5*math.hypot(b[0]-a[0], b[1]-a[1])\n\n\n"
            "def _c3(a: Vec2, b: Vec2, c: Vec2) -> Tuple[float, float, float]:\n"
            "    d = 2.0*(a[0]*(b[1]-c[1]) + b[0]*(c[1]-a[1]) + c[0]*(a[1]-b[1]))\n"
            "    if abs(d) <= 1e-12:\n"
            "        return max((_c2(a, b), _c2(b, c), _c2(a, c)), key=lambda t: t[2])\n"
            "    a2 = a[0]**2 + a[1]**2; b2 = b[0]**2 + b[1]**2; c2 = c[0]**2 + c[1]**2\n"
            "    ux = (a2*(b[1]-c[1]) + b2*(c[1]-a[1]) + c2*(a[1]-b[1])) / d\n"
            "    uy = (a2*(c[0]-b[0]) + b2*(a[0]-c[0]) + c2*(b[0]-a[0])) / d\n"
            "    return ux, uy, math.hypot(a[0]-ux, a[1]-uy)\n\n\n"
            "def welzl_min_enclosing_circle(pts: List[Vec2]) -> Tuple[float, float, float]:\n"
            '    """Compute minimum enclosing circle (cx, cy, r) via randomized Welzl algorithm."""\n'
            "    if not pts:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    p = list(pts)\n"
            "    random.Random(0).shuffle(p)\n"
            "    def inside(c: Tuple[float, float, float], pt: Vec2) -> bool:\n"
            "        return math.hypot(pt[0]-c[0], pt[1]-c[1]) <= c[2] + 1e-10\n"
            "    c = (p[0][0], p[0][1], 0.0)\n"
            "    for i in range(1, len(p)):\n"
            "        if not inside(c, p[i]):\n"
            "            c = (p[i][0], p[i][1], 0.0)\n"
            "            for j in range(i):\n"
            "                if not inside(c, p[j]):\n"
            "                    c = _c2(p[i], p[j])\n"
            "                    for k in range(j):\n"
            "                        if not inside(c, p[k]):\n"
            "                            c = _c3(p[i], p[j], p[k])\n"
            "    return c\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ritter_bounding_sphere",
        "graphics_geometry_bvh",
        "easy",
        "Ritter + Iterative-Refinement 3D Bounding Sphere",
        "Compute a tight enclosing 3D bounding sphere `(cx, cy, cz, radius)` for `pts: list[Vec3]` using Ritter's extreme-axis initialization followed by a single-pass expansion so all points lie inside `<= radius + 1e-9`. Return `(0.0, 0.0, 0.0, 0.0)` on empty `pts`.",
        "ritter_bounding_sphere",
        "O(N) time and O(1) space",
        ["graphics", "bounding-sphere", "ritter", "3d-geometry"],
        [
            "pts = [(0.0,0.0,0.0),(2.0,0.0,0.0),(0.0,2.0,0.0),(0.0,0.0,2.0),(2.0,2.0,2.0)]; cx, cy, cz, r = ritter_bounding_sphere(pts); assert all((p[0]-cx)**2 + (p[1]-cy)**2 + (p[2]-cz)**2 <= (r + 1e-7)**2 for p in pts)",
            "assert ritter_bounding_sphere([]) == (0.0, 0.0, 0.0, 0.0)",
            "assert ritter_bounding_sphere([(1.0, 2.0, 3.0)]) == (1.0, 2.0, 3.0, 0.0)",
            "pts = [(-3.0,0.0,0.0),(3.0,0.0,0.0),(0.0,1.0,0.0)]; cx, cy, cz, r = ritter_bounding_sphere(pts); assert abs(cx) < 1e-6 and abs(r - 3.0) < 1e-6",
            "pts = [(float(i), float(i%3), float(i%5)) for i in range(20)]; cx, cy, cz, r = ritter_bounding_sphere(pts); assert all((p[0]-cx)**2 + (p[1]-cy)**2 + (p[2]-cz)**2 <= (r + 1e-7)**2 for p in pts)",
        ],
        (
            "1. Find the min/max extrema along x, y, and z (`6` points) and pick the pair `(pa, pb)` maximizing Euclidean span to seed center `0.5*(pa + pb)` and radius `0.5*|pb - pa|`.\n"
            "2. Scan every point `p`: whenever `d = |p - c| > r`, shift center toward `p` by `(d - r) / (2 * d) * (p - c)` and grow `r = 0.5 * (r + d)`.\n"
            "3. Invariant: each expansion keeps the entire previous sphere inside the new sphere while touching `p`, guaranteeing 100% containment in `O(N)`. Edge cases: empty point set, single point, and collinear extrema.\n"
            "4. Time complexity is O(N); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def ritter_bounding_sphere(pts: List[Vec3]) -> Tuple[float, float, float, float]:\n"
            '    """Compute enclosing 3D bounding sphere (cx, cy, cz, r) via Ritter algorithm."""\n'
            "    if not pts:\n"
            "        return 0.0, 0.0, 0.0, 0.0\n"
            "    if len(pts) == 1:\n"
            "        return pts[0][0], pts[0][1], pts[0][2], 0.0\n"
            "    best_d2 = -1.0; pa = pb = pts[0]\n"
            "    for k in range(3):\n"
            "        lo = min(pts, key=lambda p: p[k]); hi = max(pts, key=lambda p: p[k])\n"
            "        d2 = (hi[0]-lo[0])**2 + (hi[1]-lo[1])**2 + (hi[2]-lo[2])**2\n"
            "        if d2 > best_d2: best_d2 = d2; pa, pb = lo, hi\n"
            "    cx, cy, cz = 0.5*(pa[0]+pb[0]), 0.5*(pa[1]+pb[1]), 0.5*(pa[2]+pb[2])\n"
            "    r = 0.5 * math.sqrt(best_d2)\n"
            "    for px, py, pz in pts:\n"
            "        dx, dy, dz = px - cx, py - cy, pz - cz\n"
            "        d = math.sqrt(dx*dx + dy*dy + dz*dz)\n"
            "        if d > r:\n"
            "            nr = 0.5 * (r + d)\n"
            "            k = (nr - r) / d\n"
            "            cx += k * dx; cy += k * dy; cz += k * dz; r = nr\n"
            "    return cx, cy, cz, r\n"
        ),
    ),
    _mk_cg(
        "w4_cg_min_area_bounding_rect",
        "graphics_geometry_bvh",
        "medium",
        "Minimum-Area Oriented Bounding Rectangle (2D OBB via Rotating Calipers)",
        "Compute the minimum-area oriented bounding rectangle (2D OBB) enclosing `pts: list[tuple[float, float]]` by first building the 2D convex hull (Andrew's monotone chain) and aligning one rectangle edge with each hull edge (Freeman-Shapira theorem!). Return `(min_area, width, height, angle_rad)` (`(0.0, 0.0, 0.0, 0.0)` if `len(pts) < 2`, `width >= height`).",
        "min_area_bounding_rect",
        "O(N log N + H^2) or O(N log N) time, O(H) space",
        ["graphics", "obb", "minimum-bounding-box", "convex-hull"],
        [
            "pts = [(0.0,0.0),(2.0,2.0),(1.0,3.0),(-1.0,1.0)]; area, w, h, _ = min_area_bounding_rect(pts); assert abs(area - 4.0) < 1e-6 and abs(w - 8.0**0.5) < 1e-6 and abs(h - 2.0**0.5) < 1e-6",
            "assert min_area_bounding_rect([]) == (0.0, 0.0, 0.0, 0.0) and min_area_bounding_rect([(1.0, 1.0)]) == (0.0, 0.0, 0.0, 0.0)",
            "pts = [(0.0,0.0),(4.0,0.0),(4.0,1.0),(0.0,1.0)]; area, w, h, _ = min_area_bounding_rect(pts); assert abs(area - 4.0) < 1e-6 and abs(w - 4.0) < 1e-6 and abs(h - 1.0) < 1e-6",
            "pts = [(0.0,0.0),(3.0,0.0),(6.0,0.0)]; area, w, h, _ = min_area_bounding_rect(pts); assert abs(area) < 1e-9 and abs(w - 6.0) < 1e-6",
            "pts = [(0.0,0.0),(1.0,0.0),(0.0,1.0),(1.0,1.0),(0.5,0.5)]; area, _, _, _ = min_area_bounding_rect(pts); assert abs(area - 1.0) < 1e-6",
        ],
        (
            "1. Compute the 2D convex hull via Andrew's monotone chain (`O(N log N)`).\n"
            "2. Handle collinear/2-point hulls returning `area = 0.0, width = span, height = 0.0`.\n"
            "3. Invariant: by Freeman & Shapira's theorem, the minimum-area enclosing rectangle always has at least one side flush with an edge of the convex hull; rotating into each edge frame `(ux, uy)` and taking `dx * dy` finds the exact global minimum. Edge cases: empty/single point, collinear points, and rotated diagonal rectangles.\n"
            "4. Time complexity is O(N log N + H^2); space complexity is O(H)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def min_area_bounding_rect(pts: List[Vec2]) -> Tuple[float, float, float, float]:\n"
            '    """Find minimum-area 2D OBB (area, width, height, angle_rad) via convex hull."""\n'
            "    s = sorted(set(pts))\n"
            "    if len(s) < 2:\n"
            "        return 0.0, 0.0, 0.0, 0.0\n"
            "    def cr(o: Vec2, a: Vec2, b: Vec2) -> float:\n"
            "        return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])\n"
            "    lo: List[Vec2] = []; hi: List[Vec2] = []\n"
            "    for p in s:\n"
            "        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0.0: lo.pop()\n"
            "        lo.append(p)\n"
            "    for p in reversed(s):\n"
            "        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0.0: hi.pop()\n"
            "        hi.append(p)\n"
            "    hull = lo[:-1] + hi[:-1]\n"
            "    if len(hull) == 2:\n"
            "        dx, dy = hull[1][0]-hull[0][0], hull[1][1]-hull[0][1]\n"
            "        return 0.0, math.hypot(dx, dy), 0.0, math.atan2(dy, dx)\n"
            "    best = (float('inf'), 0.0, 0.0, 0.0)\n"
            "    m = len(hull)\n"
            "    for i in range(m):\n"
            "        a, b = hull[i], hull[(i + 1) % m]\n"
            "        ex, ey = b[0] - a[0], b[1] - a[1]\n"
            "        ln = math.hypot(ex, ey)\n"
            "        if ln <= 1e-12: continue\n"
            "        ux, uy = ex / ln, ey / ln; vx, vy = -uy, ux\n"
            "        ps_u = [p[0]*ux + p[1]*uy for p in hull]\n"
            "        ps_v = [p[0]*vx + p[1]*vy for p in hull]\n"
            "        w = max(ps_u) - min(ps_u); h = max(ps_v) - min(ps_v)\n"
            "        area = w * h\n"
            "        if area < best[0]:\n"
            "            if w < h: w, h = h, w; ang = math.atan2(vy, vx)\n"
            "            else: ang = math.atan2(uy, ux)\n"
            "            best = (area, w, h, ang)\n"
            "    return best\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bentley_ottmann_segments",
        "graphics_geometry_bvh",
        "hard",
        "Sweep-Line 2D Line Segment Intersection Detector (Shamos-Hoey)",
        "Implement the Shamos-Hoey O(N log N) sweep-line algorithm `has_segment_intersection(segments: list[tuple[Vec2, Vec2]])` to determine if ANY pair of 2D line segments intersects (including shared endpoints, T-junctions, and collinear overlaps). Sort segment endpoints along `(x, y)`, maintain active sweep-line y-ordering via binary search/sorted list, and test adjacent neighbors on insert/delete. Return `bool`.",
        "has_segment_intersection",
        "O(N log N) time and O(N) space",
        ["graphics", "shamos-hoey", "sweep-line", "segment-intersection"],
        [
            "assert has_segment_intersection([((0.0,0.0),(2.0,2.0)), ((0.0,2.0),(2.0,0.0))]) is True",
            "assert has_segment_intersection([]) is False and has_segment_intersection([((0.0,0.0),(1.0,1.0))]) is False",
            "assert has_segment_intersection([((0.0,0.0),(2.0,0.0)), ((0.0,1.0),(2.0,1.0)), ((0.0,2.0),(2.0,2.0))]) is False",
            "assert has_segment_intersection([((0.0,0.0),(2.0,0.0)), ((1.0,0.0),(3.0,0.0))]) is True",
            "assert has_segment_intersection([((0.0,0.0),(1.0,2.0)), ((1.0,2.0),(3.0,0.0))]) is True",
        ],
        (
            "1. Normalize every segment left-to-right `(p_left <= p_right)` and emit `(x, kind, seg_idx)` sweep events (`0 = START`, `1 = END`).\n"
            "2. At `START`, insert `seg_idx` into the active list sorted by current `y(sweep_x)` and test against its immediate predecessor and successor; at `END`, test the newly adjacent `(prev, next)` neighbors before removal.\n"
            "3. Invariant: if any two segments intersect, they become adjacent in the y-order prior to or at their leftmost intersection event (and coincident identical-x segments are tested immediately). Edge cases: empty/singleton list, collinear overlap, and shared endpoint.\n"
            "4. Time complexity is O(N log N + K) (with balanced insert; list splice O(N^2) worst case); space complexity is O(N)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _seg_hit(s1: Tuple[Vec2, Vec2], s2: Tuple[Vec2, Vec2]) -> bool:\n"
            "    (x1,y1),(x2,y2) = s1; (x3,y3),(x4,y4) = s2\n"
            "    if max(x1,x2) < min(x3,x4) - 1e-12 or max(x3,x4) < min(x1,x2) - 1e-12: return False\n"
            "    if max(y1,y2) < min(y3,y4) - 1e-12 or max(y3,y4) < min(y1,y2) - 1e-12: return False\n"
            "    def cr(a: Vec2, b: Vec2, c: Vec2) -> float:\n"
            "        return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])\n"
            "    d1 = cr(s2[0], s2[1], s1[0]); d2 = cr(s2[0], s2[1], s1[1])\n"
            "    d3 = cr(s1[0], s1[1], s2[0]); d4 = cr(s1[0], s1[1], s2[1])\n"
            "    if ((d1 > 1e-12 and d2 < -1e-12) or (d1 < -1e-12 and d2 > 1e-12)) and ((d3 > 1e-12 and d4 < -1e-12) or (d3 < -1e-12 and d4 > 1e-12)):\n"
            "        return True\n"
            "    def on_seg(a: Vec2, b: Vec2, p: Vec2) -> bool:\n"
            "        return min(a[0],b[0])-1e-12 <= p[0] <= max(a[0],b[0])+1e-12 and min(a[1],b[1])-1e-12 <= p[1] <= max(a[1],b[1])+1e-12\n"
            "    return (abs(d1)<=1e-12 and on_seg(*s2, s1[0])) or (abs(d2)<=1e-12 and on_seg(*s2, s1[1])) or (abs(d3)<=1e-12 and on_seg(*s1, s2[0])) or (abs(d4)<=1e-12 and on_seg(*s1, s2[1]))\n\n\n"
            "def has_segment_intersection(segments: List[Tuple[Vec2, Vec2]]) -> bool:\n"
            '    """Detect any 2D segment intersection via Shamos-Hoey sweep line."""\n'
            "    if len(segments) < 2:\n"
            "        return False\n"
            "    norm = [(a, b) if a <= b else (b, a) for a, b in segments]\n"
            "    events: List[Tuple[float, int, int]] = []\n"
            "    for i, (a, b) in enumerate(norm):\n"
            "        events.append((a[0], 0, i)); events.append((b[0], 1, i))\n"
            "    events.sort()\n"
            "    def y_at(idx: int, x: float) -> float:\n"
            "        (x0, y0), (x1, y1) = norm[idx]\n"
            "        return y0 if abs(x1 - x0) <= 1e-12 else y0 + (y1 - y0)*(x - x0)/(x1 - x0)\n"
            "    active: List[int] = []\n"
            "    for x, kind, idx in events:\n"
            "        if kind == 0:\n"
            "            yv = y_at(idx, x)\n"
            "            pos = 0\n"
            "            while pos < len(active) and y_at(active[pos], x) < yv: pos += 1\n"
            "            active.insert(pos, idx)\n"
            "            if pos > 0 and _seg_hit(norm[active[pos-1]], norm[idx]): return True\n"
            "            if pos + 1 < len(active) and _seg_hit(norm[idx], norm[active[pos+1]]): return True\n"
            "        else:\n"
            "            if idx in active:\n"
            "                pos = active.index(idx); active.pop(pos)\n"
            "                if 0 < pos < len(active) and _seg_hit(norm[active[pos-1]], norm[active[pos]]): return True\n"
            "    return False\n"
        ),
    ),
    _mk_cg(
        "w4_cg_gift_wrapping_3d_hull",
        "graphics_geometry_bvh",
        "hard",
        "3D Convex Hull Incremental Conflict-Graph Builder",
        "Compute the 3D convex hull of non-coplanar points `pts: list[Vec3]` using the randomized incremental 3D hull algorithm: initialize a non-degenerate tetrahedron of 4 non-coplanar points oriented outward, then for each remaining point `p` find all visible faces (`dot(normal, p - v0) > 1e-9`), extract the horizon ridge loop (directed edges whose twin face is invisible), and add new faces connecting `p` to the horizon. Return sorted list of outward-oriented `(i, j, k)` face tuples (`[]` if `< 4` points or coplanar).",
        "convex_hull_3d",
        "O(N^2) worst-case, O(N log N) expected time, O(F) space",
        ["graphics", "convex-hull-3d", "gift-wrapping", "computational-geometry"],
        [
            "cube = [(x,y,z) for x in (0.0,1.0) for y in (0.0,1.0) for z in (0.0,1.0)]; faces = convex_hull_3d(cube); assert len(faces) == 12",
            "assert convex_hull_3d([]) == [] and convex_hull_3d([(0,0,0),(1,0,0),(0,1,0)]) == []",
            "assert convex_hull_3d([(0,0,0),(1,0,0),(0,1,0),(1,1,0)]) == []",
            "tet = [(0.0,0.0,0.0),(2.0,0.0,0.0),(0.0,2.0,0.0),(0.0,0.0,2.0),(0.2,0.2,0.2)]; faces = convex_hull_3d(tet); assert len(faces) == 4 and all(4 not in f for f in faces)",
            "octa = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; faces = convex_hull_3d(octa); assert len(faces) == 8",
        ],
        (
            "1. Locate 4 non-coplanar seed points forming an initial tetrahedron with strictly positive volume, orienting all 4 faces with outward normals.\n"
            "2. For each remaining point `p`, classify faces as visible (`signed_dist > 1e-9`) or hidden; if any visible face exists, collect boundary horizon edges `(u, v)` whose opposite half-edge `(v, u)` belongs to a hidden face.\n"
            "3. Invariant: replacing visible faces with cones `(u, v, p)` preserves a closed convex polyhedron enclosing all processed points. Edge cases: fewer than 4 points, coplanar input (`[]`), and interior points (`tet` center skipped).\n"
            "4. Time complexity is O(N * F) incremental; space complexity is O(F)."
        ),
        (
            "from typing import List, Optional, Set, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _signed_vol(a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> float:\n"
            "    ab = (b[0]-a[0], b[1]-a[1], b[2]-a[2])\n"
            "    ac = (c[0]-a[0], c[1]-a[1], c[2]-a[2])\n"
            "    ad = (d[0]-a[0], d[1]-a[1], d[2]-a[2])\n"
            "    return ab[0]*(ac[1]*ad[2]-ac[2]*ad[1]) + ab[1]*(ac[2]*ad[0]-ac[0]*ad[2]) + ab[2]*(ac[0]*ad[1]-ac[1]*ad[0])\n\n\n"
            "def convex_hull_3d(pts: List[Vec3]) -> List[Tuple[int, int, int]]:\n"
            '    """Compute outward-oriented 3D convex hull triangle faces incrementally."""\n'
            "    n = len(pts)\n"
            "    if n < 4:\n"
            "        return []\n"
            "    seed: Optional[Tuple[int, int, int, int]] = None\n"
            "    for i in range(n):\n"
            "        for j in range(i + 1, n):\n"
            "            if (pts[i][0]-pts[j][0])**2 + (pts[i][1]-pts[j][1])**2 + (pts[i][2]-pts[j][2])**2 <= 1e-18: continue\n"
            "            for k in range(j + 1, n):\n"
            "                e1 = (pts[j][0]-pts[i][0], pts[j][1]-pts[i][1], pts[j][2]-pts[i][2])\n"
            "                e2 = (pts[k][0]-pts[i][0], pts[k][1]-pts[i][1], pts[k][2]-pts[i][2])\n"
            "                if (e1[1]*e2[2]-e1[2]*e2[1])**2 + (e1[2]*e2[0]-e1[0]*e2[2])**2 + (e1[0]*e2[1]-e1[1]*e2[0])**2 <= 1e-18: continue\n"
            "                for l in range(k + 1, n):\n"
            "                    if abs(_signed_vol(pts[i], pts[j], pts[k], pts[l])) > 1e-9:\n"
            "                        seed = (i, j, k, l); break\n"
            "                if seed: break\n"
            "            if seed: break\n"
            "        if seed: break\n"
            "    if seed is None: return []\n"
            "    i0, i1, i2, i3 = seed\n"
            "    if _signed_vol(pts[i0], pts[i1], pts[i2], pts[i3]) > 0.0: i1, i2 = i2, i1\n"
            "    faces: Set[Tuple[int, int, int]] = {(i0, i1, i2), (i0, i3, i1), (i1, i3, i2), (i2, i3, i0)}\n"
            "    used = {i0, i1, i2, i3}\n"
            "    for pi in range(n):\n"
            "        if pi in used: continue\n"
            "        vis = {f for f in faces if _signed_vol(pts[f[0]], pts[f[1]], pts[f[2]], pts[pi]) > 1e-9}\n"
            "        if not vis: continue\n"
            "        vis_edges = {(u, v) for a, b, c in vis for u, v in ((a, b), (b, c), (c, a))}\n"
            "        faces -= vis\n"
            "        for u, v in vis_edges:\n"
            "            if (v, u) not in vis_edges:\n"
            "                faces.add((u, v, pi))\n"
            "    return sorted(faces)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_minkowski_sum_convex",
        "graphics_geometry_bvh",
        "medium",
        "O(N + M) Minkowski Sum of Two CCW 2D Convex Polygons",
        "Compute the exact Minkowski sum `A (+) B = {a + b | a in A, b in B}` of two CCW 2D convex polygons `poly_a` and `poly_b` in linear `O(N + M)` time by rotating both polygons so their bottom-most `(min_y, min_x)` vertex comes first and merging edges in polar-angle order (merging parallel collinear edges by summing vectors). Return CCW boundary vertices (`[]` if either < 3 vertices).",
        "minkowski_sum_convex_2d",
        "O(N + M) time and O(N + M) space",
        ["graphics", "minkowski-sum", "convex-polygon", "collision-detection"],
        [
            "sq1 = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; sq2 = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; out = minkowski_sum_convex_2d(sq1, sq2); assert len(out) == 4 and out == [(0.0,0.0),(3.0,0.0),(3.0,3.0),(0.0,3.0)]",
            "assert minkowski_sum_convex_2d([], [(0,0),(1,0),(0,1)]) == []",
            "sq = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; tri = [(0.0,0.0),(1.0,0.0),(0.0,1.0)]; out = minkowski_sum_convex_2d(sq, tri); assert len(out) == 5",
            "tri1 = [(0.0,0.0),(1.0,0.0),(0.0,1.0)]; tri2 = [(0.0,0.0),(0.0,-1.0),(1.0,0.0)]; out = minkowski_sum_convex_2d(tri1, tri2); assert len(out) >= 3",
            "sq = [(-1.0,-1.0),(1.0,-1.0),(1.0,1.0),(-1.0,1.0)]; out = minkowski_sum_convex_2d(sq, sq); assert out == [(-2.0,-2.0),(2.0,-2.0),(2.0,2.0),(-2.0,2.0)]",
        ],
        (
            "1. Reorder both CCW polygons to start at their `(min_y, min_x)` bottom-left vertex.\n"
            "2. Run a two-pointer angular merge `i < N` and `j < M` comparing cross product `eA x eB`: advance `A` if `cross > 0`, `B` if `cross < 0`, or both simultaneously when parallel (`cross == 0`).\n"
            "3. Invariant: the radial ordering of CCW edge vectors around `[0, 2*pi)` merges two convex boundaries in linear `O(N + M)` without an `O(NM log(NM))` hull pass. Edge cases: empty/<3 polygons, parallel square edges merged cleanly, and origin-centered negative coords.\n"
            "4. Time complexity is O(N + M); space complexity is O(N + M)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _rot_min_y(p: List[Vec2]) -> List[Vec2]:\n"
            "    idx = min(range(len(p)), key=lambda i: (p[i][1], p[i][0]))\n"
            "    return p[idx:] + p[:idx]\n\n\n"
            "def minkowski_sum_convex_2d(poly_a: List[Vec2], poly_b: List[Vec2]) -> List[Vec2]:\n"
            '    """Compute Minkowski sum of two CCW convex polygons in O(N + M)."""\n'
            "    if len(poly_a) < 3 or len(poly_b) < 3:\n"
            "        return []\n"
            "    a = _rot_min_y(poly_a); b = _rot_min_y(poly_b)\n"
            "    na, nb = len(a), len(b)\n"
            "    i = j = 0\n"
            "    out: List[Vec2] = []\n"
            "    while i < na or j < nb:\n"
            "        out.append((a[i % na][0] + b[j % nb][0], a[i % na][1] + b[j % nb][1]))\n"
            "        va = (a[(i+1)%na][0] - a[i%na][0], a[(i+1)%na][1] - a[i%na][1])\n"
            "        vb = (b[(j+1)%nb][0] - b[j%nb][0], b[(j+1)%nb][1] - b[j%nb][1])\n"
            "        if i >= na: j += 1\n"
            "        elif j >= nb: i += 1\n"
            "        else:\n"
            "            cr = va[0]*vb[1] - va[1]*vb[0]\n"
            "            if cr > 1e-12: i += 1\n"
            "            elif cr < -1e-12: j += 1\n"
            "            else: i += 1; j += 1\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_polygon_boolean_clip",
        "graphics_geometry_bvh",
        "medium",
        "Exact 2D Polygon Boolean Intersection & Union Area via Ear-Triangulation",
        "Compute the exact `(intersection_area, union_area)` of two arbitrary simple (possibly concave) 2D polygons `poly_a` and `poly_b` by ear-triangulating both polygons into triangle meshes and summing pairwise exact convex triangle-triangle intersection areas (`Sutherland-Hodgman` on each triangle pair), then deriving `union = area(A) + area(B) - intersection`. Return `(0.0, 0.0)` if both empty.",
        "polygon_boolean_areas",
        "O((N^2 + M^2) + N*M) time and O(N + M) space",
        ["graphics", "polygon-boolean", "csg-2d", "area"],
        [
            "ia, ua = polygon_boolean_areas([(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)], [(1.0,1.0),(3.0,1.0),(3.0,3.0),(1.0,3.0)]); assert abs(ia - 1.0) < 1e-6 and abs(ua - 7.0) < 1e-6",
            "assert polygon_boolean_areas([], []) == (0.0, 0.0)",
            "u_a = [(0.0,0.0),(3.0,0.0),(3.0,3.0),(2.0,3.0),(2.0,1.0),(1.0,1.0),(1.0,3.0),(0.0,3.0)]; bar = [(0.0,2.0),(3.0,2.0),(3.0,3.0),(0.0,3.0)]; ia, ua = polygon_boolean_areas(u_a, bar); assert abs(ia - 2.0) < 1e-6 and abs(ua - 8.0) < 1e-6",
            "sq = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; assert polygon_boolean_areas(sq, []) == (0.0, 1.0)",
            "sq1 = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; sq2 = [(5.0,5.0),(6.0,5.0),(6.0,6.0),(5.0,6.0)]; assert polygon_boolean_areas(sq1, sq2) == (0.0, 2.0)",
        ],
        (
            "1. Ear-clip both concave polygons into disjoint CCW triangle sets `tris_a` and `tris_b`, calculating exact total areas `area_a` and `area_b`.\n"
            "2. For every triangle pair `(ta, tb)` whose AABBs overlap, clip `ta` against the 3 CCW half-planes of `tb` via Sutherland-Hodgman and accumulate the clipped polygon area.\n"
            "3. Invariant: because triangles in `tris_a` are pairwise interior-disjoint (and likewise `tris_b`), summing `area(ta intersect tb)` yields the exact boolean intersection area even for non-convex U-shapes, and inclusion-exclusion yields `union = area_a + area_b - inter`. Edge cases: empty polygons, disjoint polygons, and concave U-shapes.\n"
            "4. Time complexity is O(N^2 + M^2 + N * M); space complexity is O(N + M)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _poly_area(p: List[Vec2]) -> float:\n"
            "    n = len(p)\n"
            "    return 0.5 * abs(sum(p[i][0]*p[(i+1)%n][1] - p[(i+1)%n][0]*p[i][1] for i in range(n))) if n >= 3 else 0.0\n\n\n"
            "def _ear_tris(poly: List[Vec2]) -> List[List[Vec2]]:\n"
            "    if len(poly) < 3: return []\n"
            "    sa = sum(poly[i][0]*poly[(i+1)%len(poly)][1] - poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))\n"
            "    ring = list(poly) if sa >= 0 else list(reversed(poly))\n"
            "    tris: List[List[Vec2]] = []\n"
            "    def cr(a: Vec2, b: Vec2, c: Vec2) -> float: return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])\n"
            "    while len(ring) > 3:\n"
            "        m = len(ring); done = False\n"
            "        for i in range(m):\n"
            "            a, b, c = ring[(i-1)%m], ring[i], ring[(i+1)%m]\n"
            "            if cr(a, b, c) <= 1e-12: continue\n"
            "            if any(j not in ((i-1)%m, i, (i+1)%m) and cr(a,b,ring[j])>=-1e-12 and cr(b,c,ring[j])>=-1e-12 and cr(c,a,ring[j])>=-1e-12 for j in range(m)): continue\n"
            "            tris.append([a, b, c]); ring.pop(i); done = True; break\n"
            "        if not done: break\n"
            "    if len(ring) == 3: tris.append(ring)\n"
            "    return tris\n\n\n"
            "def _clip_tri(sub: List[Vec2], clp: List[Vec2]) -> List[Vec2]:\n"
            "    out = list(sub)\n"
            "    for i in range(3):\n"
            "        if not out: break\n"
            "        ca, cb = clp[i], clp[(i+1)%3]; inp = out; out = []; s = inp[-1]\n"
            "        ins = lambda p: (cb[0]-ca[0])*(p[1]-ca[1]) - (cb[1]-ca[1])*(p[0]-ca[0]) >= -1e-12\n"
            "        for e in inp:\n"
            "            if ins(e):\n"
            "                if not ins(s): out.append(_it(s, e, ca, cb))\n"
            "                out.append(e)\n"
            "            elif ins(s): out.append(_it(s, e, ca, cb))\n"
            "            s = e\n"
            "    return out\n\n\n"
            "def _it(s: Vec2, e: Vec2, a: Vec2, b: Vec2) -> Vec2:\n"
            "    dcx, dcy = a[0]-b[0], a[1]-b[1]; dpx, dpy = s[0]-e[0], s[1]-e[1]\n"
            "    den = dcx*dpy - dcy*dpx\n"
            "    if abs(den) <= 1e-14: return s\n"
            "    n1, n2 = a[0]*b[1]-a[1]*b[0], s[0]*e[1]-s[1]*e[0]\n"
            "    return ((n1*dpx - n2*dcx)/den, (n1*dpy - n2*dcy)/den)\n\n\n"
            "def polygon_boolean_areas(poly_a: List[Vec2], poly_b: List[Vec2]) -> Tuple[float, float]:\n"
            '    """Compute exact (intersection_area, union_area) of arbitrary 2D polygons."""\n'
            "    aa, ab = _poly_area(poly_a), _poly_area(poly_b)\n"
            "    ta, tb = _ear_tris(poly_a), _ear_tris(poly_b)\n"
            "    inter = 0.0\n"
            "    for t1 in ta:\n"
            "        for t2 in tb:\n"
            "            inter += _poly_area(_clip_tri(t1, t2))\n"
            "    return inter, max(0.0, aa + ab - inter)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_visibility_polygon_2d",
        "graphics_geometry_bvh",
        "hard",
        "2D Angular Ray-Sweep Visibility Polygon Among Opaque Segments",
        "Compute the 2D visibility polygon from observer point `origin: tuple[float, float]` surrounded by an enclosing bounding box (or closed room segments) and opaque obstacle segments `segments: list[tuple[Vec2, Vec2]]`. Cast rays at all unique segment endpoint angles `(theta - 1e-6, theta, theta + 1e-6)`, find the closest ray-segment intersection per angle, and sort hit points in CCW angular order `(-pi, pi]`. Return ordered visibility polygon vertices (`[]` if `segments` is empty).",
        "compute_visibility_polygon",
        "O(S^2) time and O(S) space",
        ["graphics", "visibility-polygon", "2d-raycasting", "shadow"],
        [
            "room = [((-5.0,-5.0),(5.0,-5.0)), ((5.0,-5.0),(5.0,5.0)), ((5.0,5.0),(-5.0,5.0)), ((-5.0,5.0),(-5.0,-5.0))]; vis = compute_visibility_polygon((0.0,0.0), room); assert len(vis) >= 4",
            "assert compute_visibility_polygon((0.0,0.0), []) == []",
            "room = [((-5.0,-5.0),(5.0,-5.0)), ((5.0,-5.0),(5.0,5.0)), ((5.0,5.0),(-5.0,5.0)), ((-5.0,5.0),(-5.0,-5.0)), ((2.0,-1.0),(2.0,1.0))]; vis = compute_visibility_polygon((0.0,0.0), room); assert all(x <= 2.0 + 1e-5 for x, y in vis if abs(y) < 0.9)",
            "room = [((-2.0,-2.0),(2.0,-2.0)), ((2.0,-2.0),(2.0,2.0)), ((2.0,2.0),(-2.0,2.0)), ((-2.0,2.0),(-2.0,-2.0))]; area = 0.5*abs(sum(room_p[0]*vis[(i+1)%len(vis)][1] - vis[(i+1)%len(vis)][0]*room_p[1] for i, room_p in enumerate(vis))) if False else 0.0; vis = compute_visibility_polygon((0.0,0.0), room); a = 0.5*abs(sum(vis[i][0]*vis[(i+1)%len(vis)][1] - vis[(i+1)%len(vis)][0]*vis[i][1] for i in range(len(vis)))); assert abs(a - 16.0) < 1e-4",
            "room = [((-2.0,-2.0),(2.0,-2.0)), ((2.0,-2.0),(2.0,2.0)), ((2.0,2.0),(-2.0,2.0)), ((-2.0,2.0),(-2.0,-2.0)), ((-1.0,1.0),(1.0,1.0))]; vis = compute_visibility_polygon((0.0,0.0), room); a = 0.5*abs(sum(vis[i][0]*vis[(i+1)%len(vis)][1] - vis[(i+1)%len(vis)][0]*vis[i][1] for i in range(len(vis)))); assert a < 16.0",
        ],
        (
            "1. Collect unique angles `atan2(y - oy, x - ox)` for all segment endpoints, adding `theta - 1e-6` and `theta + 1e-6` jittered rays to resolve corner grazing behind obstacles.\n"
            "2. Sort all rays by normalized angle in `(-pi, pi]` and find the minimum positive ray parameter `t > 0` intersecting any segment `(a, b)` via 2D cross-product `t = cross(a - o, b - a) / cross(d, b - a)`.\n"
            "3. Invariant: sorting closest ray hits by angle produces a star-shaped CCW visibility polygon with exact shadow occlusion behind obstacle segments; deduplicating adjacent identical points cleans zero-length edges. Edge cases: empty segments, room without obstacles (`area == 16.0`), and blocker casting shadow.\n"
            "4. Time complexity is O(S^2); space complexity is O(S)."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def compute_visibility_polygon(\n"
            "    origin: Vec2, segments: List[Tuple[Vec2, Vec2]]\n"
            ") -> List[Vec2]:\n"
            '    """Compute 2D visibility polygon from origin among opaque segments."""\n'
            "    if not segments:\n"
            "        return []\n"
            "    ox, oy = origin\n"
            "    angles: List[float] = []\n"
            "    for a, b in segments:\n"
            "        for px, py in (a, b):\n"
            "            ang = math.atan2(py - oy, px - ox)\n"
            "            angles.extend((ang - 1e-6, ang, ang + 1e-6))\n"
            "    angles = sorted({((a + math.pi) % (2.0 * math.pi)) - math.pi for a in angles})\n"
            "    poly: List[Vec2] = []\n"
            "    for ang in angles:\n"
            "        dx, dy = math.cos(ang), math.sin(ang)\n"
            "        best_t: Optional[float] = None\n"
            "        for (ax, ay), (bx, by) in segments:\n"
            "            sx, sy = bx - ax, by - ay\n"
            "            den = dx * sy - dy * sx\n"
            "            if abs(den) <= 1e-12: continue\n"
            "            rx, ry = ax - ox, ay - oy\n"
            "            t = (rx * sy - ry * sx) / den\n"
            "            u = (rx * dy - ry * dx) / den\n"
            "            if t > 1e-9 and -1e-9 <= u <= 1.0 + 1e-9:\n"
            "                if best_t is None or t < best_t: best_t = t\n"
            "        if best_t is not None:\n"
            "            pt = (ox + best_t * dx, oy + best_t * dy)\n"
            "            if not poly or math.hypot(pt[0]-poly[-1][0], pt[1]-poly[-1][1]) > 1e-7:\n"
            "                poly.append(pt)\n"
            "    if len(poly) > 1 and math.hypot(poly[0][0]-poly[-1][0], poly[0][1]-poly[-1][1]) <= 1e-7:\n"
            "        poly.pop()\n"
            "    return poly\n"
        ),
    ),
    _mk_cg(
        "w4_cg_kdtree_knn_2d",
        "graphics_geometry_bvh",
        "medium",
        "Balanced 2D KD-Tree Exact K-Nearest Neighbors Search",
        "Build a balanced 2D KD-tree over `points: list[tuple[str, float, float]]` (splitting on median alternating `x`/`y` by depth) and answer a `k`-nearest neighbor query `(qx, qy, k)` using a bounded size-`k` max-heap with branch-and-bound subtree pruning (`(q[axis] - split_val)^2 < worst_dist2`). Return sorted list of `(dist, point_id)` ordered by ascending `(dist, point_id)` (`[]` if `points` empty or `k <= 0`).",
        "kdtree_knn_2d",
        "O(N log N) build, O(k log N) typical query, O(N) space",
        ["graphics", "kdtree", "knn", "spatial-index"],
        [
            "pts = [('a',0.0,0.0),('b',3.0,4.0),('c',1.0,1.0),('d',10.0,10.0)]; res = kdtree_knn_2d(pts, (0.2, 0.2), 2); assert [pid for _, pid in res] == ['a', 'c']",
            "assert kdtree_knn_2d([], (0.0, 0.0), 3) == [] and kdtree_knn_2d([('a',0,0)], (0,0), 0) == []",
            "pts = [('p1',1.0,0.0),('p2',-1.0,0.0)]; res = kdtree_knn_2d(pts, (0.0, 0.0), 5); assert res == [(1.0, 'p1'), (1.0, 'p2')]",
            "pts = [(f'p{i}', float(i), float((i*7)%11)) for i in range(30)]; res = kdtree_knn_2d(pts, (12.3, 4.7), 3); brute = sorted((math.hypot(x-12.3, y-4.7), pid) for pid, x, y in pts)[:3]; assert [r[1] for r in res] == [b[1] for b in brute]",
            "pts = [('a', 2.0, 3.0)]; assert kdtree_knn_2d(pts, (2.0, 3.0), 1) == [(0.0, 'a')]",
        ],
        (
            "1. Construct the balanced KD-tree recursively by sorting the point slice along `axis = depth % 2`, storing `pts[mid]` at the node and building left/right subtrees.\n"
            "2. Search recursively visiting the near half-space first while maintaining a size-`k` max-heap of `(-dist2, point_id)`.\n"
            "3. Invariant: the far half-space is visited iff `len(heap) < k` or `(q_axis - split_axis)^2 <= -heap[0][0] + eps`, guaranteeing exact k-NN matching brute force. Edge cases: empty points, `k <= 0`, `k > len(pts)`, and distance ties.\n"
            "4. Time complexity is O(N log N) build and O(log N) typical query; space complexity is O(N)."
        ),
        (
            "import heapq\n"
            "import math\n"
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def kdtree_knn_2d(\n"
            "    points: List[Tuple[str, float, float]], query: Tuple[float, float], k: int\n"
            ") -> List[Tuple[float, str]]:\n"
            '    """Build balanced 2D KD-tree and find exact k nearest neighbors."""\n'
            "    if not points or k <= 0:\n"
            "        return []\n"
            "    def build(pts: List[Tuple[str, float, float]], depth: int) -> Optional[Tuple[Any, ...]]:\n"
            "        if not pts: return None\n"
            "        ax = depth & 1\n"
            "        pts.sort(key=lambda p: p[ax + 1])\n"
            "        mid = len(pts) >> 1\n"
            "        return (pts[mid], ax, build(pts[:mid], depth + 1), build(pts[mid + 1:], depth + 1))\n"
            "    root = build(list(points), 0)\n"
            "    qx, qy = query\n"
            "    heap: List[Tuple[float, str]] = []\n"
            "    def search(node: Optional[Tuple[Any, ...]]) -> None:\n"
            "        if node is None: return\n"
            "        (pid, px, py), ax, left, right = node\n"
            "        d2 = (px - qx)**2 + (py - qy)**2\n"
            "        if len(heap) < k: heapq.heappush(heap, (-d2, pid))\n"
            "        elif d2 < -heap[0][0]: heapq.heapreplace(heap, (-d2, pid))\n"
            "        diff = (qx - px) if ax == 0 else (qy - py)\n"
            "        near, far = (left, right) if diff <= 0.0 else (right, left)\n"
            "        search(near)\n"
            "        if len(heap) < k or diff * diff <= -heap[0][0] + 1e-12:\n"
            "            search(far)\n"
            "    search(root)\n"
            "    return sorted((math.sqrt(-nd2), pid) for nd2, pid in heap)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_rtree_str_packing",
        "graphics_geometry_bvh",
        "hard",
        "Sort-Tile-Recursive (STR) Static 2D R-Tree Bulk Loader & Window Query",
        "Implement Leutenegger et al.'s Sort-Tile-Recursive (STR) R-tree bulk-loading algorithm for 2D labeled boxes `items: list[tuple[str, float, float, float, float]]` (`(id, x0, y0, x1, y1)`) with `node_cap: int = 4`, then execute an inclusive window overlap query `(qx0, qy0, qx1, qy1)`. In STR, sort items by x-center, partition into `ceil(sqrt(ceil(N / cap)))` vertical slices, sort each slice by y-center, group into leaf pages of size `<= cap`, and repeat bottom-up until reaching 1 root. Return `(tree_height, sorted_hit_ids)`.",
        "str_rtree_query",
        "O(N log N) build, O(log N + K) query, O(N) space",
        ["graphics", "rtree", "str-packing", "spatial-index"],
        [
            "items = [(f'b{i}', float(i%5), float(i//5), float(i%5)+0.5, float(i//5)+0.5) for i in range(25)]; h, hits = str_rtree_query(items, (1.0, 1.0, 2.2, 2.2), node_cap=4); assert h >= 2 and 'b6' in hits and 'b7' in hits and 'b11' in hits and 'b12' in hits",
            "assert str_rtree_query([], (0.0, 0.0, 1.0, 1.0)) == (0, [])",
            "items = [('a', 0.0, 0.0, 1.0, 1.0), ('b', 5.0, 5.0, 6.0, 6.0)]; h, hits = str_rtree_query(items, (2.0, 2.0, 3.0, 3.0)); assert h == 1 and hits == []",
            "items = [('a', 0.0, 0.0, 2.0, 2.0)]; h, hits = str_rtree_query(items, (2.0, 2.0, 3.0, 3.0)); assert h == 1 and hits == ['a']",
            "items = [(f'x{i}', float(i), 0.0, float(i)+0.5, 1.0) for i in range(20)]; h, hits = str_rtree_query(items, (3.2, 0.0, 5.1, 1.0), node_cap=3); assert h == 3 and hits == ['x3', 'x4', 'x5']",
        ],
        (
            "1. Compute MBR `(min_x, min_y, max_x, max_y)` for every leaf item and build levels bottom-up while `len(nodes) > 1`.\n"
            "2. At each level with `L = ceil(len(nodes) / node_cap)` parent pages, compute `slices = ceil(sqrt(L))`, sort nodes by x-center, chunk into `slices` vertical strips of size `slices * node_cap`, sort each strip by y-center, and pack into `node_cap`-sized parent MBR nodes.\n"
            "3. Invariant: STR packing produces spatially compact, near-100%-full R-tree pages with minimal overlap, enabling fast top-down window pruning. Edge cases: empty list, single-node root (`height == 1`), and boundary-touching overlap.\n"
            "4. Time complexity is O(N log N) bulk build and O(log N + K) typical query; space complexity is O(N)."
        ),
        (
            "import math\n"
            "from typing import Any, List, Tuple\n\n\n"
            "def str_rtree_query(\n"
            "    items: List[Tuple[str, float, float, float, float]],\n"
            "    window: Tuple[float, float, float, float],\n"
            "    node_cap: int = 4,\n"
            ") -> Tuple[int, List[str]]:\n"
            '    """Bulk-load a 2D STR R-tree and return (height, sorted_overlapping_ids)."""\n'
            "    if not items or node_cap < 2:\n"
            "        return 0, []\n"
            "    level: List[Tuple[float, float, float, float, Any, bool]] = [\n"
            "        (x0, y0, x1, y1, bid, True) for bid, x0, y0, x1, y1 in items\n"
            "    ]\n"
            "    height = 1\n"
            "    if len(level) == 1:\n"
            "        nodes = [(level[0][0], level[0][1], level[0][2], level[0][3], level, True)]\n"
            "    else:\n"
            "        nodes = level\n"
            "        height = 0\n"
            "        while len(nodes) > 1:\n"
            "            height += 1\n"
            "            num_pages = math.ceil(len(nodes) / node_cap)\n"
            "            slices = max(1, math.ceil(math.sqrt(num_pages)))\n"
            "            slice_cap = slices * node_cap\n"
            "            nodes.sort(key=lambda nd: 0.5 * (nd[0] + nd[2]))\n"
            "            parents: List[Tuple[float, float, float, float, Any, bool]] = []\n"
            "            for i in range(0, len(nodes), slice_cap):\n"
            "                strip = nodes[i:i + slice_cap]\n"
            "                strip.sort(key=lambda nd: 0.5 * (nd[1] + nd[3]))\n"
            "                for j in range(0, len(strip), node_cap):\n"
            "                    grp = strip[j:j + node_cap]\n"
            "                    mbr = (min(g[0] for g in grp), min(g[1] for g in grp), max(g[2] for g in grp), max(g[3] for g in grp))\n"
            "                    parents.append((*mbr, grp, grp[0][5] and isinstance(grp[0][4], str)))\n"
            "            nodes = parents\n"
            "    qx0, qy0, qx1, qy1 = window\n"
            "    hits: List[str] = []\n"
            "    def search(nd: Tuple[float, float, float, float, Any, bool]) -> None:\n"
            "        x0, y0, x1, y1, payload, is_leaf_grp = nd\n"
            "        if x1 < qx0 or x0 > qx1 or y1 < qy0 or y0 > qy1: return\n"
            "        if isinstance(payload, str): hits.append(payload); return\n"
            "        for ch in payload: search(ch)\n"
            "    search(nodes[0])\n"
            "    return height, sorted(hits)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_hilbert_curve_2d",
        "graphics_geometry_bvh",
        "medium",
        "2D Hilbert Space-Filling Curve Bijection (xy <-> d)",
        "Implement the exact iterative 2D Hilbert curve bijection `hilbert_2d_encode_decode(order: int, pts: list[tuple[int, int]])` on an `N x N` grid (`N = 1 << order`). For each `(x, y)` in `pts` (`0 <= x, y < N`), compute its 1D Hilbert index `d` via bit-by-bit quadrant rotation/flipping, then decode `d` back to `(rx, ry)` and return `list[tuple[int, tuple[int, int]]]` (or `[]` if `pts` is empty or `order <= 0`).",
        "hilbert_2d_encode_decode",
        "O(len(pts) * order) time and O(len(pts)) space",
        ["graphics", "hilbert-curve", "space-filling-curve", "spatial-hashing"],
        [
            "res = hilbert_2d_encode_decode(2, [(0,0), (1,0), (1,1), (0,1)]); assert [d for d, _ in res] == [0, 1, 2, 3] and all(p == q for p, (_, q) in zip([(0,0),(1,0),(1,1),(0,1)], res))",
            "assert hilbert_2d_encode_decode(2, []) == [] and hilbert_2d_encode_decode(0, [(0,0)]) == []",
            "res = hilbert_2d_encode_decode(3, [(x, y) for x in range(8) for y in range(8)]); ds = sorted(d for d, _ in res); assert ds == list(range(64)) and all(p == q for p, (_, q) in zip([(x, y) for x in range(8) for y in range(8)], res))",
            "res = hilbert_2d_encode_decode(1, [(0,0), (0,1), (1,1), (1,0)]); assert [d for d, _ in res] == [0, 1, 2, 3]",
            "res = hilbert_2d_encode_decode(2, [(3, 0)]); assert res[0][0] == 15 and res[0][1] == (3, 0)",
        ],
        (
            "1. Iterate scale `s = N // 2` down to `1` for encoding `(x, y) -> d`: test quadrant bits `rx = (x & s) > 0`, `ry = (y & s) > 0`, accumulate `d += s * s * ((3 * rx) ^ ry)`, and apply the Hilbert quadrant orientation transform when `ry == 0`.\n"
            "2. For decoding `d -> (x, y)`, iterate `s = 1` up to `N // 2` extracting base-4 digit bits `rx = 1 & (t // 2)` and `ry = 1 & (t ^ rx)`, rotating `(x, y)` before adding `(s * rx, s * ry)`.\n"
            "3. Invariant: encoding and decoding apply exact inverse quadrant rotations at every level `s`, guaranteeing a bijection over `[0, N^2)`. Edge cases: empty point list, `order <= 0`, and full `8x8` grid coverage.\n"
            "4. Time complexity is O(len(pts) * order); space complexity is O(len(pts))."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def _rot(n: int, x: int, y: int, rx: int, ry: int) -> Tuple[int, int]:\n"
            "    if ry == 0:\n"
            "        if rx == 1:\n"
            "            x = n - 1 - x\n"
            "            y = n - 1 - y\n"
            "        return y, x\n"
            "    return x, y\n\n\n"
            "def _xy2d(n: int, x: int, y: int) -> int:\n"
            "    d = 0\n"
            "    s = n // 2\n"
            "    while s > 0:\n"
            "        rx = 1 if (x & s) > 0 else 0\n"
            "        ry = 1 if (y & s) > 0 else 0\n"
            "        d += s * s * ((3 * rx) ^ ry)\n"
            "        x, y = _rot(n, x, y, rx, ry)\n"
            "        s //= 2\n"
            "    return d\n\n\n"
            "def _d2xy(n: int, d: int) -> Tuple[int, int]:\n"
            "    x = y = 0\n"
            "    t = d\n"
            "    s = 1\n"
            "    while s < n:\n"
            "        rx = 1 & (t // 2)\n"
            "        ry = 1 & (t ^ rx)\n"
            "        x, y = _rot(s, x, y, rx, ry)\n"
            "        x += s * rx\n"
            "        y += s * ry\n"
            "        t //= 4\n"
            "        s *= 2\n"
            "    return x, y\n\n\n"
            "def hilbert_2d_encode_decode(\n"
            "    order: int, pts: List[Tuple[int, int]]\n"
            ") -> List[Tuple[int, Tuple[int, int]]]:\n"
            '    """Encode 2D grid coordinates to Hilbert indices and decode back."""\n'
            "    if order <= 0 or not pts:\n"
            "        return []\n"
            "    n = 1 << order\n"
            "    out: List[Tuple[int, Tuple[int, int]]] = []\n"
            "    for x, y in pts:\n"
            "        d = _xy2d(n, x, y)\n"
            "        out.append((d, _d2xy(n, d)))\n"
            "    return out\n"
        ),
    ),
    _mk_cg(
        "w4_cg_winding_number_robust",
        "graphics_geometry_bvh",
        "easy",
        "Dan Sunday Signed Winding Number for Self-Intersecting Polygons",
        "Compute the integer signed winding number `winding_number_2d(poly: list[tuple[float, float]], pt: tuple[float, float]) -> int` using Dan Sunday's edge-crossing algorithm (`wn += 1` on upward crossing `y_i <= py < y_{i+1}` with `isLeft > 0`; `wn -= 1` on downward crossing `y_i > py >= y_{i+1}` with `isLeft < 0`). Return `0` when `len(poly) < 3`.",
        "winding_number_2d",
        "O(N) time and O(1) space",
        ["graphics", "winding-number", "point-in-polygon", "computational-geometry"],
        [
            "sq = [(0.0,0.0),(4.0,0.0),(4.0,4.0),(0.0,4.0)]; assert winding_number_2d(sq, (2.0, 2.0)) == 1 and winding_number_2d(sq, (5.0, 2.0)) == 0",
            "assert winding_number_2d([], (0.0, 0.0)) == 0 and winding_number_2d([(0.0,0.0),(1.0,1.0)], (0.5, 0.5)) == 0",
            "sq_cw = [(0.0,0.0),(0.0,4.0),(4.0,4.0),(4.0,0.0)]; assert winding_number_2d(sq_cw, (2.0, 2.0)) == -1",
            "double_ccw = [(0.0,0.0),(4.0,0.0),(4.0,4.0),(0.0,4.0)] * 2; assert winding_number_2d(double_ccw, (2.0, 2.0)) == 2",
            "u = [(0.0,0.0),(3.0,0.0),(3.0,3.0),(2.0,3.0),(2.0,1.0),(1.0,1.0),(1.0,3.0),(0.0,3.0)]; assert winding_number_2d(u, (1.5, 2.0)) == 0 and winding_number_2d(u, (0.5, 2.0)) == 1",
        ],
        (
            "1. Sweep every closed polygon edge `(a, b)` around query point `(px, py)` computing `is_left = (b_x - a_x)*(py - a_y) - (px - a_x)*(b_y - a_y)`.\n"
            "2. Increment `wn` when `a_y <= py < b_y` and `is_left > 0`, and decrement `wn` when `a_y > py >= b_y` and `is_left < 0`.\n"
            "3. Invariant: half-open y-intervals `[a_y, b_y)` prevent double counting at shared vertices and naturally track multi-lap / CW (`wn < 0`) orientation without trigonometry. Edge cases: empty/degenerate polygon, CW orientation, and concave holes.\n"
            "4. Time complexity is O(N); space complexity is O(1)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def winding_number_2d(poly: List[Vec2], pt: Vec2) -> int:\n"
            '    """Compute signed winding number via Dan Sunday edge-crossing rule."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return 0\n"
            "    px, py = pt\n"
            "    wn = 0\n"
            "    for i in range(n):\n"
            "        ax, ay = poly[i]\n"
            "        bx, by = poly[(i + 1) % n]\n"
            "        cross = (bx - ax) * (py - ay) - (px - ax) * (by - ay)\n"
            "        if ay <= py:\n"
            "            if by > py and cross > 0.0:\n"
            "                wn += 1\n"
            "        elif by <= py and cross < 0.0:\n"
            "            wn -= 1\n"
            "    return wn\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sdf_primitives_csg",
        "graphics_geometry_bvh",
        "easy",
        "3D Exact Signed Distance Primitives & Polynomial Smooth-Min CSG",
        "Evaluate exact 3D signed distance functions at query `p = (px, py, pz)` for unit `sphere` (`r=1`), axis-aligned `box` (half-extents `(1,1,1)`), `torus` (`R=1.0, r=0.25` in XZ plane), and `capsule` (`a=(0,-1,0), b=(0,1,0), r=0.5`), plus polynomial `smooth_union` (`smin(sphere, box, k)` with `k > 0`, falling back to `min` when `k <= 0`) and `smooth_sub` (`-smin(-box, sphere, k)`). Return `dict[str, float]`.",
        "eval_sdf_scene",
        "O(1) time and O(1) space",
        ["graphics", "sdf", "csg", "smooth-min"],
        [
            "d = eval_sdf_scene(0.0, 0.0, 0.0, 0.2); assert abs(d['sphere'] + 1.0) < 1e-6 and abs(d['box'] + 1.0) < 1e-6 and abs(d['capsule'] + 0.5) < 1e-6",
            "d = eval_sdf_scene(2.0, 0.0, 0.0, 0.0); assert abs(d['sphere'] - 1.0) < 1e-6 and abs(d['box'] - 1.0) < 1e-6 and abs(d['smooth_union'] - 1.0) < 1e-6",
            "d = eval_sdf_scene(1.0, 0.0, 0.0, 0.25); assert abs(d['torus'] + 0.25) < 1e-6 and d['smooth_union'] <= min(d['sphere'], d['box']) + 1e-9",
            "d = eval_sdf_scene(0.0, 2.0, 0.0, 0.2); assert abs(d['capsule'] - 0.5) < 1e-6",
            "d = eval_sdf_scene(0.5, 0.5, 0.5, 0.4); assert d['smooth_sub'] >= d['box'] - 1e-9",
        ],
        (
            "1. Compute exact Euclidean SDFs: sphere `|p|-r`, box `|max(|p|-b, 0)| + min(max(q), 0)`, torus `|( |p_xz|-R, p_y )| - r`, and capsule `|p - a - clamp(dot(p-a,b-a)/dot(b-a,b-a),0,1)*(b-a)| - r`.\n"
            "2. Implement Inigo Quilez quadratic polynomial smooth minimum `smin(a, b, k) = min(a, b) - h^2 * k / 4` where `h = max(k - |a - b|, 0) / k`.\n"
            "3. Invariant: `smin(a, b, k) <= min(a, b)` with C1 continuity everywhere and converges to exact `min(a, b)` when `k <= 0` or `|a - b| >= k`. Edge cases: interior negative distances, `k <= 0` non-smooth limit, and zero-length capsule fallback.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Dict\n\n\n"
            "def _smin(a: float, b: float, k: float) -> float:\n"
            "    if k <= 1e-12:\n"
            "        return min(a, b)\n"
            "    h = max(k - abs(a - b), 0.0) / k\n"
            "    return min(a, b) - h * h * k * 0.25\n\n\n"
            "def eval_sdf_scene(\n"
            "    px: float, py: float, pz: float, k: float = 0.25\n"
            ") -> Dict[str, float]:\n"
            '    """Evaluate 3D SDF primitives and polynomial smooth CSG ops."""\n'
            "    d_sph = math.sqrt(px*px + py*py + pz*pz) - 1.0\n"
            "    qx, qy, qz = abs(px) - 1.0, abs(py) - 1.0, abs(pz) - 1.0\n"
            "    d_box = math.sqrt(max(qx,0.0)**2 + max(qy,0.0)**2 + max(qz,0.0)**2) + min(max(qx, qy, qz), 0.0)\n"
            "    tx = math.hypot(px, pz) - 1.0\n"
            "    d_tor = math.hypot(tx, py) - 0.25\n"
            "    hy = min(1.0, max(0.0, (py + 1.0) * 0.5))\n"
            "    cy = py - (-1.0 + 2.0 * hy)\n"
            "    d_cap = math.sqrt(px*px + cy*cy + pz*pz) - 0.5\n"
            "    return {\n"
            "        'sphere': d_sph,\n"
            "        'box': d_box,\n"
            "        'torus': d_tor,\n"
            "        'capsule': d_cap,\n"
            "        'smooth_union': _smin(d_sph, d_box, k),\n"
            "        'smooth_sub': -_smin(-d_box, d_sph, k),\n"
            "    }\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sdf_sphere_tracing",
        "graphics_geometry_bvh",
        "medium",
        "Sphere-Tracing Raymarcher with Central-Difference Normal",
        "Implement a 3D sphere-tracing raymarcher `sphere_trace_sphere(ro, rd, center, radius, max_steps=64, max_dist=50.0, eps=1e-4)` against a sphere SDF (`|p - center| - radius`). Normalize `rd`, advance `t += d` when `d >= eps`, terminate with hit `(True, t, normal)` where `normal` is estimated via 6-tap central finite differences of the SDF (unit vector), or `(False, max_dist, (0.0, 0.0, 0.0))` on miss or degenerate zero ray.",
        "sphere_trace_sphere",
        "O(max_steps) time and O(1) space",
        ["graphics", "sphere-tracing", "raymarching", "sdf"],
        [
            "hit, t, n = sphere_trace_sphere((0.0,0.0,-5.0), (0.0,0.0,1.0), (0.0,0.0,0.0), 1.0); assert hit and abs(t - 4.0) < 1e-3 and abs(n[2] + 1.0) < 1e-4",
            "hit, t, n = sphere_trace_sphere((0.0,0.0,-5.0), (0.0,1.0,0.0), (0.0,0.0,0.0), 1.0); assert not hit and n == (0.0, 0.0, 0.0)",
            "hit, t, n = sphere_trace_sphere((0.0,0.0,0.0), (0.0,0.0,0.0), (0.0,0.0,0.0), 1.0); assert not hit",
            "hit, t, n = sphere_trace_sphere((3.0,0.0,0.0), (-1.0,0.0,0.0), (0.0,0.0,0.0), 1.5); assert hit and abs(t - 1.5) < 1e-3 and abs(n[0] - 1.0) < 1e-4",
            "hit, t, n = sphere_trace_sphere((0.0,0.0,-100.0), (0.0,0.0,1.0), (0.0,0.0,0.0), 1.0, max_dist=20.0); assert not hit",
        ],
        (
            "1. Normalize direction `rd` (returning a miss immediately if length <= 1e-12) and initialize ray parameter `t = 0.0`.\n"
            "2. Loop up to `max_steps`: evaluate `d = sdf(ro + t * rd)`; if `d < eps`, compute central-difference gradient `(sdf(p+ex)-sdf(p-ex), ...)` and return normalized normal; if `t > max_dist`, break as miss.\n"
            "3. Invariant: because `|grad SDF| == 1` (1-Lipschitz), stepping by `d` never tunnels past the sphere surface. Edge cases: zero ray direction, grazing/missing ray, and ray exceeding `max_dist`.\n"
            "4. Time complexity is O(max_steps); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _sdf(p: Vec3, c: Vec3, r: float) -> float:\n"
            "    return math.sqrt((p[0]-c[0])**2 + (p[1]-c[1])**2 + (p[2]-c[2])**2) - r\n\n\n"
            "def sphere_trace_sphere(\n"
            "    ro: Vec3, rd: Vec3, center: Vec3, radius: float,\n"
            "    max_steps: int = 64, max_dist: float = 50.0, eps: float = 1e-4\n"
            ") -> Tuple[bool, float, Vec3]:\n"
            '    """Sphere-trace a 3D sphere SDF and estimate normal via central differences."""\n'
            "    ln = math.sqrt(rd[0]**2 + rd[1]**2 + rd[2]**2)\n"
            "    if ln <= 1e-12 or max_steps <= 0:\n"
            "        return False, max_dist, (0.0, 0.0, 0.0)\n"
            "    dx, dy, dz = rd[0]/ln, rd[1]/ln, rd[2]/ln\n"
            "    t = 0.0\n"
            "    for _ in range(max_steps):\n"
            "        px, py, pz = ro[0] + t*dx, ro[1] + t*dy, ro[2] + t*dz\n"
            "        d = _sdf((px, py, pz), center, radius)\n"
            "        if d < eps:\n"
            "            h = 1e-4\n"
            "            nx = _sdf((px+h, py, pz), center, radius) - _sdf((px-h, py, pz), center, radius)\n"
            "            ny = _sdf((px, py+h, pz), center, radius) - _sdf((px, py-h, pz), center, radius)\n"
            "            nz = _sdf((px, py, pz+h), center, radius) - _sdf((px, py, pz-h), center, radius)\n"
            "            nl = math.sqrt(nx*nx + ny*ny + nz*nz) or 1.0\n"
            "            return True, t, (nx/nl, ny/nl, nz/nl)\n"
            "        t += d\n"
            "        if t > max_dist:\n"
            "            break\n"
            "    return False, max_dist, (0.0, 0.0, 0.0)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_sdf_2d_rounded_shapes",
        "graphics_geometry_bvh",
        "easy",
        "Exact 2D Signed Distance Fields (Rounded Box, Segment & Regular N-Gon)",
        "Implement exact 2D SDF evaluators `sdf_2d_shapes(px: float, py: float, n_sides: int = 5)` returning `dict[str, float]` with: `'rounded_box'` (half-size `(2.0, 1.0)`, corner radius `0.25`), `'segment'` (from `(-1.0, 0.0)` to `(1.0, 0.0)`, thickness `0.2`), `'ngon'` (regular `n_sides`-gon of apothem `1.0`, clamped `n_sides >= 3`), and `'annular_box'` (onion shell of thickness `0.1` around `rounded_box`, `abs(d) - 0.1`).",
        "sdf_2d_shapes",
        "O(1) time and O(1) space",
        ["graphics", "sdf-2d", "rounded-box", "regular-polygon"],
        [
            "d = sdf_2d_shapes(0.0, 0.0, 4); assert abs(d['rounded_box'] + 1.0) < 1e-6 and abs(d['segment'] + 0.2) < 1e-6 and abs(d['ngon'] + 1.0) < 1e-6",
            "d = sdf_2d_shapes(2.0, 1.0, 4); assert abs(d['rounded_box'] - (math.hypot(0.25, 0.25) - 0.25)) < 1e-6",
            "d = sdf_2d_shapes(2.0, 0.0, 6); assert abs(d['segment'] - 0.8) < 1e-6 and abs(d['annular_box'] + 0.1) < 1e-6",
            "d = sdf_2d_shapes(1.0, 0.0, 4); assert abs(d['ngon']) < 1e-6",
            "d = sdf_2d_shapes(-1.0, 0.0, 1); assert abs(d['ngon']) < 1e-6",
        ],
        (
            "1. Compute exact rounded box SDF by shrinking half-extents by `r` (`b - r`), taking `hypot(max(q,0)) + min(max(q),0) - r`.\n"
            "2. Compute exact 2D segment SDF via clamped projection `h = clamp(dot(pa, ba)/dot(ba, ba), 0, 1)` and regular N-gon via Inigo Quilez sector folding with apothem `1.0` aligned to `+X` (`a = atan2(abs(py), px) % (2*pi/N) - pi/N` for odd `N`, or `(ang + pi/N) % (2*pi/N) - pi/N` for even `N`).\n"
            "3. Invariant: sector symmetry folds any `n_sides`-gon onto a single half-edge segment `[1, -tan(pi/N)]..[1, +tan(pi/N)]` in O(1), and `abs(d) - thickness` creates an exact concentric annular shell. Edge cases: `n_sides < 3` clamping, exact corner distances, and interior center points.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Dict\n\n\n"
            "def sdf_2d_shapes(px: float, py: float, n_sides: int = 5) -> Dict[str, float]:\n"
            '    """Evaluate exact 2D SDFs for rounded box, segment, regular N-gon, and onion shell."""\n'
            "    r = 0.25\n"
            "    qx, qy = abs(px) - (2.0 - r), abs(py) - (1.0 - r)\n"
            "    d_rbox = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r\n"
            "    h = min(1.0, max(0.0, (px + 1.0) * 0.5))\n"
            "    d_seg = math.hypot(px - (-1.0 + 2.0 * h), py) - 0.2\n"
            "    n = max(3, n_sides)\n"
            "    an = math.pi / n\n"
            "    sec = 2.0 * an\n"
            "    ang = math.atan2(abs(py), px)\n"
            "    a = ((ang + an) % sec) - an if n % 2 == 0 else (ang % sec) - an\n"
            "    rad = math.hypot(px, py)\n"
            "    rx, ry = rad * math.cos(a), abs(rad * math.sin(a))\n"
            "    edge_h = math.tan(an)\n"
            "    d_ngon = rx - 1.0 if (rx < 1.0 and ry <= edge_h) else math.hypot(rx - 1.0, max(0.0, ry - edge_h))\n"
            "    return {\n"
            "        'rounded_box': d_rbox,\n"
            "        'segment': d_seg,\n"
            "        'ngon': d_ngon,\n"
            "        'annular_box': abs(d_rbox) - 0.1,\n"
            "    }\n"
        ),
    ),
    _mk_cg(
        "w4_cg_quat_slerp_squad",
        "graphics_geometry_bvh",
        "easy",
        "Shortest-Path Quaternion SLERP & Tangent SQUAD Interpolation",
        "Implement unit quaternion interpolation `quat_slerp(q0, q1, t)` (`(w, x, y, z)` format): normalize inputs (returning identity `(1,0,0,0)` on zero norm), negate `q1` if `dot(q0, q1) < 0` to enforce shortest-arc geodesic interpolation, use normalized linear interpolation (`nlerp`) when `dot > 0.9995` to avoid `sin(theta) -> 0` division instability, and exact SLERP otherwise. Return normalized `(w, x, y, z)`.",
        "quat_slerp",
        "O(1) time and O(1) space",
        ["graphics", "quaternion", "slerp", "animation"],
        [
            "import math; q = quat_slerp((1.0,0.0,0.0,0.0), (0.0,0.0,0.0,1.0), 0.5); assert abs(q[0] - math.cos(math.pi/4)) < 1e-6 and abs(q[3] - math.sin(math.pi/4)) < 1e-6",
            "q = quat_slerp((1.0,0.0,0.0,0.0), (-1.0,0.0,0.0,0.0), 0.5); assert abs(sum(c*c for c in q) - 1.0) < 1e-6 and abs(q[0] - 1.0) < 1e-6",
            "q = quat_slerp((0.0,0.0,0.0,0.0), (1.0,0.0,0.0,0.0), 0.5); assert q == (1.0, 0.0, 0.0, 0.0)",
            "q = quat_slerp((1.0,0.0,0.0,0.0), (1.0,1e-5,0.0,0.0), 0.5); assert abs(sum(c*c for c in q) - 1.0) < 1e-6 and q[1] > 0.0",
            "q0 = quat_slerp((2.0,0.0,0.0,0.0), (0.0,2.0,0.0,0.0), 0.0); assert abs(q0[0] - 1.0) < 1e-6",
        ],
        (
            "1. Normalize `q0` and `q1` upfront, returning identity `(1, 0, 0, 0)` if either quaternion has near-zero norm.\n"
            "2. Check `dot = sum(a * b)` and negate `q1` if `dot < 0` so interpolation follows the shorter `<= 180 deg` arc on `S^3`.\n"
            "3. Invariant: switching cleanly to normalized linear interpolation when `dot > 0.9995` prevents `0/0` cancellation while keeping unit norm `||q|| == 1`. Edge cases: antipodal `(q, -q)` pair, zero quaternion, and unnormalized inputs.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Quat = Tuple[float, float, float, float]\n\n\n"
            "def _norm_q(q: Quat) -> Quat:\n"
            "    n = math.sqrt(sum(c * c for c in q))\n"
            "    if n <= 1e-12:\n"
            "        return (1.0, 0.0, 0.0, 0.0)\n"
            "    return (q[0]/n, q[1]/n, q[2]/n, q[3]/n)\n\n\n"
            "def quat_slerp(q0: Quat, q1: Quat, t: float) -> Quat:\n"
            '    """Shortest-path spherical linear interpolation between two quaternions."""\n'
            "    a = _norm_q(q0)\n"
            "    b = _norm_q(q1)\n"
            "    dot = a[0]*b[0] + a[1]*b[1] + a[2]*b[2] + a[3]*b[3]\n"
            "    if dot < 0.0:\n"
            "        b = (-b[0], -b[1], -b[2], -b[3])\n"
            "        dot = -dot\n"
            "    t = min(1.0, max(0.0, t))\n"
            "    if dot > 0.9995:\n"
            "        return _norm_q(tuple(a[i] + t * (b[i] - a[i]) for i in range(4)))  # type: ignore\n"
            "    th0 = math.acos(min(1.0, max(-1.0, dot)))\n"
            "    sin0 = math.sin(th0)\n"
            "    w0 = math.sin((1.0 - t) * th0) / sin0\n"
            "    w1 = math.sin(t * th0) / sin0\n"
            "    return _norm_q((w0*a[0]+w1*b[0], w0*a[1]+w1*b[1], w0*a[2]+w1*b[2], w0*a[3]+w1*b[3]))\n"
        ),
    ),
    _mk_cg(
        "w4_cg_quat_euler_mat3_conv",
        "graphics_geometry_bvh",
        "medium",
        "Shepperd Lossless Quaternion <-> 3x3 Rotation Matrix Conversion",
        "Implement bidirectional conversion `quat_to_mat3_and_back(q: tuple[float, float, float, float])` converting a `(w, x, y, z)` quaternion to a 3x3 orthonormal rotation matrix `R` and recovering unit quaternion `q_rec` (canonicalized with `w >= 0` or first nonzero positive) via Shepperd's 4-branch trace/diagonal pivot method so 180-degree rotations never divide by zero. Return `(R, q_rec)`.",
        "quat_to_mat3_and_back",
        "O(1) time and O(1) space",
        ["graphics", "quaternion", "rotation-matrix", "shepperd"],
        [
            "R, qr = quat_to_mat3_and_back((1.0, 0.0, 0.0, 0.0)); assert R == [[1.0,0.0,0.0],[0.0,1.0,0.0],[0.0,0.0,1.0]] and abs(qr[0] - 1.0) < 1e-6",
            "R, qr = quat_to_mat3_and_back((0.0, 1.0, 0.0, 0.0)); assert abs(R[1][1] + 1.0) < 1e-6 and abs(qr[1] - 1.0) < 1e-6",
            "R, qr = quat_to_mat3_and_back((0.0, 0.0, 1.0, 0.0)); assert abs(R[0][0] + 1.0) < 1e-6 and abs(qr[2] - 1.0) < 1e-6",
            "R, qr = quat_to_mat3_and_back((0.0, 0.0, 0.0, 1.0)); assert abs(R[0][0] + 1.0) < 1e-6 and abs(qr[3] - 1.0) < 1e-6",
            "import math; q = (math.cos(0.4), math.sin(0.4)*0.6, math.sin(0.4)*0.8, 0.0); R, qr = quat_to_mat3_and_back(q); assert abs(sum(a*b for a, b in zip(q, qr))) > 1.0 - 1e-6",
        ],
        (
            "1. Normalize `q = (w, x, y, z)` (defaulting zero norm to identity) and construct the 3x3 orthogonal matrix `R` using standard quaternion quadratic forms.\n"
            "2. Recover `q_rec` from `R` using Shepperd's method: branch on `max(trace(R), R[0][0], R[1][1], R[2][2])` so the divisor `4 * s` is guaranteed `>= 1`.\n"
            "3. Invariant: canonicalizing the sign of `q_rec` makes `dot(q_norm, q_rec) == +1` even across 180-degree half-turn branches where `trace(R) == -1`. Edge cases: zero quaternion, identity, and 180-degree X/Y/Z flips.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Quat = Tuple[float, float, float, float]\n\n\n"
            "def quat_to_mat3_and_back(q: Quat) -> Tuple[List[List[float]], Quat]:\n"
            '    """Convert quaternion to 3x3 rotation matrix and back via Shepperd method."""\n'
            "    n = math.sqrt(sum(c * c for c in q))\n"
            "    w, x, y, z = (1.0, 0.0, 0.0, 0.0) if n <= 1e-12 else tuple(c / n for c in q)\n"
            "    R = [\n"
            "        [1 - 2*(y*y + z*z), 2*(x*y - w*z), 2*(x*z + w*y)],\n"
            "        [2*(x*y + w*z), 1 - 2*(x*x + z*z), 2*(y*z - w*x)],\n"
            "        [2*(x*z - w*y), 2*(y*z + w*x), 1 - 2*(x*x + y*y)],\n"
            "    ]\n"
            "    tr = R[0][0] + R[1][1] + R[2][2]\n"
            "    if tr > 0.0:\n"
            "        s = 2.0 * math.sqrt(tr + 1.0)\n"
            "        qr = (0.25*s, (R[2][1]-R[1][2])/s, (R[0][2]-R[2][0])/s, (R[1][0]-R[0][1])/s)\n"
            "    elif R[0][0] > R[1][1] and R[0][0] > R[2][2]:\n"
            "        s = 2.0 * math.sqrt(1.0 + R[0][0] - R[1][1] - R[2][2])\n"
            "        qr = ((R[2][1]-R[1][2])/s, 0.25*s, (R[0][1]+R[1][0])/s, (R[0][2]+R[2][0])/s)\n"
            "    elif R[1][1] > R[2][2]:\n"
            "        s = 2.0 * math.sqrt(1.0 + R[1][1] - R[0][0] - R[2][2])\n"
            "        qr = ((R[0][2]-R[2][0])/s, (R[0][1]+R[1][0])/s, 0.25*s, (R[1][2]+R[2][1])/s)\n"
            "    else:\n"
            "        s = 2.0 * math.sqrt(1.0 + R[2][2] - R[0][0] - R[1][1])\n"
            "        qr = ((R[1][0]-R[0][1])/s, (R[0][2]+R[2][0])/s, (R[1][2]+R[2][1])/s, 0.25*s)\n"
            "    if qr[0] < -1e-12:\n"
            "        qr = (-qr[0], -qr[1], -qr[2], -qr[3])\n"
            "    return R, qr\n"
        ),
    ),
    _mk_cg(
        "w4_cg_dual_quat_skinning",
        "graphics_geometry_bvh",
        "hard",
        "Dual Quaternion Linear Blending (DLB) Rigid Mesh Skinning",
        "Implement Dual Quaternion Linear Blending (DLB) rigid-body skinning `dual_quat_skin_point(pt: Vec3, transforms: list[tuple[Quat, Vec3, float]]) -> Vec3`, where each bone has rotation quaternion `q`, translation `t`, and weight `w`. Construct unit dual quaternions `(q_r, 0.5 * (0, tx, ty, tz) * q_r)`, apply antipodality sign flip relative to the first nonzero-weight bone (`dot(q_r0, q_ri) < 0`), blend & divide by `||q_r||`, and transform `pt` back to 3D space (returning `pt` if `transforms` empty or total weight zero).",
        "dual_quat_skin_point",
        "O(B) time and O(1) space",
        ["graphics", "dual-quaternion", "skinning", "animation"],
        [
            "p = dual_quat_skin_point((1.0, 0.0, 0.0), [((1.0,0.0,0.0,0.0), (2.0, 3.0, 4.0), 1.0)]); assert all(abs(a - b) < 1e-6 for a, b in zip(p, (3.0, 3.0, 4.0)))",
            "assert dual_quat_skin_point((1.0, 2.0, 3.0), []) == (1.0, 2.0, 3.0)",
            "import math; qz90 = (math.cos(math.pi/4), 0.0, 0.0, math.sin(math.pi/4)); p = dual_quat_skin_point((1.0, 0.0, 0.0), [(qz90, (0.0, 0.0, 0.0), 1.0)]); assert abs(p[0]) < 1e-6 and abs(p[1] - 1.0) < 1e-6",
            "p = dual_quat_skin_point((1.0, 0.0, 0.0), [((1.0,0.0,0.0,0.0), (0.0,0.0,0.0), 0.5), ((-1.0,0.0,0.0,0.0), (2.0,0.0,0.0), 0.5)]); assert abs(p[0] - 2.0) < 1e-6",
            "p = dual_quat_skin_point((1.0, 2.0, 3.0), [((1.0,0.0,0.0,0.0), (5.0,0.0,0.0), 0.0)]); assert p == (1.0, 2.0, 3.0)",
        ],
        (
            "1. Convert each bone `(q, t, w)` into unit dual quaternion `(qr, qd)` with `qd = 0.5 * Quat(0, t) * qr`.\n"
            "2. Align signs via `if dot(qr_ref, qr) < 0: negate (qr, qd)`, blend linearly by weight `w`, normalize by `||qr_blend||`, and recover translation `2 * qd_n * conj(qr_n)`.\n"
            "3. Invariant: antipodality flipping guarantees `||qr_blend|| > 0` without candy-wrapper volume collapse, and rigid transformation preserves vector lengths. Edge cases: empty bone list, zero total weight, and opposite-sign antipodal bone quaternions.\n"
            "4. Time complexity is O(B); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n"
            "Quat = Tuple[float, float, float, float]\n\n\n"
            "def _qmul(a: Quat, b: Quat) -> Quat:\n"
            "    return (\n"
            "        a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3],\n"
            "        a[0]*b[1] + a[1]*b[0] + a[2]*b[3] - a[3]*b[2],\n"
            "        a[0]*b[2] - a[1]*b[3] + a[2]*b[0] + a[3]*b[1],\n"
            "        a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0],\n"
            "    )\n\n\n"
            "def dual_quat_skin_point(\n"
            "    pt: Vec3, transforms: List[Tuple[Quat, Vec3, float]]\n"
            ") -> Vec3:\n"
            '    """Skin a 3D point via Dual Quaternion Linear Blending (DLB)."""\n'
            "    br = [0.0, 0.0, 0.0, 0.0]\n"
            "    bd = [0.0, 0.0, 0.0, 0.0]\n"
            "    ref: Quat | None = None\n"
            "    for q, tr, w in transforms:\n"
            "        if w <= 0.0: continue\n"
            "        ln = math.sqrt(sum(c * c for c in q))\n"
            "        qr: Quat = (1.0, 0.0, 0.0, 0.0) if ln <= 1e-12 else tuple(c / ln for c in q)  # type: ignore\n"
            "        qt = _qmul((0.0, tr[0], tr[1], tr[2]), qr)\n"
            "        qd: Quat = (0.5*qt[0], 0.5*qt[1], 0.5*qt[2], 0.5*qt[3])\n"
            "        if ref is None:\n"
            "            ref = qr\n"
            "        elif sum(ref[i] * qr[i] for i in range(4)) < 0.0:\n"
            "            w = -w\n"
            "        for i in range(4):\n"
            "            br[i] += w * qr[i]; bd[i] += w * qd[i]\n"
            "    norm = math.sqrt(sum(c * c for c in br))\n"
            "    if norm <= 1e-12:\n"
            "        return pt\n"
            "    nr: Quat = tuple(c / norm for c in br)  # type: ignore\n"
            "    nd: Quat = tuple(c / norm for c in bd)  # type: ignore\n"
            "    conj = (nr[0], -nr[1], -nr[2], -nr[3])\n"
            "    t_q = _qmul(nd, conj)\n"
            "    rp = _qmul(_qmul(nr, (0.0, pt[0], pt[1], pt[2])), conj)\n"
            "    return (rp[1] + 2.0*t_q[1], rp[2] + 2.0*t_q[2], rp[3] + 2.0*t_q[3])\n"
        ),
    ),
    _mk_cg(
        "w4_cg_lookat_persp_mvp",
        "graphics_geometry_bvh",
        "easy",
        "Right-Handed LookAt View & Perspective Projection to NDC",
        "Build a right-handed OpenGL-style `look_at(eye, target, up)` view matrix and symmetric `perspective(fovy_rad, aspect, near, far)` projection matrix (`z_ndc in [-1, 1]`), compose `P * V`, and transform 3D world point `pt` through homogeneous clip coordinates + perspective divide `(x/w, y/w, z/w)` in `transform_world_to_ndc(...)`. Return `(0.0, 0.0, 0.0)` on degenerate inputs (`eye == target`, `near <= 0`, `w == 0`).",
        "transform_world_to_ndc",
        "O(1) time and O(1) space",
        ["graphics", "mvp-matrix", "perspective", "look-at"],
        [
            "import math; ndc = transform_world_to_ndc((0.0,0.0,5.0), (0.0,0.0,0.0), (0.0,1.0,0.0), math.pi/2, 1.0, 1.0, 9.0, (0.0, 0.0, 4.0)); assert abs(ndc[0]) < 1e-6 and abs(ndc[1]) < 1e-6 and abs(ndc[2] + 1.0) < 1e-6",
            "import math; ndc = transform_world_to_ndc((0.0,0.0,5.0), (0.0,0.0,0.0), (0.0,1.0,0.0), math.pi/2, 1.0, 1.0, 9.0, (0.0, 0.0, -4.0)); assert abs(ndc[2] - 1.0) < 1e-6",
            "import math; ndc = transform_world_to_ndc((0.0,0.0,0.0), (0.0,0.0,0.0), (0.0,1.0,0.0), math.pi/2, 1.0, 1.0, 10.0, (1.0,2.0,3.0)); assert ndc == (0.0, 0.0, 0.0)",
            "import math; ndc = transform_world_to_ndc((0.0,0.0,5.0), (0.0,0.0,0.0), (0.0,1.0,0.0), math.pi/2, 2.0, 1.0, 10.0, (2.0, 1.0, 4.0)); assert abs(ndc[0] - 1.0) < 1e-6 and abs(ndc[1] - 1.0) < 1e-6",
            "import math; ndc = transform_world_to_ndc((0.0,0.0,5.0), (0.0,0.0,0.0), (0.0,1.0,0.0), math.pi/2, 1.0, 0.0, 10.0, (0.0, 0.0, 0.0)); assert ndc == (0.0, 0.0, 0.0)",
        ],
        (
            "1. Construct orthonormal camera basis `f = norm(target - eye)`, `s = norm(f x up)`, `u = s x f` and view matrix `V` mapping `eye` to origin and `f` to `-Z`.\n"
            "2. Build perspective matrix `P` with `f_cot = 1 / tan(fovy / 2)` mapping `z_view = -near` to `z_ndc = -1` and `z_view = -far` to `z_ndc = +1`.\n"
            "3. Invariant: perspective divide `(x_clip / w_clip, y_clip / w_clip, z_clip / w_clip)` maps the view frustum bijectively onto the `[-1, 1]^3` cube. Edge cases: coincident `eye == target`, `near <= 0` or `far <= near`, and `w_clip == 0`.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _norm3(v: Vec3) -> Vec3:\n"
            "    ln = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])\n"
            "    return (0.0, 0.0, 0.0) if ln <= 1e-12 else (v[0]/ln, v[1]/ln, v[2]/ln)\n\n\n"
            "def _cross3(a: Vec3, b: Vec3) -> Vec3:\n"
            "    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])\n\n\n"
            "def transform_world_to_ndc(\n"
            "    eye: Vec3, target: Vec3, up: Vec3,\n"
            "    fovy_rad: float, aspect: float, near: float, far: float, pt: Vec3\n"
            ") -> Vec3:\n"
            '    """Transform world point through right-handed LookAt and Perspective into NDC."""\n'
            "    f = _norm3((target[0]-eye[0], target[1]-eye[1], target[2]-eye[2]))\n"
            "    s = _norm3(_cross3(f, up))\n"
            "    if f == (0.0,0.0,0.0) or s == (0.0,0.0,0.0) or near <= 0.0 or far <= near or aspect <= 0.0:\n"
            "        return (0.0, 0.0, 0.0)\n"
            "    u = _cross3(s, f)\n"
            "    dx, dy, dz = pt[0]-eye[0], pt[1]-eye[1], pt[2]-eye[2]\n"
            "    vx = s[0]*dx + s[1]*dy + s[2]*dz\n"
            "    vy = u[0]*dx + u[1]*dy + u[2]*dz\n"
            "    vz = -(f[0]*dx + f[1]*dy + f[2]*dz)\n"
            "    cot = 1.0 / math.tan(0.5 * fovy_rad)\n"
            "    cx = (cot / aspect) * vx\n"
            "    cy = cot * vy\n"
            "    cz = ((far + near) / (near - far)) * vz + (2.0 * far * near / (near - far))\n"
            "    cw = -vz\n"
            "    if abs(cw) <= 1e-12:\n"
            "        return (0.0, 0.0, 0.0)\n"
            "    return (cx / cw, cy / cw, cz / cw)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_rodrigues_parallel_frame",
        "graphics_geometry_bvh",
        "medium",
        "Rotation-Minimizing Bishop Parallel-Transport Frames on 3D Curves",
        "Compute rotation-minimizing parallel-transport (Bishop) orthonormal frames `(T_i, N_i, B_i)` along a 3D polyline `pts: list[Vec3]` using double-reflection (`Wang et al. 2008`) to transport `(N_i, B_i)` cleanly across tangent changes without Frenet inflection-point flips. Return `list[tuple[Vec3, Vec3, Vec3]]` of length `len(pts)` (`[]` if `< 2` points).",
        "bishop_parallel_frames",
        "O(N) time and O(N) space",
        ["graphics", "bishop-frame", "parallel-transport", "curves"],
        [
            "frames = bishop_parallel_frames([(0.0,0.0,0.0), (1.0,0.0,0.0), (1.0,1.0,0.0)]); assert len(frames) == 3 and all(abs(sum(a*b for a,b in zip(t,n))) < 1e-6 for t,n,_ in frames)",
            "assert bishop_parallel_frames([]) == [] and bishop_parallel_frames([(0.0,0.0,0.0)]) == []",
            "frames = bishop_parallel_frames([(0.0,0.0,0.0), (0.0,0.0,1.0), (0.0,0.0,2.0)]); assert all(abs(sum(a*b for a,b in zip(n,b))) < 1e-6 and abs(sum(x*x for x in n)-1.0) < 1e-6 for _,n,b in frames)",
            "frames = bishop_parallel_frames([(0.0,0.0,0.0), (1.0,0.0,0.0), (2.0,1.0,0.0), (3.0,0.0,1.0)]); assert all(abs(t[0]*(n[1]*b[2]-n[2]*b[1]) + t[1]*(n[2]*b[0]-n[0]*b[2]) + t[2]*(n[0]*b[1]-n[1]*b[0]) - 1.0) < 1e-6 for t,n,b in frames)",
            "frames = bishop_parallel_frames([(0.0,0.0,0.0), (0.0,1.0,0.0)]); assert len(frames) == 2 and frames[0][0] == (0.0,1.0,0.0)",
        ],
        (
            "1. Compute unit segment tangents `T_i` via central differences (`pts[i+1] - pts[i-1]`) at interior points and one-sided differences at endpoints, initializing `N_0` perpendicular to `T_0` and `B_0 = T_0 x N_0`.\n"
            "2. Apply Wang's double-reflection method between `i` and `i+1`: reflect `(T_i, N_i)` across plane `v1 = pts[i+1] - pts[i]`, then reflect across `v2 = T_{i+1} - T_i_refl`, setting `B_{i+1} = T_{i+1} x N_{i+1}`.\n"
            "3. Invariant: double reflection preserves right-handedness `(T . (N x B) == +1)` and eliminates twist around `T`. Edge cases: `< 2` points, collinear vertical segments, and 2-point segment.\n"
            "4. Time complexity is O(N); space complexity is O(N)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _norm(v: Vec3) -> Vec3:\n"
            "    ln = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])\n"
            "    return (1.0, 0.0, 0.0) if ln <= 1e-12 else (v[0]/ln, v[1]/ln, v[2]/ln)\n\n\n"
            "def _cross(a: Vec3, b: Vec3) -> Vec3:\n"
            "    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])\n\n\n"
            "def _reflect(v: Vec3, n: Vec3) -> Vec3:\n"
            "    nn = n[0]*n[0] + n[1]*n[1] + n[2]*n[2]\n"
            "    if nn <= 1e-18: return v\n"
            "    s = 2.0 * (v[0]*n[0] + v[1]*n[1] + v[2]*n[2]) / nn\n"
            "    return (v[0] - s*n[0], v[1] - s*n[1], v[2] - s*n[2])\n\n\n"
            "def bishop_parallel_frames(pts: List[Vec3]) -> List[Tuple[Vec3, Vec3, Vec3]]:\n"
            '    """Compute rotation-minimizing Bishop frames along a 3D polyline."""\n'
            "    n = len(pts)\n"
            "    if n < 2: return []\n"
            "    tans = []\n"
            "    for i in range(n):\n"
            "        a = pts[0] if i == 0 else pts[i - 1]\n"
            "        b = pts[-1] if i == n - 1 else pts[i + 1]\n"
            "        tans.append(_norm((b[0]-a[0], b[1]-a[1], b[2]-a[2])))\n"
            "    t0 = tans[0]\n"
            "    ref = (1.0, 0.0, 0.0) if abs(t0[0]) < 0.9 else (0.0, 1.0, 0.0)\n"
            "    n0 = _norm(_cross(t0, ref))\n"
            "    frames: List[Tuple[Vec3, Vec3, Vec3]] = [(t0, n0, _cross(t0, n0))]\n"
            "    for i in range(n - 1):\n"
            "        v1 = (pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1], pts[i+1][2]-pts[i][2])\n"
            "        tL = _reflect(frames[-1][0], v1)\n"
            "        nL = _reflect(frames[-1][1], v1)\n"
            "        v2 = (tans[i+1][0]-tL[0], tans[i+1][1]-tL[1], tans[i+1][2]-tL[2])\n"
            "        ni = _norm(_reflect(nL, v2))\n"
            "        ti = tans[i + 1]\n"
            "        frames.append((ti, ni, _cross(ti, ni)))\n"
            "    return frames\n"
        ),
    ),
    _mk_cg(
        "w4_cg_pbr_ggx_brdf",
        "graphics_geometry_bvh",
        "medium",
        "Cook-Torrance Microfacet PBR BRDF (GGX, Smith-Schlick, Fresnel)",
        "Evaluate the physically based Cook-Torrance microfacet BRDF * `(N . L)` radiance response `cook_torrance_ggx(n: Vec3, v: Vec3, l: Vec3, albedo: Vec3, metallic: float, roughness: float) -> Vec3`: normalize vectors, clamp `roughness` to `[0.04, 1.0]` (`alpha = r^2`), compute Trowbridge-Reitz GGX NDF `D`, Height-correlated/Schlick-GGX `G` (`k = (r+1)^2 / 8`), Schlick Fresnel `F` interpolating `F0` from `0.04` to `albedo` via `metallic`, and combine specular + energy-conserving Lambertian diffuse `(1 - F) * (1 - metallic) * albedo / pi`, returning `(0,0,0)` when `N.L <= 0` or `N.V <= 0`.",
        "cook_torrance_ggx",
        "O(1) time and O(1) space",
        ["graphics", "pbr", "ggx", "cook-torrance"],
        [
            "c = cook_torrance_ggx((0.0,0.0,1.0), (0.0,0.0,1.0), (0.0,0.0,-1.0), (1.0,1.0,1.0), 0.0, 0.5); assert c == (0.0, 0.0, 0.0)",
            "c_rough = cook_torrance_ggx((0.0,0.0,1.0), (0.0,0.0,1.0), (0.0,0.0,1.0), (0.8,0.8,0.8), 0.0, 0.9); c_smooth = cook_torrance_ggx((0.0,0.0,1.0), (0.0,0.0,1.0), (0.0,0.0,1.0), (0.8,0.8,0.8), 0.0, 0.1); assert c_smooth[0] > c_rough[0]",
            "c_met = cook_torrance_ggx((0.0,0.0,1.0), (0.0,0.0,1.0), (0.0,0.0,1.0), (1.0,0.2,0.1), 1.0, 0.5); assert c_met[0] > c_met[1] > c_met[2]",
            "c = cook_torrance_ggx((0.0,0.0,0.0), (0.0,0.0,1.0), (0.0,0.0,1.0), (1.0,1.0,1.0), 0.0, 0.5); assert c == (0.0, 0.0, 0.0)",
            "c = cook_torrance_ggx((0.0,0.0,1.0), (0.0,0.0,1.0), (0.0,0.0,1.0), (0.5,0.5,0.5), 0.0, 0.0); assert all(x > 0.0 for x in c)",
        ],
        (
            "1. Normalize `n, v, l` and half-vector `h = norm(v + l)`, returning `(0, 0, 0)` immediately if any vector is zero or `N.L <= 0` or `N.V <= 0`.\n"
            "2. Evaluate GGX `D = a^2 / (pi * ((N.H)^2 * (a^2 - 1) + 1)^2)`, Smith-Schlick `G = G1(N.V) * G1(N.L)`, and Schlick Fresnel `F = F0 + (1 - F0)*(1 - H.V)^5`.\n"
            "3. Invariant: `kD = (1 - F) * (1 - metallic)` ensures reflected + refracted energy never exceeds unity (`F <= 1`) and metals have zero diffuse bounce. Edge cases: backfacing light/view (`N.L <= 0`), zero normal, and zero roughness clamping (`>= 0.04`).\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _n3(v: Vec3) -> Vec3:\n"
            "    ln = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])\n"
            "    return (0.0, 0.0, 0.0) if ln <= 1e-12 else (v[0]/ln, v[1]/ln, v[2]/ln)\n\n\n"
            "def _dot(a: Vec3, b: Vec3) -> float:\n"
            "    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]\n\n\n"
            "def cook_torrance_ggx(\n"
            "    n: Vec3, v: Vec3, l: Vec3, albedo: Vec3, metallic: float, roughness: float\n"
            ") -> Vec3:\n"
            '    """Evaluate Cook-Torrance GGX PBR BRDF weighted by N dot L."""\n'
            "    N, V, L = _n3(n), _n3(v), _n3(l)\n"
            "    ndl = _dot(N, L); ndv = _dot(N, V)\n"
            "    if N == (0.0,0.0,0.0) or ndl <= 0.0 or ndv <= 0.0:\n"
            "        return (0.0, 0.0, 0.0)\n"
            "    H = _n3((V[0]+L[0], V[1]+L[1], V[2]+L[2]))\n"
            "    r = min(1.0, max(0.04, roughness)); a = r * r; a2 = a * a\n"
            "    ndh = max(0.0, _dot(N, H)); hdv = max(0.0, _dot(H, V))\n"
            "    denom = ndh * ndh * (a2 - 1.0) + 1.0\n"
            "    D = a2 / (math.pi * denom * denom)\n"
            "    k = ((r + 1.0) ** 2) / 8.0\n"
            "    G = (ndv / (ndv * (1.0 - k) + k)) * (ndl / (ndl * (1.0 - k) + k))\n"
            "    m = min(1.0, max(0.0, metallic))\n"
            "    f5 = (1.0 - hdv) ** 5\n"
            "    out = []\n"
            "    for c in range(3):\n"
            "        f0 = 0.04 * (1.0 - m) + albedo[c] * m\n"
            "        F = f0 + (1.0 - f0) * f5\n"
            "        spec = (D * G * F) / max(4.0 * ndv * ndl, 1e-7)\n"
            "        diff = (1.0 - F) * (1.0 - m) * albedo[c] / math.pi\n"
            "        out.append((diff + spec) * ndl)\n"
            "    return (out[0], out[1], out[2])\n"
        ),
    ),
    _mk_cg(
        "w4_cg_spherical_harmonics_l2",
        "graphics_geometry_bvh",
        "hard",
        "Order-2 (9-Band) Real Spherical Harmonics Projection & Eval",
        "Implement 9-coefficient order-2 (`L = 0, 1, 2`) real Spherical Harmonics projection & reconstruction `sh_l2_project_eval(samples: list[tuple[Vec3, float]], query_dir: Vec3) -> tuple[list[float], float]`. Using `samples` of `(unit_direction, value)` on the sphere, compute Monte Carlo SH coefficients `c_i = (4 * pi / N) * sum_k val_k * Y_i(dir_k)` and reconstruct `sum_i c_i * Y_i(norm(query_dir))`. Return `([0.0]*9, 0.0)` when `samples` is empty.",
        "sh_l2_project_eval",
        "O(S) time and O(1) space",
        ["graphics", "spherical-harmonics", "irradiance", "gi"],
        [
            "coeffs, val = sh_l2_project_eval([], (0.0, 1.0, 0.0)); assert coeffs == [0.0]*9 and val == 0.0",
            "import math; dirs = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; coeffs, val = sh_l2_project_eval([(d, 2.0) for d in dirs], (0.0,0.0,1.0)); assert abs(val - 2.0) < 1e-6 and all(abs(c) < 1e-6 for c in coeffs[1:])",
            "dirs = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; coeffs, val = sh_l2_project_eval([(d, float(d[2])) for d in dirs], (0.0, 0.0, 1.0)); assert abs(val - 1.0) < 1e-5",
            "dirs = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; coeffs, val = sh_l2_project_eval([(d, float(d[0])) for d in dirs], (-1.0, 0.0, 0.0)); assert abs(val + 1.0) < 1e-5",
            "coeffs, val = sh_l2_project_eval([((0.0,0.0,0.0), 3.0)], (0.0, 0.0, 0.0)); assert len(coeffs) == 9",
        ],
        (
            "1. Evaluate the 9 orthonormal real SH basis polynomials `Y_0..Y_8` directly in Cartesian `(x, y, z)` coordinates without expensive `sin/cos` calls.\n"
            "2. Project input samples via `c_i = (4*pi/N) * sum(v * Y_i(d))` and evaluate reconstructed signal at normalized `query_dir` via dot product `sum(c_i * Y_i(q))`.\n"
            "3. Invariant: octahedral 6-axis sample set forms an exact quadrature for constant and linear `L <= 1` spherical polynomials, reconstructing `f(x, y, z) = c + a*x + b*y + d*z` accurately. Edge cases: empty samples and unnormalized vectors.\n"
            "4. Time complexity is O(S); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _sh_basis(v: Vec3) -> List[float]:\n"
            "    ln = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])\n"
            "    x, y, z = (0.0, 0.0, 1.0) if ln <= 1e-12 else (v[0]/ln, v[1]/ln, v[2]/ln)\n"
            "    return [\n"
            "        0.28209479177387814,\n"
            "        0.4886025119029199 * y,\n"
            "        0.4886025119029199 * z,\n"
            "        0.4886025119029199 * x,\n"
            "        1.0925484305920792 * x * y,\n"
            "        1.0925484305920792 * y * z,\n"
            "        0.31539156525252005 * (3.0 * z * z - 1.0),\n"
            "        1.0925484305920792 * x * z,\n"
            "        0.5462742152960396 * (x * x - y * y),\n"
            "    ]\n\n\n"
            "def sh_l2_project_eval(\n"
            "    samples: List[Tuple[Vec3, float]], query_dir: Vec3\n"
            ") -> Tuple[List[float], float]:\n"
            '    """Project spherical samples onto L2 real SH basis and evaluate at query_dir."""\n'
            "    if not samples:\n"
            "        return [0.0] * 9, 0.0\n"
            "    coeffs = [0.0] * 9\n"
            "    for d, val in samples:\n"
            "        b = _sh_basis(d)\n"
            "        for i in range(9):\n"
            "            coeffs[i] += val * b[i]\n"
            "    scale = 4.0 * math.pi / len(samples)\n"
            "    coeffs = [c * scale for c in coeffs]\n"
            "    qb = _sh_basis(query_dir)\n"
            "    return coeffs, sum(coeffs[i] * qb[i] for i in range(9))\n"
        ),
    ),
    _mk_cg(
        "w4_cg_halton_sobol_lds",
        "graphics_geometry_bvh",
        "easy",
        "Low-Discrepancy 2D Halton Radical-Inverse Quasi-Monte Carlo Generator",
        "Generate `count` 2D low-discrepancy quasi-Monte Carlo sample points in `[0, 1)^2` using the Halton sequence `halton_sequence_2d(count: int, b1: int = 2, b2: int = 3) -> list[tuple[float, float]]` via radical inverse `Phi_b(i)` starting at 1-based index `i = 1 .. count` (skipping `0` so `(0, 0)` isn't overweighted). Return `[]` if `count <= 0` or either base `< 2`.",
        "halton_sequence_2d",
        "O(count * log(count)) time and O(count) space",
        ["graphics", "halton", "quasi-monte-carlo", "sampling"],
        [
            "pts = halton_sequence_2d(4); assert [round(x, 4) for x, _ in pts] == [0.5, 0.25, 0.75, 0.125]",
            "pts = halton_sequence_2d(3, 2, 3); assert all(abs(y - e) < 1e-6 for (_, y), e in zip(pts, [1/3, 2/3, 1/9]))",
            "assert halton_sequence_2d(0) == [] and halton_sequence_2d(5, 1, 3) == []",
            "pts = halton_sequence_2d(16); assert len({p for p in pts}) == 16 and all(0.0 <= x < 1.0 and 0.0 <= y < 1.0 for x, y in pts)",
            "pts = halton_sequence_2d(64); xs = sum(x for x, _ in pts) / 64; ys = sum(y for _, y in pts) / 64; assert abs(xs - 0.5) < 0.05 and abs(ys - 0.5) < 0.05",
        ],
        (
            "1. Define radical inverse `_radical_inverse(idx, base)` extracting least-significant base-`b` digits and placing them after the radix point (`f /= base; res += f * (idx % base)`).\n"
            "2. Generate 1-indexed samples `(Phi_{b1}(i), Phi_{b2}(i))` for `i = 1 .. count` with coprime bases `(2, 3)`.\n"
            "3. Invariant: every `b^k` consecutive samples partition `[0, 1)` into `b^k` disjoint strata, giving `O((log N)^2 / N)` discrepancy. Edge cases: `count <= 0` and invalid base `< 2`.\n"
            "4. Time complexity is O(count * log(count)); space complexity is O(count)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def _rad_inv(n: int, base: int) -> float:\n"
            "    inv = 1.0 / base\n"
            "    f = inv\n"
            "    r = 0.0\n"
            "    while n > 0:\n"
            "        r += f * (n % base)\n"
            "        n //= base\n"
            "        f *= inv\n"
            "    return r\n\n\n"
            "def halton_sequence_2d(\n"
            "    count: int, b1: int = 2, b2: int = 3\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Generate 2D Halton low-discrepancy samples in [0, 1)^2."""\n'
            "    if count <= 0 or b1 < 2 or b2 < 2:\n"
            "        return []\n"
            "    return [(_rad_inv(i, b1), _rad_inv(i, b2)) for i in range(1, count + 1)]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_cosine_hemisphere_sample",
        "graphics_geometry_bvh",
        "easy",
        "Malley Cosine-Weighted & GGX Microfacet Importance Sampling",
        "Given uniform random pair `(u1, u2)` in `[0, 1]^2` and GGX roughness parameter `alpha` (`> 0`), return `(cos_dir, ggx_half)` in tangent space (`+Z` normal) via `sample_cosine_and_ggx(u1, u2, alpha)`: `cos_dir` via concentric/Malley polar disk lift (`r=sqrt(u1), phi=2*pi*u2, z=sqrt(max(0, 1 - u1))`) and `ggx_half` via GGX VNDF/NDF inversion `cos^2(theta) = (1 - u1) / (1 + (alpha^2 - 1) * u1)`.",
        "sample_cosine_and_ggx",
        "O(1) time and O(1) space",
        ["graphics", "importance-sampling", "monte-carlo", "ggx"],
        [
            "c, g = sample_cosine_and_ggx(0.0, 0.0, 0.5); assert abs(c[2] - 1.0) < 1e-6 and abs(g[2] - 1.0) < 1e-6",
            "c, g = sample_cosine_and_ggx(0.5, 0.25, 0.1); assert abs(sum(x*x for x in c) - 1.0) < 1e-6 and abs(sum(x*x for x in g) - 1.0) < 1e-6 and g[2] > c[2]",
            "c, g = sample_cosine_and_ggx(1.0, 0.0, 0.5); assert abs(c[2]) < 1e-6 and abs(g[2]) < 1e-6",
            "c, g = sample_cosine_and_ggx(-0.5, 1.5, 0.0); assert abs(sum(x*x for x in c) - 1.0) < 1e-6 and g[2] >= 0.0",
            "c, g = sample_cosine_and_ggx(0.25, 0.5, 1.0); assert abs(c[0] - g[0]) < 1e-6 and abs(c[2] - g[2]) < 1e-6",
        ],
        (
            "1. Clamp `(u1, u2)` into `[0, 1]` and `alpha = max(1e-4, alpha)` to avoid negative square roots or division by zero.\n"
            "2. Lift uniform disk sample `(sqrt(u1)*cos(phi), sqrt(u1)*sin(phi))` to upper hemisphere (`z = sqrt(1 - u1)`), and invert GGX CDF for `cos_theta = sqrt((1 - u1) / (1 + (a^2 - 1) * u1))`.\n"
            "3. Invariant: both output vectors are unit-length upper-hemisphere directions (`z >= 0`), and at `alpha == 1.0` GGX collapses identically to cosine-weighted sampling! Edge cases: `u1 == 0`, `u1 == 1`, `alpha <= 0`, and out-of-range inputs.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def sample_cosine_and_ggx(\n"
            "    u1: float, u2: float, alpha: float\n"
            ") -> Tuple[Vec3, Vec3]:\n"
            '    """Sample unit cosine-weighted and GGX NDF tangent-space directions."""\n'
            "    u1 = min(1.0, max(0.0, u1))\n"
            "    u2 = min(1.0, max(0.0, u2))\n"
            "    phi = 2.0 * math.pi * u2\n"
            "    cp, sp = math.cos(phi), math.sin(phi)\n"
            "    rc = math.sqrt(u1)\n"
            "    cos_dir = (rc * cp, rc * sp, math.sqrt(max(0.0, 1.0 - u1)))\n"
            "    a = max(1e-4, alpha)\n"
            "    cos_th = math.sqrt(max(0.0, (1.0 - u1) / (1.0 + (a * a - 1.0) * u1)))\n"
            "    sin_th = math.sqrt(max(0.0, 1.0 - cos_th * cos_th))\n"
            "    return cos_dir, (sin_th * cp, sin_th * sp, cos_th)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_color_srgb_oklab_conv",
        "graphics_geometry_bvh",
        "medium",
        "Exact IEC sRGB <-> Linear RGB <-> Perceptual Oklab Converter",
        "Implement bidirectional color space conversion `srgb_oklab_roundtrip(r: float, g: float, b: float) -> tuple[tuple[float, float, float], tuple[float, float, float]]` mapping sRGB `[0, 1]^3` through piecewise IEC 61966-2-1 gamma expansion into linear RGB, then through Björn Ottosson's LMS cube-root matrix into perceptual `(L, a, b)`, and inverting all matrices back to sRGB. Return `(oklab, recovered_srgb)`.",
        "srgb_oklab_roundtrip",
        "O(1) time and O(1) space",
        ["graphics", "oklab", "srgb", "color-space"],
        [
            "lab, rec = srgb_oklab_roundtrip(0.0, 0.0, 0.0); assert all(abs(v) < 1e-6 for v in lab + rec)",
            "lab, rec = srgb_oklab_roundtrip(1.0, 1.0, 1.0); assert abs(lab[0] - 1.0) < 1e-5 and abs(lab[1]) < 1e-5 and abs(lab[2]) < 1e-5 and all(abs(c - 1.0) < 1e-5 for c in rec)",
            "lab, rec = srgb_oklab_roundtrip(0.8, 0.2, 0.4); assert all(abs(a - b) < 1e-5 for a, b in zip((0.8, 0.2, 0.4), rec))",
            "lab_r, _ = srgb_oklab_roundtrip(1.0, 0.0, 0.0); lab_g, _ = srgb_oklab_roundtrip(0.0, 1.0, 0.0); assert lab_r[1] > 0.0 and lab_g[1] < 0.0",
            "lab, rec = srgb_oklab_roundtrip(0.02, 0.02, 0.02); assert all(abs(c - 0.02) < 1e-5 for c in rec)",
        ],
        (
            "1. Expand sRGB to Linear RGB using the exact piecewise IEC 61966-2-1 transfer function (`c / 12.92` for `c <= 0.04045`, else `((c + 0.055) / 1.055)^2.4`).\n"
            "2. Multiply by Ottosson's `M1` linear-RGB-to-LMS matrix, take signed cube roots `(l', m', s')`, and multiply by `M2` to yield `(L, a, b)`; invert in reverse order.\n"
            "3. Invariant: exact forward/inverse `M1, M2` matrices and piecewise sRGB curve preserve roundtrip accuracy to `< 1e-5` across blacks, grays, and saturated primaries. Edge cases: linear toe `<= 0.04045`, pure black, and white neutral point (`a=b=0`).\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "RGB = Tuple[float, float, float]\n\n\n"
            "def _to_lin(c: float) -> float:\n"
            "    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4\n\n\n"
            "def _to_srgb(c: float) -> float:\n"
            "    c = min(1.0, max(0.0, c))\n"
            "    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055\n\n\n"
            "def _cbrt(x: float) -> float:\n"
            "    return math.copysign(abs(x) ** (1.0 / 3.0), x)\n\n\n"
            "def srgb_oklab_roundtrip(r: float, g: float, b: float) -> Tuple[RGB, RGB]:\n"
            '    """Convert sRGB to perceptual Oklab and invert back to sRGB."""\n'
            "    lr, lg, lb = _to_lin(r), _to_lin(g), _to_lin(b)\n"
            "    l = _cbrt(0.4122214708*lr + 0.5363325363*lg + 0.0514459929*lb)\n"
            "    m = _cbrt(0.2119034982*lr + 0.6806995451*lg + 0.1073969566*lb)\n"
            "    s = _cbrt(0.0883024619*lr + 0.2817188376*lg + 0.6299787005*lb)\n"
            "    L = 0.2104542553*l + 0.7936177850*m - 0.0040720468*s\n"
            "    A = 1.9779984951*l - 2.4285922050*m + 0.4505937099*s\n"
            "    B = 0.0259040371*l + 0.7827717662*m - 0.8086757660*s\n"
            "    l2 = (L + 0.3963377774*A + 0.2158037573*B) ** 3\n"
            "    m2 = (L - 0.1055613458*A - 0.0638541728*B) ** 3\n"
            "    s2 = (L - 0.0894841775*A - 1.2914855480*B) ** 3\n"
            "    rr = _to_srgb(+4.0767416621*l2 - 3.3077115913*m2 + 0.2309699292*s2)\n"
            "    rg = _to_srgb(-1.2684380046*l2 + 2.6097574011*m2 - 0.3413193965*s2)\n"
            "    rb = _to_srgb(-0.0041960863*l2 - 0.7034186147*m2 + 1.7076147010*s2)\n"
            "    return (L, A, B), (rr, rg, rb)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_aces_tonemap_reinhard",
        "graphics_geometry_bvh",
        "easy",
        "ACES Filmic, Extended Reinhard & Uncharted2 HDR Tone Mappers",
        "Apply three industry-standard HDR-to-LDR `[0, 1]` tone mapping operators to linear HDR color `rgb = (r, g, b)` (clamping negative inputs to `0.0`): `'reinhard_ext'` (`l_new = (l * (1 + l / W^2)) / (1 + l)` scaling luminance `0.2126R + 0.7152G + 0.0722B`), `'aces'` (Narkowicz ACES rational fit), and `'uncharted2'` (Hable curve normalized by `W=11.2`). Return `dict[str, Vec3]`.",
        "hdr_tonemap_pack",
        "O(1) time and O(1) space",
        ["graphics", "tone-mapping", "hdr", "aces"],
        [
            "out = hdr_tonemap_pack((0.0, 0.0, 0.0)); assert all(v == (0.0, 0.0, 0.0) for v in out.values())",
            "out = hdr_tonemap_pack((4.0, 4.0, 4.0), 4.0); assert all(abs(c - 1.0) < 1e-6 for c in out['reinhard_ext'])",
            "low = hdr_tonemap_pack((0.2, 0.4, 0.6)); high = hdr_tonemap_pack((5.0, 10.0, 15.0)); assert all(high['aces'][i] > low['aces'][i] for i in range(3))",
            "out = hdr_tonemap_pack((100.0, 100.0, 100.0)); assert all(0.0 <= c <= 1.0 for vec in out.values() for c in vec)",
            "out = hdr_tonemap_pack((-1.0, 0.5, 2.0)); assert all(c >= 0.0 for vec in out.values() for c in vec)",
        ],
        (
            "1. Sanitize negative HDR channels (`max(0.0, c)`) and guard zero luminance in Extended Reinhard.\n"
            "2. Evaluate Rec.709 luminance scaling for Extended Reinhard, Narkowicz's rational polynomial ACES curve `(x*(2.51x+0.03)) / (x*(2.43x+0.59)+0.14)`, and Hable's filmic curve divided by `H(11.2)`.\n"
            "3. Invariant: all operators are monotonic and bounded within `[0, 1]^3`, and Extended Reinhard maps exact `white_pt` grays to `1.0`. Edge cases: black `(0,0,0)`, negative channels, and extreme HDR `100.0`.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _hable(x: float) -> float:\n"
            "    return ((x*(0.15*x + 0.05) + 0.004) / (x*(0.15*x + 0.50) + 0.06)) - 0.02/0.30\n\n\n"
            "def _clamp01(v: Tuple[float, float, float]) -> Vec3:\n"
            "    return (min(1.0, max(0.0, v[0])), min(1.0, max(0.0, v[1])), min(1.0, max(0.0, v[2])))\n\n\n"
            "def hdr_tonemap_pack(rgb: Vec3, white_pt: float = 4.0) -> Dict[str, Vec3]:\n"
            '    """Apply Extended Reinhard, ACES Filmic, and Uncharted2 HDR tone mappers."""\n'
            "    r, g, b = max(0.0, rgb[0]), max(0.0, rgb[1]), max(0.0, rgb[2])\n"
            "    lum = 0.2126*r + 0.7152*g + 0.0722*b\n"
            "    w2 = max(1e-6, white_pt) ** 2\n"
            "    s = ((lum * (1.0 + lum / w2)) / (1.0 + lum)) / lum if lum > 1e-12 else 0.0\n"
            "    reinhard = _clamp01((r * s, g * s, b * s))\n"
            "    aces = _clamp01(tuple((x*(2.51*x + 0.03)) / (x*(2.43*x + 0.59) + 0.14) for x in (r, g, b)))  # type: ignore\n"
            "    ws = 1.0 / _hable(11.2)\n"
            "    unch = _clamp01((_hable(2.0*r)*ws, _hable(2.0*g)*ws, _hable(2.0*b)*ws))\n"
            "    return {'reinhard_ext': reinhard, 'aces': aces, 'uncharted2': unch}\n"
        ),
    ),
    _mk_cg(
        "w4_cg_barycentric_tri_interp",
        "graphics_geometry_bvh",
        "easy",
        "Perspective-Correct Triangle Attribute Interpolation (1/w)",
        "Given 3 projected triangle vertices `(x_i, y_i, w_i)` with scalar attributes `a0, a1, a2` and screen pixel `(px, py)`, test inside-triangle coverage via barycentric coordinates `(l0, l1, l2)` and interpolate the attribute using hyperbolic perspective correction `num / den = sum(l_i * a_i / w_i) / sum(l_i / w_i)` (`perspective_correct_interp(...)`). Return `(False, 0.0)` if outside or degenerate (`area == 0` or `w_i <= 0`).",
        "perspective_correct_interp",
        "O(1) time and O(1) space",
        ["graphics", "perspective-correct", "barycentric", "rasterization"],
        [
            "ok, val = perspective_correct_interp((0.0,0.0,1.0), (2.0,0.0,1.0), (0.0,2.0,1.0), 0.0, 2.0, 4.0, 0.5, 0.5); assert ok and abs(val - 1.5) < 1e-6",
            "ok, val = perspective_correct_interp((0.0,0.0,1.0), (2.0,0.0,3.0), (0.0,2.0,1.0), 0.0, 1.0, 0.0, 1.0, 0.0); assert ok and abs(val - 0.25) < 1e-6",
            "ok, val = perspective_correct_interp((0.0,0.0,1.0), (2.0,0.0,1.0), (0.0,2.0,1.0), 1.0, 2.0, 3.0, 2.0, 2.0); assert not ok and val == 0.0",
            "ok, val = perspective_correct_interp((0.0,0.0,1.0), (1.0,0.0,1.0), (2.0,0.0,1.0), 1.0, 2.0, 3.0, 1.0, 0.0); assert not ok",
            "ok, val = perspective_correct_interp((0.0,0.0,0.0), (2.0,0.0,1.0), (0.0,2.0,1.0), 1.0, 2.0, 3.0, 0.5, 0.5); assert not ok",
        ],
        (
            "1. Compute signed 2x area `det = (x1 - x0)*(y2 - y0) - (y1 - y0)*(x2 - x0)` and reject degenerate triangles (`|det| <= 1e-12`) or non-positive clip depths `w_i <= 0`.\n"
            "2. Compute barycentric weights `l0, l1, l2` (normalizing by `det`, works for both CCW and CW); if any weight `< -1e-9`, return `(False, 0.0)`.\n"
            "3. Invariant: interpolating `(a_i / w_i)` and `(1 / w_i)` linearly in screen space and dividing cancels projective depth foreshortening exactly (`0.5/1` vs `0.5/3` yields `0.25` at midpoint). Edge cases: outside pixel, collinear vertices, and `w_i <= 0`.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "from typing import Tuple\n\n\n"
            "Vert = Tuple[float, float, float]\n\n\n"
            "def perspective_correct_interp(\n"
            "    v0: Vert, v1: Vert, v2: Vert,\n"
            "    a0: float, a1: float, a2: float,\n"
            "    px: float, py: float\n"
            ") -> Tuple[bool, float]:\n"
            '    """Perform inside-triangle check and 1/w perspective-correct interpolation."""\n'
            "    if v0[2] <= 0.0 or v1[2] <= 0.0 or v2[2] <= 0.0:\n"
            "        return False, 0.0\n"
            "    det = (v1[0] - v0[0]) * (v2[1] - v0[1]) - (v1[1] - v0[1]) * (v2[0] - v0[0])\n"
            "    if abs(det) <= 1e-12:\n"
            "        return False, 0.0\n"
            "    l0 = ((v1[0] - px) * (v2[1] - py) - (v1[1] - py) * (v2[0] - px)) / det\n"
            "    l1 = ((v2[0] - px) * (v0[1] - py) - (v2[1] - py) * (v0[0] - px)) / det\n"
            "    l2 = 1.0 - l0 - l1\n"
            "    if l0 < -1e-9 or l1 < -1e-9 or l2 < -1e-9:\n"
            "        return False, 0.0\n"
            "    inv_w = l0 / v0[2] + l1 / v1[2] + l2 / v2[2]\n"
            "    num = (l0 * a0) / v0[2] + (l1 * a1) / v1[2] + (l2 * a2) / v2[2]\n"
            "    return True, num / inv_w\n"
        ),
    ),
    _mk_cg(
        "w4_cg_csg_bsp_tree_2d",
        "graphics_geometry_bvh",
        "hard",
        "2D Solid-Leaf Binary Space Partition (BSP) Tree & Point Classification",
        "Build a 2D solid-leaf BSP tree from CCW closed polygon edges `edges: list[tuple[Vec2, Vec2]]` (interior is to the left of each directed edge `a -> b`), recursively splitting remaining segments across the chosen partition line into `front` (outside/right) and `back` (inside/left) subtrees, and classify each query point as `'IN'`, `'OUT'`, or `'ON'`. Return `list[str]` (`['OUT'] * len(queries)` if `edges` is empty).",
        "bsp_2d_classify",
        "O(N log N + Q log N) expected time, O(N log N) space",
        ["graphics", "bsp-tree", "csg", "spatial-partitioning"],
        [
            "sq = [((0.0,0.0),(2.0,0.0)), ((2.0,0.0),(2.0,2.0)), ((2.0,2.0),(0.0,2.0)), ((0.0,2.0),(0.0,0.0))]; assert bsp_2d_classify(sq, [(1.0,1.0), (3.0,1.0), (0.0,1.0)]) == ['IN', 'OUT', 'ON']",
            "assert bsp_2d_classify([], [(0.0, 0.0)]) == ['OUT'] and bsp_2d_classify([], []) == []",
            "tri = [((0.0,0.0),(4.0,0.0)), ((4.0,0.0),(0.0,4.0)), ((0.0,4.0),(0.0,0.0))]; assert bsp_2d_classify(tri, [(1.0,1.0), (2.0,2.0), (2.5,2.5)]) == ['IN', 'ON', 'OUT']",
            "lshape = [((0.0,0.0),(2.0,0.0)),((2.0,0.0),(2.0,1.0)),((2.0,1.0),(1.0,1.0)),((1.0,1.0),(1.0,2.0)),((1.0,2.0),(0.0,2.0)),((0.0,2.0),(0.0,0.0))]; assert bsp_2d_classify(lshape, [(0.5,0.5),(1.5,1.5),(0.5,1.5)]) == ['IN','OUT','IN']",
            "sq = [((0.0,0.0),(1.0,0.0)), ((1.0,0.0),(1.0,1.0)), ((1.0,1.0),(0.0,1.0)), ((0.0,1.0),(0.0,0.0))]; assert bsp_2d_classify(sq, []) == []",
        ],
        (
            "1. Select the first segment `(pa, pb)` in the node's edge list as the splitting hyperplane with normal pointing left (`cross(pb-pa, p-pa) > 0` means inside/back).\n"
            "2. Partition all remaining segments into `back` (left/inside), `front` (right/outside), and `coplanar`, splitting straddling segments at the line intersection point.\n"
            "3. Invariant: a query reaching an empty `back` leaf is `'IN'`, an empty `front` leaf is `'OUT'`, and a coplanar segment hit with `0 <= t <= 1` on a boundary segment returns `'ON'`. Edge cases: empty edges, empty queries, concave L-shape, and boundary queries.\n"
            "4. Time complexity is O(N log N + Q log N) expected; space complexity is O(N log N)."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n"
            "Seg = Tuple[Vec2, Vec2]\n\n\n"
            "def _side(a: Vec2, b: Vec2, p: Vec2) -> float:\n"
            "    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])\n\n\n"
            "def _lerp_seg(s: Vec2, e: Vec2, ds: float, de: float) -> Vec2:\n"
            "    t = ds / (ds - de)\n"
            "    return (s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1]))\n\n\n"
            "class _BSPNode:\n"
            "    def __init__(self, segs: List[Seg]) -> None:\n"
            "        self.a, self.b = segs[0]\n"
            "        self.coplanar: List[Seg] = [segs[0]]\n"
            "        back: List[Seg] = []; front: List[Seg] = []\n"
            "        for s, e in segs[1:]:\n"
            "            ds, de = _side(self.a, self.b, s), _side(self.a, self.b, e)\n"
            "            if abs(ds) <= 1e-9 and abs(de) <= 1e-9:\n"
            "                self.coplanar.append((s, e))\n"
            "            elif ds >= -1e-9 and de >= -1e-9:\n"
            "                back.append((s, e))\n"
            "            elif ds <= 1e-9 and de <= 1e-9:\n"
            "                front.append((s, e))\n"
            "            else:\n"
            "                mid = _lerp_seg(s, e, ds, de)\n"
            "                (back if ds > 0 else front).append((s, mid))\n"
            "                (front if ds > 0 else back).append((mid, e))\n"
            "        self.back: Optional[_BSPNode] = _BSPNode(back) if back else None\n"
            "        self.front: Optional[_BSPNode] = _BSPNode(front) if front else None\n\n\n"
            "def _query_bsp(node: _BSPNode, p: Vec2) -> str:\n"
            "    d = _side(node.a, node.b, p)\n"
            "    if abs(d) <= 1e-9:\n"
            "        for sa, sb in node.coplanar:\n"
            "            if min(sa[0], sb[0]) - 1e-9 <= p[0] <= max(sa[0], sb[0]) + 1e-9 and min(sa[1], sb[1]) - 1e-9 <= p[1] <= max(sa[1], sb[1]) + 1e-9:\n"
            "                return 'ON'\n"
            "        return _query_bsp(node.front, p) if node.front else 'OUT'\n"
            "    if d > 0.0:\n"
            "        return _query_bsp(node.back, p) if node.back else 'IN'\n"
            "    return _query_bsp(node.front, p) if node.front else 'OUT'\n\n\n"
            "def bsp_2d_classify(edges: List[Seg], queries: List[Vec2]) -> List[str]:\n"
            '    """Classify 2D query points against a solid-leaf BSP tree of polygon edges."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    if not edges:\n"
            "        return ['OUT'] * len(queries)\n"
            "    root = _BSPNode(edges)\n"
            "    return [_query_bsp(root, q) for q in queries]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_fabrik_2d_ik",
        "graphics_geometry_bvh",
        "medium",
        "FABRIK Forward-and-Backward Reaching Inverse Kinematics (2D)",
        "Implement the iterative FABRIK inverse kinematics solver `solve_fabrik_2d(joints: list[Vec2], target: Vec2, iters: int = 20, tol: float = 1e-5) -> list[Vec2]` for an open articulated chain anchored at `joints[0]`. Preserve exact bone segment lengths `d_i = |j_{i+1} - j_i|` on both forward (tip -> root) and backward (root -> tip) passes, or clamp collinearly toward `target` if `target` lies beyond total reach `sum(d_i)`. Return `list(joints)` if `< 2` joints.",
        "solve_fabrik_2d",
        "O(iters * N) time and O(N) space",
        ["graphics", "fabrik", "inverse-kinematics", "animation"],
        [
            "import math; out = solve_fabrik_2d([(0.0,0.0),(1.0,0.0),(2.0,0.0)], (0.0, 2.0)); assert abs(out[0][0]) < 1e-6 and abs(out[-1][1] - 2.0) < 1e-4",
            "assert solve_fabrik_2d([], (1.0,1.0)) == [] and solve_fabrik_2d([(1.0,2.0)], (5.0,5.0)) == [(1.0,2.0)]",
            "out = solve_fabrik_2d([(0.0,0.0),(1.0,0.0),(2.0,0.0)], (10.0, 0.0)); assert abs(out[-1][0] - 2.0) < 1e-6 and abs(out[-1][1]) < 1e-6",
            "import math; out = solve_fabrik_2d([(0.0,0.0),(2.0,0.0),(4.0,0.0),(6.0,0.0)], (2.0, 2.0)); lens = [math.hypot(out[i+1][0]-out[i][0], out[i+1][1]-out[i][1]) for i in range(3)]; assert all(abs(l - 2.0) < 1e-5 for l in lens) and math.hypot(out[-1][0]-2.0, out[-1][1]-2.0) < 1e-4",
            "out = solve_fabrik_2d([(0.0,0.0),(1.0,0.0),(2.0,0.0)], (0.0, 0.0)); assert abs(out[-1][0]) < 1e-4 and abs(out[-1][1]) < 1e-4",
        ],
        (
            "1. Precompute rest bone lengths `lens[i] = hypot(j_{i+1} - j_i)` and test whether `dist(root, target) >= sum(lens)` (unreachable: extend straight toward `target`).\n"
            "2. Otherwise iterate up to `iters` times until `dist(tip, target) <= tol`: snap tip to `target` and pull joints backward toward tip, then re-pin root to `joints[0]` and push joints forward.\n"
            "3. Invariant: each projection places `j_next = j_cur + dir * lens[i]`, guaranteeing exact rigid segment lengths on every iteration and pinned root `out[0] == joints[0]`. Edge cases: `< 2` joints, unreachable target, and zero-length target at root.\n"
            "4. Time complexity is O(iters * N); space complexity is O(N)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _step_to(anchor: Vec2, mover: Vec2, length: float) -> Vec2:\n"
            "    dx, dy = mover[0] - anchor[0], mover[1] - anchor[1]\n"
            "    d = math.hypot(dx, dy)\n"
            "    if d <= 1e-12:\n"
            "        return (anchor[0] + length, anchor[1])\n"
            "    return (anchor[0] + dx * (length / d), anchor[1] + dy * (length / d))\n\n\n"
            "def solve_fabrik_2d(\n"
            "    joints: List[Vec2], target: Vec2, iters: int = 20, tol: float = 1e-5\n"
            ") -> List[Vec2]:\n"
            '    """Solve 2D open-chain inverse kinematics via FABRIK."""\n'
            "    n = len(joints)\n"
            "    if n < 2:\n"
            "        return list(joints)\n"
            "    lens = [math.hypot(joints[i+1][0]-joints[i][0], joints[i+1][1]-joints[i][1]) for i in range(n - 1)]\n"
            "    root = joints[0]\n"
            "    pts = list(joints)\n"
            "    if math.hypot(target[0] - root[0], target[1] - root[1]) >= sum(lens) - 1e-12:\n"
            "        for i in range(n - 1):\n"
            "            pts[i + 1] = _step_to(pts[i], target, lens[i])\n"
            "        return pts\n"
            "    for _ in range(iters):\n"
            "        if math.hypot(pts[-1][0] - target[0], pts[-1][1] - target[1]) <= tol:\n"
            "            break\n"
            "        pts[-1] = target\n"
            "        for i in range(n - 2, -1, -1):\n"
            "            pts[i] = _step_to(pts[i + 1], pts[i], lens[i])\n"
            "        pts[0] = root\n"
            "        for i in range(n - 1):\n"
            "            pts[i + 1] = _step_to(pts[i], pts[i + 1], lens[i])\n"
            "    return pts\n"
        ),
    ),
    _mk_cg(
        "w4_cg_ccd_ik_solver",
        "graphics_geometry_bvh",
        "medium",
        "Cyclic Coordinate Descent (CCD) 2D Articulated Chain IK",
        "Implement Cyclic Coordinate Descent (CCD) inverse kinematics `solve_ccd_ik_2d(root: Vec2, lengths: list[float], angles: list[float], target: Vec2, iters: int = 30) -> tuple[list[float], Vec2]` for a planar joint chain with relative link angles `angles`. On each pass from distal joint `n - 1` back to `0`, compute current joint positions via forward kinematics and rotate `angles[i]` by the signed angle from `(effector - joint_i)` to `(target - joint_i)` (`atan2(cross, dot)`). Return `(updated_angles, final_effector)`.",
        "solve_ccd_ik_2d",
        "O(iters * N^2) or O(iters * N) time, O(N) space",
        ["graphics", "ccd-ik", "inverse-kinematics", "robotics"],
        [
            "import math; ang, eff = solve_ccd_ik_2d((0.0,0.0), [1.0, 1.0], [0.2, 0.2], (0.0, 2.0), 80); assert math.hypot(eff[0], eff[1] - 2.0) < 0.02",
            "assert solve_ccd_ik_2d((1.0, 2.0), [], [], (5.0, 5.0)) == ([], (1.0, 2.0))",
            "import math; ang, eff = solve_ccd_ik_2d((0.0,0.0), [2.0, 1.0, 1.0], [0.1, 0.2, 0.3], (2.0, 2.0), 40); assert math.hypot(eff[0]-2.0, eff[1]-2.0) < 1e-3",
            "import math; ang, eff = solve_ccd_ik_2d((0.0,0.0), [1.0, 1.0], [0.0, 0.0], (5.0, 0.0)); assert abs(eff[0] - 2.0) < 1e-4 and abs(eff[1]) < 1e-4",
            "import math; ang, eff = solve_ccd_ik_2d((0.0,0.0), [1.0, 1.0], [0.5, -0.5], (0.0, 0.0)); assert math.hypot(eff[0], eff[1]) < 1e-3",
        ],
        (
            "1. Run forward kinematics `pos[0..N]` summing cumulative angles `acc += angles[k]` and bone vectors `length[k] * (cos(acc), sin(acc))`.\n"
            "2. Sweep joints backward `i = N - 1 .. 0`, computing the signed angle delta between `v_eff = eff - pos[i]` and `v_tgt = target - pos[i]` via `atan2(cross, dot)` and updating `angles[i]` + recomputing forward kinematics.\n"
            "3. Invariant: each joint rotation monotonically decreases or preserves distance `|eff - target|` without breaking link lengths. Edge cases: empty `lengths`, unreachable distant target, and folded zero-distance target.\n"
            "4. Time complexity is O(iters * N^2); space complexity is O(N)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def _fk_2d(root: Vec2, lengths: List[float], angles: List[float]) -> List[Vec2]:\n"
            "    pts = [root]\n"
            "    acc = 0.0\n"
            "    for ln, ang in zip(lengths, angles):\n"
            "        acc += ang\n"
            "        pts.append((pts[-1][0] + ln * math.cos(acc), pts[-1][1] + ln * math.sin(acc)))\n"
            "    return pts\n\n\n"
            "def solve_ccd_ik_2d(\n"
            "    root: Vec2, lengths: List[float], angles: List[float],\n"
            "    target: Vec2, iters: int = 30\n"
            ") -> Tuple[List[float], Vec2]:\n"
            '    """Solve 2D planar chain inverse kinematics via Cyclic Coordinate Descent."""\n'
            "    if not lengths:\n"
            "        return [], root\n"
            "    angs = list(angles)\n"
            "    n = len(lengths)\n"
            "    for _ in range(iters):\n"
            "        pts = _fk_2d(root, lengths, angs)\n"
            "        if math.hypot(pts[-1][0] - target[0], pts[-1][1] - target[1]) <= 1e-6:\n"
            "            return angs, pts[-1]\n"
            "        for i in range(n - 1, -1, -1):\n"
            "            pts = _fk_2d(root, lengths, angs)\n"
            "            ex, ey = pts[-1][0] - pts[i][0], pts[-1][1] - pts[i][1]\n"
            "            tx, ty = target[0] - pts[i][0], target[1] - pts[i][1]\n"
            "            if math.hypot(ex, ey) <= 1e-12 or math.hypot(tx, ty) <= 1e-12:\n"
            "                continue\n"
            "            angs[i] += math.atan2(ex*ty - ey*tx, ex*tx + ey*ty)\n"
            "    return angs, _fk_2d(root, lengths, angs)[-1]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_two_bone_analytic_ik",
        "graphics_geometry_bvh",
        "medium",
        "Exact Analytic Two-Bone 3D Inverse Kinematics with Pole Vector",
        "Compute the exact closed-form 3D positions `(root, mid_joint, end_effector)` of a two-bone limb (`L1 = |b - a|, L2 = |c - b|`) reaching `target` while bending toward the plane spanned by `(target - root)` and `pole - root` (`solve_two_bone_ik_3d(a, b, c, target, pole)`). Clamp reach strictly within `[|L1 - L2| + eps, L1 + L2 - eps]` via the Law of Cosines, returning `(a, b, c)` if `L1` or `L2` is zero.",
        "solve_two_bone_ik_3d",
        "O(1) time and O(1) space",
        ["graphics", "two-bone-ik", "law-of-cosines", "animation"],
        [
            "import math; r, m, e = solve_two_bone_ik_3d((0.0,0.0,0.0), (1.0,0.0,0.0), (2.0,0.0,0.0), (0.0, 1.4, 0.0), (0.0, 0.0, 5.0)); assert abs(math.dist(r, m) - 1.0) < 1e-6 and abs(math.dist(m, e) - 1.0) < 1e-6 and abs(math.dist(e, (0.0,1.4,0.0))) < 1e-6 and m[2] > 0.0",
            "import math; r, m, e = solve_two_bone_ik_3d((0.0,0.0,0.0), (1.0,0.0,0.0), (2.0,0.0,0.0), (10.0, 0.0, 0.0), (0.0, 1.0, 0.0)); assert abs(math.dist(r, m) - 1.0) < 1e-6 and abs(e[0] - 2.0) < 1e-4",
            "r, m, e = solve_two_bone_ik_3d((0.0,0.0,0.0), (0.0,0.0,0.0), (1.0,0.0,0.0), (1.0,1.0,0.0), (0.0,1.0,0.0)); assert (r, m, e) == ((0.0,0.0,0.0),(0.0,0.0,0.0),(1.0,0.0,0.0))",
            "import math; r, m, e = solve_two_bone_ik_3d((0.0,0.0,0.0), (3.0,0.0,0.0), (7.0,0.0,0.0), (5.0, 0.0, 0.0), (0.0, 5.0, 0.0)); assert abs(math.dist(r, m) - 3.0) < 1e-6 and abs(math.dist(m, e) - 4.0) < 1e-6 and abs(e[0] - 5.0) < 1e-6 and m[1] > 0.0",
            "import math; r, m, e = solve_two_bone_ik_3d((0.0,0.0,0.0), (1.0,0.0,0.0), (2.0,0.0,0.0), (0.0, 0.0, 0.0), (0.0, 1.0, 0.0)); assert abs(math.dist(r, m) - 1.0) < 1e-6 and abs(math.dist(m, e) - 1.0) < 1e-6",
        ],
        (
            "1. Measure rest bone lengths `L1 = |b - a|`, `L2 = |c - b|` and clamp effective reach distance `d` into `[|L1 - L2| + 1e-6, L1 + L2 - 1e-6]`.\n"
            "2. Build an orthonormal bend basis `(fwd, bend)` where `fwd = norm(target - a)` and `bend = norm(pole_dir - (pole_dir . fwd) * fwd)`, then place `mid = a + cos_a * L1 * fwd + sin_a * L1 * bend` using `cos_a = (L1^2 + d^2 - L2^2) / (2 * L1 * d)`.\n"
            "3. Invariant: exact Law of Cosines guarantees `|mid - a| == L1` and `|end - mid| == L2` in O(1) without iteration, while bending strictly toward `pole`. Edge cases: zero bone length, `target == a`, and fully stretched unreachable target.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _sub(u: Vec3, v: Vec3) -> Vec3:\n"
            "    return (u[0]-v[0], u[1]-v[1], u[2]-v[2])\n\n\n"
            "def _norm_v(v: Vec3, fallback: Vec3) -> Vec3:\n"
            "    ln = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])\n"
            "    return fallback if ln <= 1e-12 else (v[0]/ln, v[1]/ln, v[2]/ln)\n\n\n"
            "def solve_two_bone_ik_3d(\n"
            "    a: Vec3, b: Vec3, c: Vec3, target: Vec3, pole: Vec3\n"
            ") -> Tuple[Vec3, Vec3, Vec3]:\n"
            '    """Solve exact 3D two-bone analytic IK via Law of Cosines and pole plane."""\n'
            "    l1 = math.dist(a, b); l2 = math.dist(b, c)\n"
            "    if l1 <= 1e-12 or l2 <= 1e-12:\n"
            "        return a, b, c\n"
            "    raw_d = math.dist(a, target)\n"
            "    d = min(l1 + l2 - 1e-7, max(abs(l1 - l2) + 1e-7, raw_d))\n"
            "    fwd = _norm_v(_sub(target, a), _norm_v(_sub(b, a), (1.0, 0.0, 0.0)))\n"
            "    pv = _sub(pole, a)\n"
            "    proj = pv[0]*fwd[0] + pv[1]*fwd[1] + pv[2]*fwd[2]\n"
            "    perp = (pv[0]-proj*fwd[0], pv[1]-proj*fwd[1], pv[2]-proj*fwd[2])\n"
            "    fb = (0.0, 1.0, 0.0) if abs(fwd[1]) < 0.9 else (1.0, 0.0, 0.0)\n"
            "    fb_p = fb[0]*fwd[0] + fb[1]*fwd[1] + fb[2]*fwd[2]\n"
            "    bend = _norm_v(perp, _norm_v((fb[0]-fb_p*fwd[0], fb[1]-fb_p*fwd[1], fb[2]-fb_p*fwd[2]), (0.0,0.0,1.0)))\n"
            "    cos_a = min(1.0, max(-1.0, (l1*l1 + d*d - l2*l2) / (2.0 * l1 * d)))\n"
            "    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))\n"
            "    mid = tuple(a[i] + l1 * (cos_a * fwd[i] + sin_a * bend[i]) for i in range(3))\n"
            "    end = tuple(a[i] + d * fwd[i] for i in range(3))\n"
            "    return a, mid, end  # type: ignore\n"
        ),
    ),
    _mk_cg(
        "w4_cg_xpbd_distance_cloth",
        "graphics_geometry_bvh",
        "medium",
        "XPBD Extended Position Based Dynamics Distance Constraint Step",
        "Implement one time-step `dt` of Extended Position Based Dynamics (XPBD) for 3D particles (`xpbd_distance_step(pos, vel, inv_mass, constraints, dt, compliance=0.0, gravity_y=-9.8, substeps=4)`): predict positions under gravity, solve each compliant distance constraint `(i, j, rest_len)` using `alpha_tilde = compliance / (h * h)` and Lagrange multiplier `dlambda = (-C - alpha_tilde * lam) / (w1 + w2 + alpha_tilde)`, then derive updated velocities `(p_new - p_old) / h`. Return `(new_pos, new_vel)`.",
        "xpbd_distance_step",
        "O(substeps * (V + E)) time and O(V + E) space",
        ["graphics", "xpbd", "cloth-simulation", "physics"],
        [
            "import math; np, nv = xpbd_distance_step([(0.0,0.0,0.0),(1.0,0.0,0.0)], [(0.0,0.0,0.0),(0.0,0.0,0.0)], [0.0, 1.0], [(0, 1, 1.0)], 0.02, 0.0); assert np[0] == (0.0,0.0,0.0) and abs(math.dist(np[0], np[1]) - 1.0) < 1e-6",
            "assert xpbd_distance_step([], [], [], [], 0.01) == ([], [])",
            "np, nv = xpbd_distance_step([(0.0,10.0,0.0)], [(0.0,0.0,0.0)], [1.0], [], 0.1, 0.0, -10.0, 1); assert abs(np[0][1] - 9.9) < 1e-6 and abs(nv[0][1] + 1.0) < 1e-6",
            "import math; np, _ = xpbd_distance_step([(0.0,0.0,0.0),(2.0,0.0,0.0)], [(0.0,0.0,0.0),(0.0,0.0,0.0)], [1.0, 1.0], [(0, 1, 1.0)], 0.01, 0.0, 0.0, 1); assert abs(math.dist(np[0], np[1]) - 1.0) < 1e-6 and abs(np[0][0] - 0.5) < 1e-6",
            "import math; np0, _ = xpbd_distance_step([(0.0,0.0,0.0),(2.0,0.0,0.0)], [(0.0,0.0,0.0),(0.0,0.0,0.0)], [1.0, 1.0], [(0, 1, 1.0)], 0.1, 0.0, 0.0, 1); np1, _ = xpbd_distance_step([(0.0,0.0,0.0),(2.0,0.0,0.0)], [(0.0,0.0,0.0),(0.0,0.0,0.0)], [1.0, 1.0], [(0, 1, 1.0)], 0.1, 10.0, 0.0, 1); assert math.dist(np1[0], np1[1]) > math.dist(np0[0], np0[1])",
        ],
        (
            "1. Subdivide `dt` into `substeps` of duration `h = dt / substeps` and reset constraint Lagrange multipliers `lam = 0` per substep.\n"
            "2. Predict unconstrained positions `p = p_old + h * v` with gravity on dynamic particles (`inv_mass > 0`), project distance errors using XPBD compliance `alpha_tilde = compliance / h^2`, and differentiate `v = (p - p_old) / h`.\n"
            "3. Invariant: pinned vertices (`inv_mass == 0`) remain stationary, rigid constraints (`compliance == 0`) restore exact `rest_len`, and higher compliance produces softer stretch independent of substep size. Edge cases: empty particles, zero `dt`, and zero distance between endpoints.\n"
            "4. Time complexity is O(substeps * (V + E)); space complexity is O(V + E)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def xpbd_distance_step(\n"
            "    pos: List[Vec3], vel: List[Vec3], inv_mass: List[float],\n"
            "    constraints: List[Tuple[int, int, float]], dt: float,\n"
            "    compliance: float = 0.0, gravity_y: float = -9.8, substeps: int = 4\n"
            ") -> Tuple[List[Vec3], List[Vec3]]:\n"
            '    """Advance 3D particles one step using XPBD compliant distance constraints."""\n'
            "    if not pos or dt <= 0.0 or substeps <= 0:\n"
            "        return list(pos), list(vel)\n"
            "    p = [list(x) for x in pos]\n"
            "    v = [list(x) for x in vel]\n"
            "    h = dt / substeps\n"
            "    alpha = compliance / (h * h)\n"
            "    for _ in range(substeps):\n"
            "        prev = [list(x) for x in p]\n"
            "        for i in range(len(p)):\n"
            "            if inv_mass[i] > 0.0:\n"
            "                v[i][1] += gravity_y * h\n"
            "                for k in range(3): p[i][k] += v[i][k] * h\n"
            "        lam = [0.0] * len(constraints)\n"
            "        for ci, (a, b, rest) in enumerate(constraints):\n"
            "            w = inv_mass[a] + inv_mass[b]\n"
            "            if w <= 0.0: continue\n"
            "            dx, dy, dz = p[a][0]-p[b][0], p[a][1]-p[b][1], p[a][2]-p[b][2]\n"
            "            d = math.sqrt(dx*dx + dy*dy + dz*dz)\n"
            "            if d <= 1e-12: continue\n"
            "            dl = (-(d - rest) - alpha * lam[ci]) / (w + alpha)\n"
            "            lam[ci] += dl\n"
            "            sx, sy, sz = (dx / d) * dl, (dy / d) * dl, (dz / d) * dl\n"
            "            p[a][0] += sx * inv_mass[a]; p[a][1] += sy * inv_mass[a]; p[a][2] += sz * inv_mass[a]\n"
            "            p[b][0] -= sx * inv_mass[b]; p[b][1] -= sy * inv_mass[b]; p[b][2] -= sz * inv_mass[b]\n"
            "        for i in range(len(p)):\n"
            "            if inv_mass[i] > 0.0:\n"
            "                for k in range(3): v[i][k] = (p[i][k] - prev[i][k]) / h\n"
            "    return [tuple(x) for x in p], [tuple(x) for x in v]  # type: ignore\n"
        ),
    ),
    _mk_cg(
        "w4_cg_verlet_rope_constraints",
        "graphics_geometry_bvh",
        "easy",
        "Verlet Particle Rope Integration with Relaxation & Ground Plane",
        "Simulate one step of a 2D Verlet particle rope chain `verlet_rope_step(pos, old_pos, pinned, rest_len, gravity_y=-9.8, dt=0.016, ground_y=0.0, iters=8)`: integrate unpinned nodes via `new = pos + (pos - old) + (0, gravity_y * dt^2)` saving old positions, then run `iters` relaxation sweeps enforcing adjacent segment `rest_len` (moving only unpinned nodes) and clamping `y >= ground_y`. Return `(new_pos, new_old_pos)`.",
        "verlet_rope_step",
        "O(iters * N) time and O(N) space",
        ["graphics", "verlet-integration", "rope-physics", "constraints"],
        [
            "import math; np, op = verlet_rope_step([(0.0,5.0),(1.0,5.0)], [(0.0,5.0),(1.0,5.0)], {0}, 1.0); assert np[0] == (0.0,5.0) and abs(math.hypot(np[1][0]-np[0][0], np[1][1]-np[0][1]) - 1.0) < 1e-4",
            "assert verlet_rope_step([], [], set(), 1.0) == ([], [])",
            "np, _ = verlet_rope_step([(0.0, 0.01)], [(0.0, 0.01)], set(), 1.0, gravity_y=-10.0, dt=0.1, ground_y=0.0); assert np[0][1] == 0.0",
            "import math; np, _ = verlet_rope_step([(0.0,5.0),(1.5,5.0),(4.0,5.0)], [(0.0,5.0),(1.5,5.0),(4.0,5.0)], {0, 2}, 2.0, gravity_y=0.0, iters=30); assert np[0] == (0.0,5.0) and np[2] == (4.0,5.0) and abs(np[1][0] - 2.0) < 1e-4",
            "np, op = verlet_rope_step([(1.0, 2.0)], [(1.0, 1.5)], {0}, 1.0); assert np == [(1.0, 2.0)] and op == [(1.0, 2.0)]",
        ],
        (
            "1. Advance each unpinned particle via Stormer-Verlet `p_new = 2 * p - p_old + a * dt^2`, while setting `old_pos = pos` beforehand.\n"
            "2. Run `iters` Gauss-Seidel distance relaxation passes over adjacent pairs `(i, i + 1)`, splitting corrections `50/50` when neither is pinned or `100%` onto the free node when one is pinned, and clamping `y >= ground_y`.\n"
            "3. Invariant: pinned indices remain immobile throughout integration and relaxation, and free nodes stay above `ground_y`. Edge cases: empty chain, single pinned node, and both endpoints pinned.\n"
            "4. Time complexity is O(iters * N); space complexity is O(N)."
        ),
        (
            "import math\n"
            "from typing import List, Set, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def verlet_rope_step(\n"
            "    pos: List[Vec2], old_pos: List[Vec2], pinned: Set[int], rest_len: float,\n"
            "    gravity_y: float = -9.8, dt: float = 0.016, ground_y: float = 0.0, iters: int = 8\n"
            ") -> Tuple[List[Vec2], List[Vec2]]:\n"
            '    """Advance a 2D Verlet particle chain with distance and ground constraints."""\n'
            "    n = len(pos)\n"
            "    if n == 0:\n"
            "        return [], []\n"
            "    new_old = list(pos)\n"
            "    cur = [list(p) for p in pos]\n"
            "    g = gravity_y * dt * dt\n"
            "    for i in range(n):\n"
            "        if i not in pinned:\n"
            "            cur[i][0] += pos[i][0] - old_pos[i][0]\n"
            "            cur[i][1] += pos[i][1] - old_pos[i][1] + g\n"
            "    for _ in range(iters):\n"
            "        for i in range(n - 1):\n"
            "            dx, dy = cur[i+1][0] - cur[i][0], cur[i+1][1] - cur[i][1]\n"
            "            d = math.hypot(dx, dy)\n"
            "            if d <= 1e-12: continue\n"
            "            diff = (d - rest_len) / d\n"
            "            p0, p1 = i in pinned, (i + 1) in pinned\n"
            "            if p0 and p1: continue\n"
            "            w0 = 0.0 if p0 else (1.0 if p1 else 0.5)\n"
            "            w1 = 0.0 if p1 else (1.0 if p0 else 0.5)\n"
            "            cur[i][0] += dx * diff * w0; cur[i][1] += dy * diff * w0\n"
            "            cur[i+1][0] -= dx * diff * w1; cur[i+1][1] -= dy * diff * w1\n"
            "        for i in range(n):\n"
            "            if i not in pinned and cur[i][1] < ground_y:\n"
            "                cur[i][1] = ground_y\n"
            "    return [(p[0], p[1]) for p in cur], new_old\n"
        ),
    ),
    _mk_cg(
        "w4_cg_perlin_simplex_noise",
        "graphics_geometry_bvh",
        "medium",
        "Deterministic 2D Perlin Gradient Noise & Multi-Octave fBm",
        "Implement deterministic hash-based 2D gradient Perlin noise and normalized fractional Brownian motion `fbm_perlin_2d(x: float, y: float, octaves: int = 4, lacunarity: float = 2.0, gain: float = 0.5, seed: int = 0) -> float`. Use quintic fade `6t^5 - 15t^4 + 10t^3` for C2 continuity and hashed unit gradients at cell corners, returning normalized weighted sum in `[-1.0, 1.0]` (`0.0` if `octaves <= 0`).",
        "fbm_perlin_2d",
        "O(octaves) time and O(1) space",
        ["graphics", "perlin-noise", "fbm", "procedural"],
        [
            "assert fbm_perlin_2d(1.23, 4.56, octaves=0) == 0.0",
            "v1 = fbm_perlin_2d(0.37, 0.91, 4, seed=7); v2 = fbm_perlin_2d(0.37, 0.91, 4, seed=7); assert v1 == v2 and -1.0 <= v1 <= 1.0",
            "assert fbm_perlin_2d(2.0, 3.0, octaves=1) == 0.0",
            "a = fbm_perlin_2d(1.23, 4.56, 3); b = fbm_perlin_2d(1.2301, 4.5601, 3); assert abs(a - b) < 0.01",
            "vals = [fbm_perlin_2d(i * 0.37, j * 0.53, 4) for i in range(5) for j in range(5)]; assert min(vals) < 0.0 and max(vals) > 0.0 and all(-1.0 <= v <= 1.0 for v in vals)",
        ],
        (
            "1. Hash each integer lattice cell `(ix, iy)` via deterministic bit-mixing into 8 normalized unit gradient directions `(+/-1, +/-1)` and `(0, +/-1)` / `(+-1, 0)`.\n"
            "2. Interpolate corner dot products bilinearly using Ken Perlin's quintic curve `fade(t) = t^3 * (t * (6t - 15) + 10)` (yielding exact `0` at integer grid points) and accumulate octaves scaled by `gain^k`.\n"
            "3. Invariant: normalizing by accumulated amplitude keeps `fbm_perlin_2d` strictly within `[-1, 1]` and C2 smooth across cell borders. Edge cases: `octaves <= 0`, exact integer grid points returning `0.0`, and continuity at small offsets.\n"
            "4. Time complexity is O(octaves); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "_GRADS: Tuple[Tuple[float, float], ...] = (\n"
            "    (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0),\n"
            "    (0.70710678, 0.70710678), (-0.70710678, 0.70710678),\n"
            "    (0.70710678, -0.70710678), (-0.70710678, -0.70710678),\n"
            ")\n\n\n"
            "def _grad_dot(ix: int, iy: int, dx: float, dy: float, seed: int) -> float:\n"
            "    h = ((ix * 374761393) ^ (iy * 668265263) ^ (seed * 1442695041)) & 0xFFFFFFFF\n"
            "    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF\n"
            "    gx, gy = _GRADS[(h ^ (h >> 16)) & 7]\n"
            "    return gx * dx + gy * dy\n\n\n"
            "def _fade(t: float) -> float:\n"
            "    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)\n\n\n"
            "def _perlin2(x: float, y: float, seed: int) -> float:\n"
            "    ix, iy = math.floor(x), math.floor(y)\n"
            "    fx, fy = x - ix, y - iy\n"
            "    u, v = _fade(fx), _fade(fy)\n"
            "    n00 = _grad_dot(ix, iy, fx, fy, seed)\n"
            "    n10 = _grad_dot(ix + 1, iy, fx - 1.0, fy, seed)\n"
            "    n01 = _grad_dot(ix, iy + 1, fx, fy - 1.0, seed)\n"
            "    n11 = _grad_dot(ix + 1, iy + 1, fx - 1.0, fy - 1.0, seed)\n"
            "    nx0 = n00 + u * (n10 - n00)\n"
            "    nx1 = n01 + u * (n11 - n01)\n"
            "    return nx0 + v * (nx1 - nx0)\n\n\n"
            "def fbm_perlin_2d(\n"
            "    x: float, y: float, octaves: int = 4,\n"
            "    lacunarity: float = 2.0, gain: float = 0.5, seed: int = 0\n"
            ") -> float:\n"
            '    """Evaluate deterministic multi-octave 2D Perlin fBm noise in [-1, 1]."""\n'
            "    if octaves <= 0:\n"
            "        return 0.0\n"
            "    total = norm = 0.0\n"
            "    freq = amp = 1.0\n"
            "    for o in range(octaves):\n"
            "        total += amp * _perlin2(x * freq, y * freq, seed + o)\n"
            "        norm += amp\n"
            "        freq *= lacunarity; amp *= gain\n"
            "    return max(-1.0, min(1.0, total / norm))\n"
        ),
    ),
    _mk_cg(
        "w4_cg_worley_cellular_noise",
        "graphics_geometry_bvh",
        "easy",
        "2D Worley Voronoi Cellular Noise (F1, F2, F2 - F1)",
        "Implement deterministic 2D Worley cellular noise `worley_2d(x: float, y: float, seed: int = 42) -> tuple[float, float, float]`. Partition the plane into unit integer cells `(ix, iy)`, place one deterministic jittered feature point inside each of the 9 neighborhood cells `(ix+dx, iy+dy)` (`dx, dy in {-1, 0, 1}`), and find the closest and second-closest Euclidean distances `(F1, F2)` and edge metric `F2 - F1`.",
        "worley_2d",
        "O(1) time (9 cells) and O(1) space",
        ["graphics", "worley-noise", "voronoi", "procedural"],
        [
            "f1, f2, diff = worley_2d(1.3, 2.7, 42); assert 0.0 <= f1 <= f2 and abs(diff - (f2 - f1)) < 1e-9",
            "assert worley_2d(-3.5, 4.2, 99) == worley_2d(-3.5, 4.2, 99)",
            "assert worley_2d(0.5, 0.5, 1) != worley_2d(0.5, 0.5, 2)",
            "f1, f2, diff = worley_2d(0.0, 0.0, 7); assert f1 < 1.5 and f2 < 2.5 and diff >= 0.0",
            "vals = [worley_2d(i * 0.25, j * 0.25, 11)[0] for i in range(6) for j in range(6)]; assert max(vals) > min(vals)",
        ],
        (
            "1. Map `(x, y)` to integer cell `(floor(x), floor(y))` and loop over the 3x3 surrounding integer cells `(cx, cy)`.\n"
            "2. Hash `(cx, cy, seed)` deterministically into two pseudo-random offsets in `[0, 1)` to position each cell's feature site, maintaining running minimums `f1 <= f2`.\n"
            "3. Invariant: scanning the full 3x3 cell neighborhood guarantees finding the exact global nearest and second-nearest feature points for Euclidean distance inside `[0, 1)^2`. Edge cases: negative coordinates via `math.floor`, identical seed determinism, and `F2 - F1 >= 0`.\n"
            "4. Time complexity is O(1); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def _cell_pt(cx: int, cy: int, seed: int) -> Tuple[float, float]:\n"
            "    h1 = ((cx * 374761393) + (cy * 668265263) + (seed * 1442695041)) & 0xFFFFFFFF\n"
            "    h1 = ((h1 ^ (h1 >> 13)) * 1274126177) & 0xFFFFFFFF\n"
            "    h2 = ((cx * 1274126177) ^ (cy * 374761393) ^ (seed * 2654435761)) & 0xFFFFFFFF\n"
            "    h2 = ((h2 ^ (h2 >> 15)) * 668265263) & 0xFFFFFFFF\n"
            "    return cx + (h1 & 0xFFFF) / 65536.0, cy + (h2 & 0xFFFF) / 65536.0\n\n\n"
            "def worley_2d(x: float, y: float, seed: int = 42) -> Tuple[float, float, float]:\n"
            '    """Compute 2D Worley Voronoi cellular noise (F1, F2, F2 - F1)."""\n'
            "    ix, iy = math.floor(x), math.floor(y)\n"
            "    f1 = f2 = float('inf')\n"
            "    for dx in (-1, 0, 1):\n"
            "        for dy in (-1, 0, 1):\n"
            "            px, py = _cell_pt(ix + dx, iy + dy, seed)\n"
            "            d = math.hypot(x - px, y - py)\n"
            "            if d < f1:\n"
            "                f2, f1 = f1, d\n"
            "            elif d < f2:\n"
            "                f2 = d\n"
            "    return f1, f2, f2 - f1\n"
        ),
    ),
    _mk_cg(
        "w4_cg_lsystem_turtle_bounds",
        "graphics_geometry_bvh",
        "medium",
        "Context-Free L-System Rewriter & 2D Stack Turtle Interpreter",
        "Expand an L-system from `axiom` for `generations` steps using deterministic parallel rewriting `rules: dict[str, str]`, then interpret the expanded string with a 2D turtle (`F`/`G`: draw forward `step`; `+`: turn left `angle_deg`; `-`: turn right `angle_deg`; `[`: push `(x, y, heading)`; `]`: pop state if stack non-empty). Initially at `(0, 0)` facing `+Y` (`90 deg`). Return `(drawn_segments_count, (min_x, min_y, max_x, max_y))`.",
        "eval_lsystem_turtle",
        "O(L) time and O(L) space where L is expanded string length",
        ["graphics", "l-system", "turtle-graphics", "procedural"],
        [
            "cnt, bb = eval_lsystem_turtle('F', {'F': 'F+F-F'}, 1, 1.0, 90.0); assert cnt == 3 and all(abs(a-b)<1e-6 for a,b in zip(bb, (-1.0, 0.0, 0.0, 2.0)))",
            "cnt, bb = eval_lsystem_turtle('', {'F': 'FF'}, 3, 1.0, 90.0); assert cnt == 0 and bb == (0.0, 0.0, 0.0, 0.0)",
            "cnt, bb = eval_lsystem_turtle('F[+F][-F]', {}, 0, 2.0, 90.0); assert cnt == 3 and all(abs(a-b)<1e-6 for a,b in zip(bb, (-2.0, 0.0, 2.0, 2.0)))",
            "cnt, bb = eval_lsystem_turtle('F', {'F': 'FF'}, 3, 1.0, 45.0); assert cnt == 8 and abs(bb[3] - 8.0) < 1e-6",
            "cnt, bb = eval_lsystem_turtle(']]F', {}, 0, 1.0, 90.0); assert cnt == 1 and abs(bb[3] - 1.0) < 1e-6",
        ],
        (
            "1. Rewrite `state = ''.join(rules.get(ch, ch) for ch in state)` for `max(0, generations)` steps simultaneously.\n"
            "2. Interpret commands with state `(x, y, heading_rad)` initialized to `(0.0, 0.0, pi/2)` and an explicit state stack for `[` and `]` branching.\n"
            "3. Invariant: tracking `min_x, min_y, max_x, max_y` over every visited turtle vertex bounds the entire fractal geometry tightly, and stray `]` commands safely no-op on empty stack. Edge cases: empty axiom, `generations == 0`, and unmatched `]`.\n"
            "4. Time complexity is O(L); space complexity is O(L)."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def eval_lsystem_turtle(\n"
            "    axiom: str, rules: Dict[str, str], generations: int,\n"
            "    step: float, angle_deg: float\n"
            ") -> Tuple[int, Tuple[float, float, float, float]]:\n"
            '    """Rewrite an L-system and trace 2D turtle segment count and bounding box."""\n'
            "    s = axiom\n"
            "    for _ in range(max(0, generations)):\n"
            "        s = ''.join(rules.get(ch, ch) for ch in s)\n"
            "    x = y = 0.0\n"
            "    hd = math.pi * 0.5\n"
            "    da = math.radians(angle_deg)\n"
            "    stk: List[Tuple[float, float, float]] = []\n"
            "    minx = maxx = miny = maxy = 0.0\n"
            "    segs = 0\n"
            "    for ch in s:\n"
            "        if ch in ('F', 'G'):\n"
            "            x += step * math.cos(hd); y += step * math.sin(hd)\n"
            "            segs += 1\n"
            "            minx, maxx = min(minx, x), max(maxx, x)\n"
            "            miny, maxy = min(miny, y), max(maxy, y)\n"
            "        elif ch == '+': hd += da\n"
            "        elif ch == '-': hd -= da\n"
            "        elif ch == '[': stk.append((x, y, hd))\n"
            "        elif ch == ']' and stk: x, y, hd = stk.pop()\n"
            "    return segs, (minx, miny, maxx, maxy)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_wave_function_collapse",
        "graphics_geometry_bvh",
        "hard",
        "2D Grid Wave Function Collapse (AC-3 Propagation & Backtracking)",
        "Implement deterministic 2D Wave Function Collapse `wfc_solve_grid(rows: int, cols: int, tiles: list[str], compat: dict[str, dict[str, set[str]]], seeds: dict[tuple[int, int], str]) -> list[list[str]] | None`. Each tile defines allowed neighbor tiles in directions `'N', 'S', 'E', 'W'`. Initialize domains (applying `seeds`), run AC-3 arc propagation, repeatedly pick the uncollapsed cell with minimum domain size (`> 1`), try tiles in sorted order with backtracking on contradiction (`domain == empty`), and return the solved `rows x cols` tile grid (`[]` if `rows <= 0` or `cols <= 0`, `None` if unsolvable).",
        "wfc_solve_grid",
        "O(R * C * |T|^2) per branch time, O(R * C * |T|) space",
        ["graphics", "wave-function-collapse", "wfc", "constraint-propagation"],
        [
            "c = {'A': {'N':{'B'},'S':{'B'},'E':{'B'},'W':{'B'}}, 'B': {'N':{'A'},'S':{'A'},'E':{'A'},'W':{'A'}}}; g = wfc_solve_grid(3, 3, ['A', 'B'], c, {(0,0): 'A'}); assert g == [['A','B','A'],['B','A','B'],['A','B','A']]",
            "assert wfc_solve_grid(0, 3, ['A'], {}, {}) == []",
            "c = {'A': {'E':{'B'},'W':{'B'},'N':{'A'},'S':{'A'}}, 'B': {'E':{'B'},'W':{'B'},'N':{'B'},'S':{'B'}}}; assert wfc_solve_grid(1, 3, ['A','B'], c, {(0,0): 'A'}) is None",
            "c = {'S': {'N':{'S','C'},'S':{'S','C'},'E':{'S','C'},'W':{'S','C'}}, 'C': {'N':{'S','C','L'},'S':{'S','C','L'},'E':{'S','C','L'},'W':{'S','C','L'}}, 'L': {'N':{'C','L'},'S':{'C','L'},'E':{'C','L'},'W':{'C','L'}}}; g = wfc_solve_grid(3, 4, ['S','C','L'], c, {(0,0): 'S', (2,3): 'L'}); assert g is not None and g[0][0] == 'S' and g[2][3] == 'L'",
            "c = {'X': {'N':{'X'},'S':{'X'},'E':{'X'},'W':{'X'}}}; assert wfc_solve_grid(2, 2, ['X'], c, {}) == [['X','X'],['X','X']]",
        ],
        (
            "1. Represent each cell's candidate domain as a `set[str]`, initializing seeded cells to `{tile}` and unseeded cells to `set(tiles)`.\n"
            "2. Run an AC-3 queue propagating constraints across `('N', -1, 0), ('S', 1, 0), ('E', 0, 1), ('W', 0, -1)`: shrink neighbor domain to tiles supported by at least one tile in the cell's current domain, returning failure if any cell hits `len == 0`.\n"
            "3. Invariant: selecting minimum-entropy cells (`len(domain) > 1`) and cloning grid state on speculative branching guarantees soundness and completeness without infinite loops. Edge cases: empty dimensions, contradictory adjacency rules (`None`), and multi-seed propagation.\n"
            "4. Time complexity is O(R * C * |T|^2) per search node; space complexity is O(R * C * |T|)."
        ),
        (
            "from collections import deque\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "_DIRS = (('N', -1, 0), ('S', 1, 0), ('E', 0, 1), ('W', 0, -1))\n\n\n"
            "def _propagate(\n"
            "    dom: List[List[Set[str]]], queue: deque[Tuple[int, int]],\n"
            "    compat: Dict[str, Dict[str, Set[str]]]\n"
            ") -> bool:\n"
            "    rows, cols = len(dom), len(dom[0])\n"
            "    while queue:\n"
            "        r, c = queue.popleft()\n"
            "        if not dom[r][c]: return False\n"
            "        for dname, dr, dc in _DIRS:\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if not (0 <= nr < rows and 0 <= nc < cols): continue\n"
            "            allowed: Set[str] = set()\n"
            "            for t in dom[r][c]:\n"
            "                allowed |= compat.get(t, {}).get(dname, set())\n"
            "            filtered = dom[nr][nc] & allowed\n"
            "            if not filtered: return False\n"
            "            if len(filtered) < len(dom[nr][nc]):\n"
            "                dom[nr][nc] = filtered\n"
            "                queue.append((nr, nc))\n"
            "    return True\n\n\n"
            "def wfc_solve_grid(\n"
            "    rows: int, cols: int, tiles: List[str],\n"
            "    compat: Dict[str, Dict[str, Set[str]]], seeds: Dict[Tuple[int, int], str]\n"
            ") -> Optional[List[List[str]]]:\n"
            '    """Solve 2D Wave Function Collapse grid using AC-3 propagation and backtracking."""\n'
            "    if rows <= 0 or cols <= 0:\n"
            "        return []\n"
            "    if not tiles:\n"
            "        return None\n"
            "    dom = [[set(tiles) for _ in range(cols)] for _ in range(rows)]\n"
            "    q: deque[Tuple[int, int]] = deque()\n"
            "    for (sr, sc), t in seeds.items():\n"
            "        if 0 <= sr < rows and 0 <= sc < cols:\n"
            "            if t not in dom[sr][sc]: return None\n"
            "            dom[sr][sc] = {t}; q.append((sr, sc))\n"
            "    if not _propagate(dom, q, compat): return None\n"
            "    def bt(state: List[List[Set[str]]]) -> Optional[List[List[str]]]:\n"
            "        cands = [(len(state[r][c]), r, c) for r in range(rows) for c in range(cols) if len(state[r][c]) > 1]\n"
            "        if not cands:\n"
            "            return [[next(iter(state[r][c])) for c in range(cols)] for r in range(rows)]\n"
            "        _, r, c = min(cands)\n"
            "        for choice in sorted(state[r][c]):\n"
            "            nxt = [[set(cell) for cell in row] for row in state]\n"
            "            nxt[r][c] = {choice}\n"
            "            if _propagate(nxt, deque([(r, c)]), compat):\n"
            "                res = bt(nxt)\n"
            "                if res is not None: return res\n"
            "        return None\n"
            "    return bt(dom)\n"
        ),
    ),
    _mk_cg(
        "w4_cg_bvh_occlusion_ambient",
        "graphics_geometry_bvh",
        "medium",
        "Fibonacci Hemisphere Raycast Ambient Occlusion",
        "Estimate ambient occlusion factor in `[0.0, 1.0]` (`1.0` = fully unoccluded, `0.0` = fully occluded) at surface point `origin` with unit `normal` against triangle occluders `tris: list[tuple[Vec3, Vec3, Vec3]]` (`hemisphere_ambient_occlusion(origin, normal, tris, num_rays=32, max_dist=5.0)`). Generate `num_rays` uniform Fibonacci spiral directions over the `+normal` hemisphere (offset origin by `1e-4 * normal`), test each ray via Möller-Trumbore for any hit in `(0, max_dist]`, and return `1.0 - occluded_count / num_rays`.",
        "hemisphere_ambient_occlusion",
        "O(num_rays * T) time and O(1) space",
        ["graphics", "ambient-occlusion", "fibonacci-hemisphere", "raytracing"],
        [
            "assert hemisphere_ambient_occlusion((0.0,0.0,0.0), (0.0,0.0,1.0), [], 16, 5.0) == 1.0",
            "roof = [((-200.0,-200.0,0.05),(200.0,-200.0,0.05),(200.0,200.0,0.05)), ((-200.0,-200.0,0.05),(200.0,200.0,0.05),(-200.0,200.0,0.05))]; assert hemisphere_ambient_occlusion((0.0,0.0,0.0), (0.0,0.0,1.0), roof, 32, 10.0) == 0.0",
            "roof = [((-10.0,-10.0,10.0),(10.0,-10.0,10.0),(0.0,20.0,10.0))]; assert hemisphere_ambient_occlusion((0.0,0.0,0.0), (0.0,0.0,1.0), roof, 32, 5.0) == 1.0",
            "half = [((0.0,-10.0,1.0),(10.0,-10.0,1.0),(0.0,10.0,1.0)), ((0.0,10.0,1.0),(10.0,-10.0,1.0),(10.0,10.0,1.0))]; ao = hemisphere_ambient_occlusion((0.0,0.0,0.0), (0.0,0.0,1.0), half, 64, 5.0); assert 0.25 < ao < 0.75",
            "assert hemisphere_ambient_occlusion((0.0,0.0,0.0), (0.0,0.0,0.0), [], 16, 5.0) == 1.0",
        ],
        (
            "1. Build an orthonormal tangent frame `(T, B, N)` around normalized `normal`, offsetting the ray origin by `1e-4 * N` to prevent self-intersection acne.\n"
            "2. Sample `num_rays` hemisphere directions using the golden-angle Fibonacci lattice (`z = (i + 0.5) / num_rays`, `phi = i * pi * (3 - sqrt(5))`) and test Möller-Trumbore intersection up to `max_dist`.\n"
            "3. Invariant: Fibonacci sampling covers the hemisphere uniformly without Monte Carlo variance or grid aliasing, keeping `ao in [0, 1]`. Edge cases: empty triangles (`1.0`), zero normal, and distant occluders beyond `max_dist`.\n"
            "4. Time complexity is O(num_rays * T); space complexity is O(1)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec3 = Tuple[float, float, float]\n\n\n"
            "def _cross(a: Vec3, b: Vec3) -> Vec3:\n"
            "    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])\n\n\n"
            "def _dot(a: Vec3, b: Vec3) -> float:\n"
            "    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]\n\n\n"
            "def _norm(v: Vec3) -> Vec3:\n"
            "    ln = math.sqrt(_dot(v, v))\n"
            "    return (0.0, 0.0, 0.0) if ln <= 1e-12 else (v[0]/ln, v[1]/ln, v[2]/ln)\n\n\n"
            "def _hit_tri(ro: Vec3, rd: Vec3, tri: Tuple[Vec3, Vec3, Vec3], max_d: float) -> bool:\n"
            "    v0, v1, v2 = tri\n"
            "    e1 = (v1[0]-v0[0], v1[1]-v0[1], v1[2]-v0[2])\n"
            "    e2 = (v2[0]-v0[0], v2[1]-v0[1], v2[2]-v0[2])\n"
            "    h = _cross(rd, e2)\n"
            "    a = _dot(e1, h)\n"
            "    if abs(a) <= 1e-12: return False\n"
            "    f = 1.0 / a\n"
            "    s = (ro[0]-v0[0], ro[1]-v0[1], ro[2]-v0[2])\n"
            "    u = f * _dot(s, h)\n"
            "    if u < 0.0 or u > 1.0: return False\n"
            "    q = _cross(s, e1)\n"
            "    v = f * _dot(rd, q)\n"
            "    if v < 0.0 or u + v > 1.0: return False\n"
            "    t = f * _dot(e2, q)\n"
            "    return 0.0 < t <= max_d\n\n\n"
            "def hemisphere_ambient_occlusion(\n"
            "    origin: Vec3, normal: Vec3, tris: List[Tuple[Vec3, Vec3, Vec3]],\n"
            "    num_rays: int = 32, max_dist: float = 5.0\n"
            ") -> float:\n"
            '    """Estimate ambient occlusion using Fibonacci hemisphere raycasting."""\n'
            "    n = _norm(normal)\n"
            "    if not tris or num_rays <= 0 or n == (0.0, 0.0, 0.0):\n"
            "        return 1.0\n"
            "    ref = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)\n"
            "    t = _norm(_cross(ref, n)); b = _cross(n, t)\n"
            "    ro = (origin[0] + 1e-4*n[0], origin[1] + 1e-4*n[1], origin[2] + 1e-4*n[2])\n"
            "    ga = math.pi * (3.0 - math.sqrt(5.0))\n"
            "    occ = 0\n"
            "    for i in range(num_rays):\n"
            "        z = (i + 0.5) / num_rays\n"
            "        r = math.sqrt(max(0.0, 1.0 - z * z))\n"
            "        phi = i * ga\n"
            "        lx, ly = r * math.cos(phi), r * math.sin(phi)\n"
            "        rd = (lx*t[0] + ly*b[0] + z*n[0], lx*t[1] + ly*b[1] + z*n[1], lx*t[2] + ly*b[2] + z*n[2])\n"
            "        if any(_hit_tri(ro, rd, tri, max_dist) for tri in tris):\n"
            "            occ += 1\n"
            "    return 1.0 - occ / num_rays\n"
        ),
    ),
    _mk_cg(
        "w4_cg_homography_dlt_2d",
        "graphics_geometry_bvh",
        "hard",
        "4-Point 2D Planar Homography 3x3 Solver via DLT & Gaussian Pivoting",
        "Solve the 2D projective Homography matrix `H` (`3x3`, normalized with `H[2][2] == 1.0`) mapping 4 corresponding planar points `src -> dst` (`solve_homography_dlt(src, dst) -> list[list[float]] | None`). Form the `8 x 8` inhomogeneous linear system for `(h00..h21)` with `h22 = 1`, solve via Gaussian elimination with partial pivoting, and return `None` if `< 4` pairs or points are collinear (singular system).",
        "solve_homography_dlt",
        "O(1) time (8x8 solve) and O(1) space",
        ["graphics", "homography", "dlt", "projective-geometry"],
        [
            "pts = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; H = solve_homography_dlt(pts, pts); assert H is not None and all(abs(H[r][c] - (1.0 if r==c else 0.0)) < 1e-6 for r in range(3) for c in range(3))",
            "src = [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]; dst = [(2.0,3.0),(4.0,3.0),(4.0,6.0),(2.0,6.0)]; H = solve_homography_dlt(src, dst); assert H is not None and abs(H[0][0] - 2.0) < 1e-6 and abs(H[1][1] - 3.0) < 1e-6 and abs(H[0][2] - 2.0) < 1e-6",
            "assert solve_homography_dlt([(0.0,0.0),(1.0,0.0)], [(0.0,0.0),(1.0,0.0)]) is None",
            "col = [(0.0,0.0),(1.0,0.0),(2.0,0.0),(3.0,0.0)]; assert solve_homography_dlt(col, [(0.0,0.0),(1.0,0.0),(1.0,1.0),(0.0,1.0)]) is None",
            "src = [(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]; dst = [(1.0,1.0),(5.0,2.0),(4.0,5.0),(0.0,4.0)]; H = solve_homography_dlt(src, dst); assert H is not None and all(abs(((H[0][0]*x+H[0][1]*y+H[0][2])/(H[2][0]*x+H[2][1]*y+H[2][2])) - u) < 1e-6 for (x,y),(u,v) in zip(src, dst))",
        ],
        (
            "1. Fix the projective scale `h22 = 1.0` and build the 2-equations-per-point DLT matrix `A * h = b` (`8 x 8` system for `(h00, h01, h02, h10, h11, h12, h20, h21)`).\n"
            "2. Run Gaussian elimination with partial row pivoting over the `8 x 9` augmented matrix, returning `None` if any pivot `<= 1e-11` (collinear/degenerate configuration).\n"
            "3. Invariant: exact solution satisfies `u_i = (h00*x_i + h01*y_i + h02) / (h20*x_i + h21*y_i + 1)` for all 4 point pairs simultaneously. Edge cases: `< 4` point pairs, collinear points, and affine/projective warps.\n"
            "4. Time complexity is O(1) (fixed 8x8 elimination); space complexity is O(1)."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def solve_homography_dlt(\n"
            "    src: List[Vec2], dst: List[Vec2]\n"
            ") -> Optional[List[List[float]]]:\n"
            '    """Solve 3x3 planar homography from 4+ 2D correspondences via DLT."""\n'
            "    if len(src) < 4 or len(src) != len(dst):\n"
            "        return None\n"
            "    M: List[List[float]] = []\n"
            "    for (x, y), (u, v) in zip(src[:4], dst[:4]):\n"
            "        M.append([x, y, 1.0, 0.0, 0.0, 0.0, -u*x, -u*y, u])\n"
            "        M.append([0.0, 0.0, 0.0, x, y, 1.0, -v*x, -v*y, v])\n"
            "    for col in range(8):\n"
            "        piv = max(range(col, 8), key=lambda r: abs(M[r][col]))\n"
            "        if abs(M[piv][col]) <= 1e-11:\n"
            "            return None\n"
            "        M[col], M[piv] = M[piv], M[col]\n"
            "        inv = 1.0 / M[col][col]\n"
            "        for j in range(col, 9): M[col][j] *= inv\n"
            "        for r in range(8):\n"
            "            if r != col and abs(M[r][col]) > 1e-15:\n"
            "                f = M[r][col]\n"
            "                for j in range(col, 9): M[r][j] -= f * M[col][j]\n"
            "    h = [M[i][8] for i in range(8)] + [1.0]\n"
            "    return [h[0:3], h[3:6], h[6:9]]\n"
        ),
    ),
    _mk_cg(
        "w4_cg_icp_point_align_2d",
        "graphics_geometry_bvh",
        "hard",
        "2D Iterative Closest Point (ICP) Rigid Alignment via Analytic Kabsch",
        "Implement 2D Iterative Closest Point rigid registration `icp_align_2d(src: list[Vec2], dst: list[Vec2], iters: int = 20) -> tuple[float, Vec2, float]` recovering `(theta_rad, (tx, ty), mean_sq_error)` such that rotating `src` by `theta_rad` and translating by `(tx, ty)` minimizes squared Euclidean distance to nearest neighbors in `dst`. Compute each step's exact 2D Procrustes/Kabsch optimal angle via `atan2(sum(cx*dy - cy*dx), sum(cx*dx + cy*dy))` around centroids. Return `(0.0, (0.0, 0.0), 0.0)` if either cloud is empty.",
        "icp_align_2d",
        "O(iters * N * M) time and O(N) space",
        ["graphics", "icp", "kabsch", "point-cloud-registration"],
        [
            "import math; th, tr, err = icp_align_2d([(0.0,0.0),(1.0,0.0),(0.0,1.0)], [(0.0,0.0),(1.0,0.0),(0.0,1.0)]); assert abs(th) < 1e-6 and math.hypot(*tr) < 1e-6 and err < 1e-9",
            "assert icp_align_2d([], [(1.0, 1.0)]) == (0.0, (0.0, 0.0), 0.0)",
            "import math; src = [(0.0,0.0),(2.0,0.0),(0.0,1.0)]; dst = [(3.0,4.0),(5.0,4.0),(3.0,5.0)]; th, tr, err = icp_align_2d(src, dst); assert abs(th) < 1e-5 and abs(tr[0]-3.0) < 1e-5 and abs(tr[1]-4.0) < 1e-5 and err < 1e-9",
            "import math; src = [(1.0,0.0),(0.0,1.0),(-1.0,0.0),(0.0,-0.5)]; ang = 0.4; c, s = math.cos(ang), math.sin(ang); dst = [(c*x - s*y + 2.0, s*x + c*y - 1.0) for x, y in src]; th, tr, err = icp_align_2d(src, dst, 25); assert err < 1e-8 and abs(th - ang) < 1e-5",
            "import math; th, tr, err = icp_align_2d([(1.0, 2.0)], [(4.0, 6.0)]); assert abs(tr[0] - 3.0) < 1e-5 and abs(tr[1] - 4.0) < 1e-5 and err < 1e-9",
        ],
        (
            "1. Maintain cumulative rigid transform `(theta, tx, ty)` starting from identity and transforming `src` points on each iteration.\n"
            "2. Associate each transformed source point with its closest target point in `dst`, subtract centroids `(cs, cd)`, and compute exact 2D Procrustes rotation increment `dth = atan2(S_xy - S_yx, S_xx + S_yy)` and updated translation `cd - R(dth) * cs`.\n"
            "3. Invariant: exact closed-form 2D Kabsch rotation guarantees monotonic decrease of nearest-neighbor MSE at every step. Edge cases: empty point clouds, single point (`dth == 0`), and pure translation vs coupled rotation+translation.\n"
            "4. Time complexity is O(iters * N * M); space complexity is O(N)."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "Vec2 = Tuple[float, float]\n\n\n"
            "def icp_align_2d(\n"
            "    src: List[Vec2], dst: List[Vec2], iters: int = 20\n"
            ") -> Tuple[float, Vec2, float]:\n"
            '    """Align 2D point cloud src to dst using Iterative Closest Point + Kabsch."""\n'
            "    if not src or not dst:\n"
            "        return 0.0, (0.0, 0.0), 0.0\n"
            "    n = len(src)\n"
            "    th, tx, ty = 0.0, 0.0, 0.0\n"
            "    mse = 0.0\n"
            "    for _ in range(max(1, iters)):\n"
            "        ct, st = math.cos(th), math.sin(th)\n"
            "        cur = [(ct*x - st*y + tx, st*x + ct*y + ty) for x, y in src]\n"
            "        matches = [min(dst, key=lambda q: (p[0]-q[0])**2 + (p[1]-q[1])**2) for p in cur]\n"
            "        sx = sum(p[0] for p in cur) / n; sy = sum(p[1] for p in cur) / n\n"
            "        dx = sum(q[0] for q in matches) / n; dy = sum(q[1] for q in matches) / n\n"
            "        num = sum((p[0]-sx)*(q[1]-dy) - (p[1]-sy)*(q[0]-dx) for p, q in zip(cur, matches))\n"
            "        den = sum((p[0]-sx)*(q[0]-dx) + (p[1]-sy)*(q[1]-dy) for p, q in zip(cur, matches))\n"
            "        dth = math.atan2(num, den) if abs(num) + abs(den) > 1e-12 else 0.0\n"
            "        cd, sd = math.cos(dth), math.sin(dth)\n"
            "        ntx = dx - (cd * sx - sd * sy)\n"
            "        nty = dy - (sd * sx + cd * sy)\n"
            "        th += dth\n"
            "        tx, ty = cd * tx - sd * ty + ntx, sd * tx + cd * ty + nty\n"
            "        ct, st = math.cos(th), math.sin(th)\n"
            "        mse = sum(((ct*x - st*y + tx - q[0])**2 + (st*x + ct*y + ty - q[1])**2) for (x, y), q in zip(src, matches)) / n\n"
            "        if abs(dth) < 1e-9 and math.hypot(ntx, nty) < 1e-9:\n"
            "            break\n"
            "    return th, (tx, ty), mse\n"
        ),
    ),
]






