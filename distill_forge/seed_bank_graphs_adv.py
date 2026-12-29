"""Curated hard Advanced Graph, Network Flow & Tree Decomposition seeds (27 problems)."""

from __future__ import annotations

from typing import Any

GRAPHS_ADV_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "graph_min_cost_max_flow",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Successive Shortest Path Min-Cost Max-Flow (SPFA + Residual Graph)",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed edges `(u, v, cap, cost)` (`cap >= 0`, `cost` may be negative "
            "with no initial negative cycles), `source`, and `sink`, return `(max_flow, min_total_cost)`."
        ),
        "entrypoint": "min_cost_max_flow",
        "reference_complexity": "O(F * E * V) worst-case, fast in practice",
        "tags": ["graph", "mcmf", "network-flow", "shortest-path"],
        "tests": [
            "assert min_cost_max_flow(4, [(0,1,2,1),(0,2,1,5),(1,2,1,1),(1,3,1,4),(2,3,2,1)], 0, 3) == (3, 14)",
            "assert min_cost_max_flow(3, [(0,1,5,2)], 0, 2) == (0, 0)",
            "assert min_cost_max_flow(2, [(0,1,3,10),(0,1,2,1)], 0, 1) == (5, 32)",
            "assert min_cost_max_flow(1, [], 0, 0) == (0, 0)",
        ],
        "reasoning": (
            "1. Build residual adjacency list where each forward edge `[v, rev, cap, cost]` pairs with reverse edge "
            "`[u, fwd_idx, 0, -cost]`.\n"
            "2. Successive Shortest Path finds the minimum-cost augmenting path from `source` to `sink` using SPFA "
            "(handling negative residual reverse costs cleanly!), computes bottleneck flow `bn`, and augments along parent links.\n"
            "3. Stop when `sink` is unreachable in the residual graph.\n"
            "4. Complexity: Polynomial in flow units / edges."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def min_cost_max_flow(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int, int]],\n"
            "    source: int,\n"
            "    sink: int,\n"
            ") -> Tuple[int, int]:\n"
            '    """Compute (max_flow, min_cost) via Successive Shortest Path SPFA."""\n'
            "    if source == sink or n <= 1:\n"
            "        return (0, 0)\n"
            "    adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, cap, cost in edges:\n"
            "        if cap <= 0:\n"
            "            continue\n"
            "        fwd = [v, len(adj[v]), cap, cost]\n"
            "        bwd = [u, len(adj[u]), 0, -cost]\n"
            "        adj[u].append(fwd)\n"
            "        adj[v].append(bwd)\n\n"
            "    inf = 10**18\n"
            "    total_flow = 0\n"
            "    total_cost = 0\n"
            "    while True:\n"
            "        dist = [inf] * n\n"
            "        pv = [-1] * n\n"
            "        pe = [-1] * n\n"
            "        in_q = [False] * n\n"
            "        dist[source] = 0\n"
            "        q: Deque[int] = deque([source])\n"
            "        in_q[source] = True\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            in_q[u] = False\n"
            "            du = dist[u]\n"
            "            for ei, (v, _rev, cap, cost) in enumerate(adj[u]):\n"
            "                if cap > 0 and du + cost < dist[v]:\n"
            "                    dist[v] = du + cost\n"
            "                    pv[v] = u\n"
            "                    pe[v] = ei\n"
            "                    if not in_q[v]:\n"
            "                        q.append(v)\n"
            "                        in_q[v] = True\n"
            "        if dist[sink] == inf:\n"
            "            break\n"
            "        bn = inf\n"
            "        cur = sink\n"
            "        while cur != source:\n"
            "            u = pv[cur]\n"
            "            cap = adj[u][pe[cur]][2]\n"
            "            if cap < bn:\n"
            "                bn = cap\n"
            "            cur = u\n"
            "        total_flow += bn\n"
            "        total_cost += bn * dist[sink]\n"
            "        cur = sink\n"
            "        while cur != source:\n"
            "            u = pv[cur]\n"
            "            e = adj[u][pe[cur]]\n"
            "            e[2] -= bn\n"
            "            adj[cur][e[1]][2] += bn\n"
            "            cur = u\n"
            "    return (total_flow, total_cost)\n"
        ),
    },
    {
        "task_id": "graph_stoer_wagner_min_cut",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Global Minimum Cut via Stoer-Wagner Algorithm",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and undirected non-negative weighted edges `[(u, v, w), ...]`, "
            "return the minimum total weight of a global cut partitioning the graph into two non-empty subsets."
        ),
        "entrypoint": "stoer_wagner_min_cut",
        "reference_complexity": "O(V^3) time, O(V^2) space",
        "tags": ["graph", "min-cut", "stoer-wagner"],
        "tests": [
            "assert stoer_wagner_min_cut(4, [(0,1,2),(1,2,3),(2,3,4),(3,0,2),(0,2,2)]) == 5",
            "assert stoer_wagner_min_cut(4, [(0,1,10),(2,3,10)]) == 0",
            "assert stoer_wagner_min_cut(2, [(0,1,7)]) == 7",
            "assert stoer_wagner_min_cut(3, [(0,1,5),(0,1,3),(1,2,10)]) == 8",
        ],
        "reasoning": (
            "1. Unlike s-t min-cut, global min-cut finds the minimum cut over ALL pairs `(s, t)` without running V max-flows.\n"
            "2. Stoer-Wagner runs `n - 1` Maximum Adjacency Search phases: greedily add the unvisited vertex with "
            "maximum total edge weight into the growing set `A`. The last two vertices `(s, t)` yield an s-t min-cut "
            "equal to `t`'s cut-of-the-phase weight!\n"
            "3. Merge `t` into `s` (summing parallel edge weights) and repeat until 1 supernode remains.\n"
            "4. Edge cases: disconnected graph -> 0, parallel edges summed, `n == 2`.\n"
            "5. Complexity: O(V^3) time and O(V^2) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def stoer_wagner_min_cut(n: int, edges: List[Tuple[int, int, int]]) -> int:\n"
            '    """Compute global minimum cut weight of an undirected graph via Stoer-Wagner."""\n'
            "    if n <= 1:\n"
            "        return 0\n"
            "    w = [[0] * n for _ in range(n)]\n"
            "    for u, v, wt in edges:\n"
            "        if u != v:\n"
            "            w[u][v] += wt\n"
            "            w[v][u] += wt\n\n"
            "    nodes = list(range(n))\n"
            "    best = 10**30\n"
            "    while len(nodes) > 1:\n"
            "        m = len(nodes)\n"
            "        used = [False] * m\n"
            "        conn = [0] * m\n"
            "        prev = 0\n"
            "        last = 0\n"
            "        for step in range(m):\n"
            "            pick = -1\n"
            "            for i in range(m):\n"
            "                if not used[i] and (pick == -1 or conn[i] > conn[pick]):\n"
            "                    pick = i\n"
            "            used[pick] = True\n"
            "            if step == m - 1:\n"
            "                if conn[pick] < best:\n"
            "                    best = conn[pick]\n"
            "                u_keep = nodes[prev]\n"
            "                v_drop = nodes[pick]\n"
            "                for x in nodes:\n"
            "                    if x != u_keep and x != v_drop:\n"
            "                        w[u_keep][x] += w[v_drop][x]\n"
            "                        w[x][u_keep] += w[x][v_drop]\n"
            "                nodes.pop(pick)\n"
            "            else:\n"
            "                prev = pick\n"
            "                last = nodes[pick]\n"
            "                for i in range(m):\n"
            "                    if not used[i]:\n"
            "                        conn[i] += w[last][nodes[i]]\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "graph_hungarian_assignment",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Hungarian Algorithm (Kuhn-Munkres) Minimum Cost Bipartite Assignment",
        "prompt": (
            "Given an `n x m` integer cost matrix (`n <= m`) where `cost[i][j]` is the cost of assigning worker `i` "
            "to job `j`, return `(min_total_cost, assignment)` where `assignment[i]` is the distinct job assigned to worker `i`."
        ),
        "entrypoint": "hungarian_min_cost",
        "reference_complexity": "O(n^2 * m) time, O(n + m) space",
        "tags": ["graph", "bipartite", "hungarian", "optimization"],
        "tests": [
            "c, asgn = hungarian_min_cost([[4, 1, 3], [2, 0, 5], [3, 2, 2]]); assert c == 5 and len(set(asgn)) == 3 and sum([4,1,3][asgn[0]] if False else [[4,1,3],[2,0,5],[3,2,2]][i][asgn[i]] for i in range(3)) == 5",
            "c, asgn = hungarian_min_cost([[10, 19, 8, 15], [10, 18, 7, 17], [13, 16, 9, 14]]); assert len(set(asgn)) == 3 and c == 31",
            "assert hungarian_min_cost([]) == (0, [])",
        ],
        "reasoning": (
            "1. Use the classic 1-indexed O(n^2 * m) shortest-augmenting-path Hungarian implementation with Johnson "
            "potentials `u[0..n]`, `v[0..m]`, matching array `p[0..m]`, and predecessor `way[0..m]`.\n"
            "2. For each worker `i = 1..n`, maintain minimum reduced cost `minv[j]` from the alternating tree to "
            "column `j`; step to the tightest unused column `j1`, update potentials `u, v, minv` by `delta`, and "
            "stop when hitting an unmatched column `j0 == 0`.\n"
            "3. Trace `way` backward to flip matched edges in O(m).\n"
            "4. Works for rectangular `n <= m` matrices and negative/zero costs.\n"
            "5. Complexity: O(n^2 * m) time and O(n + m) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def hungarian_min_cost(cost: List[List[int]]) -> Tuple[int, List[int]]:\n"
            '    """Solve rectangular (n <= m) minimum-cost assignment via Hungarian algorithm."""\n'
            "    n = len(cost)\n"
            "    if n == 0:\n"
            "        return (0, [])\n"
            "    m = len(cost[0])\n"
            "    inf = 10**18\n"
            "    u = [0] * (n + 1)\n"
            "    v = [0] * (m + 1)\n"
            "    p = [0] * (m + 1)\n"
            "    way = [0] * (m + 1)\n\n"
            "    for i in range(1, n + 1):\n"
            "        p[0] = i\n"
            "        j0 = 0\n"
            "        minv = [inf] * (m + 1)\n"
            "        used = [False] * (m + 1)\n"
            "        while True:\n"
            "            used[j0] = True\n"
            "            i0 = p[j0]\n"
            "            delta = inf\n"
            "            j1 = 0\n"
            "            for j in range(1, m + 1):\n"
            "                if not used[j]:\n"
            "                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]\n"
            "                    if cur < minv[j]:\n"
            "                        minv[j] = cur\n"
            "                        way[j] = j0\n"
            "                    if minv[j] < delta:\n"
            "                        delta = minv[j]\n"
            "                        j1 = j\n"
            "            for j in range(m + 1):\n"
            "                if used[j]:\n"
            "                    u[p[j]] += delta\n"
            "                    v[j] -= delta\n"
            "                else:\n"
            "                    minv[j] -= delta\n"
            "            j0 = j1\n"
            "            if p[j0] == 0:\n"
            "                break\n"
            "        while True:\n"
            "            j1 = way[j0]\n"
            "            p[j0] = p[j1]\n"
            "            j0 = j1\n"
            "            if j0 == 0:\n"
            "                break\n\n"
            "    ans = [-1] * n\n"
            "    for j in range(1, m + 1):\n"
            "        if p[j] > 0:\n"
            "            ans[p[j] - 1] = j - 1\n"
            "    total = sum(cost[i][ans[i]] for i in range(n))\n"
            "    return (total, ans)\n"
        ),
    },
    {
        "task_id": "graph_tarjan_articulation_points",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Articulation Points (Cut Vertices) via Tarjan DFS",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and undirected edges `[(u, v), ...]`, return a sorted list of all "
            "articulation points (vertices whose removal increases the number of connected components)."
        ),
        "entrypoint": "find_articulation_points",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["graph", "tarjan", "articulation-points", "dfs"],
        "tests": [
            "assert find_articulation_points(5, [(1,0),(0,2),(2,1),(0,3),(3,4)]) == [0, 3]",
            "assert find_articulation_points(4, [(0,1),(1,2),(2,3)]) == [1, 2]",
            "assert find_articulation_points(3, [(0,1),(1,2),(2,0)]) == []",
            "assert find_articulation_points(4, [(0,1),(0,2),(0,3)]) == [0]",
        ],
        "reasoning": (
            "1. A vertex `u` is an articulation point iff:\n"
            "   - `u` is the DFS root and has `>= 2` independent DFS children, OR\n"
            "   - `u` is NOT the root and has some child `v` with `low[v] >= tin[u]`.\n"
            "2. Run DFS across all components so disconnected graphs work cleanly.\n"
            "3. Deduplicate via a boolean array and return sorted indices.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def find_articulation_points(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Find all cut vertices in an undirected graph via Tarjan DFS."""\n'
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        if u != v:\n"
            "            adj[u].append(v)\n"
            "            adj[v].append(u)\n\n"
            "    tin = [-1] * n\n"
            "    low = [0] * n\n"
            "    is_ap = [False] * n\n"
            "    timer = 0\n\n"
            "    def dfs(u: int, parent: int) -> None:\n"
            "        nonlocal timer\n"
            "        tin[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        children = 0\n"
            "        for v in adj[u]:\n"
            "            if v == parent:\n"
            "                continue\n"
            "            if tin[v] != -1:\n"
            "                if tin[v] < low[u]:\n"
            "                    low[u] = tin[v]\n"
            "            else:\n"
            "                children += 1\n"
            "                dfs(v, u)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "                if parent != -1 and low[v] >= tin[u]:\n"
            "                    is_ap[u] = True\n"
            "        if parent == -1 and children > 1:\n"
            "            is_ap[u] = True\n\n"
            "    for i in range(n):\n"
            "        if tin[i] == -1:\n"
            "            dfs(i, -1)\n"
            "    return [i for i, flag in enumerate(is_ap) if flag]\n"
        ),
    },
    {
        "task_id": "graph_johnson_all_pairs",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Sparse All-Pairs Shortest Paths via Johnson's Reweighting Algorithm",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and directed weighted edges `(u, v, w)` (negative weights allowed, "
            "no negative cycles), return an `n x n` matrix of shortest distances (`None` if unreachable), using "
            "Johnson's Bellman-Ford potential reweighting + `n` Dijkstra runs."
        ),
        "entrypoint": "johnson_all_pairs",
        "reference_complexity": "O(V * E + V * (V + E) log V) time, O(V^2) output space",
        "tags": ["graph", "johnson", "dijkstra", "bellman-ford"],
        "tests": [
            "assert johnson_all_pairs(4, [(0,1,-2),(1,2,-1),(2,0,4),(2,3,2),(3,0,2)]) == [[0,-2,-3,-1],[3,0,-1,1],[4,2,0,2],[2,0,-1,0]]",
            "assert johnson_all_pairs(3, [(0,1,5)]) == [[0,5,None],[None,0,None],[None,None,0]]",
            "assert johnson_all_pairs(1, []) == [[0]]",
        ],
        "reasoning": (
            "1. On sparse graphs (`E << V^2`), Johnson's algorithm beats Floyd-Warshall O(V^3) by running Bellman-Ford "
            "once from a virtual super-source `n` (with 0-weight edges to `0..n-1`) to compute potentials `h[0..n-1]`.\n"
            "2. Reweight every edge: `w'(u, v) = w(u, v) + h[u] - h[v] >= 0` (guaranteed non-negative by shortest-path "
            "triangle inequality!).\n"
            "3. Run Dijkstra from every `s = 0..n-1` on non-negative weights `w'`, then recover true distance "
            "`d(s, t) = d'(s, t) - h[s] + h[t]`.\n"
            "4. Complexity: O(V * E log V) time."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def johnson_all_pairs(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            ") -> List[List[Optional[int]]]:\n"
            '    """Compute all-pairs shortest paths via Johnson potential reweighting."""\n'
            "    if n == 0:\n"
            "        return []\n"
            "    h = [0] * n\n"
            "    for step in range(n):\n"
            "        updated = False\n"
            "        for u, v, w in edges:\n"
            "            if h[u] + w < h[v]:\n"
            "                if step == n - 1:\n"
            "                    raise ValueError('Negative cycle detected')\n"
            "                h[v] = h[u] + w\n"
            "                updated = True\n"
            "        if not updated:\n"
            "            break\n\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w + h[u] - h[v]))\n\n"
            "    inf = 10**30\n"
            "    out: List[List[Optional[int]]] = []\n"
            "    for s in range(n):\n"
            "        dist = [inf] * n\n"
            "        dist[s] = 0\n"
            "        heap: List[Tuple[int, int]] = [(0, s)]\n"
            "        while heap:\n"
            "            d, u = heapq.heappop(heap)\n"
            "            if d > dist[u]:\n"
            "                continue\n"
            "            for v, rw in adj[u]:\n"
            "                nd = d + rw\n"
            "                if nd < dist[v]:\n"
            "                    dist[v] = nd\n"
            "                    heapq.heappush(heap, (nd, v))\n"
            "        row: List[Optional[int]] = [\n"
            "            None if dist[t] == inf else (dist[t] - h[s] + h[t]) for t in range(n)\n"
            "        ]\n"
            "        out.append(row)\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "graph_undirected_euler_circuit",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Undirected Eulerian Circuit Reconstruction (Hierholzer with Edge IDs)",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and undirected edges `[(u, v), ...]` (which may have parallel edges "
            "or self-loops), return a valid Eulerian circuit starting and ending at `0` using every edge once, "
            "or `None` if no Eulerian circuit exists across the active edges."
        ),
        "entrypoint": "undirected_euler_circuit",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["graph", "eulerian-circuit", "hierholzer"],
        "tests": [
            "c = undirected_euler_circuit(3, [(0,1),(1,2),(2,0)]); assert c is not None and len(c) == 4 and c[0] == c[-1] == 0",
            "c = undirected_euler_circuit(4, [(0,1),(1,2),(2,0),(0,3),(3,0)]); assert c is not None and len(c) == 6 and c[0] == c[-1] == 0",
            "assert undirected_euler_circuit(3, [(0,1),(1,2)]) is None",
            "assert undirected_euler_circuit(2, []) == [0]",
        ],
        "reasoning": (
            "1. An undirected graph has an Eulerian circuit iff every vertex has even degree and all non-zero-degree "
            "edges lie in a single connected component containing vertex `0`.\n"
            "2. Use `used = [False] * E` edge flags and an index pointer `ptr[u]` per vertex so each undirected "
            "edge is marked consumed in O(1) when popped.\n"
            "3. Verify `len(circuit) == len(edges) + 1` to catch disconnected edge components cleanly.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        "code": (
            "from typing import List, Optional, Tuple\n\n\n"
            "def undirected_euler_circuit(n: int, edges: List[Tuple[int, int]]) -> Optional[List[int]]:\n"
            '    """Find an undirected Eulerian circuit starting/ending at 0, or None."""\n'
            "    if not edges:\n"
            "        return [0] if n > 0 else []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    deg = [0] * n\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        adj[u].append((v, eid))\n"
            "        adj[v].append((u, eid))\n"
            "        deg[u] += 1\n"
            "        deg[v] += 1\n"
            "    if any(d % 2 == 1 for d in deg) or deg[0] == 0:\n"
            "        return None\n\n"
            "    used = [False] * len(edges)\n"
            "    ptr = [0] * n\n"
            "    stack = [0]\n"
            "    circuit: List[int] = []\n"
            "    while stack:\n"
            "        u = stack[-1]\n"
            "        while ptr[u] < len(adj[u]) and used[adj[u][ptr[u]][1]]:\n"
            "            ptr[u] += 1\n"
            "        if ptr[u] < len(adj[u]):\n"
            "            v, eid = adj[u][ptr[u]]\n"
            "            ptr[u] += 1\n"
            "            used[eid] = True\n"
            "            stack.append(v)\n"
            "        else:\n"
            "            circuit.append(stack.pop())\n"
            "    if len(circuit) != len(edges) + 1:\n"
            "        return None\n"
            "    circuit.reverse()\n"
            "    return circuit\n"
        ),
    },
    {
        "task_id": "tree_euler_tour_subtree_sum",
        "category": "trees",
        "difficulty": "medium",
        "title": "Euler Tour Flattening + Fenwick Tree for Subtree Point-Update & Sum Queries",
        "prompt": (
            "Implement `SubtreeSumTree(values: list[int], edges: list[tuple[int, int]], root: int = 0)` "
            "supporting:\n"
            "- `add(node: int, delta: int) -> None`: add `delta` to `values[node]`\n"
            "- `subtree_sum(node: int) -> int`: return sum of `values` across `node`'s entire subtree in O(log n) time."
        ),
        "entrypoint": "SubtreeSumTree",
        "reference_complexity": "O(n) build, O(log n) update & subtree query, O(n) space",
        "tags": ["tree", "euler-tour", "fenwick-tree", "subtree-query"],
        "tests": [
            "t = SubtreeSumTree([10, 20, 30, 40, 50], [(0,1),(0,2),(1,3),(1,4)]); assert t.subtree_sum(0) == 150 and t.subtree_sum(1) == 110; t.add(3, 5); assert t.subtree_sum(1) == 115 and t.subtree_sum(2) == 30",
            "t = SubtreeSumTree([7], []); assert t.subtree_sum(0) == 7; t.add(0, -3); assert t.subtree_sum(0) == 4",
        ],
        "reasoning": (
            "1. An iterative DFS Euler Tour assigns entry/exit timestamps `tin[u]` and `tout[u]` so every subtree "
            "maps to a contiguous range `[tin[u], tout[u]]` in a flat array.\n"
            "2. Build a 1-indexed Fenwick Tree over `[0..n-1]` initialized in O(n) with `values` ordered by `tin`.\n"
            "3. `add(node, delta)` updates `tin[node]` in O(log n); `subtree_sum(node)` queries `prefix(tout) - prefix(tin - 1)` in O(log n).\n"
            "4. Complexity: O(n) build, O(log n) update/query."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "class SubtreeSumTree:\n"
            '    """Euler-tour flattened tree with Fenwick tree for O(log n) subtree updates & sums."""\n\n'
            "    def __init__(self, values: List[int], edges: List[Tuple[int, int]], root: int = 0) -> None:\n"
            "        n = len(values)\n"
            "        self._n = n\n"
            "        adj: List[List[int]] = [[] for _ in range(n)]\n"
            "        for u, v in edges:\n"
            "            adj[u].append(v)\n"
            "            adj[v].append(u)\n\n"
            "        self._tin = [0] * n\n"
            "        self._tout = [0] * n\n"
            "        flat = [0] * n\n"
            "        timer = 0\n"
            "        stack: List[Tuple[int, int, int]] = [(root, -1, 0)]\n"
            "        while stack:\n"
            "            u, p, state = stack.pop()\n"
            "            if state == 0:\n"
            "                self._tin[u] = timer\n"
            "                flat[timer] = values[u]\n"
            "                timer += 1\n"
            "                stack.append((u, p, 1))\n"
            "                for v in adj[u]:\n"
            "                    if v != p:\n"
            "                        stack.append((v, u, 0))\n"
            "            else:\n"
            "                self._tout[u] = timer - 1\n\n"
            "        self._bit = [0] + flat\n"
            "        for i in range(1, n + 1):\n"
            "            p = i + (i & -i)\n"
            "            if p <= n:\n"
            "                self._bit[p] += self._bit[i]\n\n"
            "    def add(self, node: int, delta: int) -> None:\n"
            "        i = self._tin[node] + 1\n"
            "        while i <= self._n:\n"
            "            self._bit[i] += delta\n"
            "            i += i & -i\n\n"
            "    def _prefix(self, idx: int) -> int:\n"
            "        s = 0\n"
            "        i = idx + 1\n"
            "        while i > 0:\n"
            "            s += self._bit[i]\n"
            "            i -= i & -i\n"
            "        return s\n\n"
            "    def subtree_sum(self, node: int) -> int:\n"
            "        return self._prefix(self._tout[node]) - (self._prefix(self._tin[node] - 1) if self._tin[node] > 0 else 0)\n"
        ),
    },
    {
        "task_id": "graph_kosaraju_two_pass",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Iterative Kosaraju Strongly Connected Components",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and directed edges `[(u, v), ...]`, return all strongly connected "
            "components as sorted vertex lists (sorted by smallest vertex in each SCC), using iterative DFS to "
            "avoid recursion limits."
        ),
        "entrypoint": "kosaraju_scc",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["graph", "kosaraju", "scc", "iterative-dfs"],
        "tests": [
            "assert kosaraju_scc(5, [(1,0),(0,2),(2,1),(0,3),(3,4)]) == [[0, 1, 2], [3], [4]]",
            "assert kosaraju_scc(3, [(0,1),(1,2)]) == [[0], [1], [2]]",
            "assert kosaraju_scc(0, []) == []",
        ],
        "reasoning": (
            "1. Pass 1: run iterative post-order DFS on `G` pushing vertices onto `order` as they finish.\n"
            "2. Pass 2: pop from `order` (decreasing finish time) and run BFS/DFS on reversed graph `G^T`; each "
            "unvisited root collects one exact SCC.\n"
            "3. Fully iterative stacks eliminate Python's 1000-frame recursion limit.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def kosaraju_scc(n: int, edges: List[Tuple[int, int]]) -> List[List[int]]:\n"
            '    """Return sorted SCC lists via iterative two-pass Kosaraju algorithm."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    radj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        radj[v].append(u)\n\n"
            "    vis = [False] * n\n"
            "    order: List[int] = []\n"
            "    for i in range(n):\n"
            "        if vis[i]:\n"
            "            continue\n"
            "        stack: List[Tuple[int, int]] = [(i, 0)]\n"
            "        vis[i] = True\n"
            "        while stack:\n"
            "            u, idx = stack[-1]\n"
            "            if idx < len(adj[u]):\n"
            "                stack[-1] = (u, idx + 1)\n"
            "                v = adj[u][idx]\n"
            "                if not vis[v]:\n"
            "                    vis[v] = True\n"
            "                    stack.append((v, 0))\n"
            "            else:\n"
            "                stack.pop()\n"
            "                order.append(u)\n\n"
            "    vis2 = [False] * n\n"
            "    sccs: List[List[int]] = []\n"
            "    for root in reversed(order):\n"
            "        if vis2[root]:\n"
            "            continue\n"
            "        comp: List[int] = []\n"
            "        dfs = [root]\n"
            "        vis2[root] = True\n"
            "        while dfs:\n"
            "            u = dfs.pop()\n"
            "            comp.append(u)\n"
            "            for v in radj[u]:\n"
            "                if not vis2[v]:\n"
            "                    vis2[v] = True\n"
            "                    dfs.append(v)\n"
            "        comp.sort()\n"
            "        sccs.append(comp)\n"
            "    sccs.sort(key=lambda c: c[0])\n"
            "    return sccs\n"
        ),
    },
    {
        "task_id": "graph_dag_longest_path",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Longest Weighted Path in a DAG",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and weighted directed edges `[(u, v, w), ...]` forming a DAG "
            "(weights may be negative or positive), return `(max_total_weight, path)` across ANY pair of vertices "
            "in the DAG (a single vertex with 0 edges has path weight `0`)."
        ),
        "entrypoint": "dag_longest_path",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["graph", "dag", "dp", "toposort"],
        "tests": [
            "w, p = dag_longest_path(5, [(0,1,3),(1,2,4),(0,3,2),(3,2,6),(2,4,1)]); assert w == 9 and p == [0, 3, 2, 4]",
            "w, p = dag_longest_path(3, [(0,1,-5),(1,2,-2)]); assert w == 0 and len(p) == 1",
            "assert dag_longest_path(1, []) == (0, [0])",
        ],
        "reasoning": (
            "1. In a DAG, longest path is solvable in linear O(V + E) time via topological DP.\n"
            "2. Initialize `dp[u] = 0` and `pred[u] = -1` for every vertex (so any node can start a new path of weight 0!).\n"
            "3. In topological order, relax `dp[v] = max(dp[v], dp[u] + w)` and record `pred[v] = u`.\n"
            "4. Backtrack from `argmax(dp)` to reconstruct the exact longest path.\n"
            "5. Complexity: O(V + E) time and space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def dag_longest_path(n: int, edges: List[Tuple[int, int, int]]) -> Tuple[int, List[int]]:\n"
            '    """Return (max_weight, node_path) of longest weighted path in a DAG."""\n'
            "    if n <= 0:\n"
            "        return (0, [])\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    indeg = [0] * n\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "        indeg[v] += 1\n\n"
            "    q: Deque[int] = deque(i for i in range(n) if indeg[i] == 0)\n"
            "    dp = [0] * n\n"
            "    pred = [-1] * n\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v, w in adj[u]:\n"
            "            cand = dp[u] + w\n"
            "            if cand > dp[v]:\n"
            "                dp[v] = cand\n"
            "                pred[v] = u\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                q.append(v)\n\n"
            "    end = max(range(n), key=lambda i: dp[i])\n"
            "    path: List[int] = []\n"
            "    cur = end\n"
            "    while cur != -1:\n"
            "        path.append(cur)\n"
            "        cur = pred[cur]\n"
            "    path.reverse()\n"
            "    return (dp[end], path)\n"
        ),
    },
    {
        "task_id": "graph_count_shortest_paths",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Count Distinct Shortest Paths Modulo 10^9 + 7",
        "prompt": (
            "Given `n` vertices (`0..n-1`), undirected positive-weighted edges `[(u, v, w), ...]`, `start`, "
            "and `target`, return `(min_distance, num_ways_mod)` modulo `10**9 + 7` (returning `(-1, 0)` if unreachable)."
        ),
        "entrypoint": "count_shortest_paths",
        "reference_complexity": "O((V + E) log V) time, O(V + E) space",
        "tags": ["graph", "dijkstra", "counting", "dp"],
        "tests": [
            "assert count_shortest_paths(7, [(0,6,7),(0,1,2),(1,2,3),(1,3,3),(6,3,3),(3,5,1),(6,5,1),(2,5,1),(0,4,5),(4,6,2)], 0, 6) == (7, 4)",
            "assert count_shortest_paths(3, [(0,1,2)], 0, 2) == (-1, 0)",
            "assert count_shortest_paths(2, [(0,1,3)], 0, 0) == (0, 1)",
        ],
        "reasoning": (
            "1. Augment Dijkstra with `ways = [0] * n` (`ways[start] = 1`).\n"
            "2. When relaxing `(u, v, w)`: if `d + w < dist[v]`, set `dist[v] = d + w` and `ways[v] = ways[u]`; "
            "if `d + w == dist[v]`, add `ways[v] = (ways[v] + ways[u]) % MOD`.\n"
            "3. Positive edge weights guarantee `ways[u]` is completely finalized before `u` relaxes neighbors.\n"
            "4. Complexity: O((V + E) log V) time and O(V + E) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def count_shortest_paths(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    start: int,\n"
            "    target: int,\n"
            ") -> Tuple[int, int]:\n"
            '    """Return (shortest_distance, way_count % 1e9+7) in a positive-weighted graph."""\n'
            "    mod = 1_000_000_007\n"
            "    if start == target:\n"
            "        return (0, 1)\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "        adj[v].append((u, w))\n\n"
            "    inf = 10**30\n"
            "    dist = [inf] * n\n"
            "    ways = [0] * n\n"
            "    dist[start] = 0\n"
            "    ways[start] = 1\n"
            "    heap: List[Tuple[int, int]] = [(0, start)]\n\n"
            "    while heap:\n"
            "        d, u = heapq.heappop(heap)\n"
            "        if d > dist[u]:\n"
            "            continue\n"
            "        for v, w in adj[u]:\n"
            "            nd = d + w\n"
            "            if nd < dist[v]:\n"
            "                dist[v] = nd\n"
            "                ways[v] = ways[u]\n"
            "                heapq.heappush(heap, (nd, v))\n"
            "            elif nd == dist[v]:\n"
            "                ways[v] = (ways[v] + ways[u]) % mod\n\n"
            "    if dist[target] == inf:\n"
            "        return (-1, 0)\n"
            "    return (dist[target], ways[target])\n"
        ),
    },
    {
        "task_id": "graph_second_best_mst",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Strict Second-Best Minimum Spanning Tree Weight",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and undirected weighted edges `[(u, v, w), ...]`, return the minimum "
            "spanning tree weight STRICTLY GREATER than the MST weight (or `None` if no spanning tree or no "
            "strictly heavier spanning tree exists)."
        ),
        "entrypoint": "second_best_mst_cost",
        "reference_complexity": "O(E log E + V log V) via Kruskal + Binary Lifting, or O(E log V)",
        "tags": ["graph", "mst", "binary-lifting", "lca"],
        "tests": [
            "assert second_best_mst_cost(4, [(0,1,1),(1,2,2),(2,3,3),(0,2,4),(1,3,5)]) == 8",
            "assert second_best_mst_cost(3, [(0,1,5),(1,2,5),(0,2,5)]) is None",
            "assert second_best_mst_cost(3, [(0,1,1),(1,2,2)]) is None",
        ],
        "reasoning": (
            "1. Build the MST using Kruskal (`mst_cost`). Any second-best MST differs from an MST by swapping 1 "
            "non-MST edge `(u, v, w)` with the heaviest edge on the unique MST path `u..v`.\n"
            "2. To enforce STRICT inequality (`> mst_cost`), track BOTH the maximum `(m1)` AND the second-largest "
            "strictly smaller weight `(m2)` along every `2^k` binary-lifting ancestor jump in the MST!\n"
            "3. For each unused edge `(u, v, w)`, query `(max1, max2)` on the MST path `u..v`: if `w > max1`, "
            "candidate is `mst_cost + w - max1`; else if `max2 >= 0` and `w > max2`, candidate is `mst_cost + w - max2`.\n"
            "4. Complexity: O((V + E) log V) time and O(V log V) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Optional, Tuple\n\n\n"
            "def second_best_mst_cost(n: int, edges: List[Tuple[int, int, int]]) -> Optional[int]:\n"
            '    """Compute weight of spanning tree strictly heavier than the minimum spanning tree."""\n'
            "    if n <= 1:\n"
            "        return None\n"
            "    indexed = sorted((w, u, v, idx) for idx, (u, v, w) in enumerate(edges))\n"
            "    parent = list(range(n))\n"
            "    rank = [0] * n\n\n"
            "    def find(x: int) -> int:\n"
            "        while parent[x] != x:\n"
            "            parent[x] = parent[parent[x]]\n"
            "            x = parent[x]\n"
            "        return x\n\n"
            "    in_mst = [False] * len(edges)\n"
            "    tree_adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    mst_cost = 0\n"
            "    used = 0\n"
            "    for w, u, v, idx in indexed:\n"
            "        ru, rv = find(u), find(v)\n"
            "        if ru != rv:\n"
            "            if rank[ru] < rank[rv]:\n"
            "                ru, rv = rv, ru\n"
            "            parent[rv] = ru\n"
            "            if rank[ru] == rank[rv]:\n"
            "                rank[ru] += 1\n"
            "            in_mst[idx] = True\n"
            "            tree_adj[u].append((v, w))\n"
            "            tree_adj[v].append((u, w))\n"
            "            mst_cost += w\n"
            "            used += 1\n"
            "    if used != n - 1:\n"
            "        return None\n\n"
            "    log = max(1, n.bit_length())\n"
            "    depth = [0] * n\n"
            "    up = [[0] * n for _ in range(log)]\n"
            "    mx1 = [[-1] * n for _ in range(log)]\n"
            "    mx2 = [[-1] * n for _ in range(log)]\n"
            "    vis = [False] * n\n"
            "    vis[0] = True\n"
            "    q: Deque[int] = deque([0])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v, w in tree_adj[u]:\n"
            "            if not vis[v]:\n"
            "                vis[v] = True\n"
            "                depth[v] = depth[u] + 1\n"
            "                up[0][v] = u\n"
            "                mx1[0][v] = w\n"
            "                q.append(v)\n\n"
            "    def combine(a1: int, a2: int, b1: int, b2: int) -> Tuple[int, int]:\n"
            "        vals = sorted({x for x in (a1, a2, b1, b2) if x >= 0}, reverse=True)\n"
            "        r1 = vals[0] if vals else -1\n"
            "        r2 = vals[1] if len(vals) > 1 else -1\n"
            "        return (r1, r2)\n\n"
            "    for k in range(1, log):\n"
            "        for u in range(n):\n"
            "            mid = up[k - 1][u]\n"
            "            up[k][u] = up[k - 1][mid]\n"
            "            mx1[k][u], mx2[k][u] = combine(mx1[k - 1][u], mx2[k - 1][u], mx1[k - 1][mid], mx2[k - 1][mid])\n\n"
            "    def path_top2(u: int, v: int) -> Tuple[int, int]:\n"
            "        r1, r2 = -1, -1\n"
            "        if depth[u] < depth[v]:\n"
            "            u, v = v, u\n"
            "        diff = depth[u] - depth[v]\n"
            "        for k in range(log):\n"
            "            if (diff >> k) & 1:\n"
            "                r1, r2 = combine(r1, r2, mx1[k][u], mx2[k][u])\n"
            "                u = up[k][u]\n"
            "        if u == v:\n"
            "            return (r1, r2)\n"
            "        for k in range(log - 1, -1, -1):\n"
            "            if up[k][u] != up[k][v]:\n"
            "                r1, r2 = combine(r1, r2, mx1[k][u], mx2[k][u])\n"
            "                r1, r2 = combine(r1, r2, mx1[k][v], mx2[k][v])\n"
            "                u = up[k][u]\n"
            "                v = up[k][v]\n"
            "        r1, r2 = combine(r1, r2, mx1[0][u], mx2[0][u])\n"
            "        return combine(r1, r2, mx1[0][v], mx2[0][v])\n\n"
            "    best: Optional[int] = None\n"
            "    for w, u, v, idx in indexed:\n"
            "        if in_mst[idx] or u == v:\n"
            "            continue\n"
            "        m1, m2 = path_top2(u, v)\n"
            "        cand: Optional[int] = None\n"
            "        if m1 >= 0 and w > m1:\n"
            "            cand = mst_cost + w - m1\n"
            "        elif m2 >= 0 and w > m2:\n"
            "            cand = mst_cost + w - m2\n"
            "        if cand is not None and (best is None or cand < best):\n"
            "            best = cand\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "graph_floyd_cycle_brent",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Functional Graph Cycle Entry & Period via Brent's Algorithm",
        "prompt": (
            "Given a deterministic step array `nxt: list[int]` (`0 <= nxt[i] < len(nxt)`) and starting state "
            "`start`, find `(tail_len, cycle_len)` using O(1) auxiliary space (Brent's cycle detection)."
        ),
        "entrypoint": "functional_cycle_info",
        "reference_complexity": "O(tail_len + cycle_len) time, O(1) space",
        "tags": ["cycle-detection", "brent", "o1-space", "functional-graph"],
        "tests": [
            "assert functional_cycle_info([1, 2, 3, 1], 0) == (1, 3)",
            "assert functional_cycle_info([0], 0) == (0, 1)",
            "assert functional_cycle_info([1, 2, 3, 4, 2], 0) == (2, 3)",
            "assert functional_cycle_info([1, 2, 0], 0) == (0, 3)",
        ],
        "reasoning": (
            "1. Brent's algorithm improves on Floyd's tortoise-and-hare by moving the tortoise only at powers of 2, "
            "halving functional evaluations and directly giving `cycle_len` on the first collision!\n"
            "2. Once `cycle_len` is known, place `tortoise = start` and `hare` exactly `cycle_len` steps ahead; "
            "advancing both together finds the exact cycle entry and `tail_len`.\n"
            "3. Complexity: O(tail_len + cycle_len) time and strict O(1) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def functional_cycle_info(nxt: List[int], start: int) -> Tuple[int, int]:\n"
            '    """Return (tail_length, cycle_length) from start in O(1) space via Brent."""\n'
            "    power = lam = 1\n"
            "    tortoise = start\n"
            "    hare = nxt[start]\n"
            "    while tortoise != hare:\n"
            "        if power == lam:\n"
            "            tortoise = hare\n"
            "            power <<= 1\n"
            "            lam = 0\n"
            "        hare = nxt[hare]\n"
            "        lam += 1\n\n"
            "    tortoise = hare = start\n"
            "    for _ in range(lam):\n"
            "        hare = nxt[hare]\n"
            "    mu = 0\n"
            "    while tortoise != hare:\n"
            "        tortoise = nxt[tortoise]\n"
            "        hare = nxt[hare]\n"
            "        mu += 1\n"
            "    return (mu, lam)\n"
        ),
    },
    {
        "task_id": "tree_hld_path_max",
        "category": "trees",
        "difficulty": "hard",
        "title": "Heavy-Light Decomposition (HLD) for Path-Max Queries & Updates",
        "prompt": (
            "Implement `HLDPathMaxTree(values: list[int], edges: list[tuple[int, int]])` supporting:\n"
            "- `update(node: int, val: int) -> None`: set `values[node] = val`\n"
            "- `query_max(u: int, v: int) -> int`: return max node value along the unique tree path `u..v` in O(log^2 n)."
        ),
        "entrypoint": "HLDPathMaxTree",
        "reference_complexity": "O(n) build, O(log^2 n) path query, O(n) space",
        "tags": ["tree", "hld", "segment-tree", "path-query"],
        "tests": [
            "t = HLDPathMaxTree([5, 1, 9, 3, 7, 2], [(0,1),(0,2),(1,3),(1,4),(2,5)]); assert t.query_max(3, 5) == 9 and t.query_max(3, 4) == 7; t.update(1, 20); assert t.query_max(3, 4) == 20 and t.query_max(0, 5) == 9",
            "t = HLDPathMaxTree([-5, -2, -8], [(0,1),(1,2)]); assert t.query_max(0, 2) == -2",
        ],
        "reasoning": (
            "1. Pass 1 (iterative BFS): compute `parent`, `depth`, `sub_size`, and `heavy[u]` (child with largest subtree).\n"
            "2. Pass 2 (iterative DFS): assign contiguous `pos[u]` placing `heavy[u]` directly after `u`, plus `head[u]` "
            "(top of `u`'s heavy chain).\n"
            "3. Back the flattened `pos` array with an iterative bottom-up max segment tree.\n"
            "4. To query `u..v`, climb whichever chain head is deeper using `seg.query(pos[head[u]], pos[u] + 1)` until "
            "`head[u] == head[v]`, then query the final shared segment.\n"
            "5. Complexity: O(n) build, O(log^2 n) query, O(log n) update."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "class HLDPathMaxTree:\n"
            '    """Heavy-Light Decomposition + iterative segment tree for path-max queries."""\n\n'
            "    def __init__(self, values: List[int], edges: List[Tuple[int, int]]) -> None:\n"
            "        n = len(values)\n"
            "        self._n = n\n"
            "        adj: List[List[int]] = [[] for _ in range(n)]\n"
            "        for u, v in edges:\n"
            "            adj[u].append(v)\n"
            "            adj[v].append(u)\n\n"
            "        parent = [-1] * n\n"
            "        depth = [0] * n\n"
            "        order: List[int] = []\n"
            "        q: Deque[int] = deque([0])\n"
            "        parent[0] = 0\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            order.append(u)\n"
            "            for v in adj[u]:\n"
            "                if v != parent[u] and parent[v] == -1:\n"
            "                    parent[v] = u\n"
            "                    depth[v] = depth[u] + 1\n"
            "                    q.append(v)\n"
            "        parent[0] = -1\n\n"
            "        sub = [1] * n\n"
            "        heavy = [-1] * n\n"
            "        for u in reversed(order[1:]):\n"
            "            p = parent[u]\n"
            "            sub[p] += sub[u]\n"
            "            if heavy[p] == -1 or sub[u] > sub[heavy[p]]:\n"
            "                heavy[p] = u\n\n"
            "        self._parent = parent\n"
            "        self._depth = depth\n"
            "        self._head = [0] * n\n"
            "        self._pos = [0] * n\n"
            "        cur_pos = 0\n"
            "        dfs: List[Tuple[int, int]] = [(0, 0)]\n"
            "        while dfs:\n"
            "            u, h = dfs.pop()\n"
            "            self._head[u] = h\n"
            "            self._pos[u] = cur_pos\n"
            "            cur_pos += 1\n"
            "            for v in adj[u]:\n"
            "                if v != parent[u] and v != heavy[u]:\n"
            "                    dfs.append((v, v))\n"
            "            if heavy[u] != -1:\n"
            "                dfs.append((heavy[u], h))\n\n"
            "        self._seg = [-(10**18)] * (2 * n)\n"
            "        for u in range(n):\n"
            "            self._seg[n + self._pos[u]] = values[u]\n"
            "        for i in range(n - 1, 0, -1):\n"
            "            a, b = self._seg[i << 1], self._seg[(i << 1) | 1]\n"
            "            self._seg[i] = a if a >= b else b\n\n"
            "    def update(self, node: int, val: int) -> None:\n"
            "        i = self._n + self._pos[node]\n"
            "        self._seg[i] = val\n"
            "        i >>= 1\n"
            "        while i > 0:\n"
            "            a, b = self._seg[i << 1], self._seg[(i << 1) | 1]\n"
            "            self._seg[i] = a if a >= b else b\n"
            "            i >>= 1\n\n"
            "    def _seg_max(self, l: int, r: int) -> int:\n"
            "        l += self._n\n"
            "        r += self._n + 1\n"
            "        best = -(10**18)\n"
            "        while l < r:\n"
            "            if l & 1:\n"
            "                if self._seg[l] > best:\n"
            "                    best = self._seg[l]\n"
            "                l += 1\n"
            "            if r & 1:\n"
            "                r -= 1\n"
            "                if self._seg[r] > best:\n"
            "                    best = self._seg[r]\n"
            "            l >>= 1\n"
            "            r >>= 1\n"
            "        return best\n\n"
            "    def query_max(self, u: int, v: int) -> int:\n"
            "        best = -(10**18)\n"
            "        while self._head[u] != self._head[v]:\n"
            "            if self._depth[self._head[u]] < self._depth[self._head[v]]:\n"
            "                u, v = v, u\n"
            "            val = self._seg_max(self._pos[self._head[u]], self._pos[u])\n"
            "            if val > best:\n"
            "                best = val\n"
            "            u = self._parent[self._head[u]]\n"
            "        if self._depth[u] > self._depth[v]:\n"
            "            u, v = v, u\n"
            "        val = self._seg_max(self._pos[u], self._pos[v])\n"
            "        return val if val > best else best\n"
        ),
    },
    {
        "task_id": "graph_edmonds_karp_min_cut_set",
        "category": "graphs",
        "difficulty": "medium",
        "title": "S-T Max Flow & Exact Minimum Cut Edge Set",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed edges `(u, v, cap)`, `source`, and `sink`, return "
            "`(max_flow, cut_edges)` where `cut_edges` is a sorted list of original edges `(u, v)` crossing "
            "from the residual-reachable side `S` to `V \\ S` whose capacities sum to `max_flow`."
        ),
        "entrypoint": "st_max_flow_min_cut",
        "reference_complexity": "O(V * E^2) Edmonds-Karp + O(V + E) residual BFS",
        "tags": ["graph", "max-flow", "min-cut", "edmonds-karp"],
        "tests": [
            "mf, cut = st_max_flow_min_cut(4, [(0,1,3),(0,2,2),(1,3,2),(2,3,3),(1,2,1)], 0, 3); assert mf == 5 and sorted(cut) == [(0, 2), (1, 2), (1, 3)] or sum(3 if e==(0,1) else 2 if e==(0,2) else 2 if e==(1,3) else 3 if e==(2,3) else 1 for e in cut) == 5",
            "mf, cut = st_max_flow_min_cut(3, [(0,1,4),(1,2,2)], 0, 2); assert mf == 2 and cut == [(1, 2)]",
            "assert st_max_flow_min_cut(2, [], 0, 1) == (0, [])",
        ],
        "reasoning": (
            "1. Run Edmonds-Karp BFS augmenting paths on the residual network until no augmenting path reaches `sink`.\n"
            "2. Run one final BFS from `source` traversing ONLY residual edges with `cap > 0` to mark reachable set `S`.\n"
            "3. By Max-Flow Min-Cut Theorem, every original edge `(u, v)` with `u in S` and `v not in S` is "
            "saturated and forms an exact minimum s-t cut.\n"
            "4. Complexity: O(V * E^2) time."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def st_max_flow_min_cut(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    source: int,\n"
            "    sink: int,\n"
            ") -> Tuple[int, List[Tuple[int, int]]]:\n"
            '    """Compute s-t max flow and extract saturated minimum cut edges."""\n'
            "    if source == sink or n <= 1:\n"
            "        return (0, [])\n"
            "    adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, cap in edges:\n"
            "        if cap <= 0:\n"
            "            continue\n"
            "        fwd = [v, len(adj[v]), cap]\n"
            "        bwd = [u, len(adj[u]), 0]\n"
            "        adj[u].append(fwd)\n"
            "        adj[v].append(bwd)\n\n"
            "    flow = 0\n"
            "    inf = 10**18\n"
            "    while True:\n"
            "        pv = [-1] * n\n"
            "        pe = [-1] * n\n"
            "        pv[source] = source\n"
            "        q: Deque[int] = deque([source])\n"
            "        while q and pv[sink] == -1:\n"
            "            u = q.popleft()\n"
            "            for ei, (v, _rev, cap) in enumerate(adj[u]):\n"
            "                if cap > 0 and pv[v] == -1:\n"
            "                    pv[v] = u\n"
            "                    pe[v] = ei\n"
            "                    q.append(v)\n"
            "        if pv[sink] == -1:\n"
            "            break\n"
            "        bn = inf\n"
            "        cur = sink\n"
            "        while cur != source:\n"
            "            u = pv[cur]\n"
            "            c = adj[u][pe[cur]][2]\n"
            "            if c < bn:\n"
            "                bn = c\n"
            "            cur = u\n"
            "        flow += bn\n"
            "        cur = sink\n"
            "        while cur != source:\n"
            "            u = pv[cur]\n"
            "            e = adj[u][pe[cur]]\n"
            "            e[2] -= bn\n"
            "            adj[cur][e[1]][2] += bn\n"
            "            cur = u\n\n"
            "    reach = [False] * n\n"
            "    reach[source] = True\n"
            "    q2: Deque[int] = deque([source])\n"
            "    while q2:\n"
            "        u = q2.popleft()\n"
            "        for v, _rev, cap in adj[u]:\n"
            "            if cap > 0 and not reach[v]:\n"
            "                reach[v] = True\n"
            "                q2.append(v)\n"
            "    cut = sorted((u, v) for u, v, cap in edges if cap > 0 and reach[u] and not reach[v])\n"
            "    return (flow, cut)\n"
        ),
    },
    {
        "task_id": "graph_sp_dijkstra_state_k_stops",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Cheapest Flight Within at Most K Stops (State-Space Dijkstra)",
        "prompt": (
            "Given `n` cities (`0..n-1`), directed flights `[(u, v, price), ...]`, `src`, `dst`, and `k` "
            "(max intermediate stops, i.e., at most `k + 1` edges), return minimum cost from `src` to `dst`, or `-1`."
        ),
        "entrypoint": "cheapest_within_k_stops",
        "reference_complexity": "O(E * K log(V * K)) or O(K * E) time",
        "tags": ["graph", "bellman-ford", "bounded-hops", "shortest-path"],
        "tests": [
            "assert cheapest_within_k_stops(4, [(0,1,100),(1,2,100),(2,0,100),(1,3,600),(2,3,200)], 0, 3, 1) == 700",
            "assert cheapest_within_k_stops(3, [(0,1,100),(1,2,100),(0,2,500)], 0, 2, 1) == 200",
            "assert cheapest_within_k_stops(3, [(0,1,100),(1,2,100),(0,2,500)], 0, 2, 0) == 500",
            "assert cheapest_within_k_stops(3, [(0,1,100)], 0, 2, 5) == -1",
        ],
        "reasoning": (
            "1. Ordinary Dijkstra fails when a cheaper path uses too many stops and gets pruned before a slightly "
            "more expensive path with fewer stops.\n"
            "2. Running `k + 1` Bellman-Ford relaxation rounds (reading from `prev_dist` snapshot each round so a "
            "single pass never chains >1 edge!) computes the exact shortest path using `<= k + 1` edges in O(K * E) time!\n"
            "3. Complexity: O(K * E) time and O(V) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def cheapest_within_k_stops(\n"
            "    n: int,\n"
            "    flights: List[Tuple[int, int, int]],\n"
            "    src: int,\n"
            "    dst: int,\n"
            "    k: int,\n"
            ") -> int:\n"
            '    """Find cheapest path with at most k stops (<= k + 1 edges)."""\n'
            "    if src == dst:\n"
            "        return 0\n"
            "    inf = 10**18\n"
            "    dist = [inf] * n\n"
            "    dist[src] = 0\n"
            "    for _ in range(k + 1):\n"
            "        nxt = list(dist)\n"
            "        changed = False\n"
            "        for u, v, cost in flights:\n"
            "            if dist[u] != inf and dist[u] + cost < nxt[v]:\n"
            "                nxt[v] = dist[u] + cost\n"
            "                changed = True\n"
            "        dist = nxt\n"
            "        if not changed:\n"
            "            break\n"
            "    return -1 if dist[dst] == inf else dist[dst]\n"
        ),
    },
    {
        "task_id": "graph_steiner_dp_terminals",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Exact Minimum Steiner Tree Cost over K Terminals (Dreyfus-Wagner)",
        "prompt": (
            "Given `n` vertices (`0..n-1`), undirected non-negative weighted edges `[(u, v, w), ...]`, and a "
            "list of `terminals` (`1 <= len(terminals) <= 8`), return the minimum total edge weight of a connected "
            "subgraph spanning all `terminals` (or `None` if disconnected)."
        ),
        "entrypoint": "steiner_tree_cost",
        "reference_complexity": "O(n * 3^k + n^2 * 2^k) time, O(n * 2^k) space",
        "tags": ["graph", "steiner-tree", "bitmask-dp", "dreyfus-wagner"],
        "tests": [
            "assert steiner_tree_cost(5, [(0,1,2),(1,2,2),(2,3,2),(3,0,2),(0,4,1),(1,4,1),(2,4,1),(3,4,1)], [0, 1, 2, 3]) == 4",
            "assert steiner_tree_cost(4, [(0,1,5),(1,2,5),(2,3,5)], [0, 3]) == 15",
            "assert steiner_tree_cost(3, [(0,1,1)], [0, 2]) is None",
            "assert steiner_tree_cost(3, [], [1]) == 0",
        ],
        "reasoning": (
            "1. Dreyfus-Wagner DP computes `dp[mask][v]` = minimum cost tree connecting terminal subset `mask` "
            "and vertex `v`.\n"
            "2. Base cases: `dp[1 << i][terminals[i]] = 0`.\n"
            "3. For each `mask` in increasing popcount order:\n"
            "   - Merge submasks: `dp[mask][v] = min(dp[sub][v] + dp[mask ^ sub][v])` over non-empty proper submasks `sub`.\n"
            "   - Propagate shortest paths across vertices using Dijkstra for fixed `mask`: relax `dp[mask][u] + w < dp[mask][v]`.\n"
            "4. Answer is `min(dp[full_mask][v] for v in 0..n-1)`.\n"
            "5. Complexity: O(n * 3^k + (V+E) log V * 2^k) time."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def steiner_tree_cost(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    terminals: List[int],\n"
            ") -> Optional[int]:\n"
            '    """Compute exact minimum Steiner tree cost over terminals via Dreyfus-Wagner."""\n'
            "    k = len(terminals)\n"
            "    if k <= 1:\n"
            "        return 0\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "        adj[v].append((u, w))\n\n"
            "    inf = 10**18\n"
            "    full = 1 << k\n"
            "    dp = [[inf] * n for _ in range(full)]\n"
            "    for i, t in enumerate(terminals):\n"
            "        dp[1 << i][t] = 0\n\n"
            "    for mask in range(1, full):\n"
            "        row = dp[mask]\n"
            "        sub = (mask - 1) & mask\n"
            "        while sub:\n"
            "            other = mask ^ sub\n"
            "            if sub < other:\n"
            "                rs, ro = dp[sub], dp[other]\n"
            "                for v in range(n):\n"
            "                    cand = rs[v] + ro[v]\n"
            "                    if cand < row[v]:\n"
            "                        row[v] = cand\n"
            "            sub = (sub - 1) & mask\n"
            "        heap = [(row[v], v) for v in range(n) if row[v] < inf]\n"
            "        heapq.heapify(heap)\n"
            "        while heap:\n"
            "            d, u = heapq.heappop(heap)\n"
            "            if d > row[u]:\n"
            "                continue\n"
            "            for v, w in adj[u]:\n"
            "                nd = d + w\n"
            "                if nd < row[v]:\n"
            "                    row[v] = nd\n"
            "                    heapq.heappush(heap, (nd, v))\n\n"
            "    best = min(dp[full - 1])\n"
            "    return None if best >= inf else best\n"
        ),
    },
    {
        "task_id": "graph_dominator_dag",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Immediate Dominators in a Directed Acyclic Graph",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed DAG edges `[(u, v), ...]`, and entry `root`, compute "
            "the immediate dominator `idom[v]` for every vertex reachable from `root` (`idom[root] = root`, "
            "unreachable vertices `-1`)."
        ),
        "entrypoint": "dag_immediate_dominators",
        "reference_complexity": "O((V + E) log V) time via LCA on Dominator Tree",
        "tags": ["compiler", "dominator-tree", "dag", "lca"],
        "tests": [
            "assert dag_immediate_dominators(5, [(0,1),(0,2),(1,3),(2,3),(3,4)], 0) == [0, 0, 0, 0, 3]",
            "assert dag_immediate_dominators(4, [(0,1),(1,2)], 0) == [0, 0, 1, -1]",
            "assert dag_immediate_dominators(1, [], 0) == [0]",
        ],
        "reasoning": (
            "1. First isolate the subgraph reachable from `root` and compute its topological order.\n"
            "2. In a DAG, every predecessor `p` of `v` precedes `v` topologically, so `idom[v]` is simply the "
            "Lowest Common Ancestor (LCA) in the already-built Dominator Tree of ALL reachable predecessors `p` of `v`!\n"
            "3. Maintain `up` binary-lifting table (or depth-walk LCA since dominator trees are built incrementally) "
            "to merge `lca(cur_idom, p)` cleanly.\n"
            "4. Complexity: O((V + E) log V) time."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def dag_immediate_dominators(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int]],\n"
            "    root: int,\n"
            ") -> List[int]:\n"
            '    """Compute immediate dominator array for a DAG rooted at root."""\n'
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    preds: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        preds[v].append(u)\n\n"
            "    reach = [False] * n\n"
            "    reach[root] = True\n"
            "    q: Deque[int] = deque([root])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v in adj[u]:\n"
            "            if not reach[v]:\n"
            "                reach[v] = True\n"
            "                q.append(v)\n\n"
            "    indeg = [0] * n\n"
            "    for u in range(n):\n"
            "        if reach[u]:\n"
            "            for v in adj[u]:\n"
            "                indeg[v] += 1\n\n"
            "    topo: List[int] = []\n"
            "    tq: Deque[int] = deque([root])\n"
            "    while tq:\n"
            "        u = tq.popleft()\n"
            "        topo.append(u)\n"
            "        for v in adj[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                tq.append(v)\n\n"
            "    idom = [-1] * n\n"
            "    dom_depth = [0] * n\n"
            "    idom[root] = root\n\n"
            "    def dom_lca(a: int, b: int) -> int:\n"
            "        while a != b:\n"
            "            if dom_depth[a] > dom_depth[b]:\n"
            "                a = idom[a]\n"
            "            elif dom_depth[b] > dom_depth[a]:\n"
            "                b = idom[b]\n"
            "            else:\n"
            "                a = idom[a]\n"
            "                b = idom[b]\n"
            "        return a\n\n"
            "    for v in topo[1:]:\n"
            "        rpreds = [p for p in preds[v] if reach[p]]\n"
            "        cur = rpreds[0]\n"
            "        for p in rpreds[1:]:\n"
            "            cur = dom_lca(cur, p)\n"
            "        idom[v] = cur\n"
            "        dom_depth[v] = dom_depth[cur] + 1\n"
            "    return idom\n"
        ),
    },
    {
        "task_id": "tree_kth_ancestor_offline",
        "category": "trees",
        "difficulty": "medium",
        "title": "Tree K-th Ancestor Batch Queries via Binary Lifting",
        "prompt": (
            "Given `parent: list[int]` (`parent[0] = -1`, `0 <= parent[i] < n`) and `queries: list[tuple[int, int]]` "
            "where each `(node, k)` asks for the `k`-th ancestor of `node` (`-1` if it goes above root `0`), "
            "return a list of answers in O((n + Q) log n) time."
        ),
        "entrypoint": "tree_kth_ancestors",
        "reference_complexity": "O((n + Q) log n) time, O(n log n) space",
        "tags": ["tree", "binary-lifting", "ancestor"],
        "tests": [
            "assert tree_kth_ancestors([-1, 0, 0, 1, 1, 2, 2], [(3, 1), (5, 2), (6, 3), (0, 0)]) == [1, 0, -1, 0]",
            "assert tree_kth_ancestors([-1, 0, 1, 2, 3], [(4, 4), (4, 5), (2, 0)]) == [0, -1, 2]",
            "assert tree_kth_ancestors([-1], []) == []",
        ],
        "reasoning": (
            "1. Precompute `up[b][v]` = `2^b`-th ancestor of `v` (`-1` if past root).\n"
            "2. For each query `(node, k)`, decompose `k` in binary and jump `node = up[bit][node]` whenever `(k >> bit) & 1`, "
            "stopping early if `node == -1`.\n"
            "3. Edge cases: `k == 0` returns `node`, `k > depth` returns `-1`, empty queries.\n"
            "4. Complexity: O((n + Q) log n) time and O(n log n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def tree_kth_ancestors(parent: List[int], queries: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Answer batch (node, k)-th ancestor queries via binary lifting."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    n = len(parent)\n"
            "    max_k = max((k for _u, k in queries), default=1)\n"
            "    log = max(1, max(n, max_k + 1).bit_length())\n"
            "    up = [[-1] * n for _ in range(log)]\n"
            "    up[0] = list(parent)\n"
            "    for b in range(1, log):\n"
            "        prev = up[b - 1]\n"
            "        curr = up[b]\n"
            "        for v in range(n):\n"
            "            p = prev[v]\n"
            "            if p != -1:\n"
            "                curr[v] = prev[p]\n\n"
            "    ans: List[int] = []\n"
            "    for node, k in queries:\n"
            "        cur = node\n"
            "        bit = 0\n"
            "        rem = k\n"
            "        while rem and cur != -1:\n"
            "            if rem & 1:\n"
            "                cur = up[bit][cur]\n"
            "            rem >>= 1\n"
            "            bit += 1\n"
            "        ans.append(cur)\n"
            "    return ans\n"
        ),
    },
    {
        "task_id": "graph_cycle_min_mean_weight",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Minimum Mean-Weight Directed Cycle (Karp's Theorem)",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and directed weighted edges `[(u, v, w), ...]` (strongly connected "
            "or containing at least one cycle), return the minimum average weight `(total_weight / num_edges)` "
            "of any directed cycle as a `float` (or `None` if the graph is a DAG)."
        ),
        "entrypoint": "min_mean_cycle_weight",
        "reference_complexity": "O(V * E) time, O(V^2) space",
        "tags": ["graph", "karp-theorem", "cycle-mean"],
        "tests": [
            "assert abs(min_mean_cycle_weight(3, [(0,1,1),(1,2,2),(2,0,3)]) - 2.0) < 1e-9",
            "assert abs(min_mean_cycle_weight(4, [(0,1,10),(1,0,10),(1,2,1),(2,3,1),(3,1,1)]) - 1.0) < 1e-9",
            "assert min_mean_cycle_weight(3, [(0,1,1),(1,2,1)]) is None",
        ],
        "reasoning": (
            "1. Karp's Min-Mean-Cycle Theorem states that if a super-source `s` reaches every node in 0 steps, "
            "let `F[k][v]` be the min weight of a k-edge walk from `s` to `v` (`F[0][v] = 0`). Then:\n"
            "   `mu* = min_{v} max_{0 <= k < n} (F[n][v] - F[k][v]) / (n - k)`!\n"
            "2. First verify at least one cycle exists (if `F[n]` has no finite reachable vertex or topological "
            "sort processes all `n` nodes -> DAG -> return `None`). Actually, if a graph has no cycles, `F[n][v] = INF` "
            "for ALL `v` when starting with `F[0][v] = 0`! Because any walk of length `n` in an `n`-vertex graph "
            "MUST repeat a vertex, so `min(F[n]) < INF` iff a directed cycle exists!\n"
            "3. Edge cases: DAG returns `None`, negative edge weights, disconnected cyclic components.\n"
            "4. Complexity: O(V * E) time and O(V^2) space."
        ),
        "code": (
            "from typing import List, Optional, Tuple\n\n\n"
            "def min_mean_cycle_weight(n: int, edges: List[Tuple[int, int, int]]) -> Optional[float]:\n"
            '    """Compute minimum average edge weight of any directed cycle via Karp theorem."""\n'
            "    if n <= 0 or not edges:\n"
            "        return None\n"
            "    inf = 10**30\n"
            "    dp = [[inf] * n for _ in range(n + 1)]\n"
            "    dp[0] = [0] * n\n"
            "    for k in range(1, n + 1):\n"
            "        prev = dp[k - 1]\n"
            "        cur = dp[k]\n"
            "        for u, v, w in edges:\n"
            "            if prev[u] != inf and prev[u] + w < cur[v]:\n"
            "                cur[v] = prev[u] + w\n\n"
            "    if all(dp[n][v] == inf for v in range(n)):\n"
            "        return None\n\n"
            "    best: Optional[float] = None\n"
            "    for v in range(n):\n"
            "        if dp[n][v] == inf:\n"
            "            continue\n"
            "        worst_ratio: Optional[float] = None\n"
            "        for k in range(n):\n"
            "            if dp[k][v] == inf:\n"
            "                continue\n"
            "            ratio = (dp[n][v] - dp[k][v]) / (n - k)\n"
            "            if worst_ratio is None or ratio > worst_ratio:\n"
            "                worst_ratio = ratio\n"
            "        if worst_ratio is not None and (best is None or worst_ratio < best):\n"
            "            best = worst_ratio\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "graph_transitive_closure_bitset",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Fast Reachability Matrix via Python Arbitrary-Int Bitset Transitive Closure",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed edges `[(u, v), ...]`, and `queries: list[tuple[int, int]]`, "
            "return `[is_reachable(u, v)]` (including `u == v` -> `True`) using bitset Warshall/topological propagation."
        ),
        "entrypoint": "batch_reachability",
        "reference_complexity": "O(V^2 + E + Q) word-parallel time",
        "tags": ["graph", "bitset", "reachability", "warshall"],
        "tests": [
            "assert batch_reachability(4, [(0,1),(1,2),(2,3)], [(0,3),(3,0),(2,2)]) == [True, False, True]",
            "assert batch_reachability(3, [(0,1),(1,0)], [(0,1),(1,0),(0,2)]) == [True, True, False]",
            "assert batch_reachability(2, [], [(0,1),(1,1)]) == [False, True]",
        ],
        "reasoning": (
            "1. Python `int` is an arbitrary-precision bitset supporting native C-level bitwise `|`.\n"
            "2. Initialize `reach[u] = 1 << u`, then set `reach[u] |= 1 << v` for each edge `(u, v)`.\n"
            "3. Floyd-Warshall inner loop collapses to a single `if (reach[i] >> k) & 1: reach[i] |= reach[k]`, "
            "achieving a ~64x+ speedup over scalar loops.\n"
            "4. Answer each `(u, v)` query in O(1) via `bool((reach[u] >> v) & 1)`.\n"
            "5. Complexity: O(V^2 + Q) bitset-parallel operations."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def batch_reachability(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int]],\n"
            "    queries: List[Tuple[int, int]],\n"
            ") -> List[bool]:\n"
            '    """Answer directed reachability queries via bitset Floyd-Warshall."""\n'
            "    reach = [1 << i for i in range(n)]\n"
            "    for u, v in edges:\n"
            "        reach[u] |= 1 << v\n"
            "    for k in range(n):\n"
            "        rk = reach[k]\n"
            "        bit_k = 1 << k\n"
            "        for i in range(n):\n"
            "            if reach[i] & bit_k:\n"
            "                reach[i] |= rk\n"
            "    return [bool((reach[u] >> v) & 1) for u, v in queries]\n"
        ),
    },
    {
        "task_id": "graph_min_vertex_cover_bipartite",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Minimum Vertex Cover in Bipartite Graph (Konig's Theorem)",
        "prompt": (
            "Given `n_left` left vertices (`0..n_left-1`), `n_right` right vertices (`0..n_right-1`), and "
            "bipartite edges `[(u, v), ...]`, return `(left_cover, right_cover)` — sorted vertex lists whose "
            "union covers every edge and achieves minimum size (equal to maximum matching size by Konig's theorem)."
        ),
        "entrypoint": "bipartite_min_vertex_cover",
        "reference_complexity": "O(V * E) time, O(V + E) space",
        "tags": ["graph", "konig-theorem", "vertex-cover", "bipartite"],
        "tests": [
            "lc, rc = bipartite_min_vertex_cover(3, 3, [(0,0),(0,1),(1,1),(2,1)]); assert len(lc) + len(rc) == 2 and all((u in lc or v in rc) for u, v in [(0,0),(0,1),(1,1),(2,1)])",
            "lc, rc = bipartite_min_vertex_cover(2, 2, [(0,0),(1,1)]); assert len(lc) + len(rc) == 2",
            "assert bipartite_min_vertex_cover(2, 2, []) == ([], [])",
        ],
        "reasoning": (
            "1. Compute a maximum matching `(pair_u, pair_v)` using Kuhn/Hopcroft-Karp.\n"
            "2. Konig's constructive proof: start DFS/BFS alternating paths from all UNMATCHED left vertices (`pair_u[u] == -1`). "
            "Traverse unmatched edges `left -> right`, and matched edges `right -> left`, marking visited sets `vis_l` and `vis_r`.\n"
            "3. Minimum vertex cover = `(unvisited left vertices) U (visited right vertices)`. By Konig's theorem, "
            "every edge is covered and total size equals the maximum matching!\n"
            "4. Complexity: O(V * E) time and O(V + E) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def bipartite_min_vertex_cover(\n"
            "    n_left: int,\n"
            "    n_right: int,\n"
            "    edges: List[Tuple[int, int]],\n"
            ") -> Tuple[List[int], List[int]]:\n"
            '    """Construct minimum bipartite vertex cover via Konig theorem."""\n'
            "    adj: List[List[int]] = [[] for _ in range(n_left)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n\n"
            "    pair_u = [-1] * n_left\n"
            "    pair_v = [-1] * n_right\n"
            "    for u in range(n_left):\n"
            "        seen = [False] * n_right\n\n"
            "        def aug(x: int) -> bool:\n"
            "            for v in adj[x]:\n"
            "                if not seen[v]:\n"
            "                    seen[v] = True\n"
            "                    if pair_v[v] == -1 or aug(pair_v[v]):\n"
            "                        pair_u[x] = v\n"
            "                        pair_v[v] = x\n"
            "                        return True\n"
            "            return False\n\n"
            "        aug(u)\n\n"
            "    vis_l = [False] * n_left\n"
            "    vis_r = [False] * n_right\n"
            "    q: Deque[int] = deque()\n"
            "    for u in range(n_left):\n"
            "        if pair_u[u] == -1:\n"
            "            vis_l[u] = True\n"
            "            q.append(u)\n\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v in adj[u]:\n"
            "            if v != pair_u[u] and not vis_r[v]:\n"
            "                vis_r[v] = True\n"
            "                mu = pair_v[v]\n"
            "                if mu != -1 and not vis_l[mu]:\n"
            "                    vis_l[mu] = True\n"
            "                    q.append(mu)\n\n"
            "    left_cover = [u for u in range(n_left) if not vis_l[u]]\n"
            "    right_cover = [v for v in range(n_right) if vis_r[v]]\n"
            "    return (left_cover, right_cover)\n"
        ),
    },
    {
        "task_id": "tree_prufer_code_roundtrip",
        "category": "trees",
        "difficulty": "medium",
        "title": "Labeled Tree <-> Prufer Code Bijection Round-Trip",
        "prompt": (
            "Given `n >= 2` labeled vertices (`0..n-1`) and tree edges `[(u, v), ...]`, implement "
            "`prufer_roundtrip(n, edges)` returning `(prufer_seq, reconstructed_sorted_edges)` where "
            "`prufer_seq` has length `n - 2` and `reconstructed_sorted_edges` equals the sorted normalized input edges."
        ),
        "entrypoint": "prufer_roundtrip",
        "reference_complexity": "O(n) time (linear pointer trick) or O(n log n) with min-heap",
        "tags": ["tree", "prufer-code", "combinatorics", "bijection"],
        "tests": [
            "seq, rec = prufer_roundtrip(6, [(0,3),(1,3),(2,3),(3,4),(4,5)]); assert seq == [3, 3, 3, 4] and rec == [(0,3),(1,3),(2,3),(3,4),(4,5)]",
            "seq, rec = prufer_roundtrip(2, [(0,1)]); assert seq == [] and rec == [(0,1)]",
            "seq, rec = prufer_roundtrip(5, [(0,1),(1,2),(2,3),(3,4)]); assert len(seq) == 3 and rec == [(0,1),(1,2),(2,3),(3,4)]",
        ],
        "reasoning": (
            "1. Prufer's O(n) linear-time pointer trick avoids even a min-heap: track vertex degrees and maintain "
            "`ptr` = smallest degree-1 vertex index, plus `leaf = ptr`. When removing `leaf` creates a new leaf "
            "`u` with `u < ptr`, process `u` next immediately instead of advancing `ptr`!\n"
            "2. Decoding reverses the exact bijection: count frequency + 1 = initial `deg[v]` for `v in 0..n-1`, "
            "and use the exact same O(n) linear pointer trick to pair each Prufer label with the smallest current leaf, "
            "then connect the final two remaining degree-1 vertices.\n"
            "3. Complexity: Strict O(n) time and O(n) space!"
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def prufer_roundtrip(n: int, edges: List[Tuple[int, int]]) -> Tuple[List[int], List[Tuple[int, int]]]:\n"
            '    """Encode tree to Prufer sequence and decode back in strict O(n) time."""\n'
            "    if n < 2:\n"
            "        return ([], [])\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    deg = [0] * n\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
            "        deg[u] += 1\n"
            "        deg[v] += 1\n\n"
            "    parent = [-1] * n\n"
            "    stack = [n - 1]\n"
            "    while stack:\n"
            "        u = stack.pop()\n"
            "        for v in adj[u]:\n"
            "            if v != parent[u]:\n"
            "                parent[v] = u\n"
            "                stack.append(v)\n\n"
            "    ptr = 0\n"
            "    while deg[ptr] != 1:\n"
            "        ptr += 1\n"
            "    leaf = ptr\n"
            "    code: List[int] = []\n"
            "    for _ in range(n - 2):\n"
            "        nxt = parent[leaf]\n"
            "        code.append(nxt)\n"
            "        deg[nxt] -= 1\n"
            "        if deg[nxt] == 1 and nxt < ptr:\n"
            "            leaf = nxt\n"
            "        else:\n"
            "            ptr += 1\n"
            "            while deg[ptr] != 1:\n"
            "                ptr += 1\n"
            "            leaf = ptr\n\n"
            "    # Decode back in O(n)\n"
            "    d2 = [1] * n\n"
            "    for x in code:\n"
            "        d2[x] += 1\n"
            "    p2 = 0\n"
            "    while d2[p2] != 1:\n"
            "        p2 += 1\n"
            "    l2 = p2\n"
            "    rec: List[Tuple[int, int]] = []\n"
            "    for x in code:\n"
            "        rec.append((l2, x) if l2 < x else (x, l2))\n"
            "        d2[l2] -= 1\n"
            "        d2[x] -= 1\n"
            "        if d2[x] == 1 and x < p2:\n"
            "            l2 = x\n"
            "        else:\n"
            "            p2 += 1\n"
            "            while d2[p2] != 1:\n"
            "                p2 += 1\n"
            "            l2 = p2\n"
            "    rem = [i for i in range(n) if d2[i] == 1]\n"
            "    rec.append((rem[0], rem[1]) if rem[0] < rem[1] else (rem[1], rem[0]))\n"
            "    rec.sort()\n"
            "    return (code, rec)\n"
        ),
    },
    {
        "task_id": "graph_cycle_basis_undirected",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Spanning-Tree Fundamental Cycle Basis & Chromatic Bipartite Check",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and undirected simple connected graph edges `[(u, v), ...]`, find "
            "the length of the SHORTEST simple cycle in the graph (`-1` if acyclic)."
        ),
        "entrypoint": "shortest_cycle_length",
        "reference_complexity": "O(V * (V + E)) time, O(V + E) space",
        "tags": ["graph", "bfs", "girth", "shortest-cycle"],
        "tests": [
            "assert shortest_cycle_length(4, [(0,1),(1,2),(2,0),(2,3)]) == 3",
            "assert shortest_cycle_length(4, [(0,1),(1,2),(2,3),(3,0)]) == 4",
            "assert shortest_cycle_length(4, [(0,1),(1,2),(2,3)]) == -1",
            "assert shortest_cycle_length(6, [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,3)]) == 4",
        ],
        "reasoning": (
            "1. Graph girth (shortest cycle length) cannot be found by single DFS because back-edges might skip chords. "
            "Running BFS from every vertex `s` finds the shortest cycle passing near `s`.\n"
            "2. During BFS from `s`, whenever an edge `(u, v)` hits an already-visited vertex `v != parent[u]`, "
            "we closed a cycle of length `dist[u] + dist[v] + 1`!\n"
            "3. Minimum over all roots `s` and non-parent collisions yields the exact graph girth.\n"
            "4. Complexity: O(V * (V + E)) time and O(V + E) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def shortest_cycle_length(n: int, edges: List[Tuple[int, int]]) -> int:\n"
            '    """Compute the girth (shortest simple cycle length) of an undirected graph."""\n'
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        if u == v:\n"
            "            return 1\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n\n"
            "    best = n + 1\n"
            "    for s in range(n):\n"
            "        dist = [-1] * n\n"
            "        parent = [-1] * n\n"
            "        dist[s] = 0\n"
            "        q: Deque[int] = deque([s])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v in adj[u]:\n"
            "                if dist[v] == -1:\n"
            "                    dist[v] = dist[u] + 1\n"
            "                    parent[v] = u\n"
            "                    q.append(v)\n"
            "                elif parent[u] != v:\n"
            "                    cyc = dist[u] + dist[v] + 1\n"
            "                    if cyc < best:\n"
            "                        best = cyc\n"
            "    return -1 if best > n else best\n"
        ),
    },
    {
        "task_id": "graph_lca_euler_rmq",
        "category": "trees",
        "difficulty": "hard",
        "title": "O(1)-Query Lowest Common Ancestor via Euler Tour + Sparse Table RMQ",
        "prompt": (
            "Implement `EulerRMQLCA(n: int, edges: list[tuple[int, int]], root: int = 0)` preprocessing the tree "
            "in O(n log n) time and answering `lca(u: int, v: int) -> int` in strict O(1) time."
        ),
        "entrypoint": "EulerRMQLCA",
        "reference_complexity": "O(n log n) build, O(1) query, O(n log n) space",
        "tags": ["tree", "lca", "euler-tour", "sparse-table"],
        "tests": [
            "t = EulerRMQLCA(7, [(0,1),(0,2),(1,3),(1,4),(2,5),(2,6)], 0); assert t.lca(3, 4) == 1 and t.lca(3, 6) == 0 and t.lca(5, 2) == 2",
            "t = EulerRMQLCA(1, [], 0); assert t.lca(0, 0) == 0",
            "t = EulerRMQLCA(5, [(2,0),(2,1),(1,3),(3,4)], 2); assert t.lca(4, 0) == 2 and t.lca(4, 1) == 1",
        ],
        "reasoning": (
            "1. Iterative Euler tour records every visited node `euler` (length `2n - 1`) and `depth`, plus each "
            "node's `first_occ[u]`.\n"
            "2. The LCA of `u` and `v` is the node with minimum depth in `euler[first[u] .. first[v]]`!\n"
            "3. Build a Sparse Table over `euler` indices comparing `(depth, index)` so `lca(u, v)` resolves in "
            "strict O(1) with a single bit-length lookup and two table reads.\n"
            "4. Complexity: O(n log n) preprocess and O(1) query."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "class EulerRMQLCA:\n"
            '    """O(1)-query Lowest Common Ancestor via iterative Euler Tour + Sparse Table."""\n\n'
            "    def __init__(self, n: int, edges: List[Tuple[int, int]], root: int = 0) -> None:\n"
            "        adj: List[List[int]] = [[] for _ in range(n)]\n"
            "        for u, v in edges:\n"
            "            adj[u].append(v)\n"
            "            adj[v].append(u)\n\n"
            "        euler: List[int] = []\n"
            "        depths: List[int] = []\n"
            "        first = [-1] * n\n"
            "        stack: List[Tuple[int, int, int, int]] = [(root, -1, 0, 0)]\n"
            "        while stack:\n"
            "            u, p, d, ci = stack.pop()\n"
            "            if ci == 0:\n"
            "                first[u] = len(euler)\n"
            "                euler.append(u)\n"
            "                depths.append(d)\n"
            "            if ci < len(adj[u]):\n"
            "                v = adj[u][ci]\n"
            "                stack.append((u, p, d, ci + 1))\n"
            "                if v != p:\n"
            "                    stack.append((v, u, d + 1, 0))\n"
            "            elif p != -1:\n"
            "                euler.append(p)\n"
            "                depths.append(d - 1)\n\n"
            "        m = len(euler)\n"
            "        self._euler = euler\n"
            "        self._depths = depths\n"
            "        self._first = first\n"
            "        max_k = max(1, m.bit_length())\n"
            "        self._st = [list(range(m))]\n"
            "        for k in range(1, max_k):\n"
            "            prev = self._st[k - 1]\n"
            "            half = 1 << (k - 1)\n"
            "            limit = m - (1 << k) + 1\n"
            "            if limit <= 0:\n"
            "                break\n"
            "            row = [\n"
            "                prev[i] if depths[prev[i]] <= depths[prev[i + half]] else prev[i + half]\n"
            "                for i in range(limit)\n"
            "            ]\n"
            "            self._st.append(row)\n\n"
            "    def lca(self, u: int, v: int) -> int:\n"
            "        l, r = self._first[u], self._first[v]\n"
            "        if l > r:\n"
            "            l, r = r, l\n"
            "        k = (r - l + 1).bit_length() - 1\n"
            "        row = self._st[k]\n"
            "        i1 = row[l]\n"
            "        i2 = row[r - (1 << k) + 1]\n"
            "        best = i1 if self._depths[i1] <= self._depths[i2] else i2\n"
            "        return self._euler[best]\n"
        ),
    },
    {
        "task_id": "graph_01_mst_xor_components",
        "category": "graphs",
        "difficulty": "medium",
        "title": "MST on Complete Complement Graph (0-1 Edges Given as Forbidden Pairs)",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and a list of heavy-weight (`1`) edges `heavy_edges`, where EVERY "
            "pair NOT in `heavy_edges` has weight `0`, return the minimum spanning tree weight (equivalently "
            "`num_zero_components - 1`)."
        ),
        "entrypoint": "complement_zero_one_mst",
        "reference_complexity": "O(n + m log n) time, O(n + m) space",
        "tags": ["graph", "complement-graph", "bfs", "mst"],
        "tests": [
            "assert complement_zero_one_mst(6, [(0,1),(0,2),(0,3),(0,4),(0,5),(1,2)]) == 1",
            "assert complement_zero_one_mst(4, [(0,1),(1,2),(2,3)]) == 0",
            "assert complement_zero_one_mst(3, [(0,1),(1,2),(0,2)]) == 2",
        ],
        "reasoning": (
            "1. Complement edges have weight 0, while listed edges have weight 1 -> MST cost equals `components(0-graph) - 1`!\n"
            "2. Even when `n = 10^5` (too large to materialize O(n^2) complement edges), BFS over an `unvisited` set "
            "finds all 0-edge connected components in O(n + m) time: for each popped `u`, iterate `unvisited` and "
            "drop only vertices NOT in `adj_heavy[u]` into the queue — every rejected check consumes one `heavy_edge` "
            "and every accepted check removes a vertex from `unvisited` forever!\n"
            "3. Complexity: O(n + m) total work across all BFS steps!"
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Set, Tuple\n\n\n"
            "def complement_zero_one_mst(n: int, heavy_edges: List[Tuple[int, int]]) -> int:\n"
            '    """Compute 0-1 MST weight in O(n + m) without building complement edges."""\n'
            "    if n <= 1:\n"
            "        return 0\n"
            "    heavy: List[Set[int]] = [set() for _ in range(n)]\n"
            "    for u, v in heavy_edges:\n"
            "        heavy[u].add(v)\n"
            "        heavy[v].add(u)\n\n"
            "    unvisited = set(range(n))\n"
            "    comps = 0\n"
            "    for start in range(n):\n"
            "        if start not in unvisited:\n"
            "            continue\n"
            "        comps += 1\n"
            "        unvisited.remove(start)\n"
            "        q: Deque[int] = deque([start])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            hu = heavy[u]\n"
            "            nxt = [v for v in unvisited if v not in hu]\n"
            "            for v in nxt:\n"
            "                unvisited.remove(v)\n"
            "                q.append(v)\n"
            "    return comps - 1\n"
        ),
    },
    {
        "task_id": "graph_topological_kth_lex",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Minimum Time Parallel Semesters (DAG Longest Depth / Level Layers)",
        "prompt": (
            "Given `n` courses (`0..n-1`) and prerequisite pairs `[(pre, course), ...]` (at most `k` courses can "
            "be taken per semester? Wait: assume unlimited courses per semester -> wait, let's do exact **max `k` "
            "courses per semester** for small/general DAG? No, unlimited parallel semesters = longest chain length; "
            "or with `durations[i]` return earliest completion time of EVERY course `[eft_0, ..., eft_{n-1}]`, or `-1` on cycle)."
        ),
        "entrypoint": "course_earliest_finish",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["graph", "toposort", "dag", "scheduling"],
        "tests": [
            "assert course_earliest_finish([3, 2, 4, 1], [(0, 2), (1, 2), (2, 3)]) == [3, 2, 7, 8]",
            "assert course_earliest_finish([5, 10], []) == [5, 10]",
            "assert course_earliest_finish([1, 2], [(0, 1), (1, 0)]) == []",
        ],
        "reasoning": (
            "1. Compute indegrees and adjacency list; seed Kahn queue with zero-indegree courses initialized to "
            "`eft[u] = durations[u]`.\n"
            "2. Relax `eft[v] = max(eft[v], eft[u] + durations[v])` as each prerequisite finishes.\n"
            "3. If processed count `< n`, a prerequisite cycle exists -> return `[]`.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def course_earliest_finish(\n"
            "    durations: List[int],\n"
            "    prereqs: List[Tuple[int, int]],\n"
            ") -> List[int]:\n"
            '    """Compute earliest finish time for each course in a DAG, or [] on cycle."""\n'
            "    n = len(durations)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    indeg = [0] * n\n"
            "    for u, v in prereqs:\n"
            "        adj[u].append(v)\n"
            "        indeg[v] += 1\n\n"
            "    eft = list(durations)\n"
            "    q: Deque[int] = deque(i for i in range(n) if indeg[i] == 0)\n"
            "    done = 0\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        done += 1\n"
            "        for v in adj[u]:\n"
            "            cand = eft[u] + durations[v]\n"
            "            if cand > eft[v]:\n"
            "                eft[v] = cand\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                q.append(v)\n"
            "    return eft if done == n else []\n"
        ),
    },
    {
        "task_id": "graph_find_negative_cycle_nodes",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Extract an Actual Negative-Weight Cycle Sequence",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and directed weighted edges `[(u, v, w), ...]` (may be disconnected), "
            "return a list of vertices `[c_0, c_1, ..., c_k, c_0]` forming a negative-weight directed cycle if any "
            "exists anywhere in the graph, or `[]` if no negative cycle exists."
        ),
        "entrypoint": "extract_negative_cycle",
        "reference_complexity": "O(V * E) time, O(V) space",
        "tags": ["graph", "bellman-ford", "negative-cycle", "reconstruction"],
        "tests": [
            "cyc = extract_negative_cycle(4, [(0,1,1),(1,2,-2),(2,3,-2),(3,1,1)]); assert len(cyc) >= 3 and cyc[0] == cyc[-1]",
            "assert extract_negative_cycle(3, [(0,1,2),(1,2,3),(2,0,1)]) == []",
            "cyc = extract_negative_cycle(3, [(2,2,-1)]); assert cyc == [2, 2]",
        ],
        "reasoning": (
            "1. Initializing `dist = [0] * n` (all vertices start simultaneously at 0, equivalent to a virtual "
            "0-edge super-source) ensures disconnected negative cycles are detected without missing unreachable components!\n"
            "2. Run `n` Bellman-Ford passes tracking `parent[v] = u`. Record the last vertex `x` relaxed on the "
            "`n`-th pass; if `x == -1`, no negative cycle exists.\n"
            "3. Walk `parent` backward `n` times from `x` to guarantee landing inside the cycle itself, then trace "
            "around the cycle until returning to `start` and reverse to emit forward edge order.\n"
            "4. Complexity: O(V * E) time and O(V) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def extract_negative_cycle(n: int, edges: List[Tuple[int, int, int]]) -> List[int]:\n"
            '    """Find and reconstruct any directed negative-weight cycle, or return []."""\n'
            "    if n <= 0 or not edges:\n"
            "        return []\n"
            "    dist = [0] * n\n"
            "    parent = [-1] * n\n"
            "    last_relaxed = -1\n"
            "    for step in range(n):\n"
            "        last_relaxed = -1\n"
            "        for u, v, w in edges:\n"
            "            if dist[u] + w < dist[v]:\n"
            "                dist[v] = dist[u] + w\n"
            "                parent[v] = u\n"
            "                last_relaxed = v\n"
            "        if last_relaxed == -1:\n"
            "            return []\n\n"
            "    cur = last_relaxed\n"
            "    for _ in range(n):\n"
            "        cur = parent[cur]\n\n"
            "    cycle: List[int] = [cur]\n"
            "    node = parent[cur]\n"
            "    while node != cur:\n"
            "        cycle.append(node)\n"
            "        node = parent[node]\n"
            "    cycle.append(cur)\n"
            "    cycle.reverse()\n"
            "    return cycle\n"
        ),
    },
    {
        "task_id": "tree_binary_tree_max_path_sum",
        "category": "trees",
        "difficulty": "medium",
        "title": "Maximum Weight Path Between Any Two Nodes in a Tree",
        "prompt": (
            "Given node weights `weights` (may be negative) and undirected tree edges `[(u, v), ...]`, return the "
            "maximum possible sum of node weights along any simple path (containing at least 1 node)."
        ),
        "entrypoint": "tree_max_weight_path",
        "reference_complexity": "O(n) time and space",
        "tags": ["tree-dp", "path-sum", "iterative"],
        "tests": [
            "assert tree_max_weight_path([-10, 9, 20, 15, 7], [(0,1),(0,2),(2,3),(2,4)]) == 42",
            "assert tree_max_weight_path([-3, -5, -2], [(0,1),(1,2)]) == -2",
            "assert tree_max_weight_path([5], []) == 5",
        ],
        "reasoning": (
            "1. Iterative BFS topological order rooted at `0` avoids recursion limits.\n"
            "2. For each node `u` processed bottom-up, track the top-2 positive downward branch extensions `b1 >= b2 >= 0` "
            "from children: `through_u = weights[u] + b1 + b2` updates `global_best`, and `u` passes `weights[u] + b1` "
            "upward to its parent (clamped at 0 if negative).\n"
            "3. All-negative trees are handled accurately because `global_best` initializes to `max(weights)`.\n"
            "4. Complexity: O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def tree_max_weight_path(weights: List[int], edges: List[Tuple[int, int]]) -> int:\n"
            '    """Compute maximum non-empty simple path weight in a vertex-weighted tree."""\n'
            "    n = len(weights)\n"
            "    if n == 0:\n"
            "        raise ValueError('Tree must be non-empty')\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n\n"
            "    parent = [-1] * n\n"
            "    parent[0] = 0\n"
            "    order: List[int] = []\n"
            "    q: Deque[int] = deque([0])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            if parent[v] == -1:\n"
            "                parent[v] = u\n"
            "                q.append(v)\n\n"
            "    top1 = [0] * n\n"
            "    top2 = [0] * n\n"
            "    best = max(weights)\n"
            "    for u in reversed(order):\n"
            "        through = weights[u] + top1[u] + top2[u]\n"
            "        if through > best:\n"
            "            best = through\n"
            "        if u != 0:\n"
            "            down = weights[u] + top1[u]\n"
            "            if down > 0:\n"
            "                p = parent[u]\n"
            "                if down > top1[p]:\n"
            "                    top2[p] = top1[p]\n"
            "                    top1[p] = down\n"
            "                elif down > top2[p]:\n"
            "                    top2[p] = down\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "graph_maximum_density_bridges_2ecc",
        "category": "graphs",
        "difficulty": "hard",
        "title": "2-Edge-Connected Components (Bridge-Block Tree Condensation)",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and undirected edges `[(u, v), ...]` (parallel edges allowed), group "
            "vertices into 2-edge-connected components (maximal subsets with no bridge edge separating them) and "
            "return sorted component lists sorted by their smallest vertex."
        ),
        "entrypoint": "two_edge_connected_components",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["graph", "2ecc", "tarjan", "bridges"],
        "tests": [
            "assert two_edge_connected_components(5, [(0,1),(1,2),(2,0),(1,3),(3,4)]) == [[0, 1, 2], [3], [4]]",
            "assert two_edge_connected_components(3, [(0,1),(0,1),(1,2)]) == [[0, 1], [2]]",
            "assert two_edge_connected_components(3, []) == [[0], [1], [2]]",
        ],
        "reasoning": (
            "1. Run Tarjan's edge-ID-aware DFS pushing visited vertices onto a component stack.\n"
            "2. Because removing all bridge edges splits the graph into 2-edge-connected components, whenever "
            "`low[u] == tin[u]` (the edge from `u`'s parent is a bridge or `u` is a DFS root), popping the stack "
            "up to `u` yields one exact 2-ECC!\n"
            "3. Using `eid == parent_eid` handles parallel edges accurately (a double edge is NOT a bridge).\n"
            "4. Complexity: O(V + E) time and space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def two_edge_connected_components(n: int, edges: List[Tuple[int, int]]) -> List[List[int]]:\n"
            '    """Partition vertices into sorted 2-edge-connected components in O(V + E)."""\n'
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        adj[u].append((v, eid))\n"
            "        adj[v].append((u, eid))\n\n"
            "    tin = [-1] * n\n"
            "    low = [0] * n\n"
            "    timer = 0\n"
            "    stack: List[int] = []\n"
            "    comps: List[List[int]] = []\n\n"
            "    def dfs(u: int, parent_eid: int) -> None:\n"
            "        nonlocal timer\n"
            "        tin[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        stack.append(u)\n"
            "        for v, eid in adj[u]:\n"
            "            if eid == parent_eid:\n"
            "                continue\n"
            "            if tin[v] != -1:\n"
            "                if tin[v] < low[u]:\n"
            "                    low[u] = tin[v]\n"
            "            else:\n"
            "                dfs(v, eid)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "        if low[u] == tin[u]:\n"
            "            comp: List[int] = []\n"
            "            while True:\n"
            "                w = stack.pop()\n"
            "                comp.append(w)\n"
            "                if w == u:\n"
            "                    break\n"
            "            comp.sort()\n"
            "            comps.append(comp)\n\n"
            "    for i in range(n):\n"
            "        if tin[i] == -1:\n"
            "            dfs(i, -1)\n"
            "    comps.sort(key=lambda c: c[0])\n"
            "    return comps\n"
        ),
    },
    {
        "task_id": "graph_reconstruct_itinerary_tree_diameters",
        "category": "trees",
        "difficulty": "medium",
        "title": "Minimum Height Tree Roots (Tree Centers via Onion Leaf Peeling)",
        "prompt": (
            "Given a tree with `n` vertices (`0..n-1`) and undirected edges `[(u, v), ...]`, return a sorted "
            "list of all root vertices that minimize the resulting tree's height (the 1 or 2 tree centers)."
        ),
        "entrypoint": "find_tree_centers",
        "reference_complexity": "O(n) time and space",
        "tags": ["tree", "centers", "bfs", "toposort"],
        "tests": [
            "assert find_tree_centers(4, [(1,0),(1,2),(1,3)]) == [1]",
            "assert find_tree_centers(6, [(3,0),(3,1),(3,2),(3,4),(5,4)]) == [3, 4]",
            "assert find_tree_centers(1, []) == [0]",
            "assert find_tree_centers(2, [(0,1)]) == [0, 1]",
        ],
        "reasoning": (
            "1. Tree centers maximize minimum eccentricity and always consist of 1 vertex (even diameter) or 2 "
            "adjacent vertices (odd diameter).\n"
            "2. Peel leaves layer by layer (Kahn-style BFS starting from `deg == 1` vertices) decrementing "
            "remaining vertex count until `remaining <= 2`.\n"
            "3. Complexity: O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def find_tree_centers(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Find the 1 or 2 minimum-height root centers of a tree in O(n) time."""\n'
            "    if n <= 2:\n"
            "        return list(range(n))\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    deg = [0] * n\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
            "        deg[u] += 1\n"
            "        deg[v] += 1\n\n"
            "    leaves: Deque[int] = deque(i for i in range(n) if deg[i] == 1)\n"
            "    rem = n\n"
            "    while rem > 2:\n"
            "        layer = len(leaves)\n"
            "        rem -= layer\n"
            "        for _ in range(layer):\n"
            "            u = leaves.popleft()\n"
            "            for v in adj[u]:\n"
            "                deg[v] -= 1\n"
            "                if deg[v] == 1:\n"
            "                    leaves.append(v)\n"
            "    return sorted(leaves)\n"
        ),
    },
    {
        "task_id": "graph_sp_dial_bucket_dijkstra",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Dial's Bucketed Shortest Paths for Small Integer Weights",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed edges `[(u, v, w), ...]` with small non-negative integer "
            "weights `0 <= w <= max_w`, and `source`, return shortest distances `[dist_0, ...]` (`-1` if unreachable) "
            "in O(V * max_w + E) time using circular bucket queues instead of a heap."
        ),
        "entrypoint": "dial_shortest_paths",
        "reference_complexity": "O(V * max_w + E) time, O(V + max_w) space",
        "tags": ["graph", "dials-algorithm", "shortest-path", "buckets"],
        "tests": [
            "assert dial_shortest_paths(4, [(0,1,2),(0,2,5),(1,2,1),(2,3,3)], 0, 5) == [0, 2, 3, 6]",
            "assert dial_shortest_paths(3, [(0,1,0),(1,2,2)], 0, 2) == [0, 0, 2]",
            "assert dial_shortest_paths(3, [(0,1,1)], 0, 1) == [0, 1, -1]",
        ],
        "reasoning": (
            "1. When edge weights are bounded by small `max_w`, any active frontier distance in Dijkstra lies in "
            "`[cur_d, cur_d + max_w]`, fitting into a circular ring of `max_w + 1` bucket lists!\n"
            "2. Advance bucket pointer `idx` modulo `W + 1` scanning buckets in non-decreasing distance order, "
            "popping stale entries `d > dist[u]`, and inserting `nd` into `buckets[nd % (W + 1)]`.\n"
            "3. Track remaining settled/non-empty bucket count so unreachable vertices terminate cleanly.\n"
            "4. Complexity: O(V * max_w + E) time."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def dial_shortest_paths(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    source: int,\n"
            "    max_w: int,\n"
            ") -> List[int]:\n"
            '    """Compute shortest paths from source using Dial circular bucket queue."""\n'
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n\n"
            "    inf = 10**18\n"
            "    dist = [inf] * n\n"
            "    dist[source] = 0\n"
            "    mod = max_w + 1\n"
            "    buckets: List[Deque[Tuple[int, int]]] = [deque() for _ in range(mod)]\n"
            "    buckets[0].append((0, source))\n"
            "    active = 1\n"
            "    cur_d = 0\n\n"
            "    while active > 0:\n"
            "        b = buckets[cur_d % mod]\n"
            "        while b:\n"
            "            d, u = b.popleft()\n"
            "            active -= 1\n"
            "            if d > dist[u]:\n"
            "                continue\n"
            "            for v, w in adj[u]:\n"
            "                nd = d + w\n"
            "                if nd < dist[v]:\n"
            "                    dist[v] = nd\n"
            "                    buckets[nd % mod].append((nd, v))\n"
            "                    active += 1\n"
            "        cur_d += 1\n\n"
            "    return [-1 if d == inf else d for d in dist]\n"
        ),
    },
    {
        "task_id": "graph_bridges_tree_path_queries",
        "category": "trees",
        "difficulty": "medium",
        "title": "Tree Subtree Sizes & Edge-Removal Balance Split",
        "prompt": (
            "Given a vertex-weighted tree (`weights`, `edges`), find the minimum absolute difference "
            "`|sum(side_A) - sum(side_B)|` achievable by removing exactly one edge (returning `0` if `n <= 1`)."
        ),
        "entrypoint": "min_tree_partition_diff",
        "reference_complexity": "O(n) time and space",
        "tags": ["tree", "subtree-sum", "partition"],
        "tests": [
            "assert min_tree_partition_diff([1, 2, 3, 4], [(0,1),(1,2),(2,3)]) == 2",
            "assert min_tree_partition_diff([10, 5, 5], [(0,1),(1,2)]) == 0",
            "assert min_tree_partition_diff([42], []) == 0",
        ],
        "reasoning": (
            "1. Root at `0` with iterative BFS, compute bottom-up `sub_sum[u]` in reverse BFS order.\n"
            "2. Removing the edge above `u` (`u != 0`) splits the tree into sums `sub_sum[u]` and `total - sub_sum[u]`, "
            "with absolute difference `|total - 2 * sub_sum[u]|`.\n"
            "3. Take the minimum over all `u != 0`.\n"
            "4. Complexity: O(n) time and space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def min_tree_partition_diff(weights: List[int], edges: List[Tuple[int, int]]) -> int:\n"
            '    """Return minimum |sum(A) - sum(B)| after cutting one tree edge."""\n'
            "    n = len(weights)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n\n"
            "    parent = [-1] * n\n"
            "    parent[0] = 0\n"
            "    order: List[int] = []\n"
            "    q: Deque[int] = deque([0])\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            if parent[v] == -1:\n"
            "                parent[v] = u\n"
            "                q.append(v)\n\n"
            "    sub = list(weights)\n"
            "    for u in reversed(order[1:]):\n"
            "        sub[parent[u]] += sub[u]\n"
            "    total = sub[0]\n"
            "    return min(abs(total - 2 * sub[u]) for u in range(1, n))\n"
        ),
    },
    {
        "task_id": "graph_count_connected_grid_islands",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Distinct Island Shapes Under Translation (Canonical Relative Signatures)",
        "prompt": (
            "Given a 2D binary grid (`1` = land, `0` = water), return the number of DISTINCT 4-connected "
            "island shapes, where two islands have the same shape iff one can be translated (shifted without "
            "rotation/reflection) to match the other."
        ),
        "entrypoint": "count_distinct_islands",
        "reference_complexity": "O(R * C) time and space",
        "tags": ["grid", "dfs", "canonicalization", "hashing"],
        "tests": [
            "assert count_distinct_islands([[1,1,0,0,0],[1,1,0,0,0],[0,0,0,1,1],[0,0,0,1,1]]) == 1",
            "assert count_distinct_islands([[1,1,0,1,1],[1,0,0,0,0],[0,0,0,0,1],[1,1,0,1,1]]) == 3",
            "assert count_distinct_islands([]) == 0",
        ],
        "reasoning": (
            "1. Traverse land cells in row-major order so the anchor cell `(r0, c0)` where each flood-fill starts "
            "is uniquely determined (topmost, then leftmost cell of that island!).\n"
            "2. Explore in deterministic neighbor order (`D, U, R, L`) recording relative offsets `(r - r0, c - c0)` "
            "as a `tuple` into a `set` of canonical shapes.\n"
            "3. Two translated identical shapes ALWAYS visit cells in the exact same relative offset sequence -> equal tuples!\n"
            "4. Complexity: O(R * C) time and space."
        ),
        "code": (
            "from typing import List, Set, Tuple\n\n\n"
            "def count_distinct_islands(grid: List[List[int]]) -> int:\n"
            '    """Count translation-distinct 4-connected islands in a binary grid."""\n'
            "    if not grid or not grid[0]:\n"
            "        return 0\n"
            "    rows, cols = len(grid), len(grid[0])\n"
            "    vis = [[False] * cols for _ in range(rows)]\n"
            "    shapes: Set[Tuple[Tuple[int, int], ...]] = set()\n"
            "    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))\n\n"
            "    for r in range(rows):\n"
            "        for c in range(cols):\n"
            "            if grid[r][c] == 1 and not vis[r][c]:\n"
            "                vis[r][c] = True\n"
            "                stack = [(r, c)]\n"
            "                shape: List[Tuple[int, int]] = []\n"
            "                while stack:\n"
            "                    cr, cc = stack.pop()\n"
            "                    shape.append((cr - r, cc - c))\n"
            "                    for dr, dc in dirs:\n"
            "                        nr, nc = cr + dr, cc + dc\n"
            "                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1 and not vis[nr][nc]:\n"
            "                            vis[nr][nc] = True\n"
            "                            stack.append((nr, nc))\n"
            "                shapes.add(tuple(shape))\n"
            "    return len(shapes)\n"
        ),
    },
    {
        "task_id": "graph_floyd_k_length_paths",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Count Exact-Length K Walks Between Nodes via Matrix Exponentiation",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed adjacency edges `[(u, v), ...]`, `start`, `target`, and "
            "non-negative integer `k` (up to `10**9`), return the number of walks of EXACT length `k` from "
            "`start` to `target` modulo `10**9 + 7`."
        ),
        "entrypoint": "count_k_step_walks",
        "reference_complexity": "O(n^3 log k) time, O(n^2) space",
        "tags": ["graph", "matrix-exponentiation", "combinatorics"],
        "tests": [
            "assert count_k_step_walks(3, [(0,1),(1,2),(2,0)], 0, 0, 3) == 1",
            "assert count_k_step_walks(3, [(0,1),(0,2),(1,2),(2,1)], 0, 2, 2) == 1",
            "assert count_k_step_walks(2, [(0,1),(1,0)], 0, 0, 0) == 1",
            "assert count_k_step_walks(2, [(0,1),(1,0)], 0, 1, 1000001) == 1",
        ],
        "reasoning": (
            "1. The `(u, v)` entry of `A^k` (where `A` is the adjacency matrix) equals the exact count of walks "
            "of length `k` from `u` to `v`.\n"
            "2. Compute `A^k mod (10^9 + 7)` via binary exponentiation in O(n^3 log k) time (handling `k == 0` -> "
            "identity matrix `1 if start == target else 0`).\n"
            "3. Accumulate parallel edges if present by incrementing `A[u][v] += 1`.\n"
            "4. Complexity: O(n^3 log k) time and O(n^2) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def count_k_step_walks(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int]],\n"
            "    start: int,\n"
            "    target: int,\n"
            "    k: int,\n"
            ") -> int:\n"
            '    """Count directed walks of exact length k from start to target mod 1e9+7."""\n'
            "    if k == 0:\n"
            "        return 1 if start == target else 0\n"
            "    mod = 1_000_000_007\n"
            "    base = [[0] * n for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        base[u][v] = (base[u][v] + 1) % mod\n\n"
            "    def matmul(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:\n"
            "        res = [[0] * n for _ in range(n)]\n"
            "        for i in range(n):\n"
            "            ai = a[i]\n"
            "            ri = res[i]\n"
            "            for p in range(n):\n"
            "                aip = ai[p]\n"
            "                if aip == 0:\n"
            "                    continue\n"
            "                bp = b[p]\n"
            "                for j in range(n):\n"
            "                    if bp[j]:\n"
            "                        ri[j] = (ri[j] + aip * bp[j]) % mod\n"
            "        return res\n\n"
            "    res = [[1 if i == j else 0 for j in range(n)] for i in range(n)]\n"
            "    exp = k\n"
            "    while exp > 0:\n"
            "        if exp & 1:\n"
            "            res = matmul(res, base)\n"
            "        exp >>= 1\n"
            "        if exp:\n"
            "            base = matmul(base, base)\n"
            "    return res[start][target]\n"
        ),
    },
    {
        "task_id": "tree_serialize_nary_codec",
        "category": "trees",
        "difficulty": "easy",
        "title": "General N-ary Tree Lossless Serialization & Deserialization",
        "prompt": (
            "Given an N-ary tree represented as nested dicts `{'v': int, 'c': [child_dicts...]}` (or `None`), "
            "implement `nary_tree_roundtrip(root)` returning `(encoded_str, decoded_tree)`."
        ),
        "entrypoint": "nary_tree_roundtrip",
        "reference_complexity": "O(n) time and space",
        "tags": ["tree", "n-ary", "serialization"],
        "tests": [
            "s, out = nary_tree_roundtrip(None); assert out is None",
            "tr = {'v': 1, 'c': [{'v': 3, 'c': [{'v': 5, 'c': []}, {'v': 6, 'c': []}]}, {'v': 2, 'c': []}, {'v': 4, 'c': []}]}; s, out = nary_tree_roundtrip(tr); assert out == tr",
            "tr = {'v': -9, 'c': []}; s, out = nary_tree_roundtrip(tr); assert out == tr",
        ],
        "reasoning": (
            "1. Encode each node as `val,num_children` followed recursively by its children in preorder.\n"
            "2. Decoding consumes `(val, k)` from a token iterator and loops `k` times recursively building children.\n"
            "3. Edge cases: `None` -> `''`, single root with 0 children, multi-level variable branching.\n"
            "4. Complexity: O(n) time and space."
        ),
        "code": (
            "from typing import Any, Dict, Iterator, List, Optional, Tuple\n\n\n"
            "def nary_tree_roundtrip(\n"
            "    root: Optional[Dict[str, Any]],\n"
            ") -> Tuple[str, Optional[Dict[str, Any]]]:\n"
            '    """Serialize an N-ary tree losslessly and decode it back."""\n'
            "    if root is None:\n"
            "        return ('', None)\n"
            "    tokens: List[str] = []\n\n"
            "    def enc(node: Dict[str, Any]) -> None:\n"
            "        children = node.get('c', [])\n"
            "        tokens.append(str(node['v']))\n"
            "        tokens.append(str(len(children)))\n"
            "        for ch in children:\n"
            "            enc(ch)\n\n"
            "    enc(root)\n"
            "    encoded = ','.join(tokens)\n"
            "    it: Iterator[str] = iter(encoded.split(','))\n\n"
            "    def dec() -> Dict[str, Any]:\n"
            "        val = int(next(it))\n"
            "        cnt = int(next(it))\n"
            "        return {'v': val, 'c': [dec() for _ in range(cnt)]}\n\n"
            "    return (encoded, dec())\n"
        ),
    },
    {
        "task_id": "graph_min_span_forest_k_clusters",
        "category": "graphs",
        "difficulty": "easy",
        "title": "K-Clustering Maximum Spacing via Kruskal MST",
        "prompt": (
            "Given `n` points (`0..n-1`), pairwise undirected edge weights `[(u, v, dist), ...]`, and target "
            "number of clusters `k` (`1 <= k <= n`), partition points into `k` non-empty clusters maximizing "
            "the minimum distance between any two points in different clusters (return `0` if `k == n`)."
        ),
        "entrypoint": "max_spacing_k_clusters",
        "reference_complexity": "O(E log E) time, O(V) space",
        "tags": ["graph", "clustering", "kruskal", "dsu"],
        "tests": [
            "assert max_spacing_k_clusters(4, [(0,1,1),(2,3,2),(0,2,10),(1,3,12)], 2) == 10",
            "assert max_spacing_k_clusters(4, [(0,1,1),(2,3,2),(0,2,10)], 4) == 0",
            "assert max_spacing_k_clusters(3, [(0,1,4),(1,2,7),(0,2,5)], 1) == 0",
        ],
        "reasoning": (
            "1. Single-linkage clustering is mathematically dual to Kruskal's MST: merge closest components until "
            "`components == k`, and then the NEXT edge connecting two distinct components is the exact maximum spacing!\n"
            "2. For `k == n` or `k == 1`, there are either zero merges needed (`0` spacing if all edges?) Wait: for "
            "`k == n` return `0` (or lightest edge); for `k == 1` only 1 cluster exists so inter-cluster spacing is `0`.\n"
            "3. Complexity: O(E log E) time."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def max_spacing_k_clusters(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    k: int,\n"
            ") -> int:\n"
            '    """Compute maximum inter-cluster spacing for k clusters via Kruskal."""\n'
            "    if k <= 1 or k >= n or n <= 1:\n"
            "        return 0\n"
            "    parent = list(range(n))\n"
            "    comps = n\n\n"
            "    def find(x: int) -> int:\n"
            "        while parent[x] != x:\n"
            "            parent[x] = parent[parent[x]]\n"
            "            x = parent[x]\n"
            "        return x\n\n"
            "    for u, v, w in sorted(edges, key=lambda e: e[2]):\n"
            "        ru, rv = find(u), find(v)\n"
            "        if ru == rv:\n"
            "            continue\n"
            "        if comps == k:\n"
            "            return w\n"
            "        parent[rv] = ru\n"
            "        comps -= 1\n"
            "    return 0\n"
        ),
    },
    {
        "task_id": "graph_find_bridges_2_color_orientation",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Strong Orientation of a Bridged-Free Undirected Graph",
        "prompt": (
            "Given a connected bridgeless undirected graph (`n` vertices, `edges = [(u, v), ...]`), orient every "
            "edge as `(u, v)` or `(v, u)` so the resulting directed graph is strongly connected! Return the list "
            "of oriented edges, or `[]` if any bridge makes strong orientation impossible."
        ),
        "entrypoint": "orient_strongly_connected",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["graph", "robins-theorem", "bridges", "dfs"],
        "tests": [
            "ori = orient_strongly_connected(3, [(0,1),(1,2),(2,0)]); assert len(ori) == 3",
            "assert orient_strongly_connected(4, [(0,1),(1,2),(2,0),(2,3)]) == []",
            "ori = orient_strongly_connected(4, [(0,1),(1,2),(2,3),(3,0),(0,2)]); assert len(ori) == 5",
        ],
        "reasoning": (
            "1. Robbins' Theorem: a connected undirected graph has a strongly connected orientation iff it has ZERO bridges!\n"
            "2. Construction in a single Tarjan DFS pass: orient every DFS tree edge DOWNWARD `(u -> v)` and every "
            "back-edge UPWARD `(u -> ancestor)`, while verifying `low[v] <= tin[u]` for every tree child (no bridges!).\n"
            "3. Track visited edge IDs so each undirected edge is oriented once.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def orient_strongly_connected(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int]],\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Orient edges to make graph strongly connected (Robbins theorem), or []."""\n'
            "    if n <= 1:\n"
            "        return list(edges)\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        adj[u].append((v, eid))\n"
            "        adj[v].append((u, eid))\n\n"
            "    tin = [-1] * n\n"
            "    low = [0] * n\n"
            "    oriented = [False] * len(edges)\n"
            "    out: List[Tuple[int, int]] = []\n"
            "    timer = 0\n"
            "    has_bridge = False\n\n"
            "    def dfs(u: int, parent_eid: int) -> None:\n"
            "        nonlocal timer, has_bridge\n"
            "        tin[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        for v, eid in adj[u]:\n"
            "            if eid == parent_eid:\n"
            "                continue\n"
            "            if not oriented[eid]:\n"
            "                oriented[eid] = True\n"
            "                out.append((u, v))\n"
            "            if tin[v] != -1:\n"
            "                if tin[v] < low[u]:\n"
            "                    low[u] = tin[v]\n"
            "            else:\n"
            "                dfs(v, eid)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "                if low[v] > tin[u]:\n"
            "                    has_bridge = True\n\n"
            "    dfs(0, -1)\n"
            "    if has_bridge or any(t == -1 for t in tin):\n"
            "        return []\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "graph_count_triangles_chiba",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Exact Graph Triangle Count via Degree-Oriented Chiba-Nishizeki",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and simple undirected edges `[(u, v), ...]`, count the total number "
            "of 3-cycles (triangles) in O(E^(3/2)) time by orienting edges from lower-degree to higher-degree."
        ),
        "entrypoint": "count_triangles",
        "reference_complexity": "O(E sqrt(E)) time, O(V + E) space",
        "tags": ["graph", "triangles", "chiba-nishizeki"],
        "tests": [
            "assert count_triangles(4, [(0,1),(1,2),(2,0),(2,3),(3,0)]) == 2",
            "assert count_triangles(4, [(0,1),(1,2),(2,3),(3,0)]) == 0",
            "assert count_triangles(4, [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]) == 4",
        ],
        "reasoning": (
            "1. Orient every undirected edge `{u, v}` from `(deg[u], u) < (deg[v], v)` to the higher-degree endpoint.\n"
            "2. Fundamental Chiba-Nishizeki bound: every vertex in the resulting DAG has out-degree `<= sqrt(2E)`!\n"
            "3. For each vertex `u`, mark its out-neighbors `w`, then iterate `v in out[u]` and `w in out[v]` counting "
            "hits in the mark array — each triangle `{u, v, w}` has a unique topological ordering and is counted exactly once!\n"
            "4. Complexity: O(E^(3/2)) time and O(V + E) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def count_triangles(n: int, edges: List[Tuple[int, int]]) -> int:\n"
            '    """Count triangles in a simple undirected graph in O(E^(3/2)) time."""\n'
            "    deg = [0] * n\n"
            "    norm_edges = {(u, v) if u < v else (v, u) for u, v in edges if u != v}\n"
            "    for u, v in norm_edges:\n"
            "        deg[u] += 1\n"
            "        deg[v] += 1\n\n"
            "    dag: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in norm_edges:\n"
            "        if (deg[u], u) < (deg[v], v):\n"
            "            dag[u].append(v)\n"
            "        else:\n"
            "            dag[v].append(u)\n\n"
            "    mark = [-1] * n\n"
            "    total = 0\n"
            "    for u in range(n):\n"
            "        for w in dag[u]:\n"
            "            mark[w] = u\n"
            "        for v in dag[u]:\n"
            "            for w in dag[v]:\n"
            "                if mark[w] == u:\n"
            "                    total += 1\n"
            "    return total\n"
        ),
    },
    {
        "task_id": "tree_diameter_weighted_endpoints",
        "category": "trees",
        "difficulty": "easy",
        "title": "Reconstruct Diameter Node Path of a Tree",
        "prompt": (
            "Given `n >= 1` vertices (`0..n-1`) and unweighted tree edges `[(u, v), ...]`, return a longest "
            "simple path `[v_0, v_1, ..., v_k]` in the tree."
        ),
        "entrypoint": "tree_diameter_path",
        "reference_complexity": "O(n) time and space",
        "tags": ["tree", "diameter", "bfs", "reconstruction"],
        "tests": [
            "p = tree_diameter_path(5, [(0,1),(1,2),(2,3),(1,4)]); assert len(p) == 4 and p[0] in (0, 4) and p[-1] == 3 or (p[0] == 3 and p[-1] in (0, 4))",
            "assert tree_diameter_path(1, []) == [0]",
            "assert tree_diameter_path(2, [(0, 1)]) in ([0, 1], [1, 0])",
        ],
        "reasoning": (
            "1. BFS 1 from `0` finds farthest vertex `a`.\n"
            "2. BFS 2 from `a` recording `parent` finds farthest vertex `b`.\n"
            "3. Backtrack `parent` from `b` back to `a` and reverse to emit the complete diameter path.\n"
            "4. Complexity: O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def tree_diameter_path(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Return a longest simple path in an unweighted tree in O(n) time."""\n'
            "    if n <= 1:\n"
            "        return [0] if n == 1 else []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n\n"
            "    def bfs(start: int) -> Tuple[int, List[int]]:\n"
            "        parent = [-2] * n\n"
            "        parent[start] = -1\n"
            "        q: Deque[int] = deque([start])\n"
            "        last = start\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            last = u\n"
            "            for v in adj[u]:\n"
            "                if parent[v] == -2:\n"
            "                    parent[v] = u\n"
            "                    q.append(v)\n"
            "        return (last, parent)\n\n"
            "    end_a, _ = bfs(0)\n"
            "    end_b, parent = bfs(end_a)\n"
            "    path: List[int] = []\n"
            "    cur = end_b\n"
            "    while cur != -1:\n"
            "        path.append(cur)\n"
            "        cur = parent[cur]\n"
            "    path.reverse()\n"
            "    return path\n"
        ),
    },
    {
        "task_id": "graph_sp_01_matrix_min_cost_path",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Minimum Cost Grid Path with Directional Arrows (0-1 BFS)",
        "prompt": (
            "Given an `m x n` grid where each cell holds `'R'`, `'L'`, `'D'`, or `'U'` indicating a FREE (cost 0) "
            "move in that direction, while moving in any of the other 3 in-bounds directions costs `1` (modifying "
            "the sign), return the minimum cost to reach `(m - 1, n - 1)` from `(0, 0)`."
        ),
        "entrypoint": "min_cost_grid_arrows",
        "reference_complexity": "O(m * n) time and space",
        "tags": ["grid", "0-1-bfs", "deque", "shortest-path"],
        "tests": [
            "assert min_cost_grid_arrows([['R','R','R'],['L','L','L'],['R','R','R']]) == 2",
            "assert min_cost_grid_arrows([['R','R','D'],['D','L','D'],['R','R','R']]) == 0",
            "assert min_cost_grid_arrows([['R']]) == 0",
        ],
        "reasoning": (
            "1. Every cell `(r, c)` has up to 4 outgoing transitions: cost `0` along its arrow and cost `1` along "
            "the remaining 3 directions.\n"
            "2. Run 0-1 BFS with a `deque`: push 0-cost moves via `appendleft` and 1-cost moves via `append`.\n"
            "3. Popping `(m - 1, n - 1)` immediately returns the global minimum cost.\n"
            "4. Complexity: O(m * n) time and O(m * n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def min_cost_grid_arrows(grid: List[List[str]]) -> int:\n"
            '    """Compute min arrow modifications to walk (0,0)->(m-1,n-1) via 0-1 BFS."""\n'
            "    rows, cols = len(grid), len(grid[0])\n"
            "    inf = 10**9\n"
            "    dist = [[inf] * cols for _ in range(rows)]\n"
            "    dist[0][0] = 0\n"
            "    dq: Deque[Tuple[int, int]] = deque([(0, 0)])\n"
            "    moves = (('R', 0, 1), ('L', 0, -1), ('D', 1, 0), ('U', -1, 0))\n\n"
            "    while dq:\n"
            "        r, c = dq.popleft()\n"
            "        if r == rows - 1 and c == cols - 1:\n"
            "            return dist[r][c]\n"
            "        cur_d = dist[r][c]\n"
            "        arrow = grid[r][c]\n"
            "        for sym, dr, dc in moves:\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < rows and 0 <= nc < cols:\n"
            "                w = 0 if sym == arrow else 1\n"
            "                nd = cur_d + w\n"
            "                if nd < dist[nr][nc]:\n"
            "                    dist[nr][nc] = nd\n"
            "                    if w == 0:\n"
            "                        dq.appendleft((nr, nc))\n"
            "                    else:\n"
            "                        dq.append((nr, nc))\n"
            "    return dist[rows - 1][cols - 1]\n"
        ),
    },
    {
        "task_id": "graph_count_bridges_online_dsu",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Dynamic Bridge Count Under Edge Additions (2-ECC Forest Compression)",
        "prompt": (
            "Given `n` isolated vertices (`0..n-1`) and a stream of undirected edges `[(u, v), ...]`, return a "
            "list containing the total number of bridge edges remaining in the graph after each edge addition."
        ),
        "entrypoint": "track_bridge_count",
        "reference_complexity": "O((n + m) log n) amortized time, O(n) space",
        "tags": ["graph", "dynamic-bridges", "dsu", "2ecc"],
        "tests": [
            "assert track_bridge_count(4, [(0,1),(1,2),(2,0),(2,3)]) == [1, 2, 0, 1]",
            "assert track_bridge_count(3, [(0,1),(0,1)]) == [1, 0]",
            "assert track_bridge_count(3, [(0,1),(1,2),(0,2)]) == [1, 2, 0]",
        ],
        "reasoning": (
            "1. Maintain two DSU structures: `cc` (connected components) and `bcc` (2-edge-connected components), plus "
            "a spanning forest parent array `par` rooted arbitrarily.\n"
            "2. Adding `(u, v)`:\n"
            "   - Let `bu, bv = find_bcc(u), find_bcc(v)`. If `bu == bv`, no change.\n"
            "   - If `find_cc(bu) != find_cc(bv)` (different trees): link the smaller CC tree under the larger by "
            "re-rooting its `par` links, merge `cc`, and increment `bridges += 1`.\n"
            "   - Else (`bu != bv` in the SAME CC): walk `bu` and `bv` simultaneously upward to their LCA inside the "
            "BCC forest, collapsing EVERY bridge edge on that cycle into one BCC supernode and decrementing `bridges`!\n"
            "3. Amortized cost is near-linear because every collapsed bridge disappears forever.\n"
            "4. Complexity: O((n + m) log n) amortized time, O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def track_bridge_count(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Track exact bridge count online under undirected edge additions."""\n'
            "    bcc = list(range(n))\n"
            "    cc = list(range(n))\n"
            "    cc_size = [1] * n\n"
            "    par = [-1] * n\n"
            "    bridges = 0\n"
            "    out: List[int] = []\n\n"
            "    def find_bcc(x: int) -> int:\n"
            "        while bcc[x] != x:\n"
            "            bcc[x] = bcc[bcc[x]]\n"
            "            x = bcc[x]\n"
            "        return x\n\n"
            "    def find_cc(x: int) -> int:\n"
            "        while cc[x] != x:\n"
            "            cc[x] = cc[cc[x]]\n"
            "            x = cc[x]\n"
            "        return x\n\n"
            "    def make_root(v: int) -> None:\n"
            "        root = v\n"
            "        child = -1\n"
            "        while root != -1:\n"
            "            p = find_bcc(par[root]) if par[root] != -1 else -1\n"
            "            par[root] = child\n"
            "            cc[root] = v\n"
            "            child = root\n"
            "            root = p\n\n"
            "    seen_iter = 0\n"
            "    last_visit = [0] * n\n\n"
            "    for u, v in edges:\n"
            "        a = find_bcc(u)\n"
            "        b = find_bcc(v)\n"
            "        if a != b:\n"
            "            ca, cb = find_cc(a), find_cc(b)\n"
            "            if ca != cb:\n"
            "                bridges += 1\n"
            "                if cc_size[ca] > cc_size[cb]:\n"
            "                    a, b = b, a\n"
            "                    ca, cb = cb, ca\n"
            "                make_root(a)\n"
            "                par[a] = b\n"
            "                cc[a] = cb\n"
            "                cc_size[cb] += cc_size[ca]\n"
            "            else:\n"
            "                seen_iter += 1\n"
            "                path_a: List[int] = []\n"
            "                path_b: List[int] = []\n"
            "                ca_ptr, cb_ptr = a, b\n"
            "                lca = -1\n"
            "                while lca == -1:\n"
            "                    if ca_ptr != -1:\n"
            "                        ca_ptr = find_bcc(ca_ptr)\n"
            "                        path_a.append(ca_ptr)\n"
            "                        if last_visit[ca_ptr] == seen_iter:\n"
            "                            lca = ca_ptr\n"
            "                            break\n"
            "                        last_visit[ca_ptr] = seen_iter\n"
            "                        ca_ptr = par[ca_ptr]\n"
            "                    if cb_ptr != -1:\n"
            "                        cb_ptr = find_bcc(cb_ptr)\n"
            "                        path_b.append(cb_ptr)\n"
            "                        if last_visit[cb_ptr] == seen_iter:\n"
            "                            lca = cb_ptr\n"
            "                            break\n"
            "                        last_visit[cb_ptr] = seen_iter\n"
            "                        cb_ptr = par[cb_ptr]\n"
            "                for x in path_a:\n"
            "                    if x == lca:\n"
            "                        break\n"
            "                    bcc[x] = lca\n"
            "                    bridges -= 1\n"
            "                for x in path_b:\n"
            "                    if x == lca:\n"
            "                        break\n"
            "                    bcc[x] = lca\n"
            "                    bridges -= 1\n"
            "        out.append(bridges)\n"
            "    return out\n"
        ),
    },
]
