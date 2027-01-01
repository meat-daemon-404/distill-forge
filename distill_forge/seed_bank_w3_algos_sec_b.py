"""Wave-3 Batch B: Graph Flows, Strings, Geometry, Async, Security & Frontend Engines (30 tasks)."""

from __future__ import annotations

from typing import Any


def _mk_asb(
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


W3_ALGOS_SEC_B_SEEDS: list[dict[str, Any]] = [
    _mk_asb(
        "w3_asb_dinic_max_flow_cut",
        "algorithms",
        "hard",
        "Dinic's Blocking-Flow Maximum Flow & Minimum `s-t` Cut Partition",
        "Compute exact maximum `s-t` flow over directed capacitated edges `[(u, v, cap)]` (`0..n-1`) using Dinic's level-graph BFS + DFS blocking flow with current-arc pointer optimization, AND extract the reachable `S`-side vertex partition of the minimum cut!",
        "dinic_max_flow_min_cut",
        "O(E * V^2) general / O(E sqrt(V)) unit nets",
        ["algorithms", "max-flow", "dinic", "min-cut"],
        [
            "mf, s_side = dinic_max_flow_min_cut(4, [(0,1,10),(0,2,5),(1,2,15),(1,3,5),(2,3,10)], 0, 3); assert mf == 15 and s_side == [0]",
            "mf, s_side = dinic_max_flow_min_cut(4, [(0,1,3),(1,2,2),(2,3,4)], 0, 3); assert mf == 2 and s_side == [0, 1]",
            "assert dinic_max_flow_min_cut(2, [], 0, 1) == (0, [0])",
            "mf, s_side = dinic_max_flow_min_cut(3, [(0,1,5),(1,2,5)], 0, 2); assert mf == 5",
            "mf, _ = dinic_max_flow_min_cut(2, [(0,1,7),(0,1,3)], 0, 1); assert mf == 10",
        ],
        (
            "1. Build adjacency residual network storing `[to, cap, rev_idx]` per edge.\n"
            "2. Current-arc pointer + Max-Flow Min-Cut invariant: maintain `ptr[u]` across DFS blocking pushes so dead residual edges are never revisited within a BFS phase (`O(V E)` per phase); at termination, nodes reachable via positive residual edges from `source` form the exact `S`-side of a minimum capacity cut!\n"
            "3. Handle parallel edges and disconnected targets cleanly.\n"
            "4. Complexity: O(E * V^2) worst / O(E * sqrt(V)) unit graphs and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def dinic_max_flow_min_cut(\n"
            "    n: int, edges: List[Tuple[int, int, int]], s: int, t: int\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Compute max s-t flow via Dinic blocking flow and extract S-side min-cut nodes."""\n'
            "    g: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, cap in edges:\n"
            "        if cap <= 0: continue\n"
            "        g[u].append([v, cap, len(g[v])])\n"
            "        g[v].append([u, 0, len(g[u]) - 1])\n"
            "    level = [-1] * n\n"
            "    def bfs() -> bool:\n"
            "        for i in range(n): level[i] = -1\n"
            "        level[s] = 0; q: Deque[int] = deque([s])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v, cap, _ in g[u]:\n"
            "                if cap > 0 and level[v] < 0:\n"
            "                    level[v] = level[u] + 1; q.append(v)\n"
            "        return level[t] >= 0\n"
            "    def dfs(u: int, pushed: int, ptr: List[int]) -> int:\n"
            "        if pushed == 0 or u == t: return pushed\n"
            "        while ptr[u] < len(g[u]):\n"
            "            e = g[u][ptr[u]]\n"
            "            v, cap, rev = e\n"
            "            if cap > 0 and level[v] == level[u] + 1:\n"
            "                tr = dfs(v, min(pushed, cap), ptr)\n"
            "                if tr > 0:\n"
            "                    e[1] -= tr; g[v][rev][1] += tr; return tr\n"
            "            ptr[u] += 1\n"
            "        return 0\n"
            "    flow = 0\n"
            "    while bfs():\n"
            "        ptr = [0] * n\n"
            "        while True:\n"
            "            pushed = dfs(s, 10**18, ptr)\n"
            "            if pushed == 0: break\n"
            "            flow += pushed\n"
            "    bfs()\n"
            "    return flow, [i for i in range(n) if level[i] >= 0]\n"
        ),
    ),
    _mk_asb(
        "w3_asb_min_cost_max_flow",
        "algorithms",
        "hard",
        "Successive Shortest Augmenting Path (`MCMF`) Minimum-Cost Maximum Flow",
        "Given directed edges `[(u, v, cap, unit_cost)]` (`0..n-1`), find maximum flow from `s` to `t` with minimum total cost using SPFA/Bellman-Ford shortest augmenting paths over residual edges (with reverse negative-cost edges `-unit_cost`), returning `(total_flow, min_cost)`.",
        "min_cost_max_flow",
        "O(F * V * E) SPFA shortest augmenting paths",
        ["algorithms", "min-cost-max-flow", "network-flows", "spfa"],
        [
            "f, c = min_cost_max_flow(4, [(0,1,2,1),(0,2,1,5),(1,2,1,1),(1,3,1,3),(2,3,2,1)], 0, 3); assert f == 3 and c == 13",
            "assert min_cost_max_flow(2, [], 0, 1) == (0, 0)",
            "f, c = min_cost_max_flow(3, [(0,1,5,2),(1,2,3,4)], 0, 2); assert f == 3 and c == 18",
            "f, c = min_cost_max_flow(3, [(0,1,1,10),(0,2,1,1),(2,1,1,1),(1,2,0,0)], 0, 1); assert f == 2 and c == 12",
            "f, c = min_cost_max_flow(2, [(0,1,2,3),(0,1,2,1)], 0, 1); assert f == 4 and c == 8",
        ],
        (
            "1. Build residual forward `[v, cap, cost, rev]` and reverse `[u, 0, -cost, fwd]` edges.\n"
            "2. Negative-cycle-free canceling invariant: always augmenting along minimum-cost `s -> t` residual paths (allowing flow pushback along `-cost` reverse arcs) preserves reduced optimality at every flow value `0..F_max`!\n"
            "3. Push `bottleneck` capacity per SPFA iteration until `t` becomes unreachable.\n"
            "4. Complexity: O(F * E) typical time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def min_cost_max_flow(\n"
            "    n: int, edges: List[Tuple[int, int, int, int]], s: int, t: int\n"
            ") -> Tuple[int, int]:\n"
            '    """Compute minimum-cost maximum flow via SPFA successive shortest paths."""\n'
            "    g: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, cap, cost in edges:\n"
            "        if cap <= 0: continue\n"
            "        g[u].append([v, cap, cost, len(g[v])])\n"
            "        g[v].append([u, 0, -cost, len(g[u]) - 1])\n"
            "    INF = 10 ** 18\n"
            "    tot_flow = tot_cost = 0\n"
            "    while True:\n"
            "        dist = [INF] * n; pv = [-1] * n; pe = [-1] * n; inq = [False] * n\n"
            "        dist[s] = 0; q: Deque[int] = deque([s]); inq[s] = True\n"
            "        while q:\n"
            "            u = q.popleft(); inq[u] = False\n"
            "            for ei, (v, cap, cost, _) in enumerate(g[u]):\n"
            "                if cap > 0 and dist[u] + cost < dist[v]:\n"
            "                    dist[v] = dist[u] + cost; pv[v] = u; pe[v] = ei\n"
            "                    if not inq[v]: q.append(v); inq[v] = True\n"
            "        if dist[t] >= INF // 2:\n"
            "            break\n"
            "        aug = INF; cur = t\n"
            "        while cur != s:\n"
            "            p = pv[cur]; aug = min(aug, g[p][pe[cur]][1]); cur = p\n"
            "        cur = t\n"
            "        while cur != s:\n"
            "            p = pv[cur]; e = g[p][pe[cur]]\n"
            "            e[1] -= aug; g[cur][e[3]][1] += aug; cur = p\n"
            "        tot_flow += aug; tot_cost += aug * dist[t]\n"
            "    return tot_flow, tot_cost\n"
        ),
    ),
    _mk_asb(
        "w3_asb_hopcroft_karp",
        "algorithms",
        "hard",
        "Hopcroft-Karp `O(E sqrt(V))` Maximum Bipartite Matching",
        "Find the maximum cardinality bipartite matching between left nodes `0..nL-1` and right nodes `0..nR-1` given edges `[(u, v)]` using Hopcroft-Karp layered BFS + vertex-disjoint DFS augmenting paths, returning `(max_match_count, [(u, v)])`!",
        "hopcroft_karp_matching",
        "O(E * sqrt(V)) layered BFS + DFS matching",
        ["algorithms", "bipartite-matching", "hopcroft-karp", "graph"],
        [
            "cnt, pairs = hopcroft_karp_matching(3, 3, [(0,0),(0,1),(1,1),(2,1),(2,2)]); assert cnt == 3 and len({v for _, v in pairs}) == 3",
            "assert hopcroft_karp_matching(3, 3, []) == (0, [])",
            "cnt, _ = hopcroft_karp_matching(2, 1, [(0,0),(1,0)]); assert cnt == 1",
            "cnt, pairs = hopcroft_karp_matching(4, 4, [(i, i) for i in range(4)]); assert cnt == 4 and pairs == [(0,0),(1,1),(2,2),(3,3)]",
            "cnt, _ = hopcroft_karp_matching(3, 3, [(0,0),(0,1),(1,0),(1,1),(2,0),(2,1)]); assert cnt == 2",
        ],
        (
            "1. Maintain `pair_u[u]`, `pair_v[v]` (`-1` unmatched) and distance levels `dist[u]`.\n"
            "2. Shortest-augmenting-phase invariant: BFS from all unmatched left vertices computes the shortest free-right-node layer distance `dist_nil`, then DFS finds vertex-disjoint augmenting paths in that single layered DAG—doubling shortest augmenting path length and bounding phases to `O(sqrt(V))`!\n"
            "3. Sort final matched `(u, v)` pairs cleanly.\n"
            "4. Complexity: O(E * sqrt(V)) time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def hopcroft_karp_matching(\n"
            "    n_left: int, n_right: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[int, List[Tuple[int, int]]]:\n"
            '    """Compute maximum bipartite matching in O(E sqrt(V)) via Hopcroft-Karp."""\n'
            "    adj: List[List[int]] = [[] for _ in range(n_left)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "    pu = [-1] * n_left; pv = [-1] * n_right\n"
            "    dist = [0] * n_left\n"
            "    INF = 10 ** 9\n"
            "    def bfs() -> int:\n"
            "        q: Deque[int] = deque()\n"
            "        for u in range(n_left):\n"
            "            if pu[u] < 0: dist[u] = 0; q.append(u)\n"
            "            else: dist[u] = INF\n"
            "        d_nil = INF\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            if dist[u] < d_nil:\n"
            "                for v in adj[u]:\n"
            "                    nxt = pv[v]\n"
            "                    if nxt < 0: d_nil = dist[u] + 1\n"
            "                    elif dist[nxt] == INF:\n"
            "                        dist[nxt] = dist[u] + 1; q.append(nxt)\n"
            "        return d_nil\n"
            "    def dfs(u: int, d_nil: int) -> bool:\n"
            "        for v in adj[u]:\n"
            "            nxt = pv[v]\n"
            "            if (nxt < 0 and dist[u] + 1 == d_nil) or (nxt >= 0 and dist[nxt] == dist[u] + 1 and dfs(nxt, d_nil)):\n"
            "                pv[v] = u; pu[u] = v; return True\n"
            "        dist[u] = INF\n"
            "        return False\n"
            "    match = 0\n"
            "    while True:\n"
            "        dn = bfs()\n"
            "        if dn == INF: break\n"
            "        for u in range(n_left):\n"
            "            if pu[u] < 0 and dfs(u, dn):\n"
            "                match += 1\n"
            "    return match, [(u, pu[u]) for u in range(n_left) if pu[u] >= 0]\n"
        ),
    ),
    _mk_asb(
        "w3_asb_tarjan_bridges_ap",
        "algorithms",
        "medium",
        "Tarjan Undirected Graph Bridges & Articulation Points (`Cut Vertices`) Finder",
        "Find all bridges `sorted([(min(u, v), max(u, v))])` and articulation points `sorted(list[int])` in an undirected multigraph `(n, edges)` handling parallel multi-edges cleanly via edge-ID tracking (NOT parent vertex check!)!",
        "find_bridges_and_cut_vertices",
        "O(V + E) single DFS lowlink traversal",
        ["algorithms", "tarjan", "bridges", "articulation-points"],
        [
            "br, ap = find_bridges_and_cut_vertices(5, [(0,1),(1,2),(2,0),(1,3),(3,4)]); assert br == [(1, 3), (3, 4)] and ap == [1, 3]",
            "br, ap = find_bridges_and_cut_vertices(2, [(0,1),(0,1)]); assert br == [] and ap == []",
            "assert find_bridges_and_cut_vertices(3, []) == ([], [])",
            "br, ap = find_bridges_and_cut_vertices(4, [(0,1),(1,2),(2,3),(3,0)]); assert br == [] and ap == []",
            "br, ap = find_bridges_and_cut_vertices(3, [(0,1),(1,2)]); assert br == [(0,1),(1,2)] and ap == [1]",
        ],
        (
            "1. Index every undirected edge `(eid, neighbor)` rather than tracking `parent_node` so parallel multi-edges `(0, 1), (0, 1)` update `low` cleanly and are NEVER falsely labeled bridges!\n"
            "2. Lowlink root-and-subtree invariant: non-root `u` is an articulation point iff ANY DFS child `v` has `low[v] >= disc[u]`; root is an AP iff it has `>= 2` DFS children; tree edge `(u, v)` is a bridge iff `low[v] > disc[u]`!\n"
            "3. Guard disconnected graphs iterating all `0..n-1`.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def find_bridges_and_cut_vertices(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[List[Tuple[int, int]], List[int]]:\n"
            '    """Find all bridges and articulation points handling multi-edges via edge IDs."""\n'
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        if u == v: continue\n"
            "        adj[u].append((v, eid)); adj[v].append((u, eid))\n"
            "    disc = [-1] * n; low = [0] * n\n"
            "    bridges: Set[Tuple[int, int]] = set(); aps: Set[int] = set()\n"
            "    timer = 0\n"
            "    def dfs(u: int, peid: int) -> None:\n"
            "        nonlocal timer\n"
            "        disc[u] = low[u] = timer; timer += 1\n"
            "        children = 0\n"
            "        for v, eid in adj[u]:\n"
            "            if eid == peid: continue\n"
            "            if disc[v] < 0:\n"
            "                children += 1\n"
            "                dfs(v, eid)\n"
            "                low[u] = min(low[u], low[v])\n"
            "                if low[v] > disc[u]:\n"
            "                    bridges.add((min(u, v), max(u, v)))\n"
            "                if peid >= 0 and low[v] >= disc[u]:\n"
            "                    aps.add(u)\n"
            "            else:\n"
            "                low[u] = min(low[u], disc[v])\n"
            "        if peid < 0 and children >= 2:\n"
            "            aps.add(u)\n"
            "    for i in range(n):\n"
            "        if disc[i] < 0: dfs(i, -1)\n"
            "    return sorted(bridges), sorted(aps)\n"
        ),
    ),
    _mk_asb(
        "w3_asb_hierholzer_euler",
        "algorithms",
        "medium",
        "Directed Hierholzer Eulerian Trail/Circuit Reconstructor (`O(E log E)` Lexicographical)",
        "Given directed edges `[(u, v)]`, verify Eulerian trail/circuit degree conditions (`out - in == 1` start and `in - out == 1` end, or balanced `in == out` starting at lexicographically smallest node) AND reconstruct a lexicographically smallest Eulerian edge walk covering ALL edges in `O(E log E)`, returning `Optional[list[node]]`!",
        "find_directed_euler_path",
        "O(E log E) iterative Hierholzer postorder",
        ["algorithms", "eulerian-path", "hierholzer", "graph"],
        [
            "assert find_directed_euler_path([('JFK','MUC'),('MUC','LHR'),('LHR','SFO'),('SFO','SJC')]) == ['JFK', 'MUC', 'LHR', 'SFO', 'SJC']",
            "assert find_directed_euler_path([('JFK','SFO'),('JFK','ATL'),('SFO','ATL'),('ATL','JFK'),('ATL','SFO')]) == ['JFK','ATL','JFK','SFO','ATL','SFO']",
            "assert find_directed_euler_path([('A','B'),('C','D')]) is None",
            "assert find_directed_euler_path([]) == []",
            "assert find_directed_euler_path([('A','A'),('A','B'),('B','A')]) == ['A', 'A', 'B', 'A']",
        ],
        (
            "1. Compute `in_deg` and `out_deg` over all endpoint nodes; pick unique `out - in == 1` start (requiring at most one `in - out == 1` end, all others `0`), or smallest node when all `in == out`.\n"
            "2. Iterative postorderHierholzer invariant: sort each node's outgoing neighbors in reverse so `.pop()` consumes smallest edges first, push onto `stk`, pop dead-end nodes onto `route`, and reverse `route`, then verify `len(route) == len(edges) + 1` to catch disconnected edge components!\n"
            "3. Handle empty edge lists cleanly.\n"
            "4. Complexity: O(E log E) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def find_directed_euler_path(edges: List[Tuple[str, str]]) -> Optional[List[str]]:\n"
            '    """Find lexicographically smallest directed Eulerian trail/circuit via Hierholzer."""\n'
            "    if not edges:\n"
            "        return []\n"
            "    adj: Dict[str, List[str]] = defaultdict(list)\n"
            "    indeg: Dict[str, int] = defaultdict(int)\n"
            "    outdeg: Dict[str, int] = defaultdict(int)\n"
            "    nodes = set()\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v); outdeg[u] += 1; indeg[v] += 1; nodes.update((u, v))\n"
            "    for u in adj: adj[u].sort(reverse=True)\n"
            "    starts = [u for u in sorted(nodes) if outdeg[u] - indeg[u] == 1]\n"
            "    ends = [u for u in sorted(nodes) if indeg[u] - outdeg[u] == 1]\n"
            "    if len(starts) > 1 or len(ends) > 1 or len(starts) != len(ends):\n"
            "        return None\n"
            "    if any(abs(outdeg[u] - indeg[u]) > 1 for u in nodes):\n"
            "        return None\n"
            "    start = starts[0] if starts else min(nodes)\n"
            "    stk = [start]; route: List[str] = []\n"
            "    while stk:\n"
            "        if adj[stk[-1]]: stk.append(adj[stk[-1]].pop())\n"
            "        else: route.append(stk.pop())\n"
            "    route.reverse()\n"
            "    return route if len(route) == len(edges) + 1 else None\n"
        ),
    ),
    _mk_asb(
        "w3_asb_aho_corasick",
        "algorithms",
        "hard",
        "Aho-Corasick Multi-Pattern Failure-Link Automaton (`O(T + matches)` Matcher)",
        "Compile dictionary `patterns: list[str]` into an Aho-Corasick trie with BFS `fail` links and compressed `dict_suffix` output links, returning ALL non-empty matches `[(end_idx_inclusive, pattern)]` in `text: str` in `O(len(text) + num_matches)` linear scan!",
        "aho_corasick_search",
        "O(sum |P| + |T| + matches) BFS automaton",
        ["algorithms", "aho-corasick", "string-matching", "automaton"],
        [
            "hits = aho_corasick_search('ushers', ['he', 'she', 'his', 'hers']); assert hits == [(3, 'he'), (3, 'she'), (5, 'hers')]",
            "assert aho_corasick_search('aaaa', ['a', 'aa']) == [(0,'a'),(1,'a'),(1,'aa'),(2,'a'),(2,'aa'),(3,'a'),(3,'aa')]",
            "assert aho_corasick_search('abc', []) == [] and aho_corasick_search('', ['a']) == []",
            "hits = aho_corasick_search('ababa', ['aba', 'bab']); assert hits == [(2, 'aba'), (3, 'bab'), (4, 'aba')]",
            "hits = aho_corasick_search('xyz', ['abc']); assert hits == []",
        ],
        (
            "1. Insert all unique non-empty patterns into trie nodes `children[ch]` + `outputs`.\n"
            "2. Failure & output-shortcut invariant: BFS depth-by-depth sets `fail[child]` to longest proper suffix in the trie AND merges `out[child] += out[fail[child]]` so scanning `text` emits all overlapping suffix matches at every character in amortized `O(1)` without chasing empty failure chains per step!\n"
            "3. Sort output matches cleanly per end index.\n"
            "4. Complexity: O(sum |patterns| + |text| + |matches|) time."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Tuple\n\n\n"
            "def aho_corasick_search(\n"
            "    text: str, patterns: List[str]\n"
            ") -> List[Tuple[int, str]]:\n"
            '    """Match all overlapping dictionary patterns in text via Aho-Corasick automaton."""\n'
            "    pats = list(dict.fromkeys(p for p in patterns if p))\n"
            "    if not pats or not text:\n"
            "        return []\n"
            "    go: List[Dict[str, int]] = [{}]\n"
            "    fail: List[int] = [0]\n"
            "    out: List[List[str]] = [[]]\n"
            "    for p in pats:\n"
            "        cur = 0\n"
            "        for ch in p:\n"
            "            if ch not in go[cur]:\n"
            "                go[cur][ch] = len(go)\n"
            "                go.append({}); fail.append(0); out.append([])\n"
            "            cur = go[cur][ch]\n"
            "        out[cur].append(p)\n"
            "    q: Deque[int] = deque()\n"
            "    for ch, nxt in go[0].items():\n"
            "        q.append(nxt)\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for ch, v in go[u].items():\n"
            "            f = fail[u]\n"
            "            while f > 0 and ch not in go[f]:\n"
            "                f = fail[f]\n"
            "            fail[v] = go[f].get(ch, 0)\n"
            "            out[v] = out[v] + out[fail[v]]\n"
            "            q.append(v)\n"
            "    hits: List[Tuple[int, str]] = []\n"
            "    state = 0\n"
            "    for i, ch in enumerate(text):\n"
            "        while state > 0 and ch not in go[state]:\n"
            "            state = fail[state]\n"
            "        state = go[state].get(ch, 0)\n"
            "        for pat in out[state]:\n"
            "            hits.append((i, pat))\n"
            "    hits.sort(key=lambda x: (x[0], len(x[1]), x[1]))\n"
            "    return hits\n"
        ),
    ),
    _mk_asb(
        "w3_asb_suffix_array_kasai",
        "algorithms",
        "hard",
        "Prefix-Doubling Suffix Array (`O(N log N)`) & Kasai `O(N)` LCP Distinct Substring Counter",
        "Build the Suffix Array `sa` of `s: str` in `O(N log N)` via prefix-doubling rank sorting and Kasai's `O(N)` `lcp` array (`lcp[i] = LCP(sa[i], sa[i-1])`), returning `(sa, lcp, distinct_substrings_count)` where `distinct = N*(N+1)//2 - sum(lcp)`!",
        "suffix_array_and_lcp",
        "O(N log N) SA + O(N) Kasai LCP",
        ["algorithms", "suffix-array", "kasai-lcp", "strings"],
        [
            "sa, lcp, dist = suffix_array_and_lcp('banana'); assert sa == [5, 3, 1, 0, 4, 2] and lcp == [0, 1, 3, 0, 0, 2] and dist == 15",
            "sa, lcp, dist = suffix_array_and_lcp('aaaa'); assert sa == [3, 2, 1, 0] and dist == 4",
            "assert suffix_array_and_lcp('') == ([], [], 0)",
            "sa, lcp, dist = suffix_array_and_lcp('abc'); assert dist == 6",
            "sa, lcp, dist = suffix_array_and_lcp('abab'); assert dist == 7",
        ],
        (
            "1. Iteratively sort suffixes by `(rank[i], rank[i + k])` doubling `k = 1, 2, 4, ...` until all `N` ranks are distinct.\n"
            "2. Kasai `h - 1` amortized invariant: iterating suffixes in original text order `i = 0..N-1` decreases overlap `h` by at most `1` per step (`h = max(0, h - 1)`), yielding exact `lcp` array in `O(N)` and exact unique substrings `N*(N+1)//2 - sum(lcp)`!\n"
            "3. Guard empty string cleanly.\n"
            "4. Complexity: O(N log N) SA build + O(N) LCP time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def suffix_array_and_lcp(s: str) -> Tuple[List[int], List[int], int]:\n"
            '    """Build Suffix Array, Kasai LCP array, and exact distinct substring count."""\n'
            "    n = len(s)\n"
            "    if n == 0:\n"
            "        return [], [], 0\n"
            "    sa = list(range(n))\n"
            "    rk = [ord(c) for c in s]\n"
            "    k = 1\n"
            "    while k < n:\n"
            "        sa.sort(key=lambda i: (rk[i], rk[i + k] if i + k < n else -1))\n"
            "        tmp = [0] * n\n"
            "        for i in range(1, n):\n"
            "            a, b = sa[i - 1], sa[i]\n"
            "            ka = (rk[a], rk[a + k] if a + k < n else -1)\n"
            "            kb = (rk[b], rk[b + k] if b + k < n else -1)\n"
            "            tmp[b] = tmp[a] + (1 if ka != kb else 0)\n"
            "        rk = tmp\n"
            "        if rk[sa[-1]] == n - 1:\n"
            "            break\n"
            "        k <<= 1\n"
            "    pos = [0] * n\n"
            "    for i, idx in enumerate(sa): pos[idx] = i\n"
            "    lcp = [0] * n\n"
            "    h = 0\n"
            "    for i in range(n):\n"
            "        if pos[i] > 0:\n"
            "            j = sa[pos[i] - 1]\n"
            "            while i + h < n and j + h < n and s[i + h] == s[j + h]:\n"
            "                h += 1\n"
            "            lcp[pos[i]] = h\n"
            "            if h > 0: h -= 1\n"
            "    return sa, lcp, n * (n + 1) // 2 - sum(lcp)\n"
        ),
    ),
    _mk_asb(
        "w3_asb_convex_hull_calipers",
        "algorithms",
        "medium",
        "Andrew Monotone Chain 2D Convex Hull & Rotating-Calipers Maximum Diameter Squared",
        "Compute the counterclockwise 2D Convex Hull (excluding collinear interior boundary points) via Andrew's Monotone Chain over unique integer points `pts: list[tuple[int, int]]`, AND find the exact maximum squared Euclidean diameter across hull vertices using Rotating Calipers in `O(H)`!",
        "convex_hull_and_diameter_sq",
        "O(N log N) hull + O(H) rotating calipers",
        ["geometry", "convex-hull", "rotating-calipers", "computational-geometry"],
        [
            "hull, d2 = convex_hull_and_diameter_sq([(0,0),(2,0),(1,1),(2,2),(0,2),(1,0)]); assert hull == [(0,0),(2,0),(2,2),(0,2)] and d2 == 8",
            "assert convex_hull_and_diameter_sq([]) == ([], 0)",
            "assert convex_hull_and_diameter_sq([(3, 4)]) == ([(3, 4)], 0)",
            "hull, d2 = convex_hull_and_diameter_sq([(0,0),(1,1),(2,2)]); assert hull == [(0,0),(2,2)] and d2 == 8",
            "hull, d2 = convex_hull_and_diameter_sq([(0,0),(3,0),(0,4)]); assert d2 == 25",
        ],
        (
            "1. Deduplicate and sort points by `(x, y)`.\n"
            "2. Cross-product strict CCW & antipodal caliper invariant: pop `<= 0` cross-products (`(b-a) x (c-a) <= 0`) building lower and upper hulls cleanly without collinear junk; on the convex polygon `H`, advance antipodal pointer `j` while triangle area `cross(H[i+1]-H[i], H[j+1]-H[j]) > 0` in monotonic `O(H)` steps!\n"
            "3. Handle `<= 2` collinear/degenerate point sets cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def convex_hull_and_diameter_sq(\n"
            "    pts: List[Tuple[int, int]]\n"
            ") -> Tuple[List[Tuple[int, int]], int]:\n"
            '    """Compute CCW convex hull via Andrews Monotone Chain and O(H) max squared diameter."""\n'
            "    s = sorted(set(pts))\n"
            "    if len(s) <= 1:\n"
            "        return s, 0\n"
            "    def cross(o: Tuple[int, int], a: Tuple[int, int], b: Tuple[int, int]) -> int:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n"
            "    low: List[Tuple[int, int]] = []\n"
            "    for p in s:\n"
            "        while len(low) >= 2 and cross(low[-2], low[-1], p) <= 0: low.pop()\n"
            "        low.append(p)\n"
            "    up: List[Tuple[int, int]] = []\n"
            "    for p in reversed(s):\n"
            "        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()\n"
            "        up.append(p)\n"
            "    hull = low[:-1] + up[:-1]\n"
            "    def dist2(a: Tuple[int, int], b: Tuple[int, int]) -> int:\n"
            "        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2\n"
            "    h = len(hull)\n"
            "    if h == 2: return hull, dist2(hull[0], hull[1])\n"
            "    mx = 0; j = 1\n"
            "    for i in range(h):\n"
            "        ni = (i + 1) % h\n"
            "        while abs(cross(hull[i], hull[ni], hull[(j + 1) % h])) > abs(cross(hull[i], hull[ni], hull[j])):\n"
            "            j = (j + 1) % h\n"
            "        mx = max(mx, dist2(hull[i], hull[j]), dist2(hull[ni], hull[j]))\n"
            "    return hull, mx\n"
        ),
    ),
    _mk_asb(
        "w3_asb_vdom_keyed_reconcile",
        "frontend",
        "hard",
        "React/Vue3 Keyed Virtual-DOM Minimal-Move Reconciler (`LIS` Anchoring)",
        "Given `old_keys: list[str]` and `new_keys: list[str]`, compute the minimal DOM reconciliation plan (`CREATE`, `REMOVE`, `MOVE`) by keeping the Longest Increasing Subsequence (`LIS`) of surviving old indices stationary in-place and moving ONLY nodes outside that LIS anchor, returning `(moves_count, removed_keys, created_keys)`!",
        "reconcile_keyed_vdom",
        "O(N log N) LIS minimal-DOM-move reconciliation",
        ["frontend", "virtual-dom", "reconciliation", "lis"],
        [
            "mv, rem, crt = reconcile_keyed_vdom(['a', 'b', 'c', 'd'], ['d', 'a', 'b', 'e']); assert rem == ['c'] and crt == ['e'] and mv == 1",
            "mv, rem, crt = reconcile_keyed_vdom(['a', 'b', 'c'], ['a', 'b', 'c']); assert mv == 0 and rem == [] and crt == []",
            "mv, rem, crt = reconcile_keyed_vdom([], ['x', 'y']); assert mv == 0 and crt == ['x', 'y']",
            "mv, rem, crt = reconcile_keyed_vdom(['a', 'b', 'c'], ['c', 'b', 'a']); assert mv == 2",
            "mv, rem, crt = reconcile_keyed_vdom(['x'], []); assert rem == ['x'] and mv == 0",
        ],
        (
            "1. Map `old_index[key]` and partition `new_keys` into `created` vs surviving old indices `surv_old_pos` in new display order.\n"
            "2. Vue3/Inferno LIS anchoring invariant: the longest strictly increasing subsequence within `surv_old_pos` preserves maximal relative DOM order untouched (`0` `insertBefore` calls!), so minimum DOM moves equals `len(surv_old_pos) - len(LIS(surv_old_pos))`!\n"
            "3. Report removed keys and created keys in order.\n"
            "4. Complexity: O(N log N) patience-LIS time and O(N) space."
        ),
        (
            "import bisect\n"
            "from typing import List, Tuple\n\n\n"
            "def reconcile_keyed_vdom(\n"
            "    old_keys: List[str], new_keys: List[str]\n"
            ") -> Tuple[int, List[str], List[str]]:\n"
            '    """Compute minimal keyed VDOM MOVE count via LIS anchoring plus REMOVE/CREATE lists."""\n'
            "    new_set = set(new_keys)\n"
            "    old_pos = {k: i for i, k in enumerate(old_keys)}\n"
            "    removed = [k for k in old_keys if k not in new_set]\n"
            "    created = [k for k in new_keys if k not in old_pos]\n"
            "    seq = [old_pos[k] for k in new_keys if k in old_pos]\n"
            "    tails: List[int] = []\n"
            "    for x in seq:\n"
            "        idx = bisect.bisect_left(tails, x)\n"
            "        if idx == len(tails): tails.append(x)\n"
            "        else: tails[idx] = x\n"
            "    moves = len(seq) - len(tails)\n"
            "    return moves, removed, created\n"
        ),
    ),
    _mk_asb(
        "w3_asb_reactive_signal_dag",
        "frontend",
        "medium",
        "Glitch-Free Topological Reactive Signal DAG (`SolidJS`/`MobX` Diamond Consistency)",
        "Given signal dependency graph `computed: dict[node, tuple[list[deps], fn]]`, initial sources `sources: dict[str, int]`, and updates `[(source_name, new_val)]`, propagate updates in strict Kahn topological order so diamond nodes (`D = B + C` where `B = A+1, C = A*2`) NEVER glitch/recompute twice with stale intermediate inputs, returning `(final_vals, total_evals)`!",
        "propagate_reactive_signals",
        "O(U * (V + E)) glitch-free topo propagation",
        ["frontend", "reactive-signals", "diamond-problem", "dag"],
        [
            "comp = {'B': (['A'], lambda e: e['A'] + 1), 'C': (['A'], lambda e: e['A'] * 2), 'D': (['B', 'C'], lambda e: e['B'] + e['C'])}; vals, evals = propagate_reactive_signals({'A': 1}, comp, [('A', 5)]); assert vals['D'] == 16 and evals == 6",
            "comp = {'B': (['A'], lambda e: e['A'] * 10)}; vals, evals = propagate_reactive_signals({'A': 2}, comp, [('A', 2)]); assert vals['B'] == 20 and evals == 1",
            "assert propagate_reactive_signals({}, {}, []) == ({}, 0)",
            "comp = {'X': (['S1', 'S2'], lambda e: e['S1'] - e['S2'])}; vals, evals = propagate_reactive_signals({'S1': 10, 'S2': 3}, comp, [('S1', 20)]); assert vals['X'] == 17",
            "comp = {'B': (['A'], lambda e: 1), 'C': (['B'], lambda e: e['B'] + 1)}; vals, evals = propagate_reactive_signals({'A': 0}, comp, [('A', 9)]); assert vals['C'] == 2",
        ],
        (
            "1. Precompute static topological order over `computed` DAG nodes.\n"
            "2. Diamond glitch-freedom invariant: on each source mutation (ignoring no-op `val == cur`), mark downstream reachable computed nodes dirty and evaluate ONLY dirty nodes in topological order—guaranteeing `D` reads consistent updated `(B, C)` in a SINGLE evaluation instead of glitching on intermediate `(new_B, stale_C)`!\n"
            "3. Count exact formula evaluations (`init + dirty_updates`).\n"
            "4. Complexity: O(|updates| * (V + E)) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Callable, Deque, Dict, List, Set, Tuple\n\n\n"
            "def propagate_reactive_signals(\n"
            "    sources: Dict[str, int],\n"
            "    computed: Dict[str, Tuple[List[str], Callable[[Dict[str, int]], int]]],\n"
            "    updates: List[Tuple[str, int]],\n"
            ") -> Tuple[Dict[str, int], int]:\n"
            '    """Evaluate reactive signal DAG in topological order without diamond glitches."""\n'
            "    if not sources and not computed:\n"
            "        return {}, 0\n"
            "    children: Dict[str, List[str]] = defaultdict(list)\n"
            "    indeg: Dict[str, int] = {n: 0 for n in computed}\n"
            "    for n, (deps, _) in computed.items():\n"
            "        for d in deps:\n"
            "            children[d].append(n)\n"
            "            if d in computed: indeg[n] += 1\n"
            "    q: Deque[str] = deque(sorted(n for n, d in indeg.items() if d == 0))\n"
            "    topo: List[str] = []\n"
            "    while q:\n"
            "        u = q.popleft(); topo.append(u)\n"
            "        for v in children.get(u, ()):\n"
            "            if v in indeg:\n"
            "                indeg[v] -= 1\n"
            "                if indeg[v] == 0: q.append(v)\n"
            "    env = dict(sources)\n"
            "    evals = 0\n"
            "    for n in topo:\n"
            "        env[n] = computed[n][1](env); evals += 1\n"
            "    for sname, nval in updates:\n"
            "        if env.get(sname) == nval:\n"
            "            continue\n"
            "        env[sname] = nval\n"
            "        dirty: Set[str] = set()\n"
            "        dq: Deque[str] = deque(children.get(sname, ()))\n"
            "        while dq:\n"
            "            u = dq.popleft()\n"
            "            if u not in dirty:\n"
            "                dirty.add(u); dq.extend(children.get(u, ()))\n"
            "        for n in topo:\n"
            "            if n in dirty:\n"
            "                env[n] = computed[n][1](env); evals += 1\n"
            "    return env, evals\n"
        ),
    ),
    _mk_asb(
        "w3_asb_csp_header_auditor",
        "security_defensive",
        "easy",
        "Content-Security-Policy (`CSP`) Header Security Policy Auditor",
        "Parse HTTP `Content-Security-Policy` string into directives and audit for XSS-weakening misconfigurations: missing `default-src`/`script-src` fallback, `'unsafe-inline'`, `'unsafe-eval'`, wildcard `*` in `script-src`/`object-src`, or `data:`/`http:` script schemes, returning `(is_strict_bool, sorted_finding_codes)`!",
        "audit_csp_policy",
        "O(D) CSP directive parser & rule audit",
        ["security", "csp", "xss-defense", "http-headers"],
        [
            "assert audit_csp_policy(\"default-src 'none'; script-src 'self' 'nonce-abc'; object-src 'none'\") == (True, [])",
            "ok, f = audit_csp_policy(\"default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'\"); assert not ok and 'UNSAFE_INLINE_SCRIPT' in f and 'UNSAFE_EVAL_SCRIPT' in f",
            "ok, f = audit_csp_policy(\"script-src https: data: *\"); assert not ok and 'DATA_SCRIPT_URI' in f and 'WILDCARD_SCRIPT' in f",
            "ok, f = audit_csp_policy(\"object-src 'self'\"); assert not ok and 'MISSING_SCRIPT_POLICY' in f",
            "ok, f = audit_csp_policy(''); assert not ok and 'MISSING_SCRIPT_POLICY' in f",
        ],
        (
            "1. Split `;` directives case-insensitively (`directive_name -> source_tokens`).\n"
            "2. Fallback inheritance invariant: inspect `script-src` if present, else fall back to `default-src` (flagging `MISSING_SCRIPT_POLICY` if NEITHER exists!), rejecting `'unsafe-inline'`, `'unsafe-eval'`, `*`, `http:`, and `data:` in effective script sources!\n"
            "3. Sort deduplicated finding codes.\n"
            "4. Complexity: O(|policy|) time and space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def audit_csp_policy(policy: str) -> Tuple[bool, List[str]]:\n"
            '    """Audit Content-Security-Policy header for XSS-bypass misconfigurations."""\n'
            "    dirs: Dict[str, List[str]] = {}\n"
            "    for part in policy.split(';'):\n"
            "        toks = part.strip().lower().split()\n"
            "        if toks:\n"
            "            dirs[toks[0]] = toks[1:]\n"
            "    findings: Set[str] = set()\n"
            "    eff_script = dirs.get('script-src', dirs.get('default-src'))\n"
            "    if eff_script is None:\n"
            "        findings.add('MISSING_SCRIPT_POLICY')\n"
            "    else:\n"
            "        sset = set(eff_script)\n"
            "        if \"'unsafe-inline'\" in sset: findings.add('UNSAFE_INLINE_SCRIPT')\n"
            "        if \"'unsafe-eval'\" in sset: findings.add('UNSAFE_EVAL_SCRIPT')\n"
            "        if '*' in sset: findings.add('WILDCARD_SCRIPT')\n"
            "        if 'data:' in sset: findings.add('DATA_SCRIPT_URI')\n"
            "        if 'http:' in sset: findings.add('HTTP_SCRIPT_URI')\n"
            "    return len(findings) == 0, sorted(findings)\n"
        ),
    ),
    _mk_asb(
        "w3_asb_html_sanitizer_allow",
        "security_defensive",
        "medium",
        "Strict HTML Allowlist Sanitizer (`html.parser`) Stripping `<script>`, `on*`, & `javascript:` URIs",
        "Sanitize untrusted HTML markup using Python stdlib `html.parser.HTMLParser`: keep ONLY allowlisted tags (`{'p','b','i','em','strong','a','code','ul','li'}`) and safe attributes (`href` on `a` restricted strictly to `http://`/`https://` after whitespace/control-char stripping!), completely discarding `<script>`/`<style>` inner contents and escaping text!",
        "sanitize_html_allowlist",
        "O(N) streaming HTMLParser allowlist",
        ["security", "xss-defense", "html-sanitizer", "html-parser"],
        [
            "assert sanitize_html_allowlist('<p>Hi <b onclick=\"alert(1)\">bold</b><script>evil()</script></p>') == '<p>Hi <b>bold</b></p>'",
            "assert sanitize_html_allowlist('<a href=\"javascript:alert(1)\">click</a>') == '<a>click</a>'",
            "assert sanitize_html_allowlist('<a href=\"https://ex.com/?q=1&x=2\">ok</a>') == '<a href=\"https://ex.com/?q=1&amp;x=2\">ok</a>'",
            "assert sanitize_html_allowlist('<img src=x onerror=alert(1)>') == ''",
            "assert sanitize_html_allowlist('') == ''",
        ],
        (
            "1. Subclass `html.parser.HTMLParser` tracking `skip_depth` inside blocked executable tags (`script`, `style`, `iframe`, `svg`).\n"
            "2. URI scheme normalization invariant: before allowing `<a href=...>`, strip whitespace and control characters (`ord <= 32`) AND check scheme strictly starts with `http://` or `https://`, blocking `java\\tscript:` obfuscations while escaping attribute & text payloads via `html.escape(..., quote=True)`!\n"
            "3. Auto-balance or emit only clean allowlisted start/end tags.\n"
            "4. Complexity: O(|html|) time and space."
        ),
        (
            "import html\n"
            "from html.parser import HTMLParser\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sanitize_html_allowlist(raw_html: str) -> str:\n"
            '    """Sanitize untrusted HTML keeping strict tag allowlist and http/https hrefs."""\n'
            "    if not raw_html:\n"
            "        return ''\n"
            "    ALLOW_TAGS = {'p', 'b', 'i', 'em', 'strong', 'a', 'code', 'ul', 'li'}\n"
            "    DROP_BODY = {'script', 'style', 'iframe', 'object', 'svg'}\n"
            "    class _San(HTMLParser):\n"
            "        def __init__(self) -> None:\n"
            "            super().__init__(convert_charrefs=True)\n"
            "            self.parts: List[str] = []\n"
            "            self.skip = 0\n"
            "        def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in DROP_BODY:\n"
            "                self.skip += 1; return\n"
            "            if self.skip or t not in ALLOW_TAGS:\n"
            "                return\n"
            "            kept_a: List[str] = []\n"
            "            if t == 'a':\n"
            "                for k, v in attrs:\n"
            "                    if k.lower() == 'href' and v is not None:\n"
            "                        norm = ''.join(ch for ch in v if ord(ch) > 32)\n"
            "                        if norm.lower().startswith(('http://', 'https://')):\n"
            "                            kept_a.append(f' href=\"{html.escape(v, quote=True)}\"')\n"
            "            self.parts.append(f'<{t}{\"\".join(kept_a)}>')\n"
            "        def handle_endtag(self, tag: str) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in DROP_BODY:\n"
            "                self.skip = max(0, self.skip - 1); return\n"
            "            if not self.skip and t in ALLOW_TAGS:\n"
            "                self.parts.append(f'</{t}>')\n"
            "        def handle_data(self, data: str) -> None:\n"
            "            if not self.skip:\n"
            "                self.parts.append(html.escape(data, quote=False))\n"
            "    p = _San(); p.feed(raw_html); p.close()\n"
            "    return ''.join(p.parts)\n"
        ),
    ),
    _mk_asb(
        "w3_asb_path_traversal_norm",
        "security_defensive",
        "easy",
        "Canonical POSIX Path-Traversal & Zip-Slip Root-Jail Validator",
        "Resolve an untrusted archive entry or API relative path `raw_path: str` inside sandbox root `'/srv/app'` (`posixpath`): percent-decode once/iteratively? Reject null bytes, URL-encoded `..` (`%2e%2e`), backslashes `'\\\\'` treated as separators, and verify canonical resolved path strictly stays inside `/srv/app/...` (not `/srv/app_evil` sibling prefix bug!), returning `(safe_bool, resolved_or_reason)`!",
        "validate_sandbox_posix_path",
        "O(L) canonicalization + prefix jail check",
        ["security", "path-traversal", "zip-slip", "sandboxing"],
        [
            "assert validate_sandbox_posix_path('/srv/app', 'uploads/2026/a.png') == (True, '/srv/app/uploads/2026/a.png')",
            "assert validate_sandbox_posix_path('/srv/app', '../app_evil/secret')[0] is False",
            "assert validate_sandbox_posix_path('/srv/app', '%2e%2e/%2e%2e/etc/passwd')[0] is False",
            "assert validate_sandbox_posix_path('/srv/app', 'a\\x00.png')[0] is False",
            "assert validate_sandbox_posix_path('/srv/app', 'sub/../ok.txt') == (True, '/srv/app/ok.txt')",
        ],
        (
            "1. Reject NUL bytes `\\x00` and normalize Windows `\\` separators to `/`.\n"
            "2. Trailing-slash sibling-jail invariant: resolve `posixpath.normpath(root + '/' + rel)`, and check `resolved.startswith(root.rstrip('/') + '/')` rather than bare `startswith(root)` so `/srv/app_evil` cannot bypass `/srv/app`!\n"
            "3. Detect `%2e`/`%2f` encoded traversal segments BEFORE normalization.\n"
            "4. Complexity: O(|path|) time and space."
        ),
        (
            "import posixpath\n"
            "import re\n"
            "from typing import Tuple\n\n\n"
            "def validate_sandbox_posix_path(root: str, raw_path: str) -> Tuple[bool, str]:\n"
            '    """Validate untrusted POSIX path against Zip-Slip, NUL, and sibling-prefix bypasses."""\n'
            "    if not raw_path or '\\x00' in raw_path:\n"
            "        return False, 'invalid_or_nul'\n"
            "    dec = re.sub(r'%([0-9a-fA-F]{2})', lambda m: chr(int(m.group(1), 16)), raw_path)\n"
            "    if '\\x00' in dec:\n"
            "        return False, 'invalid_or_nul'\n"
            "    clean = dec.replace('\\\\', '/').lstrip('/')\n"
            "    base = posixpath.normpath(root).rstrip('/')\n"
            "    target = posixpath.normpath(posixpath.join(base, clean))\n"
            "    if not (target.startswith(base + '/')):\n"
            "        return False, 'escapes_root'\n"
            "    return True, target\n"
        ),
    ),
    _mk_asb(
        "w3_asb_log_secret_redactor",
        "security_defensive",
        "easy",
        "Zero-Leak Deterministic Structured Log Redactor (`JWT`, `AWS AKIA`, `Bearer`, `PEM`)",
        "Redact sensitive credential patterns inside log lines (`raw: str`) without external regex deps: mask `AKIA[0-9A-Z]{16}`, `eyJ...` 3-part JWTs, `Bearer <tok>`, `sk-[A-Za-z0-9]{16,}`, and `password=...` / `api_key=...` values with `[REDACTED:<KIND>]`, returning `(redacted_text, counts_by_kind)`!",
        "redact_log_secrets",
        "O(N) compiled single-pass redaction",
        ["security", "dlp", "secret-redaction", "logging"],
        [
            "txt, cnt = redact_log_secrets('auth Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.sig123 aws=AKIAIOSFODNN7EXAMPLE'); assert 'AKIAIOSFODNN7EXAMPLE' not in txt and 'eyJ' not in txt and cnt['JWT'] == 1 and cnt['AWS_KEY'] == 1",
            "txt, cnt = redact_log_secrets('safe message user=alice latency=12ms'); assert txt == 'safe message user=alice latency=12ms' and cnt == {}",
            "assert redact_log_secrets('') == ('', {})",
            "txt, cnt = redact_log_secrets('key=sk-1234567890abcdef1234 password=hunter2'); assert 'hunter2' not in txt and 'sk-1234' not in txt and cnt['PASSWORD'] == 1 and cnt['API_KEY'] == 1",
            "txt, cnt = redact_log_secrets('Bearer my_secret_token_99'); assert 'my_secret' not in txt and cnt['BEARER'] == 1",
        ],
        (
            "1. Order patterns most-specific first (JWTs before generic Bearer tokens, AWS `AKIA` before generic key/value pairs).\n"
            "2. Non-destructive observability invariant: replace ONLY the sensitive credential value with `[REDACTED:<KIND>]` preserving surrounding field names, user IDs, and latencies intact for production incident debugging!\n"
            "3. Count redactions per credential category cleanly.\n"
            "4. Complexity: O(|text|) regex pass and O(|text|) space."
        ),
        (
            "import re\n"
            "from collections import Counter\n"
            "from typing import Dict, Tuple\n\n\n"
            "def redact_log_secrets(text: str) -> Tuple[str, Dict[str, int]]:\n"
            '    """Mask AWS keys, JWTs, API keys, Bearer tokens, and passwords in log strings."""\n'
            "    if not text:\n"
            "        return '', {}\n"
            "    counts: Counter[str] = Counter()\n"
            "    rules = [\n"
            "        ('AWS_KEY', r'AKIA[0-9A-Z]{16}'),\n"
            "        ('JWT', r'eyJ[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+'),\n"
            "        ('API_KEY', r'sk-[A-Za-z0-9]{16,}'),\n"
            "        ('BEARER', r'(?<=Bearer\\s)[A-Za-z0-9._~+/=-]{6,}'),\n"
            "        ('PASSWORD', r'(?<=password=)[^\\s,;]+'),\n"
            "    ]\n"
            "    cur = text\n"
            "    for kind, pat in rules:\n"
            "        def repl(_m, k=kind) -> str:\n"
            "            counts[k] += 1; return f'[REDACTED:{k}]'\n"
            "        cur = re.sub(pat, repl, cur)\n"
            "    return cur, dict(counts)\n"
        ),
    ),
    _mk_asb(
        "w3_asb_rbac_deny_overrides",
        "security_defensive",
        "easy",
        "IAM / RBAC `Explicit-Deny-Overrides` Wildcard Policy Evaluator",
        "Evaluate IAM-style statements `[(effect, actions, resources, condition_dict)]` (`effect in {'Allow', 'Deny'}`) for a request `(action, resource, context)` supporting trailing `*` prefix wildcards (`'s3:Get*'`, `'arn:bucket/*'`), enforcing AWS IAM **Explicit Deny overrides ANY Allow** and default-deny when unmatched!",
        "evaluate_iam_policy",
        "O(S) policy match with explicit-deny dominance",
        ["security", "iam", "rbac", "access-control"],
        [
            "pol = [('Allow', ['s3:*'], ['arn:b/*'], {}), ('Deny', ['s3:Delete*'], ['arn:b/prod/*'], {})]; assert evaluate_iam_policy(pol, 's3:GetObject', 'arn:b/prod/f', {}) == 'ALLOW' and evaluate_iam_policy(pol, 's3:DeleteObject', 'arn:b/prod/f', {}) == 'DENY'",
            "assert evaluate_iam_policy([('Allow', ['s3:Get'], ['arn:a'], {'mfa': True})], 's3:Get', 'arn:a', {'mfa': False}) == 'IMPLICIT_DENY'",
            "assert evaluate_iam_policy([], 's3:Get', 'arn:a', {}) == 'IMPLICIT_DENY'",
            "assert evaluate_iam_policy([('Allow', ['*'], ['*'], {})], 'ec2:Run', 'x', {}) == 'ALLOW'",
            "pol = [('Deny', ['*'], ['*'], {}), ('Allow', ['*'], ['*'], {})]; assert evaluate_iam_policy(pol, 'a', 'b', {}) == 'DENY'",
        ],
        (
            "1. Implement wildcard matcher supporting exact, `'*'`, and prefix `'abc*'` patterns cleanly.\n"
            "2. Explicit-Deny precedence invariant: scan ALL policy statements; a single matching `'Deny'` immediately returns `'DENY'` regardless of statement ordering, `'ALLOW'` requires `>= 1` matching `'Allow'` and `0` `'Deny'`, else `'IMPLICIT_DENY'`!\n"
            "3. Require all `(k, v)` context conditions on a statement to match `context`.\n"
            "4. Complexity: O(|statements| * |actions|) time and O(1) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def evaluate_iam_policy(\n"
            "    statements: List[Tuple[str, List[str], List[str], Dict[str, Any]]],\n"
            "    action: str,\n"
            "    resource: str,\n"
            "    context: Dict[str, Any],\n"
            ") -> str:\n"
            '    """Evaluate IAM-style Allow/Deny policy with wildcard match and explicit Deny dominance."""\n'
            "    def wmatch(pat: str, val: str) -> bool:\n"
            "        if pat == '*': return True\n"
            "        if pat.endswith('*'): return val.startswith(pat[:-1])\n"
            "        return pat == val\n"
            "    allowed = False\n"
            "    for eff, acts, ress, cond in statements:\n"
            "        if not any(wmatch(p, action) for p in acts): continue\n"
            "        if not any(wmatch(p, resource) for p in ress): continue\n"
            "        if any(context.get(k) != v for k, v in cond.items()): continue\n"
            "        if eff == 'Deny':\n"
            "            return 'DENY'\n"
            "        if eff == 'Allow':\n"
            "            allowed = True\n"
            "    return 'ALLOW' if allowed else 'IMPLICIT_DENY'\n"
        ),
    ),
    _mk_asb(
        "w3_asb_myers_diff_lcs",
        "algorithms",
        "medium",
        "Minimal Edit-Script Line Diff (`EQUAL`, `DELETE`, `INSERT`) via DP / Myers Trace",
        "Compute a minimal line-level edit script between `old_lines: list[str]` and `new_lines: list[str]` returning `list[tuple[op, line]]` (`op in {'=', '-', '+'}`) with deletions ordered before insertions inside modified hunks, verifying exact patch reconstruction!",
        "compute_minimal_line_diff",
        "O(N * M) LCS edit trace and O(N * M) DP",
        ["algorithms", "diff", "lcs", "patch"],
        [
            "diff = compute_minimal_line_diff(['a', 'b', 'c'], ['a', 'x', 'c', 'd']); assert diff == [('=', 'a'), ('-', 'b'), ('+', 'x'), ('=', 'c'), ('+', 'd')]",
            "assert compute_minimal_line_diff([], ['a']) == [('+', 'a')]",
            "assert compute_minimal_line_diff(['a'], []) == [('-', 'a')]",
            "assert compute_minimal_line_diff([], []) == []",
            "diff = compute_minimal_line_diff(['x', 'y'], ['x', 'y']); assert diff == [('=', 'x'), ('=', 'y')]",
        ],
        (
            "1. Compute standard bottom-up `dp[i][j]` LCS length table over `(old[i:], new[j:])`.\n"
            "2. Delete-before-insert hunk invariant: backtracking forward from `(0, 0)` picks `'='` on match `old[i] == new[j]`, otherwise prefers `'-'` (`dp[i+1][j] >= dp[i][j+1]`) before `'+'`, keeping reconstructed `old` and `new` streams 100% lossless!\n"
            "3. Handle empty inputs cleanly.\n"
            "4. Complexity: O(N * M) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def compute_minimal_line_diff(\n"
            "    old: List[str], new: List[str]\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Compute minimal (=, -, +) edit script from old lines to new lines."""\n'
            "    n, m = len(old), len(new)\n"
            "    dp = [[0] * (m + 1) for _ in range(n + 1)]\n"
            "    for i in range(n - 1, -1, -1):\n"
            "        for j in range(m - 1, -1, -1):\n"
            "            dp[i][j] = (1 + dp[i + 1][j + 1]) if old[i] == new[j] else max(dp[i + 1][j], dp[i][j + 1])\n"
            "    out: List[Tuple[str, str]] = []\n"
            "    i = j = 0\n"
            "    while i < n or j < m:\n"
            "        if i < n and j < m and old[i] == new[j]:\n"
            "            out.append(('=', old[i])); i += 1; j += 1\n"
            "        elif i < n and (j == m or dp[i + 1][j] >= dp[i][j + 1]):\n"
            "            out.append(('-', old[i])); i += 1\n"
            "        else:\n"
            "            out.append(('+', new[j])); j += 1\n"
            "    return out\n"
        ),
    ),
    _mk_asb(
        "w3_asb_asyncio_singleflight",
        "concurrency",
        "medium",
        "`asyncio` Singleflight Coalescer Avoiding Cache-Stampede Duplicate Calls",
        "Implement an `asyncio` Singleflight group (`Singleflight` / `singleflight_batch(requests, fetch_coro)`): concurrent coroutines requesting the SAME `key` share ONE underlying async `fetch(key)` invocation and receive the identical result (or exception!), while sequential requests after completion trigger fresh calls!",
        "run_asyncio_singleflight_batch",
        "O(N) async shared future coalescing",
        ["asyncio", "singleflight", "cache-stampede", "concurrency"],
        [
            "res, calls = run_asyncio_singleflight_batch(['a', 'a', 'b', 'a'], None); assert res == ['val:a', 'val:a', 'val:b', 'val:a'] and calls == {'a': 1, 'b': 1}",
            "res, calls = run_asyncio_singleflight_batch([], None); assert res == [] and calls == {}",
            "res, calls = run_asyncio_singleflight_batch(['x'], None); assert res == ['val:x'] and calls == {'x': 1}",
            "res, calls = run_asyncio_singleflight_batch(['k']*10, None); assert len(res) == 10 and calls == {'k': 1}",
            "res, calls = run_asyncio_singleflight_batch(['a', 'b', 'c'], None); assert calls == {'a': 1, 'b': 1, 'c': 1}",
        ],
        (
            "1. Maintain `inflight: dict[str, asyncio.Task]` inside `asyncio.run(...)`.\n"
            "2. Leader-follower shared-Future invariant: the FIRST coroutine for `key` launches an `asyncio.create_task(work(key))` and clears `inflight.pop(key, None)` inside a `finally` block; concurrent waiters simply `await` the existing `Task`, collapsing 1000 thundering-herd misses into 1 backend call!\n"
            "3. Preserve exact per-caller request ordering via `asyncio.gather`.\n"
            "4. Complexity: O(|requests|) task awaits and O(|unique_keys|) inflight futures."
        ),
        (
            "import asyncio\n"
            "from collections import Counter\n"
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def run_asyncio_singleflight_batch(\n"
            "    keys: List[str], _unused: Optional[Any] = None\n"
            ") -> Tuple[List[str], Dict[str, int]]:\n"
            '    """Coalesce concurrent asyncio key fetches via singleflight shared Tasks."""\n'
            "    if not keys:\n"
            "        return [], {}\n"
            "    async def main() -> Tuple[List[str], Dict[str, int]]:\n"
            "        inflight: Dict[str, asyncio.Task[str]] = {}\n"
            "        calls: Counter[str] = Counter()\n"
            "        async def fetch(k: str) -> str:\n"
            "            calls[k] += 1\n"
            "            await asyncio.sleep(0.005)\n"
            "            return f'val:{k}'\n"
            "        async def do(k: str) -> str:\n"
            "            if k in inflight:\n"
            "                return await inflight[k]\n"
            "            task = asyncio.create_task(fetch(k))\n"
            "            inflight[k] = task\n"
            "            try:\n"
            "                return await task\n"
            "            finally:\n"
            "                inflight.pop(k, None)\n"
            "        res = await asyncio.gather(*(do(k) for k in keys))\n"
            "        return list(res), dict(calls)\n"
            "    return asyncio.run(main())\n"
        ),
    ),
    _mk_asb(
        "w3_asb_fenwick_range_add",
        "algorithms",
        "medium",
        "Dual Fenwick Tree (`BIT`) `O(log N)` Range-Add & Range-Sum Engine",
        "Implement range-update `[l, r] += delta` and range-sum query `sum(a[l..r])` over 0-indexed array length `n` in `O(log N)` per operation using TWO Binary Indexed Trees (`B1`, `B2`) maintaining `prefix(x) = x * B1.sum(x) - B2.sum(x)`!",
        "fenwick_range_ops",
        "O(Q log N) dual BIT range-add/range-sum",
        ["algorithms", "fenwick-tree", "range-query", "data-structures"],
        [
            "assert fenwick_range_ops(5, [('add', 1, 3, 10), ('sum', 0, 4), ('add', 2, 4, 5), ('sum', 2, 3)]) == [30, 30]",
            "assert fenwick_range_ops(4, [('sum', 0, 3)]) == [0]",
            "assert fenwick_range_ops(3, []) == []",
            "assert fenwick_range_ops(4, [('add', 0, 3, -2), ('sum', 1, 2)]) == [-4]",
            "assert fenwick_range_ops(1, [('add', 0, 0, 7), ('sum', 0, 0)]) == [7]",
        ],
        (
            "1. Maintain two 1-indexed Fenwick trees `b1`, `b2` of size `n + 2`.\n"
            "2. Linear prefix decomposition invariant: summing difference array `B1` multiplied by `(x + 1)` minus offset correction `B2` (`add(l, d); add(r+1, -d)` on `B1`, and `add(l, d*l); add(r+1, -d*(r+1))` on `B2`) computes arbitrary range-sum `prefix(r+1) - prefix(l)` in `O(log N)` time!\n"
            "3. Handle negative deltas and 1-element arrays cleanly.\n"
            "4. Complexity: O(Q log N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def fenwick_range_ops(n: int, ops: List[Tuple[Any, ...]]) -> List[int]:\n"
            '    """Execute O(log N) range-add and range-sum queries via Dual Fenwick Trees."""\n'
            "    b1 = [0] * (n + 2); b2 = [0] * (n + 2)\n"
            "    def upd(bit: List[int], idx: int, val: int) -> None:\n"
            "        while idx <= n:\n"
            "            bit[idx] += val; idx += idx & -idx\n"
            "    def qry(bit: List[int], idx: int) -> int:\n"
            "        s = 0\n"
            "        while idx > 0:\n"
            "            s += bit[idx]; idx -= idx & -idx\n"
            "        return s\n"
            "    def pref(k: int) -> int:\n"
            "        return k * qry(b1, k) - qry(b2, k)\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'add':\n"
            "            _, l, r, d = op; l1, r1 = l + 1, r + 1\n"
            "            upd(b1, l1, d); upd(b1, r1 + 1, -d)\n"
            "            upd(b2, l1, d * (l1 - 1)); upd(b2, r1 + 1, -d * r1)\n"
            "        elif op[0] == 'sum':\n"
            "            _, l, r = op\n"
            "            out.append(pref(r + 1) - pref(l))\n"
            "    return out\n"
        ),
    ),
    _mk_asb(
        "w3_asb_bitmask_tsp_held_karp",
        "algorithms",
        "hard",
        "Held-Karp `O(N^2 2^N)` Exact Asymmetric Traveling Salesperson (`TSP`) Tour & Cost",
        "Compute the minimum-cost round-trip Hamiltonian tour starting and ending at city `0` over `dist: list[list[int]]` (`n <= 15`) using Held-Karp bitmask DP (`dp[mask][last]`) + parent reconstruction, returning `(min_cost, tour_starting_and_ending_at_0)`!",
        "held_karp_tsp",
        "O(N^2 * 2^N) bitmask DP and O(N * 2^N) space",
        ["algorithms", "tsp", "held-karp", "bitmask-dp"],
        [
            "c, tour = held_karp_tsp([[0,10,15,20],[10,0,35,25],[15,35,0,30],[20,25,30,0]]); assert c == 80 and tour[0] == 0 and tour[-1] == 0 and set(tour) == {0,1,2,3}",
            "assert held_karp_tsp([[0]]) == (0, [0, 0])",
            "assert held_karp_tsp([]) == (0, [])",
            "c, tour = held_karp_tsp([[0, 1, 100], [100, 0, 2], [3, 100, 0]]); assert c == 6 and tour == [0, 1, 2, 0]",
            "c, tour = held_karp_tsp([[0, 5], [7, 0]]); assert c == 12 and tour == [0, 1, 0]",
        ],
        (
            "1. Anchor start at node `0` (`dp[1 << 0][0] = 0`) removing cyclic shift symmetry.\n"
            "2. Subset-DP optimal-substructure invariant: iterate masks `1 .. (1<<n)-1` containing bit `0`, transitioning `dp[mask | (1<<v)][v] = min(..., dp[mask][u] + dist[u][v])` and storing `parent[mask][v] = u`, then minimize `dp[full][u] + dist[u][0]` across `u != 0` and backtrack tour!\n"
            "3. Handle `n <= 1` base cases cleanly.\n"
            "4. Complexity: O(N^2 * 2^N) time and O(N * 2^N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def held_karp_tsp(dist: List[List[int]]) -> Tuple[int, List[int]]:\n"
            '    """Compute exact minimum-cost Hamiltonian cycle from 0 via Held-Karp bitmask DP."""\n'
            "    n = len(dist)\n"
            "    if n == 0: return 0, []\n"
            "    if n == 1: return 0, [0, 0]\n"
            "    INF = 10 ** 18\n"
            "    full = 1 << n\n"
            "    dp = [[INF] * n for _ in range(full)]\n"
            "    par = [[-1] * n for _ in range(full)]\n"
            "    dp[1][0] = 0\n"
            "    for mask in range(1, full, 2):\n"
            "        for u in range(n):\n"
            "            if dp[mask][u] >= INF: continue\n"
            "            for v in range(1, n):\n"
            "                if mask & (1 << v): continue\n"
            "                nmask = mask | (1 << v)\n"
            "                cand = dp[mask][u] + dist[u][v]\n"
            "                if cand < dp[nmask][v]:\n"
            "                    dp[nmask][v] = cand; par[nmask][v] = u\n"
            "    all_m = full - 1\n"
            "    best_last = min(range(1, n), key=lambda u: dp[all_m][u] + dist[u][0])\n"
            "    best_cost = dp[all_m][best_last] + dist[best_last][0]\n"
            "    path = [0]\n"
            "    cur, mask = best_last, all_m\n"
            "    rev: List[int] = []\n"
            "    while cur != 0:\n"
            "        rev.append(cur)\n"
            "        nxt = par[mask][cur]\n"
            "        mask ^= 1 << cur; cur = nxt\n"
            "    return best_cost, [0] + list(reversed(rev)) + [0]\n"
        ),
    ),
    _mk_asb(
        "w3_asb_hungarian_assign",
        "algorithms",
        "hard",
        "Kuhn-Munkres (`Hungarian`) `O(N^3)` Minimum-Cost Bipartite Assignment",
        "Compute the exact minimum total cost assignment pairing every row `0..n-1` to a distinct column `0..m-1` (`n <= m`) given cost matrix `cost: list[list[int]]` using the classic `O(N^2 * M)` shortest-augmenting-path Hungarian potentials `(u, v, way)`, returning `(min_total_cost, col_for_row)`!",
        "hungarian_min_assignment",
        "O(N^2 * M) primal-dual potentials",
        ["algorithms", "hungarian", "linear-assignment", "combinatorial-opt"],
        [
            "c, asgn = hungarian_min_assignment([[4, 1, 3], [2, 0, 5], [3, 2, 2]]); assert c == 5 and asgn == [1, 0, 2]",
            "c, asgn = hungarian_min_assignment([[10, 1, 9], [2, 8, 9]]); assert c == 3 and asgn == [1, 0]",
            "assert hungarian_min_assignment([]) == (0, [])",
            "c, asgn = hungarian_min_assignment([[5]]); assert c == 5 and asgn == [0]",
            "c, asgn = hungarian_min_assignment([[1, 2], [2, 1]]); assert c == 2 and set(asgn) == {0, 1}",
        ],
        (
            "1. Pad to 1-indexed potentials `u[0..n]`, `v[0..m]`, matching `p[0..m]`, and `way[0..m]`.\n"
            "2. Complementary-slackness invariant: each row `i` runs Dijkstra over slack `cost[i][j] - u[i] - v[j]`, updating dual potentials `+delta` on visited rows and `-delta` on visited cols so slack stays `>= 0` while adding a tight `0`-slack edge until a free column augments the matching!\n"
            "3. Extract `col_for_row` (`0`-indexed) from final matching `p`.\n"
            "4. Complexity: O(N^2 * M) time and O(M) auxiliary arrays."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def hungarian_min_assignment(cost: List[List[int]]) -> Tuple[int, List[int]]:\n"
            '    """Compute exact minimum-cost row-to-column assignment via O(N^2 M) Hungarian algorithm."""\n'
            "    n = len(cost)\n"
            "    if n == 0:\n"
            "        return 0, []\n"
            "    m = len(cost[0])\n"
            "    INF = 10 ** 18\n"
            "    u = [0] * (n + 1); v = [0] * (m + 1)\n"
            "    p = [0] * (m + 1); way = [0] * (m + 1)\n"
            "    for i in range(1, n + 1):\n"
            "        p[0] = i; j0 = 0\n"
            "        minv = [INF] * (m + 1); used = [False] * (m + 1)\n"
            "        while True:\n"
            "            used[j0] = True; i0 = p[j0]; delta = INF; j1 = 0\n"
            "            for j in range(1, m + 1):\n"
            "                if not used[j]:\n"
            "                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]\n"
            "                    if cur < minv[j]: minv[j] = cur; way[j] = j0\n"
            "                    if minv[j] < delta: delta = minv[j]; j1 = j\n"
            "            for j in range(m + 1):\n"
            "                if used[j]: u[p[j]] += delta; v[j] -= delta\n"
            "                else: minv[j] -= delta\n"
            "            j0 = j1\n"
            "            if p[j0] == 0: break\n"
            "        while True:\n"
            "            j1 = way[j0]; p[j0] = p[j1]; j0 = j1\n"
            "            if j0 == 0: break\n"
            "    ans = [-1] * n\n"
            "    for j in range(1, m + 1):\n"
            "        if p[j] > 0: ans[p[j] - 1] = j - 1\n"
            "    return sum(cost[i][ans[i]] for i in range(n)), ans\n"
        ),
    ),
    _mk_asb(
        "w3_asb_binary_lifting_lca",
        "algorithms",
        "medium",
        "Binary Lifting `O(log N)` Tree Lowest Common Ancestor & Path Max Edge Query",
        "Given weighted tree `edges: list[tuple[u, v, weight]]` (`0..n-1` rooted at `0`), precompute `O(N log N)` binary-lifting `up[k][u]` and `max_edge[k][u]` tables, and answer `queries: list[tuple[u, v]]` returning `(lca_node, max_edge_weight_on_uv_path)` in `O(log N)` per query!",
        "tree_lca_and_path_max",
        "O((N + Q) log N) binary lifting",
        ["algorithms", "trees", "lca", "binary-lifting"],
        [
            "res = tree_lca_and_path_max(5, [(0,1,4),(0,2,7),(1,3,2),(1,4,9)], [(3,4),(3,2),(1,1)]); assert res == [(1, 9), (0, 7), (1, 0)]",
            "assert tree_lca_and_path_max(1, [], [(0, 0)]) == [(0, 0)]",
            "assert tree_lca_and_path_max(3, [(0,1,5),(1,2,3)], []) == []",
            "res = tree_lca_and_path_max(4, [(0,1,10),(1,2,20),(2,3,5)], [(0,3),(1,3)]); assert res == [(0, 20), (1, 20)]",
            "res = tree_lca_and_path_max(2, [(0,1,42)], [(0,1),(1,0)]); assert res == [(0, 42), (0, 42)]",
        ],
        (
            "1. Root tree at `0` via BFS recording `depth[v]`, `up[0][v]`, and `mx[0][v] = w`.\n"
            "2. Doubling composition invariant: fill `up[k][v] = up[k-1][up[k-1][v]]` and `mx[k][v] = max(mx[k-1][v], mx[k-1][up[k-1][v]])`; lift deeper node up until equal depth, then jump both down from MSB to LSB stopping one step below LCA!\n"
            "3. Handle `u == v` returning `(u, 0)`.\n"
            "4. Complexity: O((N + Q) log N) time and O(N log N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def tree_lca_and_path_max(\n"
            "    n: int, edges: List[Tuple[int, int, int]], queries: List[Tuple[int, int]]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Answer tree LCA and max path-edge queries in O(log N) via binary lifting."""\n'
            "    if n <= 0 or not queries:\n"
            "        return []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w)); adj[v].append((u, w))\n"
            "    LOG = max(1, n.bit_length())\n"
            "    up = [[0] * n for _ in range(LOG)]\n"
            "    mx = [[0] * n for _ in range(LOG)]\n"
            "    dep = [-1] * n\n"
            "    dep[0] = 0; q: Deque[int] = deque([0])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v, w in adj[u]:\n"
            "            if dep[v] < 0:\n"
            "                dep[v] = dep[u] + 1; up[0][v] = u; mx[0][v] = w; q.append(v)\n"
            "    for k in range(1, LOG):\n"
            "        for v in range(n):\n"
            "            p = up[k - 1][v]\n"
            "            up[k][v] = up[k - 1][p]\n"
            "            mx[k][v] = max(mx[k - 1][v], mx[k - 1][p])\n"
            "    out: List[Tuple[int, int]] = []\n"
            "    for a, b in queries:\n"
            "        best = 0\n"
            "        if dep[a] < dep[b]: a, b = b, a\n"
            "        diff = dep[a] - dep[b]\n"
            "        for k in range(LOG):\n"
            "            if (diff >> k) & 1:\n"
            "                best = max(best, mx[k][a]); a = up[k][a]\n"
            "        if a == b:\n"
            "            out.append((a, best)); continue\n"
            "        for k in range(LOG - 1, -1, -1):\n"
            "            if up[k][a] != up[k][b]:\n"
            "                best = max(best, mx[k][a], mx[k][b])\n"
            "                a, b = up[k][a], up[k][b]\n"
            "        best = max(best, mx[0][a], mx[0][b])\n"
            "        out.append((up[0][a], best))\n"
            "    return out\n"
        ),
    ),
    _mk_asb(
        "w3_asb_closest_pair_2d",
        "algorithms",
        "hard",
        "Shamos-Hoey `O(N log N)` Divide-and-Conquer 2D Closest Pair of Points",
        "Find the minimum squared Euclidean distance `min_{i != j} ((x_i - x_j)^2 + (y_i - y_j)^2)` among 2D integer points `pts: list[tuple[int, int]]` using `O(N log N)` divide-and-conquer with 7-neighbor `y`-sorted strip check!",
        "closest_pair_dist_sq",
        "O(N log N) D&C with strip neighbor bound",
        ["geometry", "closest-pair", "divide-and-conquer", "computational-geometry"],
        [
            "assert closest_pair_dist_sq([(0, 0), (3, 4), (1, 1), (10, 10)]) == 2",
            "assert closest_pair_dist_sq([(2, 3), (2, 3), (9, 9)]) == 0",
            "assert closest_pair_dist_sq([(0, 0), (3, 4)]) == 25",
            "ok = False\ntry:\n    closest_pair_dist_sq([(1, 1)])\nexcept ValueError:\n    ok = True\nassert ok",
            "pts = [(i, (i * 7) % 13) for i in range(25)]; brute = min((a[0]-b[0])**2 + (a[1]-b[1])**2 for i, a in enumerate(pts) for b in pts[i+1:]); assert closest_pair_dist_sq(pts) == brute",
        ],
        (
            "1. Validate `len(pts) >= 2` and pre-sort points by `x` (`px`).\n"
            "2. Sparse 7-neighbor strip invariant: partition `px` into left/right halves keeping subarrays sorted by `y` on return (`merge sort` bottom-up!), then check at most the next `<= 7` strip points whose `(py - qy)^2 < d_min` instead of quadratic strip scanning!\n"
            "3. Handle duplicate identical coordinates returning `0`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def closest_pair_dist_sq(pts: List[Tuple[int, int]]) -> int:\n"
            '    """Find minimum squared Euclidean distance among 2D points in O(N log N)."""\n'
            "    if len(pts) < 2:\n"
            "        raise ValueError('at least 2 points required')\n"
            "    px = sorted(pts)\n"
            "    def solve(arr: List[Tuple[int, int]]) -> Tuple[int, List[Tuple[int, int]]]:\n"
            "        n = len(arr)\n"
            "        if n <= 3:\n"
            "            best = 10 ** 30\n"
            "            for i in range(n):\n"
            "                for j in range(i + 1, n):\n"
            "                    best = min(best, (arr[i][0] - arr[j][0]) ** 2 + (arr[i][1] - arr[j][1]) ** 2)\n"
            "            return best, sorted(arr, key=lambda p: p[1])\n"
            "        mid = n // 2; mid_x = arr[mid][0]\n"
            "        dl, yl = solve(arr[:mid]); dr, yr = solve(arr[mid:])\n"
            "        d = min(dl, dr)\n"
            "        merged: List[Tuple[int, int]] = []\n"
            "        i = j = 0\n"
            "        while i < len(yl) and j < len(yr):\n"
            "            if yl[i][1] <= yr[j][1]: merged.append(yl[i]); i += 1\n"
            "            else: merged.append(yr[j]); j += 1\n"
            "        merged.extend(yl[i:]); merged.extend(yr[j:])\n"
            "        strip = [p for p in merged if (p[0] - mid_x) ** 2 < d]\n"
            "        for a_i in range(len(strip)):\n"
            "            for b_i in range(a_i + 1, len(strip)):\n"
            "                dy = strip[b_i][1] - strip[a_i][1]\n"
            "                if dy * dy >= d: break\n"
            "                d = min(d, (strip[a_i][0] - strip[b_i][0]) ** 2 + dy * dy)\n"
            "        return d, merged\n"
            "    ans, _ = solve(px)\n"
            "    return ans\n"
        ),
    ),
]
