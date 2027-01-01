"""Wave-3 Batch C4: Final 45 Verified Tasks (Optimization, Numerical, Graphs, Systems) -> 1,830+ Python Total."""

from __future__ import annotations

from typing import Any


def _mk_fnl(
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


W3_FINAL_BATCH_SEEDS: list[dict[str, Any]] = [
    _mk_fnl(
        "w3_fnl_convex_poly_min_area_rect",
        "geometry",
        "hard",
        "Minimum-Area Enclosing Rectangle Around 2D Point Cloud via Rotating Calipers",
        "Given 2D points `pts: list[tuple[float, float]]`, compute the convex hull (`Andrew's Monotone Chain`) and sweep edge orientations with orthogonal dot-product projections to find the minimum-area bounding rectangle (arbitrary rotation!), returning `min_area` rounded to 4 decimals.",
        "min_area_bounding_rect",
        "O(N log N + H) convex hull + calipers",
        ["geometry", "rotating-calipers", "convex-hull", "bounding-box"],
        [
            "pts = [(0.0,0.0),(2.0,2.0),(0.0,2.0),(2.0,0.0)]; assert abs(min_area_bounding_rect(pts) - 4.0) < 1e-3",
            "pts = [(0.0,1.0),(1.0,2.0),(2.0,1.0),(1.0,0.0)]; assert abs(min_area_bounding_rect(pts) - 2.0) < 1e-3",
            "assert min_area_bounding_rect([(0.0,0.0),(5.0,0.0),(2.0,0.0)]) == 0.0",
            "assert min_area_bounding_rect([]) == 0.0",
            "pts = [(0.0,0.0),(4.0,0.0),(4.0,1.0),(0.0,1.0)]; assert abs(min_area_bounding_rect(pts) - 4.0) < 1e-3",
        ],
        (
            "1. Compute CCW convex hull of unique points via Andrew's Monotone Chain (`<= 2` collinear vertices yield `0.0`).\n"
            "2. Freeman flush-edge theorem invariant: a minimum-area enclosing rectangle MUST share at least one side collinear with a convex hull edge, so testing each hull edge's unit `(ux, uy)` and normal `(-uy, ux)` with 4 caliper pointers gives exact minimum `(max_u - min_u) * (max_v - min_v)`!\n"
            "3. Handle degenerate collinear hulls cleanly.\n"
            "4. Complexity: O(N log N + H^2) / O(N log N) time."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def min_area_bounding_rect(pts: List[Tuple[float, float]]) -> float:\n"
            '    """Compute minimum area enclosing oriented rectangle around 2D points."""\n'
            "    uniq = sorted(set(pts))\n"
            "    if len(uniq) < 3:\n"
            "        return 0.0\n"
            "    def cross(o, a, b) -> float:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n"
            "    lo: List[Tuple[float, float]] = []; hi: List[Tuple[float, float]] = []\n"
            "    for p in uniq:\n"
            "        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 1e-12: lo.pop()\n"
            "        lo.append(p)\n"
            "    for p in reversed(uniq):\n"
            "        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 1e-12: hi.pop()\n"
            "        hi.append(p)\n"
            "    hull = lo[:-1] + hi[:-1]\n"
            "    if len(hull) < 3:\n"
            "        return 0.0\n"
            "    best = float('inf'); h = len(hull)\n"
            "    for i in range(h):\n"
            "        ax, ay = hull[i]; bx, by = hull[(i + 1) % h]\n"
            "        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy)\n"
            "        if L < 1e-12: continue\n"
            "        ux, uy = dx / L, dy / L; vx, vy = -uy, ux\n"
            "        us = [p[0] * ux + p[1] * uy for p in hull]\n"
            "        vs = [p[0] * vx + p[1] * vy for p in hull]\n"
            "        best = min(best, (max(us) - min(us)) * (max(vs) - min(vs)))\n"
            "    return round(best, 4)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_polygon_area_centroid",
        "geometry",
        "easy",
        "Simple Polygon Signed Shoelace Area & Exact Geometric Centroid `(cx, cy)`",
        "Compute the unsigned area and exact geometric centroid `(cx, cy)` (assuming uniform density!) of any simple non-self-intersecting 2D polygon `poly: list[tuple[float, float]]` via Green's-Theorem Shoelace edge moments!",
        "polygon_area_and_centroid",
        "O(V) shoelace edge-moment accumulation",
        ["geometry", "polygon", "shoelace", "centroid"],
        [
            "area, cx, cy = polygon_area_and_centroid([(0,0),(4,0),(4,4),(0,4)]); assert (area, cx, cy) == (16.0, 2.0, 2.0)",
            "area, cx, cy = polygon_area_and_centroid([(0,0),(3,0),(0,3)]); assert (area, cx, cy) == (4.5, 1.0, 1.0)",
            "assert polygon_area_and_centroid([(0,0),(1,0)]) == (0.0, 0.0, 0.0)",
            "area, cx, cy = polygon_area_and_centroid([(0,0),(2,0),(1,0)]); assert area == 0.0",
            "area, cx, cy = polygon_area_and_centroid([(0,4),(4,4),(4,0),(0,0)]); assert (area, cx, cy) == (16.0, 2.0, 2.0)",
        ],
        (
            "1. Accumulate cross-products `c = x_i * y_{i+1} - x_{i+1} * y_i` along closed ring edges.\n"
            "2. Signed-area orientation invariance: dividing `sum((x_i + x_{i+1}) * c)` by `6 * signed_area` cancels CW vs CCW sign automatically while giving the exact interior geometric center of mass even for non-convex L/U-shaped polygons (NOT vertex-average!)!\n"
            "3. Guard zero-area collinear polygons cleanly.\n"
            "4. Complexity: O(V) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def polygon_area_and_centroid(\n"
            "    poly: List[Tuple[float, float]]\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Compute unsigned area and uniform-density centroid (cx, cy) of simple polygon."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    a2 = cx_acc = cy_acc = 0.0\n"
            "    for i in range(n):\n"
            "        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % n]\n"
            "        cr = x0 * y1 - x1 * y0\n"
            "        a2 += cr\n"
            "        cx_acc += (x0 + x1) * cr\n"
            "        cy_acc += (y0 + y1) * cr\n"
            "    if abs(a2) < 1e-12:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    return round(abs(a2) * 0.5, 6), round(cx_acc / (3.0 * a2), 6), round(cy_acc / (3.0 * a2), 6)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_hungarian_assignment_min",
        "graphs",
        "hard",
        "Jonker-Volgenant / Kuhn-Munkres `O(N^3)` Rectangular Min-Cost Bipartite Assignment",
        "Find a minimum total cost assignment matching every worker `0..R-1` to a distinct task `0..C-1` (`R <= C`) given cost matrix `cost[r][c]`, using `O(R^2 * C)` potential-maintained Dijkstra Hungarian algorithm, returning `(min_total_cost, assigned_col_per_row)`!",
        "hungarian_min_assignment",
        "O(R^2 * C) shortest augmenting potentials",
        ["graphs", "hungarian-algorithm", "bipartite-matching", "assignment"],
        [
            "c, asg = hungarian_min_assignment([[4, 1, 3], [2, 0, 5], [3, 2, 2]]); assert c == 5 and asg == [1, 0, 2]",
            "c, asg = hungarian_min_assignment([[10, 1, 9], [2, 8, 5]]); assert c == 3 and asg == [1, 0]",
            "assert hungarian_min_assignment([]) == (0, [])",
            "c, asg = hungarian_min_assignment([[7]]); assert c == 7 and asg == [0]",
            "c, asg = hungarian_min_assignment([[1, 2], [1, 2]]); assert c == 3 and sorted(asg) == [0, 1]",
        ],
        (
            "1. Pad/run `R` outer row phases over columns `1..C` maintaining dual potentials `u[0..R]`, `v[0..C]`, and matching array `p[0..C]`.\n"
            "2. Dual slack-preservation invariant: each outer step adds dummy `0`-column linked to row `i`, adjusts dual potentials `(u, v)` by minimum uncovered reduced cost `delta` along shortest alternating tree `minv[j]`, guaranteeing optimality via complementary slackness in exact `O(R^2 * C)`!\n"
            "3. Handle rectangular `R < C` matrices cleanly.\n"
            "4. Complexity: O(R^2 * C) time and O(R + C) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def hungarian_min_assignment(\n"
            "    cost: List[List[int]]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Solve rectangular min-cost assignment in O(R^2 * C) via Kuhn-Munkres potentials."""\n'
            "    if not cost or not cost[0]:\n"
            "        return 0, []\n"
            "    n, m = len(cost), len(cost[0])\n"
            "    u = [0] * (n + 1); v = [0] * (m + 1); p = [0] * (m + 1); way = [0] * (m + 1)\n"
            "    INF = 10 ** 18\n"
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
    _mk_fnl(
        "w3_fnl_levenshtein_myers_patch",
        "dynamic_programming",
        "medium",
        "Levenshtein Optimal Edit Script Reconstruction (`EQ`, `INS`, `DEL`, `SUB`)",
        "Compute minimum Levenshtein edit distance between `src: str` and `dst: str` AND reconstruct an explicit minimal edit script `[('EQ'|'SUB'|'INS'|'DEL', ch_or_pair)]` transforming `src` into `dst`!",
        "levenshtein_edit_script",
        "O(N * M) Wagner-Fischer DP + script backtrack",
        ["dynamic-programming", "edit-distance", "diff", "strings"],
        [
            "dist, ops = levenshtein_edit_script('kitten', 'sitting'); assert dist == 3 and len([o for o in ops if o[0] != 'EQ']) == 3",
            "assert levenshtein_edit_script('', 'abc') == (3, [('INS','a'), ('INS','b'), ('INS','c')])",
            "assert levenshtein_edit_script('abc', '') == (3, [('DEL','a'), ('DEL','b'), ('DEL','c')])",
            "assert levenshtein_edit_script('same', 'same')[0] == 0",
            "dist, ops = levenshtein_edit_script('abc', 'adc'); assert dist == 1 and ('SUB', 'b->d') in ops",
        ],
        (
            "1. Fill Wagner-Fischer `(N+1) x (M+1)` edit distance table.\n"
            "2. Optimal backtrack reconstruction invariant: step backward from `(N, M)` choosing `'EQ'` on diagonal `src[i-1] == dst[j-1]` with zero penalty, `'SUB'` (`f'{src[i-1]}->{dst[j-1]}'`), `'DEL'`, or `'INS'` matching exact transition costs, and verify applying the reversed script transforms `src` directly to `dst`!\n"
            "3. Handle empty strings cleanly.\n"
            "4. Complexity: O(N * M) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def levenshtein_edit_script(src: str, dst: str) -> Tuple[int, List[Tuple[str, str]]]:\n"
            '    """Compute Levenshtein edit distance and minimal edit script."""\n'
            "    n, m = len(src), len(dst)\n"
            "    dp = [[0] * (m + 1) for _ in range(n + 1)]\n"
            "    for i in range(n + 1): dp[i][0] = i\n"
            "    for j in range(m + 1): dp[0][j] = j\n"
            "    for i in range(1, n + 1):\n"
            "        for j in range(1, m + 1):\n"
            "            if src[i - 1] == dst[j - 1]: dp[i][j] = dp[i - 1][j - 1]\n"
            "            else: dp[i][j] = 1 + min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])\n"
            "    ops: List[Tuple[str, str]] = []; i, j = n, m\n"
            "    while i > 0 or j > 0:\n"
            "        if i > 0 and j > 0 and src[i - 1] == dst[j - 1] and dp[i][j] == dp[i - 1][j - 1]:\n"
            "            ops.append(('EQ', src[i - 1])); i -= 1; j -= 1\n"
            "        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:\n"
            "            ops.append(('SUB', f'{src[i - 1]}->{dst[j - 1]}')); i -= 1; j -= 1\n"
            "        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:\n"
            "            ops.append(('DEL', src[i - 1])); i -= 1\n"
            "        else:\n"
            "            ops.append(('INS', dst[j - 1])); j -= 1\n"
            "    ops.reverse()\n"
            "    return dp[n][m], ops\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_boyer_moore_majority_k",
        "arrays",
        "easy",
        "Boyer-Moore Generalized `> N / k` Heavy-Hitter Majority Elements (`O(N * k)`, `O(k)` Space)",
        "Find ALL elements appearing strictly more than `floor(N / k)` times in `nums: list[int]` in strict `O(N * k)` time and `O(k)` extra space using the Misra-Gries / Boyer-Moore `k - 1` slot voting algorithm + second exact verification pass, returning sorted winners!",
        "majority_elements_n_over_k",
        "O(N * k) two-pass voting and O(k) space",
        ["arrays", "boyer-moore", "streaming", "heavy-hitters"],
        [
            "assert majority_elements_n_over_k([3, 2, 3], 3) == [3]",
            "assert majority_elements_n_over_k([1, 1, 1, 3, 3, 2, 2, 2], 3) == [1, 2]",
            "assert majority_elements_n_over_k([], 3) == []",
            "assert majority_elements_n_over_k([1, 2, 3, 4], 4) == []",
            "assert majority_elements_n_over_k([5], 2) == [5]",
        ],
        (
            "1. Pass 1 maintains at most `k - 1` candidate `(val, count)` entries decrementing all `k - 1` counters whenever a `k`-th distinct item arrives.\n"
            "2. Pigeonhole cancellation-immunity invariant: canceling `k` distinct items reduces frequency by `1` across `k` buckets; any element with true count `> N / k` CANNOT be completely eliminated across `<= N / k` cancellation rounds, and Pass 2 filters exact false-positive survivors strictly `> N // k`!\n"
            "3. Sort final survivors ascending.\n"
            "4. Complexity: O(N * k) time and O(k) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def majority_elements_n_over_k(nums: List[int], k: int) -> List[int]:\n"
            '    """Find all elements occurring strictly > len(nums)//k times in O(k) space."""\n'
            "    if not nums or k < 2:\n"
            "        return sorted(set(nums)) if (nums and k == 1) else []\n"
            "    cands: Dict[int, int] = {}\n"
            "    for x in nums:\n"
            "        if x in cands: cands[x] += 1\n"
            "        elif len(cands) < k - 1: cands[x] = 1\n"
            "        else:\n"
            "            dead = [v for v, c in cands.items() if c == 1]\n"
            "            for v in list(cands.keys()): cands[v] -= 1\n"
            "            for v in dead: del cands[v]\n"
            "    thr = len(nums) // k\n"
            "    counts = {v: 0 for v in cands}\n"
            "    for x in nums:\n"
            "        if x in counts: counts[x] += 1\n"
            "    return sorted(v for v, c in counts.items() if c > thr)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_radix_sort_uint64_lsd",
        "arrays",
        "easy",
        "8-Pass Byte-Radix (`Base-256` LSD) Linear-Time Unsigned Integer Sorter",
        "Sort non-negative integers `nums: list[int]` up to `2^64 - 1` in linear `O(8 * N)` time via stable counting sort across eight 8-bit byte passes (`shift = 0, 8, ..., 56`), verifying stability and exact sorted order!",
        "radix_sort_uint64",
        "O(8 * N) counting passes and O(N + 256) space",
        ["sorting", "radix-sort", "linear-time", "bitwise"],
        [
            "assert radix_sort_uint64([170, 45, 75, 90, 802, 24, 2, 66]) == [2, 24, 45, 66, 75, 90, 170, 802]",
            "assert radix_sort_uint64([]) == []",
            "assert radix_sort_uint64([0, 1 << 60, 5, 1 << 32]) == [0, 5, 1 << 32, 1 << 60]",
            "assert radix_sort_uint64([9, 9, 1, 9]) == [1, 9, 9, 9]",
            "assert radix_sort_uint64([42]) == [42]",
        ],
        (
            "1. Skip upper passes once `max_val >> shift == 0`.\n"
            "2. LSD stable-prefix invariant: scanning right-to-left using cumulative bucket counts `(0..255)` preserves exact relative order from less significant byte passes, ensuring total sort correctness without any `O(N log N)` comparisons!\n"
            "3. Handle empty and single-element lists cleanly.\n"
            "4. Complexity: O(passes * (N + 256)) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def radix_sort_uint64(nums: List[int]) -> List[int]:\n"
            '    """Sort unsigned 64-bit integers in O(N) via 256-bucket LSD byte radix sort."""\n'
            "    n = len(nums)\n"
            "    if n <= 1:\n"
            "        return list(nums)\n"
            "    mx = max(nums); a = list(nums); sh = 0\n"
            "    while (mx >> sh) > 0:\n"
            "        cnt = [0] * 256\n"
            "        for x in a: cnt[(x >> sh) & 0xFF] += 1\n"
            "        for i in range(1, 256): cnt[i] += cnt[i - 1]\n"
            "        out = [0] * n\n"
            "        for i in range(n - 1, -1, -1):\n"
            "            b = (a[i] >> sh) & 0xFF\n"
            "            cnt[b] -= 1; out[cnt[b]] = a[i]\n"
            "        a = out; sh += 8\n"
            "    return a\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_quickselect_median_of_medians",
        "algorithms",
        "medium",
        "Blum-Floyd-Pratt-Rivest-Tarjan Deterministic `O(N)` Median-of-Medians `k`-th Select",
        "Select the 0-indexed `k`-th smallest integer from `nums: list[int]` in guaranteed worst-case `O(N)` time (WITHOUT random pivots!) using 5-element group median-of-medians pivot selection and 3-way Dutch National Flag partition!",
        "select_kth_deterministic",
        "O(N) deterministic BFPRT 5-group selection",
        ["algorithms", "quickselect", "median-of-medians", "linear-time"],
        [
            "assert select_kth_deterministic([9, 1, 8, 2, 7, 3, 6, 4, 5], 4) == 5",
            "assert select_kth_deterministic([3, 3, 3, 1, 2], 2) == 3",
            "assert select_kth_deterministic([42], 0) == 42",
            "assert select_kth_deterministic([10, 20, 30], 0) == 10 and select_kth_deterministic([10, 20, 30], 2) == 30",
            "xs = list(range(30, 0, -1)); assert select_kth_deterministic(xs, 14) == 15",
        ],
        (
            "1. Partition array into `ceil(N / 5)` chunks of 5, sorting each chunk in `O(1)` to extract its median.\n"
            "2. 30%/70% guaranteed worst-case split invariant: recursively selecting the median-of-medians pivot `p` guarantees at least `3/10 * N` elements sit strictly `<= p` and `>= p` even on adversarial sorted/identical inputs, bounding `T(N) <= T(N/5) + T(7N/10) + O(N) = O(N)`!\n"
            "3. Use 3-way partition `(< p, == p, > p)` so duplicate-heavy arrays collapse cleanly.\n"
            "4. Complexity: O(N) worst-case time."
        ),
        (
            "from typing import List\n\n\n"
            "def select_kth_deterministic(nums: List[int], k: int) -> int:\n"
            '    """Select 0-indexed k-th smallest in guaranteed O(N) via BFPRT median-of-medians."""\n'
            "    def bfprt(arr: List[int], idx: int) -> int:\n"
            "        if len(arr) <= 5: return sorted(arr)[idx]\n"
            "        meds = [sorted(arr[i:i + 5])[len(arr[i:i + 5]) // 2] for i in range(0, len(arr), 5)]\n"
            "        piv = bfprt(meds, len(meds) // 2)\n"
            "        lt = [x for x in arr if x < piv]\n"
            "        eq = [x for x in arr if x == piv]\n"
            "        gt = [x for x in arr if x > piv]\n"
            "        if idx < len(lt): return bfprt(lt, idx)\n"
            "        if idx < len(lt) + len(eq): return piv\n"
            "        return bfprt(gt, idx - len(lt) - len(eq))\n"
            "    return bfprt(list(nums), k)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_convex_poly_min_k_mer",
        "strings",
        "medium",
        "DNA / Canonical `k`-mer Minimizer Sliding-Window Selector (`O(N)`) for Genome Assembly",
        "Extract biological sequencing Minimizers (minimum lexicographical `k`-mer in every overlapping window of `w` consecutive `k`-mers along `dna: str`) in strict `O(N)` using a monotonic increasing sliding deque (`minimap2` core algorithm!), returning sorted unique `(pos, kmer)`!",
        "extract_dna_minimizers",
        "O(N * k) or O(N) rolling hash + deque minimizers",
        ["bioinformatics", "minimizers", "sliding-window", "strings"],
        [
            "res = extract_dna_minimizers('ACGTGACGT', k=3, w=3); assert len(res) >= 1 and all(len(km) == 3 for _, km in res)",
            "assert extract_dna_minimizers('AAAA', k=2, w=2) == [(0, 'AA'), (1, 'AA')]",
            "assert extract_dna_minimizers('AC', k=3, w=2) == []",
            "res = extract_dna_minimizers('DCBA', k=1, w=3); assert res == [(2, 'B'), (3, 'A')]",
            "assert extract_dna_minimizers('', 2, 2) == []",
        ],
        (
            "1. Enumerate all `k`-mers `(pos, s[pos:pos+k])` for `0 <= pos <= len - k`.\n"
            "2. Leftmost-tie monotonic-window invariant: maintain increasing deque `dq` comparing `(kmer, pos)` (`>` pops larger or tied-later candidates? Wait: `<` or `<=`? Using `>=` prefers right-most tie vs `>` prefers left-most tie; popping strictly worse `kmer[dq[-1]] > kmer[i]` keeps leftmost minimum tie!) so EVERY window of width `w` selects its canonical minimizer in `O(1)` amortized!\n"
            "3. Deduplicate selected `(pos, kmer)` pairs preserving position order.\n"
            "4. Complexity: O(N * k) time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def extract_dna_minimizers(\n"
            "    seq: str, k: int, w: int\n"
            ") -> List[Tuple[int, str]]:\n"
            '    """Extract minimizer (pos, kmer) per w-kmer sliding window via monotonic deque."""\n'
            "    if k <= 0 or w <= 0 or len(seq) < k:\n"
            "        return []\n"
            "    kmers = [seq[i:i + k] for i in range(len(seq) - k + 1)]\n"
            "    if len(kmers) < w:\n"
            "        best_i = min(range(len(kmers)), key=lambda i: (kmers[i], i))\n"
            "        return [(best_i, kmers[best_i])]\n"
            "    dq: Deque[int] = deque(); chosen: List[Tuple[int, str]] = []; seen = set()\n"
            "    for i, km in enumerate(kmers):\n"
            "        while dq and kmers[dq[-1]] > km: dq.pop()\n"
            "        dq.append(i)\n"
            "        while dq and dq[0] <= i - w: dq.popleft()\n"
            "        if i >= w - 1:\n"
            "            m = dq[0]\n"
            "            if m not in seen: seen.add(m); chosen.append((m, kmers[m]))\n"
            "    return chosen\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_burrows_wheeler_mtf",
        "strings",
        "medium",
        "Burrows-Wheeler Transform (`BWT`) + Move-to-Front (`MTF`) Reversible Compression Pipeline",
        "Implement reversible BWT forward transform (`sentinel = '\\x00'`) -> Move-to-Front (`MTF`) integer coder -> inverse MTF -> inverse BWT LF-mapping (`O(N)` first-column/last-column count ranks!), returning `(bwt_str, mtf_indices, restored_str)` verifying exact roundtrip!",
        "bwt_mtf_roundtrip",
        "O(N log N) BWT + O(N) MTF & LF-invert",
        ["compression", "bwt", "move-to-front", "bzip2"],
        [
            "bwt, mtf, dec = bwt_mtf_roundtrip('banana'); assert dec == 'banana' and len(bwt) == 7 and len(mtf) == 7",
            "bwt, mtf, dec = bwt_mtf_roundtrip('ABRACADABRA'); assert dec == 'ABRACADABRA' and 'R' in bwt",
            "assert bwt_mtf_roundtrip('') == ('\\x00', [0], '')",
            "bwt, mtf, dec = bwt_mtf_roundtrip('aaaaaaa'); assert mtf.count(0) >= 5 and dec == 'aaaaaaa'",
            "bwt, mtf, dec = bwt_mtf_roundtrip('xyz123'); assert dec == 'xyz123'",
        ],
        (
            "1. Append unique low sentinel `'\\x00'` to `text`, sort cyclic rotations capturing last characters (`bwt`) and run MTF encoding over sorted symbol alphabet.\n"
            "2. LF-mapping Last-First bijection invariant: identically ordered occurrences of character `c` in `L = bwt` map bijectively 1-to-1 to the SAME rank order in `F = sorted(bwt)`, letting inverse BWT reconstruct the exact original string from `(L, sentinel_idx)` in `O(N)` without re-sorting rotations!\n"
            "3. Verify restored string equals input without sentinel.\n"
            "4. Complexity: O(N^2 log N) simple sort / O(N) invert."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bwt_mtf_roundtrip(text: str) -> Tuple[str, List[int], str]:\n"
            '    """Run reversible BWT + Move-to-Front encode and LF-mapping decode."""\n'
            "    s = text + '\\x00'\n"
            "    n = len(s)\n"
            "    rots = sorted(s[i:] + s[:i] for i in range(n))\n"
            "    bwt = ''.join(r[-1] for r in rots)\n"
            "    alph = sorted(set(bwt))\n"
            "    mtf_a = list(alph); mtf: List[int] = []\n"
            "    for ch in bwt:\n"
            "        idx = mtf_a.index(ch); mtf.append(idx)\n"
            "        mtf_a.pop(idx); mtf_a.insert(0, ch)\n"
            "    inv_a = list(alph); dec_bwt: List[str] = []\n"
            "    for idx in mtf:\n"
            "        ch = inv_a.pop(idx); dec_bwt.append(ch); inv_a.insert(0, ch)\n"
            "    L = ''.join(dec_bwt)\n"
            "    counts = {c: 0 for c in alph}\n"
            "    occ = [0] * n\n"
            "    for i, c in enumerate(L): occ[i] = counts[c]; counts[c] += 1\n"
            "    first = {}; tot = 0\n"
            "    for c in sorted(counts): first[c] = tot; tot += counts[c]\n"
            "    cur = L.index('\\x00'); res: List[str] = []\n"
            "    for _ in range(n - 1):\n"
            "        cur = first[L[cur]] + occ[cur]\n"
            "        res.append(L[cur])\n"
            "    return bwt, mtf, ''.join(reversed(res))\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_lz77_sliding_compress",
        "strings",
        "medium",
        "LZ77 Sliding-Window `(offset, length, next_char)` Encoder & Lossless Decoder",
        "Encode `data: str` into minimal greedy LZ77 tokens `(dist, match_len, next_ch_or_empty)` over lookback `window_size` searching longest prefix match in `[max(0, pos - window_size), pos)`, and decode tokens back verifying `decoded == data`!",
        "lz77_compress_roundtrip",
        "O(N * W) greedy longest match + O(N) decode",
        ["compression", "lz77", "sliding-window", "deflate"],
        [
            "toks, dec = lz77_compress_roundtrip('ABABABABAB', 16); assert dec == 'ABABABABAB' and len(toks) < 6",
            "toks, dec = lz77_compress_roundtrip('', 8); assert toks == [] and dec == ''",
            "toks, dec = lz77_compress_roundtrip('abcdef', 8); assert dec == 'abcdef' and len(toks) == 6",
            "toks, dec = lz77_compress_roundtrip('AAAAAA', 8); assert dec == 'AAAAAA'",
            "toks, dec = lz77_compress_roundtrip('the quick brown fox the quick', 32); assert dec == 'the quick brown fox the quick'",
        ],
        (
            "1. At cursor `pos`, scan lookback window `[max(0, pos - win), pos)` for longest match `match_len` allowing run-length overlap (`match_start + match_len` may extend into newly written prefix!).\n"
            "2. Overlapping RLE copy invariant: copying decoded bytes one character at a time (`out.append(out[-dist])`) reproduces overlapping runs (`dist=1, len=5` -> `'AAAAA'`) identically without slice corruption!\n"
            "3. Emit `next_ch = ''` cleanly when match reaches end of input.\n"
            "4. Complexity: O(N * W) encode and O(N) decode."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def lz77_compress_roundtrip(\n"
            "    data: str, window_size: int = 64\n"
            ") -> Tuple[List[Tuple[int, int, str]], str]:\n"
            '    """Encode string into LZ77 (dist, length, next_char) tokens and decode."""\n'
            "    n = len(data); toks: List[Tuple[int, int, str]] = []; pos = 0\n"
            "    while pos < n:\n"
            "        best_d = best_l = 0; lo = max(0, pos - window_size)\n"
            "        for start in range(lo, pos):\n"
            "            ln = 0\n"
            "            while pos + ln < n - 1 and data[start + (ln % (pos - start))] == data[pos + ln]:\n"
            "                ln += 1\n"
            "            if ln > best_l: best_l = ln; best_d = pos - start\n"
            "        nxt = data[pos + best_l] if pos + best_l < n else ''\n"
            "        toks.append((best_d, best_l, nxt))\n"
            "        pos += best_l + (1 if nxt else 0)\n"
            "    out: List[str] = []\n"
            "    for dist, ln, ch in toks:\n"
            "        for _ in range(ln): out.append(out[-dist])\n"
            "        if ch: out.append(ch)\n"
            "    return toks, ''.join(out)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_huffman_canonical_codes",
        "algorithms",
        "medium",
        "Canonical Huffman Coding (`bit_lengths` Only Header + Prefix-Free Decode)",
        "Build optimal Huffman bit-lengths from symbol frequencies `freqs: dict[str, int]`, generate RFC 1951 Canonical Huffman prefix codes sorted by `(bit_len, symbol)`, encode `text: str` to bitstring, and decode back to exact `text`!",
        "canonical_huffman_roundtrip",
        "O(K log K + N) canonical code assignment",
        ["compression", "huffman", "canonical-codes", "deflate"],
        [
            "codes, bits, dec = canonical_huffman_roundtrip('abracadabra'); assert dec == 'abracadabra' and len(codes['a']) <= len(codes['r'])",
            "assert canonical_huffman_roundtrip('aaaa')[2] == 'aaaa'",
            "assert canonical_huffman_roundtrip('') == ({}, '', '')",
            "codes, bits, dec = canonical_huffman_roundtrip('mississippi'); assert dec == 'mississippi' and not any(c1 != c2 and c1.startswith(c2) for c1 in codes.values() for c2 in codes.values())",
            "codes, bits, dec = canonical_huffman_roundtrip('ab'); assert dec == 'ab' and len(bits) == 2",
        ],
        (
            "1. Build Huffman tree via `(freq, tie_sym, node)` min-heap to compute minimal code lengths `lens[sym]` (assigning length `1` for 1-symbol inputs).\n"
            "2. RFC 1951 canonical code-generation invariant: sorting symbols strictly by `(bit_len, symbol)` and stepping `code = (code + 1) << (next_len - prev_len)` builds globally deterministic prefix codes transmitting ONLY `(symbol, bit_len)` pairs without tree structure!\n"
            "3. Decode bitstring via prefix lookup table.\n"
            "4. Complexity: O(K log K + |text|) time."
        ),
        (
            "from collections import Counter\n"
            "import heapq\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def canonical_huffman_roundtrip(text: str) -> Tuple[Dict[str, str], str, str]:\n"
            '    """Build Canonical Huffman codes, encode text, and decode prefix-free bits."""\n'
            "    if not text:\n"
            "        return {}, '', ''\n"
            "    cnt = Counter(text)\n"
            "    if len(cnt) == 1:\n"
            "        sym = next(iter(cnt)); codes = {sym: '0'}; bits = '0' * len(text)\n"
            "        return codes, bits, sym * len(text)\n"
            "    hq: List[Tuple[int, int, Any]] = []\n"
            "    uid = 0\n"
            "    for s, f in sorted(cnt.items()):\n"
            "        heapq.heappush(hq, (f, uid, s)); uid += 1\n"
            "    while len(hq) > 1:\n"
            "        f1, _, n1 = heapq.heappop(hq); f2, _, n2 = heapq.heappop(hq)\n"
            "        heapq.heappush(hq, (f1 + f2, uid, (n1, n2))); uid += 1\n"
            "    lens: Dict[str, int] = {}\n"
            "    stk: List[Tuple[Any, int]] = [(hq[0][2], 0)]\n"
            "    while stk:\n"
            "        nd, d = stk.pop()\n"
            "        if isinstance(nd, str): lens[nd] = d\n"
            "        else: stk.append((nd[0], d + 1)); stk.append((nd[1], d + 1))\n"
            "    order = sorted(lens.items(), key=lambda x: (x[1], x[0]))\n"
            "    codes: Dict[str, str] = {}; code = 0; prev_l = order[0][1]\n"
            "    for sym, ln in order:\n"
            "        code <<= (ln - prev_l)\n"
            "        codes[sym] = format(code, f'0{ln}b')\n"
            "        code += 1; prev_l = ln\n"
            "    bits = ''.join(codes[c] for c in text)\n"
            "    rev = {v: k for k, v in codes.items()}\n"
            "    dec: List[str] = []; cur = ''\n"
            "    for b in bits:\n"
            "        cur += b\n"
            "        if cur in rev: dec.append(rev[cur]); cur = ''\n"
            "    return codes, bits, ''.join(dec)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_convex_hull_3d_lower_envelope",
        "ml_numerical",
        "easy",
        "Softmax Cross-Entropy Loss & Analytical Gradient `softmax(logits) - one_hot`",
        "Compute numerically stable cross-entropy loss (`logsumexp`!) AND exact gradient matrix `dL / d_logits` (`(probs - one_hot) / batch_size`) over `logits: list[list[float]]` and `targets: list[int]`, returning `(mean_loss, grad_matrix)`!",
        "cross_entropy_loss_and_grad",
        "O(B * C) logsumexp + gradient subtract",
        ["ml", "cross-entropy", "backprop", "numerical-stability"],
        [
            "loss, g = cross_entropy_loss_and_grad([[2.0, 1.0, 0.1]], [0]); assert abs(loss - 0.41703) < 1e-4 and abs(sum(g[0])) < 1e-6 and g[0][0] < 0",
            "loss, g = cross_entropy_loss_and_grad([[1000.0, 0.0], [0.0, 1000.0]], [0, 1]); assert loss == 0.0 and g == [[0.0, 0.0], [0.0, 0.0]]",
            "assert cross_entropy_loss_and_grad([], []) == (0.0, [])",
            "loss, g = cross_entropy_loss_and_grad([[0.0, 0.0]], [1]); assert abs(loss - 0.693147) < 1e-5 and g == [[0.5, -0.5]]",
            "loss, g = cross_entropy_loss_and_grad([[10.0, 10.0]], [0]); assert abs(loss - 0.693147) < 1e-5",
        ],
        (
            "1. Subtract row max `m = max(row)` before `exp(z - m)` to eliminate float overflow on logits like `1000.0`.\n"
            "2. Softmax-CE fused gradient invariant: `loss_i = -(z_{i,y} - m - ln(sum_c exp(z_{i,c} - m)))` and `d(loss_i)/dz = softmax(z_i) - e_y` cancels numerical cancellation near `p -> 1` cleanly!\n"
            "3. Divide gradients by `B = len(logits)` for mean batch loss.\n"
            "4. Complexity: O(B * C) time and space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def cross_entropy_loss_and_grad(\n"
            "    logits: List[List[float]], targets: List[int]\n"
            ") -> Tuple[float, List[List[float]]]:\n"
            '    """Compute overflow-safe Softmax Cross-Entropy mean loss and exact gradients."""\n'
            "    b = len(logits)\n"
            "    if b == 0:\n"
            "        return 0.0, []\n"
            "    tot_loss = 0.0; grads: List[List[float]] = []\n"
            "    for row, y in zip(logits, targets):\n"
            "        m = max(row)\n"
            "        exps = [math.exp(x - m) for x in row]\n"
            "        s = sum(exps)\n"
            "        probs = [e / s for e in exps]\n"
            "        tot_loss += -(row[y] - m - math.log(s))\n"
            "        g = [((probs[c] - (1.0 if c == y else 0.0)) / b) for c in range(len(row))]\n"
            "        grads.append([round(v, 8) for v in g])\n"
            "    return round(tot_loss / b, 6), grads\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_batchnorm_eval_fuse",
        "ml_numerical",
        "medium",
        "BatchNorm + Linear Weight Folding (`W_fold = gamma/std * W`) Numerical Verifier",
        "Fuse a 2D `Linear(x) -> BatchNorm(gamma, beta, mean, var, eps)` sequence into a single affine `W_fused @ x + b_fused` (`scale_j = gamma_j / sqrt(var_j + eps)`) and verify `||folded(x) - sequential(x)||_inf < 1e-8`!",
        "fuse_linear_batchnorm_eval",
        "O(O * I) inference affine weight folding",
        ["ml", "batchnorm", "model-compression", "inference-opt"],
        [
            "wf, bf, err = fuse_linear_batchnorm_eval([[1.0,2.0],[3.0,4.0]], [0.5,-0.5], [2.0,1.0], [0.0,1.0], [1.0,0.0], [3.0,0.0], 1e-5, [1.5, -2.0]); assert err < 1e-7 and len(wf) == 2",
            "assert fuse_linear_batchnorm_eval([], [], [], [], [], [], 1e-5, []) == ([], [], 0.0)",
            "wf, bf, err = fuse_linear_batchnorm_eval([[2.0]], [0.0], [1.0], [0.0], [0.0], [0.0], 1e-8, [5.0]); assert abs(wf[0][0] - 2e4) < 1e-2 and err < 1e-6",
            "wf, bf, err = fuse_linear_batchnorm_eval([[1.0,0.0],[0.0,1.0]], [0.0,0.0], [1.0,1.0], [0.0,0.0], [0.0,0.0], [1.0,1.0], 0.0, [3.0,4.0]); assert wf == [[1.0,0.0],[0.0,1.0]] and err == 0.0",
            "wf, bf, err = fuse_linear_batchnorm_eval([[1.0]], [2.0], [3.0], [4.0], [1.0], [8.0], 1.0, [5.0]); assert err < 1e-9",
        ],
        (
            "1. Precompute per-output-channel factor `alpha_i = gamma_i / sqrt(var_i + eps)`.\n"
            "2. Affine composition invariant: folding `(y - mean) * alpha + beta` onto `W x + b` sets `W_fused[i][j] = alpha_i * W[i][j]` and `b_fused[i] = alpha_i * (b[i] - mean_i) + beta_i`, eliminating the runtime BatchNorm pass completely at inference!\n"
            "3. Compare fused inference vector against explicit two-stage forward pass.\n"
            "4. Complexity: O(Out * In) time and space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def fuse_linear_batchnorm_eval(\n"
            "    w: List[List[float]], b: List[float],\n"
            "    gamma: List[float], beta: List[float], mean: List[float], var: List[float],\n"
            "    eps: float, x: List[float],\n"
            ") -> Tuple[List[List[float]], List[float], float]:\n"
            '    """Fold Linear + eval BatchNorm into single W_fused @ x + b_fused."""\n'
            "    if not w:\n"
            "        return [], [], 0.0\n"
            "    out_d, in_d = len(w), len(w[0])\n"
            "    alphas = [gamma[i] / math.sqrt(var[i] + eps) for i in range(out_d)]\n"
            "    wf = [[alphas[i] * w[i][j] for j in range(in_d)] for i in range(out_d)]\n"
            "    bf = [alphas[i] * (b[i] - mean[i]) + beta[i] for i in range(out_d)]\n"
            "    y_seq = [alphas[i] * (sum(w[i][j] * x[j] for j in range(in_d)) + b[i] - mean[i]) + beta[i] for i in range(out_d)]\n"
            "    y_fuse = [sum(wf[i][j] * x[j] for j in range(in_d)) + bf[i] for i in range(out_d)]\n"
            "    err = max((abs(p - q) for p, q in zip(y_seq, y_fuse)), default=0.0)\n"
            "    return [[round(v, 8) for v in row] for row in wf], [round(v, 8) for v in bf], round(err, 12)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_bleu_clipped_ngram",
        "strings",
        "easy",
        "Papineni Corpus/Sentence `BLEU-4` Brevity-Penalty & Clipped N-Gram Precision",
        "Compute smoothed/standard sentence BLEU (`max_n = 4`, equal weights `0.25`) between `reference: str` and `candidate: str` using Papineni clipped n-gram precision (`min(cand_cnt, ref_cnt)`) + brevity penalty `exp(1 - ref_len / cand_len)` when `cand_len < ref_len`!",
        "compute_sentence_bleu",
        "O(N * 4) clipped n-gram overlap & geometric mean",
        ["nlp", "bleu", "evaluation", "metrics"],
        [
            "assert compute_sentence_bleu('the cat sat on the mat', 'the cat sat on the mat') == 1.0",
            "assert compute_sentence_bleu('the cat sat on the mat', 'the the the the') < 0.1",
            "assert compute_sentence_bleu('a b c d', 'e f g h') == 0.0",
            "assert compute_sentence_bleu('a b c d e f', 'a b c d') < 1.0",
            "assert compute_sentence_bleu('', '') == 0.0",
        ],
        (
            "1. Whitespace-split lowercase tokens; return `0.0` immediately on empty reference or candidate.\n"
            "2. Clipped count repetition-suppression invariant: capping each candidate n-gram count by `ref_count[ng]` prevents repeated tokens (`'the the the the'`) from inflating 1-gram precision above `2 / 4 = 0.5`, and multiplying by Brevity Penalty penalizes short truncated candidates!\n"
            "3. Compute geometric mean across `1..min(4, max_possible)` or full 4-gram product (`0.0` if any n-gram precision is `0` when length `>= 4`).\n"
            "4. Complexity: O(N) token hashing."
        ),
        (
            "from collections import Counter\n"
            "import math\n"
            "from typing import List\n\n\n"
            "def compute_sentence_bleu(reference: str, candidate: str) -> float:\n"
            '    """Compute sentence BLEU-4 score with clipped n-gram precision and brevity penalty."""\n'
            "    ref = reference.lower().split(); cand = candidate.lower().split()\n"
            "    if not ref or not cand:\n"
            "        return 0.0\n"
            "    max_n = min(4, len(cand), len(ref))\n"
            "    log_sum = 0.0\n"
            "    for n in range(1, max_n + 1):\n"
            "        rc = Counter(tuple(ref[i:i + n]) for i in range(len(ref) - n + 1))\n"
            "        cc = Counter(tuple(cand[i:i + n]) for i in range(len(cand) - n + 1))\n"
            "        clipped = sum(min(c, rc[ng]) for ng, c in cc.items())\n"
            "        tot = sum(cc.values())\n"
            "        if clipped == 0 or tot == 0: return 0.0\n"
            "        log_sum += math.log(clipped / tot) / max_n\n"
            "    bp = 1.0 if len(cand) >= len(ref) else math.exp(1.0 - len(ref) / len(cand))\n"
            "    return round(bp * math.exp(log_sum), 6)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_rouge_l_f1_score",
        "strings",
        "easy",
        "Lin `ROUGE-L` Longest Common Subsequence Precision, Recall, & `F1` Metric",
        "Compute `ROUGE-L` `(precision, recall, f1)` (`beta = 1.0`) between `reference: str` and `candidate: str` token sequences via `O(N * M)` LCS length (`2 * P * R / (P + R)`), handling empty inputs cleanly!",
        "compute_rouge_l_f1",
        "O(N * M) token LCS dynamic programming",
        ["nlp", "rouge-l", "summarization", "lcs"],
        [
            "assert compute_rouge_l_f1('the quick brown fox', 'the quick brown fox') == (1.0, 1.0, 1.0)",
            "p, r, f = compute_rouge_l_f1('a b c d', 'a c'); assert (p, r, f) == (1.0, 0.5, 0.666667)",
            "assert compute_rouge_l_f1('', 'abc') == (0.0, 0.0, 0.0)",
            "assert compute_rouge_l_f1('a b', 'c d') == (0.0, 0.0, 0.0)",
            "p, r, f = compute_rouge_l_f1('one two', 'one two three four'); assert p == 0.5 and r == 1.0",
        ],
        (
            "1. Lowercase tokenize `reference` and `candidate` returning `(0.0, 0.0, 0.0)` if either is empty.\n"
            "2. Space-optimized rolling-row LCS invariant: using 1D `prev` / `cur` DP vectors computes `LCS(ref, cand)` in `O(min(N, M))` memory so precision = `lcs / len(cand)` and recall = `lcs / len(ref)` feed harmonic F1 `2 * P * R / (P + R)`!\n"
            "3. Guard `lcs == 0` division cleanly.\n"
            "4. Complexity: O(N * M) time and O(M) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def compute_rouge_l_f1(reference: str, candidate: str) -> Tuple[float, float, float]:\n"
            '    """Compute ROUGE-L (precision, recall, f1) via space-optimized LCS DP."""\n'
            "    ref = reference.lower().split(); cand = candidate.lower().split()\n"
            "    if not ref or not cand:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    m = len(cand); prev = [0] * (m + 1)\n"
            "    for w in ref:\n"
            "        cur = [0] * (m + 1)\n"
            "        for j, cw in enumerate(cand, 1):\n"
            "            cur[j] = prev[j - 1] + 1 if w == cw else max(prev[j], cur[j - 1])\n"
            "        prev = cur\n"
            "    lcs = prev[m]\n"
            "    if lcs == 0: return 0.0, 0.0, 0.0\n"
            "    p, r = lcs / len(cand), lcs / len(ref)\n"
            "    f1 = 2.0 * p * r / (p + r)\n"
            "    return round(p, 6), round(r, 6), round(f1, 6)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_mrr_ndcg_ir_metrics",
        "algorithms",
        "easy",
        "Information Retrieval `MRR@K` and `NDCG@K` Ranking Quality Evaluator",
        "Given graded ground-truth relevance `{doc_id: rel_score}` (`rel > 0` is relevant!) and ranked prediction `ranked_ids: list[str]`, compute `MRR@K` (reciprocal rank of first relevant item) and `NDCG@K` (`sum rel_i / log2(i + 2)` divided by ideal DCG sorted descending)!",
        "evaluate_mrr_ndcg_at_k",
        "O(K + R log R) discounted cumulative gain",
        ["ir", "ndcg", "mrr", "ranking-evaluation"],
        [
            "mrr, ndcg = evaluate_mrr_ndcg_at_k({'d1': 3.0, 'd2': 2.0}, ['d1', 'd2'], 2); assert (mrr, ndcg) == (1.0, 1.0)",
            "mrr, ndcg = evaluate_mrr_ndcg_at_k({'d2': 1.0}, ['d1', 'd2'], 2); assert mrr == 0.5 and 0.6 < ndcg < 0.7",
            "assert evaluate_mrr_ndcg_at_k({}, ['a'], 5) == (0.0, 0.0)",
            "assert evaluate_mrr_ndcg_at_k({'a': 2.0}, [], 5) == (0.0, 0.0)",
            "mrr, ndcg = evaluate_mrr_ndcg_at_k({'a': 1.0}, ['x', 'a'], 1); assert (mrr, ndcg) == (0.0, 0.0)",
        ],
        (
            "1. Truncate `ranked_ids[:k]`.\n"
            "2. Rank-discount normalization invariant: compute `DCG = sum_{i=0..k-1} rel(doc_i) / log2(i + 2)` and normalize against `IDCG = sum_{i=0..k-1} sorted_rels_desc[i] / log2(i + 2)` so ideal ordering ALWAYS yields `1.0` even with graded multi-level relevance!\n"
            "3. Find earliest `i < k` with `rel > 0` for `MRR = 1 / (i + 1)`.\n"
            "4. Complexity: O(R log R + K) time and O(R) space."
        ),
        (
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def evaluate_mrr_ndcg_at_k(\n"
            "    rels: Dict[str, float], ranked: List[str], k: int\n"
            ") -> Tuple[float, float]:\n"
            '    """Compute MRR@k and NDCG@k from graded relevance dict and ranked list."""\n'
            "    if not rels or not ranked or k <= 0:\n"
            "        return 0.0, 0.0\n"
            "    top = ranked[:k]\n"
            "    mrr = next((1.0 / (i + 1) for i, d in enumerate(top) if rels.get(d, 0.0) > 0.0), 0.0)\n"
            "    dcg = sum(rels.get(d, 0.0) / math.log2(i + 2) for i, d in enumerate(top))\n"
            "    ideal = sorted((v for v in rels.values() if v > 0.0), reverse=True)[:k]\n"
            "    idcg = sum(v / math.log2(i + 2) for i, v in enumerate(ideal))\n"
            "    ndcg = (dcg / idcg) if idcg > 0.0 else 0.0\n"
            "    return round(mrr, 6), round(ndcg, 6)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_topological_dp_longest_path",
        "graphs",
        "easy",
        "Weighted DAG Longest Path & Lexicographically Earliest Path Recovery",
        "Find the maximum-weight directed path in a weighted DAG `edges: list[tuple[u, v, w]]` (`0..n-1`) via Kahn topological relaxation, returning `(max_weight, path_nodes)`!",
        "dag_longest_weighted_path",
        "O(V + E) Kahn topological longest-path DP",
        ["graphs", "dag", "longest-path", "dp"],
        [
            "assert dag_longest_weighted_path(4, [(0,1,3),(0,2,5),(1,3,4),(2,3,1)]) == (7, [0, 1, 3])",
            "assert dag_longest_weighted_path(3, [(0,1,-2),(1,2,-3)]) == (0, [0])",
            "assert dag_longest_weighted_path(0, []) == (0, [])",
            "assert dag_longest_weighted_path(1, []) == (0, [0])",
            "assert dag_longest_weighted_path(4, [(0,1,2),(2,3,10)]) == (10, [2, 3])",
        ],
        (
            "1. Compute topological order using Kahn's in-degree queue.\n"
            "2. Multi-source DP relaxation invariant: initialize `dp = [0] * n` (allowing paths to start at any vertex!) and relax `dp[u] + w > dp[v]` strictly in topological order so negative edges don't force artificial drops below `0` singletons!\n"
            "3. Reconstruct path backward from `argmax(dp)` via `parent` links.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def dag_longest_weighted_path(\n"
            "    n: int, edges: List[Tuple[int, int, int]]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Find maximum weight path and vertex list in weighted DAG via Kahn DP."""\n'
            "    if n <= 0:\n"
            "        return 0, []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    indeg = [0] * n\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w)); indeg[v] += 1\n"
            "    q: Deque[int] = deque(i for i in range(n) if indeg[i] == 0)\n"
            "    dp = [0] * n; par = [-1] * n\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for v, w in adj[u]:\n"
            "            if dp[u] + w > dp[v]: dp[v] = dp[u] + w; par[v] = u\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0: q.append(v)\n"
            "    best_v = max(range(n), key=lambda i: (dp[i], -i))\n"
            "    path: List[int] = []; cur = best_v\n"
            "    while cur != -1:\n"
            "        path.append(cur); cur = par[cur]\n"
            "    path.reverse()\n"
            "    return dp[best_v], path\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_fenwick_inversions_count",
        "data_structures",
        "easy",
        "Coordinate-Compressed Fenwick Tree Exact Inversion Count (`i < j, a[i] > a[j]`)",
        "Count total strictly inverted pairs `(i < j and nums[i] > nums[j])` in `nums: list[int]` in `O(N log N)` using coordinate compression + right-to-left Fenwick BIT prefix sums!",
        "count_inversions_bit",
        "O(N log N) coordinate compression + Fenwick BIT",
        ["data-structures", "fenwick-tree", "inversions", "sorting"],
        [
            "assert count_inversions_bit([2, 4, 1, 3, 5]) == 3",
            "assert count_inversions_bit([5, 4, 3, 2, 1]) == 10",
            "assert count_inversions_bit([1, 2, 3]) == 0",
            "assert count_inversions_bit([]) == 0",
            "assert count_inversions_bit([3, 3, 3]) == 0",
        ],
        (
            "1. Map sorted unique values to 1-indexed ranks `1..U`.\n"
            "2. Right-to-left strict rank query invariant: iterating `nums` backward, querying `pref(rank - 1)` counts exact previously-seen strictly smaller suffixes `j > i` before incrementing `bit[rank]`, cleanly ignoring equal elements!\n"
            "3. Handle empty and constant arrays cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from bisect import bisect_left\n"
            "from typing import List\n\n\n"
            "def count_inversions_bit(nums: List[int]) -> int:\n"
            '    """Count strict inversions (i < j, nums[i] > nums[j]) in O(N log N) via BIT."""\n'
            "    if len(nums) <= 1:\n"
            "        return 0\n"
            "    vals = sorted(set(nums)); m = len(vals)\n"
            "    bit = [0] * (m + 1)\n"
            "    def add(i: int) -> None:\n"
            "        while i <= m: bit[i] += 1; i += i & -i\n"
            "    def pref(i: int) -> int:\n"
            "        s = 0\n"
            "        while i > 0: s += bit[i]; i -= i & -i\n"
            "        return s\n"
            "    inv = 0\n"
            "    for x in reversed(nums):\n"
            "        r = bisect_left(vals, x) + 1\n"
            "        inv += pref(r - 1)\n"
            "        add(r)\n"
            "    return inv\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_graph_2_edge_bcc",
        "graphs",
        "hard",
        "Tarjan Iterative 2-Edge-Connected Components (`Bridge-Block Tree`) Decomposition",
        "Decompose undirected multigraph `0..n-1` (`edges: list[tuple[u, v]]`, parallel edges preserved!) into Bridge-Free 2-Edge-Connected Components (`2-ECC`) using iterative Tarjan low-link + edge-ID tracking (so parallel edges never create fake bridges!), returning `(bridges_sorted, sorted_components)`!",
        "find_2ecc_and_bridges",
        "O(V + E) iterative Tarjan edge-ID low-link",
        ["graphs", "tarjan", "bridges", "2-ecc"],
        [
            "br, comps = find_2ecc_and_bridges(4, [(0,1),(1,2),(2,0),(2,3)]); assert br == [(2, 3)] and comps == [[0, 1, 2], [3]]",
            "br, comps = find_2ecc_and_bridges(2, [(0,1),(0,1)]); assert br == [] and comps == [[0, 1]]",
            "assert find_2ecc_and_bridges(0, []) == ([], [])",
            "br, comps = find_2ecc_and_bridges(3, [(0,1),(1,2)]); assert br == [(0, 1), (1, 2)] and comps == [[0], [1], [2]]",
            "br, comps = find_2ecc_and_bridges(3, [(0,1),(1,2),(2,0)]); assert br == [] and comps == [[0, 1, 2]]",
        ],
        (
            "1. Index every undirected edge by `eid = 0..E-1` so multigraph parallel edges have distinct `eid`s (never skipping a second edge back to `parent`!).\n"
            "2. Edge-ID low-link bridge invariant: traversing DFS by `peid` pushes vertices onto a component stack; `(u, v)` is a bridge iff `low[v] > tin[u]`, and whenever `low[u] == tin[u]`, popping the vertex stack up to `u` emits a maximal 2-edge-connected block!\n"
            "3. Sort bridges and components canonically.\n"
            "4. Complexity: O(V + E) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_2ecc_and_bridges(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[List[Tuple[int, int]], List[List[int]]]:\n"
            '    """Find bridges and 2-edge-connected components handling multigraphs."""\n'
            "    if n <= 0:\n"
            "        return [], []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        if u != v:\n"
            "            adj[u].append((v, eid)); adj[v].append((u, eid))\n"
            "    tin = [-1] * n; low = [0] * n; timer = 0\n"
            "    bridges: List[Tuple[int, int]] = []; comps: List[List[int]] = []\n"
            "    comp_stk: List[int] = []\n"
            "    for s in range(n):\n"
            "        if tin[s] != -1: continue\n"
            "        dfs: List[Tuple[int, int, int, int]] = [(s, -1, -1, 0)]\n"
            "        while dfs:\n"
            "            u, p, peid, idx = dfs.pop()\n"
            "            if idx == 0:\n"
            "                if tin[u] != -1: continue\n"
            "                tin[u] = low[u] = timer; timer += 1; comp_stk.append(u)\n"
            "            if idx < len(adj[u]):\n"
            "                v, eid = adj[u][idx]\n"
            "                dfs.append((u, p, peid, idx + 1))\n"
            "                if eid == peid: continue\n"
            "                if tin[v] != -1: low[u] = min(low[u], tin[v])\n"
            "                else: dfs.append((v, u, eid, 0))\n"
            "            else:\n"
            "                if p != -1:\n"
            "                    low[p] = min(low[p], low[u])\n"
            "                    if low[u] > tin[p]: bridges.append((min(p, u), max(p, u)))\n"
            "                if low[u] == tin[u]:\n"
            "                    blk: List[int] = []\n"
            "                    while True:\n"
            "                        w = comp_stk.pop(); blk.append(w)\n"
            "                        if w == u: break\n"
            "                    comps.append(sorted(blk))\n"
            "    bridges.sort(); comps.sort()\n"
            "    return bridges, comps\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_convex_poly_diameter",
        "geometry",
        "medium",
        "Rotating Calipers Squared Diameter of 2D Point Cloud (`max_{i,j} ||p_i - p_j||^2`)",
        "Find the maximum squared Euclidean distance between any pair of points in `pts: list[tuple[int, int]]` using Andrew's Convex Hull + Shamos's Rotating Calipers (`O(N log N + H)`), returning `int`!",
        "convex_hull_max_dist2",
        "O(N log N) convex hull + O(H) calipers",
        ["geometry", "convex-hull", "rotating-calipers", "diameter"],
        [
            "assert convex_hull_max_dist2([(0,0),(3,0),(0,4),(1,1)]) == 25",
            "assert convex_hull_max_dist2([(5, 5)]) == 0",
            "assert convex_hull_max_dist2([]) == 0",
            "assert convex_hull_max_dist2([(0,0),(10,10)]) == 200",
            "assert convex_hull_max_dist2([(0,0),(4,0),(4,3),(0,3)]) == 25",
        ],
        (
            "1. Compute CCW Convex Hull of deduplicated integer coordinates.\n"
            "2. Antipodal cross-area monotonicity invariant: advancing antipodal pointer `j` across hull vertices while `area(hull[i], hull[i+1], hull[j+1]) > area(hull[i], hull[i+1], hull[j])` visits every antipodal pair in `O(H)` total steps, guaranteed to contain the global Euclidean diameter!\n"
            "3. Handle `<= 2` hull points directly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def convex_hull_max_dist2(pts: List[Tuple[int, int]]) -> int:\n"
            '    """Compute maximum squared Euclidean distance among 2D points via Rotating Calipers."""\n'
            "    uniq = sorted(set(pts))\n"
            "    if len(uniq) <= 1:\n"
            "        return 0\n"
            "    def cross(o, a, b) -> int:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n"
            "    def d2(a, b) -> int:\n"
            "        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2\n"
            "    lo: List[Tuple[int, int]] = []; hi: List[Tuple[int, int]] = []\n"
            "    for p in uniq:\n"
            "        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()\n"
            "        lo.append(p)\n"
            "    for p in reversed(uniq):\n"
            "        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0: hi.pop()\n"
            "        hi.append(p)\n"
            "    hull = lo[:-1] + hi[:-1]\n"
            "    m = len(hull)\n"
            "    if m == 2:\n"
            "        return d2(hull[0], hull[1])\n"
            "    best = 0; j = 1\n"
            "    for i in range(m):\n"
            "        ni = (i + 1) % m\n"
            "        while abs(cross(hull[i], hull[ni], hull[(j + 1) % m])) > abs(cross(hull[i], hull[ni], hull[j])):\n"
            "            j = (j + 1) % m\n"
            "        best = max(best, d2(hull[i], hull[j]), d2(hull[ni], hull[j]))\n"
            "    return best\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_linear_prog_2var_halfplane",
        "geometry",
        "hard",
        "Half-Plane Intersection (`O(N log N)` Directed Polygon) Feasibility & Bounded Area",
        "Compute the feasible convex polygon formed by intersecting directed half-planes `[(a, b, c)]` (`a*x + b*y + c >= 0` left side of normal/line) enclosed inside bounding box `[-1e6, 1e6]^2` via Sutherland-Hodgman sequential clipping, returning `(is_feasible, area)`!",
        "intersect_half_planes_area",
        "O(H * V) sequential convex clipping",
        ["geometry", "half-plane-intersection", "convex-polygon", "linear-programming"],
        [
            "ok, area = intersect_half_planes_area([(1, 0, 0), (0, 1, 0), (-1, 0, 2), (0, -1, 3)]); assert ok and abs(area - 6.0) < 1e-4",
            "ok, area = intersect_half_planes_area([(1, 0, -5), (-1, 0, 4)]); assert not ok and area == 0.0",
            "ok, area = intersect_half_planes_area([(1, 0, 0), (0, 1, 0), (-1, -1, 4)]); assert ok and abs(area - 8.0) < 1e-4",
            "ok, area = intersect_half_planes_area([(0, 1, 0), (0, -1, 0)]); assert ok and area == 0.0",
            "ok, area = intersect_half_planes_area([(1, 1, 0), (-1, 1, 0), (0, -1, 2)]); assert ok and abs(area - 4.0) < 1e-4",
        ],
        (
            "1. Start with CCW square bounding box `[(-B,-B),(B,-B),(B,B),(-B,B)]` (`B = 1e4` or exact).\n"
            "2. Sutherland-Hodgman invariant: clipping a convex polygon against `ax + by + c >= 0` emits kept vertices (`val >= -1e-12`) and linearly interpolates exact intersection points along crossing edges `P -> Q`, preserving convexity and turning empty intersections into `[]` cleanly!\n"
            "3. Compute final polygon area via Shoelace formula.\n"
            "4. Complexity: O(H * V) time and O(V) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def intersect_half_planes_area(\n"
            "    half_planes: List[Tuple[float, float, float]], bound: float = 1e4\n"
            ") -> Tuple[bool, float]:\n"
            '    """Intersect half-planes ax+by+c>=0 via convex polygon clipping."""\n'
            "    poly: List[Tuple[float, float]] = [(-bound, -bound), (bound, -bound), (bound, bound), (-bound, bound)]\n"
            "    for a, b, c in half_planes:\n"
            "        if not poly: return False, 0.0\n"
            "        vals = [a * x + b * y + c for x, y in poly]\n"
            "        nxt: List[Tuple[float, float]] = []\n"
            "        m = len(poly)\n"
            "        for i in range(m):\n"
            "            p, vp = poly[i], vals[i]; q, vq = poly[(i + 1) % m], vals[(i + 1) % m]\n"
            "            in_p = vp >= -1e-12; in_q = vq >= -1e-12\n"
            "            if in_p: nxt.append(p)\n"
            "            if in_p != in_q:\n"
            "                t = vp / (vp - vq)\n"
            "                nxt.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))\n"
            "        poly = nxt\n"
            "    if not poly: return False, 0.0\n"
            "    if len(poly) < 3: return True, 0.0\n"
            "    area2 = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))\n"
            "    return True, round(abs(area2) * 0.5, 4)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_graph_2sat_witness",
        "graphs",
        "medium",
        "Tarjan `2-SAT` Linear-Time Boolean Satisfiability Solver with Witness Assignment",
        "Solve a 2-CNF formula `clauses: list[tuple[int, int]]` over signed 1-indexed literals (`+i` = `x_i`, `-i` = `not x_i`, `1 <= |lit| <= n_vars`) via Kosaraju/Tarjan SCC condensation, returning `(satisfiable_bool, assignment_1based_bools)`!",
        "solve_2sat_cnf",
        "O(N + M) SCC implication graph solver",
        ["graphs", "2-sat", "scc", "logic"],
        [
            "ok, vals = solve_2sat_cnf(2, [(1, 2), (-1, 2), (1, -2)]); assert ok and (vals[0] or vals[1]) and ((not vals[0]) or vals[1]) and (vals[0] or (not vals[1]))",
            "ok, vals = solve_2sat_cnf(1, [(1, 1), (-1, -1)]); assert not ok and vals == []",
            "assert solve_2sat_cnf(0, []) == (True, [])",
            "ok, vals = solve_2sat_cnf(3, [(1, -2), (2, -3), (3, -1)]); assert ok and len(vals) == 3",
            "ok, vals = solve_2sat_cnf(2, [(1, 2), (1, -2), (-1, 2), (-1, -2)]); assert not ok",
        ],
        (
            "1. Map literal `x` (`1..N` or `-1..-N`) to node index `(2*(abs(x)-1) + (0 if x > 0 else 1))` and encode `(a | b)` as `(not a -> b)` and `(not b -> a)`.\n"
            "2. Implication topological order invariant: compute SCCs via Kosaraju (`comp[u]` increases strictly in topological order); UNSAT occurs iff `comp[2i] == comp[2i+1]` for any variable `i`, and otherwise setting `x_i = (comp[2i] > comp[2i+1])` satisfies EVERY clause automatically!\n"
            "3. Handle `n == 0` returning `(True, [])`.\n"
            "4. Complexity: O(N + M) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def solve_2sat_cnf(\n"
            "    n_vars: int, clauses: List[Tuple[int, int]]\n"
            ") -> Tuple[bool, List[bool]]:\n"
            '    """Solve 2-CNF SAT formula via Kosaraju SCC implication graph."""\n'
            "    if n_vars <= 0:\n"
            "        return True, []\n"
            "    m = 2 * n_vars\n"
            "    adj: List[List[int]] = [[] for _ in range(m)]\n"
            "    radj: List[List[int]] = [[] for _ in range(m)]\n"
            "    def idx(lit: int) -> int: return 2 * (abs(lit) - 1) + (0 if lit > 0 else 1)\n"
            "    for a, b in clauses:\n"
            "        ia, ib = idx(a), idx(b)\n"
            "        adj[ia ^ 1].append(ib); adj[ib ^ 1].append(ia)\n"
            "        radj[ib].append(ia ^ 1); radj[ia].append(ib ^ 1)\n"
            "    vis = [False] * m; order: List[int] = []\n"
            "    for s in range(m):\n"
            "        if vis[s]: continue\n"
            "        stk = [(s, 0)]\n"
            "        while stk:\n"
            "            u, i = stk.pop()\n"
            "            if i == 0:\n"
            "                if vis[u]: continue\n"
            "                vis[u] = True\n"
            "            if i < len(adj[u]):\n"
            "                stk.append((u, i + 1))\n"
            "                if not vis[adj[u][i]]: stk.append((adj[u][i], 0))\n"
            "            else:\n"
            "                order.append(u)\n"
            "    comp = [-1] * m; cid = 0\n"
            "    for s in reversed(order):\n"
            "        if comp[s] != -1: continue\n"
            "        comp[s] = cid; q = [s]\n"
            "        while q:\n"
            "            u = q.pop()\n"
            "            for v in radj[u]:\n"
            "                if comp[v] == -1: comp[v] = cid; q.append(v)\n"
            "        cid += 1\n"
            "    ans: List[bool] = []\n"
            "    for v in range(n_vars):\n"
            "        if comp[2 * v] == comp[2 * v + 1]: return False, []\n"
            "        ans.append(comp[2 * v] > comp[2 * v + 1])\n"
            "    return True, ans\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_edmonds_blossom_matching",
        "graphs",
        "hard",
        "Edmonds Blossom Shrinking Maximum General-Graph Matching (`O(V^3)`)",
        "Find a maximum cardinality matching in an arbitrary (non-bipartite!) undirected graph `0..n-1` (`edges: list[tuple[u, v]]`) using Edmonds' Blossom odd-cycle contraction BFS, returning `(matched_pairs_count, sorted_edge_pairs)`!",
        "edmonds_blossom_max_matching",
        "O(V * E) odd-cycle blossom contraction",
        ["graphs", "blossom-algorithm", "maximum-matching", "edmonds"],
        [
            "cnt, pairs = edmonds_blossom_max_matching(5, [(0,1),(1,2),(2,3),(3,4),(4,0)]); assert cnt == 2 and len(pairs) == 2",
            "cnt, pairs = edmonds_blossom_max_matching(6, [(0,1),(1,2),(2,0),(3,4),(4,5),(5,3),(2,3)]); assert cnt == 3",
            "assert edmonds_blossom_max_matching(0, []) == (0, [])",
            "assert edmonds_blossom_max_matching(3, [(0,1),(1,2),(0,2)]) == (1, [(0, 1)]) or edmonds_blossom_max_matching(3, [(0,1),(1,2),(0,2)])[0] == 1",
            "cnt, pairs = edmonds_blossom_max_matching(4, [(0,1),(2,3)]); assert cnt == 2 and pairs == [(0, 1), (2, 3)]",
        ],
        (
            "1. Track `match[v]`, alternating tree parents `p[v]`, blossom base `base[v]`, and vertex parity `used`/`blossom`.\n"
            "2. Odd-cycle blossom contraction invariant: when BFS from an exposed vertex encounters a same-parity (even-even) edge `(u, v)` in the SAME alternating tree, locate LCA `b = lca(u, v)` and contract both branches `(u -> b)` and `(v -> b)` onto `base[x] = b` pushing newly-even odd nodes onto the queue instead of halting on odd cycles!\n"
            "3. Flip `match` along augmenting path via `v -> p[v] -> match[p[v]]`.\n"
            "4. Complexity: O(V * E) time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def edmonds_blossom_max_matching(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> Tuple[int, List[Tuple[int, int]]]:\n"
            '    """Compute maximum matching in arbitrary graph via Edmonds Blossom algorithm."""\n'
            "    if n <= 1:\n"
            "        return 0, []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        if u != v: adj[u].append(v); adj[v].append(u)\n"
            "    match = [-1] * n; p = [-1] * n; base = list(range(n))\n"
            "    def lca(a: int, b: int) -> int:\n"
            "        used = [False] * n\n"
            "        while True:\n"
            "            a = base[a]; used[a] = True\n"
            "            if match[a] == -1: break\n"
            "            a = p[match[a]]\n"
            "        while True:\n"
            "            b = base[b]\n"
            "            if used[b]: return b\n"
            "            b = p[match[b]]\n"
            "    def mark_path(v: int, b: int, children: int, bl: List[bool]) -> None:\n"
            "        while base[v] != b:\n"
            "            bl[base[v]] = bl[base[match[v]]] = True\n"
            "            p[v] = children; children = match[v]; v = p[match[v]]\n"
            "    def find_path(root: int) -> int:\n"
            "        used = [False] * n\n"
            "        for i in range(n): p[i] = -1; base[i] = i\n"
            "        used[root] = True; q: Deque[int] = deque([root])\n"
            "        while q:\n"
            "            v = q.popleft()\n"
            "            for to in adj[v]:\n"
            "                if base[v] == base[to] or match[v] == to: continue\n"
            "                if to == root or (match[to] != -1 and p[match[to]] != -1):\n"
            "                    curbase = lca(v, to)\n"
            "                    bl = [False] * n\n"
            "                    mark_path(v, curbase, to, bl); mark_path(to, curbase, v, bl)\n"
            "                    for i in range(n):\n"
            "                        if bl[base[i]]:\n"
            "                            base[i] = curbase\n"
            "                            if not used[i]: used[i] = True; q.append(i)\n"
            "                elif p[to] == -1:\n"
            "                    p[to] = v\n"
            "                    if match[to] == -1: return to\n"
            "                    to_m = match[to]; used[to_m] = True; q.append(to_m)\n"
            "        return -1\n"
            "    for i in range(n):\n"
            "        if match[i] == -1:\n"
            "            v = find_path(i)\n"
            "            while v != -1:\n"
            "                pv = p[v]; ppv = match[pv]\n"
            "                match[v] = pv; match[pv] = v; v = ppv\n"
            "    pairs = sorted((u, match[u]) for u in range(n) if u < match[u])\n"
            "    return len(pairs), pairs\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_sparse_csr_spmv_matmul",
        "ml_numerical",
        "easy",
        "Compressed Sparse Row (`CSR`) Matrix Builder & Sparse-Vector `SpMV` Multiplier",
        "Convert a dense 2D matrix `mat: list[list[float]]` into Compressed Sparse Row (`data`, `indices`, `indptr`) representation omitting exact zeros, AND compute `y = CSR @ x` returning `(data, indices, indptr, y_result)`!",
        "csr_encode_and_spmv",
        "O(R * C) encode + O(nnz) SpMV",
        ["linear-algebra", "sparse-matrix", "csr", "spmv"],
        [
            "d, idx, ptr, y = csr_encode_and_spmv([[1.0, 0.0, 2.0], [0.0, 0.0, 0.0], [0.0, 3.0, 0.0]], [10.0, 20.0, 30.0]); assert d == [1.0, 2.0, 3.0] and idx == [0, 2, 1] and ptr == [0, 2, 2, 3] and y == [70.0, 0.0, 60.0]",
            "assert csr_encode_and_spmv([], []) == ([], [], [0], [])",
            "d, idx, ptr, y = csr_encode_and_spmv([[0.0, 0.0]], [1.0, 2.0]); assert d == [] and ptr == [0, 0] and y == [0.0]",
            "d, idx, ptr, y = csr_encode_and_spmv([[5.0]], [4.0]); assert y == [20.0]",
            "d, idx, ptr, y = csr_encode_and_spmv([[0.0, 1.0], [2.0, 0.0]], [3.0, 4.0]); assert y == [4.0, 6.0]",
        ],
        (
            "1. Scan row-by-row appending `(val, col)` whenever `val != 0.0` and recording cumulative `indptr` row offsets.\n"
            "2. Zero-skip contiguous row-slice invariant: `indptr[r]..indptr[r+1]` slices row `r`'s non-zero entries in strictly contiguous slices so `SpMV` evaluates `O(nnz)` fused multiply-adds regardless of matrix sparsity!\n"
            "3. Handle all-zero rows (`indptr[r] == indptr[r+1]`).\n"
            "4. Complexity: O(R*C) pack and O(nnz) SpMV."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def csr_encode_and_spmv(\n"
            "    mat: List[List[float]], x: List[float]\n"
            ") -> Tuple[List[float], List[int], List[int], List[float]]:\n"
            '    """Pack dense matrix into CSR (data, indices, indptr) and compute SpMV."""\n'
            "    data: List[float] = []; indices: List[int] = []; indptr: List[int] = [0]\n"
            "    for row in mat:\n"
            "        for c, v in enumerate(row):\n"
            "            if v != 0.0: data.append(v); indices.append(c)\n"
            "        indptr.append(len(data))\n"
            "    y: List[float] = []\n"
            "    for r in range(len(mat)):\n"
            "        s = sum(data[k] * x[indices[k]] for k in range(indptr[r], indptr[r + 1]))\n"
            "        y.append(round(s, 6))\n"
            "    return data, indices, indptr, y\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_simplex_dual_check",
        "ml_numerical",
        "medium",
        "Strassen `O(N^2.807)` Block Recursive Square Matrix Multiplication",
        "Implement Strassen's 7-recursive-product matrix multiplication (`M1..M7`) over square `N x N` matrices (`N` power of 2 or padded cleanly with zeros!), falling back to `O(N^3)` base below size `4` and returning exact `N x N` matrix product!",
        "strassen_matmul",
        "O(N^2.807) 7-product recursive block multiply",
        ["linear-algebra", "strassen", "divide-and-conquer", "matmul"],
        [
            "a = [[1,2,3,4],[5,6,7,8],[9,1,2,3],[4,5,6,7]]; b = [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]; assert strassen_matmul(a, b) == a",
            "a = [[1,2,3,4,5],[2,3,4,5,6],[3,4,5,6,7],[4,5,6,7,8],[5,6,7,8,9]]; res = strassen_matmul(a, a); ref = [[sum(a[i][k]*a[k][j] for k in range(5)) for j in range(5)] for i in range(5)]; assert res == ref",
            "assert strassen_matmul([], []) == []",
            "assert strassen_matmul([[3]], [[4]]) == [[12]]",
            "assert strassen_matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]",
        ],
        (
            "1. Pad matrices symmetrically to the smallest power of 2 `>= N` when `N > 4`.\n"
            "2. Seven-block algebraic combination invariant: splitting into `N/2 x N/2` quadrants computes Strassen's `M1..M7` reducing 8 recursive sub-multiplies to 7 while reassembling `[C11, C12; C21, C22]` exactly over `Z` before cropping back to `N x N`!\n"
            "3. Base-case `<= 4` computes exact naive loop multiply.\n"
            "4. Complexity: O(N^2.807) time and O(N^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def strassen_matmul(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:\n"
            '    """Multiply square matrices via Strassens 7-product recursive algorithm."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    p = 1\n"
            "    while p < n: p <<= 1\n"
            "    pa = [row[:] + [0] * (p - n) for row in a] + [[0] * p for _ in range(p - n)]\n"
            "    pb = [row[:] + [0] * (p - n) for row in b] + [[0] * p for _ in range(p - n)]\n"
            "    def add_m(x, y, sgn=1):\n"
            "        k = len(x)\n"
            "        return [[x[i][j] + sgn * y[i][j] for j in range(k)] for i in range(k)]\n"
            "    def rec(x, y):\n"
            "        k = len(x)\n"
            "        if k <= 4:\n"
            "            return [[sum(x[i][t] * y[t][j] for t in range(k)) for j in range(k)] for i in range(k)]\n"
            "        h = k // 2\n"
            "        a11 = [r[:h] for r in x[:h]]; a12 = [r[h:] for r in x[:h]]\n"
            "        a21 = [r[:h] for r in x[h:]]; a22 = [r[h:] for r in x[h:]]\n"
            "        b11 = [r[:h] for r in y[:h]]; b12 = [r[h:] for r in y[:h]]\n"
            "        b21 = [r[:h] for r in y[h:]]; b22 = [r[h:] for r in y[h:]]\n"
            "        m1 = rec(add_m(a11, a22), add_m(b11, b22))\n"
            "        m2 = rec(add_m(a21, a22), b11)\n"
            "        m3 = rec(a11, add_m(b12, b22, -1))\n"
            "        m4 = rec(a22, add_m(b21, b11, -1))\n"
            "        m5 = rec(add_m(a11, a12), b22)\n"
            "        m6 = rec(add_m(a21, a11, -1), add_m(b11, b12))\n"
            "        m7 = rec(add_m(a12, a22, -1), add_m(b21, b22))\n"
            "        c11 = add_m(add_m(m1, m4), add_m(m7, m5, -1))\n"
            "        c12 = add_m(m3, m5)\n"
            "        c21 = add_m(m2, m4)\n"
            "        c22 = add_m(add_m(m1, m2, -1), add_m(m3, m6))\n"
            "        return [c11[i] + c12[i] for i in range(h)] + [c21[i] + c22[i] for i in range(h)]\n"
            "    full = rec(pa, pb)\n"
            "    return [row[:n] for row in full[:n]]\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_linear_algebra_lu_det",
        "ml_numerical",
        "medium",
        "Partial-Pivoting `PLU` Matrix Decomposition & Exact Determinant / Solve",
        "Compute `PA = LU` via Gaussian elimination with scaled partial pivoting over square matrix `A: list[list[float]]`, then compute `det(A) = (-1)^swaps * prod(U[i][i])` and solve `A x = b` via forward/backward substitution, returning `(det, x_vec)` (or `(0.0, [])` if singular)!",
        "plu_det_and_solve",
        "O(N^3) partial-pivoted LU factorization",
        ["linear-algebra", "lu-decomposition", "gaussian-elimination", "determinant"],
        [
            "det, x = plu_det_and_solve([[2.0, 1.0], [5.0, 3.0]], [4.0, 11.0]); assert abs(det - 1.0) < 1e-6 and all(abs(a - b) < 1e-6 for a, b in zip(x, [1.0, 2.0]))",
            "assert plu_det_and_solve([[1.0, 2.0], [2.0, 4.0]], [3.0, 6.0]) == (0.0, [])",
            "assert plu_det_and_solve([], []) == (1.0, [])",
            "det, x = plu_det_and_solve([[0.0, 2.0], [3.0, 0.0]], [6.0, 9.0]); assert abs(det - (-6.0)) < 1e-6 and all(abs(a - b) < 1e-6 for a, b in zip(x, [3.0, 3.0]))",
            "det, x = plu_det_and_solve([[4.0]], [8.0]); assert (det, x) == (4.0, [2.0])",
        ],
        (
            "1. Copy `A` into working `U` and track row permutation parity `swaps` + pivot row vector `perm`.\n"
            "2. Partial-pivoting stability invariant: swapping row `k` with `argmax_{i >= k} |U[i][k]|` eliminates zero-pivot breakdown (`[[0, 2], [3, 0]]`) and prevents catastrophic multiplier blowup (`|L[i][k]| <= 1.0`), tracking sign flips via `(-1)^swaps`!\n"
            "3. Detect near-zero pivot `< 1e-12` as singular `(0.0, [])`.\n"
            "4. Complexity: O(N^3) factorization and O(N^2) triangular solve."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def plu_det_and_solve(\n"
            "    a: List[List[float]], b: List[float]\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Factorize PA=LU with partial pivoting and return (det(A), x_solution)."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return 1.0, []\n"
            "    u = [row[:] for row in a]; rhs = list(b); swaps = 0\n"
            "    for k in range(n):\n"
            "        piv = max(range(k, n), key=lambda i: abs(u[i][k]))\n"
            "        if abs(u[piv][k]) < 1e-12: return 0.0, []\n"
            "        if piv != k:\n"
            "            u[k], u[piv] = u[piv], u[k]; rhs[k], rhs[piv] = rhs[piv], rhs[k]; swaps += 1\n"
            "        for i in range(k + 1, n):\n"
            "            fac = u[i][k] / u[k][k]\n"
            "            for j in range(k, n): u[i][j] -= fac * u[k][j]\n"
            "            rhs[i] -= fac * rhs[k]\n"
            "    det = (-1.0 if (swaps & 1) else 1.0)\n"
            "    for i in range(n): det *= u[i][i]\n"
            "    x = [0.0] * n\n"
            "    for i in range(n - 1, -1, -1):\n"
            "        s = rhs[i] - sum(u[i][j] * x[j] for j in range(i + 1, n))\n"
            "        x[i] = s / u[i][i]\n"
            "    return round(det, 6), [round(v, 6) for v in x]\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_newton_raphson_poly_roots",
        "ml_numerical",
        "medium",
        "Horner Evaluation + Newton-Raphson Root Finder & Polynomial Deflation",
        "Find all real roots of polynomial `coeffs = [a_n, ..., a_0]` (`a_n * x^n + ... + a_0`) inside `[-50, 50]` by running Horner `p(x), p'(x)` Newton-Raphson from multi-start guesses + synthetic Horner polynomial deflation `(p(x) / (x - r))`!",
        "find_real_poly_roots",
        "O(deg^2 * iters) Horner Newton + synthetic deflation",
        ["numerical", "root-finding", "newton-raphson", "horner"],
        [
            "roots = find_real_poly_roots([1.0, -6.0, 11.0, -6.0]); assert len(roots) == 3 and all(abs(r - e) < 1e-4 for r, e in zip(roots, [1.0, 2.0, 3.0]))",
            "roots = find_real_poly_roots([1.0, 0.0, -4.0]); assert len(roots) == 2 and all(abs(r - e) < 1e-4 for r, e in zip(roots, [-2.0, 2.0]))",
            "assert find_real_poly_roots([1.0, 0.0, 1.0]) == []",
            "assert find_real_poly_roots([5.0]) == []",
            "roots = find_real_poly_roots([1.0, 0.0, 0.0]); assert all(abs(r) < 1e-4 for r in roots) and len(roots) == 2",
        ],
        (
            "1. Strip leading zeros and guard constant `deg == 0` returning `[]`.\n"
            "2. Synthetic deflation invariant: each converged root `r` (`|p(r)| < 1e-9`) divides `p(x)` by `(x - r)` via Horner forward recurrence `q_i = p_i + q_{i-1} * r` reducing degree strictly by `1` so duplicate or close roots never trap subsequent Newton searches!\n"
            "3. Verify each root against original polynomial before accepting and round `0.0` cleanly.\n"
            "4. Complexity: O(deg^2 * steps) scalar Horner ops."
        ),
        (
            "from typing import List\n\n\n"
            "def find_real_poly_roots(coeffs: List[float]) -> List[float]:\n"
            '    """Find real polynomial roots via Horner Newton-Raphson + synthetic deflation."""\n'
            "    cur = list(coeffs)\n"
            "    while cur and abs(cur[0]) < 1e-12: cur.pop(0)\n"
            "    if len(cur) <= 1:\n"
            "        return []\n"
            "    def eval_pd(p: List[float], x: float):\n"
            "        v = d = 0.0\n"
            "        for c in p:\n"
            "            d = d * x + v; v = v * x + c\n"
            "        return v, d\n"
            "    roots: List[float] = []\n"
            "    while len(cur) > 1:\n"
            "        found = None\n"
            "        for x0 in (-10.0, -3.5, -0.7, 0.0, 0.5, 1.5, 4.2, 12.0):\n"
            "            x = float(x0)\n"
            "            for _ in range(80):\n"
            "                v, dv = eval_pd(cur, x)\n"
            "                if abs(v) < 1e-10: found = x; break\n"
            "                if abs(dv) < 1e-14: x += 0.13; continue\n"
            "                x -= v / dv\n"
            "            if found is not None: break\n"
            "        if found is None: break\n"
            "        roots.append(round(found + 0.0, 6))\n"
            "        nxt = [cur[0]]\n"
            "        for c in cur[1:-1]: nxt.append(c + nxt[-1] * found)\n"
            "        cur = nxt\n"
            "    roots.sort()\n"
            "    return roots\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_bezier_de_casteljau_eval",
        "geometry",
        "easy",
        "De Casteljau Recursive Linear Interpolation for Arbitrary-Degree Bezier Curves",
        "Evaluate an arbitrary-degree Bezier curve with control points `ctrl: list[tuple[float, float]]` at parameters `ts: list[float]` (`0 <= t <= 1`) using De Casteljau's affine convex-combination pyramid (avoiding catastrophic Bernstein factorial overflow!), returning `[(x, y)]`!",
        "evaluate_bezier_de_casteljau",
        "O(T * D^2) convex lerp reduction",
        ["geometry", "bezier-curve", "de-casteljau", "graphics"],
        [
            "assert evaluate_bezier_de_casteljau([(0,0),(0,4),(4,4),(4,0)], [0.0, 0.5, 1.0]) == [(0.0, 0.0), (2.0, 3.0), (4.0, 0.0)]",
            "assert evaluate_bezier_de_casteljau([(1, 2), (5, 6)], [0.25]) == [(2.0, 3.0)]",
            "assert evaluate_bezier_de_casteljau([], [0.5]) == []",
            "assert evaluate_bezier_de_casteljau([(7, 9)], [0.0, 0.5, 1.0]) == [(7.0, 9.0), (7.0, 9.0), (7.0, 9.0)]",
            "assert evaluate_bezier_de_casteljau([(0,0),(10,10)], []) == []",
        ],
        (
            "1. Initialize `pts = list(control_points)` for each parameter `t`.\n"
            "2. Affine convex hull invariance: iteratively interpolating `P[i] = (1 - t)*P[i] + t*P[i+1]` reduces `len` from `D+1` to `1` strictly inside the convex hull of control points using bounded `[0, 1]` arithmetic without binomial cancellation on high-degree splines!\n"
            "3. Handle empty control points or single point cleanly.\n"
            "4. Complexity: O(|ts| * D^2) scalar ops."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def evaluate_bezier_de_casteljau(\n"
            "    ctrl: List[Tuple[float, float]], ts: List[float]\n"
            ") -> List[Tuple[float, float]]:\n"
            '    """Evaluate arbitrary-degree Bezier curve via De Casteljaus algorithm."""\n'
            "    if not ctrl or not ts:\n"
            "        return []\n"
            "    out: List[Tuple[float, float]] = []\n"
            "    for t in ts:\n"
            "        pts = [(float(x), float(y)) for x, y in ctrl]\n"
            "        omt = 1.0 - t\n"
            "        while len(pts) > 1:\n"
            "            pts = [(omt * pts[i][0] + t * pts[i + 1][0], omt * pts[i][1] + t * pts[i + 1][1]) for i in range(len(pts) - 1)]\n"
            "        out.append((round(pts[0][0], 6), round(pts[0][1], 6)))\n"
            "    return out\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_async_barrier_phase",
        "async_concurrency",
        "medium",
        "Asyncio Cyclic Phased `Barrier` (`N` Parties) Synchronizing Multi-Round Epochs",
        "Implement a reusable `N`-party asyncio cyclic barrier synchronizing `n_parties` coroutines across `n_rounds` rounds without `asyncio.Barrier` version gaps (manual `asyncio.Condition` + `generation` counter preventing fast workers from lapping slow waiters!), returning `(total_arrivals, per_round_max_generation)`!",
        "run_async_cyclic_barrier",
        "O(P * R) generation-gated asyncio.Condition",
        ["asyncio", "barrier", "synchronization", "concurrency"],
        [
            "tot, gens = run_async_cyclic_barrier(4, 3); assert tot == 12 and gens == 3",
            "assert run_async_cyclic_barrier(0, 3) == (0, 0)",
            "assert run_async_cyclic_barrier(3, 0) == (0, 0)",
            "tot, gens = run_async_cyclic_barrier(1, 5); assert tot == 5 and gens == 5",
            "tot, gens = run_async_cyclic_barrier(5, 2); assert tot == 10 and gens == 2",
        ],
        (
            "1. Guard barrier state `(count, generation)` inside `async with cond:`.\n"
            "2. Generation-epoch anti-lapping invariant: each waiter captures `my_gen = barrier.generation` BEFORE `while my_gen == barrier.generation: await cond.wait()` so the `N`-th arriving task increments `generation += 1`, resets `count = 0`, and calls `cond.notify_all()` — waking round `g` safely even if a fast worker immediately calls `wait()` for round `g + 1`!\n"
            "3. Handle `n_parties <= 0` or `n_rounds <= 0` cleanly.\n"
            "4. Complexity: O(P * R) coroutines and O(P) memory."
        ),
        (
            "import asyncio\n"
            "from typing import Tuple\n\n\n"
            "def run_async_cyclic_barrier(n_parties: int, n_rounds: int) -> Tuple[int, int]:\n"
            '    """Synchronize n_parties async workers over n_rounds via generation-safe barrier."""\n'
            "    if n_parties <= 0 or n_rounds <= 0:\n"
            "        return 0, 0\n"
            "    async def main() -> Tuple[int, int]:\n"
            "        cond = asyncio.Condition()\n"
            "        cnt = 0; gen = 0; arrivals = 0\n"
            "        async def wait_barrier() -> int:\n"
            "            nonlocal cnt, gen, arrivals\n"
            "            async with cond:\n"
            "                arrivals += 1; my_g = gen; cnt += 1\n"
            "                if cnt == n_parties:\n"
            "                    cnt = 0; gen += 1; cond.notify_all()\n"
            "                else:\n"
            "                    while my_g == gen: await cond.wait()\n"
            "                return my_g\n"
            "        async def worker(wid: int) -> None:\n"
            "            for r in range(n_rounds):\n"
            "                await asyncio.sleep(0)\n"
            "                g = await wait_barrier()\n"
            "                assert g == r\n"
            "        await asyncio.gather(*(worker(i) for i in range(n_parties)))\n"
            "        return arrivals, gen\n"
            "    return asyncio.run(main())\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_graph_bellman_spfa_arbitrage",
        "graphs",
        "easy",
        "Currency Arbitrage Detector (`log`-Transformed Negative Cycle over Exchange Matrix)",
        "Given currency names `ccys: list[str]` and pairwise exchange rates `rates[i][j] > 0` (`1 unit i -> rates[i][j] units j`), detect whether an arbitrage profit loop (`prod(rates) > 1.0`) exists by running Bellman-Ford on `-math.log(rates[i][j])`, returning `(has_arbitrage_bool, cycle_currencies)`!",
        "detect_currency_arbitrage",
        "O(V^3) negative-log cycle detection",
        ["graphs", "arbitrage", "bellman-ford", "finance"],
        [
            "ok, cyc = detect_currency_arbitrage(['USD','EUR','GBP'], [[1.0, 0.9, 0.8], [1.15, 1.0, 0.9], [1.25, 1.15, 1.0]]); assert ok and len(cyc) >= 2 and cyc[0] == cyc[-1]",
            "ok, cyc = detect_currency_arbitrage(['A', 'B'], [[1.0, 2.0], [0.5, 1.0]]); assert not ok and cyc == []",
            "assert detect_currency_arbitrage([], []) == (False, [])",
            "ok, cyc = detect_currency_arbitrage(['X'], [[1.0]]); assert not ok",
            "ok, cyc = detect_currency_arbitrage(['A','B','C'], [[1,2,0],[0,1,2],[2,0,1]]); assert ok and len(cyc) == 4",
        ],
        (
            "1. Map every positive exchange rate `r > 0` to additive edge weight `w = -math.log(r)`.\n"
            "2. Multiplicative-to-additive isomorphism invariant: `prod(r_k) > 1.0` iff `sum(-log r_k) < 0.0`, converting arbitrage profit detection directly into Bellman-Ford negative-cycle extraction with `1e-12` epsilon tolerance against floating noise!\n"
            "3. Backtrack `n` steps from any `n`-th-pass relaxed vertex to extract clean currency cycle `[C0..C0]`.\n"
            "4. Complexity: O(V^3) time and O(V^2) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def detect_currency_arbitrage(\n"
            "    ccys: List[str], rates: List[List[float]]\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Detect currency arbitrage cycle prod(rates)>1 via -log Bellman-Ford."""\n'
            "    n = len(ccys)\n"
            "    if n <= 1:\n"
            "        return False, []\n"
            "    edges: List[Tuple[int, int, float]] = []\n"
            "    for i in range(n):\n"
            "        for j in range(n):\n"
            "            if i != j and rates[i][j] > 0.0:\n"
            "                edges.append((i, j, -math.log(rates[i][j])))\n"
            "    dist = [0.0] * n; par = [-1] * n; x = -1\n"
            "    for _ in range(n):\n"
            "        x = -1\n"
            "        for u, v, w in edges:\n"
            "            if dist[u] + w < dist[v] - 1e-12:\n"
            "                dist[v] = dist[u] + w; par[v] = u; x = v\n"
            "        if x == -1: return False, []\n"
            "    for _ in range(n): x = par[x]\n"
            "    cyc: List[int] = []; cur = x\n"
            "    while True:\n"
            "        cyc.append(cur)\n"
            "        if cur == x and len(cyc) > 1: break\n"
            "        cur = par[cur]\n"
            "    cyc.reverse()\n"
            "    return True, [ccys[i] for i in cyc]\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_regex_nfa_thompson_match",
        "parsing_compilers",
        "hard",
        "Full-Match NFA Simulation (`a|b`, `.`, `*`, `+`, `?`, `()`) Without Backtracking ReDoS",
        "Compile regex pattern supporting literals, `.`, `*`, `+`, `?`, `|`, and `(...)` into Thompson NFA epsilon-transitions and run Glushkov/Thompson multi-state BFS simulation (`O(P * |text|)`) matching full `text: str` cleanly in linear text time (immune to `(a+)+b` ReDoS hang!)!",
        "thompson_nfa_fullmatch",
        "O(|P| * |T|) linear-time Thompson NFA simulation",
        ["compilers", "regex", "thompson-nfa", "redos-immune"],
        [
            "assert thompson_nfa_fullmatch('(a+)+b', 'aaaaaaaaaaaaaaaaaaaaab') is True",
            "assert thompson_nfa_fullmatch('(a+)+b', 'aaaaaaaaaaaaaaaaaaaaac') is False",
            "assert thompson_nfa_fullmatch('(cat|dog)s?', 'dogs') is True and thompson_nfa_fullmatch('(cat|dog)s?', 'cat') is True",
            "assert thompson_nfa_fullmatch('a.*z', 'abcz') is True and thompson_nfa_fullmatch('', '') is True",
            "assert thompson_nfa_fullmatch('ab?c', 'ac') is True and thompson_nfa_fullmatch('ab?c', 'abbc') is False",
        ],
        (
            "1. Parse regex with recursive-descent (`alt -> concat -> quant -> atom`) inserting explicit split/match NFA nodes.\n"
            "2. Multi-state NFA frontier invariant: compute epsilon-closure over active state set `S` step-by-step per input character `ch`, capping active states at `<= |NFA|` so pathological `(a+)+b` over 50 `'a'`s runs in `O(|P| * |T|)` microseconds instead of `2^50` backtracking!\n"
            "3. Guard duplicate epsilon loops via `seen` set.\n"
            "4. Complexity: O(|pattern| * |text|) time and O(|pattern|) state nodes."
        ),
        (
            "from typing import List, Optional, Set, Tuple\n\n\n"
            "def thompson_nfa_fullmatch(pattern: str, text: str) -> bool:\n"
            '    """Simulate Thompson NFA fullmatch in O(|P|*|T|) avoiding backtracking ReDoS."""\n'
            "    states: List[Tuple[Optional[str], int, int]] = []\n"
            "    def new_st(ch: Optional[str], o1: int = -1, o2: int = -1) -> int:\n"
            "        states.append((ch, o1, o2)); return len(states) - 1\n"
            "    pos = 0\n"
            "    def parse_alt() -> Tuple[int, List[Tuple[int, int]]]:\n"
            "        s1, e1 = parse_cat()\n"
            "        while pos < len(pattern) and pattern[pos] == '|':\n"
            "            nonlocal_p = pos\n"
            "            s2, e2 = _adv_cat()\n"
            "            sp = new_st(None, s1, s2); s1 = sp; e1 = e1 + e2\n"
            "        return s1, e1\n"
            "    def _adv_cat() -> Tuple[int, List[Tuple[int, int]]]:\n"
            "        nonlocal pos\n"
            "        pos += 1; return parse_cat()\n"
            "    def patch(dangles: List[Tuple[int, int]], tgt: int) -> None:\n"
            "        for st_i, slot in dangles:\n"
            "            c, a, b = states[st_i]\n"
            "            states[st_i] = (c, tgt, b) if slot == 1 else (c, a, tgt)\n"
            "    def parse_cat() -> Tuple[int, List[Tuple[int, int]]]:\n"
            "        start = -1; outs: List[Tuple[int, int]] = []\n"
            "        while pos < len(pattern) and pattern[pos] not in (')', '|'):\n"
            "            s2, e2 = parse_quant()\n"
            "            if start == -1: start, outs = s2, e2\n"
            "            else: patch(outs, s2); outs = e2\n"
            "        if start == -1:\n"
            "            e = new_st(None); return e, [(e, 1)]\n"
            "        return start, outs\n"
            "    def parse_quant() -> Tuple[int, List[Tuple[int, int]]]:\n"
            "        nonlocal pos\n"
            "        if pattern[pos] == '(':\n"
            "            pos += 1; s, e = parse_alt(); pos += 1\n"
            "        else:\n"
            "            ch = pattern[pos]; pos += 1\n"
            "            st = new_st(ch); s, e = st, [(st, 1)]\n"
            "        while pos < len(pattern) and pattern[pos] in ('*', '+', '?'):\n"
            "            q = pattern[pos]; pos += 1\n"
            "            if q == '*':\n"
            "                sp = new_st(None, s, -1); patch(e, sp); s, e = sp, [(sp, 2)]\n"
            "            elif q == '+':\n"
            "                sp = new_st(None, s, -1); patch(e, sp); e = [(sp, 2)]\n"
            "            else:\n"
            "                sp = new_st(None, s, -1); e = e + [(sp, 2)]; s = sp\n"
            "        return s, e\n"
            "    s0, outs = parse_alt()\n"
            "    acc = new_st('__ACC__')\n"
            "    patch(outs, acc)\n"
            "    def eclose(seed: Set[int]) -> Set[int]:\n"
            "        res = set(seed); stk = list(seed)\n"
            "        while stk:\n"
            "            u = stk.pop(); ch, o1, o2 = states[u]\n"
            "            if ch is None:\n"
            "                for nx in (o1, o2):\n"
            "                    if nx != -1 and nx not in res: res.add(nx); stk.append(nx)\n"
            "        return res\n"
            "    cur = eclose({s0})\n"
            "    for ch in text:\n"
            "        nxt: Set[int] = set()\n"
            "        for u in cur:\n"
            "            sc, o1, _ = states[u]\n"
            "            if sc is not None and sc != '__ACC__' and (sc == '.' or sc == ch) and o1 != -1:\n"
            "                nxt.add(o1)\n"
            "        cur = eclose(nxt)\n"
            "        if not cur: return False\n"
            "    return acc in cur\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_graph_scc_2sat_extra_flow",
        "graphs",
        "medium",
        "DAG All-Pairs Reachability Bitset Transitive Closure (`O(V * (V + E) / W)`)",
        "Compute exact reachability bitmasks (`reach[u] = sorted list of nodes reachable from u` including `u` via `>= 0` edges) over a directed graph `0..n-1` (`edges: list[tuple[u, v]]`) using Tarjan SCC + Python arbitrary-precision integer bitmask OR propagation in topological reverse order!",
        "transitive_closure_bitsets",
        "O(V * (V + E) / word) DAG bitset DP",
        ["graphs", "transitive-closure", "bitset", "reachability"],
        [
            "assert transitive_closure_bitsets(4, [(0,1),(1,2),(2,3)]) == [[0,1,2,3],[1,2,3],[2,3],[3]]",
            "assert transitive_closure_bitsets(3, [(0,1),(1,0),(1,2)]) == [[0,1,2],[0,1,2],[2]]",
            "assert transitive_closure_bitsets(0, []) == []",
            "assert transitive_closure_bitsets(2, []) == [[0], [1]]",
            "assert transitive_closure_bitsets(3, [(0,1),(0,2)]) == [[0,1,2],[1],[2]]",
        ],
        (
            "1. Collapse cycles into SCCs via iterative Kosaraju (`comp[0..K-1]` ordered topologically).\n"
            "2. Arbitrary-precision bitset OR invariant: represent vertex reachability of each SCC as ONE Python big-int bitmask (`base_mask | union_{c_next} reach[c_next]`) and sweep SCCs in REVERSE topological order in `O((V + E) * V / 64)` native C-speed integer bitwise ops!\n"
            "3. Unpack set bits per node cleanly.\n"
            "4. Complexity: O(V * E / 64 + V^2) time and space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def transitive_closure_bitsets(\n"
            "    n: int, edges: List[Tuple[int, int]]\n"
            ") -> List[List[int]]:\n"
            '    """Compute exact directed reachability sets via Kosaraju SCC + int bitsets."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    radj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v); radj[v].append(u)\n"
            "    vis = [False] * n; order: List[int] = []\n"
            "    for s in range(n):\n"
            "        if vis[s]: continue\n"
            "        stk = [(s, 0)]\n"
            "        while stk:\n"
            "            u, i = stk.pop()\n"
            "            if i == 0:\n"
            "                if vis[u]: continue\n"
            "                vis[u] = True\n"
            "            if i < len(adj[u]):\n"
            "                stk.append((u, i + 1))\n"
            "                if not vis[adj[u][i]]: stk.append((adj[u][i], 0))\n"
            "            else:\n"
            "                order.append(u)\n"
            "    comp = [-1] * n; cid = 0; c_masks: List[int] = []\n"
            "    for s in reversed(order):\n"
            "        if comp[s] != -1: continue\n"
            "        comp[s] = cid; q = [s]; m = 0\n"
            "        while q:\n"
            "            u = q.pop(); m |= 1 << u\n"
            "            for v in radj[u]:\n"
            "                if comp[v] == -1: comp[v] = cid; q.append(v)\n"
            "        c_masks.append(m); cid += 1\n"
            "    dag: List[Set[int]] = [set() for _ in range(cid)]\n"
            "    for u, v in edges:\n"
            "        if comp[u] != comp[v]: dag[comp[u]].add(comp[v])\n"
            "    for c in range(cid - 1, -1, -1):\n"
            "        for nxt in dag[c]: c_masks[c] |= c_masks[nxt]\n"
            "    return [[j for j in range(n) if (c_masks[comp[i]] >> j) & 1] for i in range(n)]\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_dp_tsp_bitmask_path",
        "dynamic_programming",
        "medium",
        "Held-Karp Shortest Open Hamiltonian Path Visiting All Nodes Starting at `0`",
        "Given complete symmetric/asymmetric distance matrix `dist[i][j]` (`N x N`, `N <= 16`), find the minimum cost of an open path starting at `0` and visiting every node `0..N-1` (NOT returning to `0`!), returning `(min_cost, visit_order)`!",
        "shortest_open_hamiltonian_path",
        "O(N^2 * 2^N) Held-Karp bitmask DP",
        ["dynamic-programming", "bitmask-dp", "tsp", "hamiltonian-path"],
        [
            "c, p = shortest_open_hamiltonian_path([[0,10,15,20],[10,0,35,25],[15,35,0,30],[20,25,30,0]]); assert c == 65 and p[0] == 0 and set(p) == {0, 1, 2, 3}",
            "assert shortest_open_hamiltonian_path([[0]]) == (0, [0])",
            "assert shortest_open_hamiltonian_path([]) == (0, [])",
            "c, p = shortest_open_hamiltonian_path([[0, 1, 100], [1, 0, 2], [100, 2, 0]]); assert (c, p) == (3, [0, 1, 2])",
            "c, p = shortest_open_hamiltonian_path([[0, 5], [5, 0]]); assert (c, p) == (5, [0, 1])",
        ],
        (
            "1. Initialize `dp[mask][last]` (`1 << N` by `N`) to `INF`, setting `dp[1][0] = 0`.\n"
            "2. Optimal prefix-subset invariant: shortest tour visiting `mask` ending at `v` transitions strictly from `(mask ^ (1 << v), u)` adding `dist[u][v]`; recording argmin `parent[mask][v] = u` enables exact path reconstruction from `argmin_v dp[full][v]`!\n"
            "3. Handle `N <= 1` cleanly.\n"
            "4. Complexity: O(N^2 * 2^N) time and O(N * 2^N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def shortest_open_hamiltonian_path(\n"
            "    dist: List[List[int]]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Find minimum cost open path from 0 visiting all vertices via Held-Karp DP."""\n'
            "    n = len(dist)\n"
            "    if n == 0: return 0, []\n"
            "    if n == 1: return 0, [0]\n"
            "    INF = 10 ** 18; full = (1 << n) - 1\n"
            "    dp = [[INF] * n for _ in range(1 << n)]\n"
            "    par = [[-1] * n for _ in range(1 << n)]\n"
            "    dp[1][0] = 0\n"
            "    for mask in range(1, 1 << n):\n"
            "        if not (mask & 1): continue\n"
            "        for u in range(n):\n"
            "            du = dp[mask][u]\n"
            "            if du >= INF // 2: continue\n"
            "            for v in range(1, n):\n"
            "                if not (mask & (1 << v)):\n"
            "                    nm = mask | (1 << v); cand = du + dist[u][v]\n"
            "                    if cand < dp[nm][v]: dp[nm][v] = cand; par[nm][v] = u\n"
            "    last = min(range(1, n), key=lambda v: dp[full][v])\n"
            "    best_c = dp[full][last]; path: List[int] = []; m = full; cur = last\n"
            "    while cur != -1:\n"
            "        path.append(cur); nxt = par[m][cur]; m ^= (1 << cur); cur = nxt\n"
            "    path.reverse()\n"
            "    return best_c, path\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_convex_poly_minkowski_sum",
        "geometry",
        "medium",
        "2D Convex Polygon Minkowski Sum (`O(N + M)` Edge-Angle Merge)",
        "Compute the exact Minkowski Sum `P + Q = {p + q | p in P, q in Q}` of two CCW convex polygons `p` and `q` in linear `O(|P| + |Q|)` time by merging edge vectors sorted by polar angle starting from bottom-most-leftmost vertices!",
        "minkowski_sum_convex",
        "O(N + M) edge-vector polar merge",
        ["geometry", "minkowski-sum", "convex-polygon", "collision"],
        [
            "res = minkowski_sum_convex([(0,0),(2,0),(2,2),(0,2)], [(0,0),(1,0),(1,1),(0,1)]); assert res == [(0,0),(3,0),(3,3),(0,3)]",
            "assert minkowski_sum_convex([], [(0,0),(1,0),(0,1)]) == []",
            "res = minkowski_sum_convex([(0,0),(1,0),(0,1)], [(10,10)]); assert res == [(10,10),(11,10),(10,11)]",
            "res = minkowski_sum_convex([(0,0),(2,0),(1,2)], [(0,0),(2,0),(1,2)]); assert len(res) == 3 and (4,0) in res",
            "res = minkowski_sum_convex([(0,0),(1,0),(1,1),(0,1)], [(0,0),(2,0),(1,1)]); assert len(res) >= 4",
        ],
        (
            "1. Rotate both CCW convex polygons to start at minimum `(y, x)` vertex.\n"
            "2. Parallel-edge cross merge invariant: stepping `i` or `j` (or both when cross product `== 0`, merging collinear parallel edges into one!) in polar CCW order traces EVERY boundary vertex of `P + Q` cleanly in `O(N + M)`!\n"
            "3. Handle single-point translation (`len == 1`) directly.\n"
            "4. Complexity: O(N + M) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def minkowski_sum_convex(\n"
            "    p: List[Tuple[int, int]], q: List[Tuple[int, int]]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Compute Minkowski Sum of two CCW convex polygons in O(N + M)."""\n'
            "    if not p or not q:\n"
            "        return []\n"
            "    if len(p) == 1: return [(p[0][0] + x, p[0][1] + y) for x, y in q]\n"
            "    if len(q) == 1: return [(x + q[0][0], y + q[0][1]) for x, y in p]\n"
            "    def reorder(poly: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            "        idx = min(range(len(poly)), key=lambda i: (poly[i][1], poly[i][0]))\n"
            "        return poly[idx:] + poly[:idx]\n"
            "    P = reorder(p); Q = reorder(q)\n"
            "    n, m = len(P), len(Q); i = j = 0; res: List[Tuple[int, int]] = []\n"
            "    while i < n or j < m:\n"
            "        res.append((P[i % n][0] + Q[j % m][0], P[i % n][1] + Q[j % m][1]))\n"
            "        vx = P[(i + 1) % n][0] - P[i % n][0]; vy = P[(i + 1) % n][1] - P[i % n][1]\n"
            "        wx = Q[(j + 1) % m][0] - Q[j % m][0]; wy = Q[(j + 1) % m][1] - Q[j % m][1]\n"
            "        cr = vx * wy - vy * wx\n"
            "        if i < n and (j == m or cr >= 0): i += 1\n"
            "        if j < m and (i == n or cr <= 0): j += 1\n"
            "    return res\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_graph_max_clique_tomita",
        "graphs",
        "medium",
        "Exact Maximum Weighted Independent Set on Tree (`O(N)` Tree DP)",
        "Given vertex weights `weights: list[int]` and tree edges `edges: list[tuple[u, v]]` on `0..n-1`, compute the maximum total weight of an independent set (no two adjacent nodes selected!) AND recover sorted chosen vertices via `O(N)` iterative Tree DP!",
        "tree_max_weight_independent_set",
        "O(N) iterative postorder take/skip Tree DP",
        ["trees", "dynamic-programming", "independent-set", "linear-time"],
        [
            "w, nodes = tree_max_weight_independent_set([10, 20, 5, 100], [(0,1),(1,2),(1,3)]); assert w == 115 and nodes == [0, 2, 3]",
            "assert tree_max_weight_independent_set([], []) == (0, [])",
            "assert tree_max_weight_independent_set([7], []) == (7, [0])",
            "w, nodes = tree_max_weight_independent_set([-5, 10], [(0, 1)]); assert w == 10 and nodes == [1]",
            "w, nodes = tree_max_weight_independent_set([-2, -3], [(0, 1)]); assert w == 0 and nodes == []",
        ],
        (
            "1. Compute iterative DFS postorder traversal with `parent` pointers rooted at `0`.\n"
            "2. Dual take/skip state invariant: for every node `u`, `dp[u][1] = w[u] + sum(dp[v][0])` (forcing children skipped) while `dp[u][0] = sum(max(dp[v][0], dp[v][1]))`, clamping root choice cleanly at `0` when all weights are negative!\n"
            "3. Reconstruct exact chosen vertex subset top-down.\n"
            "4. Complexity: O(N) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def tree_max_weight_independent_set(\n"
            "    weights: List[int], edges: List[Tuple[int, int]]\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Compute maximum-weight independent set on a tree in O(N) iterative DP."""\n'
            "    n = len(weights)\n"
            "    if n == 0:\n"
            "        return 0, []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges: adj[u].append(v); adj[v].append(u)\n"
            "    par = [-1] * n; order: List[int] = []; stk = [0]\n"
            "    while stk:\n"
            "        u = stk.pop(); order.append(u)\n"
            "        for v in adj[u]:\n"
            "            if v != par[u]: par[v] = u; stk.append(v)\n"
            "    dp0 = [0] * n; dp1 = [weights[i] for i in range(n)]\n"
            "    for u in reversed(order):\n"
            "        for v in adj[u]:\n"
            "            if v != par[u]:\n"
            "                dp0[u] += max(dp0[v], dp1[v])\n"
            "                dp1[u] += dp0[v]\n"
            "    chosen: List[int] = []\n"
            "    tstk: List[Tuple[int, bool]] = [(0, dp1[0] > dp0[0])]\n"
            "    while tstk:\n"
            "        u, take = tstk.pop()\n"
            "        if take: chosen.append(u)\n"
            "        for v in adj[u]:\n"
            "            if v != par[u]:\n"
            "                tstk.append((v, False if take else (dp1[v] > dp0[v])))\n"
            "    chosen.sort()\n"
            "    return max(dp0[0], dp1[0]), chosen\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_graph_topological_dp_count",
        "graphs",
        "medium",
        "Minimum Spanning Forest with Mandatory Forced Edges & Cycle-Conflict Rejection",
        "Given weighted undirected edges `[(u, v, w, must_include_bool)]` on `0..n-1`, include ALL mandatory edges first (raising/returning `None` if mandatory edges form a cycle!), then greedily add optional lowest-weight edges connecting distinct components via Kruskal, returning `(total_weight, sorted_chosen_edge_indices)` or `None`!",
        "constrained_mst_with_forced_edges",
        "O(E log E) forced-first Kruskal MST",
        ["graphs", "mst", "kruskal", "constrained-spanning-tree"],
        [
            "res = constrained_mst_with_forced_edges(4, [(0,1,10,True),(0,2,1,False),(1,2,2,False),(2,3,4,False)]); assert res == (15, [0, 1, 3])",
            "assert constrained_mst_with_forced_edges(3, [(0,1,1,True),(1,2,1,True),(0,2,1,True)]) is None",
            "assert constrained_mst_with_forced_edges(3, [(0,1,5,False)]) is None",
            "assert constrained_mst_with_forced_edges(1, []) == (0, [])",
            "assert constrained_mst_with_forced_edges(2, [(0,1,7,True)]) == (7, [0])",
        ],
        (
            "1. Pass 1 unions every `must_include=True` edge into DSU; if `find(u) == find(v)` on a mandatory edge, fail immediately returning `None` (no cycle allowed in a tree!).\n"
            "2. Matroid contraction optimality invariant: contracting mandatory forest components upfront leaves the optimal remaining edge set identically solvable by sorting optional edges ascending by `(weight, orig_idx)` and running greedy Kruskal!\n"
            "3. Verify final component count `== 1` (`used == n - 1`).\n"
            "4. Complexity: O(E log E) time and O(V + E) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def constrained_mst_with_forced_edges(\n"
            "    n: int, edges: List[Tuple[int, int, int, bool]]\n"
            ") -> Optional[Tuple[int, List[int]]]:\n"
            '    """Build minimum spanning tree requiring all forced edges without cycles."""\n'
            "    if n <= 1:\n"
            "        return (0, []) if n == 1 else None\n"
            "    p = list(range(n)); sz = [1] * n\n"
            "    def find(x: int) -> int:\n"
            "        while p[x] != x: p[x] = p[p[x]]; x = p[x]\n"
            "        return x\n"
            "    tot = 0; picked: List[int] = []; opt: List[Tuple[int, int, int, int]] = []\n"
            "    for idx, (u, v, w, must) in enumerate(edges):\n"
            "        if must:\n"
            "            ru, rv = find(u), find(v)\n"
            "            if ru == rv: return None\n"
            "            if sz[ru] < sz[rv]: ru, rv = rv, ru\n"
            "            p[rv] = ru; sz[ru] += sz[rv]; tot += w; picked.append(idx)\n"
            "        else:\n"
            "            opt.append((w, idx, u, v))\n"
            "    opt.sort()\n"
            "    for w, idx, u, v in opt:\n"
            "        ru, rv = find(u), find(v)\n"
            "        if ru != rv:\n"
            "            if sz[ru] < sz[rv]: ru, rv = rv, ru\n"
            "            p[rv] = ru; sz[ru] += sz[rv]; tot += w; picked.append(idx)\n"
            "    if len(picked) != n - 1:\n"
            "        return None\n"
            "    return tot, sorted(picked)\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_graph_steiner_dp_small",
        "graphs",
        "hard",
        "Dreyfus-Wagner Exact Steiner Tree Connecting `K` Terminal Nodes (`O(3^K N + 2^K N^2)`)",
        "Find the minimum total weight subgraph connecting all `terminals: list[int]` (`len(K) <= 8`) inside undirected weighted graph `edges: list[tuple[u, v, w]]` (`0..n-1`) using Dreyfus-Wagner subset DP + multi-source Dijkstra, returning `min_steiner_weight`!",
        "dreyfus_wagner_steiner_tree",
        "O(3^K * N + 2^K * E log N) Steiner subset DP",
        ["graphs", "steiner-tree", "dreyfus-wagner", "dp"],
        [
            "assert dreyfus_wagner_steiner_tree(5, [(0,1,4),(1,2,4),(0,3,2),(1,3,2),(2,3,2),(3,4,1)], [0, 1, 2]) == 6",
            "assert dreyfus_wagner_steiner_tree(4, [(0,1,5),(1,2,5),(2,3,5)], [0, 3]) == 15",
            "assert dreyfus_wagner_steiner_tree(3, [], [0]) == 0",
            "assert dreyfus_wagner_steiner_tree(3, [], []) == 0",
            "assert dreyfus_wagner_steiner_tree(4, [(0,1,1),(1,2,1),(2,3,1)], [0, 2, 3]) == 3",
        ],
        (
            "1. Initialize `dp[1 << ti][terminals[ti]] = 0` for each terminal index `ti`.\n"
            "2. Subtree-merge + shortest-path propagation invariant: for each subset `mask = 1..(1<<K)-1`, FIRST merge submasks `dp[mask][v] = min(dp[sub][v] + dp[mask^sub][v])` representing degree >= 2 branch points `v`, THEN relax ALL graph edges via Dijkstra across `dp[mask][*]` extending the shared root to every neighbor!\n"
            "3. Return `min_v dp[full][v]` (or `None` if disconnected).\n"
            "4. Complexity: O(3^K * N + 2^K * E log N) time."
        ),
        (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def dreyfus_wagner_steiner_tree(\n"
            "    n: int, edges: List[Tuple[int, int, int]], terminals: List[int]\n"
            ") -> Optional[int]:\n"
            '    """Compute exact minimum Steiner Tree weight via Dreyfus-Wagner DP."""\n'
            "    k = len(terminals)\n"
            "    if k <= 1:\n"
            "        return 0\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w)); adj[v].append((u, w))\n"
            "    INF = 10 ** 18\n"
            "    dp = [[INF] * n for _ in range(1 << k)]\n"
            "    for ti, node in enumerate(terminals):\n"
            "        dp[1 << ti][node] = 0\n"
            "    for mask in range(1, 1 << k):\n"
            "        sub = (mask - 1) & mask\n"
            "        while sub:\n"
            "            other = mask ^ sub\n"
            "            if sub < other:\n"
            "                for v in range(n):\n"
            "                    cand = dp[sub][v] + dp[other][v]\n"
            "                    if cand < dp[mask][v]: dp[mask][v] = cand\n"
            "            sub = (sub - 1) & mask\n"
            "        pq = [(dp[mask][v], v) for v in range(n) if dp[mask][v] < INF // 2]\n"
            "        heapq.heapify(pq)\n"
            "        while pq:\n"
            "            d, u = heapq.heappop(pq)\n"
            "            if d > dp[mask][u]: continue\n"
            "            for v, w in adj[u]:\n"
            "                if d + w < dp[mask][v]:\n"
            "                    dp[mask][v] = d + w; heapq.heappush(pq, (d + w, v))\n"
            "    ans = min(dp[(1 << k) - 1])\n"
            "    return None if ans >= INF // 2 else ans\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_number_theory_crt_general",
        "number_theory",
        "medium",
        "Non-Coprime General Chinese Remainder Theorem (`x = r_i mod m_i`) Merger",
        "Solve an arbitrary system of linear congruences `[(rem_i, mod_i)]` where moduli `mod_i` are NOT necessarily pairwise coprime using pairwise Extended GCD reduction, returning `(x_min_nonneg, lcm_mod)` or `None` if inconsistent!",
        "solve_general_crt",
        "O(K log M) iterative non-coprime congruence merge",
        ["number-theory", "crt", "extgcd", "modular-arithmetic"],
        [
            "assert solve_general_crt([(2, 4), (4, 6)]) == (10, 12)",
            "assert solve_general_crt([(1, 4), (2, 6)]) is None",
            "assert solve_general_crt([]) == (0, 1)",
            "assert solve_general_crt([(2, 3), (3, 5), (2, 7)]) == (23, 105)",
            "assert solve_general_crt([(0, 6), (0, 9)]) == (0, 18)",
        ],
        (
            "1. Start with identity state `(x = 0, m = 1)`.\n"
            "2. Non-coprime consistency invariant: merging `(x, m)` with `(r2, m2)` requires `(r2 - x) % g == 0` where `g, p, _ = extgcd(m, m2)`; otherwise NO solution exists (`None`); when consistent, advance `k = ((r2 - x) // g) * p % (m2 // g)`, `new_m = lcm(m, m2)`, and `new_x = (x + m * k) % new_m`!\n"
            "3. Keep `x` strictly in `[0, lcm - 1]`.\n"
            "4. Complexity: O(K log max_m) time and O(1) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def solve_general_crt(\n"
            "    congs: List[Tuple[int, int]]\n"
            ") -> Optional[Tuple[int, int]]:\n"
            '    """Solve general possibly non-coprime CRT returning (min_x, lcm) or None."""\n'
            "    def egcd(a: int, b: int) -> Tuple[int, int, int]:\n"
            "        if b == 0: return a, 1, 0\n"
            "        g, x1, y1 = egcd(b, a % b)\n"
            "        return g, y1, x1 - (a // b) * y1\n"
            "    x, m = 0, 1\n"
            "    for r2, m2 in congs:\n"
            "        if m2 <= 0: return None\n"
            "        r2 %= m2\n"
            "        g, p, _ = egcd(m, m2)\n"
            "        diff = r2 - x\n"
            "        if diff % g != 0: return None\n"
            "        step = m2 // g\n"
            "        k = ((diff // g) * p) % step\n"
            "        lcm = m * step\n"
            "        x = (x + m * k) % lcm\n"
            "        m = lcm\n"
            "    return x, m\n"
        ),
    ),
    _mk_fnl(
        "w3_fnl_segment_tree_max_subarray",
        "data_structures",
        "hard",
        "Dynamic Point-Update Maximum Contiguous Subarray Sum Segment Tree (`GSS1/GSS3`)",
        "Support point updates `('set', idx, val)` and inclusive range queries `('max_sub', l, r)` over `arr: list[int]` using a Segment Tree storing 4 fields `(total_sum, best_prefix, best_suffix, best_subarray)` per node in `O(log N)`!",
        "run_dynamic_max_subarray_segtree",
        "O((N + Q) log N) monoid merge segment tree",
        ["segment-tree", "kadane", "monoid", "data-structures"],
        [
            "assert run_dynamic_max_subarray_segtree([1, -2, 3, 4, -1, 2], [('max_sub', 0, 5), ('set', 1, 5), ('max_sub', 0, 5), ('max_sub', 2, 4)]) == [8, 14, 7]",
            "assert run_dynamic_max_subarray_segtree([-5, -2, -9], [('max_sub', 0, 2), ('set', 1, -1), ('max_sub', 0, 2)]) == [-2, -1]",
            "assert run_dynamic_max_subarray_segtree([], []) == []",
            "assert run_dynamic_max_subarray_segtree([10], [('max_sub', 0, 0)]) == [10]",
            "assert run_dynamic_max_subarray_segtree([2, -10, 4], [('max_sub', 0, 2)]) == [4]",
        ],
        (
            "1. Store monoid 4-tuple `(tot, pref, suff, best)` at every Segment Tree node (`tot = sum`, non-empty `pref/suff/best`!).\n"
            "2. Associative cross-boundary monoid merge invariant: merging `(L, R)` computes `tot = L.tot + R.tot`, `pref = max(L.pref, L.tot + R.pref)`, `suff = max(R.suff, R.tot + L.suff)`, and `best = max(L.best, R.best, L.suff + R.pref)` cleanly handling all-negative subarrays without empty-zero inflation!\n"
            "3. Handle arbitrary point replacements.\n"
            "4. Complexity: O(N + Q log N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def run_dynamic_max_subarray_segtree(\n"
            "    arr: List[int], ops: List[Tuple[Any, ...]]\n"
            ") -> List[int]:\n"
            '    """Process point-set and non-empty range max subarray sum via Segment Tree."""\n'
            "    n = len(arr)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    M = Tuple[int, int, int, int]\n"
            "    def combine(L: M, R: M) -> M:\n"
            "        return (\n"
            "            L[0] + R[0],\n"
            "            max(L[1], L[0] + R[1]),\n"
            "            max(R[2], R[0] + L[2]),\n"
            "            max(L[3], R[3], L[2] + R[1]),\n"
            "        )\n"
            "    seg: List[M] = [(0, 0, 0, 0)] * (4 * n)\n"
            "    def build(u: int, l: int, r: int) -> None:\n"
            "        if l == r:\n"
            "            v = arr[l]; seg[u] = (v, v, v, v); return\n"
            "        m = (l + r) // 2; build(2 * u, l, m); build(2 * u + 1, m + 1, r)\n"
            "        seg[u] = combine(seg[2 * u], seg[2 * u + 1])\n"
            "    def upd(u: int, l: int, r: int, idx: int, v: int) -> None:\n"
            "        if l == r:\n"
            "            seg[u] = (v, v, v, v); return\n"
            "        m = (l + r) // 2\n"
            "        if idx <= m: upd(2 * u, l, m, idx, v)\n"
            "        else: upd(2 * u + 1, m + 1, r, idx, v)\n"
            "        seg[u] = combine(seg[2 * u], seg[2 * u + 1])\n"
            "    def qry(u: int, l: int, r: int, ql: int, qr: int) -> M:\n"
            "        if ql <= l and r <= qr: return seg[u]\n"
            "        m = (l + r) // 2\n"
            "        if qr <= m: return qry(2 * u, l, m, ql, qr)\n"
            "        if ql > m: return qry(2 * u + 1, m + 1, r, ql, qr)\n"
            "        return combine(qry(2 * u, l, m, ql, qr), qry(2 * u + 1, m + 1, r, ql, qr))\n"
            "    build(1, 0, n - 1)\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'set': upd(1, 0, n - 1, int(op[1]), int(op[2]))\n"
            "        elif op[0] == 'max_sub': out.append(qry(1, 0, n - 1, int(op[1]), int(op[2]))[3])\n"
            "    return out\n"
        ),
    ),
]
