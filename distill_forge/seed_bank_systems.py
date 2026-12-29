"""Curated high-craft graph, string, data-structure & systems seed tasks (Part 2: 15 problems).

Covers: Dijkstra, Tarjan SCC, Topological Sort/Kahn, MST Kruskal+DSU, KMP,
Trie Prefix Search, Fenwick Tree, Segment Tree, LRU Cache, Token Bucket Rate Limiter,
Consistent Hashing Ring, DAG Task Scheduler, Expression Evaluator, Reservoir/Bipartite, etc.
"""

from __future__ import annotations

from typing import Any

SYSTEMS_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "graph_dijkstra_shortest_path",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Dijkstra Shortest Path with Path Reconstruction",
        "prompt": (
            "Given a directed weighted graph as `{node: [(neighbor, weight), ...]}` with non-negative "
            "weights, a `start` node, and a `target` node, return `(distance, path)` where `path` is a "
            "list of nodes from `start` to `target`. Return `(None, [])` if `target` is unreachable."
        ),
        "entrypoint": "dijkstra_shortest_path",
        "reference_complexity": "O((V + E) log V) time, O(V) space",
        "tags": ["graph", "dijkstra", "heap", "shortest-path"],
        "tests": [
            "g = {'A': [('B', 4), ('C', 1)], 'B': [('D', 1)], 'C': [('B', 2), ('D', 5)], 'D': []}; assert dijkstra_shortest_path(g, 'A', 'D') == (4, ['A', 'C', 'B', 'D'])",
            "assert dijkstra_shortest_path({'A': []}, 'A', 'A') == (0, ['A'])",
            "assert dijkstra_shortest_path({'A': [('B', 2)], 'B': [], 'C': []}, 'A', 'C') == (None, [])",
            "g2 = {'S': [('A', 0), ('B', 5)], 'A': [('B', 0)], 'B': []}; assert dijkstra_shortest_path(g2, 'S', 'B') == (0, ['S', 'A', 'B'])",
            "assert dijkstra_shortest_path({}, 'X', 'Y') == (None, [])",
        ],
        "reasoning": (
            "1. Because all edge weights are non-negative, once a node is popped from the min-heap with "
            "its minimum tentative distance, no future path can improve it (greedy relaxation invariant).\n"
            "2. Use a min-heap of `(dist, node)` with lazy deletion: if a popped `d > best_dist[u]`, skip "
            "it immediately. Early-exit as soon as `u == target`.\n"
            "3. Track `parent[v] = u` whenever an edge `(u, v, w)` strictly improves `best_dist[v]`. "
            "After reaching `target`, backtrack `parent` links and reverse to emit the exact path.\n"
            "4. Edge cases: `start == target` returns `(0, [start])`; zero-weight edges work naturally; "
            "unreachable target or empty graph returns `(None, [])`.\n"
            "5. Complexity: Each edge triggers at most one heap push -> O((V + E) log V) time and O(V) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def dijkstra_shortest_path(\n"
            "    graph: Dict[str, List[Tuple[str, int]]],\n"
            "    start: str,\n"
            "    target: str,\n"
            ") -> Tuple[Optional[int], List[str]]:\n"
            '    """Find shortest distance and node path in a non-negative weighted graph."""\n'
            "    if start == target:\n"
            "        return (0, [start])\n"
            "    if start not in graph:\n"
            "        return (None, [])\n\n"
            "    dist: Dict[str, int] = {start: 0}\n"
            "    parent: Dict[str, str] = {}\n"
            "    heap: List[Tuple[int, str]] = [(0, start)]\n\n"
            "    while heap:\n"
            "        cur_d, u = heapq.heappop(heap)\n"
            "        if cur_d > dist.get(u, 10**30):\n"
            "            continue\n"
            "        if u == target:\n"
            "            path: List[str] = []\n"
            "            node: Optional[str] = target\n"
            "            while node is not None:\n"
            "                path.append(node)\n"
            "                node = parent.get(node)\n"
            "            path.reverse()\n"
            "            return (cur_d, path)\n"
            "        for v, w in graph.get(u, ()):\n"
            "            nd = cur_d + w\n"
            "            if nd < dist.get(v, 10**30):\n"
            "                dist[v] = nd\n"
            "                parent[v] = u\n"
            "                heapq.heappush(heap, (nd, v))\n"
            "    return (None, [])\n"
        ),
    },
    {
        "task_id": "graph_tarjan_scc",
        "category": "graphs",
        "difficulty": "hard",
        "title": "Tarjan Strongly Connected Components",
        "prompt": (
            "Given a directed graph as `{node: [neighbors...]}` (all nodes present as keys), return all "
            "strongly connected components as a list of sorted node lists, sorted lexicographically by "
            "their first element."
        ),
        "entrypoint": "tarjan_scc",
        "reference_complexity": "O(V + E) time, O(V) space",
        "tags": ["graph", "tarjan", "scc", "dfs"],
        "tests": [
            "assert tarjan_scc({}) == []",
            "assert tarjan_scc({'a': ['b'], 'b': ['c'], 'c': ['a'], 'd': ['c']}) == [['a', 'b', 'c'], ['d']]",
            "assert tarjan_scc({'a': ['b'], 'b': ['c'], 'c': []}) == [['a'], ['b'], ['c']]",
            "assert tarjan_scc({'a': ['b'], 'b': ['a'], 'c': ['d'], 'd': ['c'], 'e': []}) == [['a', 'b'], ['c', 'd'], ['e']]",
            "assert tarjan_scc({'x': ['x']}) == [['x']]",
        ],
        "reasoning": (
            "1. Tarjan's algorithm finds all strongly connected components in a single DFS pass by "
            "maintaining a discovery timestamp `index[u]`, the lowest reachable discovery timestamp "
            "`lowlink[u]` via tree edges + back/cross edges into the active DFS stack, and an `on_stack` set.\n"
            "2. Critical invariant: we only update `lowlink[u] = min(lowlink[u], index[v])` for an already "
            "visited neighbor `v` if `v` is currently `on_stack`. Cross edges to already-emitted SCCs MUST "
            "be ignored, otherwise distinct SCCs would merge incorrectly.\n"
            "3. When `lowlink[u] == index[u]`, `u` is the root of an SCC: pop nodes off the stack up to `u` "
            "to form one complete component.\n"
            "4. Edge cases: empty graph, self-loops, disconnected components, pure DAGs.\n"
            "5. Complexity: Every vertex and edge is visited once -> O(V + E) time and O(V) space."
        ),
        "code": (
            "from typing import Dict, List, Set\n\n\n"
            "def tarjan_scc(graph: Dict[str, List[str]]) -> List[List[str]]:\n"
            '    """Return sorted strongly connected components via Tarjan DFS."""\n'
            "    index_counter = 0\n"
            "    indices: Dict[str, int] = {}\n"
            "    lowlink: Dict[str, int] = {}\n"
            "    stack: List[str] = []\n"
            "    on_stack: Set[str] = set()\n"
            "    sccs: List[List[str]] = []\n\n"
            "    def strongconnect(u: str) -> None:\n"
            "        nonlocal index_counter\n"
            "        indices[u] = lowlink[u] = index_counter\n"
            "        index_counter += 1\n"
            "        stack.append(u)\n"
            "        on_stack.add(u)\n\n"
            "        for v in graph.get(u, ()):\n"
            "            if v not in indices:\n"
            "                strongconnect(v)\n"
            "                if lowlink[v] < lowlink[u]:\n"
            "                    lowlink[u] = lowlink[v]\n"
            "            elif v in on_stack:\n"
            "                if indices[v] < lowlink[u]:\n"
            "                    lowlink[u] = indices[v]\n\n"
            "        if lowlink[u] == indices[u]:\n"
            "            comp: List[str] = []\n"
            "            while True:\n"
            "                w = stack.pop()\n"
            "                on_stack.remove(w)\n"
            "                comp.append(w)\n"
            "                if w == u:\n"
            "                    break\n"
            "            sccs.append(sorted(comp))\n\n"
            "    all_nodes = set(graph.keys())\n"
            "    for nbrs in graph.values():\n"
            "        all_nodes.update(nbrs)\n"
            "    for node in sorted(all_nodes):\n"
            "        if node not in indices:\n"
            "            strongconnect(node)\n\n"
            "    sccs.sort(key=lambda c: c[0])\n"
            "    return sccs\n"
        ),
    },
    {
        "task_id": "graph_kahn_lex_toposort",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Lexicographically Smallest Topological Ordering with Cycle Detection",
        "prompt": (
            "Given a list of unique task names `nodes` and directed dependency pairs `edges` where "
            "`(u, v)` means `u` must precede `v`, return the lexicographically smallest valid topological "
            "ordering. If the graph contains a cycle, return `None`."
        ),
        "entrypoint": "lex_topological_sort",
        "reference_complexity": "O((V + E) log V) time, O(V + E) space",
        "tags": ["graph", "toposort", "kahn", "heap", "dag"],
        "tests": [
            "assert lex_topological_sort([], []) == []",
            "assert lex_topological_sort(['c', 'a', 'b'], [('c', 'a')]) == ['b', 'c', 'a']",
            "assert lex_topological_sort(['a', 'b', 'c'], [('a', 'b'), ('b', 'c'), ('c', 'a')]) is None",
            "assert lex_topological_sort(['d', 'b', 'c', 'a'], [('a', 'c'), ('b', 'c'), ('c', 'd')]) == ['a', 'b', 'c', 'd']",
            "assert lex_topological_sort(['x'], [('x', 'x')]) is None",
        ],
        "reasoning": (
            "1. Standard Kahn's algorithm uses a FIFO queue to emit any valid topological order. To obtain "
            "the lexicographically smallest order, replace the queue with a min-heap (`heapq`) holding all "
            "currently zero-indegree nodes.\n"
            "2. Greedy optimality: at every step, among all nodes whose prerequisites are already satisfied, "
            "picking the lexicographically smallest node cannot block any valid continuation and strictly "
            "minimizes the output sequence at the earliest position.\n"
            "3. Cycle detection: if `len(order) < len(nodes)`, at least one strongly connected cycle remained "
            "with positive indegree, so return `None`.\n"
            "4. Edge cases: empty graph, self-loops, disconnected components, duplicate edges.\n"
            "5. Complexity: Each vertex is pushed/popped once in O(log V) and each edge relaxed once -> "
            "O((V + E) log V) time and O(V + E) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def lex_topological_sort(\n"
            "    nodes: List[str],\n"
            "    edges: List[Tuple[str, str]],\n"
            ") -> Optional[List[str]]:\n"
            '    """Return lexicographically smallest topological sort, or None on cycle."""\n'
            "    adj: Dict[str, List[str]] = {n: [] for n in nodes}\n"
            "    indeg: Dict[str, int] = {n: 0 for n in nodes}\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        indeg[v] += 1\n\n"
            "    heap = [n for n, d in indeg.items() if d == 0]\n"
            "    heapq.heapify(heap)\n"
            "    order: List[str] = []\n\n"
            "    while heap:\n"
            "        u = heapq.heappop(heap)\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                heapq.heappush(heap, v)\n\n"
            "    return order if len(order) == len(nodes) else None\n"
        ),
    },
    {
        "task_id": "graph_kruskal_mst",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Minimum Spanning Tree Cost via Kruskal & Union-Find",
        "prompt": (
            "Given `n` vertices labeled `0..n-1` and a list of undirected weighted edges `(u, v, weight)`, "
            "return the total weight of a Minimum Spanning Tree, or `None` if the graph is disconnected "
            "(for `n <= 1`, return `0`)."
        ),
        "entrypoint": "kruskal_mst_cost",
        "reference_complexity": "O(E log E) time, O(V) space",
        "tags": ["graph", "mst", "kruskal", "union-find", "dsu"],
        "tests": [
            "assert kruskal_mst_cost(0, []) == 0",
            "assert kruskal_mst_cost(1, []) == 0",
            "assert kruskal_mst_cost(4, [(0, 1, 10), (0, 2, 6), (0, 3, 5), (1, 3, 15), (2, 3, 4)]) == 19",
            "assert kruskal_mst_cost(4, [(0, 1, 1), (2, 3, 2)]) is None",
            "assert kruskal_mst_cost(3, [(0, 1, 5), (0, 1, 2), (1, 2, 3)]) == 5",
        ],
        "reasoning": (
            "1. Kruskal's algorithm sorts all edges by ascending weight and greedily adds an edge iff its "
            "endpoints belong to different connected components (cut property guarantees optimality).\n"
            "2. Use Disjoint Set Union (Union-Find) with both path compression (`find`) and union by rank "
            "so each connectivity check/merge runs in amortized O(alpha(V)) ~ O(1).\n"
            "3. Stop early once `edges_used == n - 1`. If after scanning all edges `edges_used < n - 1`, "
            "the graph is disconnected -> return `None`.\n"
            "4. Edge cases: `n <= 1` returns 0; parallel edges (heavier one skipped automatically); self-loops.\n"
            "5. Complexity: Sorting edges dominates at O(E log E) time, O(V) space for DSU arrays."
        ),
        "code": (
            "from typing import List, Optional, Tuple\n\n\n"
            "def kruskal_mst_cost(n: int, edges: List[Tuple[int, int, int]]) -> Optional[int]:\n"
            '    """Return Minimum Spanning Tree total weight, or None if disconnected."""\n'
            "    if n <= 1:\n"
            "        return 0\n"
            "    parent = list(range(n))\n"
            "    rank = [0] * n\n\n"
            "    def find(x: int) -> int:\n"
            "        while parent[x] != x:\n"
            "            parent[x] = parent[parent[x]]\n"
            "            x = parent[x]\n"
            "        return x\n\n"
            "    total = 0\n"
            "    used = 0\n"
            "    for u, v, w in sorted(edges, key=lambda e: e[2]):\n"
            "        ru, rv = find(u), find(v)\n"
            "        if ru == rv:\n"
            "            continue\n"
            "        if rank[ru] < rank[rv]:\n"
            "            ru, rv = rv, ru\n"
            "        parent[rv] = ru\n"
            "        if rank[ru] == rank[rv]:\n"
            "            rank[ru] += 1\n"
            "        total += w\n"
            "        used += 1\n"
            "        if used == n - 1:\n"
            "            return total\n"
            "    return None\n"
        ),
    },
    {
        "task_id": "string_kmp_search",
        "category": "strings",
        "difficulty": "medium",
        "title": "Knuth-Morris-Pratt (KMP) All Occurrences Search",
        "prompt": (
            "Given strings `text` and `pattern`, return a sorted list of all 0-based starting indices "
            "where `pattern` occurs in `text` (including overlapping occurrences). If `pattern` is empty, "
            "return `[]`."
        ),
        "entrypoint": "kmp_find_all",
        "reference_complexity": "O(n + m) time, O(m) space",
        "tags": ["string", "kmp", "prefix-function"],
        "tests": [
            "assert kmp_find_all('ababa', 'aba') == [0, 2]",
            "assert kmp_find_all('aaaaa', 'aa') == [0, 1, 2, 3]",
            "assert kmp_find_all('hello world', 'xyz') == []",
            "assert kmp_find_all('abc', '') == []",
            "assert kmp_find_all('', 'a') == []",
            "assert kmp_find_all('ababababca', 'abababca') == [2]",
        ],
        "reasoning": (
            "1. Naive pattern matching degrades to O(n * m) on repetitive inputs like `'aaaa...b'`. "
            "KMP precomputes the longest proper prefix-suffix (LPS / pi) array of `pattern` in O(m) time.\n"
            "2. Invariant: `lps[i]` is the length of the longest proper prefix of `pattern[:i+1]` that is "
            "also a suffix of `pattern[:i+1]`. On a mismatch at `pattern[j]`, we jump `j = lps[j - 1]` "
            "without ever backing up the text cursor `i`.\n"
            "3. When `j == len(pattern)`, we record match start `i - j + 1` and immediately fall back "
            "`j = lps[j - 1]` to detect overlapping occurrences (e.g. `'aba'` inside `'ababa'`).\n"
            "4. Edge cases: empty pattern, empty text, pattern longer than text, fully overlapping matches.\n"
            "5. Complexity: Both loops amortize `j` increments/decrements to O(n + m) time and O(m) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def kmp_find_all(text: str, pattern: str) -> List[int]:\n"
            '    """Return all starting indices of pattern in text via KMP in O(n + m) time."""\n'
            "    m = len(pattern)\n"
            "    if m == 0 or m > len(text):\n"
            "        return []\n\n"
            "    lps = [0] * m\n"
            "    length = 0\n"
            "    for i in range(1, m):\n"
            "        while length > 0 and pattern[i] != pattern[length]:\n"
            "            length = lps[length - 1]\n"
            "        if pattern[i] == pattern[length]:\n"
            "            length += 1\n"
            "            lps[i] = length\n\n"
            "    matches: List[int] = []\n"
            "    j = 0\n"
            "    for i, ch in enumerate(text):\n"
            "        while j > 0 and ch != pattern[j]:\n"
            "            j = lps[j - 1]\n"
            "        if ch == pattern[j]:\n"
            "            j += 1\n"
            "            if j == m:\n"
            "                matches.append(i - m + 1)\n"
            "                j = lps[j - 1]\n"
            "    return matches\n"
        ),
    },
    {
        "task_id": "string_manacher_palindrome",
        "category": "strings",
        "difficulty": "hard",
        "title": "Longest Palindromic Substring via Manacher's Algorithm",
        "prompt": (
            "Given a string `s`, return its longest palindromic substring in linear O(n) time. "
            "If multiple palindromes tie for maximum length, return the leftmost one."
        ),
        "entrypoint": "longest_palindrome",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["string", "manacher", "palindrome"],
        "tests": [
            "assert longest_palindrome('') == ''",
            "assert longest_palindrome('a') == 'a'",
            "assert longest_palindrome('babad') == 'bab'",
            "assert longest_palindrome('cbbd') == 'bb'",
            "assert longest_palindrome('racecar') == 'racecar'",
            "assert longest_palindrome('abacdfgdcaba') == 'aba'",
        ],
        "reasoning": (
            "1. Center-expansion takes O(n^2) worst-case time. Manacher's algorithm achieves linear O(n) "
            "by unifying odd and even palindromes via sentinel insertion (`^#c0#c1#...#$`) and exploiting "
            "palindrome symmetry around the rightmost known palindrome `[center - R, center + R]`.\n"
            "2. For each index `i` inside `(1, len(t) - 1)`, if `i < right`, its mirror `2 * center - i` "
            "provides a guaranteed lower bound `p[i] = min(right - i, p[mirror])`. We only expand beyond "
            "`right`, so `right` moves strictly right at most `2n` times total!\n"
            "3. Mapping back to original string indices: a transformed center `best_c` with radius `best_r` "
            "corresponds to start index `(best_c - best_r) // 2` and length `best_r`.\n"
            "4. Using strict `>` when updating `best_r` guarantees returning the leftmost maximum palindrome.\n"
            "5. Edge cases: empty string, single char, even vs odd palindromes. Complexity: O(n) time and O(n) space."
        ),
        "code": (
            "def longest_palindrome(s: str) -> str:\n"
            '    """Return the leftmost longest palindromic substring in O(n) via Manacher."""\n'
            "    if len(s) <= 1:\n"
            "        return s\n"
            "    t = '^#' + '#'.join(s) + '#$'\n"
            "    n = len(t)\n"
            "    p = [0] * n\n"
            "    center = 0\n"
            "    right = 0\n"
            "    best_r = 0\n"
            "    best_c = 0\n\n"
            "    for i in range(1, n - 1):\n"
            "        if i < right:\n"
            "            p[i] = min(right - i, p[2 * center - i])\n"
            "        while t[i + 1 + p[i]] == t[i - 1 - p[i]]:\n"
            "            p[i] += 1\n"
            "        if i + p[i] > right:\n"
            "            center = i\n"
            "            right = i + p[i]\n"
            "        if p[i] > best_r:\n"
            "            best_r = p[i]\n"
            "            best_c = i\n\n"
            "    start = (best_c - best_r) // 2\n"
            "    return s[start : start + best_r]\n"
        ),
    },
    {
        "task_id": "ds_fenwick_tree",
        "category": "data_structures",
        "difficulty": "medium",
        "title": "Fenwick Tree (Binary Indexed Tree) for Point Updates & Range Sums",
        "prompt": (
            "Implement a `FenwickTree` class initialized from a list of integers `nums` (0-indexed API), "
            "supporting:\n"
            "- `add(index: int, delta: int) -> None`: add `delta` to `nums[index]`\n"
            "- `prefix_sum(index: int) -> int`: sum of `nums[0..index]` inclusive (returns 0 if `index < 0`)\n"
            "- `range_sum(left: int, right: int) -> int`: sum of `nums[left..right]` inclusive"
        ),
        "entrypoint": "FenwickTree",
        "reference_complexity": "O(n) build, O(log n) update & query, O(n) space",
        "tags": ["fenwick-tree", "bit", "range-query"],
        "tests": [
            "ft = FenwickTree([1, 3, 5, 7, 9]); assert ft.range_sum(0, 4) == 25",
            "ft = FenwickTree([1, 3, 5, 7, 9]); ft.add(2, 5); assert ft.range_sum(1, 3) == 20",
            "ft = FenwickTree([1, 3, 5, 7, 9]); assert ft.prefix_sum(-1) == 0 and ft.prefix_sum(0) == 1",
            "ft = FenwickTree([]); assert ft.range_sum(0, -1) == 0",
            "ft = FenwickTree([-2, 4, -1, 5]); ft.add(0, 2); assert ft.range_sum(0, 3) == 8",
        ],
        "reasoning": (
            "1. A Fenwick Tree (BIT) stores partial sums in a 1-indexed array `tree[1..n]`, where `tree[i]` "
            "covers the `i & -i` (lowest set bit) elements ending at `i`.\n"
            "2. O(n) linear build optimization: instead of calling `add()` n times in O(n log n), copy `nums` "
            "into `tree[1:]` and propagate each `tree[i]` upward to its direct parent `j = i + (i & -i)`.\n"
            "3. Point update `add(idx, delta)` walks `i += i & -i` up to `n`; `prefix_sum(idx)` walks "
            "`i -= i & -i` down to 0; `range_sum(l, r)` is `prefix_sum(r) - prefix_sum(l - 1)` when `l <= r`.\n"
            "4. Edge cases: empty list, `index < 0`, `left > right`, negative values and deltas.\n"
            "5. Complexity: O(n) build, O(log n) per update/query, O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "class FenwickTree:\n"
            '    """0-indexed Fenwick Tree (Binary Indexed Tree) with O(n) construction."""\n\n'
            "    def __init__(self, nums: List[int]) -> None:\n"
            "        self._n = len(nums)\n"
            "        self._tree = [0] + list(nums)\n"
            "        for i in range(1, self._n + 1):\n"
            "            parent = i + (i & -i)\n"
            "            if parent <= self._n:\n"
            "                self._tree[parent] += self._tree[i]\n\n"
            "    def add(self, index: int, delta: int) -> None:\n"
            "        i = index + 1\n"
            "        while i <= self._n:\n"
            "            self._tree[i] += delta\n"
            "            i += i & -i\n\n"
            "    def prefix_sum(self, index: int) -> int:\n"
            "        if index < 0 or self._n == 0:\n"
            "            return 0\n"
            "        i = min(index + 1, self._n)\n"
            "        total = 0\n"
            "        while i > 0:\n"
            "            total += self._tree[i]\n"
            "            i -= i & -i\n"
            "        return total\n\n"
            "    def range_sum(self, left: int, right: int) -> int:\n"
            "        if left > right or self._n == 0:\n"
            "            return 0\n"
            "        return self.prefix_sum(right) - self.prefix_sum(left - 1)\n"
        ),
    },
    {
        "task_id": "ds_trie_autocomplete",
        "category": "data_structures",
        "difficulty": "medium",
        "title": "Prefix Trie with Frequency-Ranked Top-K Autocomplete",
        "prompt": (
            "Implement a `FrequencyTrie` supporting:\n"
            "- `insert(word: str, count: int = 1) -> None`: record `word` with additive weight `count`\n"
            "- `suggest(prefix: str, k: int = 3) -> list[str]`: return up to `k` words starting with `prefix`, "
            "ordered by descending frequency and ascending lexicographical order on ties."
        ),
        "entrypoint": "FrequencyTrie",
        "reference_complexity": "O(L) insert, O(P + S log k) suggest where S is subtree size",
        "tags": ["trie", "prefix-tree", "autocomplete", "heap"],
        "tests": [
            "t = FrequencyTrie(); t.insert('apple', 5); t.insert('app', 5); t.insert('apricot', 2); assert t.suggest('ap', 2) == ['app', 'apple']",
            "t = FrequencyTrie(); t.insert('cat', 3); t.insert('cat', 4); t.insert('car', 6); assert t.suggest('ca', 2) == ['cat', 'car']",
            "t = FrequencyTrie(); assert t.suggest('none', 3) == []",
            "t = FrequencyTrie(); t.insert('a', 1); t.insert('ab', 2); t.insert('abc', 3); assert t.suggest('', 2) == ['abc', 'ab']",
            "t = FrequencyTrie(); t.insert('z', 1); assert t.suggest('z', 0) == []",
        ],
        "reasoning": (
            "1. Represent each Trie node compactly with `children: dict[str, _TrieNode]` and `freq: int` "
            "(positive iff a word terminates at this node).\n"
            "2. `insert(word, count)` walks/creates characters in O(|word|) and accumulates `node.freq += count`.\n"
            "3. `suggest(prefix, k)` first navigates to the prefix node in O(|prefix|); if missing or `k <= 0`, "
            "returns `[]`. Then a DFS collects `(word, freq)` pairs from the prefix subtree and selects the top-k "
            "by `(-freq, word)` using `heapq.nsmallest(k, ...)`.\n"
            "4. Edge cases: repeated inserts accumulate frequency; empty prefix returns global top-k; `k == 0`; "
            "tie-breaking is strictly lexicographical.\n"
            "5. Complexity: O(|word|) insert; O(|prefix| + S log k) suggest; O(total stored characters) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "class _TrieNode:\n"
            "    __slots__ = ('children', 'freq')\n\n"
            "    def __init__(self) -> None:\n"
            "        self.children: Dict[str, _TrieNode] = {}\n"
            "        self.freq: int = 0\n\n\n"
            "class FrequencyTrie:\n"
            '    """Prefix trie supporting weighted word insertion and top-k autocomplete."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._root = _TrieNode()\n\n"
            "    def insert(self, word: str, count: int = 1) -> None:\n"
            "        node = self._root\n"
            "        for ch in word:\n"
            "            nxt = node.children.get(ch)\n"
            "            if nxt is None:\n"
            "                nxt = _TrieNode()\n"
            "                node.children[ch] = nxt\n"
            "            node = nxt\n"
            "        node.freq += count\n\n"
            "    def suggest(self, prefix: str, k: int = 3) -> List[str]:\n"
            "        if k <= 0:\n"
            "            return []\n"
            "        node = self._root\n"
            "        for ch in prefix:\n"
            "            node = node.children.get(ch)\n"
            "            if node is None:\n"
            "                return []\n\n"
            "        candidates: List[Tuple[int, str]] = []\n"
            "        stack: List[Tuple[_TrieNode, str]] = [(node, prefix)]\n"
            "        while stack:\n"
            "            cur, text = stack.pop()\n"
            "            if cur.freq > 0:\n"
            "                candidates.append((-cur.freq, text))\n"
            "            for ch, child in cur.children.items():\n"
            "                stack.append((child, text + ch))\n\n"
            "        top = heapq.nsmallest(k, candidates)\n"
            "        return [word for _neg_freq, word in top]\n"
        ),
    },
    {
        "task_id": "ds_iterative_segment_tree",
        "category": "data_structures",
        "difficulty": "hard",
        "title": "Iterative Segment Tree for Range Minimum Query",
        "prompt": (
            "Implement an iterative `RangeMinSegmentTree` initialized with a non-empty list of integers `nums`, "
            "supporting:\n"
            "- `update(index: int, value: int) -> None`: set `nums[index] = value`\n"
            "- `query_min(left: int, right: int) -> int`: return `min(nums[left:right])` (half-open `[left, right)`)."
        ),
        "entrypoint": "RangeMinSegmentTree",
        "reference_complexity": "O(n) build, O(log n) update & query, O(n) space",
        "tags": ["segment-tree", "rmq", "data-structures"],
        "tests": [
            "st = RangeMinSegmentTree([5, 2, 6, 3, 1, 4]); assert st.query_min(0, 6) == 1",
            "st = RangeMinSegmentTree([5, 2, 6, 3, 1, 4]); assert st.query_min(0, 3) == 2 and st.query_min(1, 4) == 2",
            "st = RangeMinSegmentTree([5, 2, 6, 3, 1, 4]); st.update(4, 9); assert st.query_min(0, 6) == 2 and st.query_min(3, 6) == 3",
            "st = RangeMinSegmentTree([7]); assert st.query_min(0, 1) == 7; st.update(0, -3); assert st.query_min(0, 1) == -3",
            "st = RangeMinSegmentTree([-10, -20, -5]); assert st.query_min(0, 2) == -20",
        ],
        "reasoning": (
            "1. A bottom-up iterative segment tree stores leaves at `tree[n..2n-1]` and internal nodes at "
            "`tree[1..n-1]`, requiring exactly `2n` slots (no power-of-two padding or recursion overhead).\n"
            "2. Build in O(n) by filling `tree[n:] = nums` and computing `tree[i] = min(tree[2*i], tree[2*i+1])` "
            "downward from `n - 1` to `1`.\n"
            "3. Point update sets `tree[idx + n] = value` and bubbles up `i >>= 1` recomputing `min(tree[2i], tree[2i+1])`.\n"
            "4. Half-open range query `[l, r)`: start with `l += n, r += n`. Whenever `l` is odd, include `tree[l]` "
            "and increment `l`; whenever `r` is odd, decrement `r` and include `tree[r]`; then shift both `l >>= 1, r >>= 1`.\n"
            "5. Edge cases: single-element array, negative numbers, full-range query. Complexity: O(n) build, O(log n) op, O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "class RangeMinSegmentTree:\n"
            '    """Bottom-up iterative segment tree for half-open [left, right) RMQ."""\n\n'
            "    def __init__(self, nums: List[int]) -> None:\n"
            "        if not nums:\n"
            "            raise ValueError('nums must be non-empty')\n"
            "        self._n = len(nums)\n"
            "        self._tree = [0] * (2 * self._n)\n"
            "        self._tree[self._n :] = nums\n"
            "        for i in range(self._n - 1, 0, -1):\n"
            "            left_v = self._tree[i << 1]\n"
            "            right_v = self._tree[(i << 1) | 1]\n"
            "            self._tree[i] = left_v if left_v < right_v else right_v\n\n"
            "    def update(self, index: int, value: int) -> None:\n"
            "        i = index + self._n\n"
            "        self._tree[i] = value\n"
            "        i >>= 1\n"
            "        while i > 0:\n"
            "            left_v = self._tree[i << 1]\n"
            "            right_v = self._tree[(i << 1) | 1]\n"
            "            self._tree[i] = left_v if left_v < right_v else right_v\n"
            "            i >>= 1\n\n"
            "    def query_min(self, left: int, right: int) -> int:\n"
            "        if left >= right:\n"
            "            raise ValueError('Expected left < right')\n"
            "        l = left + self._n\n"
            "        r = right + self._n\n"
            "        best: int | None = None\n"
            "        while l < r:\n"
            "            if l & 1:\n"
            "                v = self._tree[l]\n"
            "                best = v if best is None or v < best else best\n"
            "                l += 1\n"
            "            if r & 1:\n"
            "                r -= 1\n"
            "                v = self._tree[r]\n"
            "                best = v if best is None or v < best else best\n"
            "            l >>= 1\n"
            "            r >>= 1\n"
            "        assert best is not None\n"
            "        return best\n"
        ),
    },
    {
        "task_id": "sys_lru_cache",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "O(1) Thread-Safe-Ready Doubly-Linked LRU Cache (From Scratch)",
        "prompt": (
            "Implement an `LRUCache(capacity: int)` class from scratch using a hash map and a doubly "
            "linked list (without using `OrderedDict`), supporting O(1) `get(key)` (returning `-1` if absent) "
            "and O(1) `put(key, value)` with least-recently-used eviction."
        ),
        "entrypoint": "LRUCache",
        "reference_complexity": "O(1) get and put, O(capacity) space",
        "tags": ["systems", "lru", "doubly-linked-list", "cache"],
        "tests": [
            "c = LRUCache(2); c.put(1, 10); c.put(2, 20); assert c.get(1) == 10; c.put(3, 30); assert c.get(2) == -1 and c.get(3) == 30",
            "c = LRUCache(2); c.put(1, 1); c.put(1, 99); c.put(2, 2); assert c.get(1) == 99 and c.get(2) == 2",
            "c = LRUCache(1); c.put(1, 1); c.put(2, 2); assert c.get(1) == -1 and c.get(2) == 2",
            "c = LRUCache(0); c.put(1, 1); assert c.get(1) == -1",
            "c = LRUCache(2); assert c.get(42) == -1",
        ],
        "reasoning": (
            "1. Achieving strict O(1) `get` and `put` requires combining a hash map `key -> Node` for O(1) "
            "lookup with a doubly linked list for O(1) promotion to MRU and O(1) eviction from LRU.\n"
            "2. Sentinel head & tail dummy nodes eliminate all null-pointer edge cases when inserting into "
            "an empty list or removing the sole element.\n"
            "3. Two primitives `_remove(node)` and `_add_front(node)` compose cleanly:\n"
            "   - `get(key)`: look up node, move to front, return `node.val`.\n"
            "   - `put(key, val)`: if capacity <= 0 return immediately; if key exists update value & move to "
            "front; else insert at front and if `len(map) > capacity`, evict `tail.prev` and delete its key.\n"
            "4. Edge cases: `capacity == 0`, `capacity == 1`, overwriting existing keys without changing size.\n"
            "5. Complexity: Strictly O(1) time per operation and O(capacity) space."
        ),
        "code": (
            "from typing import Dict, Optional\n\n\n"
            "class _Node:\n"
            "    __slots__ = ('key', 'val', 'prev', 'next')\n\n"
            "    def __init__(self, key: int = 0, val: int = 0) -> None:\n"
            "        self.key = key\n"
            "        self.val = val\n"
            "        self.prev: Optional[_Node] = None\n"
            "        self.next: Optional[_Node] = None\n\n\n"
            "class LRUCache:\n"
            '    """O(1) LRU cache backed by a dict and sentinel doubly-linked list."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        self._cap = max(0, capacity)\n"
            "        self._map: Dict[int, _Node] = {}\n"
            "        self._head = _Node()\n"
            "        self._tail = _Node()\n"
            "        self._head.next = self._tail\n"
            "        self._tail.prev = self._head\n\n"
            "    def _remove(self, node: _Node) -> None:\n"
            "        p, n = node.prev, node.next\n"
            "        assert p is not None and n is not None\n"
            "        p.next = n\n"
            "        n.prev = p\n\n"
            "    def _add_front(self, node: _Node) -> None:\n"
            "        first = self._head.next\n"
            "        assert first is not None\n"
            "        node.prev = self._head\n"
            "        node.next = first\n"
            "        self._head.next = node\n"
            "        first.prev = node\n\n"
            "    def get(self, key: int) -> int:\n"
            "        node = self._map.get(key)\n"
            "        if node is None:\n"
            "            return -1\n"
            "        self._remove(node)\n"
            "        self._add_front(node)\n"
            "        return node.val\n\n"
            "    def put(self, key: int, value: int) -> None:\n"
            "        if self._cap == 0:\n"
            "            return\n"
            "        node = self._map.get(key)\n"
            "        if node is not None:\n"
            "            node.val = value\n"
            "            self._remove(node)\n"
            "            self._add_front(node)\n"
            "            return\n"
            "        new_node = _Node(key, value)\n"
            "        self._map[key] = new_node\n"
            "        self._add_front(new_node)\n"
            "        if len(self._map) > self._cap:\n"
            "            lru = self._tail.prev\n"
            "            assert lru is not None and lru is not self._head\n"
            "            self._remove(lru)\n"
            "            del self._map[lru.key]\n"
        ),
    },
    {
        "task_id": "sys_token_bucket_rate_limiter",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Deterministic Token-Bucket Rate Limiter (Injectable Clock)",
        "prompt": (
            "Implement a `TokenBucket(capacity: float, refill_rate: float, now: float = 0.0)` class "
            "starting full at `capacity` tokens. Provide `allow(cost: float, now: float) -> bool` which "
            "refills tokens smoothly at `refill_rate` tokens/sec (capped at `capacity`, ignoring backward "
            "clock jitter) and atomically consumes `cost` iff enough tokens are available."
        ),
        "entrypoint": "TokenBucket",
        "reference_complexity": "O(1) time, O(1) space",
        "tags": ["systems", "rate-limiter", "token-bucket"],
        "tests": [
            "tb = TokenBucket(10.0, 2.0, now=0.0); assert tb.allow(6.0, 0.0) and not tb.allow(5.0, 0.0)",
            "tb = TokenBucket(10.0, 2.0, now=0.0); assert tb.allow(10.0, 0.0); assert tb.allow(4.0, 2.0) and not tb.allow(1.0, 2.0)",
            "tb = TokenBucket(5.0, 1.0, now=0.0); assert tb.allow(5.0, 0.0); assert tb.allow(5.0, 100.0) and not tb.allow(1.0, 100.0)",
            "tb = TokenBucket(5.0, 1.0, now=10.0); assert tb.allow(3.0, 8.0) and tb.allow(2.0, 9.0)",
            "tb = TokenBucket(5.0, 1.0, now=0.0); assert not tb.allow(6.0, 50.0)",
        ],
        "reasoning": (
            "1. Lazy refill avoids background timers: store `(tokens, last_ts)`. On every `allow(cost, now)`, "
            "compute `elapsed = max(0.0, now - self._last_ts)` so non-monotonic clock jitter never subtracts tokens.\n"
            "2. Update `self._tokens = min(self._capacity, self._tokens + elapsed * self._refill_rate)` and "
            "`self._last_ts = max(self._last_ts, now)`.\n"
            "3. Atomicity invariant: if `cost <= self._tokens + 1e-12`, deduct `cost` (clamped >= 0) and return "
            "`True`; otherwise do NOT deduct any tokens and return `False`.\n"
            "4. Edge cases: `cost > capacity` (always rejected even after long idle), negative cost rejected, "
            "floating-point rounding epsilon, backward timestamps.\n"
            "5. Complexity: O(1) time and O(1) space per check."
        ),
        "code": (
            "class TokenBucket:\n"
            '    """O(1) lazy-refill token bucket rate limiter with injectable timestamp."""\n\n'
            "    def __init__(self, capacity: float, refill_rate: float, now: float = 0.0) -> None:\n"
            "        if capacity < 0 or refill_rate < 0:\n"
            "            raise ValueError('capacity and refill_rate must be non-negative')\n"
            "        self._capacity = float(capacity)\n"
            "        self._rate = float(refill_rate)\n"
            "        self._tokens = float(capacity)\n"
            "        self._last_ts = float(now)\n\n"
            "    def available(self, now: float) -> float:\n"
            "        elapsed = max(0.0, float(now) - self._last_ts)\n"
            "        return min(self._capacity, self._tokens + elapsed * self._rate)\n\n"
            "    def allow(self, cost: float, now: float) -> bool:\n"
            "        if cost < 0:\n"
            "            raise ValueError('cost must be non-negative')\n"
            "        now_f = float(now)\n"
            "        if now_f > self._last_ts:\n"
            "            elapsed = now_f - self._last_ts\n"
            "            self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)\n"
            "            self._last_ts = now_f\n"
            "        if cost <= self._tokens + 1e-12:\n"
            "            self._tokens = max(0.0, self._tokens - cost)\n"
            "            return True\n"
            "        return False\n"
        ),
    },
    {
        "task_id": "sys_consistent_hash_ring",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "Consistent Hashing Ring with Virtual Nodes",
        "prompt": (
            "Implement a `ConsistentHashRing(replicas: int = 64)` supporting:\n"
            "- `add_node(node: str) -> None`\n"
            "- `remove_node(node: str) -> None`\n"
            "- `get_node(key: str) -> str | None`: returns the responsible physical node clockwise on the ring "
            "(using SHA-256), or `None` if the ring is empty."
        ),
        "entrypoint": "ConsistentHashRing",
        "reference_complexity": "O(R log(NR)) node add/remove, O(log(NR)) lookup, O(NR) space",
        "tags": ["distributed-systems", "consistent-hashing", "binary-search"],
        "tests": [
            "r = ConsistentHashRing(32); assert r.get_node('k1') is None",
            "r = ConsistentHashRing(32); r.add_node('s1'); assert r.get_node('any') == 's1'",
            "r = ConsistentHashRing(64); [r.add_node(f's{i}') for i in range(4)]; before = {f'k{j}': r.get_node(f'k{j}') for j in range(400)}; r.add_node('s4'); moved = sum(before[k] != r.get_node(k) for k in before); assert 0.05 <= moved / 400 <= 0.40",
            "r = ConsistentHashRing(16); r.add_node('a'); r.add_node('b'); r.remove_node('a'); assert all(r.get_node(f'x{i}') == 'b' for i in range(20))",
            "r = ConsistentHashRing(16); r.add_node('a'); r.remove_node('a'); assert r.get_node('k') is None",
        ],
        "reasoning": (
            "1. Naive `hash(key) % N` remaps nearly 100% of keys when N changes. Consistent hashing maps "
            "both keys and `replicas` virtual nodes per physical server onto the same `[0, 2^64)` ring via "
            "deterministic SHA-256 hashing (`hashlib.sha256`).\n"
            "2. Store sorted ring positions in `self._keys: list[int]` and mapping `self._ring[pos] = node`. "
            "To look up a key, compute `h = _hash(key)`, find `idx = bisect_left(self._keys, h)`, and wrap "
            "around (`idx = 0`) if `idx == len(self._keys)`.\n"
            "3. Adding a node inserts its `replicas` virtual points via `insort`; removing a node deletes "
            "only its virtual points. Adding a 5th node to 4 nodes moves ~1/5 (~20%) of keys instead of ~80%.\n"
            "4. Edge cases: empty ring returns `None`; idempotent `add_node`/`remove_node`; ring wrap-around.\n"
            "5. Complexity: O(log(NR)) lookup, O(NR) space."
        ),
        "code": (
            "import bisect\n"
            "import hashlib\n"
            "from typing import Dict, List, Optional, Set\n\n\n"
            "class ConsistentHashRing:\n"
            '    """SHA-256 consistent hashing ring with configurable virtual nodes."""\n\n'
            "    def __init__(self, replicas: int = 64) -> None:\n"
            "        if replicas <= 0:\n"
            "            raise ValueError('replicas must be positive')\n"
            "        self._replicas = replicas\n"
            "        self._nodes: Set[str] = set()\n"
            "        self._ring: Dict[int, str] = {}\n"
            "        self._keys: List[int] = []\n\n"
            "    @staticmethod\n"
            "    def _hash(value: str) -> int:\n"
            "        digest = hashlib.sha256(value.encode('utf-8')).digest()\n"
            "        return int.from_bytes(digest[:8], 'big')\n\n"
            "    def add_node(self, node: str) -> None:\n"
            "        if node in self._nodes:\n"
            "            return\n"
            "        self._nodes.add(node)\n"
            "        for i in range(self._replicas):\n"
            "            h = self._hash(f'{node}#{i}')\n"
            "            if h not in self._ring:\n"
            "                self._ring[h] = node\n"
            "                bisect.insort(self._keys, h)\n\n"
            "    def remove_node(self, node: str) -> None:\n"
            "        if node not in self._nodes:\n"
            "            return\n"
            "        self._nodes.remove(node)\n"
            "        for i in range(self._replicas):\n"
            "            h = self._hash(f'{node}#{i}')\n"
            "            if self._ring.get(h) == node:\n"
            "                del self._ring[h]\n"
            "                idx = bisect.bisect_left(self._keys, h)\n"
            "                if idx < len(self._keys) and self._keys[idx] == h:\n"
            "                    self._keys.pop(idx)\n\n"
            "    def get_node(self, key: str) -> Optional[str]:\n"
            "        if not self._keys:\n"
            "            return None\n"
            "        h = self._hash(key)\n"
            "        idx = bisect.bisect_left(self._keys, h)\n"
            "        if idx == len(self._keys):\n"
            "            idx = 0\n"
            "        return self._ring[self._keys[idx]]\n"
        ),
    },
    {
        "task_id": "sys_dag_critical_path",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "DAG Task Scheduler: Minimum Makespan & Critical Path",
        "prompt": (
            "Given a dict `durations: dict[str, int]` (positive integer duration per task) and a list of "
            "precedence edges `deps: list[tuple[str, str]]` where `(u, v)` means `u` must finish before `v` "
            "starts (unlimited parallel workers), return `(makespan, critical_path)` where `makespan` is the "
            "minimum total completion time and `critical_path` is a sequence of tasks summing to `makespan`. "
            "Raise `ValueError` if a dependency cycle exists."
        ),
        "entrypoint": "dag_critical_path",
        "reference_complexity": "O(V + E) time, O(V + E) space",
        "tags": ["dag", "scheduling", "critical-path", "toposort"],
        "tests": [
            "assert dag_critical_path({}, []) == (0, [])",
            "ms, cp = dag_critical_path({'A': 3, 'B': 2, 'C': 4, 'D': 1}, [('A', 'C'), ('B', 'C'), ('C', 'D')]); assert ms == 8 and cp == ['A', 'C', 'D']",
            "ms, cp = dag_critical_path({'X': 5, 'Y': 9}, []); assert ms == 9 and cp == ['Y']",
            "try:\n    dag_critical_path({'A': 1, 'B': 1}, [('A', 'B'), ('B', 'A')])\n    assert False\nexcept ValueError:\n    pass",
            "ms, cp = dag_critical_path({'A': 2, 'B': 4, 'C': 3, 'D': 5}, [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D')]); assert ms == 11 and cp == ['A', 'B', 'D']",
        ],
        "reasoning": (
            "1. With unlimited parallelism, the earliest finish time of task `v` is "
            "`eft[v] = durations[v] + max(eft[u] for u in preds[v], default=0)`.\n"
            "2. Run Kahn's topological sort in O(V + E). When relaxing edge `(u, v)`, if `eft[u] + durations[v] > eft[v]`, "
            "update `eft[v]` and set `best_pred[v] = u`. Because every predecessor `u` finishes before `v` enters the queue, "
            "each node's `eft[v]` is finalized before `v` propagates outward.\n"
            "3. If fewer than `len(durations)` nodes are processed, a cycle exists -> raise `ValueError`.\n"
            "4. Find the task `end_node` with maximum `eft`, and reconstruct the critical path backward via `best_pred`.\n"
            "5. Edge cases: empty DAG -> `(0, [])`, disconnected parallel jobs, cycles. Complexity: O(V + E) time and space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, Dict, List, Optional, Tuple\n\n\n"
            "def dag_critical_path(\n"
            "    durations: Dict[str, int],\n"
            "    deps: List[Tuple[str, str]],\n"
            ") -> Tuple[int, List[str]]:\n"
            '    """Compute minimum parallel makespan and critical path for a task DAG."""\n'
            "    if not durations:\n"
            "        return (0, [])\n"
            "    adj: Dict[str, List[str]] = {t: [] for t in durations}\n"
            "    indeg: Dict[str, int] = {t: 0 for t in durations}\n"
            "    for u, v in deps:\n"
            "        adj[u].append(v)\n"
            "        indeg[v] += 1\n\n"
            "    eft: Dict[str, int] = dict(durations)\n"
            "    best_pred: Dict[str, Optional[str]] = {t: None for t in durations}\n"
            "    q: Deque[str] = deque(t for t, d in indeg.items() if d == 0)\n"
            "    processed = 0\n\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        processed += 1\n"
            "        for v in adj[u]:\n"
            "            cand = eft[u] + durations[v]\n"
            "            if cand > eft[v]:\n"
            "                eft[v] = cand\n"
            "                best_pred[v] = u\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                q.append(v)\n\n"
            "    if processed != len(durations):\n"
            "        raise ValueError('Cycle detected in task dependency graph')\n\n"
            "    end_task = max(durations.keys(), key=lambda t: eft[t])\n"
            "    path: List[str] = []\n"
            "    cur: Optional[str] = end_task\n"
            "    while cur is not None:\n"
            "        path.append(cur)\n"
            "        cur = best_pred[cur]\n"
            "    path.reverse()\n"
            "    return (eft[end_task], path)\n"
        ),
    },
    {
        "task_id": "parser_arithmetic_evaluator",
        "category": "parsing_compilers",
        "difficulty": "medium",
        "title": "Recursive-Descent Arithmetic Expression Evaluator",
        "prompt": (
            "Implement `eval_arithmetic(expr: str) -> int` supporting integers, whitespace, binary `+`, `-`, "
            "`*`, integer division `/` (truncating toward zero), unary `+` and `-`, and nested parentheses `(...)`, "
            "with standard operator precedence and left-associativity. Do NOT use `eval` or `ast`."
        ),
        "entrypoint": "eval_arithmetic",
        "reference_complexity": "O(n) time, O(depth) space",
        "tags": ["parser", "recursive-descent", "compiler", "precedence"],
        "tests": [
            "assert eval_arithmetic('3 + 4 * 2') == 11",
            "assert eval_arithmetic('(3 + 4) * 2') == 14",
            "assert eval_arithmetic('-5 + (2 * -(3 - 7))') == 3",
            "assert eval_arithmetic('14 - 3 / 2') == 13",
            "assert eval_arithmetic('-7 / 2') == -3",
            "assert eval_arithmetic('((10 - 2) / (1 + 1)) * -3') == -12",
        ],
        "reasoning": (
            "1. Encode precedence directly in an LL(1) grammar:\n"
            "   - `expr   := term (('+' | '-') term)*`\n"
            "   - `term   := unary (('*' | '/') unary)*`\n"
            "   - `unary  := ('+' | '-') unary | primary`\n"
            "   - `primary := INT | '(' expr ')'`\n"
            "2. Left-associativity for `+/-` and `*/` is guaranteed by looping iteratively inside `parse_expr` "
            "and `parse_term`, rather than right-recursing.\n"
            "3. Subtlety: Python's `//` floors toward negative infinity (`-7 // 2 == -4`), whereas the spec "
            "requires truncation toward zero (`-7 / 2 -> -3`), achieved cleanly via `int(a / b)` for ints "
            "(or sign-preserving `abs(a) // abs(b)` to stay exact for arbitrarily large integers!).\n"
            "4. Edge cases: stacked unary minus (`--3`, `-(3-7)`), extra whitespace, division by zero raises `ZeroDivisionError`.\n"
            "5. Complexity: Single tokenization pass + single parse pass -> O(n) time, O(nesting depth) stack space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def eval_arithmetic(expr: str) -> int:\n"
            '    """Evaluate arithmetic expression via LL(1) recursive descent without eval()."""\n'
            "    tokens: List[str] = []\n"
            "    i = 0\n"
            "    n = len(expr)\n"
            "    while i < n:\n"
            "        ch = expr[i]\n"
            "        if ch.isspace():\n"
            "            i += 1\n"
            "        elif ch.isdigit():\n"
            "            j = i\n"
            "            while j < n and expr[j].isdigit():\n"
            "                j += 1\n"
            "            tokens.append(expr[i:j])\n"
            "            i = j\n"
            "        elif ch in '+-*/()':\n"
            "            tokens.append(ch)\n"
            "            i += 1\n"
            "        else:\n"
            "            raise ValueError(f'Unexpected character: {ch!r}')\n\n"
            "    pos = 0\n\n"
            "    def peek() -> str:\n"
            "        return tokens[pos] if pos < len(tokens) else ''\n\n"
            "    def parse_expr() -> int:\n"
            "        nonlocal pos\n"
            "        val = parse_term()\n"
            "        while peek() in ('+', '-'):\n"
            "            op = tokens[pos]\n"
            "            pos += 1\n"
            "            rhs = parse_term()\n"
            "            val = val + rhs if op == '+' else val - rhs\n"
            "        return val\n\n"
            "    def parse_term() -> int:\n"
            "        nonlocal pos\n"
            "        val = parse_unary()\n"
            "        while peek() in ('*', '/'):\n"
            "            op = tokens[pos]\n"
            "            pos += 1\n"
            "            rhs = parse_unary()\n"
            "            if op == '*':\n"
            "                val *= rhs\n"
            "            else:\n"
            "                if rhs == 0:\n"
            "                    raise ZeroDivisionError('division by zero')\n"
            "                sign = -1 if (val < 0) ^ (rhs < 0) else 1\n"
            "                val = sign * (abs(val) // abs(rhs))\n"
            "        return val\n\n"
            "    def parse_unary() -> int:\n"
            "        nonlocal pos\n"
            "        if peek() == '+':\n"
            "            pos += 1\n"
            "            return parse_unary()\n"
            "        if peek() == '-':\n"
            "            pos += 1\n"
            "            return -parse_unary()\n"
            "        return parse_primary()\n\n"
            "    def parse_primary() -> int:\n"
            "        nonlocal pos\n"
            "        tok = peek()\n"
            "        if tok == '(':\n"
            "            pos += 1\n"
            "            val = parse_expr()\n"
            "            if peek() != ')':\n"
            "                raise ValueError('Missing closing parenthesis')\n"
            "            pos += 1\n"
            "            return val\n"
            "        if tok and tok[0].isdigit():\n"
            "            pos += 1\n"
            "            return int(tok)\n"
            "        raise ValueError(f'Unexpected token: {tok!r}')\n\n"
            "    result = parse_expr()\n"
            "    if pos != len(tokens):\n"
            "        raise ValueError('Trailing tokens in expression')\n"
            "    return result\n"
        ),
    },
    {
        "task_id": "graph_bipartite_check",
        "category": "graphs",
        "difficulty": "easy",
        "title": "Bipartite Graph 2-Coloring Verification",
        "prompt": (
            "Given an undirected graph represented as an adjacency list `adj: list[list[int]]` for vertices "
            "`0..n-1`, return `True` if the graph is bipartite (2-colorable without adjacent vertices sharing "
            "a color), and `False` otherwise."
        ),
        "entrypoint": "is_bipartite",
        "reference_complexity": "O(V + E) time, O(V) space",
        "tags": ["graph", "bfs", "bipartite", "coloring"],
        "tests": [
            "assert is_bipartite([]) is True",
            "assert is_bipartite([[1, 3], [0, 2], [1, 3], [0, 2]]) is True",
            "assert is_bipartite([[1, 2, 3], [0, 2], [0, 1, 3], [0, 2]]) is False",
            "assert is_bipartite([[1], [0], [3, 4], [2, 4], [2, 3]]) is False",
            "assert is_bipartite([[], [2], [1]]) is True",
            "assert is_bipartite([[0]]) is False",
        ],
        "reasoning": (
            "1. A graph is bipartite iff it contains no odd-length cycles, which is equivalent to being "
            "2-colorable via BFS/DFS across every connected component.\n"
            "2. Maintain `color = [-1] * n`. For each uncolored vertex `start`, assign `color[start] = 0` "
            "and run BFS: every neighbor `v` of `u` must have color `1 - color[u]`. If `color[v] == color[u]`, "
            "an odd cycle (or self-loop) exists -> immediately return `False`.\n"
            "3. Looping over all vertices `0..n-1` ensures disconnected graphs are fully checked (a hidden "
            "odd cycle in a later component won't be missed).\n"
            "4. Edge cases: empty graph (vacuously True), isolated nodes, self-loops (False), disconnected components.\n"
            "5. Complexity: Every vertex and edge is inspected once -> O(V + E) time and O(V) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List\n\n\n"
            "def is_bipartite(adj: List[List[int]]) -> bool:\n"
            '    """Check whether an undirected graph is 2-colorable via BFS."""\n'
            "    n = len(adj)\n"
            "    color = [-1] * n\n"
            "    for start in range(n):\n"
            "        if color[start] != -1:\n"
            "            continue\n"
            "        color[start] = 0\n"
            "        q: Deque[int] = deque([start])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            nxt_c = 1 - color[u]\n"
            "            for v in adj[u]:\n"
            "                if color[v] == -1:\n"
            "                    color[v] = nxt_c\n"
            "                    q.append(v)\n"
            "                elif color[v] != nxt_c:\n"
            "                    return False\n"
            "    return True\n"
        ),
    },
    {
        "task_id": "tree_lca_binary_lifting",
        "category": "trees",
        "difficulty": "hard",
        "title": "Lowest Common Ancestor via Binary Lifting",
        "prompt": (
            "Implement `BinaryLiftingLCA(n: int, edges: list[tuple[int, int]], root: int = 0)` for a "
            "tree with nodes `0..n-1`, providing `lca(u: int, v: int) -> int` in O(log n) per query."
        ),
        "entrypoint": "BinaryLiftingLCA",
        "reference_complexity": "O(n log n) preprocess, O(log n) query, O(n log n) space",
        "tags": ["tree", "lca", "binary-lifting"],
        "tests": [
            "t = BinaryLiftingLCA(7, [(0,1),(0,2),(1,3),(1,4),(2,5),(2,6)], 0); assert t.lca(3, 4) == 1 and t.lca(3, 6) == 0 and t.lca(4, 1) == 1",
            "t = BinaryLiftingLCA(5, [(0,1),(1,2),(2,3),(3,4)], 0); assert t.lca(4, 2) == 2 and t.lca(4, 4) == 4",
            "t = BinaryLiftingLCA(1, [], 0); assert t.lca(0, 0) == 0",
            "t = BinaryLiftingLCA(6, [(2,0),(2,1),(1,3),(1,4),(4,5)], 2); assert t.lca(5, 3) == 1 and t.lca(5, 0) == 2",
        ],
        "reasoning": (
            "1. Precompute `up[k][u]` = the `2^k`-th ancestor of node `u` (with `up[0][root] = root` so "
            "jumping past the root stays safely clamped at `root`) and `depth[u]` using an iterative BFS "
            "from `root` (avoiding Python's recursion limit on deep chain trees!).\n"
            "2. DP table transition: `up[k][u] = up[k-1][up[k-1][u]]` for `k = 1..LOG-1`.\n"
            "3. Query `lca(u, v)`:\n"
            "   - Swap so `depth[u] >= depth[v]`.\n"
            "   - Lift `u` by `diff = depth[u] - depth[v]` using its set bits.\n"
            "   - If `u == v`, return `u`.\n"
            "   - Otherwise, for `k` from `LOG-1` down to `0`, lift both whenever `up[k][u] != up[k][v]`. "
            "After the loop, both sit directly below the LCA, so return `up[0][u]`.\n"
            "4. Edge cases: `n == 1`, `u == v`, one node is ancestor of the other, non-zero root.\n"
            "5. Complexity: O(n log n) build and space, O(log n) per LCA query."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "class BinaryLiftingLCA:\n"
            '    """Iterative-BFS Binary Lifting Lowest Common Ancestor structure."""\n\n'
            "    def __init__(self, n: int, edges: List[Tuple[int, int]], root: int = 0) -> None:\n"
            "        self._log = max(1, n.bit_length())\n"
            "        adj: List[List[int]] = [[] for _ in range(n)]\n"
            "        for u, v in edges:\n"
            "            adj[u].append(v)\n"
            "            adj[v].append(u)\n\n"
            "        self._depth = [0] * n\n"
            "        self._up = [[root] * n for _ in range(self._log)]\n"
            "        visited = [False] * n\n"
            "        visited[root] = True\n"
            "        q: Deque[int] = deque([root])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v in adj[u]:\n"
            "                if not visited[v]:\n"
            "                    visited[v] = True\n"
            "                    self._depth[v] = self._depth[u] + 1\n"
            "                    self._up[0][v] = u\n"
            "                    q.append(v)\n\n"
            "        for k in range(1, self._log):\n"
            "            prev = self._up[k - 1]\n"
            "            curr = self._up[k]\n"
            "            for u in range(n):\n"
            "                curr[u] = prev[prev[u]]\n\n"
            "    def lca(self, u: int, v: int) -> int:\n"
            "        if self._depth[u] < self._depth[v]:\n"
            "            u, v = v, u\n"
            "        diff = self._depth[u] - self._depth[v]\n"
            "        bit = 0\n"
            "        while diff:\n"
            "            if diff & 1:\n"
            "                u = self._up[bit][u]\n"
            "            diff >>= 1\n"
            "            bit += 1\n"
            "        if u == v:\n"
            "            return u\n"
            "        for k in range(self._log - 1, -1, -1):\n"
            "            if self._up[k][u] != self._up[k][v]:\n"
            "                u = self._up[k][u]\n"
            "                v = self._up[k][v]\n"
            "        return self._up[0][u]\n"
        ),
    },
    {
        "task_id": "algo_word_ladder_shortest",
        "category": "graphs",
        "difficulty": "medium",
        "title": "Shortest Word Transformation Sequence Length (Bidirectional BFS)",
        "prompt": (
            "Given `begin_word`, `end_word`, and a `word_list` (all equal length lowercase strings), return "
            "the number of words in the shortest transformation sequence from `begin_word` to `end_word` "
            "changing exactly one letter per step where every intermediate word (and `end_word`) is in "
            "`word_list`. Return `0` if impossible."
        ),
        "entrypoint": "word_ladder_length",
        "reference_complexity": "O(N * L^2) worst-case, dramatically faster via bidirectional BFS, O(N * L) space",
        "tags": ["bfs", "bidirectional-bfs", "shortest-path", "strings"],
        "tests": [
            "assert word_ladder_length('hit', 'cog', ['hot', 'dot', 'dog', 'lot', 'log', 'cog']) == 5",
            "assert word_ladder_length('hit', 'cog', ['hot', 'dot', 'dog', 'lot', 'log']) == 0",
            "assert word_ladder_length('hot', 'hot', ['hot']) == 1",
            "assert word_ladder_length('a', 'c', ['a', 'b', 'c']) == 2",
            "assert word_ladder_length('lead', 'gold', ['load', 'goad', 'gold', 'lead']) == 4",
        ],
        "reasoning": (
            "1. Unidirectional BFS explores O(b^d) states; Bidirectional BFS expands from both `begin_word` "
            "and `end_word` simultaneously, always choosing the smaller frontier set, reducing explored "
            "states to O(b^(d/2)).\n"
            "2. Check `end_word in word_set` up front (early exit 0 if missing) and `begin_word == end_word` "
            "(returns 1).\n"
            "3. Remove discovered frontier words from `word_set` as soon as they enter a frontier so no word "
            "is expanded twice. For each word in the smaller frontier, mutate each character position through "
            "`'a'..'z'`; if a neighbor hits the opposite frontier, return `steps + 1` immediately!\n"
            "4. Edge cases: `end_word` absent, identical start/end, single-character words, unreachable target.\n"
            "5. Complexity: O(N * L * 26) time and O(N * L) space."
        ),
        "code": (
            "from typing import List, Set\n\n\n"
            "def word_ladder_length(begin_word: str, end_word: str, word_list: List[str]) -> int:\n"
            '    """Compute shortest word ladder length via bidirectional BFS."""\n'
            "    if begin_word == end_word:\n"
            "        return 1\n"
            "    word_set: Set[str] = set(word_list)\n"
            "    if end_word not in word_set:\n"
            "        return 0\n\n"
            "    front: Set[str] = {begin_word}\n"
            "    back: Set[str] = {end_word}\n"
            "    word_set.discard(begin_word)\n"
            "    word_set.discard(end_word)\n"
            "    steps = 1\n"
            "    alphabet = 'abcdefghijklmnopqrstuvwxyz'\n\n"
            "    while front and back:\n"
            "        if len(front) > len(back):\n"
            "            front, back = back, front\n"
            "        next_front: Set[str] = set()\n"
            "        for word in front:\n"
            "            for i in range(len(word)):\n"
            "                prefix = word[:i]\n"
            "                suffix = word[i + 1 :]\n"
            "                orig = word[i]\n"
            "                for ch in alphabet:\n"
            "                    if ch == orig:\n"
            "                        continue\n"
            "                    cand = prefix + ch + suffix\n"
            "                    if cand in back:\n"
            "                        return steps + 1\n"
            "                    if cand in word_set:\n"
            "                        word_set.remove(cand)\n"
            "                        next_front.add(cand)\n"
            "        front = next_front\n"
            "        steps += 1\n"
            "    return 0\n"
        ),
    },
    {
        "task_id": "algo_matrix_spiral_order",
        "category": "arrays",
        "difficulty": "easy",
        "title": "Clockwise Spiral Matrix Traversal",
        "prompt": (
            "Given an `m x n` 2D integer matrix, return all elements in clockwise spiral order starting "
            "from the top-left corner. Return `[]` for an empty matrix."
        ),
        "entrypoint": "spiral_order",
        "reference_complexity": "O(m * n) time, O(1) extra space",
        "tags": ["matrix", "simulation", "boundaries"],
        "tests": [
            "assert spiral_order([]) == []",
            "assert spiral_order([[]]) == []",
            "assert spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]",
            "assert spiral_order([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]) == [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]",
            "assert spiral_order([[1], [2], [3]]) == [1, 2, 3]",
            "assert spiral_order([[1, 2, 3]]) == [1, 2, 3]",
        ],
        "reasoning": (
            "1. Maintain four shrinking inclusive boundaries: `top = 0`, `bottom = m - 1`, `left = 0`, `right = n - 1`.\n"
            "2. Loop invariant: `[top..bottom] x [left..right]` is the exact unvisited rectangular submatrix.\n"
            "3. Each iteration peels up to four borders in clockwise order: top row left->right (`top += 1`), "
            "right col top->bottom (`right -= 1`), then guarded by `if top <= bottom:` bottom row right->left "
            "(`bottom -= 1`), and guarded by `if left <= right:` left col bottom->top (`left += 1`).\n"
            "4. Those two guards prevent double-visiting elements on 1-row or 1-column thin matrices!\n"
            "5. Edge cases: empty matrix, 1xN row, Mx1 column, non-square rectangles. Complexity: O(m * n) time, O(1) aux space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def spiral_order(matrix: List[List[int]]) -> List[int]:\n"
            '    """Traverse a 2D matrix in clockwise spiral order using four shrinking bounds."""\n'
            "    if not matrix or not matrix[0]:\n"
            "        return []\n"
            "    top, bottom = 0, len(matrix) - 1\n"
            "    left, right = 0, len(matrix[0]) - 1\n"
            "    out: List[int] = []\n"
            "    while top <= bottom and left <= right:\n"
            "        for c in range(left, right + 1):\n"
            "            out.append(matrix[top][c])\n"
            "        top += 1\n"
            "        for r in range(top, bottom + 1):\n"
            "            out.append(matrix[r][right])\n"
            "        right -= 1\n"
            "        if top <= bottom:\n"
            "            for c in range(right, left - 1, -1):\n"
            "                out.append(matrix[bottom][c])\n"
            "            bottom -= 1\n"
            "        if left <= right:\n"
            "            for r in range(bottom, top - 1, -1):\n"
            "                out.append(matrix[r][left])\n"
            "            left += 1\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "algo_json_diff_patch",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Deep Structural JSON Diff & Round-Trip Patch",
        "prompt": (
            "Implement `deep_diff(old, new)` returning a compact diff dict describing recursive changes "
            "between nested JSON-like dicts/primitives (`{'set': ..., 'del': [...], 'nested': ...}`), and "
            "`apply_diff(old, diff)` returning a new object equal to `new` without mutating `old`. "
            "Your entrypoint should be `deep_diff_and_patch(old, new)` returning `(diff, patched)` where "
            "`patched == new` and `old` is untouched."
        ),
        "entrypoint": "deep_diff_and_patch",
        "reference_complexity": "O(N) time and space in total JSON nodes",
        "tags": ["systems", "recursion", "immutability", "diff-patch"],
        "tests": [
            "a = {'x': 1, 'y': {'a': 2, 'b': 3}}; b = {'x': 1, 'y': {'a': 2, 'c': 4}, 'z': [1, 2]}; diff, p = deep_diff_and_patch(a, b); assert p == b and a == {'x': 1, 'y': {'a': 2, 'b': 3}} and 'x' not in diff.get('set', {})",
            "diff, p = deep_diff_and_patch({'a': 1}, {'a': 1}); assert diff == {} and p == {'a': 1}",
            "diff, p = deep_diff_and_patch({'a': {'k': 1}}, {'a': 5}); assert p == {'a': 5}",
            "diff, p = deep_diff_and_patch({'a': 5}, {'a': {'k': 1}}); assert p == {'a': {'k': 1}}",
            "diff, p = deep_diff_and_patch({}, {'a': None}); assert p == {'a': None}",
        ],
        "reasoning": (
            "1. Structural diffing between two dicts partitions keys into three cases:\n"
            "   - Deleted keys (`k in old and k not in new`): record under `del`.\n"
            "   - Added or replaced keys (type mismatch, non-dict changed value, or key absent in `old`): "
            "record deep-copied value under `set`.\n"
            "   - Both `old[k]` and `new[k]` are dicts: recursively compute `sub = deep_diff(old[k], new[k])`, "
            "storing under `nested[k]` only when `sub` is non-empty.\n"
            "2. Patching applies `del`, `set`, and recursive `nested` on a fresh shallow/deep copy so neither "
            "`old` nor values inside `diff` alias mutable containers in the patched output.\n"
            "3. Subtlety: `None` is a valid JSON value, so membership tests (`k in new`) must be used rather "
            "than `new.get(k) is None`! Likewise `bool` vs `int` (`True == 1` in Python!) must check `type(v1) is type(v2)`.\n"
            "4. Edge cases: identical objects yield `{}`; dict-to-scalar and scalar-to-dict replacements; `None` values.\n"
            "5. Complexity: O(N) time and space across total nodes."
        ),
        "code": (
            "import copy\n"
            "from typing import Any, Dict, Tuple\n\n\n"
            "def _same_value(a: Any, b: Any) -> bool:\n"
            "    if type(a) is not type(b):\n"
            "        return False\n"
            "    if isinstance(a, dict):\n"
            "        return a.keys() == b.keys() and all(_same_value(a[k], b[k]) for k in a)\n"
            "    if isinstance(a, list):\n"
            "        return len(a) == len(b) and all(_same_value(x, y) for x, y in zip(a, b))\n"
            "    return a == b\n\n\n"
            "def _diff(old: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:\n"
            "    deleted = [k for k in old if k not in new]\n"
            "    set_map: Dict[str, Any] = {}\n"
            "    nested: Dict[str, Any] = {}\n"
            "    for k, v_new in new.items():\n"
            "        if k not in old:\n"
            "            set_map[k] = copy.deepcopy(v_new)\n"
            "        else:\n"
            "            v_old = old[k]\n"
            "            if isinstance(v_old, dict) and isinstance(v_new, dict):\n"
            "                sub = _diff(v_old, v_new)\n"
            "                if sub:\n"
            "                    nested[k] = sub\n"
            "            elif not _same_value(v_old, v_new):\n"
            "                set_map[k] = copy.deepcopy(v_new)\n"
            "    out: Dict[str, Any] = {}\n"
            "    if set_map:\n"
            "        out['set'] = set_map\n"
            "    if deleted:\n"
            "        out['del'] = deleted\n"
            "    if nested:\n"
            "        out['nested'] = nested\n"
            "    return out\n\n\n"
            "def _apply(old: Dict[str, Any], diff: Dict[str, Any]) -> Dict[str, Any]:\n"
            "    res = copy.deepcopy(old)\n"
            "    for k in diff.get('del', ()):\n"
            "        res.pop(k, None)\n"
            "    for k, v in diff.get('set', {}).items():\n"
            "        res[k] = copy.deepcopy(v)\n"
            "    for k, sub in diff.get('nested', {}).items():\n"
            "        res[k] = _apply(res.get(k, {}), sub)\n"
            "    return res\n\n\n"
            "def deep_diff_and_patch(\n"
            "    old: Dict[str, Any],\n"
            "    new: Dict[str, Any],\n"
            ") -> Tuple[Dict[str, Any], Dict[str, Any]]:\n"
            '    """Compute compact recursive diff and apply it immutably."""\n'
            "    diff = _diff(old, new)\n"
            "    patched = _apply(old, diff)\n"
            "    return (diff, patched)\n"
        ),
    },
    {
        "task_id": "algo_fast_matrix_fib",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Fast Doubling Fibonacci Modulo M",
        "prompt": (
            "Given non-negative integer `n` (possibly very large, e.g., `10**18`) and positive integer `mod`, "
            "return `F(n) % mod` where `F(0) = 0, F(1) = 1, F(n) = F(n-1) + F(n-2)` in O(log n) time."
        ),
        "entrypoint": "fib_mod",
        "reference_complexity": "O(log n) time, O(1) space",
        "tags": ["math", "fast-doubling", "modular-arithmetic"],
        "tests": [
            "assert fib_mod(0, 1000) == 0",
            "assert fib_mod(1, 1000) == 1",
            "assert fib_mod(10, 1000) == 55",
            "assert fib_mod(50, 10**9 + 7) == 586268941",
            "assert fib_mod(10**18, 10**9 + 7) == 209783453",
            "assert fib_mod(100, 1) == 0",
        ],
        "reasoning": (
            "1. Linear iteration O(n) times out for `n = 10**18`. Fast doubling derives directly from "
            "squaring the 2x2 Fibonacci Q-matrix and avoids 2x2 matrix allocations:\n"
            "   - `F(2k)   = F(k) * (2*F(k+1) - F(k))`\n"
            "   - `F(2k+1) = F(k)^2 + F(k+1)^2`\n"
            "2. Processing the binary bits of `n` from most-significant to least-significant iteratively "
            "starts at `(a, b) = (F(0), F(1)) = (0, 1)` and at each bit doubles `(k -> 2k)` and conditionally "
            "advances by 1 `(2k -> 2k+1)` when the bit is 1.\n"
            "3. Taking `% mod` at every multiplication keeps intermediate integers bounded by `O(mod^2)`.\n"
            "4. Edge cases: `mod == 1` always yields `0`; `n == 0` yields `0`; `n = 10**18` takes just 60 steps.\n"
            "5. Complexity: O(log n) arithmetic operations and O(1) space."
        ),
        "code": (
            "def fib_mod(n: int, mod: int) -> int:\n"
            '    """Compute F(n) % mod in O(log n) time using iterative fast doubling."""\n'
            "    if mod <= 0:\n"
            "        raise ValueError('mod must be positive')\n"
            "    if mod == 1 or n == 0:\n"
            "        return 0\n"
            "    a, b = 0, 1  # (F(k), F(k+1))\n"
            "    for bit in bin(n)[2:]:\n"
            "        c = (a * ((2 * b - a) % mod)) % mod\n"
            "        d = (a * a + b * b) % mod\n"
            "        if bit == '0':\n"
            "            a, b = c, d\n"
            "        else:\n"
            "            a, b = d, (c + d) % mod\n"
            "    return a\n"
        ),
    },
    {
        "task_id": "algo_a_star_grid_path",
        "category": "graphs",
        "difficulty": "medium",
        "title": "A* Shortest Path on 4-Connected Obstacle Grid",
        "prompt": (
            "Given a 2D binary grid (`0` = walkable, `1` = obstacle), `start = (sr, sc)`, and `goal = (gr, gc)`, "
            "return the minimum number of 4-directional steps from `start` to `goal`, or `-1` if blocked or unreachable."
        ),
        "entrypoint": "astar_grid_distance",
        "reference_complexity": "O(R * C log(R * C)) worst-case, guided by admissible Manhattan heuristic",
        "tags": ["a-star", "grid", "heuristic-search", "heap"],
        "tests": [
            "assert astar_grid_distance([[0,0,0],[1,1,0],[0,0,0]], (0,0), (2,0)) == 6",
            "assert astar_grid_distance([[0,1],[1,0]], (0,0), (1,1)) == -1",
            "assert astar_grid_distance([[0]], (0,0), (0,0)) == 0",
            "assert astar_grid_distance([[1,0],[0,0]], (0,0), (1,1)) == -1",
            "assert astar_grid_distance([[0,0,0,0],[0,1,1,0],[0,0,0,0]], (0,0), (2,3)) == 5",
        ],
        "reasoning": (
            "1. On a 4-connected unit-cost grid, Manhattan distance `h(r, c) = |r - gr| + |c - gc|` is both "
            "admissible (never overestimates true steps) and consistent (`h(u) <= 1 + h(v)` for adjacent cells).\n"
            "2. Because `h` is consistent, A* expanding nodes by lowest `f = g + h` guarantees optimal shortest "
            "distance the first time `goal` is popped from the priority queue.\n"
            "3. Guard boundary conditions up front: empty grid, out-of-bounds start/goal, or blocked start/goal "
            "all return `-1`; `start == goal` (and walkable) returns `0`.\n"
            "4. Track `best_g[(r, c)]` to skip stale heap entries cleanly without needing decrease-key.\n"
            "5. Complexity: O(R * C log(R * C)) worst-case time, O(R * C) space, with substantially fewer "
            "expansions than BFS/Dijkstra on open grids."
        ),
        "code": (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def astar_grid_distance(\n"
            "    grid: List[List[int]],\n"
            "    start: Tuple[int, int],\n"
            "    goal: Tuple[int, int],\n"
            ") -> int:\n"
            '    """Find shortest 4-way path distance on a binary obstacle grid using A*."""\n'
            "    if not grid or not grid[0]:\n"
            "        return -1\n"
            "    rows, cols = len(grid), len(grid[0])\n"
            "    sr, sc = start\n"
            "    gr, gc = goal\n"
            "    if not (0 <= sr < rows and 0 <= sc < cols and 0 <= gr < rows and 0 <= gc < cols):\n"
            "        return -1\n"
            "    if grid[sr][sc] == 1 or grid[gr][gc] == 1:\n"
            "        return -1\n"
            "    if start == goal:\n"
            "        return 0\n\n"
            "    def h(r: int, c: int) -> int:\n"
            "        return abs(r - gr) + abs(c - gc)\n\n"
            "    best_g: Dict[Tuple[int, int], int] = {start: 0}\n"
            "    heap: List[Tuple[int, int, int, int]] = [(h(sr, sc), 0, sr, sc)]\n"
            "    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))\n\n"
            "    while heap:\n"
            "        _f, g, r, c = heapq.heappop(heap)\n"
            "        if g > best_g.get((r, c), 10**18):\n"
            "            continue\n"
            "        if (r, c) == goal:\n"
            "            return g\n"
            "        ng = g + 1\n"
            "        for dr, dc in dirs:\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:\n"
            "                if ng < best_g.get((nr, nc), 10**18):\n"
            "                    best_g[(nr, nc)] = ng\n"
            "                    heapq.heappush(heap, (ng + h(nr, nc), ng, nr, nc))\n"
            "    return -1\n"
        ),
    },
]
