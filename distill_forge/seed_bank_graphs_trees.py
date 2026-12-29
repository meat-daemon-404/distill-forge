"""Curated hard Graph, Flow, Tree & Shortest-Path seeds (17 problems)."""

from __future__ import annotations

from typing import Any

GRAPHS_TREES_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "graph_dinic_max_flow",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Maximum Network Flow via Dinic's Algorithm",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed edges `(u, v, capacity)` with non-negative integer "
            "capacities, `source`, and `sink`, return the maximum flow from `source` to `sink`."
        ),
        "entrypoint": "dinic_max_flow",
        "reference_complexity": "O(V^2 * E) worst-case, O(E sqrt(V)) on unit networks, O(V + E) space",
        "tags": ["graph", "max-flow", "dinic", "network-flow"],
        "tests": [
            "assert dinic_max_flow(4, [(0, 1, 3), (0, 2, 2), (1, 2, 1), (1, 3, 2), (2, 3, 3)], 0, 3) == 5",
            "assert dinic_max_flow(6, [(0,1,16),(0,2,13),(1,2,10),(2,1,4),(1,3,12),(3,2,9),(2,4,14),(4,3,7),(3,5,20),(4,5,4)], 0, 5) == 23",
            "assert dinic_max_flow(3, [(0, 1, 5)], 0, 2) == 0",
            "assert dinic_max_flow(2, [(0, 1, 4), (0, 1, 6)], 0, 1) == 10",
            "assert dinic_max_flow(1, [], 0, 0) == 0",
        ],
        "reasoning": (
            "1. Dinic's algorithm repeatedly builds a BFS level graph (shortest residual distance from `source`) "
            "and pushes a full blocking flow using DFS with the current-arc optimization (`ptr[u]` avoids "
            "re-scanning exhausted edges within the same level phase).\n"
            "2. Store residual edges as `[to, rev_index, cap]` so pushing `f` along `(u -> v)` decrements "
            "`edge[2] -= f` and increments reverse edge `adj[v][rev][2] += f` in O(1).\n"
            "3. Invariant: each BFS phase strictly increases `level[sink]`, bounding phases by at most `V - 1`.\n"
            "4. Edge cases: `source == sink` returns 0; parallel edges sum cleanly; disconnected sink returns 0.\n"
            "5. Complexity: O(V^2 * E) general time (much faster in practice), O(V + E) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def dinic_max_flow(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    source: int,\n"
            "    sink: int,\n"
            ") -> int:\n"
            '    """Compute maximum s-t flow using Dinic level graph + current-arc DFS."""\n'
            "    if source == sink or n <= 1:\n"
            "        return 0\n"
            "    adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, cap in edges:\n"
            "        if cap <= 0:\n"
            "            continue\n"
            "        fwd = [v, len(adj[v]), cap]\n"
            "        bwd = [u, len(adj[u]), 0]\n"
            "        adj[u].append(fwd)\n"
            "        adj[v].append(bwd)\n\n"
            "    total_flow = 0\n"
            "    inf = 10**18\n\n"
            "    while True:\n"
            "        level = [-1] * n\n"
            "        level[source] = 0\n"
            "        q: Deque[int] = deque([source])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v, _rev, cap in adj[u]:\n"
            "                if cap > 0 and level[v] == -1:\n"
            "                    level[v] = level[u] + 1\n"
            "                    q.append(v)\n"
            "        if level[sink] == -1:\n"
            "            break\n\n"
            "        ptr = [0] * n\n\n"
            "        def dfs(u: int, pushed: int) -> int:\n"
            "            if u == sink or pushed == 0:\n"
            "                return pushed\n"
            "            edges_u = adj[u]\n"
            "            while ptr[u] < len(edges_u):\n"
            "                e = edges_u[ptr[u]]\n"
            "                v, rev, cap = e[0], e[1], e[2]\n"
            "                if cap > 0 and level[v] == level[u] + 1:\n"
            "                    tr = dfs(v, pushed if pushed < cap else cap)\n"
            "                    if tr > 0:\n"
            "                        e[2] -= tr\n"
            "                        adj[v][rev][2] += tr\n"
            "                        return tr\n"
            "                ptr[u] += 1\n"
            "            return 0\n\n"
            "        while True:\n"
            "            pushed = dfs(source, inf)\n"
            "            if pushed == 0:\n"
            "                break\n"
            "            total_flow += pushed\n"
            "    return total_flow\n"
        ),
    },
    {
        "task_id": "graph_tarjan_bridges",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Critical Connections (Bridges) in Undirected Graph",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and undirected edges `[(u, v), ...]` (may be disconnected or "
            "contain parallel edges), return a sorted list of all bridge edges `(min(u, v), max(u, v))` "
            "whose removal increases the number of connected components."
        ),
        "entrypoint": "find_bridges",
        "reference_complexity": "O(V + E) time, O(V + E) space",
        "tags": ["graph", "tarjan", "bridges", "dfs"],
        "tests": [
            "assert find_bridges(4, [(0, 1), (1, 2), (2, 0), (1, 3)]) == [(1, 3)]",
            "assert find_bridges(4, [(0, 1), (1, 2), (2, 3)]) == [(0, 1), (1, 2), (2, 3)]",
            "assert find_bridges(2, [(0, 1), (0, 1)]) == []",
            "assert find_bridges(3, [(0, 1), (1, 2), (2, 0)]) == []",
            "assert find_bridges(5, [(0, 1), (2, 3), (3, 4), (4, 2)]) == [(0, 1)]",
        ],
        "reasoning": (
            "1. Tarjan's bridge algorithm computes DFS discovery time `tin[u]` and lowest ancestor discovery "
            "time `low[u]` reachable from `u`'s subtree via at most one back-edge. A tree edge `(u, v)` is "
            "a bridge iff `low[v] > tin[u]`.\n"
            "2. Parallel-edge subtlety: skipping the parent by vertex ID `v == parent` fails when two parallel "
            "edges exist between `u` and `parent`! Instead, identify edges by `edge_id` and skip only `eid == parent_eid`.\n"
            "3. Loop across all vertices `0..n-1` so bridges in every connected component are discovered.\n"
            "4. Edge cases: parallel edges (never a bridge), disconnected components, empty graph, cycles.\n"
            "5. Complexity: O(V + E) time and O(V + E) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def find_bridges(n: int, edges: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Find all bridge edges in an undirected graph (handling parallel edges)."""\n'
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        adj[u].append((v, eid))\n"
            "        adj[v].append((u, eid))\n\n"
            "    tin = [-1] * n\n"
            "    low = [0] * n\n"
            "    timer = 0\n"
            "    bridges: List[Tuple[int, int]] = []\n\n"
            "    def dfs(u: int, parent_eid: int) -> None:\n"
            "        nonlocal timer\n"
            "        tin[u] = low[u] = timer\n"
            "        timer += 1\n"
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
            "                if low[v] > tin[u]:\n"
            "                    bridges.append((u, v) if u < v else (v, u))\n\n"
            "    for i in range(n):\n"
            "        if tin[i] == -1:\n"
            "            dfs(i, -1)\n"
            "    bridges.sort()\n"
            "    return bridges\n"
        ),
    },
    {
        "task_id": "graph_bellman_ford_neg_cycle",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Bellman-Ford Shortest Paths with Negative Cycle Detection",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed weighted edges `(u, v, w)` (weights may be negative), "
            "and `source`, return a list `dist` of length `n` (`None` for unreachable vertices). If a "
            "negative-weight cycle is reachable from `source`, return `None`."
        ),
        "entrypoint": "bellman_ford",
        "reference_complexity": "O(V * E) time, O(V) space",
        "tags": ["graph", "bellman-ford", "negative-cycle"],
        "tests": [
            "assert bellman_ford(4, [(0,1,4),(0,2,5),(1,2,-3),(2,3,2)], 0) == [0, 4, 1, 3]",
            "assert bellman_ford(3, [(0,1,1),(1,2,-1),(2,0,-1)], 0) is None",
            "assert bellman_ford(4, [(0,1,2),(2,3,-5),(3,2,-5)], 0) == [0, 2, None, None]",
            "assert bellman_ford(1, [], 0) == [0]",
            "assert bellman_ford(3, [(0,1,-2),(1,2,-3)], 0) == [0, -2, -5]",
        ],
        "reasoning": (
            "1. Any simple shortest path in an `n`-vertex graph uses at most `n - 1` edges. Relaxing all "
            "edges `n - 1` times from `dist[source] = 0` settles all shortest distances when no reachable "
            "negative cycle exists.\n"
            "2. Early exit: if an entire relaxation pass makes zero updates, we can stop immediately!\n"
            "3. Negative cycle check: on the `n`-th pass, if ANY edge `(u, v, w)` with reachable `u` "
            "(`dist[u] is not None`) still satisfies `dist[u] + w < dist[v]`, a negative cycle is reachable "
            "from `source` -> return `None`. Notice unreachable negative cycles are correctly ignored!\n"
            "4. Edge cases: unreachable vertices (`None`), negative edges without cycles, disconnected negative cycles.\n"
            "5. Complexity: O(V * E) worst-case time, O(V) space."
        ),
        "code": (
            "from typing import List, Optional, Tuple\n\n\n"
            "def bellman_ford(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    source: int,\n"
            ") -> Optional[List[Optional[int]]]:\n"
            '    """Compute shortest distances from source, returning None on reachable negative cycle."""\n'
            "    dist: List[Optional[int]] = [None] * n\n"
            "    dist[source] = 0\n"
            "    for step in range(n):\n"
            "        updated = False\n"
            "        for u, v, w in edges:\n"
            "            du = dist[u]\n"
            "            if du is None:\n"
            "                continue\n"
            "            cand = du + w\n"
            "            dv = dist[v]\n"
            "            if dv is None or cand < dv:\n"
            "                if step == n - 1:\n"
            "                    return None\n"
            "                dist[v] = cand\n"
            "                updated = True\n"
            "        if not updated:\n"
            "            break\n"
            "    return dist\n"
        ),
    },
    {
        "task_id": "graph_floyd_warshall_all_pairs",
        "category": "graphs",
        "difficulty": "medium",
        "title": "All-Pairs Shortest Paths (Floyd-Warshall)",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and directed weighted edges `(u, v, w)` (no negative cycles), "
            "return an `n x n` matrix where entry `[i][j]` is the shortest distance from `i` to `j`, "
            "or `None` if `j` is unreachable from `i`."
        ),
        "entrypoint": "floyd_warshall",
        "reference_complexity": "O(V^3) time, O(V^2) space",
        "tags": ["graph", "floyd-warshall", "all-pairs"],
        "tests": [
            "assert floyd_warshall(3, [(0,1,4),(0,2,11),(1,2,2),(2,0,3)]) == [[0,4,6],[5,0,2],[3,7,0]]",
            "assert floyd_warshall(3, [(0,1,5)]) == [[0,5,None],[None,0,None],[None,None,0]]",
            "assert floyd_warshall(2, [(0,1,10),(0,1,3)]) == [[0,3],[None,0]]",
            "assert floyd_warshall(1, []) == [[0]]",
            "assert floyd_warshall(3, [(0,1,2),(1,2,-1)]) == [[0,2,1],[None,0,-1],[None,None,0]]",
        ],
        "reasoning": (
            "1. Floyd-Warshall uses dynamic programming over intermediate vertex set `{0..k}`: "
            "`dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])`.\n"
            "2. Initialize diagonal `dist[i][i] = 0`, all other entries to `INF`, and relax parallel edges by "
            "taking `min(dist[u][v], w)` during initialization.\n"
            "3. Guard `if dist[i][k] == INF: continue` inside the inner loop to skip unreachable pairs cleanly "
            "and avoid `INF + negative_weight` corruption.\n"
            "4. Convert remaining `INF` entries to `None` before returning.\n"
            "5. Edge cases: parallel edges, negative weights without negative cycles, isolated nodes. "
            "Complexity: O(V^3) time, O(V^2) space."
        ),
        "code": (
            "from typing import List, Optional, Tuple\n\n\n"
            "def floyd_warshall(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            ") -> List[List[Optional[int]]]:\n"
            '    """Compute all-pairs shortest path matrix via Floyd-Warshall."""\n'
            "    inf = 10**30\n"
            "    dist = [[inf] * n for _ in range(n)]\n"
            "    for i in range(n):\n"
            "        dist[i][i] = 0\n"
            "    for u, v, w in edges:\n"
            "        if w < dist[u][v]:\n"
            "            dist[u][v] = w\n\n"
            "    for k in range(n):\n"
            "        dk = dist[k]\n"
            "        for i in range(n):\n"
            "            dik = dist[i][k]\n"
            "            if dik == inf:\n"
            "                continue\n"
            "            di = dist[i]\n"
            "            for j in range(n):\n"
            "                dkj = dk[j]\n"
            "                if dkj != inf and dik + dkj < di[j]:\n"
            "                    di[j] = dik + dkj\n\n"
            "    return [[None if v == inf else v for v in row] for row in dist]\n"
        ),
    },
    {
        "task_id": "graph_hierholzer_euler_path",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Lexicographically Smallest Eulerian Path (Hierholzer's Algorithm)",
        "prompt": (
            "Given a list of directed tickets/edges `[(src, dst), ...]` and a starting node `start`, "
            "reconstruct the lexicographically smallest itinerary using EVERY edge exactly once (assuming "
            "at least one valid Eulerian path from `start` exists)."
        ),
        "entrypoint": "eulerian_itinerary",
        "reference_complexity": "O(E log E) time, O(V + E) space",
        "tags": ["graph", "hierholzer", "eulerian-path"],
        "tests": [
            "assert eulerian_itinerary([('MUC','LHR'),('JFK','MUC'),('SFO','SJC'),('LHR','SFO')], 'JFK') == ['JFK','MUC','LHR','SFO','SJC']",
            "assert eulerian_itinerary([('JFK','SFO'),('JFK','ATL'),('SFO','ATL'),('ATL','JFK'),('ATL','SFO')], 'JFK') == ['JFK','ATL','JFK','SFO','ATL','SFO']",
            "assert eulerian_itinerary([('JFK','KUL'),('JFK','NRT'),('NRT','JFK')], 'JFK') == ['JFK','NRT','JFK','KUL']",
            "assert eulerian_itinerary([], 'JFK') == ['JFK']",
            "assert eulerian_itinerary([('A','B'),('B','A'),('A','C')], 'A') == ['A','B','A','C']",
        ],
        "reasoning": (
            "1. Greedy forward traversal fails when a lexicographically smaller edge leads into a dead end "
            "before traversing a loop (e.g. `JFK -> KUL` dead-end vs `JFK -> NRT -> JFK`).\n"
            "2. Hierholzer's post-order algorithm solves this cleanly: sort each node's outgoing neighbors in "
            "REVERSE lexicographical order so `list.pop()` pops the smallest neighbor in O(1).\n"
            "3. Iterative DFS stack: while top node `u` has outgoing edges, push `adj[u].pop()`; when `u` is "
            "stuck (all its outgoing edges consumed), pop `u` onto `route`. Reversing `route` yields the exact "
            "lexicographically smallest Eulerian path!\n"
            "4. Edge cases: empty edges -> `[start]`, duplicate edges, dead-end branch before cycle.\n"
            "5. Complexity: Sorting edges takes O(E log E); Hierholzer stack traversal is O(E); O(V + E) space."
        ),
        "code": (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def eulerian_itinerary(edges: List[Tuple[str, str]], start: str) -> List[str]:\n"
            '    """Return lexicographically smallest Eulerian path starting at start."""\n'
            "    adj: Dict[str, List[str]] = defaultdict(list)\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "    for u in adj:\n"
            "        adj[u].sort(reverse=True)\n\n"
            "    stack = [start]\n"
            "    route: List[str] = []\n"
            "    while stack:\n"
            "        u = stack[-1]\n"
            "        if adj[u]:\n"
            "            stack.append(adj[u].pop())\n"
            "        else:\n"
            "            route.append(stack.pop())\n"
            "    route.reverse()\n"
            "    return route\n"
        ),
    },
    {
        "task_id": "graph_hopcroft_karp_matching",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Maximum Bipartite Matching via Hopcroft-Karp",
        "prompt": (
            "Given `n_left` left vertices (`0..n_left-1`), `n_right` right vertices (`0..n_right-1`), "
            "and bipartite edges `[(u, v), ...]`, return the size of the maximum cardinality matching."
        ),
        "entrypoint": "max_bipartite_matching",
        "reference_complexity": "O(E sqrt(V)) time, O(V + E) space",
        "tags": ["graph", "bipartite-matching", "hopcroft-karp"],
        "tests": [
            "assert max_bipartite_matching(3, 3, [(0,0),(0,1),(1,1),(2,1),(2,2)]) == 3",
            "assert max_bipartite_matching(3, 2, [(0,0),(1,0),(2,0)]) == 1",
            "assert max_bipartite_matching(4, 4, [(0,0),(0,1),(1,0),(2,1),(2,2),(3,2),(3,3)]) == 4",
            "assert max_bipartite_matching(2, 2, []) == 0",
            "assert max_bipartite_matching(0, 5, []) == 0",
        ],
        "reasoning": (
            "1. Kuhn's DFS augmenting path takes O(V * E). Hopcroft-Karp achieves O(E sqrt(V)) by finding "
            "a maximal set of shortest vertex-disjoint augmenting paths in each BFS + multi-DFS phase.\n"
            "2. BFS layers all free left vertices at `dist[u] = 0`, stepping `u -> v -> pair_v[v]` across "
            "matched edges to find the shortest augmenting path length.\n"
            "3. DFS then searches along strictly increasing `dist` layers, matching free pairs and marking "
            "dead left vertices with `dist[u] = INF` so no dead branch is revisited in the phase.\n"
            "4. Edge cases: empty sides, no edges, asymmetric left/right counts.\n"
            "5. Complexity: O(E sqrt(V)) time and O(V + E) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def max_bipartite_matching(\n"
            "    n_left: int,\n"
            "    n_right: int,\n"
            "    edges: List[Tuple[int, int]],\n"
            ") -> int:\n"
            '    """Compute maximum bipartite matching cardinality via Hopcroft-Karp."""\n'
            "    if n_left <= 0 or n_right <= 0 or not edges:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n_left)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n\n"
            "    pair_u = [-1] * n_left\n"
            "    pair_v = [-1] * n_right\n"
            "    dist = [0] * n_left\n"
            "    inf = 10**9\n\n"
            "    def bfs() -> bool:\n"
            "        q: Deque[int] = deque()\n"
            "        found = False\n"
            "        for u in range(n_left):\n"
            "            if pair_u[u] == -1:\n"
            "                dist[u] = 0\n"
            "                q.append(u)\n"
            "            else:\n"
            "                dist[u] = inf\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v in adj[u]:\n"
            "                pu = pair_v[v]\n"
            "                if pu == -1:\n"
            "                    found = True\n"
            "                elif dist[pu] == inf:\n"
            "                    dist[pu] = dist[u] + 1\n"
            "                    q.append(pu)\n"
            "        return found\n\n"
            "    def dfs(u: int) -> bool:\n"
            "        for v in adj[u]:\n"
            "            pu = pair_v[v]\n"
            "            if pu == -1 or (dist[pu] == dist[u] + 1 and dfs(pu)):\n"
            "                pair_u[u] = v\n"
            "                pair_v[v] = u\n"
            "                return True\n"
            "        dist[u] = inf\n"
            "        return False\n\n"
            "    matching = 0\n"
            "    while bfs():\n"
            "        for u in range(n_left):\n"
            "            if pair_u[u] == -1 and dfs(u):\n"
            "                matching += 1\n"
            "    return matching\n"
        ),
    },
    {
        "task_id": "tree_weighted_diameter",
        "category": "trees",
        "difficulty": "medium",
        "title": "Weighted Tree Diameter via Double BFS",
        "prompt": (
            "Given a connected weighted tree of `n` vertices (`0..n-1`) and undirected edges `(u, v, w)` "
            "with non-negative weights, return the maximum shortest-path distance between any pair of vertices."
        ),
        "entrypoint": "tree_diameter",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["tree", "diameter", "bfs"],
        "tests": [
            "assert tree_diameter(1, []) == 0",
            "assert tree_diameter(2, [(0, 1, 7)]) == 7",
            "assert tree_diameter(6, [(0,1,3),(1,2,4),(1,3,2),(3,4,5),(3,5,1)]) == 11",
            "assert tree_diameter(5, [(0,1,1),(1,2,1),(2,3,1),(3,4,1)]) == 4",
            "assert tree_diameter(4, [(0,1,10),(0,2,10),(0,3,10)]) == 20",
        ],
        "reasoning": (
            "1. Classic tree invariant (for non-negative edge weights): the farthest vertex `a` from ANY "
            "arbitrary starting node `0` is guaranteed to be one endpoint of a diameter path.\n"
            "2. Running a second BFS from `a` finds the farthest vertex `b` and exact diameter distance `dist[b]`.\n"
            "3. Using iterative BFS avoids Python recursion depth limits on skewed path trees of size 10^5.\n"
            "4. Edge cases: `n <= 1` returns 0; star trees; chain trees; zero-weight edges.\n"
            "5. Complexity: Two linear BFS traversals -> O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def tree_diameter(n: int, edges: List[Tuple[int, int, int]]) -> int:\n"
            '    """Return the maximum weighted path distance in a tree via two BFS passes."""\n'
            "    if n <= 1:\n"
            "        return 0\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "        adj[v].append((u, w))\n\n"
            "    def farthest(start: int) -> Tuple[int, int]:\n"
            "        dist = [-1] * n\n"
            "        dist[start] = 0\n"
            "        q: Deque[int] = deque([start])\n"
            "        best_node, best_d = start, 0\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            du = dist[u]\n"
            "            if du > best_d:\n"
            "                best_d = du\n"
            "                best_node = u\n"
            "            for v, w in adj[u]:\n"
            "                if dist[v] == -1:\n"
            "                    dist[v] = du + w\n"
            "                    q.append(v)\n"
            "        return (best_node, best_d)\n\n"
            "    end_a, _ = farthest(0)\n"
            "    _end_b, diam = farthest(end_a)\n"
            "    return diam\n"
        ),
    },
    {
        "task_id": "tree_rerooting_sum_distances",
        "category": "trees",
        "difficulty": "hard",
        "title": "Sum of Distances in Tree for Every Node (Rerooting DP)",
        "prompt": (
            "Given an undirected unweighted tree of `n` nodes (`0..n-1`) and edge list `[(u, v), ...]`, "
            "return a list `ans` of length `n` where `ans[i]` is the sum of edge distances from node `i` "
            "to all other nodes."
        ),
        "entrypoint": "sum_of_distances_in_tree",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["tree", "rerooting-dp", "two-pass"],
        "tests": [
            "assert sum_of_distances_in_tree(1, []) == [0]",
            "assert sum_of_distances_in_tree(2, [(0, 1)]) == [1, 1]",
            "assert sum_of_distances_in_tree(6, [(0,1),(0,2),(2,3),(2,4),(2,5)]) == [8, 12, 6, 10, 10, 10]",
            "assert sum_of_distances_in_tree(4, [(0,1),(1,2),(2,3)]) == [6, 4, 4, 6]",
            "assert sum_of_distances_in_tree(4, [(0,1),(0,2),(0,3)]) == [3, 5, 5, 5]",
        ],
        "reasoning": (
            "1. Running BFS from every node takes O(n^2). Rerooting DP solves all `n` roots in two O(n) passes!\n"
            "2. First, build an iterative BFS topological order `order` rooted at `0` with `parent` pointers. "
            "Walking `order` in reverse (post-order bottom-up) computes `sub_size[u]` and `ans[0]` via "
            "`sub_size[p] += sub_size[u]` and `sub_dist[p] += sub_dist[u] + sub_size[u]`.\n"
            "3. Rerooting transition (top-down along `order`): when shifting root from parent `p` to child `u`, "
            "the `sub_size[u]` nodes in `u`'s subtree become 1 step closer while the `n - sub_size[u]` nodes "
            "outside become 1 step farther -> `ans[u] = ans[p] - sub_size[u] + (n - sub_size[u])`.\n"
            "4. Edge cases: `n == 1` -> `[0]`, chain trees (iterative order avoids recursion limit!).\n"
            "5. Complexity: Strictly O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def sum_of_distances_in_tree(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Compute sum of distances from every node in a tree in O(n) via rerooting DP."""\n'
            "    if n <= 1:\n"
            "        return [0] * n\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n\n"
            "    parent = [-1] * n\n"
            "    order: List[int] = []\n"
            "    q: Deque[int] = deque([0])\n"
            "    parent[0] = 0\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            if parent[v] == -1:\n"
            "                parent[v] = u\n"
            "                q.append(v)\n\n"
            "    sub_size = [1] * n\n"
            "    ans = [0] * n\n"
            "    for u in reversed(order[1:]):\n"
            "        p = parent[u]\n"
            "        sub_size[p] += sub_size[u]\n"
            "        ans[p] += ans[u] + sub_size[u]\n\n"
            "    for u in order[1:]:\n"
            "        p = parent[u]\n"
            "        ans[u] = ans[p] - sub_size[u] + (n - sub_size[u])\n"
            "    return ans\n"
        ),
    },
    {
        "task_id": "tree_codec_preorder",
        "category": "trees",
        "difficulty": "medium",
        "title": "Binary Tree Lossless Serialization & Deserialization Round-Trip",
        "prompt": (
            "Given a binary tree represented as nested dicts `{'v': int, 'l': node|None, 'r': node|None}` "
            "(or `None`), implement `serialize_tree(root) -> str` and `deserialize_tree(data) -> dict|None`. "
            "Expose entrypoint `tree_codec_roundtrip(root)` returning `(encoded_str, decoded_tree)`."
        ),
        "entrypoint": "tree_codec_roundtrip",
        "reference_complexity": "O(n) time and space",
        "tags": ["tree", "serialization", "preorder"],
        "tests": [
            "s, t = tree_codec_roundtrip(None); assert t is None and isinstance(s, str)",
            "tr = {'v': 1, 'l': {'v': 2, 'l': None, 'r': None}, 'r': {'v': 3, 'l': {'v': -4, 'l': None, 'r': None}, 'r': {'v': 5, 'l': None, 'r': None}}}; s, out = tree_codec_roundtrip(tr); assert out == tr",
            "tr = {'v': 0, 'l': {'v': 0, 'l': {'v': 0, 'l': None, 'r': None}, 'r': None}, 'r': None}; s, out = tree_codec_roundtrip(tr); assert out == tr",
            "tr = {'v': 42, 'l': None, 'r': None}; s, out = tree_codec_roundtrip(tr); assert out == tr",
        ],
        "reasoning": (
            "1. Preorder traversal with explicit null sentinels (`'#'`) uniquely encodes any binary tree's "
            "exact structure and values without requiring a second inorder traversal.\n"
            "2. Serialize: emit `str(node['v'])` followed by left and right subtrees, or `'#'` for `None`, "
            "comma-joined.\n"
            "3. Deserialize: consume tokens from an iterator `it = iter(data.split(','))`. Reading `'#'` "
            "returns `None`; reading an integer constructs `{'v': int(tok), 'l': build(), 'r': build()}`.\n"
            "4. Edge cases: empty tree (`None`), duplicate/zero/negative values, deeply skewed trees.\n"
            "5. Complexity: Each node and null child is visited once -> O(n) time and O(n) space."
        ),
        "code": (
            "from typing import Any, Dict, Iterator, List, Optional, Tuple\n\n\n"
            "def _serialize(root: Optional[Dict[str, Any]]) -> str:\n"
            "    tokens: List[str] = []\n"
            "    stack: List[Optional[Dict[str, Any]]] = [root]\n"
            "    while stack:\n"
            "        node = stack.pop()\n"
            "        if node is None:\n"
            "            tokens.append('#')\n"
            "        else:\n"
            "            tokens.append(str(node['v']))\n"
            "            stack.append(node.get('r'))\n"
            "            stack.append(node.get('l'))\n"
            "    return ','.join(tokens)\n\n\n"
            "def _deserialize(data: str) -> Optional[Dict[str, Any]]:\n"
            "    it: Iterator[str] = iter(data.split(','))\n\n"
            "    def build() -> Optional[Dict[str, Any]]:\n"
            "        tok = next(it)\n"
            "        if tok == '#':\n"
            "            return None\n"
            "        return {'v': int(tok), 'l': build(), 'r': build()}\n\n"
            "    return build()\n\n\n"
            "def tree_codec_roundtrip(\n"
            "    root: Optional[Dict[str, Any]],\n"
            ") -> Tuple[str, Optional[Dict[str, Any]]]:\n"
            '    """Serialize a binary tree to compact preorder string and decode losslessly."""\n'
            "    encoded = _serialize(root)\n"
            "    return (encoded, _deserialize(encoded))\n"
        ),
    },
    {
        "task_id": "graph_01_bfs_min_flips",
        "category": "graphs",
        "difficulty": "medium",
        "title": "0-1 BFS Minimum Edge Reversals in Directed Graph",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed edges `[(u, v), ...]`, `start`, and `target`, "
            "traversing an existing edge `(u -> v)` costs `0`, while reversing an edge `(v -> u)` costs `1`. "
            "Return the minimum number of edge reversals needed to reach `target` from `start`, or `-1` if impossible."
        ),
        "entrypoint": "min_edge_reversals",
        "reference_complexity": "O(V + E) time, O(V + E) space",
        "tags": ["graph", "0-1-bfs", "deque", "shortest-path"],
        "tests": [
            "assert min_edge_reversals(4, [(0,1),(2,1),(2,3)], 0, 3) == 1",
            "assert min_edge_reversals(3, [(0,1),(1,2)], 0, 2) == 0",
            "assert min_edge_reversals(3, [(2,1),(1,0)], 0, 2) == 2",
            "assert min_edge_reversals(4, [(0,1),(2,3)], 0, 3) == -1",
            "assert min_edge_reversals(2, [], 0, 0) == 0",
        ],
        "reasoning": (
            "1. Model each directed edge `(u, v)` as two weighted edges: `(u -> v, cost=0)` and `(v -> u, cost=1)`.\n"
            "2. Because all edge weights are in `{0, 1}`, Dijkstra's O(E log V) heap can be replaced by a "
            "double-ended queue (0-1 BFS): push 0-cost relaxations to the FRONT (`appendleft`) and 1-cost "
            "relaxations to the BACK (`append`).\n"
            "3. Invariant: the deque remains sorted in non-decreasing distance order (containing at most two "
            "consecutive distance values `d` and `d + 1`), guaranteeing optimality on first pop of `target`.\n"
            "4. Edge cases: `start == target` -> 0; disconnected target -> -1; zero-reversal path.\n"
            "5. Complexity: O(V + E) time and O(V + E) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def min_edge_reversals(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int]],\n"
            "    start: int,\n"
            "    target: int,\n"
            ") -> int:\n"
            '    """Find minimum directed edge reversals from start to target via 0-1 BFS."""\n'
            "    if start == target:\n"
            "        return 0\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append((v, 0))\n"
            "        adj[v].append((u, 1))\n\n"
            "    inf = 10**9\n"
            "    dist = [inf] * n\n"
            "    dist[start] = 0\n"
            "    dq: Deque[int] = deque([start])\n\n"
            "    while dq:\n"
            "        u = dq.popleft()\n"
            "        if u == target:\n"
            "            return dist[u]\n"
            "        du = dist[u]\n"
            "        for v, w in adj[u]:\n"
            "            nd = du + w\n"
            "            if nd < dist[v]:\n"
            "                dist[v] = nd\n"
            "                if w == 0:\n"
            "                    dq.appendleft(v)\n"
            "                else:\n"
            "                    dq.append(v)\n"
            "    return -1\n"
        ),
    },
    {
        "task_id": "graph_dsu_dynamic_components",
        "category": "data_structures",
        "difficulty": "medium",
        "title": "Dynamic Connectivity & Max Component Size Tracker (Weighted DSU)",
        "prompt": (
            "Given `n` isolated nodes (`0..n-1`) and a sequence of undirected edge additions `edges = [(u, v), ...]`, "
            "return a list of `(num_components, largest_component_size)` tuples recorded right after each edge addition."
        ),
        "entrypoint": "track_components",
        "reference_complexity": "O(n + m * alpha(n)) time, O(n) space",
        "tags": ["dsu", "union-find", "dynamic-connectivity"],
        "tests": [
            "assert track_components(4, []) == []",
            "assert track_components(4, [(0,1),(2,3),(1,2),(0,3)]) == [(3,2),(2,2),(1,4),(1,4)]",
            "assert track_components(3, [(0,0),(0,1),(1,0)]) == [(3,1),(2,2),(2,2)]",
            "assert track_components(5, [(0,1),(1,2),(2,3)]) == [(4,2),(3,3),(2,4)]",
        ],
        "reasoning": (
            "1. Maintain Disjoint Set Union by size (`size[root]` = exact vertex count in component) plus "
            "two running scalars: `components = n` and `max_size = 1 if n > 0 else 0`.\n"
            "2. On each `(u, v)`, find roots `ru, rv` with iterative path halving. If `ru != rv`, attach "
            "the smaller root under the larger root, update `size[ru] += size[rv]`, decrement `components`, "
            "and update `max_size = max(max_size, size[ru])`.\n"
            "3. Redundant edges or self-loops (`ru == rv`) leave `(components, max_size)` unchanged.\n"
            "4. Edge cases: empty edge list, self-loops, duplicate edges.\n"
            "5. Complexity: O(n + m * alpha(n)) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def track_components(n: int, edges: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Track (component_count, max_component_size) after each edge union."""\n'
            "    parent = list(range(n))\n"
            "    size = [1] * n\n"
            "    components = n\n"
            "    max_size = 1 if n > 0 else 0\n"
            "    history: List[Tuple[int, int]] = []\n\n"
            "    def find(x: int) -> int:\n"
            "        while parent[x] != x:\n"
            "            parent[x] = parent[parent[x]]\n"
            "            x = parent[x]\n"
            "        return x\n\n"
            "    for u, v in edges:\n"
            "        ru, rv = find(u), find(v)\n"
            "        if ru != rv:\n"
            "            if size[ru] < size[rv]:\n"
            "                ru, rv = rv, ru\n"
            "            parent[rv] = ru\n"
            "            size[ru] += size[rv]\n"
            "            components -= 1\n"
            "            if size[ru] > max_size:\n"
            "                max_size = size[ru]\n"
            "        history.append((components, max_size))\n"
            "    return history\n"
        ),
    },
    {
        "task_id": "graph_alien_dictionary_order",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Alien Dictionary Character Ordering Reconstruction",
        "prompt": (
            "Given a list of non-empty lowercase strings `words` sorted according to an unknown alphabet order, "
            "return a valid character ordering string containing every unique character appearing in `words` "
            "(breaking ties lexicographically for determinism). Return `''` if the ordering is contradictory."
        ),
        "entrypoint": "alien_order",
        "reference_complexity": "O(C + V log V) time where C is total characters, O(V + E) space",
        "tags": ["graph", "toposort", "strings", "edge-cases"],
        "tests": [
            "assert alien_order(['wrt', 'wrf', 'er', 'ett', 'rftt']) == 'wertf'",
            "assert alien_order(['z', 'x']) == 'zx'",
            "assert alien_order(['z', 'x', 'z']) == ''",
            "assert alien_order(['abc', 'ab']) == ''",
            "assert alien_order(['ab', 'abc']) == 'abc'",
            "assert alien_order([]) == ''",
        ],
        "reasoning": (
            "1. Every adjacent word pair `(w1, w2)` provides at most ONE precedence edge: at the first index "
            "where `w1[i] != w2[i]`, we add directed edge `w1[i] -> w2[i]`.\n"
            "2. Critical prefix contradiction check: if `w1` is strictly longer than `w2` and `w1.startswith(w2)` "
            "(e.g., `['abc', 'ab']`), no alphabet order can make `w1 < w2` -> immediately return `''`!\n"
            "3. Deduplicate edges with sets, then run Kahn's min-heap topological sort across all distinct "
            "characters appearing in `words`. If `len(order) < len(chars)`, a cycle exists -> return `''`.\n"
            "4. Edge cases: empty list, single word, prefix invalidation, disconnected characters.\n"
            "5. Complexity: O(total chars + V log V) time and O(V + E) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import Dict, List, Set\n\n\n"
            "def alien_order(words: List[str]) -> str:\n"
            '    """Reconstruct deterministic valid alphabet order from sorted alien words."""\n'
            "    if not words:\n"
            "        return ''\n"
            "    adj: Dict[str, Set[str]] = {ch: set() for w in words for ch in w}\n"
            "    indeg: Dict[str, int] = {ch: 0 for ch in adj}\n\n"
            "    for w1, w2 in zip(words, words[1:]):\n"
            "        min_len = min(len(w1), len(w2))\n"
            "        if len(w1) > len(w2) and w1[:min_len] == w2[:min_len]:\n"
            "            return ''\n"
            "        for c1, c2 in zip(w1, w2):\n"
            "            if c1 != c2:\n"
            "                if c2 not in adj[c1]:\n"
            "                    adj[c1].add(c2)\n"
            "                    indeg[c2] += 1\n"
            "                break\n\n"
            "    heap = [ch for ch, d in indeg.items() if d == 0]\n"
            "    heapq.heapify(heap)\n"
            "    out: List[str] = []\n"
            "    while heap:\n"
            "        u = heapq.heappop(heap)\n"
            "        out.append(u)\n"
            "        for v in adj[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                heapq.heappush(heap, v)\n"
            "    return ''.join(out) if len(out) == len(indeg) else ''\n"
        ),
    },
    {
        "task_id": "graph_k_shortest_paths_yen_simple",
        "category": "graphs",
        "difficulty": "hard",
        "title": "K Shortest Walks in Non-Negative Weighted Graph",
        "prompt": (
            "Given `n` vertices (`0..n-1`), directed weighted edges `(u, v, w)` (`w >= 0`), `start`, `target`, "
            "and `k >= 1`, return a sorted list of the `k` shortest walk distances from `start` to `target` "
            "(fewer than `k` if fewer walks reach `target`)."
        ),
        "entrypoint": "k_shortest_distances",
        "reference_complexity": "O(k * (V + E) log(k * V)) time, O(k * V) space",
        "tags": ["graph", "k-shortest", "dijkstra", "heap"],
        "tests": [
            "assert k_shortest_distances(4, [(0,1,1),(0,2,2),(1,3,3),(2,3,1),(1,2,1)], 0, 3, 3) == [3, 3, 4]",
            "assert k_shortest_distances(3, [(0,1,2),(1,2,2)], 0, 2, 3) == [4]",
            "assert k_shortest_distances(2, [(0,1,1),(1,0,1)], 0, 1, 3) == [1, 3, 5]",
            "assert k_shortest_distances(3, [(0,1,5)], 0, 2, 2) == []",
            "assert k_shortest_distances(2, [(0,1,3)], 0, 0, 1) == [0]",
        ],
        "reasoning": (
            "1. Generalized Eppstein/Dijkstra for k-shortest walks: instead of relaxing each vertex at most "
            "once, allow each vertex `u` to be popped from the min-heap up to `k` times!\n"
            "2. Key invariant: since weights are non-negative, the first `k` times any vertex `u` is popped "
            "from the global min-heap are guaranteed to be the `k` shortest walk distances to `u`. Any `(k+1)`-th "
            "visit to `u` can never be part of one of the global `k` shortest walks to `target`.\n"
            "3. Collect popped distances when `u == target` and return immediately once `len(ans) == k`.\n"
            "4. Edge cases: unreachable target -> `[]`, graphs with cycles (produces repeating loop walks), fewer than `k` walks.\n"
            "5. Complexity: At most `k * E` pushes -> O(k * E log(k * E)) time and O(k * V + E) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def k_shortest_distances(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int, int]],\n"
            "    start: int,\n"
            "    target: int,\n"
            "    k: int,\n"
            ") -> List[int]:\n"
            '    """Return the k shortest walk distances from start to target via k-Dijkstra."""\n'
            "    if k <= 0:\n"
            "        return []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n\n"
            "    pops = [0] * n\n"
            "    heap: List[Tuple[int, int]] = [(0, start)]\n"
            "    ans: List[int] = []\n\n"
            "    while heap and len(ans) < k:\n"
            "        d, u = heapq.heappop(heap)\n"
            "        if pops[u] >= k:\n"
            "            continue\n"
            "        pops[u] += 1\n"
            "        if u == target:\n"
            "            ans.append(d)\n"
            "            if len(ans) == k:\n"
            "                break\n"
            "        for v, w in adj[u]:\n"
            "            if pops[v] < k:\n"
            "                heapq.heappush(heap, (d + w, v))\n"
            "    return ans\n"
        ),
    },
    {
        "task_id": "tree_house_robber_max_indep_set",
        "category": "trees",
        "difficulty": "medium",
        "title": "Maximum Weight Independent Set on General Tree",
        "prompt": (
            "Given vertex weights `weights` (`len = n`, may include negative weights) and undirected tree "
            "edges `[(u, v), ...]`, return the maximum sum of weights of a subset of vertices such that "
            "no two chosen vertices share an edge."
        ),
        "entrypoint": "tree_max_independent_set",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["tree-dp", "independent-set"],
        "tests": [
            "assert tree_max_independent_set([], []) == 0",
            "assert tree_max_independent_set([5], []) == 5",
            "assert tree_max_independent_set([-3, -2], [(0, 1)]) == 0",
            "assert tree_max_independent_set([3, 2, 3, 3, 1], [(0,1),(0,2),(1,3),(2,4)]) == 7",
            "assert tree_max_independent_set([10, 1, 1, 1, 1], [(0,1),(0,2),(0,3),(0,4)]) == 10",
            "assert tree_max_independent_set([1, 5, 5, 5], [(0,1),(0,2),(0,3)]) == 15",
        ],
        "reasoning": (
            "1. Tree DP defines two states per node `u`: `take[u]` (best independent set in `u`'s subtree "
            "including `u`) and `skip[u]` (best excluding `u`, empty set allowed so `>= 0`).\n"
            "2. Bottom-up recurrence over children `c` of `u`:\n"
            "   - `take[u] = weights[u] + sum(skip[c])`\n"
            "   - `skip[u] = sum(max(take[c], skip[c]))`\n"
            "3. Using iterative BFS parent order + reverse traversal avoids recursion limits on deep trees.\n"
            "4. Edge cases: empty tree -> 0; all negative weights -> 0 (empty independent set is valid!).\n"
            "5. Complexity: O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def tree_max_independent_set(weights: List[int], edges: List[Tuple[int, int]]) -> int:\n"
            '    """Compute maximum weight independent set on a tree via iterative bottom-up DP."""\n'
            "    n = len(weights)\n"
            "    if n == 0:\n"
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
            "    take = list(weights)\n"
            "    skip = [0] * n\n"
            "    for u in reversed(order[1:]):\n"
            "        p = parent[u]\n"
            "        take[p] += skip[u]\n"
            "        skip[p] += take[u] if take[u] > skip[u] else skip[u]\n"
            "    return max(0, take[0], skip[0])\n"
        ),
    },
    {
        "task_id": "graph_2sat_solver",
        "category": "graphs",
        "difficulty": "hard",
        "title": "2-SAT Boolean Satisfiability Solver via Implication Graph SCC",
        "prompt": (
            "Given `num_vars` boolean variables (`0..num_vars-1`) and 2-CNF clauses `[(a, val_a, b, val_b), ...]` "
            "meaning `(x_a == val_a) OR (x_b == val_b)`, return a satisfying list of `bool` assignments of "
            "length `num_vars`, or `None` if unsatisfiable."
        ),
        "entrypoint": "solve_2sat",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["2-sat", "scc", "tarjan", "logic"],
        "tests": [
            "res = solve_2sat(2, [(0, True, 1, True), (0, False, 1, True), (0, True, 1, False)]); assert res == [True, True]",
            "assert solve_2sat(1, [(0, True, 0, True), (0, False, 0, False)]) is None",
            "res = solve_2sat(3, [(0, True, 1, False), (1, True, 2, True), (2, False, 0, False)]); assert res is not None and (res[0] or not res[1]) and (res[1] or res[2]) and (not res[2] or not res[0])",
            "assert solve_2sat(0, []) == []",
            "res = solve_2sat(2, [(0, False, 0, False), (0, True, 1, True)]); assert res == [False, True]",
        ],
        "reasoning": (
            "1. Encode each variable `i` as two literal nodes: `2*i` (`x_i = False`) and `2*i + 1` (`x_i = True`). "
            "Negating a literal is simply `lit ^ 1`.\n"
            "2. Every clause `(A OR B)` translates into two implication edges: `(~A -> B)` and `(~B -> A)`.\n"
            "3. Run Tarjan's SCC on the implication graph. Tarjan emits SCCs in REVERSE topological order! "
            "A 2-SAT instance is satisfiable iff no variable `i` has `comp[2*i] == comp[2*i + 1]`. When satisfiable, "
            "setting `x_i = (comp[2*i + 1] < comp[2*i])` (picking whichever literal comes later in topological order, "
            "i.e., smaller Tarjan component ID) guarantees never deriving `True -> False`!\n"
            "4. Edge cases: 0 variables, unit clauses `(a, v, a, v)`, unsatisfiable contradiction cycles.\n"
            "5. Complexity: O(num_vars + num_clauses) time and space."
        ),
        "code": (
            "from typing import List, Optional, Tuple\n\n\n"
            "def solve_2sat(\n"
            "    num_vars: int,\n"
            "    clauses: List[Tuple[int, bool, int, bool]],\n"
            ") -> Optional[List[bool]]:\n"
            '    """Solve 2-SAT in linear time via Tarjan SCC on the implication graph."""\n'
            "    if num_vars == 0:\n"
            "        return []\n"
            "    n = 2 * num_vars\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for a, va, b, vb in clauses:\n"
            "        la = 2 * a + (1 if va else 0)\n"
            "        lb = 2 * b + (1 if vb else 0)\n"
            "        adj[la ^ 1].append(lb)\n"
            "        adj[lb ^ 1].append(la)\n\n"
            "    idx = [-1] * n\n"
            "    low = [0] * n\n"
            "    on_stack = [False] * n\n"
            "    comp = [-1] * n\n"
            "    stack: List[int] = []\n"
            "    timer = 0\n"
            "    comp_id = 0\n\n"
            "    def dfs(u: int) -> None:\n"
            "        nonlocal timer, comp_id\n"
            "        idx[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        stack.append(u)\n"
            "        on_stack[u] = True\n"
            "        for v in adj[u]:\n"
            "            if idx[v] == -1:\n"
            "                dfs(v)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "            elif on_stack[v] and idx[v] < low[u]:\n"
            "                low[u] = idx[v]\n"
            "        if low[u] == idx[u]:\n"
            "            while True:\n"
            "                w = stack.pop()\n"
            "                on_stack[w] = False\n"
            "                comp[w] = comp_id\n"
            "                if w == u:\n"
            "                    break\n"
            "            comp_id += 1\n\n"
            "    for u in range(n):\n"
            "        if idx[u] == -1:\n"
            "            dfs(u)\n\n"
            "    assignment: List[bool] = []\n"
            "    for i in range(num_vars):\n"
            "        if comp[2 * i] == comp[2 * i + 1]:\n"
            "            return None\n"
            "        assignment.append(comp[2 * i + 1] < comp[2 * i])\n"
            "    return assignment\n"
        ),
    },
    {
        "task_id": "tree_centroid_finder",
        "category": "trees",
        "difficulty": "medium",
        "title": "Tree Centroids Finder (All 1 or 2 Centroids)",
        "prompt": (
            "Given a tree with `n` vertices (`0..n-1`) and undirected edges `[(u, v), ...]`, return a sorted "
            "list of all centroids of the tree (vertices whose removal leaves every connected component with "
            "size `<= n // 2`)."
        ),
        "entrypoint": "find_tree_centroids",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["tree", "centroid", "decomposition"],
        "tests": [
            "assert find_tree_centroids(1, []) == [0]",
            "assert find_tree_centroids(2, [(0, 1)]) == [0, 1]",
            "assert find_tree_centroids(5, [(0,1),(1,2),(2,3),(3,4)]) == [2]",
            "assert find_tree_centroids(4, [(0,1),(1,2),(2,3)]) == [1, 2]",
            "assert find_tree_centroids(5, [(0,1),(0,2),(0,3),(0,4)]) == [0]",
        ],
        "reasoning": (
            "1. Every tree has either 1 or 2 centroids. Root the tree arbitrarily at `0` using an iterative BFS "
            "to compute `order` and `parent`.\n"
            "2. Bottom-up pass computes `sub_size[u]` and tracks `max_child[u] = max(sub_size[c])` over all "
            "children `c` of `u`.\n"
            "3. Removing `u` leaves components of sizes `{sub_size[c] for child c}` plus the upward component "
            "`n - sub_size[u]`. Thus `u` is a centroid iff `max(max_child[u], n - sub_size[u]) <= n // 2`.\n"
            "4. Edge cases: `n == 1` -> `[0]`, `n == 2` -> `[0, 1]`, even-length chains (2 centroids).\n"
            "5. Complexity: Strictly O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def find_tree_centroids(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Return sorted list of all centroids (1 or 2 vertices) of a tree in O(n)."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    if n == 1:\n"
            "        return [0]\n"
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
            "    sub = [1] * n\n"
            "    max_part = [0] * n\n"
            "    for u in reversed(order[1:]):\n"
            "        p = parent[u]\n"
            "        sub[p] += sub[u]\n"
            "        if sub[u] > max_part[p]:\n"
            "            max_part[p] = sub[u]\n\n"
            "    half = n // 2\n"
            "    centroids = [\n"
            "        u for u in range(n)\n"
            "        if max(max_part[u], n - sub[u]) <= half\n"
            "    ]\n"
            "    return centroids\n"
        ),
    },
    {
        "task_id": "graph_multisource_bfs_distance",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Multi-Source BFS Nearest-Zero Distance Matrix",
        "prompt": (
            "Given a 2D binary matrix `grid` containing at least one `0`, return a matrix of the same "
            "dimensions where each cell holds the 4-directional Manhattan distance to the nearest `0`."
        ),
        "entrypoint": "nearest_zero_distances",
        "reference_complexity": "O(R * C) time and space",
        "tags": ["bfs", "multi-source-bfs", "grid"],
        "tests": [
            "assert nearest_zero_distances([[0,0,0],[0,1,0],[0,0,0]]) == [[0,0,0],[0,1,0],[0,0,0]]",
            "assert nearest_zero_distances([[0,0,0],[0,1,0],[1,1,1]]) == [[0,0,0],[0,1,0],[1,2,1]]",
            "assert nearest_zero_distances([[1,1,0]]) == [[2,1,0]]",
            "assert nearest_zero_distances([[0]]) == [[0]]",
            "assert nearest_zero_distances([]) == []",
        ],
        "reasoning": (
            "1. Running BFS individually from each `1` costs O((R*C)^2). Inverting the direction with a single "
            "multi-source BFS seeds the queue with ALL `0` cells simultaneously at distance `0`.\n"
            "2. Because all edge weights are 1, the first wave reaching any `1` cell guarantees its exact "
            "shortest distance to the nearest `0`.\n"
            "3. Mark unvisited cells with `-1` to avoid a separate visited set.\n"
            "4. Edge cases: empty grid, 1x1 grid, 1xN strip, corners far from zeros.\n"
            "5. Complexity: Every cell is enqueued once -> O(R * C) time and O(R * C) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def nearest_zero_distances(grid: List[List[int]]) -> List[List[int]]:\n"
            '    """Compute 4-way distance to nearest 0 for every cell via multi-source BFS."""\n'
            "    if not grid or not grid[0]:\n"
            "        return []\n"
            "    rows, cols = len(grid), len(grid[0])\n"
            "    dist = [[-1] * cols for _ in range(rows)]\n"
            "    q: Deque[Tuple[int, int]] = deque()\n"
            "    for r in range(rows):\n"
            "        for c in range(cols):\n"
            "            if grid[r][c] == 0:\n"
            "                dist[r][c] = 0\n"
            "                q.append((r, c))\n\n"
            "    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))\n"
            "    while q:\n"
            "        r, c = q.popleft()\n"
            "        nd = dist[r][c] + 1\n"
            "        for dr, dc in dirs:\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < rows and 0 <= nc < cols and dist[nr][nc] == -1:\n"
            "                dist[nr][nc] = nd\n"
            "                q.append((nr, nc))\n"
            "    return dist\n"
        ),
    },
    {
        "task_id": "graph_kosaraju_condensation_dag",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Minimum Edges to Make a Directed Graph Strongly Connected",
        "prompt": (
            "Given `n` vertices (`0..n-1`) and directed edges `[(u, v), ...]`, return the minimum number "
            "of additional directed edges needed to make the entire graph a single strongly connected component. "
            "For `n <= 1`, return `0`."
        ),
        "entrypoint": "min_edges_for_strong_connectivity",
        "reference_complexity": "O(V + E) time and space",
        "tags": ["graph", "scc", "condensation-dag", "tarjan"],
        "tests": [
            "assert min_edges_for_strong_connectivity(1, []) == 0",
            "assert min_edges_for_strong_connectivity(3, [(0,1),(1,2),(2,0)]) == 0",
            "assert min_edges_for_strong_connectivity(3, [(0,1),(1,2)]) == 1",
            "assert min_edges_for_strong_connectivity(4, [(0,1),(0,2),(0,3)]) == 3",
            "assert min_edges_for_strong_connectivity(4, []) == 4",
            "assert min_edges_for_strong_connectivity(4, [(0,2),(1,2),(2,3)]) == 2",
        ],
        "reasoning": (
            "1. Contract every strongly connected component (SCC) into a single super-node to form the "
            "condensation DAG with `K` SCCs.\n"
            "2. If `K <= 1`, the graph is already strongly connected -> return `0`.\n"
            "3. Eswaran-Tarjan Theorem: for `K >= 2`, let `sources` be the count of SCCs with in-degree `0` "
            "and `sinks` be the count of SCCs with out-degree `0` in the condensation DAG. Every source needs "
            "at least one incoming edge and every sink needs at least one outgoing edge, and pairing sinks to "
            "sources achieves the exact lower bound `max(sources, sinks)`!\n"
            "4. Edge cases: `n <= 1`, already strongly connected (`K == 1` returns 0, NOT 1!), isolated nodes "
            "(each is both a source and a sink -> `n` edges form a cycle).\n"
            "5. Complexity: Tarjan SCC + degree counting -> O(V + E) time and O(V + E) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def min_edges_for_strong_connectivity(n: int, edges: List[Tuple[int, int]]) -> int:\n"
            '    """Return minimum edges to add so a directed graph becomes strongly connected."""\n'
            "    if n <= 1:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n\n"
            "    idx = [-1] * n\n"
            "    low = [0] * n\n"
            "    on_stack = [False] * n\n"
            "    comp = [-1] * n\n"
            "    stack: List[int] = []\n"
            "    timer = 0\n"
            "    k = 0\n\n"
            "    def dfs(u: int) -> None:\n"
            "        nonlocal timer, k\n"
            "        idx[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        stack.append(u)\n"
            "        on_stack[u] = True\n"
            "        for v in adj[u]:\n"
            "            if idx[v] == -1:\n"
            "                dfs(v)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "            elif on_stack[v] and idx[v] < low[u]:\n"
            "                low[u] = idx[v]\n"
            "        if low[u] == idx[u]:\n"
            "            while True:\n"
            "                w = stack.pop()\n"
            "                on_stack[w] = False\n"
            "                comp[w] = k\n"
            "                if w == u:\n"
            "                    break\n"
            "            k += 1\n\n"
            "    for i in range(n):\n"
            "        if idx[i] == -1:\n"
            "            dfs(i)\n\n"
            "    if k <= 1:\n"
            "        return 0\n"
            "    has_in = [False] * k\n"
            "    has_out = [False] * k\n"
            "    for u, v in edges:\n"
            "        cu, cv = comp[u], comp[v]\n"
            "        if cu != cv:\n"
            "            has_out[cu] = True\n"
            "            has_in[cv] = True\n"
            "    sources = sum(1 for x in has_in if not x)\n"
            "    sinks = sum(1 for x in has_out if not x)\n"
            "    return sources if sources >= sinks else sinks\n"
        ),
    },
    {
        "task_id": "tree_binary_search_tree_kth",
        "category": "trees",
        "difficulty": "medium",
        "title": "Order-Statistic Treap (Randomized BST) with O(log n) Insert & Kth-Smallest",
        "prompt": (
            "Implement an `OrderStatisticSet` supporting:\n"
            "- `add(val: int) -> None` (ignores duplicates)\n"
            "- `discard(val: int) -> None` (no-op if absent)\n"
            "- `kth(k: int) -> int`: return the 0-indexed `k`-th smallest element\n"
            "- `rank(val: int) -> int`: return count of stored elements strictly less than `val`"
        ),
        "entrypoint": "OrderStatisticSet",
        "reference_complexity": "O(log n) expected time per op via deterministic-seed Treap, O(n) space",
        "tags": ["treap", "order-statistics", "bst", "data-structures"],
        "tests": [
            "s = OrderStatisticSet(); [s.add(x) for x in [30, 10, 20, 20, 40]]; assert [s.kth(i) for i in range(4)] == [10, 20, 30, 40]",
            "s = OrderStatisticSet(); [s.add(x) for x in [5, 1, 9, 3]]; assert s.rank(4) == 2 and s.rank(1) == 0 and s.rank(100) == 4",
            "s = OrderStatisticSet(); [s.add(x) for x in [10, 20, 30]]; s.discard(20); s.discard(99); assert s.kth(0) == 10 and s.kth(1) == 30",
            "s = OrderStatisticSet(); [s.add(x) for x in range(50, 0, -1)]; assert s.kth(0) == 1 and s.kth(49) == 50 and s.rank(25) == 24",
        ],
        "reasoning": (
            "1. A Treap (BST by key + max-heap by random priority) maintains expected O(log n) height without "
            "complex red-black rebalancing cases, using just two primitives: `split(root, key)` and `merge(left, right)`.\n"
            "2. Augment every node with subtree `size`. Maintaining `size` inside `_pull(node)` enables O(log n) "
            "`kth(k)` by comparing `k` against `left.size`, and O(log n) `rank(val)` by summing `left.size + 1` "
            "whenever descending right.\n"
            "3. Using a local `random.Random(42)` instance keeps behavior deterministic across runs while preserving "
            "O(log n) expected balance even on sorted adversarial insertions.\n"
            "4. Edge cases: duplicate `add`, missing `discard`, out-of-range `kth` raises `IndexError`.\n"
            "5. Complexity: Expected O(log n) per `add`, `discard`, `kth`, `rank`; O(n) space."
        ),
        "code": (
            "import random\n"
            "from typing import Optional, Tuple\n\n\n"
            "class _TreapNode:\n"
            "    __slots__ = ('key', 'prio', 'size', 'left', 'right')\n\n"
            "    def __init__(self, key: int, prio: int) -> None:\n"
            "        self.key = key\n"
            "        self.prio = prio\n"
            "        self.size = 1\n"
            "        self.left: Optional[_TreapNode] = None\n"
            "        self.right: Optional[_TreapNode] = None\n\n\n"
            "class OrderStatisticSet:\n"
            '    """Treap-backed sorted set with O(log n) kth-smallest and rank queries."""\n\n'
            "    def __init__(self, seed: int = 42) -> None:\n"
            "        self._root: Optional[_TreapNode] = None\n"
            "        self._rng = random.Random(seed)\n\n"
            "    @staticmethod\n"
            "    def _sz(node: Optional[_TreapNode]) -> int:\n"
            "        return node.size if node is not None else 0\n\n"
            "    def _pull(self, node: _TreapNode) -> None:\n"
            "        node.size = 1 + self._sz(node.left) + self._sz(node.right)\n\n"
            "    def _split(self, node: Optional[_TreapNode], key: int) -> Tuple[Optional[_TreapNode], Optional[_TreapNode]]:\n"
            "        if node is None:\n"
            "            return (None, None)\n"
            "        if node.key < key:\n"
            "            l, r = self._split(node.right, key)\n"
            "            node.right = l\n"
            "            self._pull(node)\n"
            "            return (node, r)\n"
            "        l, r = self._split(node.left, key)\n"
            "        node.left = r\n"
            "        self._pull(node)\n"
            "        return (l, node)\n\n"
            "    def _merge(self, left: Optional[_TreapNode], right: Optional[_TreapNode]) -> Optional[_TreapNode]:\n"
            "        if left is None:\n"
            "            return right\n"
            "        if right is None:\n"
            "            return left\n"
            "        if left.prio > right.prio:\n"
            "            left.right = self._merge(left.right, right)\n"
            "            self._pull(left)\n"
            "            return left\n"
            "        right.left = self._merge(left, right.left)\n"
            "        self._pull(right)\n"
            "        return right\n\n"
            "    def add(self, val: int) -> None:\n"
            "        a, bc = self._split(self._root, val)\n"
            "        b, c = self._split(bc, val + 1)\n"
            "        if b is None:\n"
            "            b = _TreapNode(val, self._rng.getrandbits(62))\n"
            "        self._root = self._merge(self._merge(a, b), c)\n\n"
            "    def discard(self, val: int) -> None:\n"
            "        a, bc = self._split(self._root, val)\n"
            "        _b, c = self._split(bc, val + 1)\n"
            "        self._root = self._merge(a, c)\n\n"
            "    def kth(self, k: int) -> int:\n"
            "        if k < 0 or k >= self._sz(self._root):\n"
            "            raise IndexError('k out of range')\n"
            "        cur = self._root\n"
            "        while cur is not None:\n"
            "            lsz = self._sz(cur.left)\n"
            "            if k == lsz:\n"
            "                return cur.key\n"
            "            if k < lsz:\n"
            "                cur = cur.left\n"
            "            else:\n"
            "                k -= lsz + 1\n"
            "                cur = cur.right\n"
            "        raise IndexError('k out of range')\n\n"
            "    def rank(self, val: int) -> int:\n"
            "        cur = self._root\n"
            "        cnt = 0\n"
            "        while cur is not None:\n"
            "            if val <= cur.key:\n"
            "                cur = cur.left\n"
            "            else:\n"
            "                cnt += 1 + self._sz(cur.left)\n"
            "                cur = cur.right\n"
            "        return cnt\n"
        ),
    },
]
