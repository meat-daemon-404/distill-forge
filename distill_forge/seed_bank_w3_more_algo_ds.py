"""Wave-3 Batch C1: Advanced Algorithms & Data Structures (75 execution-verified tasks)."""

from __future__ import annotations

from typing import Any


def _mk_mad(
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


W3_MORE_ALGO_DS_SEEDS: list[dict[str, Any]] = [
    _mk_mad(
        "w3_mad_lazy_segtree_range_add_max",
        "data_structures",
        "hard",
        "Lazy Segment Tree Supporting Range Add (`[l, r] += v`) and Range Max Query",
        "Implement a bottom/top-down Lazy Segment Tree over `arr: list[int]` handling `('add', l, r, val)` (inclusive 0-indexed) and `('max', l, r)`, returning list of max query answers.",
        "run_lazy_segtree_add_max",
        "O((N + Q) log N) lazy tag push and O(N) space",
        ["segment-tree", "lazy-propagation", "range-query"],
        [
            "assert run_lazy_segtree_add_max([1, 2, 3, 4], [('max', 0, 3), ('add', 1, 2, 5), ('max', 0, 3), ('max', 2, 3)]) == [4, 8, 8]",
            "assert run_lazy_segtree_add_max([], [('max', 0, 0)]) == []",
            "assert run_lazy_segtree_add_max([5], [('add', 0, 0, -2), ('max', 0, 0)]) == [3]",
            "assert run_lazy_segtree_add_max([0, 0, 0], [('add', 0, 1, 4), ('add', 1, 2, 3), ('max', 0, 2)]) == [7]",
            "assert run_lazy_segtree_add_max([10, -5, 2], [('max', 1, 1)]) == [-5]",
        ],
        (
            "1. Build binary tree arrays `mx` and `lazy` of size `4*N` initialized from `arr`.\n"
            "2. Push-before-descend invariant: whenever visiting an internal node whose `lazy[node] != 0`, propagate `lazy` to both children (`mx[ch] += d; lazy[ch] += d`) and clear `lazy[node] = 0` so partial overlaps never read stale aggregates!\n"
            "3. Handle empty arrays gracefully returning `[]`.\n"
            "4. Complexity: O(N + Q log N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_lazy_segtree_add_max(\n"
            "    arr: List[int], ops: List[Tuple[Any, ...]]\n"
            ") -> List[int]:\n"
            '    """Process inclusive range-add and range-max queries using a lazy segment tree."""\n'
            "    n = len(arr)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    mx = [0] * (4 * n)\n"
            "    lz = [0] * (4 * n)\n"
            "    def build(u: int, l: int, r: int) -> None:\n"
            "        if l == r:\n"
            "            mx[u] = arr[l]; return\n"
            "        m = (l + r) // 2\n"
            "        build(2 * u, l, m); build(2 * u + 1, m + 1, r)\n"
            "        mx[u] = max(mx[2 * u], mx[2 * u + 1])\n"
            "    def push(u: int) -> None:\n"
            "        if lz[u]:\n"
            "            d = lz[u]\n"
            "            mx[2 * u] += d; lz[2 * u] += d\n"
            "            mx[2 * u + 1] += d; lz[2 * u + 1] += d\n"
            "            lz[u] = 0\n"
            "    def upd(u: int, l: int, r: int, ql: int, qr: int, d: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            mx[u] += d; lz[u] += d; return\n"
            "        push(u); m = (l + r) // 2\n"
            "        if ql <= m: upd(2 * u, l, m, ql, qr, d)\n"
            "        if qr > m: upd(2 * u + 1, m + 1, r, ql, qr, d)\n"
            "        mx[u] = max(mx[2 * u], mx[2 * u + 1])\n"
            "    def qry(u: int, l: int, r: int, ql: int, qr: int) -> int:\n"
            "        if ql <= l and r <= qr:\n"
            "            return mx[u]\n"
            "        push(u); m = (l + r) // 2; res = -(10 ** 18)\n"
            "        if ql <= m: res = max(res, qry(2 * u, l, m, ql, qr))\n"
            "        if qr > m: res = max(res, qry(2 * u + 1, m + 1, r, ql, qr))\n"
            "        return res\n"
            "    build(1, 0, n - 1)\n"
            "    ans: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'add': upd(1, 0, n - 1, int(op[1]), int(op[2]), int(op[3]))\n"
            "        elif op[0] == 'max': ans.append(qry(1, 0, n - 1, int(op[1]), int(op[2])))\n"
            "    return ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_persistent_segtree_kth",
        "data_structures",
        "hard",
        "Persistent Segment Tree Range `k`-th Smallest Element Query",
        "Coordinate-compress `arr: list[int]` and build prefix versioned persistent segment trees `roots[0..N]` so each 1-based `k`-th smallest query `(l, r, k)` (`0 <= l <= r < N`) runs in `O(log N)` subtracting `roots[l]` from `roots[r+1]`!",
        "persistent_kth_smallest",
        "O((N + Q) log N) persistent path copying",
        ["persistent-ds", "segment-tree", "order-statistics"],
        [
            "assert persistent_kth_smallest([1, 5, 2, 6, 3, 7, 4], [(1, 5, 3), (0, 6, 4), (0, 2, 1)]) == [5, 4, 1]",
            "assert persistent_kth_smallest([10, 10, 5], [(0, 2, 1), (0, 2, 2), (0, 2, 3)]) == [5, 10, 10]",
            "assert persistent_kth_smallest([], []) == []",
            "assert persistent_kth_smallest([42], [(0, 0, 1)]) == [42]",
            "assert persistent_kth_smallest([9, 3, 6, 1], [(1, 3, 2)]) == [3]",
        ],
        (
            "1. Deduplicate and sort `vals = sorted(set(arr))` mapping values to ranks `0..M-1`.\n"
            "2. Prefix difference descent invariant: version `i+1` clones only the `O(log M)` root-to-leaf path adding `+1` at `rank(arr[i])`, allowing `cnt_left = cnt[left[rv]] - cnt[left[lv]]` to binary-search `k`-th smallest inside `[l, r]` directly!\n"
            "3. Handle repeated values cleanly via counts.\n"
            "4. Complexity: O((N + Q) log N) time and space."
        ),
        (
            "from bisect import bisect_left\n"
            "from typing import List, Tuple\n\n\n"
            "def persistent_kth_smallest(\n"
            "    arr: List[int], queries: List[Tuple[int, int, int]]\n"
            ") -> List[int]:\n"
            '    """Answer offline/online range k-th smallest queries via Persistent Segment Tree."""\n'
            "    if not arr or not queries:\n"
            "        return []\n"
            "    vals = sorted(set(arr))\n"
            "    m = len(vals)\n"
            "    left = [0]; right = [0]; cnt = [0]\n"
            "    def insert(prev: int, l: int, r: int, pos: int) -> int:\n"
            "        cur = len(cnt)\n"
            "        left.append(left[prev]); right.append(right[prev]); cnt.append(cnt[prev] + 1)\n"
            "        if l < r:\n"
            "            mid = (l + r) // 2\n"
            "            if pos <= mid: left[cur] = insert(left[prev], l, mid, pos)\n"
            "            else: right[cur] = insert(right[prev], mid + 1, r, pos)\n"
            "        return cur\n"
            "    def query(lu: int, ru: int, l: int, r: int, k: int) -> int:\n"
            "        while l < r:\n"
            "            mid = (l + r) // 2\n"
            "            lc = cnt[left[ru]] - cnt[left[lu]]\n"
            "            if k <= lc:\n"
            "                lu, ru, r = left[lu], left[ru], mid\n"
            "            else:\n"
            "                lu, ru, l, k = right[lu], right[ru], mid + 1, k - lc\n"
            "        return vals[l]\n"
            "    roots = [0]\n"
            "    for x in arr:\n"
            "        roots.append(insert(roots[-1], 0, m - 1, bisect_left(vals, x)))\n"
            "    return [query(roots[l], roots[r + 1], 0, m - 1, k) for l, r, k in queries]\n"
        ),
    ),
    _mk_mad(
        "w3_mad_treap_implicit_rope",
        "data_structures",
        "hard",
        "Implicit Treap Sequence Supporting Reverse Subrange and Range Sum",
        "Implement a randomized Implicit Treap (split/merge by subtree `sz`) supporting `('insert', idx, val)`, `('rev', l, r)` (lazy flip tag!), and `('sum', l, r)` over inclusive indices, returning list of sum query results.",
        "run_implicit_treap_ops",
        "O(Q log N) expected split/merge and O(N) space",
        ["treap", "implicit-treap", "rope", "balanced-bst"],
        [
            "assert run_implicit_treap_ops([('insert', 0, 1), ('insert', 1, 2), ('insert', 2, 3), ('insert', 3, 4), ('rev', 1, 3), ('sum', 0, 1), ('sum', 1, 2)]) == [5, 7]",
            "assert run_implicit_treap_ops([('sum', 0, 0)]) == [0]",
            "assert run_implicit_treap_ops([('insert', 0, 10), ('rev', 0, 0), ('sum', 0, 0)]) == [10]",
            "assert run_implicit_treap_ops([('insert', 0, 5), ('insert', 0, 2), ('sum', 0, 1)]) == [7]",
            "assert run_implicit_treap_ops([]) == []",
        ],
        (
            "1. Store `(val, prio, sz, sum_v, rev, left, right)` per Treap node (deterministic LCG priorities).\n"
            "2. Lazy flip-and-split invariant: `push(node)` swaps children and flips their `rev` flags BEFORE reading `sz(left)` or descending in `split`/`merge`, so subrange reversal takes `O(log N)` split-3-ways + toggle + merge-3-ways!\n"
            "3. Guard out-of-range queries safely.\n"
            "4. Complexity: O(Q log N) expected time and O(N) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def run_implicit_treap_ops(ops: List[Tuple[Any, ...]]) -> List[int]:\n"
            '    """Execute insert, subrange reverse, and range sum using an Implicit Treap."""\n'
            "    class Node:\n"
            "        def __init__(self, v: int, pr: int) -> None:\n"
            "            self.v = v; self.pr = pr; self.sz = 1; self.sm = v; self.rev = False\n"
            "            self.l: Optional['Node'] = None; self.r: Optional['Node'] = None\n"
            "    def getsz(u: Optional[Node]) -> int: return u.sz if u else 0\n"
            "    def getsm(u: Optional[Node]) -> int: return u.sm if u else 0\n"
            "    def pull(u: Optional[Node]) -> None:\n"
            "        if u:\n"
            "            u.sz = 1 + getsz(u.l) + getsz(u.r)\n"
            "            u.sm = u.v + getsm(u.l) + getsm(u.r)\n"
            "    def push(u: Optional[Node]) -> None:\n"
            "        if u and u.rev:\n"
            "            u.l, u.r = u.r, u.l\n"
            "            if u.l: u.l.rev = not u.l.rev\n"
            "            if u.r: u.r.rev = not u.r.rev\n"
            "            u.rev = False\n"
            "    def split(u: Optional[Node], k: int) -> Tuple[Optional[Node], Optional[Node]]:\n"
            "        if not u: return None, None\n"
            "        push(u)\n"
            "        ls = getsz(u.l)\n"
            "        if k <= ls:\n"
            "            a, u.l = split(u.l, k); pull(u); return a, u\n"
            "        a, b = split(u.r, k - ls - 1); u.r = a; pull(u); return u, b\n"
            "    def merge(a: Optional[Node], b: Optional[Node]) -> Optional[Node]:\n"
            "        if not a or not b: return a or b\n"
            "        push(a); push(b)\n"
            "        if a.pr > b.pr:\n"
            "            a.r = merge(a.r, b); pull(a); return a\n"
            "        b.l = merge(a, b.l); pull(b); return b\n"
            "    root: Optional[Node] = None; seed = 1337; out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'insert':\n"
            "            idx, val = int(op[1]), int(op[2])\n"
            "            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF\n"
            "            a, b = split(root, idx)\n"
            "            root = merge(merge(a, Node(val, seed)), b)\n"
            "        elif op[0] == 'rev':\n"
            "            l, r = int(op[1]), int(op[2])\n"
            "            a, bc = split(root, l); b, c = split(bc, r - l + 1)\n"
            "            if b: b.rev = not b.rev\n"
            "            root = merge(merge(a, b), c)\n"
            "        elif op[0] == 'sum':\n"
            "            l, r = int(op[1]), int(op[2])\n"
            "            if not root or l > r or r >= getsz(root):\n"
            "                out.append(0); continue\n"
            "            a, bc = split(root, l); b, c = split(bc, r - l + 1)\n"
            "            out.append(getsm(b))\n"
            "            root = merge(merge(a, b), c)\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_fenwick_2d_sum",
        "data_structures",
        "medium",
        "2D Fenwick Tree (`BIT`) Matrix Point Update & Submatrix Sum Query",
        "Process `('add', r, c, delta)` and `('sum', r1, c1, r2, c2)` queries on an `R x C` zero-initialized integer grid using a 2D Binary Indexed Tree with 2D inclusion-exclusion, returning list of rectangle sums.",
        "run_fenwick_2d",
        "O(Q log R log C) BIT updates/queries",
        ["fenwick-tree", "2d-bit", "prefix-sum", "matrix"],
        [
            "assert run_fenwick_2d(3, 4, [('add', 0, 1, 5), ('add', 2, 3, 7), ('sum', 0, 0, 2, 3), ('sum', 0, 1, 1, 2)]) == [12, 5]",
            "assert run_fenwick_2d(2, 2, [('sum', 0, 0, 1, 1)]) == [0]",
            "assert run_fenwick_2d(1, 1, [('add', 0, 0, -3), ('sum', 0, 0, 0, 0)]) == [-3]",
            "assert run_fenwick_2d(0, 0, []) == []",
            "assert run_fenwick_2d(3, 3, [('add', 1, 1, 4), ('add', 1, 1, 6), ('sum', 1, 1, 1, 1)]) == [10]",
        ],
        (
            "1. Maintain 1-indexed `(R+1) x (C+1)` BIT matrix incrementing `i += i & -i` and `j += j & -j`.\n"
            "2. 2D Inclusion-Exclusion invariant: `rect(r1..r2, c1..c2) = P(r2,c2) - P(r1-1,c2) - P(r2,c1-1) + P(r1-1,c1-1)` where `P(x, y)` sums `[0..x, 0..y]`!\n"
            "3. Handle repeated updates at the same coordinates.\n"
            "4. Complexity: O(Q log R log C) time and O(R * C) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_fenwick_2d(\n"
            "    rows: int, cols: int, ops: List[Tuple[Any, ...]]\n"
            ") -> List[int]:\n"
            '    """Answer 2D point-add and subrectangle-sum queries with a 2D Fenwick tree."""\n'
            "    if rows <= 0 or cols <= 0:\n"
            "        return []\n"
            "    bit = [[0] * (cols + 1) for _ in range(rows + 1)]\n"
            "    def add(r: int, c: int, d: int) -> None:\n"
            "        i = r + 1\n"
            "        while i <= rows:\n"
            "            j = c + 1\n"
            "            while j <= cols:\n"
            "                bit[i][j] += d; j += j & -j\n"
            "            i += i & -i\n"
            "    def pref(r: int, c: int) -> int:\n"
            "        if r < 0 or c < 0: return 0\n"
            "        s = 0; i = r + 1\n"
            "        while i > 0:\n"
            "            j = c + 1\n"
            "            while j > 0:\n"
            "                s += bit[i][j]; j -= j & -j\n"
            "            i -= i & -i\n"
            "        return s\n"
            "    ans: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'add':\n"
            "            add(int(op[1]), int(op[2]), int(op[3]))\n"
            "        elif op[0] == 'sum':\n"
            "            _, r1, c1, r2, c2 = op\n"
            "            ans.append(pref(r2, c2) - pref(r1 - 1, c2) - pref(r2, c1 - 1) + pref(r1 - 1, c1 - 1))\n"
            "    return ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_sparse_table_rmq",
        "data_structures",
        "easy",
        "Static `O(1)` Sparse Table for Idempotent Range Min & Range GCD Queries",
        "Preprocess `arr: list[int]` in `O(N log N)` into a Sparse Table supporting `O(1)` overlapping range queries for BOTH `(min, gcd)` on `[l, r]` inclusive.",
        "sparse_table_min_gcd_queries",
        "O(N log N) build + O(1) per query",
        ["sparse-table", "rmq", "gcd", "idempotent"],
        [
            "assert sparse_table_min_gcd_queries([12, 18, 24, 9, 15], [(0, 2), (1, 3), (0, 4)]) == [(12, 6), (9, 3), (9, 3)]",
            "assert sparse_table_min_gcd_queries([], []) == []",
            "assert sparse_table_min_gcd_queries([7], [(0, 0)]) == [(7, 7)]",
            "assert sparse_table_min_gcd_queries([4, 8, 16], [(0, 2), (1, 2)]) == [(4, 4), (8, 8)]",
            "assert sparse_table_min_gcd_queries([10, 5, 10], [(0, 1), (1, 2)]) == [(5, 5), (5, 5)]",
        ],
        (
            "1. Precompute `st[k][i]` covering `[i, i + 2^k - 1]` for `k = 0..floor(log2 N)`.\n"
            "2. Idempotence overlap invariant: because `min(a, min(b, c)) == min(min(a, b), min(b, c))` and `gcd` shares exact idempotence, combining TWO power-of-two blocks `[l, l+2^k-1]` and `[r-2^k+1, r]` answers any `[l, r]` in strict `O(1)` without disjoint splitting!\n"
            "3. Precompute `lg[1..N]` table avoiding `math.log2` floating rounding.\n"
            "4. Complexity: O(N log N + Q) time and O(N log N) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def sparse_table_min_gcd_queries(\n"
            "    arr: List[int], queries: List[Tuple[int, int]]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Build Sparse Table answering O(1) inclusive (range_min, range_gcd) queries."""\n'
            "    n = len(arr)\n"
            "    if n == 0 or not queries:\n"
            "        return []\n"
            "    lg = [0] * (n + 1)\n"
            "    for i in range(2, n + 1):\n"
            "        lg[i] = lg[i // 2] + 1\n"
            "    K = lg[n] + 1\n"
            "    smin = [list(arr)]\n"
            "    sgcd = [[abs(x) for x in arr]]\n"
            "    for k in range(1, K):\n"
            "        step = 1 << (k - 1)\n"
            "        lim = n - (1 << k) + 1\n"
            "        smin.append([min(smin[k - 1][i], smin[k - 1][i + step]) for i in range(lim)])\n"
            "        sgcd.append([math.gcd(sgcd[k - 1][i], sgcd[k - 1][i + step]) for i in range(lim)])\n"
            "    out: List[Tuple[int, int]] = []\n"
            "    for l, r in queries:\n"
            "        k = lg[r - l + 1]; span = 1 << k\n"
            "        mn = min(smin[k][l], smin[k][r - span + 1])\n"
            "        gd = math.gcd(sgcd[k][l], sgcd[k][r - span + 1])\n"
            "        out.append((mn, gd))\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_disjoint_set_rollback",
        "data_structures",
        "medium",
        "Union-Find (`DSU`) with Explicit Undo / Rollback Stack for Dynamic Connectivity",
        "Implement a Disjoint Set Union (`0..n-1`) without path compression (using union-by-size) supporting `('union', u, v)`, `('save',)`, `('rollback',)`, and `('comps',)` returning connected component count at every `'comps'` query!",
        "run_rollback_dsu",
        "O(log N) per union/rollback and O(N + U) space",
        ["dsu", "rollback", "persistent-ds", "connectivity"],
        [
            "assert run_rollback_dsu(4, [('union', 0, 1), ('save',), ('union', 2, 3), ('union', 0, 2), ('comps',), ('rollback',), ('comps',)]) == [1, 3]",
            "assert run_rollback_dsu(3, [('comps',), ('union', 0, 1), ('comps',)]) == [3, 2]",
            "assert run_rollback_dsu(2, [('save',), ('union', 0, 0), ('rollback',), ('comps',)]) == [2]",
            "assert run_rollback_dsu(3, [('rollback',), ('comps',)]) == [3]",
            "assert run_rollback_dsu(0, []) == []",
        ],
        (
            "1. Store `parent`, `size`, and an undo history stack of `(child, prev_parent, root, prev_size)` entries.\n"
            "2. No-path-compression invariant: omitting path compression preserves `O(log N)` worst-case tree height under union-by-size while making every union modify ONLY two array slots that reverse cleanly in `O(1)` when popping back to a saved checkpoint!\n"
            "3. Track live `components` counter monotonically during merges and restores.\n"
            "4. Complexity: O(log N) find, O(1) rollback step, O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_rollback_dsu(n: int, ops: List[Tuple[Any, ...]]) -> List[int]:\n"
            '    """Execute DSU union, snapshot save, rollback, and component count queries."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    p = list(range(n)); sz = [1] * n; comps = n\n"
            "    hist: List[Tuple[int, int, int, int]] = []\n"
            "    marks: List[int] = []\n"
            "    def find(x: int) -> int:\n"
            "        while p[x] != x: x = p[x]\n"
            "        return x\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        k = op[0]\n"
            "        if k == 'union':\n"
            "            ra, rb = find(int(op[1])), find(int(op[2]))\n"
            "            if ra != rb:\n"
            "                if sz[ra] < sz[rb]: ra, rb = rb, ra\n"
            "                hist.append((rb, p[rb], ra, sz[ra]))\n"
            "                p[rb] = ra; sz[ra] += sz[rb]; comps -= 1\n"
            "        elif k == 'save':\n"
            "            marks.append(len(hist))\n"
            "        elif k == 'rollback':\n"
            "            tgt = marks.pop() if marks else 0\n"
            "            while len(hist) > tgt:\n"
            "                rb, op_rb, ra, osz = hist.pop()\n"
            "                p[rb] = op_rb; sz[ra] = osz; comps += 1\n"
            "        elif k == 'comps':\n"
            "            out.append(comps)\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_dsu_potential_weighted",
        "data_structures",
        "medium",
        "Weighted Potential Union-Find (`x_v - x_u = w` Constraint Consistency Checker)",
        "Process difference constraints `(u, v, diff)` asserting `val[v] - val[u] == diff` across `0..n-1` using Weighted Path-Compressed DSU, returning `(consistent_bool, query_diffs)` or `[None]` on contradiction.",
        "check_weighted_dsu_constraints",
        "O(M alpha(N)) path-compressed potential DSU",
        ["dsu", "weighted-union-find", "difference-constraints", "graphs"],
        [
            "assert check_weighted_dsu_constraints(3, [(0, 1, 5), (1, 2, -2)], [(0, 2)]) == (True, [3])",
            "assert check_weighted_dsu_constraints(3, [(0, 1, 2), (1, 2, 3), (0, 2, 6)], []) == (False, [])",
            "assert check_weighted_dsu_constraints(2, [(0, 1, 4)], [(0, 1), (1, 0), (0, 0)]) == (True, [4, -4, 0])",
            "assert check_weighted_dsu_constraints(3, [(0, 1, 1)], [(0, 2)]) == (True, [None])",
            "assert check_weighted_dsu_constraints(0, [], []) == (True, [])",
        ],
        (
            "1. Track `pot[x]` storing `val[x] - val[parent[x]]` relative to parent.\n"
            "2. Path-compression potential update invariant: recursing `r = find(p[x])` updates `pot[x] += pot[old_p]`, so linking `ru -> rv` satisfies `val[v] - val[u] = diff` via `pot[ru] = -pot[u] - diff + pot[v]` (when `ru != rv`) or verifies `pot[v] - pot[u] == diff` (when `ru == rv`)!\n"
            "3. Return `None` for disconnected query pairs.\n"
            "4. Complexity: O((M + Q) alpha(N)) time and O(N) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def check_weighted_dsu_constraints(\n"
            "    n: int,\n"
            "    constraints: List[Tuple[int, int, int]],\n"
            "    queries: List[Tuple[int, int]],\n"
            ") -> Tuple[bool, List[Optional[int]]]:\n"
            '    """Verify difference constraints val[v]-val[u]=w via Potential DSU."""\n'
            "    if n <= 0:\n"
            "        return True, []\n"
            "    p = list(range(n)); pot = [0] * n\n"
            "    def find(x: int) -> int:\n"
            "        if p[x] != x:\n"
            "            op = p[x]; r = find(op); pot[x] += pot[op]; p[x] = r\n"
            "        return p[x]\n"
            "    for u, v, w in constraints:\n"
            "        ru, rv = find(u), find(v)\n"
            "        if ru == rv:\n"
            "            if pot[v] - pot[u] != w:\n"
            "                return False, []\n"
            "        else:\n"
            "            p[rv] = ru; pot[rv] = pot[u] + w - pot[v]\n"
            "    ans: List[Optional[int]] = []\n"
            "    for u, v in queries:\n"
            "        ru, rv = find(u), find(v)\n"
            "        ans.append((pot[v] - pot[u]) if ru == rv else None)\n"
            "    return True, ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_hld_path_max",
        "trees",
        "hard",
        "Heavy-Light Decomposition (`HLD`) Tree Path Maximum Query & Vertex Update",
        "Given weighted tree `node_vals: list[int]`, `edges: list[tuple[u, v]]` rooted at `0`, and ops `('set', u, new_val)` or `('max_path', u, v)`, answer path-max queries in `O(log^2 N)` via Heavy-Light Decomposition + Segment Tree!",
        "run_hld_path_max",
        "O(N + Q log^2 N) HLD chain decomposition",
        ["trees", "hld", "heavy-light-decomposition", "segment-tree"],
        [
            "assert run_hld_path_max([1, 5, 3, 2, 7], [(0,1),(0,2),(1,3),(1,4)], [('max_path', 3, 4), ('set', 1, 10), ('max_path', 2, 4)]) == [7, 10]",
            "assert run_hld_path_max([42], [], [('max_path', 0, 0), ('set', 0, 9), ('max_path', 0, 0)]) == [42, 9]",
            "assert run_hld_path_max([], [], []) == []",
            "assert run_hld_path_max([3, 8, 1], [(0,1),(1,2)], [('max_path', 0, 2)]) == [8]",
            "assert run_hld_path_max([1, 2, 3], [(0,1),(0,2)], [('set', 0, 99), ('max_path', 1, 2)]) == [99]",
        ],
        (
            "1. Iterative/BFS+reverse pass computes `parent`, `depth`, `subtree_sz`, and `heavy_child`.\n"
            "2. Heavy-chain contiguous Euler numbering invariant: visiting `heavy_child` first packs each heavy path into contiguous base-array indices `[pos[head[u]], pos[u]]`, so jumping the deeper chain head upward to LCA decomposes ANY tree path into `O(log N)` segment-tree RMQs!\n"
            "3. Handle single-node tree and node updates cleanly.\n"
            "4. Complexity: O(N + Q log^2 N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_hld_path_max(\n"
            "    node_vals: List[int], edges: List[Tuple[int, int]], ops: List[Tuple[Any, ...]]\n"
            ") -> List[int]:\n"
            '    """Answer tree vertex-update and path-max queries via Heavy-Light Decomposition."""\n'
            "    n = len(node_vals)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v); adj[v].append(u)\n"
            "    par = [-1] * n; dep = [0] * n; sz = [1] * n; heavy = [-1] * n\n"
            "    order: List[int] = []; stk = [0]\n"
            "    while stk:\n"
            "        u = stk.pop(); order.append(u)\n"
            "        for v in adj[u]:\n"
            "            if v != par[u]:\n"
            "                par[v] = u; dep[v] = dep[u] + 1; stk.append(v)\n"
            "    for u in reversed(order):\n"
            "        best = 0\n"
            "        for v in adj[u]:\n"
            "            if v != par[u]:\n"
            "                sz[u] += sz[v]\n"
            "                if sz[v] > best: best = sz[v]; heavy[u] = v\n"
            "    head = [0] * n; pos = [0] * n; cur_pos = 0\n"
            "    dstk: List[Tuple[int, int]] = [(0, 0)]\n"
            "    while dstk:\n"
            "        u, h = dstk.pop()\n"
            "        head[u] = h; pos[u] = cur_pos; cur_pos += 1\n"
            "        for v in adj[u]:\n"
            "            if v != par[u] and v != heavy[u]: dstk.append((v, v))\n"
            "        if heavy[u] != -1: dstk.append((heavy[u], h))\n"
            "    size = 1\n"
            "    while size < n: size <<= 1\n"
            "    seg = [-(10 ** 18)] * (2 * size)\n"
            "    for u in range(n): seg[size + pos[u]] = node_vals[u]\n"
            "    for i in range(size - 1, 0, -1): seg[i] = max(seg[2 * i], seg[2 * i + 1])\n"
            "    def seg_set(i: int, v: int) -> None:\n"
            "        i += size; seg[i] = v; i >>= 1\n"
            "        while i: seg[i] = max(seg[2 * i], seg[2 * i + 1]); i >>= 1\n"
            "    def seg_max(l: int, r: int) -> int:\n"
            "        l += size; r += size; res = -(10 ** 18)\n"
            "        while l <= r:\n"
            "            if l & 1: res = max(res, seg[l]); l += 1\n"
            "            if not (r & 1): res = max(res, seg[r]); r -= 1\n"
            "            l >>= 1; r >>= 1\n"
            "        return res\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'set':\n"
            "            seg_set(pos[int(op[1])], int(op[2]))\n"
            "        elif op[0] == 'max_path':\n"
            "            u, v = int(op[1]), int(op[2]); ans = -(10 ** 18)\n"
            "            while head[u] != head[v]:\n"
            "                if dep[head[u]] < dep[head[v]]: u, v = v, u\n"
            "                ans = max(ans, seg_max(pos[head[u]], pos[u])); u = par[head[u]]\n"
            "            if dep[u] > dep[v]: u, v = v, u\n"
            "            out.append(max(ans, seg_max(pos[u], pos[v])))\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_centroid_decomp_tree",
        "trees",
        "hard",
        "Tree Centroid Decomposition Counting Pairs Within Distance `<= K`",
        "Given an unweighted tree on `0..n-1` (`edges: list[tuple[u, v]]`) and integer `k`, count unordered node pairs `(u < v)` with path length `<= k` using recursive Centroid Decomposition!",
        "count_tree_pairs_within_k",
        "O(N log^2 N) centroid divide-and-conquer",
        ["trees", "centroid-decomposition", "divide-and-conquer"],
        [
            "assert count_tree_pairs_within_k(5, [(0,1),(1,2),(2,3),(3,4)], 2) == 7",
            "assert count_tree_pairs_within_k(4, [(0,1),(0,2),(0,3)], 1) == 3",
            "assert count_tree_pairs_within_k(4, [(0,1),(0,2),(0,3)], 2) == 6",
            "assert count_tree_pairs_within_k(1, [], 5) == 0",
            "assert count_tree_pairs_within_k(3, [(0,1),(1,2)], 0) == 0",
        ],
        (
            "1. Iteratively locate centroid `c` of the current active component (all child subtrees `<= tot // 2`).\n"
            "2. Cross-branch inclusion-exclusion invariant: count pairs with `d(u) + d(v) <= k` across all paths from `c`, subtracting intra-branch pairs within each direct child subtree of `c`, then mark `removed[c] = True` and recurse at depth `O(log N)`!\n"
            "3. Use `bisect_right` over sorted distances per subtree.\n"
            "4. Complexity: O(N log^2 N) time and O(N) space."
        ),
        (
            "from bisect import bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def count_tree_pairs_within_k(\n"
            "    n: int, edges: List[Tuple[int, int]], k: int\n"
            ") -> int:\n"
            '    """Count unordered pairs at tree distance <= k via Centroid Decomposition."""\n'
            "    if n <= 1 or k <= 0:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v); adj[v].append(u)\n"
            "    dead = [False] * n\n"
            "    sz = [0] * n; par = [-1] * n\n"
            "    def get_comp(root: int) -> List[int]:\n"
            "        comp = []; stk = [(root, -1)]; par[root] = -1\n"
            "        while stk:\n"
            "            u, p = stk.pop(); comp.append(u); par[u] = p\n"
            "            for v in adj[u]:\n"
            "                if v != p and not dead[v]: stk.append((v, u))\n"
            "        for u in reversed(comp):\n"
            "            s = 1\n"
            "            for v in adj[u]:\n"
            "                if v != par[u] and not dead[v]: s += sz[v]\n"
            "            sz[u] = s\n"
            "        return comp\n"
            "    def count_pairs(dists: List[int]) -> int:\n"
            "        dists.sort(); tot = 0; j = len(dists) - 1\n"
            "        for i in range(len(dists)):\n"
            "            while j > i and dists[i] + dists[j] > k: j -= 1\n"
            "            if j > i: tot += j - i\n"
            "        return tot\n"
            "    def collect(start: int, p0: int, d0: int) -> List[int]:\n"
            "        res = []; stk = [(start, p0, d0)]\n"
            "        while stk:\n"
            "            u, p, d = stk.pop()\n"
            "            if d <= k: res.append(d)\n"
            "            for v in adj[u]:\n"
            "                if v != p and not dead[v]: stk.append((v, u, d + 1))\n"
            "        return res\n"
            "    ans = 0; roots = [0]\n"
            "    while roots:\n"
            "        r = roots.pop()\n"
            "        comp = get_comp(r); tot = sz[r]\n"
            "        c = r\n"
            "        while True:\n"
            "            nxt = next((v for v in adj[c] if v != par[c] and not dead[v] and sz[v] * 2 > tot), -1)\n"
            "            if nxt == -1: break\n"
            "            c = nxt\n"
            "        all_d = [0]\n"
            "        for v in adj[c]:\n"
            "            if not dead[v]:\n"
            "                sub_d = collect(v, c, 1)\n"
            "                ans -= count_pairs(sub_d)\n"
            "                all_d.extend(sub_d)\n"
            "        ans += count_pairs(all_d)\n"
            "        dead[c] = True\n"
            "        for v in adj[c]:\n"
            "            if not dead[v]: roots.append(v)\n"
            "    return ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_mo_distinct_offline",
        "algorithms",
        "medium",
        "Mo's Square-Root Decomposition Offline Distinct-Count Query Engine",
        "Answer offline inclusive subarray distinct-value queries `(l, r)` on `arr: list[int]` using Mo's algorithm (`block = max(1, int(N ** 0.5))` with zigzag Hilbert/odd-even right-endpoint sorting), returning answers in original query order.",
        "mo_offline_distinct",
        "O((N + Q) sqrt(N)) Mo's pointer sweep",
        ["mos-algorithm", "sqrt-decomposition", "offline-queries"],
        [
            "assert mo_offline_distinct([1, 1, 2, 1, 3, 2], [(0, 2), (1, 4), (3, 5), (0, 5)]) == [2, 3, 3, 3]",
            "assert mo_offline_distinct([], []) == []",
            "assert mo_offline_distinct([5, 5, 5], [(0, 2), (1, 1)]) == [1, 1]",
            "assert mo_offline_distinct([9, 8, 7, 6], [(0, 3), (1, 2)]) == [4, 2]",
            "assert mo_offline_distinct([1, 2, 1, 2], [(0, 3), (0, 1), (1, 2)]) == [2, 2, 2]",
        ],
        (
            "1. Order queries by `(l // B, r if (l // B) % 2 == 0 else -r)` to minimize pointer oscillations across block boundaries.\n"
            "2. Incremental window invariant: expand `l/r` BEFORE shrinking, updating frequency map `cnt[v]` and incrementing/decrementing `distinct` strictly on `0 <-> 1` transitions!\n"
            "3. Scatter computed counts back to `orig_idx`.\n"
            "4. Complexity: O((N + Q) sqrt(N)) time and O(N + Q) space."
        ),
        (
            "import math\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def mo_offline_distinct(\n"
            "    arr: List[int], queries: List[Tuple[int, int]]\n"
            ") -> List[int]:\n"
            '    """Answer subarray distinct-count queries via Mos sqrt-decomposition algorithm."""\n'
            "    if not arr or not queries:\n"
            "        return []\n"
            "    b = max(1, int(math.isqrt(len(arr))))\n"
            "    indexed = sorted(\n"
            "        [(l, r, i) for i, (l, r) in enumerate(queries)],\n"
            "        key=lambda q: (q[0] // b, q[1] if (q[0] // b) % 2 == 0 else -q[1]),\n"
            "    )\n"
            "    cnt: Dict[int, int] = defaultdict(int)\n"
            "    distinct = 0; cur_l = 0; cur_r = -1\n"
            "    def add(x: int) -> None:\n"
            "        nonlocal distinct\n"
            "        if cnt[x] == 0: distinct += 1\n"
            "        cnt[x] += 1\n"
            "    def rem(x: int) -> None:\n"
            "        nonlocal distinct\n"
            "        cnt[x] -= 1\n"
            "        if cnt[x] == 0: distinct -= 1\n"
            "    ans = [0] * len(queries)\n"
            "    for l, r, idx in indexed:\n"
            "        while cur_l > l: cur_l -= 1; add(arr[cur_l])\n"
            "        while cur_r < r: cur_r += 1; add(arr[cur_r])\n"
            "        while cur_l < l: rem(arr[cur_l]); cur_l += 1\n"
            "        while cur_r > r: rem(arr[cur_r]); cur_r -= 1\n"
            "        ans[idx] = distinct\n"
            "    return ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_li_chao_segment_tree",
        "data_structures",
        "hard",
        "Li Chao Segment Tree for Arbitrary-Slope Online `min(m*x + b)` Line Envelope",
        "Implement a Li Chao Segment Tree over integer coordinate bounds `[lo, hi]` handling arbitrary (non-sorted!) line insertions `('line', m, b)` and minimum `y` evaluation `('min', x)`, returning list of query minimums.",
        "run_li_chao_tree",
        "O(Q log(hi - lo)) line insert & eval",
        ["li-chao-tree", "convex-hull-trick", "segment-tree", "dp-opt"],
        [
            "assert run_li_chao_tree(-10, 10, [('line', 2, 5), ('line', -1, 8), ('min', 0), ('min', 5), ('line', 0, 1), ('min', 0)]) == [5, 3, 1]",
            "assert run_li_chao_tree(0, 10, [('min', 3)]) == [None]",
            "assert run_li_chao_tree(0, 5, [('line', -2, 10), ('line', 1, 1), ('min', 2), ('min', 4)]) == [3, 2]",
            "assert run_li_chao_tree(-5, 5, [('line', 0, -7), ('min', -5), ('min', 5)]) == [-7, -7]",
            "assert run_li_chao_tree(0, 4, []) == []",
        ],
        (
            "1. Store at most ONE dominant line `(m, b)` per implicit/dynamic node spanning `[l, r]`.\n"
            "2. Midpoint dominance invariant: compare incoming `nw` against existing `cur` at midpoint `mid`: keep the winner at `mid` in the node, and push ONLY the loser into whichever half (`left` if `nw(l) < cur(l)` or `right` otherwise) where the two lines can still intersect!\n"
            "3. Query `x` takes `min` over all nodes on the single root-to-leaf path.\n"
            "4. Complexity: O(log X) per insert and query, O(N) nodes."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def run_li_chao_tree(\n"
            "    lo: int, hi: int, ops: List[Tuple[Any, ...]]\n"
            ") -> List[Optional[int]]:\n"
            '    """Maintain dynamic lower envelope of lines y=mx+b via Li Chao Segment Tree."""\n'
            "    class Node:\n"
            "        def __init__(self, line: Optional[Tuple[int, int]] = None) -> None:\n"
            "            self.line = line; self.l: Optional['Node'] = None; self.r: Optional['Node'] = None\n"
            "    def ev(ln: Tuple[int, int], x: int) -> int: return ln[0] * x + ln[1]\n"
            "    root = Node()\n"
            "    def add_line(u: Node, l: int, r: int, nw: Tuple[int, int]) -> None:\n"
            "        if u.line is None:\n"
            "            u.line = nw; return\n"
            "        mid = (l + r) // 2; cur = u.line\n"
            "        if ev(nw, mid) < ev(cur, mid):\n"
            "            u.line, nw = nw, cur\n"
            "            cur = u.line\n"
            "        if l == r: return\n"
            "        if ev(nw, l) < ev(cur, l):\n"
            "            if u.l is None: u.l = Node()\n"
            "            add_line(u.l, l, mid, nw)\n"
            "        elif ev(nw, r) < ev(cur, r):\n"
            "            if u.r is None: u.r = Node()\n"
            "            add_line(u.r, mid + 1, r, nw)\n"
            "    def qry(u: Optional[Node], l: int, r: int, x: int) -> Optional[int]:\n"
            "        if u is None or u.line is None: return None\n"
            "        res = ev(u.line, x)\n"
            "        if l == r: return res\n"
            "        mid = (l + r) // 2\n"
            "        sub = qry(u.l, l, mid, x) if x <= mid else qry(u.r, mid + 1, r, x)\n"
            "        return min(res, sub) if sub is not None else res\n"
            "    out: List[Optional[int]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'line': add_line(root, lo, hi, (int(op[1]), int(op[2])))\n"
            "        elif op[0] == 'min': out.append(qry(root, lo, hi, int(op[1])))\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_convex_hull_trick_dp",
        "dynamic_programming",
        "medium",
        "Monotonic Deque Convex Hull Trick (`CHT`) DP Envelope Optimizer",
        "Given monotonic strictly decreasing slopes `lines: list[tuple[m, b]]` and sorted ascending queries `xs: list[int]`, maintain the lower hull via a monotonic deque checking exact cross-product intersection without division overflow, returning `[min_{m,b}(m*x + b) for x in xs]`!",
        "monotonic_cht_min_queries",
        "O(L + Q) amortized deque CHT",
        ["convex-hull-trick", "dp-optimization", "monotonic-deque"],
        [
            "assert monotonic_cht_min_queries([(3, 2), (2, 4), (0, 12), (-1, 20)], [0, 3, 6, 10]) == [2, 10, 12, 10]",
            "assert monotonic_cht_min_queries([], [1, 2]) == []",
            "assert monotonic_cht_min_queries([(5, 1)], [-2, 0, 2]) == [-9, 1, 11]",
            "assert monotonic_cht_min_queries([(4, 0), (2, 2), (1, 10)], [1, 2, 9]) == [4, 6, 19]",
            "assert monotonic_cht_min_queries([(2, 5), (2, 3), (1, 6)], [0, 5]) == [3, 11]",
        ],
        (
            "1. Pre-normalize lines keeping lowest intercept `b` per duplicate slope `m`.\n"
            "2. Cross-product obsoletion invariant: line `l2` between `l1` and `l3` (`m1 > m2 > m3`) is completely dominated iff intersection `x(l1, l3) <= x(l1, l2)`, verified identically in integer arithmetic `(b3 - b1)*(m1 - m2) <= (b2 - b1)*(m1 - m3)`!\n"
            "3. Advance left pointer monotonically as sorted query `x` increases.\n"
            "4. Complexity: O(L + Q) amortized time and O(L) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def monotonic_cht_min_queries(\n"
            "    lines: List[Tuple[int, int]], xs: List[int]\n"
            ") -> List[int]:\n"
            '    """Evaluate minimum over decreasing-slope lines at sorted xs in O(L + Q)."""\n'
            "    if not lines or not xs:\n"
            "        return []\n"
            "    hull: Deque[Tuple[int, int]] = deque()\n"
            "    def bad(l1: Tuple[int, int], l2: Tuple[int, int], l3: Tuple[int, int]) -> bool:\n"
            "        return (l3[1] - l1[1]) * (l1[0] - l2[0]) <= (l2[1] - l1[1]) * (l1[0] - l3[0])\n"
            "    for m, b in sorted(lines, key=lambda t: (-t[0], t[1])):\n"
            "        if hull and hull[-1][0] == m:\n"
            "            continue\n"
            "        while len(hull) >= 2 and bad(hull[-2], hull[-1], (m, b)):\n"
            "            hull.pop()\n"
            "        hull.append((m, b))\n"
            "    ans: List[int] = []\n"
            "    for x in xs:\n"
            "        while len(hull) >= 2 and hull[0][0] * x + hull[0][1] >= hull[1][0] * x + hull[1][1]:\n"
            "            hull.popleft()\n"
            "        ans.append(hull[0][0] * x + hull[0][1])\n"
            "    return ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_z_algorithm_pattern",
        "strings",
        "easy",
        "Gusfield `Z`-Algorithm Linear Pattern Matcher & Minimal String Period",
        "Compute the `Z`-array (`z[i]` = LCP of `s` and `s[i:]`) in `O(N)` and use it to return `(z_array, match_start_indices, shortest_period_len)` for `(text, pattern)`!",
        "z_algo_match_and_period",
        "O(N + M) Z-box two-pointer linear scan",
        ["strings", "z-algorithm", "pattern-matching", "periodicity"],
        [
            "z, hits, per = z_algo_match_and_period('abab', 'ab'); assert hits == [0, 2] and per == 2",
            "z, hits, per = z_algo_match_and_period('abcabc', 'abc'); assert hits == [0, 3] and per == 3",
            "assert z_algo_match_and_period('', 'a') == ([], [], 0)",
            "z, hits, per = z_algo_match_and_period('abcd', 'xyz'); assert hits == [] and per == 4",
            "z, hits, per = z_algo_match_and_period('aaaa', 'aa'); assert hits == [0, 1, 2] and per == 1",
        ],
        (
            "1. Compute `z` on `text` directly for period detection (`i` with `i + z[i] == n and n % i == 0`, else `n`), and on `pattern + '\\x00' + text` for pattern matching.\n"
            "2. Z-box reuse invariant: maintain rightmost matched interval `[l, r]` so `z[i]` initializes to `min(r - i + 1, z[i - l])` before explicit extension, capping total character comparisons across the whole run at `<= 2 * |S|`!\n"
            "3. Handle empty strings safely.\n"
            "4. Complexity: O(|text| + |pattern|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def z_algo_match_and_period(\n"
            "    text: str, pattern: str\n"
            ") -> Tuple[List[int], List[int], int]:\n"
            '    """Compute Z-array, all pattern match start indices, and shortest text period."""\n'
            "    if not text:\n"
            "        return [], [], 0\n"
            "    def z_arr(s: str) -> List[int]:\n"
            "        n = len(s); z = [0] * n; l = r = 0\n"
            "        for i in range(1, n):\n"
            "            if i <= r: z[i] = min(r - i + 1, z[i - l])\n"
            "            while i + z[i] < n and s[z[i]] == s[i + z[i]]: z[i] += 1\n"
            "            if i + z[i] - 1 > r: l, r = i, i + z[i] - 1\n"
            "        return z\n"
            "    zt = z_arr(text)\n"
            "    n = len(text)\n"
            "    per = next((i for i in range(1, n) if i + zt[i] == n and n % i == 0), n)\n"
            "    if not pattern:\n"
            "        return zt, list(range(n + 1)), per\n"
            "    comb = z_arr(pattern + '\\x00' + text)\n"
            "    m = len(pattern)\n"
            "    hits = [i - m - 1 for i in range(m + 1, len(comb)) if comb[i] == m]\n"
            "    return zt, hits, per\n"
        ),
    ),
    _mk_mad(
        "w3_mad_manacher_palindromes",
        "strings",
        "medium",
        "Manacher `O(N)` Linear Longest Palindromic Substring & Total Palindrome Count",
        "Implement Manacher's algorithm with sentinel transformation (`#a#b#`) to find BOTH the earliest longest palindromic substring AND total number of palindromic substrings in `s: str` in strict `O(N)` time!",
        "manacher_longest_and_count",
        "O(N) mirrored center-expansion scan",
        ["strings", "manacher", "palindromes", "linear-time"],
        [
            "assert manacher_longest_and_count('babad') == ('bab', 7)",
            "assert manacher_longest_and_count('cbbd') == ('bb', 5)",
            "assert manacher_longest_and_count('aaa') == ('aaa', 6)",
            "assert manacher_longest_and_count('') == ('', 0)",
            "assert manacher_longest_and_count('racecar') == ('racecar', 10)",
        ],
        (
            "1. Transform `s` into `^#s0#s1#...#$` unifying odd and even centers.\n"
            "2. Mirror symmetry invariant: maintain rightmost palindrome `[C - R, C + R]` so `p[i]` initializes to `min(R - i, p[2*C - i])` before extending outward; summing `(p[i] + 1) // 2` across all centers counts EVERY distinct palindromic `(start, end)` occurrence in `O(N)`!\n"
            "3. Tie-break longest substring by earliest start index.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def manacher_longest_and_count(s: str) -> Tuple[str, int]:\n"
            '    """Return (earliest longest palindrome, total palindromic substrings) via Manacher."""\n'
            "    if not s:\n"
            "        return '', 0\n"
            "    t = '^#' + '#'.join(s) + '#$'\n"
            "    n = len(t); p = [0] * n; c = r = 0\n"
            "    best_len = best_start = total = 0\n"
            "    for i in range(1, n - 1):\n"
            "        if i < r: p[i] = min(r - i, p[2 * c - i])\n"
            "        while t[i + p[i] + 1] == t[i - p[i] - 1]: p[i] += 1\n"
            "        if i + p[i] > r: c, r = i, i + p[i]\n"
            "        total += (p[i] + 1) // 2\n"
            "        start = (i - p[i]) // 2\n"
            "        if p[i] > best_len or (p[i] == best_len and start < best_start):\n"
            "            best_len, best_start = p[i], start\n"
            "    return s[best_start:best_start + best_len], total\n"
        ),
    ),
    _mk_mad(
        "w3_mad_kmp_prefix_automaton",
        "strings",
        "easy",
        "KMP Failure Table (`pi`) & DP Automaton Builder (`O(N * |Sigma|)`) Over Alphabet",
        "Compute the Knuth-Morris-Pratt `pi` prefix function for `pattern: str` AND compile its deterministic transition table `aut[state][ch]` over unique characters in `alphabet: str`, returning `(pi_table, transitions_list)` plus exact match indices in `text: str`!",
        "kmp_automaton_match",
        "O(M * |Sigma| + N) zero-backtrack scan",
        ["strings", "kmp", "prefix-function", "automaton"],
        [
            "pi, hits = kmp_automaton_match('ababaca', 'ababababaca', 'abc'); assert pi == [0, 0, 1, 2, 3, 0, 1] and hits == [4]",
            "pi, hits = kmp_automaton_match('aa', 'aaaa', 'a'); assert pi == [0, 1] and hits == [0, 1, 2]",
            "assert kmp_automaton_match('', 'abc', 'abc') == ([], [])",
            "pi, hits = kmp_automaton_match('xyz', 'abc', 'abcxyz'); assert hits == []",
            "pi, hits = kmp_automaton_match('ab', 'abxab', 'abx'); assert pi == [0, 0] and hits == [0, 3]",
        ],
        (
            "1. Compute KMP prefix function `pi[i]` in `O(M)`.\n"
            "2. Memoized state-reuse invariant: build `aut[i][ch]` directly in `O(M * |Sigma|)` (`i+1` if `i < M and ch == pattern[i]` else `aut[pi[i-1]][ch]`) so matching scans `text` at strict 1 table lookup per character without inner `while` loops!\n"
            "3. Handle empty pattern/text safely.\n"
            "4. Complexity: O(M * |Sigma| + N) time and O(M * |Sigma|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def kmp_automaton_match(\n"
            "    pattern: str, text: str, alphabet: str\n"
            ") -> Tuple[List[int], List[int]]:\n"
            '    """Build KMP pi table and DFA transitions to locate all pattern occurrences."""\n'
            "    m = len(pattern)\n"
            "    if m == 0:\n"
            "        return [], []\n"
            "    pi = [0] * m\n"
            "    for i in range(1, m):\n"
            "        j = pi[i - 1]\n"
            "        while j > 0 and pattern[i] != pattern[j]: j = pi[j - 1]\n"
            "        if pattern[i] == pattern[j]: j += 1\n"
            "        pi[i] = j\n"
            "    chars = list(dict.fromkeys(alphabet + pattern + text))\n"
            "    aut: List[Dict[str, int]] = []\n"
            "    for i in range(m + 1):\n"
            "        row: Dict[str, int] = {}\n"
            "        for c in chars:\n"
            "            if i < m and c == pattern[i]: row[c] = i + 1\n"
            "            elif i == 0: row[c] = 0\n"
            "            else: row[c] = aut[pi[i - 1]][c]\n"
            "        aut.append(row)\n"
            "    hits: List[int] = []; st = 0\n"
            "    for idx, ch in enumerate(text):\n"
            "        st = aut[st][ch]\n"
            "        if st == m: hits.append(idx - m + 1)\n"
            "    return pi, hits\n"
        ),
    ),
    _mk_mad(
        "w3_mad_suffix_automaton_sam",
        "strings",
        "hard",
        "Suffix Automaton (`SAM`) Total Distinct Substrings & Longest Repeated Substring",
        "Construct Blumer's `O(N)` Suffix Automaton (`SAM`) for `s: str` storing `len`, `link`, and `first_pos`, returning `(total_distinct_substrings, longest_repeated_substring_length, num_states)`!",
        "suffix_automaton_stats",
        "O(N) online SAM extension and O(N) states",
        ["strings", "suffix-automaton", "sam", "linear-time"],
        [
            "assert suffix_automaton_stats('banana')[:2] == (15, 3)",
            "assert suffix_automaton_stats('aaaa')[:2] == (4, 3)",
            "assert suffix_automaton_stats('') == (0, 0, 1)",
            "assert suffix_automaton_stats('abcdef')[:2] == (21, 0)",
            "assert suffix_automaton_stats('ababa')[:2] == (9, 3)",
        ],
        (
            "1. Extend `last` state char-by-char splitting `q` into `clone` whenever `len[p] + 1 != len[q]`.\n"
            "2. Endpos equivalence-class invariant: every SAM state `u != 0` represents exactly `len[u] - len[link[u]]` distinct substrings, while propagating `occ[u]` bottom-up by reverse `len` order reveals every state with `occ >= 2` for longest repeated substring `max(len[u])`!\n"
            "3. Verify empty string returns `(0, 0, 1)`.\n"
            "4. Complexity: O(N) time and O(N) states (`<= 2N - 1`)."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def suffix_automaton_stats(s: str) -> Tuple[int, int, int]:\n"
            '    """Build Blumer Suffix Automaton and return (distinct_substrings, lrs_len, num_states)."""\n'
            "    next_s: List[Dict[str, int]] = [{}]\n"
            "    link = [-1]; length = [0]; occ = [0]; last = 0\n"
            "    for ch in s:\n"
            "        cur = len(length)\n"
            "        next_s.append({}); link.append(0); length.append(length[last] + 1); occ.append(1)\n"
            "        p = last\n"
            "        while p != -1 and ch not in next_s[p]:\n"
            "            next_s[p][ch] = cur; p = link[p]\n"
            "        if p == -1:\n"
            "            link[cur] = 0\n"
            "        else:\n"
            "            q = next_s[p][ch]\n"
            "            if length[p] + 1 == length[q]:\n"
            "                link[cur] = q\n"
            "            else:\n"
            "                cl = len(length)\n"
            "                next_s.append(dict(next_s[q])); link.append(link[q])\n"
            "                length.append(length[p] + 1); occ.append(0)\n"
            "                while p != -1 and next_s[p].get(ch) == q:\n"
            "                    next_s[p][ch] = cl; p = link[p]\n"
            "                link[q] = link[cur] = cl\n"
            "        last = cur\n"
            "    order = sorted(range(1, len(length)), key=lambda u: length[u], reverse=True)\n"
            "    for u in order:\n"
            "        if link[u] >= 0: occ[link[u]] += occ[u]\n"
            "    distinct = sum(length[u] - length[link[u]] for u in range(1, len(length)))\n"
            "    lrs = max((length[u] for u in range(1, len(length)) if occ[u] >= 2), default=0)\n"
            "    return distinct, lrs, len(length)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_rabin_karp_2d_hash",
        "strings",
        "medium",
        "Longest Duplicate Substring via Binary Search + Double-Mod Rolling Hash",
        "Find a longest duplicated substring (possibly overlapping!) inside `s: str` using binary search on length `L` combined with collision-resistant double-modulus Rabin-Karp rolling hashes (`10^9+7` and `10^9+9`), returning `''` if all characters are unique.",
        "longest_dup_substring",
        "O(N log N) binary search + O(N) rolling hash",
        ["strings", "rabin-karp", "rolling-hash", "binary-search"],
        [
            "assert longest_dup_substring('banana') == 'ana'",
            "assert longest_dup_substring('abcd') == ''",
            "assert longest_dup_substring('aaaa') == 'aaa'",
            "assert longest_dup_substring('') == ''",
            "assert longest_dup_substring('mississippi') == 'issi'",
        ],
        (
            "1. Binary search candidate length `L in [1, N-1]` because existence of duplicate of length `L` implies duplicate of all lengths `<= L`.\n"
            "2. Double-hash collision immunity invariant: pack `(h1, h2)` mod `(10^9+7, 10^9+9)` with distinct odd bases `(131, 137)` inside a single set lookup per length `L` so false collisions vanish without `O(N)` substring slicing!\n"
            "3. Return exact slice from best length.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "def longest_dup_substring(s: str) -> str:\n"
            '    """Find longest duplicated substring via binary search + double rolling hash."""\n'
            "    n = len(s)\n"
            "    if n <= 1:\n"
            "        return ''\n"
            "    M1, M2 = 1000000007, 1000000009\n"
            "    B1, B2 = 911382323 % M1, 972663749 % M2\n"
            "    nums = [ord(c) for c in s]\n"
            "    def check(L: int) -> Optional[int]:\n"
            "        h1 = h2 = 0\n"
            "        for i in range(L):\n"
            "            h1 = (h1 * B1 + nums[i]) % M1\n"
            "            h2 = (h2 * B2 + nums[i]) % M2\n"
            "        p1, p2 = pow(B1, L, M1), pow(B2, L, M2)\n"
            "        seen = {(h1, h2)}\n"
            "        for i in range(L, n):\n"
            "            h1 = (h1 * B1 - nums[i - L] * p1 + nums[i]) % M1\n"
            "            h2 = (h2 * B2 - nums[i - L] * p2 + nums[i]) % M2\n"
            "            key = (h1, h2)\n"
            "            if key in seen: return i - L + 1\n"
            "            seen.add(key)\n"
            "        return None\n"
            "    lo, hi = 1, n - 1; best_l = 0; best_st = 0\n"
            "    while lo <= hi:\n"
            "        mid = (lo + hi) // 2; st = check(mid)\n"
            "        if st is not None: best_l, best_st, lo = mid, st, mid + 1\n"
            "        else: hi = mid - 1\n"
            "    return s[best_st:best_st + best_l]\n"
        ),
    ),
    _mk_mad(
        "w3_mad_boyer_moore_horspool",
        "strings",
        "easy",
        "Boyer-Moore-Horspool Bad-Character Substring Matcher",
        "Implement Boyer-Moore-Horspool substring search precomputing the right-to-left bad-character shift table (`pattern[:-1]`) and scanning right-to-left at each alignment, returning `(match_indices, char_comparisons)`.",
        "horspool_search",
        "O(N / M) sublinear average time, O(M) shift table",
        ["strings", "horspool", "boyer-moore", "search"],
        [
            "hits, cmp_n = horspool_search('HERE IS A SIMPLE EXAMPLE', 'EXAMPLE'); assert hits == [17] and cmp_n < 25",
            "hits, _ = horspool_search('ABABABA', 'ABA'); assert hits == [0, 2, 4]",
            "assert horspool_search('abc', 'abcd') == ([], 0)",
            "assert horspool_search('', 'a') == ([], 0)",
            "hits, _ = horspool_search('aaaa', 'a'); assert hits == [0, 1, 2, 3]",
        ],
        (
            "1. Precompute `shift[ch] = m - 1 - last_idx` for `pattern[:m - 1]`, defaulting unseen characters and `pattern[-1]` (if not earlier) to `m`.\n"
            "2. Bad-character jump invariant: aligning pattern right end at `pos`, matching backward `m-1..0` jumps forward by `shift.get(text[pos + m - 1], m)` on mismatch (always using the character aligned with the LAST index of the pattern so shifts are >= 1)!\n"
            "3. Advance by `shift` after full matches as well to catch overlapping hits cleanly (`min` 1 for `m == 1`).\n"
            "4. Complexity: O(N/M) average, O(N*M) worst case."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def horspool_search(text: str, pattern: str) -> Tuple[List[int], int]:\n"
            '    """Find all occurrences of pattern in text using Boyer-Moore-Horspool."""\n'
            "    n, m = len(text), len(pattern)\n"
            "    if m == 0 or n < m:\n"
            "        return [], 0\n"
            "    shift: Dict[str, int] = {}\n"
            "    for i in range(m - 1):\n"
            "        shift[pattern[i]] = m - 1 - i\n"
            "    hits: List[int] = []; cmps = 0; pos = 0\n"
            "    while pos <= n - m:\n"
            "        j = m - 1\n"
            "        while j >= 0:\n"
            "            cmps += 1\n"
            "            if text[pos + j] != pattern[j]: break\n"
            "            j -= 1\n"
            "        if j < 0: hits.append(pos)\n"
            "        pos += shift.get(text[pos + m - 1], m)\n"
            "    return hits, cmps\n"
        ),
    ),
    _mk_mad(
        "w3_mad_wavelet_tree_kth",
        "data_structures",
        "hard",
        "Wavelet Tree Range `k`-th Smallest and Frequency `count <= X` Queries",
        "Build a value-partitioned Wavelet Tree over `arr: list[int]` (`lo..hi` coordinate-compressed or direct values) supporting `('kth', l, r, k)` (0-indexed inclusive range, 1-indexed `k`) and `('lte', l, r, x)` (count elements `<= x`), returning answers list.",
        "run_wavelet_tree",
        "O((N + Q) log U) wavelet bitvector descent",
        ["wavelet-tree", "data-structures", "range-query"],
        [
            "assert run_wavelet_tree([3, 1, 2, 6, 5, 4, 3], [('kth', 0, 6, 4), ('lte', 1, 5, 4), ('kth', 2, 4, 2)]) == [3, 3, 5]",
            "assert run_wavelet_tree([], [('kth', 0, 0, 1)]) == []",
            "assert run_wavelet_tree([5, 5, 5], [('kth', 0, 2, 2), ('lte', 0, 2, 4), ('lte', 0, 2, 5)]) == [5, 0, 3]",
            "assert run_wavelet_tree([10, -2, 7], [('kth', 0, 2, 1), ('lte', 0, 2, 7)]) == [-2, 2]",
            "assert run_wavelet_tree([1, 2], [('lte', 0, 1, 1)]) == [1]",
        ],
        (
            "1. Partition array stably around midpoint `mid = (lo + hi) // 2` at each Wavelet node, storing prefix count `pref[i]` of elements going to left child (`<= mid`).\n"
            "2. Rank-mapping invariant: any subarray `[l, r]` maps to `[pref[l], pref[r+1]-1]` in the left child and `[l - pref[l], r - pref[r+1]]` in the right child in `O(1)` using prefix counts!\n"
            "3. Handle single-value leaf `lo == hi` directly.\n"
            "4. Complexity: O((N + Q) log U) time and O(N log U) space."
        ),
        (
            "from bisect import bisect_right\n"
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def run_wavelet_tree(\n"
            "    arr: List[int], ops: List[Tuple[Any, ...]]\n"
            ") -> List[int]:\n"
            '    """Answer range k-th smallest and <= x count queries via a Wavelet Tree."""\n'
            "    if not arr or not ops:\n"
            "        return []\n"
            "    class WNode:\n"
            "        def __init__(self, vals: List[int], lo: int, hi: int) -> None:\n"
            "            self.lo, self.hi = lo, hi\n"
            "            self.l: Optional['WNode'] = None; self.r: Optional['WNode'] = None\n"
            "            self.pref = [0]\n"
            "            if lo == hi or not vals: return\n"
            "            mid = (lo + hi) // 2; lv = []; rv = []; c = 0\n"
            "            for x in vals:\n"
            "                if x <= mid: c += 1; lv.append(x)\n"
            "                else: rv.append(x)\n"
            "                self.pref.append(c)\n"
            "            if lv: self.l = WNode(lv, lo, mid)\n"
            "            if rv: self.r = WNode(rv, mid + 1, hi)\n"
            "    root = WNode(arr, min(arr), max(arr))\n"
            "    def kth(u: WNode, l: int, r: int, k: int) -> int:\n"
            "        while u.lo < u.hi:\n"
            "            in_l = u.pref[r + 1] - u.pref[l]\n"
            "            if k <= in_l:\n"
            "                l, r = u.pref[l], u.pref[r + 1] - 1; u = u.l  # type: ignore[assignment]\n"
            "            else:\n"
            "                k -= in_l; l, r = l - u.pref[l], r - u.pref[r + 1]; u = u.r  # type: ignore[assignment]\n"
            "        return u.lo\n"
            "    def lte(u: Optional[WNode], l: int, r: int, x: int) -> int:\n"
            "        if u is None or l > r or x < u.lo: return 0\n"
            "        if u.hi <= x: return r - l + 1\n"
            "        mid = (u.lo + u.hi) // 2\n"
            "        res = 0\n"
            "        res += lte(u.l, u.pref[l], u.pref[r + 1] - 1, x)\n"
            "        if x > mid: res += lte(u.r, l - u.pref[l], r - u.pref[r + 1], x)\n"
            "        return res\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'kth': out.append(kth(root, int(op[1]), int(op[2]), int(op[3])))\n"
            "        elif op[0] == 'lte': out.append(lte(root, int(op[1]), int(op[2]), int(op[3])))\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_van_emde_boas_succ",
        "data_structures",
        "hard",
        "64-Ary Bitset Trie (`Fast Predecessor / Successor` Integer Set)",
        "Implement a 64-ary integer bitmask trie (`word_bits=6`, supporting 24-bit unsigned keys `[0, 16777215]`) handling `('add', x)`, `('del', x)`, `('succ', x)` (smallest key `>= x` or `None`), and `('pred', x)` (largest key `<= x` or `None`)!",
        "run_bitset_64ary_set",
        "O(log_64 U) ~ 4 word bit-ops per query",
        ["van-emde-boas", "bitset-trie", "predecessor-query"],
        [
            "assert run_bitset_64ary_set([('add', 10), ('add', 1000), ('add', 500), ('succ', 11), ('succ', 500), ('pred', 499), ('del', 500), ('succ', 11)]) == [500, 500, 10, 1000]",
            "assert run_bitset_64ary_set([('succ', 0), ('pred', 100)]) == [None, None]",
            "assert run_bitset_64ary_set([('add', 0), ('add', 16777215), ('pred', 5), ('succ', 5)]) == [0, 16777215]",
            "assert run_bitset_64ary_set([('add', 7), ('del', 7), ('del', 7), ('succ', 0)]) == [None]",
            "assert run_bitset_64ary_set([]) == []",
        ],
        (
            "1. Build a 4-level radix-64 bitmask hierarchy (`64^4 = 16,777,216`) where each 64-bit word encodes presence of its 64 children.\n"
            "2. Bit-scan successor/predecessor invariant: checking `(mask >> (slot + 1))` locates the lowest set bit `lsb` strictly above `slot` in `O(1)` (`(rem & -rem).bit_length() - 1`), backtracking up only until an ancestor has a bit above, then descending leftmost bits in `<= 4` steps!\n"
            "3. Clean up empty internal ancestor bits on delete.\n"
            "4. Complexity: O(depth) = O(log_64 U) time per operation."
        ),
        (
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def run_bitset_64ary_set(ops: List[Tuple[Any, ...]]) -> List[Optional[int]]:\n"
            '    """Support add/del/succ/pred on [0, 2^24) via a 4-level 64-ary bitmask trie."""\n'
            "    lvls: List[Dict[int, int]] = [{}, {}, {}, {}]\n"
            "    root = 0\n"
            "    def add(x: int) -> None:\n"
            "        nonlocal root\n"
            "        root |= 1 << (x >> 18)\n"
            "        for lvl, sh in ((1, 12), (2, 6), (3, 0)):\n"
            "            pref = x >> (sh + 6); bit = (x >> sh) & 63\n"
            "            lvls[lvl][pref] = lvls[lvl].get(pref, 0) | (1 << bit)\n"
            "    def rem(x: int) -> None:\n"
            "        nonlocal root\n"
            "        for lvl, sh in ((3, 0), (2, 6), (1, 12)):\n"
            "            pref = x >> (sh + 6); bit = (x >> sh) & 63\n"
            "            m = lvls[lvl].get(pref, 0) & ~(1 << bit)\n"
            "            if m:\n"
            "                lvls[lvl][pref] = m; return\n"
            "            lvls[lvl].pop(pref, None)\n"
            "        root &= ~(1 << (x >> 18))\n"
            "    def min_from(lvl: int, pref: int) -> int:\n"
            "        for l in range(lvl, 4):\n"
            "            m = root if l == 0 else lvls[l][pref]\n"
            "            b = (m & -m).bit_length() - 1\n"
            "            pref = (pref << 6) | b\n"
            "        return pref\n"
            "    def max_from(lvl: int, pref: int) -> int:\n"
            "        for l in range(lvl, 4):\n"
            "            m = root if l == 0 else lvls[l][pref]\n"
            "            b = m.bit_length() - 1\n"
            "            pref = (pref << 6) | b\n"
            "        return pref\n"
            "    def succ(x: int) -> Optional[int]:\n"
            "        for l, sh in ((3, 0), (2, 6), (1, 12), (0, 18)):\n"
            "            pref = 0 if l == 0 else (x >> (sh + 6))\n"
            "            bit = (x >> sh) & 63\n"
            "            m = root if l == 0 else lvls[l].get(pref, 0)\n"
            "            cand = m >> (bit if l == 3 else bit + 1)\n"
            "            if cand:\n"
            "                nb = (bit if l == 3 else bit + 1) + ((cand & -cand).bit_length() - 1)\n"
            "                return min_from(l + 1, (pref << 6) | nb)\n"
            "        return None\n"
            "    def pred(x: int) -> Optional[int]:\n"
            "        for l, sh in ((3, 0), (2, 6), (1, 12), (0, 18)):\n"
            "            pref = 0 if l == 0 else (x >> (sh + 6))\n"
            "            bit = (x >> sh) & 63\n"
            "            m = root if l == 0 else lvls[l].get(pref, 0)\n"
            "            mask_lo = ((1 << (bit + 1)) - 1) if l == 3 else ((1 << bit) - 1)\n"
            "            cand = m & mask_lo\n"
            "            if cand:\n"
            "                nb = cand.bit_length() - 1\n"
            "                return max_from(l + 1, (pref << 6) | nb)\n"
            "        return None\n"
            "    out: List[Optional[int]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'add': add(int(op[1]))\n"
            "        elif op[0] == 'del': rem(int(op[1]))\n"
            "        elif op[0] == 'succ': out.append(succ(int(op[1])))\n"
            "        elif op[0] == 'pred': out.append(pred(int(op[1])))\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_bplus_tree_range_scan",
        "storage_engines",
        "hard",
        "B+ Tree (`order = 4`) Key-Value Store with Leaf-Linked Range Scan",
        "Implement an in-memory B+ Tree (`max_keys = order - 1`) storing sorted keys & payloads strictly in linked leaf nodes (`next` pointer!) while routing internal nodes hold split keys, supporting `('put', k, v)` and `('range', lo, hi)` returning `[(k, v)]`!",
        "run_bplus_tree",
        "O(log_B N) insert + O(log_B N + K) leaf scan",
        ["b-plus-tree", "database-index", "storage-engine"],
        [
            "assert run_bplus_tree(4, [('put', 10, 'a'), ('put', 20, 'b'), ('put', 5, 'c'), ('put', 15, 'd'), ('put', 25, 'e'), ('range', 10, 20)]) == [[(10, 'a'), (15, 'd'), (20, 'b')]]",
            "assert run_bplus_tree(4, [('range', 0, 100)]) == [[]]",
            "assert run_bplus_tree(3, [('put', i, i*2) for i in range(10, 0, -1)] + [('range', 3, 6)]) == [[(3, 6), (4, 8), (5, 10), (6, 12)]]",
            "assert run_bplus_tree(4, [('put', 5, 'old'), ('put', 5, 'new'), ('range', 5, 5)]) == [[(5, 'new')]]",
            "assert run_bplus_tree(4, [('put', 1, 'x'), ('range', 10, 20)]) == [[]]",
        ],
        (
            "1. Keep `is_leaf` nodes chained via `nxt` pointer; internal nodes hold `keys` and `children` (`len(children) == len(keys) + 1`).\n"
            "2. Leaf-copy vs internal-push split invariant: when splitting a full leaf at `mid`, COPY `right.keys[0]` up to the parent and link `left.nxt = right` so leaves retain 100% of records in sorted sequence for `O(K)` range scans; when splitting a full internal node, PUSH `keys[mid]` up without duplicating it!\n"
            "3. Update value in-place on duplicate key.\n"
            "4. Complexity: O(log_B N) insert and O(log_B N + K) range scan."
        ),
        (
            "from bisect import bisect_left, bisect_right\n"
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def run_bplus_tree(order: int, ops: List[Tuple[Any, ...]]) -> List[List[Tuple[int, Any]]]:\n"
            '    """Simulate B+ Tree key-value puts and linked-leaf range scans."""\n'
            "    cap = max(3, order) - 1\n"
            "    class Node:\n"
            "        def __init__(self, leaf: bool) -> None:\n"
            "            self.leaf = leaf; self.keys: List[int] = []\n"
            "            self.vals: List[Any] = []; self.ch: List['Node'] = []\n"
            "            self.nxt: Optional['Node'] = None\n"
            "    root = Node(True)\n"
            "    def insert_rec(u: Node, k: int, v: Any) -> Optional[Tuple[int, Node]]:\n"
            "        if u.leaf:\n"
            "            idx = bisect_left(u.keys, k)\n"
            "            if idx < len(u.keys) and u.keys[idx] == k:\n"
            "                u.vals[idx] = v; return None\n"
            "            u.keys.insert(idx, k); u.vals.insert(idx, v)\n"
            "            if len(u.keys) <= cap: return None\n"
            "            mid = len(u.keys) // 2; sib = Node(True)\n"
            "            sib.keys = u.keys[mid:]; sib.vals = u.vals[mid:]\n"
            "            u.keys = u.keys[:mid]; u.vals = u.vals[:mid]\n"
            "            sib.nxt = u.nxt; u.nxt = sib\n"
            "            return sib.keys[0], sib\n"
            "        ci = bisect_right(u.keys, k)\n"
            "        sp = insert_rec(u.ch[ci], k, v)\n"
            "        if sp is None: return None\n"
            "        pk, pnode = sp\n"
            "        u.keys.insert(ci, pk); u.ch.insert(ci + 1, pnode)\n"
            "        if len(u.keys) <= cap: return None\n"
            "        mid = len(u.keys) // 2; up_k = u.keys[mid]; sib = Node(False)\n"
            "        sib.keys = u.keys[mid + 1:]; sib.ch = u.ch[mid + 1:]\n"
            "        u.keys = u.keys[:mid]; u.ch = u.ch[:mid + 1]\n"
            "        return up_k, sib\n"
            "    out: List[List[Tuple[int, Any]]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'put':\n"
            "            sp = insert_rec(root, int(op[1]), op[2])\n"
            "            if sp is not None:\n"
            "                nr = Node(False); nr.keys = [sp[0]]; nr.ch = [root, sp[1]]; root = nr\n"
            "        elif op[0] == 'range':\n"
            "            lo, hi = int(op[1]), int(op[2]); cur = root\n"
            "            while not cur.leaf:\n"
            "                cur = cur.ch[bisect_right(cur.keys, lo)]\n"
            "            res: List[Tuple[int, Any]] = []\n"
            "            while cur is not None:\n"
            "                for k, v in zip(cur.keys, cur.vals):\n"
            "                    if lo <= k <= hi: res.append((k, v))\n"
            "                    elif k > hi: cur = None; break\n"
            "                if cur is not None: cur = cur.nxt\n"
            "            out.append(res)\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_interval_union_tree",
        "data_structures",
        "medium",
        "Dynamic Disjoint Half-Open Interval Set (`add`, `remove`, `query`, `covered_len`)",
        "Maintain a sorted non-overlapping list of half-open intervals `[l, r)` over `('add', l, r)`, `('rem', l, r)`, `('has', l, r)`, and `('len',)`, returning outputs for `'has'` and `'len'` queries.",
        "run_disjoint_interval_set",
        "O(log N) search + amortized O(1) splice per op",
        ["intervals", "data-structures", "range-module"],
        [
            "assert run_disjoint_interval_set([('add', 10, 20), ('rem', 14, 16), ('has', 10, 14), ('has', 13, 15), ('has', 16, 17), ('len',)]) == [True, False, True, 8]",
            "assert run_disjoint_interval_set([('add', 1, 5), ('add', 5, 10), ('len',), ('has', 2, 9)]) == [9, True]",
            "assert run_disjoint_interval_set([('len',), ('has', 0, 1)]) == [0, False]",
            "assert run_disjoint_interval_set([('add', 0, 10), ('rem', 2, 4), ('rem', 6, 8), ('len',)]) == [6]",
            "assert run_disjoint_interval_set([('add', 5, 5), ('len',)]) == [0]",
        ],
        (
            "1. Keep disjoint intervals strictly sorted `[l_i < r_i < l_{i+1}]` in alternating list or pair array.\n"
            "2. Touching-merge / slice-split invariant: `add(l, r)` merges EVERY interval touching or overlapping `[l, r]` (`r_i >= l` and `l_i <= r`) into `[min, max]`, while `rem(l, r)` splits any overlapping interval into leftover prefix `[l_i, l)` and suffix `[r, r_i)`, ensuring each added segment is removed at most once in amortized `O(log N)`!\n"
            "3. Track `total_len` incrementally.\n"
            "4. Complexity: O(N) worst per slice, O(log N) amortized over `add`/`rem`."
        ),
        (
            "from bisect import bisect_left, bisect_right\n"
            "from typing import Any, List, Tuple\n\n\n"
            "def run_disjoint_interval_set(ops: List[Tuple[Any, ...]]) -> List[Any]:\n"
            '    """Maintain sorted disjoint half-open intervals [l, r) supporting add/rem/has/len."""\n'
            "    pts: List[int] = []\n"
            "    tot = 0\n"
            "    out: List[Any] = []\n"
            "    for op in ops:\n"
            "        kind = op[0]\n"
            "        if kind in ('add', 'rem'):\n"
            "            l, r = int(op[1]), int(op[2])\n"
            "            if l >= r: continue\n"
            "            i = bisect_left(pts, l) if kind == 'add' else bisect_right(pts, l)\n"
            "            j = bisect_right(pts, r) if kind == 'add' else bisect_left(pts, r)\n"
            "            sub: List[int] = []\n"
            "            if (i & 1) == 0: sub.append(l)\n"
            "            if (j & 1) == 0: sub.append(r)\n"
            "            lo_idx = i if (i & 1) == 0 else i - 1\n"
            "            hi_idx = j if (j & 1) == 0 else j + 1\n"
            "            removed_len = sum(pts[k + 1] - pts[k] for k in range(lo_idx, hi_idx, 2))\n"
            "            rep = ([pts[lo_idx]] if i & 1 else []) + ([l, r] if kind == 'add' else [l, r])  # placeholder\n"
            "            if kind == 'add':\n"
            "                nl = pts[lo_idx] if i & 1 else l\n"
            "                nr = pts[hi_idx - 1] if j & 1 else r\n"
            "                pts[lo_idx:hi_idx] = [nl, nr]\n"
            "                tot += (nr - nl) - removed_len\n"
            "            else:\n"
            "                ins: List[int] = []\n"
            "                if i & 1: ins.extend([pts[lo_idx], l])\n"
            "                if j & 1: ins.extend([r, pts[hi_idx - 1]])\n"
            "                added_len = sum(ins[k + 1] - ins[k] for k in range(0, len(ins), 2))\n"
            "                pts[lo_idx:hi_idx] = ins\n"
            "                tot += added_len - removed_len\n"
            "        elif kind == 'has':\n"
            "            l, r = int(op[1]), int(op[2])\n"
            "            i = bisect_right(pts, l)\n"
            "            out.append((i & 1) == 1 and i < len(pts) and pts[i] >= r)\n"
            "        elif kind == 'len':\n"
            "            out.append(tot)\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_sweep_line_rect_area",
        "geometry",
        "hard",
        "2D Axis-Aligned Rectangle Union Area via Sweep-Line + Coordinate-Compressed Segment Tree",
        "Compute the exact union area of overlapping axis-aligned rectangles `[(x1, y1, x2, y2)]` using vertical `x`-sweep events (`+1` open, `-1` close) over a coordinate-compressed `y` segment tree tracking active covered `y`-length in `O(N log N)`!",
        "rectangle_union_area",
        "O(N log N) sweep line + segment tree",
        ["geometry", "sweep-line", "segment-tree", "union-area"],
        [
            "assert rectangle_union_area([(0, 0, 2, 2), (1, 0, 2, 3), (1, 0, 3, 1)]) == 6",
            "assert rectangle_union_area([(0, 0, 10, 10), (2, 2, 5, 5)]) == 100",
            "assert rectangle_union_area([]) == 0",
            "assert rectangle_union_area([(0, 0, 1, 1), (2, 2, 3, 3)]) == 2",
            "assert rectangle_union_area([(0, 0, 0, 5)]) == 0",
        ],
        (
            "1. Coordinate-compress unique `y` endpoints into elementary strips `[ys[i], ys[i+1]]`.\n"
            "2. Non-pushing cover-count invariant: each segment tree node maintains `cov[u]` (how many rectangles completely span its interval) and `len[u]` (`ys[r+1] - ys[l]` if `cov[u] > 0`, else `len[2u] + len[2u+1]`), updating in `O(log N)` WITHOUT lazy pushdown because active `+1/-1` intervals match identically!\n"
            "3. Accumulate `active_y_len * (x_curr - x_prev)` across sorted `x` events.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from bisect import bisect_left\n"
            "from typing import List, Tuple\n\n\n"
            "def rectangle_union_area(rects: List[Tuple[int, int, int, int]]) -> int:\n"
            '    """Compute exact union area of axis-aligned rectangles in O(N log N)."""\n'
            "    evts: List[Tuple[int, int, int, int]] = []\n"
            "    ys_set = set()\n"
            "    for x1, y1, x2, y2 in rects:\n"
            "        if x1 < x2 and y1 < y2:\n"
            "            evts.append((x1, 1, y1, y2)); evts.append((x2, -1, y1, y2))\n"
            "            ys_set.add(y1); ys_set.add(y2)\n"
            "    if not evts:\n"
            "        return 0\n"
            "    evts.sort()\n"
            "    ys = sorted(ys_set); m = len(ys) - 1\n"
            "    cov = [0] * (4 * m); seg_len = [0] * (4 * m)\n"
            "    def upd(u: int, l: int, r: int, ql: int, qr: int, d: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            cov[u] += d\n"
            "        else:\n"
            "            mid = (l + r) // 2\n"
            "            if ql <= mid: upd(2 * u, l, mid, ql, qr, d)\n"
            "            if qr > mid: upd(2 * u + 1, mid + 1, r, ql, qr, d)\n"
            "        if cov[u] > 0: seg_len[u] = ys[r + 1] - ys[l]\n"
            "        elif l == r: seg_len[u] = 0\n"
            "        else: seg_len[u] = seg_len[2 * u] + seg_len[2 * u + 1]\n"
            "    area = 0; prev_x = evts[0][0]\n"
            "    for x, d, y1, y2 in evts:\n"
            "        area += seg_len[1] * (x - prev_x); prev_x = x\n"
            "        upd(1, 0, m - 1, bisect_left(ys, y1), bisect_left(ys, y2) - 1, d)\n"
            "    return area\n"
        ),
    ),
    _mk_mad(
        "w3_mad_skyline_divide_conquer",
        "geometry",
        "medium",
        "2D Building Skyline Contour Key Points via Sweep Line + Lazy Max-Heap",
        "Given buildings `[(left, right, height)]`, compute the minimal upper-contour skyline key points `[(x, new_height)]` ending at ground `0`, collapsing co-located starts/ends and consecutive equal heights!",
        "compute_skyline_contour",
        "O(N log N) sweep line + lazy deletion heap",
        ["geometry", "skyline", "sweep-line", "heap"],
        [
            "assert compute_skyline_contour([(2,9,10),(3,7,15),(5,12,12),(15,20,10),(19,24,8)]) == [(2,10),(3,15),(7,12),(12,0),(15,10),(20,8),(24,0)]",
            "assert compute_skyline_contour([(0, 2, 3), (2, 5, 3)]) == [(0, 3), (5, 0)]",
            "assert compute_skyline_contour([]) == []",
            "assert compute_skyline_contour([(1, 2, 1), (1, 2, 5)]) == [(1, 5), (2, 0)]",
            "assert compute_skyline_contour([(0, 5, 4)]) == [(0, 4), (5, 0)]",
        ],
        (
            "1. Group sweep events by exact `x` coordinate (`start -> +h`, `end -> -h`) OR maintain `(neg_h, right_x)` max-heap.\n"
            "2. Event-grouping invariant: ordering `(x, -h, r)` for starts before ends (`right_x <= cur_x`) processes ALL openings/closings at `x` before checking `top = -heap[0][0]`, emitting `(x, top)` ONLY when `top != last_height`!\n"
            "3. Pop dead roofs `heap[0][1] <= x` lazily from heap top.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def compute_skyline_contour(\n"
            "    buildings: List[Tuple[int, int, int]]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Compute skyline contour key points from (left, right, height) rectangles."""\n'
            "    if not buildings:\n"
            "        return []\n"
            "    evts: List[Tuple[int, int, int]] = []\n"
            "    for l, r, h in buildings:\n"
            "        evts.append((l, -h, r)); evts.append((r, 0, 0))\n"
            "    evts.sort()\n"
            "    hq: List[Tuple[int, int]] = [(0, 10 ** 18)]\n"
            "    out: List[Tuple[int, int]] = []\n"
            "    for x, neg_h, r in evts:\n"
            "        if neg_h != 0: heapq.heappush(hq, (neg_h, r))\n"
            "        while hq[0][1] <= x: heapq.heappop(hq)\n"
            "        cur_h = -hq[0][0]\n"
            "        if not out or out[-1][1] != cur_h:\n"
            "            if out and out[-1][0] == x: out[-1] = (x, max(out[-1][1], cur_h))\n"
            "            else: out.append((x, cur_h))\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_point_in_polygon_winding",
        "geometry",
        "medium",
        "Exact Non-Convex Polygon Point Containment (`INSIDE`, `BOUNDARY`, `OUTSIDE`) via Winding Number",
        "Classify point `(px, py)` relative to simple (possibly non-convex!) polygon vertices `poly: list[tuple[int, int]]` using Sunday's exact integer Winding Number algorithm + segment boundary collinearity check, returning `'BOUNDARY'`, `'INSIDE'`, or `'OUTSIDE'`.",
        "point_in_polygon_winding",
        "O(V) exact integer winding scan and O(1) space",
        ["geometry", "point-in-polygon", "winding-number"],
        [
            "sq = [(0,0),(4,0),(4,4),(0,4)]; assert point_in_polygon_winding(sq, (2, 2)) == 'INSIDE' and point_in_polygon_winding(sq, (4, 2)) == 'BOUNDARY' and point_in_polygon_winding(sq, (5, 2)) == 'OUTSIDE'",
            "conc = [(0,0),(4,0),(4,4),(2,1),(0,4)]; assert point_in_polygon_winding(conc, (2, 3)) == 'OUTSIDE' and point_in_polygon_winding(conc, (1, 1)) == 'INSIDE'",
            "assert point_in_polygon_winding([(0,0),(2,0)], (1,0)) == 'OUTSIDE'",
            "assert point_in_polygon_winding([(0,0),(4,0),(4,4),(0,4)], (0, 0)) == 'BOUNDARY'",
            "assert point_in_polygon_winding([(0,0),(4,0),(2,4)], (2, 2)) == 'INSIDE'",
        ],
        (
            "1. Test every polygon edge `p_i -> p_{i+1}` first for exact zero cross-product & bounding-box containment returning `'BOUNDARY'` immediately.\n"
            "2. Exact signed winding-number invariant: increment `wn` on upward edges (`y_i <= py < y_{i+1}`) passing strictly right of `p` (`cross > 0`) and decrement `wn` on downward edges (`y_{i+1} <= py < y_i`) passing right (`cross < 0`), handling vertex-horizontal ray crossings cleanly with zero float rounding!\n"
            "3. `wn != 0` implies `'INSIDE'`.\n"
            "4. Complexity: O(V) exact integer arithmetic and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def point_in_polygon_winding(\n"
            "    poly: List[Tuple[int, int]], pt: Tuple[int, int]\n"
            ") -> str:\n"
            '    """Classify point as BOUNDARY, INSIDE, or OUTSIDE using exact winding number."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return 'OUTSIDE'\n"
            "    px, py = pt\n"
            "    def is_left(ax: int, ay: int, bx: int, by: int) -> int:\n"
            "        return (bx - ax) * (py - ay) - (px - ax) * (by - ay)\n"
            "    wn = 0\n"
            "    for i in range(n):\n"
            "        ax, ay = poly[i]; bx, by = poly[(i + 1) % n]\n"
            "        cr = is_left(ax, ay, bx, by)\n"
            "        if cr == 0 and min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by):\n"
            "            return 'BOUNDARY'\n"
            "        if ay <= py:\n"
            "            if by > py and cr > 0: wn += 1\n"
            "        else:\n"
            "            if by <= py and cr < 0: wn -= 1\n"
            "    return 'INSIDE' if wn != 0 else 'OUTSIDE'\n"
        ),
    ),
    _mk_mad(
        "w3_mad_segment_intersection_exact",
        "geometry",
        "easy",
        "Exact Integer 2D Closed Line Segment Intersection Predicate",
        "Determine in exact integer arithmetic whether two closed 2D line segments `AB` and `CD` intersect (including endpoints and collinear overlap!) using CCW orientation predicates + bounding-box `on_segment` test.",
        "segments_intersect_2d",
        "O(1) integer orientation cross-products",
        ["geometry", "line-intersection", "orientation-test"],
        [
            "assert segments_intersect_2d((0,0), (4,4), (0,4), (4,0)) is True",
            "assert segments_intersect_2d((0,0), (2,2), (2,2), (4,0)) is True",
            "assert segments_intersect_2d((0,0), (2,0), (1,0), (3,0)) is True",
            "assert segments_intersect_2d((0,0), (2,0), (3,0), (5,0)) is False",
            "assert segments_intersect_2d((0,0), (1,0), (0,1), (1,1)) is False",
        ],
        (
            "1. Compute 4 integer orientation cross products `(o1, o2)` of `C, D` against `AB` and `(o3, o4)` of `A, B` against `CD`.\n"
            "2. Proper straddle + collinear boundary invariant: opposite non-zero signs `o1 * o2 < 0 and o3 * o4 < 0` confirm proper crossing; any `o_k == 0` invokes exact bounding-box `on_segment` check rejecting collinear disjoint segments!\n"
            "3. Avoid all floating-point division.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def segments_intersect_2d(\n"
            "    a: Tuple[int, int], b: Tuple[int, int],\n"
            "    c: Tuple[int, int], d: Tuple[int, int],\n"
            ") -> bool:\n"
            '    """Return True iff closed 2D segments AB and CD intersect (exact integer)."""\n'
            "    def orient(p: Tuple[int, int], q: Tuple[int, int], r: Tuple[int, int]) -> int:\n"
            "        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])\n"
            "        return 1 if v > 0 else (-1 if v < 0 else 0)\n"
            "    def on_seg(p: Tuple[int, int], q: Tuple[int, int], r: Tuple[int, int]) -> bool:\n"
            "        return min(p[0], r[0]) <= q[0] <= max(p[0], r[0]) and min(p[1], r[1]) <= q[1] <= max(p[1], r[1])\n"
            "    o1, o2 = orient(a, b, c), orient(a, b, d)\n"
            "    o3, o4 = orient(c, d, a), orient(c, d, b)\n"
            "    if o1 != o2 and o3 != o4:\n"
            "        return True\n"
            "    if o1 == 0 and on_seg(a, c, b): return True\n"
            "    if o2 == 0 and on_seg(a, d, b): return True\n"
            "    if o3 == 0 and on_seg(c, a, d): return True\n"
            "    if o4 == 0 and on_seg(c, b, d): return True\n"
            "    return False\n"
        ),
    ),
    _mk_mad(
        "w3_mad_voronoi_delaunay_bowyer",
        "geometry",
        "hard",
        "Bowyer-Watson Incremental 2D Delaunay Triangulation",
        "Compute the Delaunay Triangulation of distinct 2D points `pts: list[tuple[float, float]]` using Bowyer-Watson incremental super-triangle insertion + exact `4x4` determinant `incircle` cavity carving, returning sorted index triangles `[(i, j, k)]`!",
        "delaunay_triangulate_2d",
        "O(N^2) incremental Bowyer-Watson cavity",
        ["geometry", "delaunay", "triangulation", "computational-geometry"],
        [
            "tris = delaunay_triangulate_2d([(0.0,0.0),(4.0,0.0),(4.0,4.0),(0.0,4.0),(2.0,1.5)]); assert len(tris) == 4 and all(len(t) == 3 for t in tris)",
            "assert delaunay_triangulate_2d([(0.0,0.0),(1.0,0.0),(0.0,1.0)]) == [(0, 1, 2)]",
            "assert delaunay_triangulate_2d([(0.0,0.0),(1.0,0.0)]) == []",
            "tris = delaunay_triangulate_2d([(0.0,0.0),(2.0,0.0),(2.0,2.0),(0.0,2.0)]); assert len(tris) == 2",
            "tris = delaunay_triangulate_2d([(0.0,0.0),(10.0,0.0),(5.0,8.0),(5.0,2.0)]); assert len(tris) == 3",
        ],
        (
            "1. Construct a massive bounding super-triangle encompassing all input points.\n"
            "2. Empty-circumcircle cavity invariant: for each inserted point `p`, identify every bad triangle whose circumcircle contains `p`, extract the polygonal boundary (directed edges appearing ONCE among bad triangles!), delete bad triangles, re-star the cavity from `p`, and strip triangles touching super-triangle vertices at exit!\n"
            "3. Ensure CCW triangle orientation before `incircle` check.\n"
            "4. Complexity: O(N^2) worst / O(N log N) expected time."
        ),
        (
            "from collections import Counter\n"
            "from typing import List, Tuple\n\n\n"
            "def delaunay_triangulate_2d(pts: List[Tuple[float, float]]) -> List[Tuple[int, int, int]]:\n"
            '    """Compute 2D Delaunay triangulation via Bowyer-Watson incremental insertion."""\n'
            "    n = len(pts)\n"
            "    if n < 3:\n"
            "        return []\n"
            "    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]\n"
            "    dx = max(xs) - min(xs); dy = max(ys) - min(ys); d = max(dx, dy, 1.0)\n"
            "    mx, my = (min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5\n"
            "    all_p = list(pts) + [(mx - 20 * d, my - d), (mx + 20 * d, my - d), (mx, my + 20 * d)]\n"
            "    def ccw(a: int, b: int, c: int) -> Tuple[int, int, int]:\n"
            "        ax, ay = all_p[a]; bx, by = all_p[b]; cx, cy = all_p[c]\n"
            "        return (a, c, b) if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) < 0 else (a, b, c)\n"
            "    def in_circ(tri: Tuple[int, int, int], p: int) -> bool:\n"
            "        a, b, c = tri\n"
            "        ax, ay = all_p[a][0] - all_p[p][0], all_p[a][1] - all_p[p][1]\n"
            "        bx, by = all_p[b][0] - all_p[p][0], all_p[b][1] - all_p[p][1]\n"
            "        cx, cy = all_p[c][0] - all_p[p][0], all_p[c][1] - all_p[p][1]\n"
            "        det = ((ax*ax + ay*ay) * (bx*cy - cx*by)\n"
            "             - (bx*bx + by*by) * (ax*cy - cx*ay)\n"
            "             + (cx*cx + cy*cy) * (ax*by - bx*ay))\n"
            "        return det > 1e-12\n"
            "    tris: List[Tuple[int, int, int]] = [ccw(n, n + 1, n + 2)]\n"
            "    for pi in range(n):\n"
            "        bad = [t for t in tris if in_circ(t, pi)]\n"
            "        edge_cnt: Counter = Counter()\n"
            "        for a, b, c in bad:\n"
            "            for e in ((a, b), (b, c), (c, a)):\n"
            "                edge_cnt[tuple(sorted(e))] += 1\n"
            "        bad_set = set(bad)\n"
            "        tris = [t for t in tris if t not in bad_set]\n"
            "        for (u, v), cnt in edge_cnt.items():\n"
            "            if cnt == 1: tris.append(ccw(u, v, pi))\n"
            "    res = [tuple(sorted(t)) for t in tris if max(t) < n]\n"
            "    res.sort()\n"
            "    return res  # type: ignore[return-value]\n"
        ),
    ),
    _mk_mad(
        "w3_mad_welzl_min_enclosing_disk",
        "geometry",
        "hard",
        "Smallest Enclosing Circle (`Minimum Covering Disk`) of 2D Points",
        "Find the minimum-radius Euclidean circle enclosing all 2D points `pts: list[tuple[float, float]]` using iterative Welzl incremental circle construction (`O(N)` expected with fixed deterministic shuffle!), returning `(cx, cy, radius)` rounded to 6 decimals.",
        "min_enclosing_circle",
        "O(N) expected Welzl randomized incremental",
        ["geometry", "welzl", "smallest-enclosing-disk"],
        [
            "cx, cy, r = min_enclosing_circle([(0.0,0.0),(2.0,0.0),(1.0,1.0),(1.0,-1.0)]); assert abs(cx - 1.0) < 1e-5 and abs(cy) < 1e-5 and abs(r - 1.0) < 1e-5",
            "assert min_enclosing_circle([(3.0, 4.0)]) == (3.0, 4.0, 0.0)",
            "assert min_enclosing_circle([]) == (0.0, 0.0, 0.0)",
            "cx, cy, r = min_enclosing_circle([(0.0,0.0),(6.0,0.0),(0.0,8.0)]); assert abs(cx - 3.0) < 1e-5 and abs(cy - 4.0) < 1e-5 and abs(r - 5.0) < 1e-5",
            "cx, cy, r = min_enclosing_circle([(0.0,0.0),(4.0,0.0)]); assert (cx, cy, r) == (2.0, 0.0, 2.0)",
        ],
        (
            "1. Shuffle points deterministically (`random.Random(42)`) to avoid adversarial quadratic orders.\n"
            "2. Three-boundary-point invariant: loop `i = 0..n-1`; whenever `p[i]` falls outside current circle `C`, restart `C = disk1(p[i])` sweeping `j < i` updating `disk2(p[i], p[j])` and `k < j` updating `circumcircle(p[i], p[j], p[k])` — an iterative version of Welzl's 3-deep recursion guaranteed `O(N)` expected without blowing Python recursion stack!\n"
            "3. Handle collinear 3-point circumcircle fallback cleanly.\n"
            "4. Complexity: O(N) expected time and O(N) space."
        ),
        (
            "import math\n"
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def min_enclosing_circle(pts: List[Tuple[float, float]]) -> Tuple[float, float, float]:\n"
            '    """Compute minimum enclosing circle (cx, cy, r) via iterative Welzl algorithm."""\n'
            "    if not pts:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    p = list(pts)\n"
            "    random.Random(42).shuffle(p)\n"
            "    def dist(a: Tuple[float, float], b: Tuple[float, float]) -> float:\n"
            "        return math.hypot(a[0] - b[0], a[1] - b[1])\n"
            "    def d2(a: Tuple[float, float], b: Tuple[float, float]) -> Tuple[float, float, float]:\n"
            "        return (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, dist(a, b) * 0.5\n"
            "    def d3(a: Tuple[float, float], b: Tuple[float, float], c: Tuple[float, float]) -> Tuple[float, float, float]:\n"
            "        ax, ay = b[0] - a[0], b[1] - a[1]; bx, by = c[0] - a[0], c[1] - a[1]\n"
            "        den = 2.0 * (ax * by - ay * bx)\n"
            "        if abs(den) < 1e-12:\n"
            "            cands = [d2(a, b), d2(b, c), d2(a, c)]\n"
            "            return max(cands, key=lambda t: t[2])\n"
            "        a2, b2 = ax * ax + ay * ay, bx * bx + by * by\n"
            "        ux = a[0] + (by * a2 - ay * b2) / den\n"
            "        uy = a[1] + (ax * b2 - bx * a2) / den\n"
            "        return ux, uy, dist((ux, uy), a)\n"
            "    cx, cy, r = p[0][0], p[0][1], 0.0\n"
            "    for i in range(1, len(p)):\n"
            "        if dist((cx, cy), p[i]) > r + 1e-9:\n"
            "            cx, cy, r = p[i][0], p[i][1], 0.0\n"
            "            for j in range(i):\n"
            "                if dist((cx, cy), p[j]) > r + 1e-9:\n"
            "                    cx, cy, r = d2(p[i], p[j])\n"
            "                    for k in range(j):\n"
            "                        if dist((cx, cy), p[k]) > r + 1e-9:\n"
            "                            cx, cy, r = d3(p[i], p[j], p[k])\n"
            "    return round(cx, 6), round(cy, 6), round(r, 6)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_johnsons_apsp",
        "graphs",
        "hard",
        "Johnson's `O(V E + V E log V)` Sparse All-Pairs Shortest Paths with Reweighting",
        "Compute All-Pairs Shortest Paths on a sparse directed graph `edges: list[tuple[u, v, w]]` (`0..n-1`) possibly containing negative edge weights via Johnson's super-source Bellman-Ford potential reweighting + `N` runs of Dijkstra, returning `(has_neg_cycle, dist_matrix_with_None_for_unreach)`.",
        "johnsons_apsp",
        "O(V*E + V*E log V) reweighted Dijkstra",
        ["graphs", "johnsons-algorithm", "apsp", "shortest-path"],
        [
            "neg, d = johnsons_apsp(3, [(0, 1, 2), (1, 2, -5), (0, 2, 0)]); assert not neg and d[0] == [0, 2, -3] and d[1] == [None, 0, -5]",
            "neg, d = johnsons_apsp(3, [(0, 1, 1), (1, 2, -2), (2, 0, -1)]); assert neg and d == []",
            "assert johnsons_apsp(0, []) == (False, [])",
            "neg, d = johnsons_apsp(2, []); assert not neg and d == [[0, None], [None, 0]]",
            "neg, d = johnsons_apsp(4, [(0,1,4),(0,2,2),(2,1,-3),(1,3,1)]); assert not neg and d[0] == [0, -1, 2, 0]",
        ],
        (
            "1. Run Bellman-Ford from virtual super-source `n` (zero-weight edges `n -> v` for `0..n-1`) to compute potentials `h[0..n-1]` and detect any negative cycle on pass `n+1`.\n"
            "2. Non-negative potential invariance: transform `w'(u, v) = w(u, v) + h[u] - h[v] >= 0` (preserving exact path difference telescopically!), run fast `O(E log V)` Dijkstra from every source `s`, and un-shift `d(s, t) = d'(s, t) - h[s] + h[t]`!\n"
            "3. Map unreachable targets to `None`.\n"
            "4. Complexity: O(V*E + V*E log V) time and O(V^2) output space."
        ),
        (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def johnsons_apsp(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Tuple[bool, List[List[Optional[int]]]]:\n"
            '    """Compute sparse APSP with negative weights via Johnsons reweighted Dijkstra."""\n'
            "    if n <= 0:\n"
            "        return False, []\n"
            "    h = [0] * n\n"
            "    for it in range(n):\n"
            "        upd = False\n"
            "        for u, v, w in edges:\n"
            "            if h[u] + w < h[v]:\n"
            "                h[v] = h[u] + w; upd = True\n"
            "                if it == n - 1: return True, []\n"
            "        if not upd: break\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w + h[u] - h[v]))\n"
            "    INF = 10 ** 18\n"
            "    mat: List[List[Optional[int]]] = []\n"
            "    for s in range(n):\n"
            "        dist = [INF] * n; dist[s] = 0; pq = [(0, s)]\n"
            "        while pq:\n"
            "            d, u = heapq.heappop(pq)\n"
            "            if d > dist[u]: continue\n"
            "            for v, nw in adj[u]:\n"
            "                if d + nw < dist[v]:\n"
            "                    dist[v] = d + nw; heapq.heappush(pq, (dist[v], v))\n"
            "        mat.append([None if dist[t] >= INF // 2 else dist[t] - h[s] + h[t] for t in range(n)])\n"
            "    return False, mat\n"
        ),
    ),
    _mk_mad(
        "w3_mad_floyd_warshall_min_cycle",
        "graphs",
        "medium",
        "Minimum Weight Simple Cycle in Undirected Positive-Weighted Graph (Floyd Trick)",
        "Find the minimum total weight simple cycle (`>= 3` vertices) in an undirected graph `edges: list[tuple[u, v, w]]` (`w > 0`) using the `O(V^3)` Floyd-Warshall intermediate-`k` triangle check `min_k (dist[i][j] + w[i][k] + w[k][j])`, returning `None` if acyclic!",
        "min_weighted_cycle_undirected",
        "O(V^3) Floyd-Warshall min-cycle invariant",
        ["graphs", "floyd-warshall", "minimum-cycle", "apsp"],
        [
            "assert min_weighted_cycle_undirected(4, [(0,1,1),(1,2,2),(2,0,4),(1,3,1),(3,2,1)]) == 4",
            "assert min_weighted_cycle_undirected(4, [(0,1,5),(1,2,6),(2,3,7)]) is None",
            "assert min_weighted_cycle_undirected(3, [(0,1,10),(1,2,10),(0,2,10)]) == 30",
            "assert min_weighted_cycle_undirected(2, [(0,1,5)]) is None",
            "assert min_weighted_cycle_undirected(0, []) is None",
        ],
        (
            "1. Initialize adjacency matrix `w[i][j]` (taking minimum parallel edge) and `dist[i][j] = w[i][j]`.\n"
            "2. Largest-vertex cycle splitting invariant: at outer Floyd step `k`, `dist[i][j]` uses ONLY intermediate nodes `< k`, so iterating `0 <= i < j < k` over `dist[i][j] + w[i][k] + w[k][j]` inspects every simple cycle cleanly with ZERO path-reusal overlap BEFORE relaxing `dist` through `k`!\n"
            "3. Return `None` if `ans == INF`.\n"
            "4. Complexity: O(V^3) time and O(V^2) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def min_weighted_cycle_undirected(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Optional[int]:\n"
            '    """Find minimum weight simple cycle in undirected weighted graph via Floyd trick."""\n'
            "    if n < 3:\n"
            "        return None\n"
            "    INF = 10 ** 15\n"
            "    w = [[INF] * n for _ in range(n)]\n"
            "    for i in range(n): w[i][i] = 0\n"
            "    for u, v, c in edges:\n"
            "        if u != v and c < w[u][v]: w[u][v] = w[v][u] = c\n"
            "    d = [row[:] for row in w]\n"
            "    ans = INF\n"
            "    for k in range(n):\n"
            "        for i in range(k):\n"
            "            for j in range(i + 1, k):\n"
            "                cand = d[i][j] + w[i][k] + w[k][j]\n"
            "                if cand < ans: ans = cand\n"
            "        for i in range(n):\n"
            "            if d[i][k] == INF: continue\n"
            "            for j in range(n):\n"
            "                if d[i][k] + d[k][j] < d[i][j]: d[i][j] = d[i][k] + d[k][j]\n"
            "    return None if ans >= INF // 2 else ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_stoer_wagner_min_cut",
        "graphs",
        "hard",
        "Stoer-Wagner `O(V^3)` Global Minimum Cut of Undirected Weighted Graph",
        "Find the global minimum edge-cut weight disconnecting an undirected non-negative-weighted graph (`0..n-1`) using Stoer-Wagner's Maximum Adjacency Search phase contraction without specifying source/sink, returning `(min_cut_weight, side_a_sorted)`.",
        "stoer_wagner_global_min_cut",
        "O(V^3) maximum adjacency phase contraction",
        ["graphs", "min-cut", "stoer-wagner", "network-reliability"],
        [
            "w, part = stoer_wagner_global_min_cut(4, [(0,1,2),(1,2,3),(2,3,4),(3,0,2),(0,2,2)]); assert w == 5 and part == [1]",
            "w, part = stoer_wagner_global_min_cut(3, [(0,1,5),(1,2,1)]); assert w == 1 and part == [2]",
            "assert stoer_wagner_global_min_cut(1, []) == (0, [])",
            "w, _ = stoer_wagner_global_min_cut(3, [(0,1,5)]); assert w == 0",
            "w, _ = stoer_wagner_global_min_cut(4, [(0,1,3),(1,2,3),(2,0,3),(2,3,1)]); assert w == 1",
        ],
        (
            "1. Track vertex contraction clusters `clusters[v]` and summed adjacency matrix `g[u][v]`.\n"
            "2. Minimum s-t cut theorem invariant: in each `Maximum Adjacency Ordering` phase adding the vertex with greatest weight to `A`, the final two vertices `(s, t)` MUST realize `cut_of_phase = degree_in_A(t)` as an exact global minimum `s-t` cut; contracting `s` and `t` recurses `n-1` phases to capture the global optimum!\n"
            "3. Handle disconnected graphs (`cut == 0`) cleanly.\n"
            "4. Complexity: O(V^3) time and O(V^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def stoer_wagner_global_min_cut(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Compute global minimum cut weight and partition via Stoer-Wagner."""\n'
            "    if n <= 1:\n"
            "        return 0, []\n"
            "    g = [[0] * n for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        if u != v: g[u][v] += w; g[v][u] += w\n"
            "    verts = list(range(n))\n"
            "    groups = [[i] for i in range(n)]\n"
            "    best_cut = 10 ** 18; best_part: List[int] = []\n"
            "    while len(verts) > 1:\n"
            "        added = [False] * n; w_to_a = [0] * n; prev = last = -1\n"
            "        for step in range(len(verts)):\n"
            "            sel = -1\n"
            "            for v in verts:\n"
            "                if not added[v] and (sel == -1 or w_to_a[v] > w_to_a[sel]):\n"
            "                    sel = v\n"
            "            added[sel] = True; prev, last = last, sel\n"
            "            for v in verts:\n"
            "                if not added[v]: w_to_a[v] += g[sel][v]\n"
            "        if w_to_a[last] < best_cut:\n"
            "            best_cut = w_to_a[last]; best_part = sorted(groups[last])\n"
            "        groups[prev].extend(groups[last])\n"
            "        for v in verts:\n"
            "            if v != prev and v != last:\n"
            "                g[prev][v] += g[last][v]; g[v][prev] += g[v][last]\n"
            "        verts.remove(last)\n"
            "    return best_cut, best_part\n"
        ),
    ),
    _mk_mad(
        "w3_mad_edmonds_karp_cut",
        "graphs",
        "hard",
        "Chu-Liu / Edmonds Minimum-Weight Directed Spanning Arborescence (`MDST`)",
        "Find the minimum total weight of a directed spanning tree rooted at `root` reaching all `0..n-1` nodes over directed edges `[(u, v, w)]` using Chu-Liu/Edmonds cycle contraction, returning `None` if any node is unreachable!",
        "chu_liu_edmonds_mdst",
        "O(V * E) recursive zero-cycle contraction",
        ["graphs", "arborescence", "chu-liu-edmonds", "mst"],
        [
            "assert chu_liu_edmonds_mdst(4, 0, [(0,1,10),(0,2,5),(1,2,2),(2,1,3),(2,3,4),(1,3,1)]) == 9",
            "assert chu_liu_edmonds_mdst(3, 0, [(0,1,4),(1,2,5)]) == 9",
            "assert chu_liu_edmonds_mdst(3, 0, [(0,1,2)]) is None",
            "assert chu_liu_edmonds_mdst(1, 0, []) == 0",
            "assert chu_liu_edmonds_mdst(3, 0, [(0,1,10),(0,2,10),(1,2,1),(2,1,1)]) == 11",
        ],
        (
            "1. For each node `v != root`, pick its minimum-weight incoming edge `(in_u[v], in_w[v])`; return `None` if any non-root has no incoming edge.\n"
            "2. Directed cycle contraction invariant: if selected incoming edges form no cycle, their weights sum to the exact optimum! Otherwise, collapse every cycle `C` into a super-vertex subtracting `in_w[v]` from every edge entering `C` (`w' = w - in_w[v]`) and add `sum(in_w)` recursively!\n"
            "3. Iterative implementation avoiding recursion depth limits.\n"
            "4. Complexity: O(V * E) time and O(V + E) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def chu_liu_edmonds_mdst(\n"
            "    n: int, root: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Optional[int]:\n"
            '    """Compute minimum weight directed spanning arborescence via Chu-Liu/Edmonds."""\n'
            "    if n <= 1:\n"
            "        return 0\n"
            "    cur_n = n; cur_r = root; cur_e = list(edges); ans = 0\n"
            "    INF = 10 ** 18\n"
            "    while True:\n"
            "        in_w = [INF] * cur_n; pre = [-1] * cur_n\n"
            "        for u, v, w in cur_e:\n"
            "            if u != v and v != cur_r and w < in_w[v]:\n"
            "                in_w[v] = w; pre[v] = u\n"
            "        for v in range(cur_n):\n"
            "            if v != cur_r and in_w[v] >= INF // 2: return None\n"
            "        in_w[cur_r] = 0; comp = [-1] * cur_n; vis = [-1] * cur_n; cnt = 0\n"
            "        for i in range(cur_n):\n"
            "            ans += in_w[i]; v = i\n"
            "            while vis[v] != i and comp[v] == -1 and v != cur_r:\n"
            "                vis[v] = i; v = pre[v]\n"
            "            if v != cur_r and comp[v] == -1:\n"
            "                u = pre[v]\n"
            "                while u != v: comp[u] = cnt; u = pre[u]\n"
            "                comp[v] = cnt; cnt += 1\n"
            "        if cnt == 0: break\n"
            "        for i in range(cur_n):\n"
            "            if comp[i] == -1: comp[i] = cnt; cnt += 1\n"
            "        nxt_e: List[Tuple[int, int, int]] = []\n"
            "        for u, v, w in cur_e:\n"
            "            cu, cv = comp[u], comp[v]\n"
            "            if cu != cv: nxt_e.append((cu, cv, w - in_w[v]))\n"
            "        cur_e = nxt_e; cur_r = comp[cur_r]; cur_n = cnt\n"
            "    return ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_gomory_hu_cut_tree",
        "graphs",
        "hard",
        "Gomory-Hu All-Pairs Minimum `s-t` Cut Equivalent Tree (`V-1` Max-Flows)",
        "Construct the Gomory-Hu Cut Tree over undirected capacitated graph `edges: list[tuple[u, v, cap]]` (`0..n-1`) using `n - 1` Dinic `s-t` max-flows, returning sorted edges `[(u, v, cut_cap)]` AND answering any `all_pairs_min_cut(u, v)` matrix!",
        "gomory_hu_tree_and_cuts",
        "O(V * MaxFlow) cut-tree construction",
        ["graphs", "gomory-hu", "max-flow", "min-cut"],
        [
            "te, mat = gomory_hu_tree_and_cuts(4, [(0,1,3),(1,2,2),(2,3,4),(3,0,1),(0,2,1)]); assert len(te) == 3 and mat[0][2] == 4 and mat[1][3] == 4",
            "assert gomory_hu_tree_and_cuts(2, [(0,1,7)]) == ([(0, 1, 7)], [[0, 7], [7, 0]])",
            "assert gomory_hu_tree_and_cuts(1, []) == ([], [[0]])",
            "te, mat = gomory_hu_tree_and_cuts(3, [(0,1,5),(1,2,2)]); assert mat[0][2] == 2 and mat[0][1] == 5",
            "te, mat = gomory_hu_tree_and_cuts(3, [(0,1,4)]); assert mat[0][2] == 0 and mat[0][1] == 4",
        ],
        (
            "1. Start star parent `p[i] = 0` for `i = 1..n-1`.\n"
            "2. Gusfield non-contraction cut-tree invariant: run Dinic max-flow from `i` to `p[i]`, find the reachable residual `S`-side via BFS, re-assign `p[j] = i` for all `j > i` sharing `p[j] == p[i]` inside `S`, AND if `p[p[i]]` lies inside `S` swap tree edge `(i, p[i])` cleanly so every tree path minimum equals exact `max_flow(u, v)`!\n"
            "3. Derive all-pairs min-cut matrix by DFS bottleneck over the `N-1` tree edges.\n"
            "4. Complexity: O(V * Dinic(V, E)) time and O(V^2) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def gomory_hu_tree_and_cuts(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Tuple[List[Tuple[int, int, int]], List[List[int]]]:\n"
            '    """Build Gomory-Hu cut tree and exact all-pairs s-t min-cut matrix."""\n'
            "    if n <= 0:\n"
            "        return [], []\n"
            "    if n == 1:\n"
            "        return [], [[0]]\n"
            "    def max_flow_cut(s: int, t: int) -> Tuple[int, List[bool]]:\n"
            "        g: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "        for u, v, c in edges:\n"
            "            if c <= 0 or u == v: continue\n"
            "            g[u].append([v, c, len(g[v])]); g[v].append([u, c, len(g[u]) - 1])\n"
            "        flow = 0\n"
            "        while True:\n"
            "            lvl = [-1] * n; lvl[s] = 0; q: Deque[int] = deque([s])\n"
            "            while q:\n"
            "                u = q.popleft()\n"
            "                for v, c, _ in g[u]:\n"
            "                    if c > 0 and lvl[v] == -1:\n"
            "                        lvl[v] = lvl[u] + 1; q.append(v)\n"
            "            if lvl[t] == -1: break\n"
            "            it = [0] * n\n"
            "            def dfs(u: int, pushed: int) -> int:\n"
            "                if pushed == 0 or u == t: return pushed\n"
            "                while it[u] < len(g[u]):\n"
            "                    v, c, rev = g[u][it[u]]\n"
            "                    if c > 0 and lvl[v] == lvl[u] + 1:\n"
            "                        tr = dfs(v, min(pushed, c))\n"
            "                        if tr > 0:\n"
            "                            g[u][it[u]][1] -= tr; g[v][rev][1] += tr; return tr\n"
            "                    it[u] += 1\n"
            "                return 0\n"
            "            while True:\n"
            "                p = dfs(s, 10 ** 18)\n"
            "                if p == 0: break\n"
            "                flow += p\n"
            "        reach = [False] * n; reach[s] = True; q = deque([s])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v, c, _ in g[u]:\n"
            "                if c > 0 and not reach[v]: reach[v] = True; q.append(v)\n"
            "        return flow, reach\n"
            "    par = [0] * n; wt = [0] * n\n"
            "    for i in range(1, n):\n"
            "        f, reach = max_flow_cut(i, par[i])\n"
            "        wt[i] = f\n"
            "        for j in range(i + 1, n):\n"
            "            if reach[j] and par[j] == par[i]: par[j] = i\n"
            "        if par[i] > 0 and reach[par[par[i]]]:\n"
            "            p = par[i]\n"
            "            wt[i], wt[p] = wt[p], wt[i]\n"
            "            par[i], par[p] = par[p], i\n"
            "    te = sorted((min(i, par[i]), max(i, par[i]), wt[i]) for i in range(1, n))\n"
            "    tadj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, c in te: tadj[u].append((v, c)); tadj[v].append((u, c))\n"
            "    mat = [[0] * n for _ in range(n)]\n"
            "    for s in range(n):\n"
            "        stk = [(s, -1, 10 ** 18)]\n"
            "        while stk:\n"
            "            u, pr, mn = stk.pop()\n"
            "            if u != s: mat[s][u] = mn\n"
            "            for v, c in tadj[u]:\n"
            "                if v != pr: stk.append((v, u, min(mn, c)))\n"
            "    return te, mat\n"
        ),
    ),
    _mk_mad(
        "w3_mad_tarjan_scc_2sat_condensation",
        "graphs",
        "medium",
        "Tarjan Iterative Strongly Connected Components (`SCC`) & Maximum Weight DAG Walk",
        "Given vertex weights `weights: list[int]` and directed edges `edges: list[tuple[u, v]]`, decompose the graph into Strongly Connected Components using iterative Tarjan/Kosaraju, condense cycles into a DAG summing component weights, and return `(num_sccs, max_reachable_weight_sum)`!",
        "condensation_dag_max_weight",
        "O(V + E) Kosaraju SCC + DAG DP",
        ["graphs", "scc", "kosaraju", "condensation-dag"],
        [
            "assert condensation_dag_max_weight([3, 4, 5, 2], [(0,1),(1,0),(1,2),(2,3)]) == (3, 14)",
            "assert condensation_dag_max_weight([10, 20, 5], [(0, 1), (0, 2)]) == (3, 30)",
            "assert condensation_dag_max_weight([], []) == (0, 0)",
            "assert condensation_dag_max_weight([7], [(0, 0)]) == (1, 7)",
            "assert condensation_dag_max_weight([1, 2, 3], [(0,1),(1,2),(2,0)]) == (1, 6)",
        ],
        (
            "1. Compute finishing-time postorder iteratively via Kosaraju pass 1 (avoiding Python recursion limit on long chains!).\n"
            "2. Reverse-graph condensation invariant: pass 2 assigns each SCC an integer ID `0..K-1` in natural topological order, summing vertex weights `comp_w[cid]` cleanly without intra-SCC self-loops before running linear DAG DP `dp[c] = comp_w[c] + max(dp[prev])`!\n"
            "3. Handle disconnected components and self-loops.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def condensation_dag_max_weight(\n"
            "    weights: List[int], edges: List[Tuple[int, int]]\n"
            ") -> Tuple[int, int]:\n"
            '    """Collapse SCCs via iterative Kosaraju and find max-weight path in condensation DAG."""\n'
            "    n = len(weights)\n"
            "    if n == 0:\n"
            "        return 0, 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    radj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v); radj[v].append(u)\n"
            "    vis = [False] * n; order: List[int] = []\n"
            "    for s in range(n):\n"
            "        if vis[s]: continue\n"
            "        stk = [(s, 0)]\n"
            "        while stk:\n"
            "            u, idx = stk.pop()\n"
            "            if idx == 0:\n"
            "                if vis[u]: continue\n"
            "                vis[u] = True\n"
            "            if idx < len(adj[u]):\n"
            "                stk.append((u, idx + 1))\n"
            "                v = adj[u][idx]\n"
            "                if not vis[v]: stk.append((v, 0))\n"
            "            else:\n"
            "                order.append(u)\n"
            "    comp = [-1] * n; comp_w: List[int] = []; cid = 0\n"
            "    for s in reversed(order):\n"
            "        if comp[s] != -1: continue\n"
            "        comp[s] = cid; wsum = 0; q = [s]\n"
            "        while q:\n"
            "            u = q.pop(); wsum += weights[u]\n"
            "            for v in radj[u]:\n"
            "                if comp[v] == -1: comp[v] = cid; q.append(v)\n"
            "        comp_w.append(wsum); cid += 1\n"
            "    dag: List[set] = [set() for _ in range(cid)]\n"
            "    for u, v in edges:\n"
            "        cu, cv = comp[u], comp[v]\n"
            "        if cu != cv: dag[cu].add(cv)\n"
            "    dp = list(comp_w)\n"
            "    for cu in range(cid):\n"
            "        for cv in dag[cu]:\n"
            "            if dp[cu] + comp_w[cv] > dp[cv]: dp[cv] = dp[cu] + comp_w[cv]\n"
            "    return cid, max(dp)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_kruskal_mst_second_best",
        "graphs",
        "hard",
        "Strictly Second-Best Minimum Spanning Tree via Binary Lifting Path-Max Swaps",
        "Compute the MST weight AND strictly second-best spanning tree weight (`weight > mst_weight`) in undirected weighted graph `edges: list[tuple[u, v, w]]`, using binary-lifting `(max1, max2)` strictly smaller path edges on every non-MST chord `(u, v, w)`, returning `(mst_w, second_best_or_None)`.",
        "mst_and_strict_second_best",
        "O(E log E + E log V) Kruskal + binary lifting",
        ["graphs", "mst", "second-best-mst", "binary-lifting"],
        [
            "assert mst_and_strict_second_best(4, [(0,1,1),(1,2,2),(2,3,3),(0,2,2),(1,3,4)]) == (6, 7)",
            "assert mst_and_strict_second_best(3, [(0,1,1),(1,2,2)]) == (3, None)",
            "assert mst_and_strict_second_best(3, [(0,1,1),(1,2,2),(0,2,2)]) == (3, 4)",
            "assert mst_and_strict_second_best(2, [(0,1,5)]) == (5, None)",
            "assert mst_and_strict_second_best(3, [(0,1,1)]) == (None, None)",
        ],
        (
            "1. Build MST via Kruskal storing unused chord edges.\n"
            "2. Strict cycle-swap `(max1, max2)` invariant: swapping a chord `w` into the unique MST tree path `(u, v)` deletes the largest MST edge `m1 < w` (or second-largest `m2 < w` when `m1 == w`!), preserving connectivity while guaranteeing strictly larger total tree weight!\n"
            "3. Precompute `up[k][v]`, `m1[k][v]`, `m2[k][v]` over `log2(N)` jumps.\n"
            "4. Complexity: O(E log E + (V + E) log V) time and O(V log V) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def mst_and_strict_second_best(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Tuple[Optional[int], Optional[int]]:\n"
            '    """Find MST and strictly second-best spanning tree weights via binary lifting."""\n'
            "    if n <= 1:\n"
            "        return (0, None) if n == 1 else (None, None)\n"
            "    par = list(range(n)); sz = [1] * n\n"
            "    def find(x: int) -> int:\n"
            "        while par[x] != x: par[x] = par[par[x]]; x = par[x]\n"
            "        return x\n"
            "    sorted_e = sorted(edges, key=lambda x: x[2])\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    unused: List[Tuple[int, int, int]] = []\n"
            "    mst_w = 0; used = 0\n"
            "    for u, v, w in sorted_e:\n"
            "        ru, rv = find(u), find(v)\n"
            "        if ru != rv:\n"
            "            if sz[ru] < sz[rv]: ru, rv = rv, ru\n"
            "            par[rv] = ru; sz[ru] += sz[rv]; mst_w += w; used += 1\n"
            "            adj[u].append((v, w)); adj[v].append((u, w))\n"
            "        else:\n"
            "            unused.append((u, v, w))\n"
            "    if used != n - 1:\n"
            "        return None, None\n"
            "    LOG = max(1, n.bit_length())\n"
            "    up = [[-1] * n for _ in range(LOG)]\n"
            "    mx1 = [[-1] * n for _ in range(LOG)]\n"
            "    mx2 = [[-1] * n for _ in range(LOG)]\n"
            "    dep = [0] * n; stk = [(0, -1)]\n"
            "    while stk:\n"
            "        u, p = stk.pop()\n"
            "        for v, w in adj[u]:\n"
            "            if v != p: up[0][v] = u; mx1[0][v] = w; dep[v] = dep[u] + 1; stk.append((v, u))\n"
            "    def comb(a1: int, a2: int, b1: int, b2: int) -> Tuple[int, int]:\n"
            "        m1 = max(a1, b1); m2 = -1\n"
            "        for x in (a1, a2, b1, b2):\n"
            "            if x < m1 and x > m2: m2 = x\n"
            "        return m1, m2\n"
            "    for k in range(1, LOG):\n"
            "        for v in range(n):\n"
            "            p = up[k - 1][v]\n"
            "            if p != -1:\n"
            "                up[k][v] = up[k - 1][p]\n"
            "                mx1[k][v], mx2[k][v] = comb(mx1[k - 1][v], mx2[k - 1][v], mx1[k - 1][p], mx2[k - 1][p])\n"
            "    best2 = 10 ** 18\n"
            "    for u, v, w in unused:\n"
            "        a, b = u, v; m1 = m2 = -1\n"
            "        if dep[a] < dep[b]: a, b = b, a\n"
            "        diff = dep[a] - dep[b]\n"
            "        for k in range(LOG):\n"
            "            if (diff >> k) & 1: m1, m2 = comb(m1, m2, mx1[k][a], mx2[k][a]); a = up[k][a]\n"
            "        if a != b:\n"
            "            for k in range(LOG - 1, -1, -1):\n"
            "                if up[k][a] != up[k][b]:\n"
            "                    m1, m2 = comb(m1, m2, mx1[k][a], mx2[k][a])\n"
            "                    m1, m2 = comb(m1, m2, mx1[k][b], mx2[k][b])\n"
            "                    a, b = up[k][a], up[k][b]\n"
            "            m1, m2 = comb(m1, m2, mx1[0][a], mx2[0][a])\n"
            "            m1, m2 = comb(m1, m2, mx1[0][b], mx2[0][b])\n"
            "        if m1 != -1 and m1 < w: best2 = min(best2, mst_w + w - m1)\n"
            "        elif m2 != -1 and m2 < w: best2 = min(best2, mst_w + w - m2)\n"
            "    return mst_w, (None if best2 >= 10 ** 17 else best2)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_bellman_ford_spfa_neg_cycle",
        "graphs",
        "medium",
        "Bellman-Ford Explicit Negative-Weight Cycle Vertex Extractor",
        "Detect whether directed weighted graph `edges: list[tuple[u, v, w]]` (`0..n-1`) contains ANY negative-weight cycle (`sum w < 0`), and extract an exact ordered cycle `[v_0, v_1, ..., v_0]` (normalized starting at minimum node ID or `[]` if none)!",
        "find_negative_cycle",
        "O(V * E) Bellman-Ford parent unwind",
        ["graphs", "bellman-ford", "negative-cycle", "arbitrage"],
        [
            "cyc = find_negative_cycle(4, [(0,1,1),(1,2,-2),(2,3,-1),(3,1,1)]); assert cyc[0] == cyc[-1] and set(cyc[:-1]) == {1, 2, 3}",
            "assert find_negative_cycle(3, [(0,1,2),(1,2,3),(2,0,-4)]) == []",
            "assert find_negative_cycle(2, [(0,0,-1)]) == [0, 0]",
            "assert find_negative_cycle(0, []) == []",
            "cyc = find_negative_cycle(3, [(0,1,5),(1,2,-3),(2,1,2)]); assert cyc == [1, 2, 1]",
        ],
        (
            "1. Initialize `dist = [0] * n` (all zero so EVERY component is checked simultaneously without an arbitrary source!) and run `n` relaxation passes.\n"
            "2. N-step predecessor trace invariant: any vertex `x` relaxed on the `N`-th iteration MUST lie on or downstream of a negative cycle; walking `parent` backward `n` times lands strictly inside the cycle, and tracing until repeating extracts exact cycle `[start..start]`!\n"
            "3. Rotate cycle starting at its minimum vertex.\n"
            "4. Complexity: O(V * E) time and O(V) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_negative_cycle(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> List[int]:\n"
            '    """Detect and extract an explicit directed negative-weight cycle if one exists."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    dist = [0] * n; par = [-1] * n; x = -1\n"
            "    for _ in range(n):\n"
            "        x = -1\n"
            "        for u, v, w in edges:\n"
            "            if dist[u] + w < dist[v]:\n"
            "                dist[v] = dist[u] + w; par[v] = u; x = v\n"
            "        if x == -1: return []\n"
            "    for _ in range(n): x = par[x]\n"
            "    cyc: List[int] = []; cur = x\n"
            "    while True:\n"
            "        cyc.append(cur)\n"
            "        if cur == x and len(cyc) > 1: break\n"
            "        cur = par[cur]\n"
            "    cyc.reverse()\n"
            "    core = cyc[:-1]; mi = core.index(min(core))\n"
            "    rot = core[mi:] + core[:mi]\n"
            "    return rot + [rot[0]]\n"
        ),
    ),
    _mk_mad(
        "w3_mad_a_star_grid_heuristic",
        "graphs",
        "easy",
        "4-Way Weighted Grid `A*` Shortest Path with Admissible Manhattan Heuristic",
        "Find a shortest path from `start` to `goal` on a positive-cost grid `grid[r][c]` (`-1` = blocked wall, `>0` = entry cost of cell `(r, c)`) using `A*` with admissible heuristic `min_cell * |dr| + |dc|`, returning `(min_cost_or_-1, path_coords, expanded_nodes)`.",
        "astar_weighted_grid",
        "O(R*C log(R*C)) admissible A* search",
        ["graphs", "a-star", "pathfinding", "heuristic"],
        [
            "c, path, exp = astar_weighted_grid([[1,1,1],[1,-1,1],[1,1,1]], (0,0), (2,2)); assert c == 4 and path[0] == (0,0) and path[-1] == (2,2)",
            "c, path, _ = astar_weighted_grid([[1,-1],[-1,1]], (0,0), (1,1)); assert c == -1 and path == []",
            "c, path, _ = astar_weighted_grid([[5]], (0,0), (0,0)); assert c == 0 and path == [(0,0)]",
            "c, path, _ = astar_weighted_grid([[1,9,1],[1,1,1]], (0,0), (0,2)); assert c == 4 and (0,1) not in path",
            "assert astar_weighted_grid([], (0,0), (0,0)) == (-1, [], 0)",
        ],
        (
            "1. Compute global `min_cost = min(cell > 0)` so `h(r, c) = min_cost * (|r - gr| + |c - gc|)` stays strictly admissible and consistent.\n"
            "2. Admissible optimality invariant: consistent `h` ensures the FIRST time `goal` pops from the `(f = g + h, g, r, c)` min-heap, `g` is globally optimal!\n"
            "3. Track `expanded` count and reconstruct parent path.\n"
            "4. Complexity: O(R*C log(R*C)) time and O(R*C) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def astar_weighted_grid(\n"
            "    grid: List[List[int]], start: Tuple[int, int], goal: Tuple[int, int]\n"
            ") -> Tuple[int, List[Tuple[int, int]], int]:\n"
            '    """Find shortest path in positive-cost grid using admissible A* search."""\n'
            "    if not grid or not grid[0]:\n"
            "        return -1, [], 0\n"
            "    R, C = len(grid), len(grid[0])\n"
            "    sr, sc = start; gr, gc = goal\n"
            "    if grid[sr][sc] < 0 or grid[gr][gc] < 0:\n"
            "        return -1, [], 0\n"
            "    mc = min((v for row in grid for v in row if v > 0), default=1)\n"
            "    def h(r: int, c: int) -> int: return mc * (abs(r - gr) + abs(c - gc))\n"
            "    dist: Dict[Tuple[int, int], int] = {start: 0}\n"
            "    par: Dict[Tuple[int, int], Tuple[int, int]] = {}\n"
            "    pq: List[Tuple[int, int, int, int]] = [(h(sr, sc), 0, sr, sc)]\n"
            "    closed = set(); expanded = 0\n"
            "    while pq:\n"
            "        _, g, r, c = heapq.heappop(pq)\n"
            "        if (r, c) in closed: continue\n"
            "        closed.add((r, c)); expanded += 1\n"
            "        if (r, c) == goal:\n"
            "            path = [(r, c)]\n"
            "            while path[-1] in par: path.append(par[path[-1]])\n"
            "            path.reverse()\n"
            "            return g, path, expanded\n"
            "        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] > 0:\n"
            "                ng = g + grid[nr][nc]\n"
            "                if ng < dist.get((nr, nc), 10 ** 18):\n"
            "                    dist[(nr, nc)] = ng; par[(nr, nc)] = (r, c)\n"
            "                    heapq.heappush(pq, (ng + h(nr, nc), ng, nr, nc))\n"
            "    return -1, [], expanded\n"
        ),
    ),
    _mk_mad(
        "w3_mad_bidirectional_bfs_ladder",
        "graphs",
        "medium",
        "Meet-in-the-Middle Bidirectional BFS Shortest Word Ladder Length",
        "Compute the shortest single-character transformation chain length from `begin_word` to `end_word` through `word_list` (`end_word` must be in `word_list`) using Bidirectional BFS expanding whichever frontier is smaller!",
        "bidirectional_word_ladder",
        "O(N * L * 26 / sqrt(b)) meet-in-the-middle BFS",
        ["graphs", "bidirectional-bfs", "word-ladder", "search"],
        [
            "assert bidirectional_word_ladder('hit', 'cog', ['hot','dot','dog','lot','log','cog']) == 5",
            "assert bidirectional_word_ladder('hit', 'cog', ['hot','dot','dog','lot','log']) == 0",
            "assert bidirectional_word_ladder('a', 'c', ['a','b','c']) == 2",
            "assert bidirectional_word_ladder('same', 'same', ['same']) == 1",
            "assert bidirectional_word_ladder('abc', 'xyz', []) == 0",
        ],
        (
            "1. Reject immediately if `end_word not in word_set` (returning `1` if `begin == end` else `0`).\n"
            "2. Smaller-frontier meet invariant: alternate expanding whichever of `front_q` or `back_q` has fewer elements, building wildcards (`h*t`) or iterating `26` letters per slot so search volume drops from `O(b^D)` to `O(b^(D/2))`!\n"
            "3. Return total path node count `steps + 1` on first frontier intersection.\n"
            "4. Complexity: O(N * L^2) time and O(N * L) space."
        ),
        (
            "from typing import List, Set\n\n\n"
            "def bidirectional_word_ladder(\n"
            "    begin_word: str, end_word: str, word_list: List[str]\n"
            ") -> int:\n"
            '    """Find shortest word-ladder transformation length via Bidirectional BFS."""\n'
            "    if begin_word == end_word:\n"
            "        return 1\n"
            "    words: Set[str] = set(word_list)\n"
            "    if end_word not in words:\n"
            "        return 0\n"
            "    q1: Set[str] = {begin_word}; q2: Set[str] = {end_word}\n"
            "    vis: Set[str] = {begin_word, end_word}\n"
            "    steps = 1; alpha = 'abcdefghijklmnopqrstuvwxyz'\n"
            "    while q1 and q2:\n"
            "        if len(q1) > len(q2): q1, q2 = q2, q1\n"
            "        nxt: Set[str] = set()\n"
            "        for w in q1:\n"
            "            for i in range(len(w)):\n"
            "                pref, suff = w[:i], w[i + 1:]\n"
            "                for ch in alpha:\n"
            "                    if ch == w[i]: continue\n"
            "                    cand = pref + ch + suff\n"
            "                    if cand in q2: return steps + 1\n"
            "                    if cand in words and cand not in vis:\n"
            "                        vis.add(cand); nxt.add(cand)\n"
            "        q1 = nxt; steps += 1\n"
            "    return 0\n"
        ),
    ),
    _mk_mad(
        "w3_mad_zero_one_bfs_deque",
        "graphs",
        "easy",
        "`0-1` BFS via Double-Ended Queue (`O(V + E)`) for Binary-Cost Edges",
        "Compute shortest path distances from `source` to all `0..n-1` vertices in a directed graph whose edges have weight strictly in `{0, 1}` using `collections.deque` (push `0`-edges to front, `1`-edges to back), returning `dist` (`-1` if unreachable).",
        "zero_one_bfs",
        "O(V + E) linear 0-1 deque shortest paths",
        ["graphs", "0-1-bfs", "deque", "shortest-path"],
        [
            "assert zero_one_bfs(5, [(0,1,1),(0,2,0),(2,3,0),(3,1,0),(1,4,1)], 0) == [0, 0, 0, 0, 1]",
            "assert zero_one_bfs(3, [(0,1,1)], 0) == [0, 1, -1]",
            "assert zero_one_bfs(1, [], 0) == [0]",
            "assert zero_one_bfs(0, [], 0) == []",
            "assert zero_one_bfs(4, [(0,1,1),(1,2,1),(2,3,0),(0,3,1)], 0) == [0, 1, 2, 1]",
        ],
        (
            "1. Initialize `dist = [INF] * n` with `dist[source] = 0` and `deque([source])`.\n"
            "2. Two-tier monotonic deque invariant: at every step the deque contains distances `[d, ..., d, d+1, ..., d+1]`, so relaxing a `0`-weight edge pushes to `appendleft` (`dist = d`) and a `1`-weight edge pushes to `append` (`dist = d+1`), eliminating Dijkstra's `log V` heap completely!\n"
            "3. Convert unreachable `INF` to `-1`.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def zero_one_bfs(\n"
            "    n: int, edges: List[Tuple[int, int, int]], source: int\n"
            ") -> List[int]:\n"
            '    """Compute shortest path distances for {0, 1}-weighted graph via 0-1 BFS."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "    INF = 10 ** 18\n"
            "    dist = [INF] * n; dist[source] = 0\n"
            "    dq: Deque[int] = deque([source])\n"
            "    while dq:\n"
            "        u = dq.popleft()\n"
            "        for v, w in adj[u]:\n"
            "            if dist[u] + w < dist[v]:\n"
            "                dist[v] = dist[u] + w\n"
            "                if w == 0: dq.appendleft(v)\n"
            "                else: dq.append(v)\n"
            "    return [-1 if d >= INF // 2 else d for d in dist]\n"
        ),
    ),
    _mk_mad(
        "w3_mad_dial_bucket_dijkstra",
        "graphs",
        "medium",
        "Dial's `O(V * C + E)` Bucket-Queue Dijkstra for Small Integer Weights",
        "Compute shortest paths from `source` across `0..n-1` with small non-negative integer edge weights `0 <= w <= max_w` using Dial's circular `(max_w + 1)`-bucket array instead of a binary heap, returning `[-1]` for unreachable nodes.",
        "dial_bucket_shortest_paths",
        "O(V * max_w + E) bucket queue scan",
        ["graphs", "dials-algorithm", "shortest-path", "bucket-queue"],
        [
            "assert dial_bucket_shortest_paths(4, [(0,1,4),(0,2,1),(2,1,2),(1,3,3),(2,3,8)], 0, 8) == [0, 3, 1, 6]",
            "assert dial_bucket_shortest_paths(3, [(0,1,2)], 0, 5) == [0, 2, -1]",
            "assert dial_bucket_shortest_paths(0, [], 0, 1) == []",
            "assert dial_bucket_shortest_paths(3, [(0,1,0),(1,2,0)], 0, 2) == [0, 0, 0]",
            "assert dial_bucket_shortest_paths(1, [], 0, 3) == [0]",
        ],
        (
            "1. Allocate `B = n * max_w` or circular `(max_w + 1)` bucket lists tracking current total relaxed nodes.\n"
            "2. Monotonic bucket-ring invariant: because every relaxed child has distance `<= d + max_w`, wrapping bucket index `d % (max_w + 1)` advances pointer `idx` forward monotonically across active buckets without ever revisiting stale nodes via stale-skip check `if cur_d > dist[u]`!\n"
            "3. Handle `0`-weight edges cleanly within current bucket.\n"
            "4. Complexity: O(V * max_w + E) time and O(V + max_w) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def dial_bucket_shortest_paths(\n"
            "    n: int, edges: List[Tuple[int, int, int]], source: int, max_w: int\n"
            ") -> List[int]:\n"
            '    """Compute shortest paths with weights in [0, max_w] via Dials bucket queue."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "    W = max(1, max_w + 1)\n"
            "    INF = 10 ** 18; dist = [INF] * n; dist[source] = 0\n"
            "    buckets: List[List[int]] = [[] for _ in range(W)]\n"
            "    buckets[0].append(source)\n"
            "    d = 0; empty_streak = 0\n"
            "    while empty_streak < W:\n"
            "        b = buckets[d % W]\n"
            "        if not b:\n"
            "            d += 1; empty_streak += 1; continue\n"
            "        empty_streak = 0\n"
            "        u = b.pop()\n"
            "        if d > dist[u]: continue\n"
            "        for v, w in adj[u]:\n"
            "            nd = d + w\n"
            "            if nd < dist[v]:\n"
            "                dist[v] = nd\n"
            "                buckets[nd % W].append(v)\n"
            "    return [-1 if x >= INF // 2 else x for x in dist]\n"
        ),
    ),
    _mk_mad(
        "w3_mad_kth_shortest_yen_paths",
        "graphs",
        "hard",
        "Yen's `K` Shortest Loopless Simple Paths (`s -> t`)",
        "Find up to `k` shortest LOOPLESS simple paths from `src` to `dst` in directed non-negative graph `edges: list[tuple[u, v, w]]` using Yen's spur-node deviation algorithm, returning `[(total_cost, path_nodes)]` sorted by `(cost, path)`.",
        "yen_k_shortest_paths",
        "O(K * V * (E + V log V)) spur-deviation search",
        ["graphs", "yens-algorithm", "k-shortest-paths", "routing"],
        [
            "res = yen_k_shortest_paths(4, [(0,1,1),(1,3,2),(0,2,2),(2,3,2),(1,2,1)], 0, 3, 3); assert res == [(3, [0,1,3]), (4, [0,1,2,3]), (4, [0,2,3])]",
            "assert yen_k_shortest_paths(3, [(0,1,1)], 0, 2, 2) == []",
            "assert yen_k_shortest_paths(2, [(0,1,5)], 0, 1, 3) == [(5, [0, 1])]",
            "assert yen_k_shortest_paths(3, [(0,1,1),(1,0,1),(1,2,2)], 0, 2, 5) == [(3, [0, 1, 2])]",
            "assert yen_k_shortest_paths(1, [], 0, 0, 1) == [(0, [0])]",
        ],
        (
            "1. Compute the initial shortest path `A[0]` via Dijkstra.\n"
            "2. Loopless spur-deviation invariant: to find `A[k]` from `A[k-1]`, branch at every spur node `A[k-1][i]`, ban the shared root-path vertices from entering `spur_path` AND ban the immediate outgoing edge `(spur_node, prev[i+1])` used by any previous `A[j]` sharing the identical root prefix, then push `root + spur` to min-heap `B`!\n"
            "3. Deduplicate candidate paths in `B`.\n"
            "4. Complexity: O(K * N * (E + N log N)) time and O(K * N) space."
        ),
        (
            "import heapq\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def yen_k_shortest_paths(\n"
            "    n: int, edges: List[Tuple[int, int, int]], src: int, dst: int, k: int\n"
            ") -> List[Tuple[int, List[int]]]:\n"
            '    """Find up to k shortest loopless simple paths from src to dst via Yens algorithm."""\n'
            "    if n <= 0 or k <= 0:\n"
            "        return []\n"
            "    if src == dst:\n"
            "        return [(0, [src])]\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "    def dijkstra(s: int, t: int, ban_v: Set[int], ban_e: Set[Tuple[int, int]]) -> Optional[Tuple[int, List[int]]]:\n"
            "        INF = 10 ** 18; dist = [INF] * n; par = [-1] * n\n"
            "        if s in ban_v: return None\n"
            "        dist[s] = 0; pq: List[Tuple[int, Tuple[int, ...], int]] = [(0, (s,), s)]\n"
            "        while pq:\n"
            "            d, path_t, u = heapq.heappop(pq)\n"
            "            if d > dist[u]: continue\n"
            "            if u == t: return d, list(path_t)\n"
            "            for v, w in adj[u]:\n"
            "                if v in ban_v or (u, v) in ban_e: continue\n"
            "                nd = d + w\n"
            "                if nd < dist[v]:\n"
            "                    dist[v] = nd; par[v] = u\n"
            "                    heapq.heappush(pq, (nd, path_t + (v,), v))\n"
            "        return None\n"
            "    first = dijkstra(src, dst, set(), set())\n"
            "    if first is None: return []\n"
            "    ew: Dict[Tuple[int, int], int] = {}\n"
            "    for u, v, w in edges:\n"
            "        ew[(u, v)] = min(ew.get((u, v), 10 ** 18), w)\n"
            "    A: List[Tuple[int, List[int]]] = [first]\n"
            "    B: List[Tuple[int, List[int]]] = []\n"
            "    seen_paths: Set[Tuple[int, ...]] = {tuple(first[1])}\n"
            "    for _ in range(1, k):\n"
            "        prev = A[-1][1]\n"
            "        for i in range(len(prev) - 1):\n"
            "            spur = prev[i]; root = prev[:i + 1]\n"
            "            ban_v = set(root[:-1]); ban_e: Set[Tuple[int, int]] = set()\n"
            "            for _, p in A:\n"
            "                if len(p) > i and p[:i + 1] == root: ban_e.add((p[i], p[i + 1]))\n"
            "            sp = dijkstra(spur, dst, ban_v, ban_e)\n"
            "            if sp is not None:\n"
            "                tot_p = root[:-1] + sp[1]\n"
            "                if tuple(tot_p) not in seen_paths:\n"
            "                    root_cost = sum(ew[(root[j], root[j + 1])] for j in range(len(root) - 1))\n"
            "                    heapq.heappush(B, (root_cost + sp[0], tot_p))\n"
            "                    seen_paths.add(tuple(tot_p))\n"
            "        if not B: break\n"
            "        A.append(heapq.heappop(B))\n"
            "    return A\n"
        ),
    ),
    _mk_mad(
        "w3_mad_bron_kerbosch_cliques",
        "graphs",
        "medium",
        "Bron-Kerbosch Maximal Cliques Enumeration with Tomita Pivoting",
        "Enumerate ALL maximal cliques (sorted vertex tuples) in an undirected graph `0..n-1` using Bron-Kerbosch with Tomita pivot selection (`u in P | X` maximizing `|N(u) & P|`) to prune redundant branches, returning sorted list of cliques.",
        "bron_kerbosch_maximal_cliques",
        "O(3^(N/3)) Moon-Moser worst-case optimal",
        ["graphs", "bron-kerbosch", "maximal-cliques", "combinatorics"],
        [
            "assert bron_kerbosch_maximal_cliques(5, [(0,1),(1,2),(2,0),(1,3),(3,4)]) == [(0,1,2), (1,3), (3,4)]",
            "assert bron_kerbosch_maximal_cliques(3, [(0,1),(1,2),(0,2)]) == [(0,1,2)]",
            "assert bron_kerbosch_maximal_cliques(3, []) == [(0,), (1,), (2,)]",
            "assert bron_kerbosch_maximal_cliques(0, []) == []",
            "assert bron_kerbosch_maximal_cliques(4, [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]) == [(0,1,2,3)]",
        ],
        (
            "1. Represent neighborhood sets `adj[v]` cleanly as Python bitmasks or sets.\n"
            "2. Tomita pivot pruning invariant: every maximal clique MUST contain either pivot `u` or at least one vertex `v` NOT adjacent to `u`, so branching ONLY on `P - N(u)` avoids wasting recursion inside dense clusters!\n"
            "3. Record `tuple(sorted(R))` whenever `P == empty and X == empty`.\n"
            "4. Complexity: O(3^(N/3)) optimal maximal-clique time."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def bron_kerbosch_maximal_cliques(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> List[Tuple[int, ...]]:\n"
            '    """Enumerate all maximal cliques using Bron-Kerbosch with Tomita pivoting."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[Set[int]] = [set() for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        if u != v: adj[u].add(v); adj[v].add(u)\n"
            "    out: List[Tuple[int, ...]] = []\n"
            "    def bk(R: Set[int], P: Set[int], X: Set[int]) -> None:\n"
            "        if not P and not X:\n"
            "            out.append(tuple(sorted(R))); return\n"
            "        ux = P | X\n"
            "        pivot = max(ux, key=lambda u: len(adj[u] & P))\n"
            "        for v in sorted(P - adj[pivot]):\n"
            "            bk(R | {v}, P & adj[v], X & adj[v])\n"
            "            P = P - {v}; X = X | {v}\n"
            "    bk(set(), set(range(n)), set())\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_dsatur_graph_coloring",
        "graphs",
        "medium",
        "Brelaz `DSATUR` Graph Vertex Coloring with Exact Conflict Verification",
        "Color an undirected graph `0..n-1` using Brelaz's DSATUR heuristic (pick uncolored node with highest saturation degree `|neighbor_colors|`, breaking ties by highest degree then lowest ID, assigning lowest valid color `>= 0`), returning `(num_colors, color_of_node)`.",
        "dsatur_vertex_coloring",
        "O(V^2 + E) saturation-degree greedy coloring",
        ["graphs", "graph-coloring", "dsatur", "register-allocation"],
        [
            "k, col = dsatur_vertex_coloring(4, [(0,1),(1,2),(2,3),(3,0)]); assert k == 2 and all(col[u] != col[v] for u,v in [(0,1),(1,2),(2,3),(3,0)])",
            "k, col = dsatur_vertex_coloring(3, [(0,1),(1,2),(0,2)]); assert k == 3",
            "assert dsatur_vertex_coloring(0, []) == (0, [])",
            "k, col = dsatur_vertex_coloring(4, []); assert k == 1 and col == [0, 0, 0, 0]",
            "edges = [(0,1),(0,2),(1,2),(1,3),(2,3),(3,4)]; k, col = dsatur_vertex_coloring(5, edges); assert k <= 3 and all(col[u] != col[v] for u,v in edges)",
        ],
        (
            "1. Track `adj_colors[u]: set[int]` for every uncolored vertex `u`.\n"
            "2. Saturation priority invariant: always coloring the maximally constrained node (`max(len(adj_colors[u]), deg[u], -u)`) colors cliques and odd wheels optimally on bipartite, outerplanar, and many register-interference graphs!\n"
            "3. Choose smallest non-negative integer absent from `adj_colors[u]`.\n"
            "4. Complexity: O(V^2 + E) time and O(V + E) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def dsatur_vertex_coloring(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Color undirected graph greedily via Brelaz DSATUR heuristic."""\n'
            "    if n <= 0:\n"
            "        return 0, []\n"
            "    adj: List[Set[int]] = [set() for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        if u != v: adj[u].add(v); adj[v].add(u)\n"
            "    col = [-1] * n\n"
            "    sat: List[Set[int]] = [set() for _ in range(n)]\n"
            "    for _ in range(n):\n"
            "        u = max(\n"
            "            (i for i in range(n) if col[i] == -1),\n"
            "            key=lambda i: (len(sat[i]), len(adj[i]), -i),\n"
            "        )\n"
            "        c = 0\n"
            "        while c in sat[u]: c += 1\n"
            "        col[u] = c\n"
            "        for v in adj[u]:\n"
            "            if col[v] == -1: sat[v].add(c)\n"
            "    return max(col) + 1, col\n"
        ),
    ),
    _mk_mad(
        "w3_mad_gale_shapley_stable_match",
        "algorithms",
        "easy",
        "Gale-Shapley Proposer-Optimal Stable Matching & Blocking-Pair Auditor",
        "Compute the proposer-optimal stable matching given `proposer_prefs: list[list[int]]` and `receiver_prefs: list[list[int]]` (`N x N` complete preference rankings `0..N-1`) AND verify zero blocking pairs exist, returning `(proposer_partner, is_stable)`!",
        "gale_shapley_stable_matching",
        "O(N^2) deferred-acceptance proposals",
        ["algorithms", "stable-matching", "gale-shapley", "economics"],
        [
            "m, ok = gale_shapley_stable_matching([[0,1,2],[1,0,2],[0,1,2]], [[1,0,2],[0,1,2],[0,1,2]]); assert ok and m == [0, 1, 2]",
            "m, ok = gale_shapley_stable_matching([[0,1],[0,1]], [[1,0],[1,0]]); assert ok and m == [1, 0]",
            "assert gale_shapley_stable_matching([], []) == ([], True)",
            "m, ok = gale_shapley_stable_matching([[0]], [[0]]); assert ok and m == [0]",
            "m, ok = gale_shapley_stable_matching([[1,0,2],[0,2,1],[1,2,0]], [[2,0,1],[0,1,2],[1,0,2]]); assert ok and len(set(m)) == 3",
        ],
        (
            "1. Precompute `rank[r][p]` lookup table in `O(N^2)` for instant receiver comparison.\n"
            "2. Deferred-acceptance optimality invariant: every free proposer proposes down its list once; receivers only upgrade when `rank[r][p] < rank[r][cur]`, guaranteeing proposer-optimal stability with ZERO blocking pairs!\n"
            "3. Verify stability directly over all pairs `(p, r)`.\n"
            "4. Complexity: O(N^2) time and space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def gale_shapley_stable_matching(\n"
            "    proposer_prefs: List[List[int]], receiver_prefs: List[List[int]]\n"
            ") -> Tuple[List[int], bool]:\n"
            '    """Compute proposer-optimal Gale-Shapley matching and verify zero blocking pairs."""\n'
            "    n = len(proposer_prefs)\n"
            "    if n == 0:\n"
            "        return [], True\n"
            "    rank = [[0] * n for _ in range(n)]\n"
            "    for r in range(n):\n"
            "        for pos, p in enumerate(receiver_prefs[r]): rank[r][p] = pos\n"
            "    nxt = [0] * n; r_mate = [-1] * n; p_mate = [-1] * n\n"
            "    free: Deque[int] = deque(range(n))\n"
            "    while free:\n"
            "        p = free.popleft()\n"
            "        r = proposer_prefs[p][nxt[p]]; nxt[p] += 1\n"
            "        if r_mate[r] == -1:\n"
            "            r_mate[r] = p; p_mate[p] = r\n"
            "        else:\n"
            "            cur = r_mate[r]\n"
            "            if rank[r][p] < rank[r][cur]:\n"
            "                r_mate[r] = p; p_mate[p] = r; p_mate[cur] = -1; free.append(cur)\n"
            "            else:\n"
            "                free.append(p)\n"
            "    stable = True\n"
            "    for p in range(n):\n"
            "        for r in proposer_prefs[p]:\n"
            "            if r == p_mate[p]: break\n"
            "            if rank[r][p] < rank[r][r_mate[r]]: stable = False; break\n"
            "        if not stable: break\n"
            "    return p_mate, stable\n"
        ),
    ),
    _mk_mad(
        "w3_mad_topological_kahn_all",
        "graphs",
        "easy",
        "Lexicographically Smallest Topological Ordering via Min-Heap Kahn's Algorithm",
        "Compute the lexicographically smallest topological sort of directed graph `0..n-1` (`edges: list[tuple[u, v]]`) using Kahn's zero-indegree min-heap, returning `(has_cycle, topo_order_or_remaining_nodes)`!",
        "kahn_lex_toposort",
        "O((V + E) log V) min-heap Kahn ordering",
        ["graphs", "topological-sort", "kahn", "dag"],
        [
            "assert kahn_lex_toposort(4, [(3, 1), (2, 0)]) == (False, [2, 0, 3, 1])",
            "assert kahn_lex_toposort(3, [(0, 1), (1, 2), (2, 0)]) == (True, [0, 1, 2])",
            "assert kahn_lex_toposort(0, []) == (False, [])",
            "assert kahn_lex_toposort(3, [(0, 1), (0, 2)]) == (False, [0, 1, 2])",
            "assert kahn_lex_toposort(4, [(0, 1), (1, 2), (2, 1), (1, 3)]) == (True, [1, 2, 3])",
        ],
        (
            "1. Compute indegrees and push all zero-indegree vertices into a min-heap.\n"
            "2. Greedy min-ID invariant: popping the smallest available vertex at every step strictly produces the unique lexicographically minimum valid topological ordering!\n"
            "3. When `len(order) < n`, report `(True, sorted_unprocessed_nodes)` indicating cyclic/blocked vertices.\n"
            "4. Complexity: O((V + E) log V) time and O(V + E) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def kahn_lex_toposort(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[bool, List[int]]:\n"
            '    """Return lexicographically smallest topological sort or cyclic remaining vertices."""\n'
            "    if n <= 0:\n"
            "        return False, []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    indeg = [0] * n\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v); indeg[v] += 1\n"
            "    hq = [i for i in range(n) if indeg[i] == 0]\n"
            "    heapq.heapify(hq)\n"
            "    order: List[int] = []\n"
            "    while hq:\n"
            "        u = heapq.heappop(hq); order.append(u)\n"
            "        for v in adj[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0: heapq.heappush(hq, v)\n"
            "    if len(order) < n:\n"
            "        seen = set(order)\n"
            "        return True, [i for i in range(n) if i not in seen]\n"
            "    return False, order\n"
        ),
    ),
    _mk_mad(
        "w3_mad_sos_dp_subset_sum",
        "dynamic_programming",
        "medium",
        "Sum over Subsets (`SOS`) Bitmask DP (`O(B 2^B)`)",
        "Given `values: list[int]` of length `2^B`, compute `sos[mask] = sum_{sub | mask == mask} values[sub]` across all `0 <= mask < 2^B` using `O(B * 2^B)` dimension-by-dimension prefix DP rather than `O(3^B)` submask iteration!",
        "sum_over_subsets_dp",
        "O(B * 2^B) SOS dimension sweep",
        ["dynamic-programming", "sos-dp", "bitmask", "zeta-transform"],
        [
            "assert sum_over_subsets_dp([1, 2, 3, 4]) == [1, 3, 4, 10]",
            "assert sum_over_subsets_dp([5]) == [5]",
            "assert sum_over_subsets_dp([]) == []",
            "assert sum_over_subsets_dp([1, 0, 0, 0, 0, 0, 0, 1]) == [1, 1, 1, 1, 1, 1, 1, 2]",
            "assert sum_over_subsets_dp([1, 2, 4, 8]) == [1, 3, 5, 15]",
        ],
        (
            "1. Infer `B = (len(values) - 1).bit_length()` and initialize `dp = list(values)`.\n"
            "2. Dimension-by-dimension Zeta transform invariant: looping bit `b = 0..B-1` outer and `mask = 0..2^B-1` inner adding `dp[mask ^ (1 << b)]` whenever bit `b` is set prevents any subset from being counted multiple times while cutting `3^B` down to `B * 2^B`!\n"
            "3. Handle single-element and empty inputs.\n"
            "4. Complexity: O(B * 2^B) time and O(2^B) space."
        ),
        (
            "from typing import List\n\n\n"
            "def sum_over_subsets_dp(values: List[int]) -> List[int]:\n"
            '    """Compute Sum-over-Subsets Zeta transform in O(B * 2^B)."""\n'
            "    n = len(values)\n"
            "    if n <= 1:\n"
            "        return list(values)\n"
            "    b_cnt = (n - 1).bit_length()\n"
            "    dp = list(values)\n"
            "    for b in range(b_cnt):\n"
            "        bit = 1 << b\n"
            "        for mask in range(n):\n"
            "            if mask & bit:\n"
            "                dp[mask] += dp[mask ^ bit]\n"
            "    return dp\n"
        ),
    ),
    _mk_mad(
        "w3_mad_knuth_yao_opt_bst",
        "dynamic_programming",
        "hard",
        "Optimal Binary Search Tree (`OBST`) in `O(N^2)` via Knuth-Yao Monotonicity",
        "Given sorted key access frequencies `freq: list[int]` (`0..n-1`), compute minimum expected comparison cost (`sum_i freq[i] * (depth_i + 1)`) AND optimal root index table using Knuth's `O(N^2)` quadrangle-inequality root monotonicity (`opt[i][j-1] <= opt[i][j] <= opt[i+1][j]`)!",
        "optimal_bst_knuth_yao",
        "O(N^2) Knuth optimization and O(N^2) space",
        ["dynamic-programming", "knuth-optimization", "optimal-bst"],
        [
            "assert optimal_bst_knuth_yao([34, 8, 50]) == (142, 2)",
            "assert optimal_bst_knuth_yao([10, 12, 20]) == (72, 1)",
            "assert optimal_bst_knuth_yao([]) == (0, -1)",
            "assert optimal_bst_knuth_yao([5]) == (5, 0)",
            "assert optimal_bst_knuth_yao([4, 2, 6, 3]) == (26, 2)",
        ],
        (
            "1. Precompute subarray frequency sums `w[i][j]` via prefix sums `pref`.\n"
            "2. Knuth root-monotonicity invariant: because `w(i, j)` satisfies the quadrangle inequality (`QI`), optimal split index `opt[i][j]` lies strictly inside `[opt[i][j-1], opt[i+1][j]]`, amortizing total loop iterations across all lengths to `O(N^2)` instead of `O(N^3)`!\n"
            "3. Return `(min_cost, global_root_index)`.\n"
            "4. Complexity: O(N^2) time and O(N^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def optimal_bst_knuth_yao(freq: List[int]) -> Tuple[int, int]:\n"
            '    """Compute Optimal BST cost and root in O(N^2) via Knuth optimization."""\n'
            "    n = len(freq)\n"
            "    if n == 0:\n"
            "        return 0, -1\n"
            "    pref = [0] * (n + 1)\n"
            "    for i, f in enumerate(freq): pref[i + 1] = pref[i] + f\n"
            "    dp = [[0] * n for _ in range(n)]\n"
            "    opt = [[0] * n for _ in range(n)]\n"
            "    for i in range(n):\n"
            "        dp[i][i] = freq[i]; opt[i][i] = i\n"
            "    for ln in range(2, n + 1):\n"
            "        for i in range(n - ln + 1):\n"
            "            j = i + ln - 1; best = 10 ** 18; best_r = i\n"
            "            lo, hi = opt[i][j - 1], opt[i + 1][j]\n"
            "            for r in range(lo, hi + 1):\n"
            "                left = dp[i][r - 1] if r > i else 0\n"
            "                right = dp[r + 1][j] if r < j else 0\n"
            "                val = left + right + (pref[j + 1] - pref[i])\n"
            "                if val < best: best = val; best_r = r\n"
            "            dp[i][j] = best; opt[i][j] = best_r\n"
            "    return dp[0][n - 1], opt[0][n - 1]\n"
        ),
    ),
    _mk_mad(
        "w3_mad_matrix_chain_parens",
        "dynamic_programming",
        "medium",
        "Matrix Chain Multiplication Optimal Parenthesization & Scalar Multiplies",
        "Given `dims: list[int]` describing `N = len(dims) - 1` matrices (`A_i` has shape `dims[i] x dims[i+1]`), compute the minimum scalar multiplications and fully parenthesized expression string (`'((A0xA1)xA2)'`)!",
        "matrix_chain_order",
        "O(N^3) interval DP + O(N^2) space",
        ["dynamic-programming", "matrix-chain", "interval-dp"],
        [
            "assert matrix_chain_order([10, 30, 5, 60]) == (4500, '((A0xA1)xA2)')",
            "assert matrix_chain_order([40, 20, 30, 10, 30]) == (26000, '((A0x(A1xA2))xA3)')",
            "assert matrix_chain_order([10, 20]) == (0, 'A0')",
            "assert matrix_chain_order([]) == (0, '')",
            "assert matrix_chain_order([10, 20, 30]) == (6000, '(A0xA1)')",
        ],
        (
            "1. Compute interval DP `dp[i][j] = min_{i<=k<j} (dp[i][k] + dp[k+1][j] + dims[i]*dims[k+1]*dims[j+1])`.\n"
            "2. Split-trace reconstruction invariant: store argmin `split[i][j] = k` and recursively assemble `'(' + build(i, k) + 'x' + build(k+1, j) + ')'` down to single matrix `'A' + str(i)`!\n"
            "3. Handle single-matrix zero-multiply edge case.\n"
            "4. Complexity: O(N^3) time and O(N^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def matrix_chain_order(dims: List[int]) -> Tuple[int, str]:\n"
            '    """Return (min_scalar_multiplies, optimal_parenthesization) for matrix chain."""\n'
            "    n = len(dims) - 1\n"
            "    if n <= 0:\n"
            "        return 0, ''\n"
            "    if n == 1:\n"
            "        return 0, 'A0'\n"
            "    dp = [[0] * n for _ in range(n)]\n"
            "    sp = [[0] * n for _ in range(n)]\n"
            "    for ln in range(2, n + 1):\n"
            "        for i in range(n - ln + 1):\n"
            "            j = i + ln - 1; dp[i][j] = 10 ** 18\n"
            "            for k in range(i, j):\n"
            "                cost = dp[i][k] + dp[k + 1][j] + dims[i] * dims[k + 1] * dims[j + 1]\n"
            "                if cost < dp[i][j]: dp[i][j] = cost; sp[i][j] = k\n"
            "    def fmt(i: int, j: int) -> str:\n"
            "        if i == j: return f'A{i}'\n"
            "        k = sp[i][j]\n"
            "        return f'({fmt(i, k)}x{fmt(k + 1, j)})'\n"
            "    return dp[0][n - 1], fmt(0, n - 1)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_digit_dp_count_range",
        "dynamic_programming",
        "medium",
        "Digit DP Counting Integers in `[L, R]` Divisible by `K` Without Adjacent Equal Digits",
        "Count integers `x` in inclusive range `[lo, hi]` (`0 <= lo <= hi <= 10^15`) such that `x % k == 0` and no two adjacent decimal digits of `x` are identical (`leading_zeros` excluded cleanly!) using Digit DP memoization.",
        "count_valid_digit_dp",
        "O(digits * 10 * K) tight/started memoized DP",
        ["dynamic-programming", "digit-dp", "combinatorics"],
        [
            "assert count_valid_digit_dp(1, 25, 5) == 5",
            "assert count_valid_digit_dp(10, 22, 11) == 0",
            "assert count_valid_digit_dp(0, 0, 7) == 1",
            "assert count_valid_digit_dp(100, 105, 1) == 5",
            "assert count_valid_digit_dp(20, 10, 2) == 0",
        ],
        (
            "1. Reduce inclusive range count to `f(hi) - f(lo - 1)`.\n"
            "2. Leading-zero / tight state invariant: track `(pos, prev_digit, rem_mod_k, tight, started)` — while `started == False`, `0` continues staying unstarted so `'0012'` is NOT falsely flagged for adjacent zeros!\n"
            "3. Count `x = 0` consistently via `+1` when `lo == 0`.\n"
            "4. Complexity: O(D * 10 * K) states with `@lru_cache`."
        ),
        (
            "from functools import lru_cache\n\n\n"
            "def count_valid_digit_dp(lo: int, hi: int, k: int) -> int:\n"
            '    """Count integers in [lo, hi] divisible by k with no equal adjacent digits."""\n'
            "    if hi < lo or k <= 0:\n"
            "        return 0\n"
            "    def solve(n: int) -> int:\n"
            "        if n < 0: return 0\n"
            "        s = str(n)\n"
            "        @lru_cache(maxsize=None)\n"
            "        def dp(pos: int, prev: int, rem: int, tight: bool, started: bool) -> int:\n"
            "            if pos == len(s): return 1 if (started and rem == 0) else 0\n"
            "            lim = int(s[pos]) if tight else 9; tot = 0\n"
            "            for d in range(lim + 1):\n"
            "                nt = tight and (d == lim)\n"
            "                if not started and d == 0:\n"
            "                    tot += dp(pos + 1, -1, 0, nt, False)\n"
            "                elif d != prev:\n"
            "                    tot += dp(pos + 1, d, (rem * 10 + d) % k, nt, True)\n"
            "            return tot\n"
            "        return dp(0, -1, 0, True, False) + 1\n"
            "    return solve(hi) - solve(lo - 1)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_bitmask_hamiltonian_count",
        "dynamic_programming",
        "medium",
        "Subset Bitmask DP Counting Simple Hamiltonian Walks in Directed Graph",
        "Count the number of Hamiltonian paths visiting every vertex `0..n-1` exactly once starting at any node (or count Hamiltonian cycles starting at `0` when `cycles_only=True`) in a directed graph `edges: list[tuple[u, v]]` (`n <= 15`)!",
        "count_hamiltonian_walks",
        "O(n^2 * 2^n) bitmask subset DP",
        ["dynamic-programming", "bitmask-dp", "hamiltonian-path"],
        [
            "assert count_hamiltonian_walks(4, [(0,1),(1,2),(2,3),(3,0)], cycles_only=True) == 1",
            "assert count_hamiltonian_walks(3, [(0,1),(1,2),(0,2)], cycles_only=False) == 1",
            "assert count_hamiltonian_walks(3, [(0,1),(1,2),(2,0),(1,0),(2,1),(0,2)], cycles_only=True) == 2",
            "assert count_hamiltonian_walks(1, [], cycles_only=False) == 1",
            "assert count_hamiltonian_walks(0, [], cycles_only=False) == 0",
        ],
        (
            "1. Represent visited vertex subsets by `mask` in `0..(1<<n)-1` and last vertex `u`.\n"
            "2. Canonical cycle symmetry invariant: when `cycles_only=True`, pin start vertex to `0` (`dp[1][0] = 1`) so each directed Hamiltonian cycle is counted ONCE instead of `N` rotated copies, checking edge `(u -> 0)` on `full_mask`!\n"
            "3. When `cycles_only=False`, initialize all singletons `dp[1 << i][i] = 1`.\n"
            "4. Complexity: O(n^2 * 2^n) time and O(n * 2^n) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def count_hamiltonian_walks(\n"
            "    n: int, edges: List[Tuple[int, int]], cycles_only: bool = False\n"
            ") -> int:\n"
            '    """Count directed Hamiltonian paths or rooted cycles via bitmask subset DP."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    if n == 1:\n"
            "        return 1 if not cycles_only else (1 if (0, 0) in edges else 0)\n"
            "    adj = [[False] * n for _ in range(n)]\n"
            "    for u, v in edges: adj[u][v] = True\n"
            "    dp = [[0] * n for _ in range(1 << n)]\n"
            "    if cycles_only:\n"
            "        dp[1][0] = 1\n"
            "    else:\n"
            "        for i in range(n): dp[1 << i][i] = 1\n"
            "    for mask in range(1, 1 << n):\n"
            "        if cycles_only and not (mask & 1): continue\n"
            "        for u in range(n):\n"
            "            ways = dp[mask][u]\n"
            "            if ways == 0: continue\n"
            "            for v in range(n):\n"
            "                if not (mask & (1 << v)) and adj[u][v]:\n"
            "                    dp[mask | (1 << v)][v] += ways\n"
            "    full = (1 << n) - 1\n"
            "    if cycles_only:\n"
            "        return sum(dp[full][u] for u in range(1, n) if adj[u][0])\n"
            "    return sum(dp[full])\n"
        ),
    ),
    _mk_mad(
        "w3_mad_knapsack_bounded_monotone",
        "dynamic_programming",
        "hard",
        "Bounded Knapsack in `O(N * W)` via Remainder-Residue Monotonic Queue",
        "Solve Bounded Knapsack (`items = [(weight, value, max_count)]`, capacity `W`) in optimal `O(N * W)` time using sliding-window monotonic deque per modulo-`w` residue class (beating binary-splitting `log(count)` factor!), returning maximum achievable value.",
        "bounded_knapsack_monotone_queue",
        "O(N * W) sliding-window monotone deque DP",
        ["dynamic-programming", "knapsack", "monotonic-queue"],
        [
            "assert bounded_knapsack_monotone_queue(10, [(2, 3, 2), (3, 4, 2), (4, 5, 1)]) == 14",
            "assert bounded_knapsack_monotone_queue(0, [(1, 10, 5)]) == 0",
            "assert bounded_knapsack_monotone_queue(7, []) == 0",
            "assert bounded_knapsack_monotone_queue(5, [(6, 100, 3)]) == 0",
            "assert bounded_knapsack_monotone_queue(8, [(3, 5, 10)]) == 10",
        ],
        (
            "1. Partition capacity `0..W` into independent congruence classes `rem = 0..w-1` (`cap = rem + k * w`).\n"
            "2. Offset-compensated monotonic queue invariant: storing `(k, prev[cap] - k * v)` in a decreasing deque of window width `<= count` pops stale `k < cur_k - count` from front and dominated scores from back in `O(1)` amortized per `(item, cap)` state!\n"
            "3. Guard `w <= 0` or `count <= 0` safely.\n"
            "4. Complexity: O(N * W) time and O(W) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def bounded_knapsack_monotone_queue(\n"
            "    capacity: int, items: List[Tuple[int, int, int]]\n"
            ") -> int:\n"
            '    """Solve bounded knapsack in O(N * capacity) using monotonic queue over mod-w residues."""\n'
            "    if capacity <= 0 or not items:\n"
            "        return 0\n"
            "    dp = [0] * (capacity + 1)\n"
            "    for w, v, cnt in items:\n"
            "        if w <= 0 or cnt <= 0 or w > capacity: continue\n"
            "        prev = list(dp)\n"
            "        for rem in range(w):\n"
            "            dq: Deque[Tuple[int, int]] = deque()\n"
            "            k = 0\n"
            "            while rem + k * w <= capacity:\n"
            "                c = rem + k * w\n"
            "                val = prev[c] - k * v\n"
            "                while dq and dq[-1][1] <= val: dq.pop()\n"
            "                dq.append((k, val))\n"
            "                while dq and dq[0][0] < k - cnt: dq.popleft()\n"
            "                dp[c] = dq[0][1] + k * v\n"
            "                k += 1\n"
            "    return max(dp)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_lis_patience_reconstruct",
        "dynamic_programming",
        "easy",
        "Patience-Sorting `O(N log N)` Longest Strictly Increasing Subsequence + Path",
        "Compute the length AND an actual longest strictly increasing subsequence (`list[int]`) of `nums: list[int]` in `O(N log N)` using `bisect_left` + parent backpointers.",
        "lis_with_sequence",
        "O(N log N) patience piles + parent links",
        ["dynamic-programming", "lis", "patience-sorting", "binary-search"],
        [
            "seq = lis_with_sequence([10, 9, 2, 5, 3, 7, 101, 18]); assert len(seq) == 4 and all(seq[i] < seq[i+1] for i in range(3))",
            "assert lis_with_sequence([]) == []",
            "assert lis_with_sequence([5, 5, 5]) == [5]",
            "assert lis_with_sequence([1, 2, 3, 4]) == [1, 2, 3, 4]",
            "assert lis_with_sequence([4, 3, 2, 1]) in ([1], [2], [3], [4])",
        ],
        (
            "1. Maintain `tails` (minimum ending value per length `l`) and `tail_idx` (array index of that element).\n"
            "2. Strict-chain reconstruction invariant: replacing `tails[pos]` via `bisect_left` updates `parent[i] = tail_idx[pos - 1]` BEFORE overwriting `tail_idx[pos]`, so backtracking from `tail_idx[-1]` always yields a strictly valid left-to-right subsequence even after later pile replacements!\n"
            "3. Handle empty lists cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from bisect import bisect_left\n"
            "from typing import List\n\n\n"
            "def lis_with_sequence(nums: List[int]) -> List[int]:\n"
            '    """Return an actual longest strictly increasing subsequence in O(N log N)."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    tails: List[int] = []; tail_idx: List[int] = []; par = [-1] * n\n"
            "    for i, x in enumerate(nums):\n"
            "        pos = bisect_left(tails, x)\n"
            "        if pos > 0: par[i] = tail_idx[pos - 1]\n"
            "        if pos == len(tails):\n"
            "            tails.append(x); tail_idx.append(i)\n"
            "        else:\n"
            "            tails[pos] = x; tail_idx[pos] = i\n"
            "    res: List[int] = []; cur = tail_idx[-1]\n"
            "    while cur != -1:\n"
            "        res.append(nums[cur]); cur = par[cur]\n"
            "    res.reverse()\n"
            "    return res\n"
        ),
    ),
    _mk_mad(
        "w3_mad_weighted_job_interval_dp",
        "dynamic_programming",
        "medium",
        "Weighted Non-Overlapping Interval Scheduling (`O(N log N)`) with Chosen Job IDs",
        "Given weighted intervals `[(start, end, profit, job_id)]` (`end1 <= start2` compatible!), maximize total profit using sort-by-end + `bisect_right` DP and reconstruct the sorted selected `job_id`s!",
        "weighted_interval_scheduling",
        "O(N log N) DP + binary search reconstruction",
        ["dynamic-programming", "interval-scheduling", "binary-search"],
        [
            "prof, ids = weighted_interval_scheduling([(1, 3, 20, 'a'), (2, 5, 20, 'b'), (3, 10, 100, 'c'), (4, 6, 70, 'd')]); assert prof == 120 and ids == ['a', 'c']",
            "assert weighted_interval_scheduling([]) == (0, [])",
            "prof, ids = weighted_interval_scheduling([(0, 2, 10, 'j1'), (2, 4, 15, 'j2')]); assert prof == 25 and ids == ['j1', 'j2']",
            "prof, ids = weighted_interval_scheduling([(1, 10, 50, 'x'), (2, 4, 20, 'y'), (5, 7, 20, 'z')]); assert prof == 50 and ids == ['x']",
            "prof, ids = weighted_interval_scheduling([(0, 5, 5, 'only')]); assert prof == 5 and ids == ['only']",
        ],
        (
            "1. Sort intervals ascending by `(end, start, job_id)`.\n"
            "2. Predecessor binary-search invariant: for job `i`, `p = bisect_right(ends, start_i) - 1` finds the latest strictly compatible predecessor (`end_p <= start_i`), updating `dp[i+1] = max(dp[i], profit_i + dp[p+1])` cleanly!\n"
            "3. Trace decisions backward checking `take_val > dp[i]`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from bisect import bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def weighted_interval_scheduling(\n"
            "    jobs: List[Tuple[int, int, int, str]]\n"
            ") -> Tuple[int, List[str]]:\n"
            '    """Maximize non-overlapping job profit in O(N log N) returning (profit, job_ids)."""\n'
            "    if not jobs:\n"
            "        return 0, []\n"
            "    sj = sorted(jobs, key=lambda x: (x[1], x[0], x[3]))\n"
            "    ends = [j[1] for j in sj]; n = len(sj)\n"
            "    dp = [0] * (n + 1); prev = [-1] * n\n"
            "    for i, (st, en, w, _) in enumerate(sj):\n"
            "        p = bisect_right(ends, st, 0, i) - 1\n"
            "        prev[i] = p\n"
            "        dp[i + 1] = max(dp[i], w + (dp[p + 1] if p >= 0 else 0))\n"
            "    chosen: List[str] = []; i = n - 1\n"
            "    while i >= 0:\n"
            "        p = prev[i]; take = sj[i][2] + (dp[p + 1] if p >= 0 else 0)\n"
            "        if take >= dp[i] and take == dp[i + 1]:\n"
            "            chosen.append(sj[i][3]); i = p\n"
            "        else:\n"
            "            i -= 1\n"
            "    chosen.reverse()\n"
            "    return dp[n], sorted(chosen)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_ntt_mod_998244353",
        "number_theory",
        "hard",
        "Number Theoretic Transform (`NTT` mod `998244353`) Exact Polynomial Multiplication",
        "Multiply two integer polynomials `a: list[int]` and `b: list[int]` exactly modulo `998244353` (primitive root `g = 3`) via iterative bit-reversed Cooley-Tukey NTT, returning coefficient list trimmed to minimal non-zero degree (or `[0]`).",
        "ntt_poly_mul_mod",
        "O(N log N) modular NTT butterfly",
        ["number-theory", "ntt", "fft", "polynomial-convolution"],
        [
            "assert ntt_poly_mul_mod([1, 2, 3], [4, 5]) == [4, 13, 22, 15]",
            "assert ntt_poly_mul_mod([1, 1], [1, 998244352]) == [1, 0, 998244352]",
            "assert ntt_poly_mul_mod([], [1, 2]) == [0]",
            "assert ntt_poly_mul_mod([0], [5, 6]) == [0]",
            "assert ntt_poly_mul_mod([3, 1, 4, 1], [5, 9, 2, 6]) == [15, 32, 35, 61, 23, 26, 6]",
        ],
        (
            "1. Pad lengths to next power of 2 `L >= len(a) + len(b) - 1`.\n"
            "2. Exact modular primitive root invariant: `998244353 = 119 * 2^23 + 1` has primitive root `g = 3`, giving exact roots of unity `w_len = pow(3, (MOD - 1) // len, MOD)` (and `pow(g, -1, MOD)` for inverse NTT scaled by `pow(L, -1, MOD)`), preventing ALL floating-point precision loss!\n"
            "3. Trim trailing zeros cleanly down to at least `[0]`.\n"
            "4. Complexity: O(L log L) modular arithmetic and O(L) space."
        ),
        (
            "from typing import List\n\n\n"
            "def ntt_poly_mul_mod(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Multiply two polynomials mod 998244353 via iterative Number Theoretic Transform."""\n'
            "    if not a or not b:\n"
            "        return [0]\n"
            "    MOD = 998244353; G = 3\n"
            "    need = len(a) + len(b) - 1; n = 1\n"
            "    while n < need: n <<= 1\n"
            "    def ntt(arr: List[int], invert: bool) -> None:\n"
            "        j = 0\n"
            "        for i in range(1, n):\n"
            "            bit = n >> 1\n"
            "            while j & bit: j ^= bit; bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j: arr[i], arr[j] = arr[j], arr[i]\n"
            "        ln = 2\n"
            "        while ln <= n:\n"
            "            wlen = pow(G, (MOD - 1) // ln, MOD)\n"
            "            if invert: wlen = pow(wlen, MOD - 2, MOD)\n"
            "            half = ln >> 1\n"
            "            for i in range(0, n, ln):\n"
            "                w = 1\n"
            "                for k in range(half):\n"
            "                    u = arr[i + k]; v = (arr[i + k + half] * w) % MOD\n"
            "                    arr[i + k] = (u + v) % MOD; arr[i + k + half] = (u - v) % MOD\n"
            "                    w = (w * wlen) % MOD\n"
            "            ln <<= 1\n"
            "        if invert:\n"
            "            inv_n = pow(n, MOD - 2, MOD)\n"
            "            for i in range(n): arr[i] = (arr[i] * inv_n) % MOD\n"
            "    fa = [x % MOD for x in a] + [0] * (n - len(a))\n"
            "    fb = [x % MOD for x in b] + [0] * (n - len(b))\n"
            "    ntt(fa, False); ntt(fb, False)\n"
            "    for i in range(n): fa[i] = (fa[i] * fb[i]) % MOD\n"
            "    ntt(fa, True)\n"
            "    res = fa[:need]\n"
            "    while len(res) > 1 and res[-1] == 0: res.pop()\n"
            "    return res\n"
        ),
    ),
    _mk_mad(
        "w3_mad_berlekamp_massey_mod",
        "number_theory",
        "hard",
        "Berlekamp-Massey Shortest Linear Recurrence Recovery Modulo Prime `10^9 + 7`",
        "Given prefix terms `seq: list[int]` of a linear recurrence modulo prime `p = 1000000007`, compute the minimal recurrence coefficients `c = [c_1, ..., c_L]` (`a_n = sum_{k=1}^L c_k * a_{n-k} mod p`) via Berlekamp-Massey, AND evaluate the `nth` term in `O(L^2 log N)` via Kitamasa polynomial `x^n mod char_poly`!",
        "berlekamp_massey_nth_term",
        "O(M^2 + L^2 log N) Berlekamp-Massey + Kitamasa",
        ["number-theory", "berlekamp-massey", "linear-recurrence", "kitamasa"],
        [
            "c, val = berlekamp_massey_nth_term([0, 1, 1, 2, 3, 5, 8], 10); assert c == [1, 1] and val == 55",
            "c, val = berlekamp_massey_nth_term([1, 2, 4, 8, 16], 10); assert c == [2] and val == 1024",
            "c, val = berlekamp_massey_nth_term([0, 0, 0], 5); assert c == [] and val == 0",
            "c, val = berlekamp_massey_nth_term([1, 3, 9, 27], 100000); assert c == [3] and val == pow(3, 100000, 1000000007)",
            "c, val = berlekamp_massey_nth_term([], 0); assert c == [] and val == 0",
        ],
        (
            "1. Maintain current shortest LFSR `cur` and last failing snapshot `(best, fail_idx, fail_delta)`.\n"
            "2. Discrepancy cancellation invariant: when `delta != 0`, scaling `(1, -best)` shifted by `i - fail_idx` cancels the discrepancy modulo prime `p` (`pow(fail_delta, p - 2, p)`), strictly minimizing recurrence order `L`!\n"
            "3. Evaluate `nth` term cleanly using binary exponentiation of companion matrix multiplication or polynomial mod reduction (`Kitamasa`) for huge `n`.\n"
            "4. Complexity: O(M^2 + L^2 log N) time and O(M + L^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def berlekamp_massey_nth_term(\n"
            "    seq: List[int], nth: int, mod: int = 1000000007\n"
            ") -> Tuple[List[int], int]:\n"
            '    """Recover shortest mod-p linear recurrence via Berlekamp-Massey and compute seq[nth]."""\n'
            "    if not seq:\n"
            "        return [], 0\n"
            "    s = [x % mod for x in seq]\n"
            "    cur: List[int] = []; best: List[int] = []; lf = -1; ld = 0\n"
            "    for i, val in enumerate(s):\n"
            "        eval_v = sum(c * s[i - j - 1] for j, c in enumerate(cur)) % mod\n"
            "        delta = (val - eval_v) % mod\n"
            "        if delta == 0: continue\n"
            "        k = (delta * pow(ld, mod - 2, mod)) % mod if lf >= 0 else 0\n"
            "        cand = [0] * (i - lf) + ([k] if (best or lf or cur) else [])\n"
            "        if not cur:\n"
            "            cur = [0] * (i + 1)\n"
            "        else:\n"
            "            c2 = [0] * (i - lf - 1) + [k] + [(-k * x) % mod for x in best]\n"
            "            if len(c2) < len(cur): c2.extend([0] * (len(cur) - len(c2)))\n"
            "            cand = [((c2[j] if j < len(c2) else 0) + (cur[j] if j < len(cur) else 0)) % mod for j in range(max(len(c2), len(cur)))]\n"
            "            if i - lf + len(best) > len(cur):\n"
            "                best = cur; lf = i; ld = delta\n"
            "            cur = cand; continue\n"
            "        best = []; lf = i; ld = delta\n"
            "    if not cur:\n"
            "        return [], (s[nth] if nth < len(s) else 0)\n"
            "    if nth < len(s):\n"
            "        return cur, s[nth]\n"
            "    L = len(cur)\n"
            "    def mul(p1: List[int], p2: List[int]) -> List[int]:\n"
            "        res = [0] * (2 * L)\n"
            "        for i, a in enumerate(p1):\n"
            "            if a:\n"
            "                for j, b in enumerate(p2): res[i + j] = (res[i + j] + a * b) % mod\n"
            "        for i in range(2 * L - 1, L - 1, -1):\n"
            "            if res[i]:\n"
            "                for j, c in enumerate(cur): res[i - 1 - j] = (res[i - 1 - j] + res[i] * c) % mod\n"
            "        return res[:L]\n"
            "    pol = [0] * L; pol[0] = 1\n"
            "    base = [0] * L\n"
            "    if L > 1: base[1] = 1\n"
            "    else: base[0] = cur[0]\n"
            "    e = nth\n"
            "    while e:\n"
            "        if e & 1: pol = mul(pol, base)\n"
            "        base = mul(base, base); e >>= 1\n"
            "    return cur, sum(pol[i] * s[i] for i in range(L)) % mod\n"
        ),
    ),
    _mk_mad(
        "w3_mad_matrix_expo_linear_rec",
        "number_theory",
        "easy",
        "Square Matrix Binary Exponentiation Modulo `M` (`K x K`, up to `10^18` power)",
        "Raise a square `K x K` integer matrix `mat` to power `exp >= 0` modulo `mod` using `O(K^3 log exp)` repeated squaring (handling `exp == 0` as exact identity `I_K`)!",
        "matrix_power_mod",
        "O(K^3 log exp) matrix squaring",
        ["linear-algebra", "matrix-exponentiation", "modular-arithmetic"],
        [
            "res = matrix_power_mod([[1, 1], [1, 0]], 10, 1000000007); assert res == [[89, 55], [55, 34]]",
            "assert matrix_power_mod([[2, 3], [4, 5]], 0, 100) == [[1, 0], [0, 1]]",
            "assert matrix_power_mod([], 5, 10) == []",
            "assert matrix_power_mod([[3]], 4, 100) == [[81]]",
            "assert matrix_power_mod([[1, 1], [0, 1]], 10**12, 1000) == [[1, 0], [0, 1]]",
        ],
        (
            "1. Construct identity matrix `res = I_k`.\n"
            "2. Binary squaring invariant: decompose `exp` bit-by-bit, multiplying `res = (res @ base) % mod` when LSB `exp & 1` is set and squaring `base = (base @ base) % mod` per right shift!\n"
            "3. Guard empty matrices and `exp == 0`.\n"
            "4. Complexity: O(K^3 log exp) time and O(K^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def matrix_power_mod(mat: List[List[int]], exp: int, mod: int) -> List[List[int]]:\n"
            '    """Raise square matrix mat to power exp modulo mod in O(K^3 log exp)."""\n'
            "    k = len(mat)\n"
            "    if k == 0:\n"
            "        return []\n"
            "    def mul(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:\n"
            "        out = [[0] * k for _ in range(k)]\n"
            "        for i in range(k):\n"
            "            for t in range(k):\n"
            "                at = a[i][t]\n"
            "                if at:\n"
            "                    for j in range(k): out[i][j] = (out[i][j] + at * b[t][j]) % mod\n"
            "        return out\n"
            "    res = [[1 if i == j else 0 for j in range(k)] for i in range(k)]\n"
            "    base = [[x % mod for x in row] for row in mat]\n"
            "    e = exp\n"
            "    while e > 0:\n"
            "        if e & 1: res = mul(res, base)\n"
            "        base = mul(base, base); e >>= 1\n"
            "    return res\n"
        ),
    ),
    _mk_mad(
        "w3_mad_lucas_comb_mod_p",
        "number_theory",
        "easy",
        "Lucas Theorem Exact Binomial Coefficient `nCr(n, k) mod p` for Small Prime `p`",
        "Compute `C(n, k) mod p` for arbitrarily huge `0 <= k <= n <= 10^18` and small prime `p` (`p <= 10000`) via Lucas base-`p` digit decomposition + precomputed factorials `mod p`!",
        "lucas_ncr_mod_prime",
        "O(p + log_p(n)) factorial + digit product",
        ["number-theory", "lucas-theorem", "combinatorics", "modular"],
        [
            "assert lucas_ncr_mod_prime(1000, 100, 13) == 8",
            "assert lucas_ncr_mod_prime(10, 3, 7) == 1",
            "assert lucas_ncr_mod_prime(5, 6, 7) == 0",
            "assert lucas_ncr_mod_prime(0, 0, 5) == 1",
            "assert lucas_ncr_mod_prime(200, 100, 97) == 40",
        ],
        (
            "1. Precompute `fact[0..p-1]` modulo prime `p` once.\n"
            "2. Base-`p` congruence invariant: `C(n, k) == prod_i C(n_i, k_i) mod p` where `n_i, k_i` are base-`p` digits; if ANY digit `k_i > n_i`, return `0` immediately!\n"
            "3. Invert small denominators with Fermat `pow(denom, p - 2, p)`.\n"
            "4. Complexity: O(p + log_p n) time and O(p) space."
        ),
        (
            "def lucas_ncr_mod_prime(n: int, k: int, p: int) -> int:\n"
            '    """Compute binomial C(n, k) mod small prime p using Lucas theorem."""\n'
            "    if k < 0 or k > n:\n"
            "        return 0\n"
            "    if k == 0 or k == n:\n"
            "        return 1 % p\n"
            "    fact = [1] * p\n"
            "    for i in range(1, p):\n"
            "        fact[i] = (fact[i - 1] * i) % p\n"
            "    def small_c(a: int, b: int) -> int:\n"
            "        if b > a: return 0\n"
            "        return (fact[a] * pow((fact[b] * fact[a - b]) % p, p - 2, p)) % p\n"
            "    ans = 1\n"
            "    while n > 0 or k > 0:\n"
            "        ans = (ans * small_c(n % p, k % p)) % p\n"
            "        if ans == 0: return 0\n"
            "        n //= p; k //= p\n"
            "    return ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_gaussian_elim_gf2",
        "bitwise",
        "medium",
        "Gaussian Elimination XOR Linear Basis (`GF(2)`) Max Subset XOR & Span Check",
        "Build a 64-bit `GF(2)` XOR linear basis from `nums: list[int]`, returning `(basis_rank, max_subset_xor, target_in_span_bool)` for a queried `target: int`!",
        "gf2_xor_basis_analyze",
        "O(N * B) bitwise Gaussian reduction and O(B) space",
        ["bitwise", "xor-basis", "linear-algebra", "gf2"],
        [
            "assert gf2_xor_basis_analyze([3, 10, 5], 6) == (3, 15, True)",
            "assert gf2_xor_basis_analyze([4, 2], 7) == (2, 6, False)",
            "assert gf2_xor_basis_analyze([], 0) == (0, 0, True)",
            "assert gf2_xor_basis_analyze([1, 2, 3], 0) == (2, 3, True)",
            "assert gf2_xor_basis_analyze([8, 8, 8], 8) == (1, 8, True)",
        ],
        (
            "1. Maintain `basis[bit]` storing at most one canonical pivot vector whose highest set bit is `bit`.\n"
            "2. Greedy MSB reduction invariant: inserting `x` clears bits high-to-low (`for b in 60..0`) via `x ^= basis[b]` until either `x == 0` (linearly dependent) or `basis[b] = x`; maximizing XOR sweeps `ans = max(ans, ans ^ basis[b])` high-to-low!\n"
            "3. Check `target` membership by greedily XORing down to `0`.\n"
            "4. Complexity: O(N * 60) time and O(60) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def gf2_xor_basis_analyze(\n"
            "    nums: List[int], target: int\n"
            ") -> Tuple[int, int, bool]:\n"
            '    """Build GF(2) XOR linear basis returning (rank, max_xor, target_in_span)."""\n'
            "    B = 62\n"
            "    basis = [0] * B; rank = 0\n"
            "    for x in nums:\n"
            "        for b in range(B - 1, -1, -1):\n"
            "            if not ((x >> b) & 1): continue\n"
            "            if basis[b] == 0:\n"
            "                basis[b] = x; rank += 1; break\n"
            "            x ^= basis[b]\n"
            "    mx = 0\n"
            "    for b in range(B - 1, -1, -1):\n"
            "        if basis[b] and (mx ^ basis[b]) > mx: mx ^= basis[b]\n"
            "    t = target\n"
            "    for b in range(B - 1, -1, -1):\n"
            "        if (t >> b) & 1:\n"
            "            if basis[b] == 0: return rank, mx, False\n"
            "            t ^= basis[b]\n"
            "    return rank, mx, True\n"
        ),
    ),
    _mk_mad(
        "w3_mad_pollard_sieve_mobius",
        "number_theory",
        "medium",
        "Euler Linear Sieve (`O(N)`) Computing Primes, Totient `phi(n)`, and Mobius `mu(n)`",
        "Compute exact primes `<= n`, Euler totient `phi[0..n]`, and Mobius `mu[0..n]` simultaneously in strict `O(N)` time via Euler's Linear Sieve (visiting every composite exactly once by its smallest prime factor `spf`!), returning `(primes, phi, mu)`.",
        "euler_linear_sieve_phi_mu",
        "O(N) strict single-hit composite sieve",
        ["number-theory", "linear-sieve", "euler-totient", "mobius"],
        [
            "pr, phi, mu = euler_linear_sieve_phi_mu(12); assert pr == [2,3,5,7,11] and phi[1:7] == [1,1,2,2,4,2] and mu[1:7] == [1,-1,-1,0,-1,1]",
            "assert euler_linear_sieve_phi_mu(1) == ([], [0, 1], [0, 1])",
            "assert euler_linear_sieve_phi_mu(0) == ([], [0], [0])",
            "pr, phi, mu = euler_linear_sieve_phi_mu(30); assert phi[30] == 8 and mu[30] == -1 and mu[12] == 0",
            "pr, phi, mu = euler_linear_sieve_phi_mu(10); assert sum(phi[1:]) == 32",
        ],
        (
            "1. Maintain list `primes` and boolean `is_comp[0..n]`.\n"
            "2. Smallest-prime-factor single-visit invariant: for each `i`, multiply by primes `p` breaking immediately AFTER handling `i % p == 0`: when `p | i`, `phi[i*p] = phi[i] * p` and `mu[i*p] = 0`; otherwise `phi[i*p] = phi[i] * (p - 1)` and `mu[i*p] = -mu[i]`!\n"
            "3. Handle `n <= 1` cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def euler_linear_sieve_phi_mu(\n"
            "    n: int\n"
            ") -> Tuple[List[int], List[int], List[int]]:\n"
            '    """Compute primes, Euler phi[0..n], and Mobius mu[0..n] in O(N) time."""\n'
            "    if n <= 0:\n"
            "        return [], [0], [0]\n"
            "    comp = [False] * (n + 1); primes: List[int] = []\n"
            "    phi = [0] * (n + 1); mu = [0] * (n + 1)\n"
            "    phi[1] = 1; mu[1] = 1\n"
            "    for i in range(2, n + 1):\n"
            "        if not comp[i]:\n"
            "            primes.append(i); phi[i] = i - 1; mu[i] = -1\n"
            "        for p in primes:\n"
            "            v = i * p\n"
            "            if v > n: break\n"
            "            comp[v] = True\n"
            "            if i % p == 0:\n"
            "                phi[v] = phi[i] * p; mu[v] = 0; break\n"
            "            phi[v] = phi[i] * (p - 1); mu[v] = -mu[i]\n"
            "    return primes, phi, mu\n"
        ),
    ),
    _mk_mad(
        "w3_mad_baby_step_discrete_log_gen",
        "number_theory",
        "medium",
        "Smallest Primitive Root (`Generator mod Prime p`) via Prime Factors of `p - 1`",
        "Find the smallest primitive root modulo prime `p` (`p >= 2`) by factorizing `phi = p - 1` once and testing candidate bases `g = 1..p-1` verifying `g^((p-1)//q) != 1 (mod p)` for every distinct prime factor `q | (p-1)`!",
        "smallest_primitive_root",
        "O(sqrt(p) + g * k log p) cyclic order check",
        ["number-theory", "primitive-root", "modular-arithmetic", "crypto"],
        [
            "assert smallest_primitive_root(2) == 1",
            "assert smallest_primitive_root(3) == 2",
            "assert smallest_primitive_root(7) == 3",
            "assert smallest_primitive_root(23) == 5",
            "assert smallest_primitive_root(998244353) == 3",
        ],
        (
            "1. Factor `phi = p - 1` by trial division up to `sqrt(phi)` collecting distinct prime divisors `qs`.\n"
            "2. Lagrange divisor sufficiency invariant: `g` generates the full cyclic group `F_p^*` iff `ord_p(g) == p - 1`, which holds iff `g^((p-1)//q) != 1 (mod p)` for EVERY prime divisor `q` of `p - 1`!\n"
            "3. Handle `p == 2` cleanly returning `1`.\n"
            "4. Complexity: O(sqrt(p) + ans * |primes| log p) time."
        ),
        (
            "from typing import List\n\n\n"
            "def smallest_primitive_root(p: int) -> int:\n"
            '    """Find smallest primitive root modulo prime p."""\n'
            "    if p == 2:\n"
            "        return 1\n"
            "    phi = p - 1; rem = phi; facs: List[int] = []; d = 2\n"
            "    while d * d <= rem:\n"
            "        if rem % d == 0:\n"
            "            facs.append(d)\n"
            "            while rem % d == 0: rem //= d\n"
            "        d += 1 if d == 2 else 2\n"
            "    if rem > 1: facs.append(rem)\n"
            "    for g in range(2, p):\n"
            "        if all(pow(g, phi // q, p) != 1 for q in facs):\n"
            "            return g\n"
            "    return -1\n"
        ),
    ),
    _mk_mad(
        "w3_mad_karatsuba_poly_mul",
        "algorithms",
        "medium",
        "Karatsuba Divide-and-Conquer Exact Integer Polynomial Multiplication",
        "Multiply two arbitrary-degree integer polynomials `a: list[int]` and `b: list[int]` over `Z` using 3-recursive-subproblem Karatsuba splitting (`z0`, `z2`, `(a_lo+a_hi)*(b_lo+b_hi) - z0 - z2`) with schoolbook base threshold, returning trimmed result `[0]` on zero.",
        "karatsuba_poly_mul",
        "O(N^1.585) divide-and-conquer convolution",
        ["algorithms", "karatsuba", "divide-and-conquer", "polynomials"],
        [
            "assert karatsuba_poly_mul([1, 2, 3], [4, 5, 6]) == [4, 13, 28, 27, 18]",
            "assert karatsuba_poly_mul([], [1, 2]) == [0]",
            "assert karatsuba_poly_mul([0, 0], [1, 2]) == [0]",
            "assert karatsuba_poly_mul([1]*40, [1]*40)[39] == 40",
            "assert karatsuba_poly_mul([-1, 1], [1, 1]) == [-1, 0, 1]",
        ],
        (
            "1. Fall back to `O(N^2)` schoolbook multiplication for small inputs (`<= 16`) avoiding recursion overhead.\n"
            "2. Three-product cross-term algebraic invariant: splitting `A = A0 + x^m A1`, `B = B0 + x^m B1` computes `z0 = A0*B0`, `z2 = A1*B1`, and `z1 = (A0+A1)*(B0+B1) - z0 - z2`, trading 4 recursive half-multiplications for 3 (`O(N^log2(3))`)!\n"
            "3. Trim trailing zeros keeping `[0]` on zero product.\n"
            "4. Complexity: O(N^1.585) time and O(N) extra space."
        ),
        (
            "from typing import List\n\n\n"
            "def karatsuba_poly_mul(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Multiply integer polynomials via 3-way Karatsuba divide-and-conquer."""\n'
            "    if not a or not b:\n"
            "        return [0]\n"
            "    def mul(x: List[int], y: List[int]) -> List[int]:\n"
            "        nx, ny = len(x), len(y)\n"
            "        if min(nx, ny) <= 16:\n"
            "            out = [0] * (nx + ny - 1)\n"
            "            for i, xv in enumerate(x):\n"
            "                if xv:\n"
            "                    for j, yv in enumerate(y): out[i + j] += xv * yv\n"
            "            return out\n"
            "        n = max(nx, ny); m = n // 2\n"
            "        x0, x1 = x[:m], x[m:]; y0, y1 = y[:m], y[m:]\n"
            "        if not x0: x0 = [0]\n"
            "        if not y0: y0 = [0]\n"
            "        if not x1: x1 = [0]\n"
            "        if not y1: y1 = [0]\n"
            "        z0 = mul(x0, y0); z2 = mul(x1, y1)\n"
            "        sx = [(x0[i] if i < len(x0) else 0) + (x1[i] if i < len(x1) else 0) for i in range(max(len(x0), len(x1)))]\n"
            "        sy = [(y0[i] if i < len(y0) else 0) + (y1[i] if i < len(y1) else 0) for i in range(max(len(y0), len(y1)))]\n"
            "        z1 = mul(sx, sy)\n"
            "        out = [0] * (nx + ny - 1)\n"
            "        for i, v in enumerate(z0):\n"
            "            if i < len(out): out[i] += v\n"
            "        for i, v in enumerate(z2):\n"
            "            if i + 2 * m < len(out): out[i + 2 * m] += v\n"
            "        for i in range(len(z1)):\n"
            "            mid = z1[i] - (z0[i] if i < len(z0) else 0) - (z2[i] if i < len(z2) else 0)\n"
            "            if i + m < len(out): out[i + m] += mid\n"
            "        return out\n"
            "    res = mul(a, b)\n"
            "    while len(res) > 1 and res[-1] == 0: res.pop()\n"
            "    return res\n"
        ),
    ),
    _mk_mad(
        "w3_mad_trie_max_xor_pair",
        "bitwise",
        "medium",
        "Binary Bitwise Trie Maximum Pair XOR & Thresholded (`val <= lim`) Offline XOR",
        "Given non-negative integers `nums: list[int]` and queries `[(x, limit)]`, find `max_{v in nums, v <= limit} (x ^ v)` (or `-1` if no `v <= limit`) via offline sort + Bitwise MSB Trie insertion in `O((N + Q) * 30)`!",
        "offline_max_xor_with_limit",
        "O((N + Q) log N + 30*(N + Q)) bitwise trie",
        ["bitwise", "binary-trie", "max-xor", "offline-queries"],
        [
            "assert offline_max_xor_with_limit([0, 1, 2, 3, 4], [(3, 1), (1, 3), (5, 6)]) == [3, 3, 7]",
            "assert offline_max_xor_with_limit([5, 2, 4, 6, 6, 3], [(12, 4), (8, 1), (6, 3)]) == [15, -1, 5]",
            "assert offline_max_xor_with_limit([], [(1, 10)]) == [-1]",
            "assert offline_max_xor_with_limit([10], [(10, 10), (10, 9)]) == [0, -1]",
            "assert offline_max_xor_with_limit([7], []) == []",
        ],
        (
            "1. Sort `nums` ascending and queries by `(limit, orig_idx)`.\n"
            "2. Monotonic trie-prefix invariant: incrementally insert all `nums[i] <= limit` into a 31-bit MSB trie BEFORE answering `(x, limit)`, then walk bits `30..0` greedily taking branch `1 ^ bit(x)` whenever present!\n"
            "3. Return `-1` when trie is still empty.\n"
            "4. Complexity: O(N log N + Q log Q + 31*(N + Q)) time and O(31*N) trie nodes."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def offline_max_xor_with_limit(\n"
            "    nums: List[int], queries: List[Tuple[int, int]]\n"
            ") -> List[int]:\n"
            '    """Answer max(x ^ v) for v <= limit via offline sorted Bitwise Trie."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    sn = sorted(nums)\n"
            "    sq = sorted([(lim, x, i) for i, (x, lim) in enumerate(queries)])\n"
            "    ch: List[List[int]] = [[-1, -1]]\n"
            "    def insert(v: int) -> None:\n"
            "        u = 0\n"
            "        for b in range(30, -1, -1):\n"
            "            bit = (v >> b) & 1\n"
            "            if ch[u][bit] == -1:\n"
            "                ch[u][bit] = len(ch); ch.append([-1, -1])\n"
            "            u = ch[u][bit]\n"
            "    def best_xor(x: int) -> int:\n"
            "        u = 0; res = 0\n"
            "        for b in range(30, -1, -1):\n"
            "            bit = (x >> b) & 1; want = bit ^ 1\n"
            "            if ch[u][want] != -1:\n"
            "                res |= 1 << b; u = ch[u][want]\n"
            "            else:\n"
            "                u = ch[u][bit]\n"
            "        return res\n"
            "    ans = [-1] * len(queries); ni = 0\n"
            "    for lim, x, qi in sq:\n"
            "        while ni < len(sn) and sn[ni] <= lim:\n"
            "            insert(sn[ni]); ni += 1\n"
            "        if ni > 0: ans[qi] = best_xor(x)\n"
            "    return ans\n"
        ),
    ),
    _mk_mad(
        "w3_mad_rope_balanced_split",
        "data_structures",
        "medium",
        "Weight-Balanced Binary Rope Data Structure (`concat`, `split`, `index`, `substr`)",
        "Implement an immutable/rebalanceable Rope binary tree over leaf string chunks (`max_leaf = 4`) supporting `('append', s)`, `('insert', idx, s)`, `('delete', l, r)`, and `('slice', l, r)` (`[l, r)`), returning list of slice strings!",
        "run_rope_editor",
        "O(log N + slice_len) weight-indexed rope traversal",
        ["data-structures", "rope", "text-editor", "strings"],
        [
            "assert run_rope_editor([('append', 'hello'), ('append', 'world'), ('insert', 5, ' '), ('slice', 0, 11), ('delete', 5, 6), ('slice', 3, 8)]) == ['hello world', 'lowor']",
            "assert run_rope_editor([('slice', 0, 5)]) == ['']",
            "assert run_rope_editor([('insert', 0, 'abcdef'), ('delete', 2, 4), ('slice', 0, 4)]) == ['abef']",
            "assert run_rope_editor([('append', 'abc'), ('slice', 2, 2)]) == ['']",
            "assert run_rope_editor([]) == []",
        ],
        (
            "1. Store `weight = total_chars(left_subtree)` (or total length `sz`) at each internal node and short leaf chunks.\n"
            "2. Weight-split-join invariant: `split(node, idx)` partitions a rope at exact character offset `idx` into `(left, right)` in tree-depth time; both `insert(idx, s)` and `delete(l, r)` compose directly from two `split`s + `concat` without copying unaffected string chunks!\n"
            "3. Re-collect leaf strings cleanly in-order for `'slice'`.\n"
            "4. Complexity: O(depth + |slice|) per edit/slice."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def run_rope_editor(ops: List[Tuple[Any, ...]]) -> List[str]:\n"
            '    """Execute append/insert/delete/slice over a Rope binary chunk tree."""\n'
            "    class RNode:\n"
            "        def __init__(self, text: Optional[str] = None, l: Optional['RNode'] = None, r: Optional['RNode'] = None) -> None:\n"
            "            self.text = text; self.l = l; self.r = r\n"
            "            self.sz = len(text) if text is not None else ((l.sz if l else 0) + (r.sz if r else 0))\n"
            "    def concat(a: Optional[RNode], b: Optional[RNode]) -> Optional[RNode]:\n"
            "        if not a: return b\n"
            "        if not b: return a\n"
            "        return RNode(None, a, b)\n"
            "    def split(u: Optional[RNode], k: int) -> Tuple[Optional[RNode], Optional[RNode]]:\n"
            "        if u is None or k <= 0: return None, u\n"
            "        if k >= u.sz: return u, None\n"
            "        if u.text is not None:\n"
            "            return RNode(u.text[:k]), RNode(u.text[k:])\n"
            "        lsz = u.l.sz if u.l else 0\n"
            "        if k <= lsz:\n"
            "            a, b = split(u.l, k)\n"
            "            return a, concat(b, u.r)\n"
            "        a, b = split(u.r, k - lsz)\n"
            "        return concat(u.l, a), b\n"
            "    def gather(u: Optional[RNode], out_s: List[str]) -> None:\n"
            "        if u is None: return\n"
            "        if u.text is not None: out_s.append(u.text)\n"
            "        else: gather(u.l, out_s); gather(u.r, out_s)\n"
            "    root: Optional[RNode] = None; out: List[str] = []\n"
            "    for op in ops:\n"
            "        kind = op[0]\n"
            "        if kind == 'append':\n"
            "            if op[1]: root = concat(root, RNode(str(op[1])))\n"
            "        elif kind == 'insert':\n"
            "            a, b = split(root, int(op[1]))\n"
            "            root = concat(concat(a, RNode(str(op[2]))), b)\n"
            "        elif kind == 'delete':\n"
            "            a, bc = split(root, int(op[1])); _, c = split(bc, int(op[2]) - int(op[1]))\n"
            "            root = concat(a, c)\n"
            "        elif kind == 'slice':\n"
            "            a, bc = split(root, int(op[1])); b, c = split(bc, int(op[2]) - int(op[1]))\n"
            "            buf: List[str] = []; gather(b, buf); out.append(''.join(buf))\n"
            "            root = concat(concat(a, b), c)\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_quadtree_2d_range",
        "data_structures",
        "medium",
        "2D Point Quadtree Spatial Index & Axis-Aligned Bounding-Box Range Query",
        "Insert 2D `(x, y)` points into a capacity-`cap` Point Quadtree bounded on `[0, W] x [0, H]` and evaluate rectangular bounding-box queries `(x1, y1, x2, y2)` inclusive returning sorted matching points per query!",
        "run_quadtree_2d_queries",
        "O(log N + K) quadrant pruning per query",
        ["data-structures", "quadtree", "spatial-index", "2d-geometry"],
        [
            "res = run_quadtree_2d_queries(100, 100, 2, [(10,10),(20,20),(80,80),(15,25)], [(0,0,25,30), (50,50,100,100)]); assert res == [[(10,10),(15,25),(20,20)], [(80,80)]]",
            "assert run_quadtree_2d_queries(10, 10, 2, [], [(0, 0, 10, 10)]) == [[]]",
            "assert run_quadtree_2d_queries(10, 10, 1, [(5,5),(5,5)], [(5,5,5,5)]) == [[(5,5),(5,5)]]",
            "assert run_quadtree_2d_queries(50, 50, 2, [(1,1),(2,2),(3,3)], [(10,10,20,20)]) == [[]]",
            "assert run_quadtree_2d_queries(10, 10, 2, [(0,0),(10,10)], [(0,0,10,10)]) == [[(0,0),(10,10)]]",
        ],
        (
            "1. Store up to `cap` points per leaf quad node; subdivide into 4 quadrants `(NW, NE, SW, SE)` when full (capping max depth at `24` for coincident duplicates!).\n"
            "2. AABB intersection pruning invariant: `query` immediately skips any quadrant whose bounding box `[x0, y0, x1, y1]` is disjoint from the query box `[qx1, qy1, qx2, qy2]`!\n"
            "3. Sort returned matches lexicographically per query.\n"
            "4. Complexity: O(N log U) build and O(log U + K) query."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def run_quadtree_2d_queries(\n"
            "    width: float, height: float, cap: int,\n"
            "    points: List[Tuple[int, int]],\n"
            "    boxes: List[Tuple[int, int, int, int]],\n"
            ") -> List[List[Tuple[int, int]]]:\n"
            '    """Build 2D Point Quadtree and answer inclusive AABB rectangle range queries."""\n'
            "    class QNode:\n"
            "        def __init__(self, x0: float, y0: float, x1: float, y1: float, depth: int) -> None:\n"
            "            self.x0, self.y0, self.x1, self.y1, self.d = x0, y0, x1, y1, depth\n"
            "            self.pts: List[Tuple[int, int]] = []\n"
            "            self.ch: Optional[List['QNode']] = None\n"
            "        def contains(self, x: int, y: int) -> bool:\n"
            "            return self.x0 <= x <= self.x1 and self.y0 <= y <= self.y1\n"
            "        def insert(self, pt: Tuple[int, int]) -> bool:\n"
            "            if not self.contains(pt[0], pt[1]): return False\n"
            "            if self.ch is None and (len(self.pts) < cap or self.d >= 24):\n"
            "                self.pts.append(pt); return True\n"
            "            if self.ch is None:\n"
            "                mx = (self.x0 + self.x1) * 0.5; my = (self.y0 + self.y1) * 0.5\n"
            "                self.ch = [\n"
            "                    QNode(self.x0, self.y0, mx, my, self.d + 1),\n"
            "                    QNode(mx, self.y0, self.x1, my, self.d + 1),\n"
            "                    QNode(self.x0, my, mx, self.y1, self.d + 1),\n"
            "                    QNode(mx, my, self.x1, self.y1, self.d + 1),\n"
            "                ]\n"
            "                for old in self.pts:\n"
            "                    for c in self.ch:\n"
            "                        if c.insert(old): break\n"
            "                self.pts = []\n"
            "            for c in self.ch:\n"
            "                if c.insert(pt): return True\n"
            "            return False\n"
            "        def query(self, bx0: int, by0: int, bx1: int, by1: int, acc: List[Tuple[int, int]]) -> None:\n"
            "            if bx1 < self.x0 or bx0 > self.x1 or by1 < self.y0 or by0 > self.y1:\n"
            "                return\n"
            "            for x, y in self.pts:\n"
            "                if bx0 <= x <= bx1 and by0 <= y <= by1: acc.append((x, y))\n"
            "            if self.ch is not None:\n"
            "                for c in self.ch: c.query(bx0, by0, bx1, by1, acc)\n"
            "    root = QNode(0.0, 0.0, float(width), float(height), 0)\n"
            "    for p in points: root.insert(p)\n"
            "    out: List[List[Tuple[int, int]]] = []\n"
            "    for b in boxes:\n"
            "        acc: List[Tuple[int, int]] = []; root.query(*b, acc); acc.sort(); out.append(acc)\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_rtree_bbox_mbr_overlap",
        "data_structures",
        "medium",
        "2D Axis-Aligned Bounding-Box Spatial Index (`BVH` / Top-Down Median-Split `R-Tree`)",
        "Pack named 2D rectangles `{id: (x1, y1, x2, y2)}` into a top-down BVH/R-Tree split along the longest axis median centroid (`leaf_cap = 2`) and execute bounding-box overlap queries returning sorted colliding `id` lists!",
        "query_aabb_bvh_overlaps",
        "O(N log N) BVH build + O(log N + K) pruning",
        ["data-structures", "bvh", "r-tree", "collision-detection"],
        [
            "rects = {'r1': (0,0,4,4), 'r2': (3,3,7,7), 'r3': (10,10,12,12), 'r4': (1,1,2,2)}; assert query_aabb_bvh_overlaps(rects, [(2,2,5,5), (8,8,9,9), (11,11,15,15)]) == [['r1','r2','r4'], [], ['r3']]",
            "assert query_aabb_bvh_overlaps({}, [(0, 0, 1, 1)]) == [[]]",
            "assert query_aabb_bvh_overlaps({'a': (0,0,2,2)}, [(2,2,4,4)]) == [['a']]",
            "assert query_aabb_bvh_overlaps({'a': (0,0,1,1)}, [(5,5,6,6)]) == [[]]",
            "assert query_aabb_bvh_overlaps({'a': (0,0,1,1)}, []) == []",
        ],
        (
            "1. Compute tight Minimum Bounding Rectangle (`MBR`) enclosing each subtree.\n"
            "2. Longest-axis median-split invariant: recursively split item lists along whichever axis `(max_x - min_x)` or `(max_y - min_y)` has larger span at median midpoint so internal bounding boxes stay compact and avoid overlapping sister regions!\n"
            "3. Prune traversal cleanly whenever query `q_mbr` does not overlap node `mbr`.\n"
            "4. Complexity: O(N log N) build and sublinear overlap queries."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def query_aabb_bvh_overlaps(\n"
            "    rects: Dict[str, Tuple[int, int, int, int]],\n"
            "    queries: List[Tuple[int, int, int, int]],\n"
            ") -> List[List[str]]:\n"
            '    """Build median-split AABB BVH/R-Tree and return sorted overlapping rect IDs."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    if not rects:\n"
            "        return [[] for _ in queries]\n"
            "    items = list(rects.items())\n"
            "    class Node:\n"
            "        def __init__(self, mbr: Tuple[int, int, int, int], leaves=None, l=None, r=None) -> None:\n"
            "            self.mbr = mbr; self.leaves = leaves or []; self.l: Optional['Node'] = l; self.r: Optional['Node'] = r\n"
            "    def union_box(its: List[Tuple[str, Tuple[int, int, int, int]]]) -> Tuple[int, int, int, int]:\n"
            "        return (min(b[0] for _, b in its), min(b[1] for _, b in its), max(b[2] for _, b in its), max(b[3] for _, b in its))\n"
            "    def build(its: List[Tuple[str, Tuple[int, int, int, int]]]) -> Node:\n"
            "        mbr = union_box(its)\n"
            "        if len(its) <= 2: return Node(mbr, leaves=its)\n"
            "        dx = mbr[2] - mbr[0]; dy = mbr[3] - mbr[1]\n"
            "        axis = 0 if dx >= dy else 1\n"
            "        s_its = sorted(its, key=lambda it: it[1][axis] + it[1][axis + 2])\n"
            "        mid = len(s_its) // 2\n"
            "        return Node(mbr, l=build(s_its[:mid]), r=build(s_its[mid:]))\n"
            "    def overlap(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int]) -> bool:\n"
            "        return a[0] <= b[2] and a[2] >= b[0] and a[1] <= b[3] and a[3] >= b[1]\n"
            "    root = build(items)\n"
            "    def search(u: Optional[Node], q: Tuple[int, int, int, int], acc: List[str]) -> None:\n"
            "        if u is None or not overlap(u.mbr, q): return\n"
            "        for rid, box in u.leaves:\n"
            "            if overlap(box, q): acc.append(rid)\n"
            "        search(u.l, q, acc); search(u.r, q, acc)\n"
            "    out: List[List[str]] = []\n"
            "    for q in queries:\n"
            "        acc: List[str] = []; search(root, q, acc); acc.sort(); out.append(acc)\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_dancing_links_exact_cover",
        "backtracking_bitmask",
        "hard",
        "Knuth Algorithm X (`Exact Cover`) Solver with MRV Column Heuristic",
        "Given `num_cols: int` (`0..num_cols-1`) and binary matrix rows `rows: list[list[int]]` (column indices covered by each row), find the lexicographically first subset of row indices covering EVERY column exactly once using Algorithm X + Minimum Remaining Values column selection, returning `sorted_row_indices` or `None`.",
        "solve_exact_cover",
        "O(branching^D) MRV Algorithm X exact cover",
        ["backtracking", "exact-cover", "algorithm-x", "knuth"],
        [
            "assert solve_exact_cover(7, [[0,3,6],[0,3],[3,4,6],[2,4,5],[1,2,5,6],[1,6]]) == [1, 3, 5]",
            "assert solve_exact_cover(3, [[0, 1], [1, 2]]) is None",
            "assert solve_exact_cover(0, []) == []",
            "assert solve_exact_cover(3, [[0, 1, 2]]) == [0]",
            "assert solve_exact_cover(4, [[0, 1], [2, 3], [0, 2]]) == [0, 1]",
        ],
        (
            "1. Pre-index `row_masks[r]` and `col_to_rows[c]` (`set` of row IDs covering column `c`).\n"
            "2. MRV zero-branch pruning invariant: pick uncovered column `c` with fewest compatible candidate rows (`min_c len(cands)`); if ANY uncovered column has `0` compatible rows, prune immediately without branching!\n"
            "3. Bitmask column-cover check `(row_mask & covered) == 0` enforces exact non-overlap in `O(1)`.\n"
            "4. Complexity: exponential worst-case, sub-millisecond on structured N-Queens/Sudoku/Pentomino instances."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def solve_exact_cover(\n"
            "    num_cols: int, rows: List[List[int]]\n"
            ") -> Optional[List[int]]:\n"
            '    """Solve binary Exact Cover via Knuth Algorithm X with MRV column selection."""\n'
            "    if num_cols == 0:\n"
            "        return []\n"
            "    target = (1 << num_cols) - 1\n"
            "    rmasks = [sum(1 << c for c in r) for r in rows]\n"
            "    col_rows: List[List[int]] = [[] for _ in range(num_cols)]\n"
            "    for ri, r in enumerate(rows):\n"
            "        for c in r: col_rows[c].append(ri)\n"
            "    def dfs(covered: int, chosen: List[int]) -> Optional[List[int]]:\n"
            "        if covered == target:\n"
            "            return sorted(chosen)\n"
            "        best_c = -1; best_cands: List[int] = []\n"
            "        for c in range(num_cols):\n"
            "            if (covered >> c) & 1: continue\n"
            "            cands = [ri for ri in col_rows[c] if (rmasks[ri] & covered) == 0]\n"
            "            if not cands: return None\n"
            "            if best_c == -1 or len(cands) < len(best_cands):\n"
            "                best_c = c; best_cands = cands\n"
            "        for ri in best_cands:\n"
            "            res = dfs(covered | rmasks[ri], chosen + [ri])\n"
            "            if res is not None: return res\n"
            "        return None\n"
            "    return dfs(0, [])\n"
        ),
    ),
    _mk_mad(
        "w3_mad_sudoku_bitmask_mrv",
        "backtracking_bitmask",
        "medium",
        "9x9 Sudoku Solver Using 9-Bit Peer Bitmasks + MRV Heuristic",
        "Solve a `9x9` Sudoku puzzle (`0` = empty cell, `1..9` = clues) using O(1) row/col/box 9-bit bitmasks and Minimum Remaining Values cell selection, returning solved `9x9` grid or `None` if unsolvable!",
        "solve_sudoku_bitmask",
        "O(1)-per-step 9-bit MRV search",
        ["backtracking", "sudoku", "bitmask", "csp"],
        [
            "p = [[5,3,0,0,7,0,0,0,0],[6,0,0,1,9,5,0,0,0],[0,9,8,0,0,0,0,6,0],[8,0,0,0,6,0,0,0,3],[4,0,0,8,0,3,0,0,1],[7,0,0,0,2,0,0,0,6],[0,6,0,0,0,0,2,8,0],[0,0,0,4,1,9,0,0,5],[0,0,0,0,8,0,0,7,9]]; sol = solve_sudoku_bitmask(p); assert sol is not None and sol[0] == [5,3,4,6,7,8,9,1,2] and all(set(row) == set(range(1, 10)) for row in sol)",
            "bad = [[1,1]+[0]*7] + [[0]*9 for _ in range(8)]; assert solve_sudoku_bitmask(bad) is None",
            "full = [[((i*3 + i//3 + j) % 9) + 1 for j in range(9)] for i in range(9)]; assert solve_sudoku_bitmask(full) == full",
            "hard = [[0,0,0,0,0,0,0,0,0],[0,0,0,0,0,3,0,8,5],[0,0,1,0,2,0,0,0,0],[0,0,0,5,0,7,0,0,0],[0,0,4,0,0,0,1,0,0],[0,9,0,0,0,0,0,0,0],[5,0,0,0,0,0,0,7,3],[0,0,2,0,1,0,0,0,0],[0,0,0,0,4,0,0,0,9]]; sol = solve_sudoku_bitmask(hard); assert sol is not None and all(len(set(col)) == 9 for col in zip(*sol))",
            "p2 = [[1 if r==0 and c==0 else 0 for c in range(9)] for r in range(9)]; assert solve_sudoku_bitmask(p2)[0][0] == 1",
        ],
        (
            "1. Pre-populate 9-bit `row_m[9]`, `col_m[9]`, `box_m[9]` masks checking initial clue conflicts immediately.\n"
            "2. Minimum Remaining Values (MRV) invariant: scan empty cells computing legal mask `avail = 0x1FF & ~(row_m[r] | col_m[c] | box_m[b])`; picking the cell with smallest `avail.bit_count()` collapses branching factor dramatically and fails immediately on `avail == 0`!\n"
            "3. Iterate set bits via `lsb = avail & -avail` (`avail ^= lsb`).\n"
            "4. Complexity: microseconds on 9x9 Sudoku boards."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def solve_sudoku_bitmask(board: List[List[int]]) -> Optional[List[List[int]]]:\n"
            '    """Solve 9x9 Sudoku via 9-bit row/col/box masks and MRV heuristic."""\n'
            "    g = [row[:] for row in board]\n"
            "    rm = [0] * 9; cm = [0] * 9; bm = [0] * 9\n"
            "    empties: List[Tuple[int, int]] = []\n"
            "    for r in range(9):\n"
            "        for c in range(9):\n"
            "            v = g[r][c]\n"
            "            if v == 0: empties.append((r, c))\n"
            "            else:\n"
            "                bit = 1 << (v - 1); b = (r // 3) * 3 + (c // 3)\n"
            "                if (rm[r] & bit) or (cm[c] & bit) or (bm[b] & bit): return None\n"
            "                rm[r] |= bit; cm[c] |= bit; bm[b] |= bit\n"
            "    def dfs() -> bool:\n"
            "        best_i = -1; best_cnt = 10; best_avail = 0\n"
            "        for idx, (r, c) in enumerate(empties):\n"
            "            if g[r][c] != 0: continue\n"
            "            b = (r // 3) * 3 + (c // 3)\n"
            "            avail = 0x1FF & ~(rm[r] | cm[c] | bm[b])\n"
            "            cnt = avail.bit_count()\n"
            "            if cnt == 0: return False\n"
            "            if cnt < best_cnt:\n"
            "                best_i = idx; best_cnt = cnt; best_avail = avail\n"
            "                if cnt == 1: break\n"
            "        if best_i == -1: return True\n"
            "        r, c = empties[best_i]; b = (r // 3) * 3 + (c // 3); m = best_avail\n"
            "        while m:\n"
            "            lsb = m & -m; m ^= lsb\n"
            "            g[r][c] = lsb.bit_length()\n"
            "            rm[r] |= lsb; cm[c] |= lsb; bm[b] |= lsb\n"
            "            if dfs(): return True\n"
            "            g[r][c] = 0; rm[r] ^= lsb; cm[c] ^= lsb; bm[b] ^= lsb\n"
            "        return False\n"
            "    return g if dfs() else None\n"
        ),
    ),
    _mk_mad(
        "w3_mad_lru_k_cache_evict",
        "system_design",
        "medium",
        "Database Buffer Pool `LRU-K` (`K = 2`) Backward-`K`-Distance Page Replacement",
        "Simulate database `LRU-2` page replacement (`capacity: int`, `correlated_window=0`) over `requests: list[int]`: track the last `k` reference timestamps `hist[page][-k:]`; when evicting, choose resident page with SMALLEST `hist[p][0]` if `len(hist) == k` else INF distance (tie-break `< k`-access pages by oldest `hist[p][-1]`!), returning `(hits, sorted(resident))`.",
        "simulate_lru_k_cache",
        "O(R * C) exact backward-k eviction and O(C) space",
        ["database", "buffer-pool", "lru-k", "caching"],
        [
            "h, res = simulate_lru_k_cache(3, 2, [1, 1, 2, 2, 3, 4, 1, 2]); assert 1 in res and 2 in res and h >= 2",
            "assert simulate_lru_k_cache(2, 2, [1, 2, 1, 3, 4]) == (1, [1, 4])",
            "assert simulate_lru_k_cache(2, 2, []) == (0, [])",
            "assert simulate_lru_k_cache(1, 2, [5, 5, 6]) == (1, [6])",
            "h, res = simulate_lru_k_cache(3, 2, [1, 1, 2, 2, 3, 3, 4, 5, 1]); assert 1 in res and h >= 3",
        ],
        (
            "1. Append access step index `t` into bounded `hist[page]` (keeping latest `K` touches) even across evictions if desired or within active directory.\n"
            "2. Backward-K scan resistance invariant: pages accessed fewer than `K` times have backward K-distance `+infinity` (`priority = (0, hist[-1])`), so cold one-hit scans (`3, 4, 5`) get evicted BEFORE warm pages with two+ touches `(1, hist[-K])`, solving LRU sequential scan pollution!\n"
            "3. Evict minimum priority tuple `(1 if len == k else 0, hist[0] if len == k else hist[-1], page)`.\n"
            "4. Complexity: O(R * C) time and O(R) history."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Set, Tuple\n\n\n"
            "def simulate_lru_k_cache(\n"
            "    capacity: int, k: int, requests: List[int]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Simulate database LRU-K page replacement returning (hits, sorted_resident)."""\n'
            "    if capacity <= 0 or not requests:\n"
            "        return 0, []\n"
            "    res: Set[int] = set()\n"
            "    hist: Dict[int, Deque[int]] = defaultdict(lambda: deque(maxlen=max(1, k)))\n"
            "    hits = 0\n"
            "    for t, p in enumerate(requests):\n"
            "        hist[p].append(t)\n"
            "        if p in res:\n"
            "            hits += 1; continue\n"
            "        if len(res) >= capacity:\n"
            "            victim = min(\n"
            "                res,\n"
            "                key=lambda x: (1, hist[x][0], x) if len(hist[x]) >= k else (0, hist[x][-1], x),\n"
            "            )\n"
            "            res.remove(victim)\n"
            "        res.add(p)\n"
            "    return hits, sorted(res)\n"
        ),
    ),
    _mk_mad(
        "w3_mad_median_two_heaps_window",
        "heap_scheduling",
        "medium",
        "Sliding-Window Exact Median via Dual Lazy-Delete Heaps (`O(N log K)`)",
        "Compute the exact median (`float`) of every contiguous window of length `k` across `nums: list[int]` using two balanced heaps (`lo` max-heap of size `ceil(k/2)`, `hi` min-heap of size `floor(k/2)`) with a delayed-deletion frequency map!",
        "sliding_window_medians",
        "O(N log K) lazy-delete dual heaps",
        ["heap", "sliding-window", "median", "lazy-deletion"],
        [
            "assert sliding_window_medians([1, 3, -1, -3, 5, 3, 6, 7], 3) == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]",
            "assert sliding_window_medians([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]",
            "assert sliding_window_medians([], 3) == []",
            "assert sliding_window_medians([5], 1) == [5.0]",
            "assert sliding_window_medians([2, 1], 3) == []",
        ],
        (
            "1. Maintain `lo` (negated max-heap) and `hi` (min-heap) with logical sizes `sz_lo`, `sz_hi` and `dead` counter dict.\n"
            "2. Logical-size rebalance invariant: `prune(h)` pops ONLY stale elements at the top of `h`; keeping `sz_lo` equal to `sz_hi` or `sz_hi + 1` ensures the active median sits strictly at `-lo[0]` (odd `k`) or `(-lo[0] + hi[0]) / 2` (even `k`)!\n"
            "3. Track whether outgoing element came from `<= -lo[0]` or `hi`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import heapq\n"
            "from collections import Counter\n"
            "from typing import List\n\n\n"
            "def sliding_window_medians(nums: List[int], k: int) -> List[float]:\n"
            '    """Compute sliding-window medians in O(N log K) using lazy-delete dual heaps."""\n'
            "    if k <= 0 or k > len(nums):\n"
            "        return []\n"
            "    lo: List[int] = []; hi: List[int] = []; dead: Counter = Counter()\n"
            "    sz_lo = sz_hi = 0\n"
            "    def prune(h: List[int], neg: bool) -> None:\n"
            "        while h and dead[(-h[0] if neg else h[0])] > 0:\n"
            "            v = -heapq.heappop(h) if neg else heapq.heappop(h)\n"
            "            dead[v] -= 1\n"
            "    def rebalance() -> None:\n"
            "        nonlocal sz_lo, sz_hi\n"
            "        if sz_lo > sz_hi + 1:\n"
            "            heapq.heappush(hi, -heapq.heappop(lo)); sz_lo -= 1; sz_hi += 1; prune(lo, True)\n"
            "        elif sz_lo < sz_hi:\n"
            "            heapq.heappush(lo, -heapq.heappop(hi)); sz_lo += 1; sz_hi -= 1; prune(hi, False)\n"
            "    for i in range(k):\n"
            "        heapq.heappush(lo, -nums[i]); sz_lo += 1\n"
            "    for _ in range(k // 2):\n"
            "        heapq.heappush(hi, -heapq.heappop(lo)); sz_lo -= 1; sz_hi += 1\n"
            "    def cur_med() -> float:\n"
            "        return float(-lo[0]) if (k & 1) else (-lo[0] + hi[0]) * 0.5\n"
            "    out = [cur_med()]\n"
            "    for i in range(k, len(nums)):\n"
            "        in_v, out_v = nums[i], nums[i - k]\n"
            "        bal = 0\n"
            "        if out_v <= -lo[0]: bal -= 1\n"
            "        else: bal += 1\n"
            "        dead[out_v] += 1\n"
            "        if lo and in_v <= -lo[0]: heapq.heappush(lo, -in_v); bal += 1\n"
            "        else: heapq.heappush(hi, in_v); bal -= 1\n"
            "        if bal < 0:\n"
            "            prune(hi, False)\n"
            "            heapq.heappush(lo, -heapq.heappop(hi))\n"
            "        elif bal > 0:\n"
            "            prune(lo, True)\n"
            "            heapq.heappush(hi, -heapq.heappop(lo))\n"
            "        prune(lo, True); prune(hi, False)\n"
            "        out.append(cur_med())\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_cartesian_tree_lca",
        "trees",
        "medium",
        "Linear `O(N)` Min-Heap Cartesian Tree Construction from Array",
        "Construct the unique Min-Cartesian Tree of array `arr: list[int]` (`parent[i]` = index of parent, `-1` for root; min-heap priority + in-order traversal equals `arr`!) in `O(N)` using a monotonic increasing right-spine stack, returning `(root_idx, parent_list, left_child, right_child)`.",
        "build_cartesian_tree",
        "O(N) monotonic right-spine stack",
        ["trees", "cartesian-tree", "monotonic-stack", "rmq"],
        [
            "r, p, l, ri = build_cartesian_tree([3, 2, 6, 1, 9]); assert r == 3 and p == [1, 3, 1, -1, 3] and l[3] == 1 and ri[3] == 4",
            "assert build_cartesian_tree([]) == (-1, [], [], [])",
            "assert build_cartesian_tree([5]) == (0, [-1], [-1], [-1])",
            "r, p, l, ri = build_cartesian_tree([1, 2, 3]); assert r == 0 and ri == [1, 2, -1]",
            "r, p, l, ri = build_cartesian_tree([3, 2, 1]); assert r == 2 and l == [-1, 0, 1]",
        ],
        (
            "1. Scan left-to-right maintaining the rightmost downward spine in a stack.\n"
            "2. Right-spine splice invariant: pop nodes with `arr[top] > arr[i]` (`tie-break strictly smaller index earlier` -> `>` keeps earliest minimum as ancestor!), attaching the last popped node as `left_child[i]` and `i` as `right_child[stack[-1]]` in `O(1)` amortized!\n"
            "3. Derive `parent` links alongside `left`/`right` arrays.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def build_cartesian_tree(\n"
            "    arr: List[int]\n"
            ") -> Tuple[int, List[int], List[int], List[int]]:\n"
            '    """Build O(N) Min-Cartesian tree returning (root, parent, left, right)."""\n'
            "    n = len(arr)\n"
            "    if n == 0:\n"
            "        return -1, [], [], []\n"
            "    par = [-1] * n; lch = [-1] * n; rch = [-1] * n\n"
            "    stk: List[int] = []\n"
            "    for i, val in enumerate(arr):\n"
            "        last = -1\n"
            "        while stk and arr[stk[-1]] > val:\n"
            "            last = stk.pop()\n"
            "        if stk:\n"
            "            rch[stk[-1]] = i; par[i] = stk[-1]\n"
            "        if last != -1:\n"
            "            lch[i] = last; par[last] = i\n"
            "        stk.append(i)\n"
            "    return stk[0], par, lch, rch\n"
        ),
    ),
    _mk_mad(
        "w3_mad_centroid_forest_diameter",
        "trees",
        "easy",
        "Tree Diameter, Exact Longest Path Endpoints & Graph Centers (`1` or `2` Nodes)",
        "Compute the diameter (number of edges!), sorted endpoints `(u, v)` (or longest path), AND the sorted 1 or 2 center node(s) minimizing tree eccentricity on unweighted tree `0..n-1` (`edges: list[tuple[u, v]]`) in two BFS passes!",
        "tree_diameter_and_centers",
        "O(V) two-BFS tree diameter & midpoint centers",
        ["trees", "diameter", "tree-centers", "bfs"],
        [
            "diam, centers = tree_diameter_and_centers(5, [(0,1),(1,2),(2,3),(3,4)]); assert diam == 4 and centers == [2]",
            "diam, centers = tree_diameter_and_centers(4, [(0,1),(1,2),(2,3)]); assert diam == 3 and centers == [1, 2]",
            "assert tree_diameter_and_centers(1, []) == (0, [0])",
            "assert tree_diameter_and_centers(0, []) == (0, [])",
            "diam, centers = tree_diameter_and_centers(4, [(0,1),(0,2),(0,3)]); assert diam == 2 and centers == [0]",
        ],
        (
            "1. Run BFS from node `0` to locate farthest endpoint `A`.\n"
            "2. Double-BFS midpoint invariant: BFS from `A` finds global diameter endpoint `B` and exact parent chain `A -> ... -> B` of length `D`, whose exact middle vertex `[path[D//2]]` (or two middles `sorted([path[D//2], path[D//2 + 1]])` for odd `D`) are provably the tree centers!\n"
            "3. Handle `n <= 1` cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def tree_diameter_and_centers(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Compute unweighted tree diameter and 1-or-2 center nodes via two BFS passes."""\n'
            "    if n <= 0:\n"
            "        return 0, []\n"
            "    if n == 1:\n"
            "        return 0, [0]\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v); adj[v].append(u)\n"
            "    def bfs(s: int) -> Tuple[int, List[int], List[int]]:\n"
            "        dist = [-1] * n; par = [-1] * n; dist[s] = 0; q: Deque[int] = deque([s])\n"
            "        far = s\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            if dist[u] > dist[far]: far = u\n"
            "            for v in adj[u]:\n"
            "                if dist[v] == -1:\n"
            "                    dist[v] = dist[u] + 1; par[v] = u; q.append(v)\n"
            "        return far, dist, par\n"
            "    a, _, _ = bfs(0)\n"
            "    b, dist, par = bfs(a)\n"
            "    path: List[int] = []; cur = b\n"
            "    while cur != -1:\n"
            "        path.append(cur); cur = par[cur]\n"
            "    d = dist[b]\n"
            "    centers = [path[d // 2]] if (d % 2 == 0) else sorted([path[d // 2], path[d // 2 + 1]])\n"
            "    return d, centers\n"
        ),
    ),
    _mk_mad(
        "w3_mad_euler_tour_subtree_sum",
        "trees",
        "medium",
        "Iterative Euler-Tour Tree Flatten + Fenwick Subtree Sum & Vertex Update",
        "Given vertex values `vals: list[int]` on rooted tree `0` (`edges: list[tuple[u, v]]`), flatten subtrees into contiguous `[tin[u], tout[u]]` intervals using iterative DFS and answer `('add', u, delta)` and `('subtree_sum', u)` queries via a 1D Fenwick tree!",
        "run_euler_subtree_queries",
        "O((N + Q) log N) Euler tour + Fenwick BIT",
        ["trees", "euler-tour", "fenwick-tree", "subtree-queries"],
        [
            "assert run_euler_subtree_queries([1, 2, 3, 4, 5], [(0,1),(0,2),(1,3),(1,4)], [('subtree_sum', 1), ('add', 3, 10), ('subtree_sum', 1), ('subtree_sum', 0)]) == [11, 21, 25]",
            "assert run_euler_subtree_queries([7], [], [('subtree_sum', 0), ('add', 0, -2), ('subtree_sum', 0)]) == [7, 5]",
            "assert run_euler_subtree_queries([], [], []) == []",
            "assert run_euler_subtree_queries([1, 1, 1], [(0,1),(1,2)], [('subtree_sum', 2), ('subtree_sum', 0)]) == [1, 3]",
            "assert run_euler_subtree_queries([5, 5], [(0,1)], [('add', 1, 3), ('subtree_sum', 1)]) == [8]",
        ],
        (
            "1. Compute iterative pre-order entry/exit timestamps `tin[u]` and `tout[u]` (`0 <= tin[u] <= tout[u] < N`).\n"
            "2. Contiguous subtree interval invariant: every descendant `v` of `u` strictly satisfies `tin[u] <= tin[v] <= tout[u]`, mapping arbitrary tree subtrees to flat Fenwick prefix differences `pref(tout[u]) - pref(tin[u] - 1)`!\n"
            "3. Update BIT point `tin[u] + 1` on vertex add.\n"
            "4. Complexity: O(N + Q log N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_euler_subtree_queries(\n"
            "    vals: List[int], edges: List[Tuple[int, int]], ops: List[Tuple[Any, ...]]\n"
            ") -> List[int]:\n"
            '    """Process vertex-add and subtree-sum queries via iterative Euler tour + BIT."""\n'
            "    n = len(vals)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges: adj[u].append(v); adj[v].append(u)\n"
            "    tin = [0] * n; tout = [0] * n; t = -1\n"
            "    stk: List[Tuple[int, int, int]] = [(0, -1, 0)]\n"
            "    while stk:\n"
            "        u, p, state = stk.pop()\n"
            "        if state == 0:\n"
            "            t += 1; tin[u] = t\n"
            "            stk.append((u, p, 1))\n"
            "            for v in reversed(adj[u]):\n"
            "                if v != p: stk.append((v, u, 0))\n"
            "        else:\n"
            "            tout[u] = t\n"
            "    bit = [0] * (n + 1)\n"
            "    def add(i: int, d: int) -> None:\n"
            "        i += 1\n"
            "        while i <= n: bit[i] += d; i += i & -i\n"
            "    def pref(i: int) -> int:\n"
            "        s = 0; i += 1\n"
            "        while i > 0: s += bit[i]; i -= i & -i\n"
            "        return s\n"
            "    for u, v in enumerate(vals): add(tin[u], v)\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'add': add(tin[int(op[1])], int(op[2]))\n"
            "        elif op[0] == 'subtree_sum':\n"
            "            u = int(op[1])\n"
            "            out.append(pref(tout[u]) - pref(tin[u] - 1))\n"
            "    return out\n"
        ),
    ),
    _mk_mad(
        "w3_mad_min_mean_cycle_karp",
        "graphs",
        "hard",
        "Karp's `O(V E)` Minimum Mean-Weight Directed Cycle Finder",
        "Compute the minimum average edge weight `min_cycle (sum w / len(cycle))` across all directed cycles in weighted graph `edges: list[tuple[u, v, w]]` (`0..n-1`) using Karp's `O(V * E)` DP formula, returning `float` rounded to 6 decimals or `None` if DAG!",
        "karp_min_mean_cycle",
        "O(V * E) Karp min-max walk DP",
        ["graphs", "karps-algorithm", "minimum-mean-cycle", "dp"],
        [
            "assert karp_min_mean_cycle(3, [(0,1,1),(1,2,2),(2,0,3),(1,0,1)]) == 1.0",
            "assert karp_min_mean_cycle(3, [(0,1,2),(1,2,3)]) is None",
            "assert karp_min_mean_cycle(2, [(0,0,-4),(0,1,10)]) == -4.0",
            "assert karp_min_mean_cycle(0, []) is None",
            "assert karp_min_mean_cycle(4, [(0,1,2),(1,2,3),(2,0,4)]) == 3.0",
        ],
        (
            "1. Compute exact `n`-step shortest walk lengths `dp[k][v]` (`k = 0..n`) initialized with `dp[0][v] = 0` across all vertices simultaneously (eliminating reachability splits across disconnected SCCs!).\n"
            "2. Karp's min-max theorem invariant: global minimum cycle mean equals `min_{v: dp[n][v] < INF} max_{0 <= k < n, dp[k][v] < INF} (dp[n][v] - dp[k][v]) / (n - k)`, returning `None` iff `dp[n]` is entirely `INF` (acyclic DAG)!\n"
            "3. Handle negative edge weights cleanly.\n"
            "4. Complexity: O(V * E) time and O(V^2) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def karp_min_mean_cycle(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Optional[float]:\n"
            '    """Find minimum mean-weight directed cycle via Karps O(V*E) theorem."""\n'
            "    if n <= 0 or not edges:\n"
            "        return None\n"
            "    INF = 10 ** 18\n"
            "    dp = [[INF] * n for _ in range(n + 1)]\n"
            "    dp[0] = [0] * n\n"
            "    for k in range(1, n + 1):\n"
            "        prev, cur = dp[k - 1], dp[k]\n"
            "        for u, v, w in edges:\n"
            "            if prev[u] < INF // 2 and prev[u] + w < cur[v]:\n"
            "                cur[v] = prev[u] + w\n"
            "    ans = float('inf'); found = False\n"
            "    for v in range(n):\n"
            "        if dp[n][v] >= INF // 2: continue\n"
            "        found = True; mx = float('-inf')\n"
            "        for k in range(n):\n"
            "            if dp[k][v] < INF // 2:\n"
            "                mx = max(mx, (dp[n][v] - dp[k][v]) / (n - k))\n"
            "        if mx != float('-inf'): ans = min(ans, mx)\n"
            "    return round(ans, 6) if found else None\n"
        ),
    ),
    _mk_mad(
        "w3_mad_bipartite_odd_cycle",
        "graphs",
        "medium",
        "Bipartite Graph 2-Coloring with Explicit Odd-Cycle Certificate Witness",
        "Verify whether undirected graph `0..n-1` (`edges: list[tuple[u, v]]`) is bipartite: if bipartite, return `(True, colors_0_or_1)`; if NOT bipartite, extract an explicit minimal odd-length simple cycle `[v0, v1, ..., vk]` (`k` odd!) as an UNSAT certificate via BFS tree LCA!",
        "bipartite_or_odd_cycle",
        "O(V + E) BFS 2-coloring + LCA cycle trace",
        ["graphs", "bipartite", "odd-cycle", "certificate"],
        [
            "ok, res = bipartite_or_odd_cycle(4, [(0,1),(1,2),(2,3),(3,0)]); assert ok and res == [0, 1, 0, 1]",
            "ok, cyc = bipartite_or_odd_cycle(4, [(0,1),(1,2),(2,0),(2,3)]); assert not ok and len(cyc) == 3 and len(set(cyc)) == 3",
            "assert bipartite_or_odd_cycle(0, []) == (True, [])",
            "ok, cyc = bipartite_or_odd_cycle(2, [(0, 0)]); assert not ok and cyc == [0]",
            "ok, res = bipartite_or_odd_cycle(3, [(0, 1)]); assert ok and res[0] != res[1]",
        ],
        (
            "1. Run BFS coloring each unvisited component `0/1` storing BFS parent and depth.\n"
            "2. Even-distance conflict witness invariant: the first same-color conflict edge `(u, v)` in BFS has equal or ±1 depth, so walking `u` and `v` upward in the BFS tree to their Lowest Common Ancestor yields a guaranteed simple odd cycle `[u..lca..v]` with zero repeated vertices!\n"
            "3. Handle self-loops `(u, u)` directly returning `[u]`.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def bipartite_or_odd_cycle(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[bool, List[int]]:\n"
            '    """Return (True, 2_coloring) if bipartite, else (False, odd_simple_cycle)."""\n'
            "    if n <= 0:\n"
            "        return True, []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        if u == v: return False, [u]\n"
            "        adj[u].append(v); adj[v].append(u)\n"
            "    col = [-1] * n; par = [-1] * n; dep = [0] * n\n"
            "    for s in range(n):\n"
            "        if col[s] != -1: continue\n"
            "        col[s] = 0; q: Deque[int] = deque([s])\n"
            "        while q:\n"
            "            u = q.popleft()\n"
            "            for v in adj[u]:\n"
            "                if col[v] == -1:\n"
            "                    col[v] = col[u] ^ 1; par[v] = u; dep[v] = dep[u] + 1; q.append(v)\n"
            "                elif col[v] == col[u]:\n"
            "                    lu: List[int] = []; rv: List[int] = []\n"
            "                    a, b = u, v\n"
            "                    while dep[a] > dep[b]: lu.append(a); a = par[a]\n"
            "                    while dep[b] > dep[a]: rv.append(b); b = par[b]\n"
            "                    while a != b:\n"
            "                        lu.append(a); rv.append(b); a = par[a]; b = par[b]\n"
            "                    return False, lu + [a] + rv[::-1]\n"
            "    return True, col\n"
        ),
    ),
    _mk_mad(
        "w3_mad_top_k_frequent_bucket",
        "algorithms",
        "easy",
        "Linear `O(N)` Frequency-Bucket Top-K Elements Without Sorting",
        "Return the `k` most frequent elements from `nums: list[int]` in strict `O(N)` average time using frequency-indexed buckets (`buckets[freq]`), breaking equal-frequency ties deterministically by smaller value first!",
        "top_k_frequent_linear",
        "O(N) frequency-bucket sweep (tie-break ascending)",
        ["algorithms", "bucket-sort", "top-k", "counting"],
        [
            "assert top_k_frequent_linear([1, 1, 1, 2, 2, 3], 2) == [1, 2]",
            "assert top_k_frequent_linear([4, 4, 2, 2, 1, 1], 2) == [1, 2]",
            "assert top_k_frequent_linear([], 3) == []",
            "assert top_k_frequent_linear([7], 5) == [7]",
            "assert top_k_frequent_linear([5, 5, 6], 0) == []",
        ],
        (
            "1. Count frequencies in `Counter(nums)` in `O(N)`.\n"
            "2. Pigeonhole frequency-bucket invariant: since `1 <= freq <= N`, indexing items into `buckets[freq]` and scanning downward `N..1` skips comparison sorting (`O(U log U)`) while sorting only within populated tie-breaking buckets!\n"
            "3. Clamp cleanly when `k > len(unique)`.\n"
            "4. Complexity: O(N) expected time and O(N) space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List\n\n\n"
            "def top_k_frequent_linear(nums: List[int], k: int) -> List[int]:\n"
            '    """Return top-k frequent elements via frequency buckets (smaller value breaks ties)."""\n'
            "    if not nums or k <= 0:\n"
            "        return []\n"
            "    cnt = Counter(nums)\n"
            "    buckets: List[List[int]] = [[] for _ in range(len(nums) + 1)]\n"
            "    for v, f in cnt.items(): buckets[f].append(v)\n"
            "    out: List[int] = []\n"
            "    for f in range(len(nums), 0, -1):\n"
            "        if not buckets[f]: continue\n"
            "        for v in sorted(buckets[f]):\n"
            "            out.append(v)\n"
            "            if len(out) == k: return out\n"
            "    return out\n"
        ),
    ),
]
