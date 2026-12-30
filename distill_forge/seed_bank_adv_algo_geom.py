"""Curated Advanced Algorithms, Geometry, Strings, Polynomials & DP CoT seeds."""

from __future__ import annotations

from typing import Any


def _mk_ag(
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


ADV_ALGO_GEOM_SEEDS: list[dict[str, Any]] = [
    _mk_ag(
        "adv_push_relabel_maxflow",
        "graphs",
        "hard",
        "Goldberg-Tarjan Push-Relabel Maximum Flow with Highest-Label Selection",
        "Given `n` vertices, directed capacity edges `(u, v, cap)`, `source`, and `sink`, implement Goldberg-Tarjan Push-Relabel (`height[source] = n`, preflow saturating source out-edges, highest-label excess vertex discharge with push & relabel) returning exact max s-t flow.",
        "push_relabel_max_flow",
        "O(V^2 sqrt(E)) time and O(V + E) space",
        ["graphs", "max-flow", "push-relabel"],
        [
            "assert push_relabel_max_flow(6, [(0,1,16),(0,2,13),(1,2,10),(1,3,12),(2,1,4),(2,4,14),(3,2,9),(3,5,20),(4,3,7),(4,5,4)], 0, 5) == 23",
            "assert push_relabel_max_flow(4, [(0,1,5),(2,3,5)], 0, 3) == 0",
            "assert push_relabel_max_flow(2, [(0,1,10),(0,1,7)], 0, 1) == 17",
            "assert push_relabel_max_flow(3, [(0,1,10),(1,2,4)], 0, 2) == 4",
            "assert push_relabel_max_flow(1, [], 0, 0) == 0",
        ],
        (
            "1. Initialize preflow: set `height[source] = n` and push full capacity along every outgoing edge `(source, v, c)` updating `excess[v] += c` and reverse residual capacities.\n"
            "2. Preflow-push invariant: while any non-terminal vertex `u != source, sink` holds `excess[u] > 0` (preferring highest `height[u]`), discharge `u` by pushing `min(excess[u], cap)` to neighbors at `height[v] == height[u] - 1`, or relabeling `height[u] = 1 + min(height[v] | cap > 0)` when blocked!\n"
            "3. Edge cases: `source == sink`, disconnected graphs, parallel edges, and `n <= 1`.\n"
            "4. Complexity: O(V^2 sqrt(E)) typical time and O(V + E) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def push_relabel_max_flow(n: int, edges: List[Tuple[int, int, int]], source: int, sink: int) -> int:\n"
            '    """Compute exact s-t max flow via Goldberg-Tarjan Push-Relabel."""\n'
            "    if n <= 1 or source == sink:\n"
            "        return 0\n"
            "    adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, c in edges:\n"
            "        if c > 0 and u != v:\n"
            "            adj[u].append([v, len(adj[v]), c])\n"
            "            adj[v].append([u, len(adj[u]) - 1, 0])\n"
            "    height = [0] * n\n"
            "    height[source] = n\n"
            "    excess = [0] * n\n"
            "    for e in adj[source]:\n"
            "        v, rev, cap = e\n"
            "        if cap > 0:\n"
            "            e[2] = 0\n"
            "            adj[v][rev][2] += cap\n"
            "            excess[v] += cap\n"
            "            excess[source] -= cap\n"
            "    ptr = [0] * n\n"
            "    while True:\n"
            "        active = [u for u in range(n) if u != source and u != sink and excess[u] > 0]\n"
            "        if not active:\n"
            "            break\n"
            "        u = max(active, key=lambda x: height[x])\n"
            "        while excess[u] > 0:\n"
            "            if ptr[u] < len(adj[u]):\n"
            "                e = adj[u][ptr[u]]\n"
            "                v, rev, cap = e\n"
            "                if cap > 0 and height[u] == height[v] + 1:\n"
            "                    d = min(excess[u], cap)\n"
            "                    e[2] -= d\n"
            "                    adj[v][rev][2] += d\n"
            "                    excess[u] -= d\n"
            "                    excess[v] += d\n"
            "                else:\n"
            "                    ptr[u] += 1\n"
            "            else:\n"
            "                mh = min((height[e[0]] for e in adj[u] if e[2] > 0), default=n * 2)\n"
            "                height[u] = mh + 1\n"
            "                ptr[u] = 0\n"
            "    return excess[sink]\n"
        ),
    ),
    _mk_ag(
        "adv_ntt_poly_mul_998244353",
        "number_theory",
        "hard",
        "Iterative Number Theoretic Transform (NTT mod `998244353`) Polynomial Multiplication",
        "Multiply two integer polynomials `a` and `b` modulo `998244353` (primitive root `g = 3`) in `O(N log N)` using iterative Cooley-Tukey bit-reversal NTT, returning coefficients modulo `998244353` (trimmed of trailing zeros unless empty).",
        "ntt_poly_multiply",
        "O(N log N) time and O(N) space",
        ["number-theory", "ntt", "fft", "polynomial"],
        [
            "assert ntt_poly_multiply([1, 2, 3], [4, 5]) == [4, 13, 22, 15]",
            "assert ntt_poly_multiply([1, 1], [1, -1]) == [1, 0, 998244352]",
            "assert ntt_poly_multiply([0], [1, 2, 3]) == [0]",
            "assert ntt_poly_multiply([], [1, 2]) == []",
            "assert ntt_poly_multiply([1]*50, [1]*50)[49] == 50",
        ],
        (
            "1. Pad lengths to next power of two `n >= len(a) + len(b) - 1` and reduce coefficients modulo `MOD = 998244353`.\n"
            "2. Cooley-Tukey butterfly invariant: bit-reverse indices in-place, then double half-block sizes `len = 1, 2, 4...` multiplying twiddle factor `w = pow(g, (MOD-1)//(2*len), MOD)` (or inverse `pow(3, MOD-2, MOD)` for inverse NTT followed by `* pow(n, MOD-2, MOD)`)!\n"
            "3. Trim trailing zeros down to `[0]` when non-empty inputs multiply to zero.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def ntt_poly_multiply(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Multiply two polynomials modulo 998244353 via iterative Cooley-Tukey NTT."""\n'
            "    if not a or not b:\n"
            "        return []\n"
            "    mod = 998244353\n"
            "    g = 3\n"
            "    need = len(a) + len(b) - 1\n"
            "    n = 1\n"
            "    while n < need:\n"
            "        n <<= 1\n"
            "    fa = [x % mod for x in a] + [0] * (n - len(a))\n"
            "    fb = [x % mod for x in b] + [0] * (n - len(b))\n\n"
            "    def ntt(arr: List[int], invert: bool) -> None:\n"
            "        j = 0\n"
            "        for i in range(1, n):\n"
            "            bit = n >> 1\n"
            "            while j & bit:\n"
            "                j ^= bit\n"
            "                bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j:\n"
            "                arr[i], arr[j] = arr[j], arr[i]\n"
            "        length = 2\n"
            "        root_g = pow(g, mod - 2, mod) if invert else g\n"
            "        while length <= n:\n"
            "            wlen = pow(root_g, (mod - 1) // length, mod)\n"
            "            half = length >> 1\n"
            "            for i in range(0, n, length):\n"
            "                w = 1\n"
            "                for k in range(half):\n"
            "                    u = arr[i + k]\n"
            "                    v = (arr[i + k + half] * w) % mod\n"
            "                    arr[i + k] = (u + v) % mod\n"
            "                    arr[i + k + half] = (u - v) % mod\n"
            "                    w = (w * wlen) % mod\n"
            "            length <<= 1\n"
            "        if invert:\n"
            "            inv_n = pow(n, mod - 2, mod)\n"
            "            for i in range(n):\n"
            "                arr[i] = (arr[i] * inv_n) % mod\n\n"
            "    ntt(fa, False)\n"
            "    ntt(fb, False)\n"
            "    fc = [(fa[i] * fb[i]) % mod for i in range(n)]\n"
            "    ntt(fc, True)\n"
            "    res = fc[:need]\n"
            "    while len(res) > 1 and res[-1] == 0:\n"
            "        res.pop()\n"
            "    return res\n"
        ),
    ),
    _mk_ag(
        "adv_fft_complex_convolution",
        "number_theory",
        "hard",
        "Cooley-Tukey Complex FFT Integer Convolution (`round(z.real)`)",
        "Multiply two arbitrary integer lists `a` and `b` exactly (no modulus!) via iterative complex Cooley-Tukey FFT over `cmath.exp`, rounding real parts cleanly back to `int`.",
        "fft_poly_multiply",
        "O(N log N) time and O(N) space",
        ["number-theory", "fft", "convolution"],
        [
            "assert fft_poly_multiply([1, 2, 3], [4, 5, 6]) == [4, 13, 28, 27, 18]",
            "assert fft_poly_multiply([1, -2], [3, 4]) == [3, -2, -8]",
            "assert fft_poly_multiply([0, 0], [5, 6]) == [0]",
            "assert fft_poly_multiply([], [1]) == []",
            "assert fft_poly_multiply([2]*20, [3]*20)[19] == 120",
        ],
        (
            "1. Pad `a` and `b` with zeros up to next power of two `n >= len(a) + len(b) - 1`.\n"
            "2. Unitary butterfly invariant: perform in-place bit-reversal followed by complex roots of unity `exp((-2j if fwd else +2j) * pi / length)`, divide by `n` on inverse FFT, and take `round(z.real)` to discard floating-point epsilon noise!\n"
            "3. Trim trailing zeros cleanly down to `[0]` if non-empty.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import cmath\nimport math\nfrom typing import List\n\n\n"
            "def fft_poly_multiply(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Convolve two integer polynomials via iterative complex Cooley-Tukey FFT."""\n'
            "    if not a or not b:\n"
            "        return []\n"
            "    need = len(a) + len(b) - 1\n"
            "    n = 1\n"
            "    while n < need:\n"
            "        n <<= 1\n"
            "    fa = [complex(x, 0) for x in a] + [0j] * (n - len(a))\n"
            "    fb = [complex(x, 0) for x in b] + [0j] * (n - len(b))\n\n"
            "    def fft(arr: List[complex], invert: bool) -> None:\n"
            "        j = 0\n"
            "        for i in range(1, n):\n"
            "            bit = n >> 1\n"
            "            while j & bit:\n"
            "                j ^= bit\n"
            "                bit >>= 1\n"
            "            j ^= bit\n"
            "            if i < j:\n"
            "                arr[i], arr[j] = arr[j], arr[i]\n"
            "        length = 2\n"
            "        while length <= n:\n"
            "            ang = (2.0 * math.pi / length) * (1.0 if invert else -1.0)\n"
            "            wlen = complex(math.cos(ang), math.sin(ang))\n"
            "            half = length >> 1\n"
            "            for i in range(0, n, length):\n"
            "                w = 1 + 0j\n"
            "                for k in range(half):\n"
            "                    u = arr[i + k]\n"
            "                    v = arr[i + k + half] * w\n"
            "                    arr[i + k] = u + v\n"
            "                    arr[i + k + half] = u - v\n"
            "                    w *= wlen\n"
            "            length <<= 1\n"
            "        if invert:\n"
            "            for i in range(n):\n"
            "                arr[i] /= n\n\n"
            "    fft(fa, False)\n"
            "    fft(fb, False)\n"
            "    fc = [fa[i] * fb[i] for i in range(n)]\n"
            "    fft(fc, True)\n"
            "    res = [int(round(fc[i].real)) for i in range(need)]\n"
            "    while len(res) > 1 and res[-1] == 0:\n"
            "        res.pop()\n"
            "    return res\n"
        ),
    ),
    _mk_ag(
        "adv_convex_hull_rotating_calipers",
        "geometry",
        "hard",
        "Andrew's Monotone Chain Convex Hull + Rotating Calipers Diameter^2",
        "Given 2D integer points `[(x, y)]`, construct the counterclockwise convex hull via Andrew's Monotone Chain and use two-pointer Rotating Calipers in `O(H)` to return `(hull_size, max_squared_euclidean_distance)` (handling duplicate points, collinear triples, and `< 2` points cleanly).",
        "convex_hull_diameter_sq",
        "O(N log N) time and O(N) space",
        ["geometry", "convex-hull", "rotating-calipers"],
        [
            "assert convex_hull_diameter_sq([(0,0),(3,0),(3,4),(0,4),(1,1)]) == (4, 25)",
            "assert convex_hull_diameter_sq([(0,0),(1,0),(2,0),(3,0)]) == (2, 9)",
            "assert convex_hull_diameter_sq([(5,5),(5,5)]) == (1, 0)",
            "assert convex_hull_diameter_sq([]) == (0, 0)",
            "assert convex_hull_diameter_sq([(0,0),(1,3)]) == (2, 10)",
        ],
        (
            "1. Sort unique points lexicographically by `(x, y)` and build lower then upper hulls pruning non-strictly left turns (`cross <= 0`) so collinear boundary points are stripped cleanly.\n"
            "2. Rotating Calipers invariant: for each hull edge `h[i] -> h[i+1]`, advance antipodal pointer `j` while triangle signed area `|cross(edge, h[(j+1)%m] - h[i])| > |cross(edge, h[j] - h[i])|`, updating max squared distance across both edge endpoints!\n"
            "3. Handle `m <= 2` directly without rotating calipers.\n"
            "4. Complexity: O(N log N) hull + O(H) calipers and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def convex_hull_diameter_sq(points: List[Tuple[int, int]]) -> Tuple[int, int]:\n"
            '    """Compute convex hull vertex count and squared diameter via Rotating Calipers."""\n'
            "    pts = sorted(set(points))\n"
            "    if len(pts) == 0:\n"
            "        return 0, 0\n"
            "    if len(pts) == 1:\n"
            "        return 1, 0\n"
            "    def cross(o: Tuple[int, int], a: Tuple[int, int], b: Tuple[int, int]) -> int:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n"
            "    lower: List[Tuple[int, int]] = []\n"
            "    for p in pts:\n"
            "        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:\n"
            "            lower.pop()\n"
            "        lower.append(p)\n"
            "    upper: List[Tuple[int, int]] = []\n"
            "    for p in reversed(pts):\n"
            "        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:\n"
            "            upper.pop()\n"
            "        upper.append(p)\n"
            "    hull = lower[:-1] + upper[:-1]\n"
            "    m = len(hull)\n"
            "    def d2(a: Tuple[int, int], b: Tuple[int, int]) -> int:\n"
            "        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2\n"
            "    if m == 2:\n"
            "        return 2, d2(hull[0], hull[1])\n"
            "    best = 0\n"
            "    j = 1\n"
            "    for i in range(m):\n"
            "        ni = (i + 1) % m\n"
            "        while abs(cross(hull[i], hull[ni], hull[(j + 1) % m])) > abs(cross(hull[i], hull[ni], hull[j])):\n"
            "            j = (j + 1) % m\n"
            "        best = max(best, d2(hull[i], hull[j]), d2(hull[ni], hull[j]))\n"
            "    return m, best\n"
        ),
    ),
    _mk_ag(
        "adv_closest_pair_divide_conquer",
        "geometry",
        "hard",
        "Closest Pair of 2D Points in `O(N log N)` Divide & Conquer",
        "Given distinct 2D points `[(x, y)]` (`len >= 2`), find the minimum Euclidean distance via `O(N log N)` planar divide & conquer with y-sorted strip sweep (7-neighbor bounded check) returning `round(min_dist, 8)`.",
        "closest_pair_distance",
        "O(N log N) time and O(N) space",
        ["geometry", "closest-pair", "divide-and-conquer"],
        [
            "assert abs(closest_pair_distance([(0, 0), (3, 4), (1, 1), (10, 10)]) - 1.41421356) < 1e-6",
            "assert closest_pair_distance([(0, 0), (0, 5), (0, 2)]) == 2.0",
            "assert closest_pair_distance([(1, 1), (1, 1), (5, 5)]) == 0.0",
            "assert closest_pair_distance([(0, 0), (5, 0)]) == 5.0",
            "pts = [(i * 10, (i * 7) % 13) for i in range(25)] + [(100, 100), (100, 101)]; assert abs(closest_pair_distance(pts) - 1.0) < 1e-6",
        ],
        (
            "1. Sort points by `x` (`px`) and recursively split at `mid_x = px[n // 2][0]`.\n"
            "2. Merge y-sorted slices from left & right halves cleanly in O(N) so each level avoids re-sorting `strip`!\n"
            "3. Planar packing invariant: inside the vertical strip `|x - mid_x| < d`, each point compares against at most `7` successors with `dy < d` (proven by geometric pigeonhole packing!).\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import math\nfrom typing import List, Tuple\n\n\n"
            "def closest_pair_distance(points: List[Tuple[float, float]]) -> float:\n"
            '    """Find minimum Euclidean distance among 2D points in O(N log N) divide and conquer."""\n'
            "    if len(points) < 2:\n"
            "        return 0.0\n"
            "    px = sorted(points)\n"
            "    def dist(a: Tuple[float, float], b: Tuple[float, float]) -> float:\n"
            "        return math.hypot(a[0] - b[0], a[1] - b[1])\n"
            "    def solve(pts_x: List[Tuple[float, float]]) -> Tuple[float, List[Tuple[float, float]]]:\n"
            "        n = len(pts_x)\n"
            "        if n <= 3:\n"
            "            best = float('inf')\n"
            "            for i in range(n):\n"
            "                for j in range(i + 1, n):\n"
            "                    best = min(best, dist(pts_x[i], pts_x[j]))\n"
            "            return best, sorted(pts_x, key=lambda p: p[1])\n"
            "        mid = n // 2\n"
            "        mid_x = pts_x[mid][0]\n"
            "        dl, yl = solve(pts_x[:mid])\n"
            "        dr, yr = solve(pts_x[mid:])\n"
            "        d = min(dl, dr)\n"
            "        merged: List[Tuple[float, float]] = []\n"
            "        i = j = 0\n"
            "        while i < len(yl) and j < len(yr):\n"
            "            if yl[i][1] <= yr[j][1]:\n"
            "                merged.append(yl[i])\n"
            "                i += 1\n"
            "            else:\n"
            "                merged.append(yr[j])\n"
            "                j += 1\n"
            "        merged.extend(yl[i:])\n"
            "        merged.extend(yr[j:])\n"
            "        strip = [p for p in merged if abs(p[0] - mid_x) < d]\n"
            "        for a in range(len(strip)):\n"
            "            for b in range(a + 1, min(len(strip), a + 8)):\n"
            "                if strip[b][1] - strip[a][1] >= d:\n"
            "                    break\n"
            "                d = min(d, dist(strip[a], strip[b]))\n"
            "        return d, merged\n"
            "    ans, _ = solve(px)\n"
            "    return round(ans, 8)\n"
        ),
    ),
    _mk_ag(
        "adv_rect_union_area_sweepline",
        "geometry",
        "hard",
        "Axis-Aligned Rectangle Union Area via Sweep-Line + Coordinate-Compressed Segment Tree",
        "Given rectangles `[(x1, y1, x2, y2)]` (`x1 < x2`, `y1 < y2`), compute exact total union area without double-counting overlaps in `O(N log N)` using x-sweep events (`+1` at `x1`, `-1` at `x2`) over a y-compressed segment tree tracking active covered y-length.",
        "rectangle_union_area",
        "O(N log N) time and O(N) space",
        ["geometry", "sweep-line", "segment-tree", "union-area"],
        [
            "assert rectangle_union_area([(0, 0, 2, 2), (1, 1, 3, 3)]) == 7",
            "assert rectangle_union_area([(0, 0, 4, 4), (1, 1, 2, 2)]) == 16",
            "assert rectangle_union_area([]) == 0",
            "assert rectangle_union_area([(0, 0, 2, 2), (2, 0, 4, 2)]) == 8",
            "assert rectangle_union_area([(0, 0, 1, 10), (0, 5, 5, 6)]) == 14",
        ],
        (
            "1. Coordinate-compress distinct `y` boundaries into sorted `ys[0..M-1]`; elementary interval `i` covers `[ys[i], ys[i+1]]`.\n"
            "2. Persistent cover-count invariant: segment tree stores `cnt[node]` (full-interval active overlap count) and `covered[node]` (total covered length inside node range); when `cnt[node] > 0`, `covered[node] = ys[r + 1] - ys[l]` directly without lazy pushdown!\n"
            "3. Sweep vertical edges sorted by `x`, adding `covered[1] * (x - prev_x)` before applying delta updates.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import bisect\nfrom typing import List, Tuple\n\n\n"
            "def rectangle_union_area(rects: List[Tuple[int, int, int, int]]) -> int:\n"
            '    """Compute exact area of union of rectangles via sweep-line + compressed segment tree."""\n'
            "    if not rects:\n"
            "        return 0\n"
            "    ys_set = set()\n"
            "    events: List[Tuple[int, int, int, int]] = []\n"
            "    for x1, y1, x2, y2 in rects:\n"
            "        if x1 < x2 and y1 < y2:\n"
            "            ys_set.add(y1)\n"
            "            ys_set.add(y2)\n"
            "            events.append((x1, 1, y1, y2))\n"
            "            events.append((x2, -1, y1, y2))\n"
            "    if not events:\n"
            "        return 0\n"
            "    ys = sorted(ys_set)\n"
            "    m = len(ys) - 1\n"
            "    cnt = [0] * (4 * m + 4)\n"
            "    cov = [0] * (4 * m + 4)\n\n"
            "    def upd(node: int, l: int, r: int, ql: int, qr: int, delta: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            cnt[node] += delta\n"
            "        else:\n"
            "            mid = (l + r) // 2\n"
            "            if ql <= mid:\n"
            "                upd(node * 2, l, mid, ql, qr, delta)\n"
            "            if qr > mid:\n"
            "                upd(node * 2 + 1, mid + 1, r, ql, qr, delta)\n"
            "        if cnt[node] > 0:\n"
            "            cov[node] = ys[r + 1] - ys[l]\n"
            "        elif l == r:\n"
            "            cov[node] = 0\n"
            "        else:\n"
            "            cov[node] = cov[node * 2] + cov[node * 2 + 1]\n\n"
            "    events.sort()\n"
            "    area = 0\n"
            "    prev_x = events[0][0]\n"
            "    for x, delta, y1, y2 in events:\n"
            "        area += cov[1] * (x - prev_x)\n"
            "        l_idx = bisect.bisect_left(ys, y1)\n"
            "        r_idx = bisect.bisect_left(ys, y2) - 1\n"
            "        if l_idx <= r_idx:\n"
            "            upd(1, 0, m - 1, l_idx, r_idx, delta)\n"
            "        prev_x = x\n"
            "    return area\n"
        ),
    ),
    _mk_ag(
        "adv_point_in_polygon_winding",
        "geometry",
        "medium",
        "Point-in-Simple-Polygon Exact Test (Boundary Inclusive via Winding / Cross Product)",
        "Given simple polygon vertices `poly: list[tuple[int, int]]` (either CW or CCW) and query `(px, py)`, return `'ON_BOUNDARY'`, `'INSIDE'`, or `'OUTSIDE'` using exact integer edge on-segment checks plus Dan Sunday's winding-number crossing rule.",
        "classify_point_polygon",
        "O(V) time and O(1) space",
        ["geometry", "polygon", "winding-number"],
        [
            "sq = [(0,0),(4,0),(4,4),(0,4)]; assert classify_point_polygon(sq, (2, 2)) == 'INSIDE' and classify_point_polygon(sq, (4, 2)) == 'ON_BOUNDARY' and classify_point_polygon(sq, (5, 2)) == 'OUTSIDE'",
            "lshape = [(0,0),(4,0),(4,2),(2,2),(2,4),(0,4)]; assert classify_point_polygon(lshape, (3, 3)) == 'OUTSIDE' and classify_point_polygon(lshape, (1, 3)) == 'INSIDE'",
            "tri = [(0,0),(4,0),(2,4)]; assert classify_point_polygon(tri, (2, 0)) == 'ON_BOUNDARY'",
            "assert classify_point_polygon([(0,0),(1,0)], (0,0)) == 'OUTSIDE'",
            "assert classify_point_polygon([(0,0),(4,0),(4,4),(0,4)], (0, 4)) == 'ON_BOUNDARY'",
        ],
        (
            "1. First test every edge `(a, b)` for exact collinearity `(cross(a, b, p) == 0)` inside bounding box `min <= p <= max`, returning `'ON_BOUNDARY'` immediately!\n"
            "2. Dan Sunday winding-number invariant: count upward crossings (`a.y <= py < b.y` with `cross(a, b, p) > 0` -> `wn += 1`) minus downward crossings (`b.y <= py < a.y` with `cross(a, b, p) < 0` -> `wn -= 1`), which handles concave polygons and vertices lying on horizontal ray cleanly without floating-point epsilon hacks!\n"
            "3. `wn != 0` implies `'INSIDE'`, else `'OUTSIDE'`.\n"
            "4. Complexity: O(V) exact integer arithmetic time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def classify_point_polygon(poly: List[Tuple[int, int]], p: Tuple[int, int]) -> str:\n"
            '    """Classify query point as ON_BOUNDARY, INSIDE, or OUTSIDE via exact winding number."""\n'
            "    n = len(poly)\n"
            "    if n < 3:\n"
            "        return 'OUTSIDE'\n"
            "    px, py = p\n"
            "    wn = 0\n"
            "    for i in range(n):\n"
            "        ax, ay = poly[i]\n"
            "        bx, by = poly[(i + 1) % n]\n"
            "        cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)\n"
            "        if cross == 0 and min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by):\n"
            "            return 'ON_BOUNDARY'\n"
            "        if ay <= py < by and cross > 0:\n"
            "            wn += 1\n"
            "        elif by <= py < ay and cross < 0:\n"
            "            wn -= 1\n"
            "    return 'INSIDE' if wn != 0 else 'OUTSIDE'\n"
        ),
    ),
    _mk_ag(
        "adv_aho_corasick_multipattern",
        "strings",
        "hard",
        "Aho-Corasick Multi-Pattern Automaton Counting Total Pattern Occurrences",
        "Build an Aho-Corasick trie + BFS failure links over `patterns: list[str]` (handling overlapping & duplicate patterns cleanly!) and return `{pattern: count}` over `text: str` in `O(|text| + sum(|patterns|) + matches)`.",
        "aho_corasick_count",
        "O(sum(|P|) * sigma + |T| + matches) time",
        ["strings", "aho-corasick", "trie", "automaton"],
        [
            "assert aho_corasick_count('ushers', ['he', 'she', 'his', 'hers']) == {'he': 1, 'she': 1, 'his': 0, 'hers': 1}",
            "assert aho_corasick_count('aaaa', ['a', 'aa']) == {'a': 4, 'aa': 3}",
            "assert aho_corasick_count('', ['a']) == {'a': 0}",
            "assert aho_corasick_count('abc', []) == {}",
            "assert aho_corasick_count('ababab', ['aba', 'bab']) == {'aba': 2, 'bab': 2}",
        ],
        (
            "1. Insert each non-empty unique pattern into trie tracking `out[node]` list of matched pattern indices; use BFS from root children setting `fail[v]` to longest proper suffix state via `fail[parent]` fallback.\n"
            "2. Dictionary-suffix propagation invariant: during BFS, merge `out[fail[v]]` into `out[v]` so scanning text increments ALL matching suffix patterns without walking fail-chains per character (or accumulate per-state hits and propagate bottom-up in reverse BFS order in O(states)!)!\n"
            "3. Handle overlapping hits (`'aa'` inside `'aaaa'` -> 3) and duplicate input patterns cleanly.\n"
            "4. Complexity: O(sum(|P|) + |T| + #patterns_at_hit) time and O(sum(|P|)) space."
        ),
        (
            "from collections import deque\nfrom typing import Deque, Dict, List\n\n\n"
            "def aho_corasick_count(text: str, patterns: List[str]) -> Dict[str, int]:\n"
            '    """Count exact overlapping occurrences of all patterns in text via Aho-Corasick."""\n'
            "    if not patterns:\n"
            "        return {}\n"
            "    uniq = list(dict.fromkeys(patterns))\n"
            "    goto: List[Dict[str, int]] = [{}]\n"
            "    out: List[List[str]] = [[]]\n"
            "    for p in uniq:\n"
            "        if not p:\n"
            "            continue\n"
            "        cur = 0\n"
            "        for ch in p:\n"
            "            if ch not in goto[cur]:\n"
            "                goto[cur][ch] = len(goto)\n"
            "                goto.append({})\n"
            "                out.append([])\n"
            "            cur = goto[cur][ch]\n"
            "        out[cur].append(p)\n"
            "    fail = [0] * len(goto)\n"
            "    q: Deque[int] = deque()\n"
            "    for ch, nxt in goto[0].items():\n"
            "        q.append(nxt)\n"
            "    order: List[int] = []\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        order.append(u)\n"
            "        for ch, v in goto[u].items():\n"
            "            f = fail[u]\n"
            "            while f and ch not in goto[f]:\n"
            "                f = fail[f]\n"
            "            fail[v] = goto[f].get(ch, 0)\n"
            "            q.append(v)\n"
            "    hits = [0] * len(goto)\n"
            "    cur = 0\n"
            "    for ch in text:\n"
            "        while cur and ch not in goto[cur]:\n"
            "            cur = fail[cur]\n"
            "        cur = goto[cur].get(ch, 0)\n"
            "        hits[cur] += 1\n"
            "    for u in reversed(order):\n"
            "        hits[fail[u]] += hits[u]\n"
            "    counts = {p: 0 for p in uniq}\n"
            "    for node, plist in enumerate(out):\n"
            "        if hits[node]:\n"
            "            for p in plist:\n"
            "                counts[p] += hits[node]\n"
            "    return {p: counts[p] for p in patterns}\n"
        ),
    ),
    _mk_ag(
        "adv_suffix_array_kasai_lcp",
        "strings",
        "hard",
        "Suffix Array (Prefix Doubling) + Kasai `O(N)` LCP & Distinct Substrings Count",
        "Build the Suffix Array `sa` and Kasai `lcp` array of string `s` in `O(N log N)`, returning `(sa, lcp, num_distinct_nonempty_substrings)` (`sum(n - sa[i]) - sum(lcp)`).",
        "suffix_array_and_lcp",
        "O(N log N) time and O(N) space",
        ["strings", "suffix-array", "kasai-lcp"],
        [
            "sa, lcp, dist = suffix_array_and_lcp('banana'); assert sa == [5, 3, 1, 0, 4, 2] and lcp == [1, 3, 0, 0, 2, 0] and dist == 15",
            "sa, lcp, dist = suffix_array_and_lcp('aaaa'); assert dist == 4 and sa == [3, 2, 1, 0]",
            "assert suffix_array_and_lcp('') == ([], [], 0)",
            "assert suffix_array_and_lcp('abc') == ([0, 1, 2], [0, 0, 0], 6)",
            "assert suffix_array_and_lcp('abab')[2] == 7",
        ],
        (
            "1. Construct Suffix Array via O(N log N) doubling (`rank[i]`, `(rank[i], rank[i + k])`) normalizing ranks after each step until all `N` suffixes have unique ranks.\n"
            "2. Kasai LCP invariant: iterate `i = 0..n-1` in text order decreasing common prefix length `h = max(0, h - 1)` across neighbors `sa[rank[i] + 1]` so total pointer increments never exceed `2N`!\n"
            "3. Exact distinct non-empty substrings equals `n * (n + 1) // 2 - sum(lcp)`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def suffix_array_and_lcp(s: str) -> Tuple[List[int], List[int], int]:\n"
            '    """Build Suffix Array, Kasai LCP array, and count distinct substrings."""\n'
            "    n = len(s)\n"
            "    if n == 0:\n"
            "        return [], [], 0\n"
            "    sa = list(range(n))\n"
            "    rk = [ord(c) for c in s]\n"
            "    k = 1\n"
            "    while k < n:\n"
            "        sa.sort(key=lambda i: (rk[i], rk[i + k] if i + k < n else -1))\n"
            "        tmp = [0] * n\n"
            "        for j in range(1, n):\n"
            "            a, b = sa[j - 1], sa[j]\n"
            "            ka = (rk[a], rk[a + k] if a + k < n else -1)\n"
            "            kb = (rk[b], rk[b + k] if b + k < n else -1)\n"
            "            tmp[b] = tmp[a] + (1 if kb != ka else 0)\n"
            "        rk = tmp\n"
            "        if rk[sa[-1]] == n - 1:\n"
            "            break\n"
            "        k <<= 1\n"
            "    lcp = [0] * n\n"
            "    h = 0\n"
            "    for i in range(n):\n"
            "        r = rk[i]\n"
            "        if r < n - 1:\n"
            "            j = sa[r + 1]\n"
            "            while i + h < n and j + h < n and s[i + h] == s[j + h]:\n"
            "                h += 1\n"
            "            lcp[r] = h\n"
            "            if h > 0:\n"
            "                h -= 1\n"
            "    distinct = n * (n + 1) // 2 - sum(lcp)\n"
            "    return sa, lcp, distinct\n"
        ),
    ),
    _mk_ag(
        "adv_manacher_palindromes",
        "strings",
        "medium",
        "Manacher `O(N)` Longest Palindromic Substring & Total Palindrome Substrings",
        "Implement `manacher_palindromes(s: str) -> tuple[str, int]` computing odd/even palindrome radii over sentinel-padded string `'#' + '#'.join(s) + '#'` in `O(N)` time, returning `(longest_palindrome, total_palindromic_substrings)`.",
        "manacher_palindromes",
        "O(N) time and O(N) space",
        ["strings", "manacher", "palindrome"],
        [
            "assert manacher_palindromes('babad') in {('bab', 7), ('aba', 7)}",
            "assert manacher_palindromes('aaa') == ('aaa', 6)",
            "assert manacher_palindromes('cbbd') == ('bb', 5)",
            "assert manacher_palindromes('') == ('', 0)",
            "assert manacher_palindromes('racecar') == ('racecar', 10)",
        ],
        (
            "1. Transform `s` into `t = '^#' + '#'.join(s) + '#$'` so BOTH odd and even palindromes become odd-centered radii without parity branches!\n"
            "2. Mirror invariant: maintain rightmost palindrome boundary `(center, right)`; for `i < right`, seed `p[i] = min(right - i, p[2 * center - i])` before expanding!\n"
            "3. Each center `i` contributes `(p[i] + 1) // 2` original palindromic substrings, and best slice starts at `(best_i - best_len) // 2`!\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def manacher_palindromes(s: str) -> Tuple[str, int]:\n"
            '    """Find longest palindromic substring and total palindromic substrings in O(N)."""\n'
            "    if not s:\n"
            "        return '', 0\n"
            "    t = '^#' + '#'.join(s) + '#$'\n"
            "    m = len(t)\n"
            "    p = [0] * m\n"
            "    center = right = 0\n"
            "    best_len = 0\n"
            "    best_c = 1\n"
            "    total = 0\n"
            "    for i in range(1, m - 1):\n"
            "        if i < right:\n"
            "            p[i] = min(right - i, p[2 * center - i])\n"
            "        while t[i + p[i] + 1] == t[i - p[i] - 1]:\n"
            "            p[i] += 1\n"
            "        if i + p[i] > right:\n"
            "            center, right = i, i + p[i]\n"
            "        total += (p[i] + 1) // 2\n"
            "        if p[i] > best_len:\n"
            "            best_len = p[i]\n"
            "            best_c = i\n"
            "    start = (best_c - best_len) // 2\n"
            "    return s[start:start + best_len], total\n"
        ),
    ),
    _mk_ag(
        "adv_persistent_segtree_kth",
        "data_structures",
        "hard",
        "Persistent Segment Tree Supporting Offline/Online Range K-th Smallest Queries",
        "Given `nums: list[int]` and 0-indexed inclusive queries `[(l, r, k)]` (`1 <= k <= r - l + 1`), coordinate-compress values and build persistent prefix segment trees `roots[0..n]` so every range `[l, r]` `k`-th smallest query answers in `O(log N)` without modifying earlier versions!",
        "persistent_range_kth",
        "O((N + Q) log N) time and O(N log N) space",
        ["data-structures", "persistent-segment-tree", "kth-order"],
        [
            "assert persistent_range_kth([5, 1, 8, 3, 2, 7], [(0, 5, 1), (1, 4, 3), (0, 2, 2)]) == [1, 3, 5]",
            "assert persistent_range_kth([10, 10, 10], [(0, 2, 2), (1, 1, 1)]) == [10, 10]",
            "assert persistent_range_kth([], []) == []",
            "assert persistent_range_kth([-5, 100, 0], [(0, 2, 2)]) == [0]",
            "assert persistent_range_kth([4, 3, 2, 1], [(0, 3, 4), (1, 2, 1)]) == [4, 2]",
        ],
        (
            "1. Coordinate-compress unique values of `nums` into sorted `vals[0..M-1]`.\n"
            "2. Functional persistence invariant: build version `roots[i + 1]` by cloning ONLY the `O(log M)` path-copied nodes along `update(roots[i], val_rank)` while sharing untouched sibling subtrees!\n"
            "3. Answer `k`-th smallest in `[l, r]` by descending `(roots[l], roots[r + 1])` simultaneously, comparing `left_count = cnt[L(r)] - cnt[L(l)]` against `k`.\n"
            "4. Complexity: O((N + Q) log N) time and O(N log N) space."
        ),
        (
            "import bisect\nfrom typing import List, Tuple\n\n\n"
            "def persistent_range_kth(\n"
            "    nums: List[int], queries: List[Tuple[int, int, int]]\n"
            ") -> List[int]:\n"
            '    """Answer online range k-th smallest queries via persistent prefix segment trees."""\n'
            "    if not nums or not queries:\n"
            "        return []\n"
            "    vals = sorted(set(nums))\n"
            "    m = len(vals)\n"
            "    left_ch = [0]\n"
            "    right_ch = [0]\n"
            "    cnt = [0]\n\n"
            "    def clone(prev: int, l: int, r: int, pos: int) -> int:\n"
            "        nid = len(cnt)\n"
            "        left_ch.append(left_ch[prev])\n"
            "        right_ch.append(right_ch[prev])\n"
            "        cnt.append(cnt[prev] + 1)\n"
            "        if l < r:\n"
            "            mid = (l + r) // 2\n"
            "            if pos <= mid:\n"
            "                left_ch[nid] = clone(left_ch[prev], l, mid, pos)\n"
            "            else:\n"
            "                right_ch[nid] = clone(right_ch[prev], mid + 1, r, pos)\n"
            "        return nid\n\n"
            "    roots = [0]\n"
            "    for x in nums:\n"
            "        roots.append(clone(roots[-1], 0, m - 1, bisect.bisect_left(vals, x)))\n\n"
            "    def kth(u: int, v: int, l: int, r: int, k: int) -> int:\n"
            "        while l < r:\n"
            "            mid = (l + r) // 2\n"
            "            lc = cnt[left_ch[v]] - cnt[left_ch[u]]\n"
            "            if k <= lc:\n"
            "                u, v, r = left_ch[u], left_ch[v], mid\n"
            "            else:\n"
            "                k -= lc\n"
            "                u, v, l = right_ch[u], right_ch[v], mid + 1\n"
            "        return vals[l]\n\n"
            "    return [kth(roots[l], roots[r + 1], 0, m - 1, k) for l, r, k in queries]\n"
        ),
    ),
    _mk_ag(
        "adv_heavy_light_decomposition_path_max",
        "trees",
        "hard",
        "Heavy-Light Decomposition (HLD) Supporting Subtree/Path Updates & Path-Max Queries",
        "Given weighted tree `n` vertices (`0..n-1`), `edges`, initial `values: list[int]`, and queries `('SET', u, val)` or `('MAX', u, v)` (1-to-1 path maximum including endpoints), answer all `'MAX'` queries in `O(log^2 N)` using HLD + iterative Segment Tree.",
        "hld_path_max",
        "O(N + Q log^2 N) time and O(N) space",
        ["trees", "hld", "segment-tree", "path-query"],
        [
            "res = hld_path_max(5, [(0,1),(0,2),(1,3),(1,4)], [1,5,2,9,3], [('MAX',3,2),('SET',1,10),('MAX',4,2)]); assert res == [9, 10]",
            "res = hld_path_max(1, [], [42], [('MAX',0,0),('SET',0,7),('MAX',0,0)]); assert res == [42, 7]",
            "res = hld_path_max(4, [(0,1),(1,2),(2,3)], [-5,-2,-8,-1], [('MAX',0,3),('MAX',2,2)]); assert res == [-1, -8]",
            "assert hld_path_max(2, [(0,1)], [3,4], []) == []",
            "res = hld_path_max(3, [(0,1),(0,2)], [10,2,8], [('MAX',1,2),('SET',0,1),('MAX',1,2)]); assert res == [10, 8]",
        ],
        (
            "1. Iterative DFS1 from root `0` computes `parent`, `depth`, `sz`, and `heavy[u]` (largest child subtree), eliminating Python recursion limits on deep path trees!\n"
            "2. Iterative DFS2 assigns `head[u]` and Euler flat index `pos[u]` descending `heavy[u]` first so every heavy chain forms a contiguous segment inside the array!\n"
            "3. Path query climbs `head[u]` / `head[v]` whichever is deeper querying an iterative bottom-up max segment tree.\n"
            "4. Complexity: O(N + Q log^2 N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def hld_path_max(\n"
            "    n: int,\n"
            "    edges: List[Tuple[int, int]],\n"
            "    values: List[int],\n"
            "    ops: List[Tuple[Any, ...]],\n"
            ") -> List[int]:\n"
            '    """Run iterative Heavy-Light Decomposition + segment tree for SET/MAX tree path queries."""\n'
            "    if n == 0 or not ops:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
            "    parent = [-1] * n\n"
            "    depth = [0] * n\n"
            "    sz = [1] * n\n"
            "    heavy = [-1] * n\n"
            "    order: List[int] = []\n"
            "    stk = [0]\n"
            "    while stk:\n"
            "        u = stk.pop()\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            if v != parent[u]:\n"
            "                parent[v] = u\n"
            "                depth[v] = depth[u] + 1\n"
            "                stk.append(v)\n"
            "    for u in reversed(order):\n"
            "        best_c, best_s = -1, 0\n"
            "        for v in adj[u]:\n"
            "            if v != parent[u]:\n"
            "                sz[u] += sz[v]\n"
            "                if sz[v] > best_s:\n"
            "                    best_s = sz[v]\n"
            "                    best_c = v\n"
            "        heavy[u] = best_c\n"
            "    head = [0] * n\n"
            "    pos = [0] * n\n"
            "    cur = 0\n"
            "    stk2: List[Tuple[int, int]] = [(0, 0)]\n"
            "    while stk2:\n"
            "        u, h = stk2.pop()\n"
            "        head[u] = h\n"
            "        pos[u] = cur\n"
            "        cur += 1\n"
            "        for v in adj[u]:\n"
            "            if v != parent[u] and v != heavy[u]:\n"
            "                stk2.append((v, v))\n"
            "        if heavy[u] != -1:\n"
            "            stk2.append((heavy[u], h))\n"
            "    neg_inf = -(10**18)\n"
            "    seg = [neg_inf] * (2 * n)\n"
            "    for u in range(n):\n"
            "        seg[n + pos[u]] = values[u]\n"
            "    for i in range(n - 1, 0, -1):\n"
            "        seg[i] = max(seg[i * 2], seg[i * 2 + 1])\n"
            "    def seg_set(i: int, val: int) -> None:\n"
            "        i += n\n"
            "        seg[i] = val\n"
            "        while i > 1:\n"
            "            i >>= 1\n"
            "            seg[i] = max(seg[i * 2], seg[i * 2 + 1])\n"
            "    def seg_max(l: int, r: int) -> int:\n"
            "        l += n\n"
            "        r += n + 1\n"
            "        ans = neg_inf\n"
            "        while l < r:\n"
            "            if l & 1:\n"
            "                ans = max(ans, seg[l])\n"
            "                l += 1\n"
            "            if r & 1:\n"
            "                r -= 1\n"
            "                ans = max(ans, seg[r])\n"
            "            l >>= 1\n"
            "            r >>= 1\n"
            "        return ans\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'SET':\n"
            "            seg_set(pos[op[1]], op[2])\n"
            "        else:\n"
            "            u, v = op[1], op[2]\n"
            "            res = neg_inf\n"
            "            while head[u] != head[v]:\n"
            "                if depth[head[u]] < depth[head[v]]:\n"
            "                    u, v = v, u\n"
            "                res = max(res, seg_max(pos[head[u]], pos[u]))\n"
            "                u = parent[head[u]]\n"
            "            if depth[u] > depth[v]:\n"
            "                u, v = v, u\n"
            "            res = max(res, seg_max(pos[u], pos[v]))\n"
            "            out.append(res)\n"
            "    return out\n"
        ),
    ),
    _mk_ag(
        "adv_centroid_decomp_k_dist_pairs",
        "trees",
        "hard",
        "Centroid Decomposition Counting Tree Node Pairs at Exact Distance `K`",
        "Given an unweighted tree `n` vertices and target distance `k >= 0`, count unordered pairs `{u, v}` with shortest path length == `k` in `O(N log N)` using Centroid Decomposition (`k == 0` -> `n`? Wait: distinct pairs `u < v` -> `0` for `k == 0`).",
        "count_tree_pairs_dist_k",
        "O(N log N) time and O(N) space",
        ["trees", "centroid-decomposition", "divide-and-conquer"],
        [
            "assert count_tree_pairs_dist_k(5, [(0,1),(1,2),(2,3),(3,4)], 2) == 3",
            "assert count_tree_pairs_dist_k(5, [(0,1),(0,2),(0,3),(0,4)], 2) == 6",
            "assert count_tree_pairs_dist_k(4, [(0,1),(1,2),(2,3)], 1) == 3",
            "assert count_tree_pairs_dist_k(3, [(0,1),(1,2)], 0) == 0",
            "assert count_tree_pairs_dist_k(1, [], 1) == 0",
        ],
        (
            "1. Locate subtree centroid iteratively (no node `v` branch exceeds `total_size // 2`) ignoring `removed` vertices.\n"
            "2. Cross-branch pairing invariant: for each child branch of centroid `c`, collect subtree depths `d <= k`, add `cnt[k - d]` from ALREADY-processed sibling branches (`cnt[0] = 1` counts `c` itself!), THEN merge current branch depths into `cnt` so same-branch paths are NEVER double-counted!\n"
            "3. Mark `removed[c] = True` and recurse on each child component.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from collections import Counter\nfrom typing import List, Tuple\n\n\n"
            "def count_tree_pairs_dist_k(n: int, edges: List[Tuple[int, int]], k: int) -> int:\n"
            '    """Count unordered distinct vertex pairs at distance k via Centroid Decomposition."""\n'
            "    if n <= 1 or k <= 0:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
            "    removed = [False] * n\n"
            "    sz = [0] * n\n"
            "    par = [-1] * n\n\n"
            "    def get_centroid(start: int) -> int:\n"
            "        stk = [start]\n"
            "        par[start] = -1\n"
            "        order: List[int] = []\n"
            "        while stk:\n"
            "            u = stk.pop()\n"
            "            order.append(u)\n"
            "            sz[u] = 1\n"
            "            for v in adj[u]:\n"
            "                if not removed[v] and v != par[u]:\n"
            "                    par[v] = u\n"
            "                    stk.append(v)\n"
            "        tot = len(order)\n"
            "        for u in reversed(order):\n"
            "            if par[u] != -1:\n"
            "                sz[par[u]] += sz[u]\n"
            "        for u in order:\n"
            "            ok = (tot - sz[u]) <= tot // 2\n"
            "            if ok:\n"
            "                for v in adj[u]:\n"
            "                    if not removed[v] and v != par[u] and sz[v] > tot // 2:\n"
            "                        ok = False\n"
            "                        break\n"
            "            if ok:\n"
            "                return u\n"
            "        return start\n\n"
            "    ans = 0\n"
            "    comp_stk = [0]\n"
            "    while comp_stk:\n"
            "        c = get_centroid(comp_stk.pop())\n"
            "        removed[c] = True\n"
            "        cnt: Counter[int] = Counter({0: 1})\n"
            "        for nb in adj[c]:\n"
            "            if removed[nb]:\n"
            "                continue\n"
            "            depths: List[int] = []\n"
            "            bfs = [(nb, c, 1)]\n"
            "            while bfs:\n"
            "                u, p, d = bfs.pop()\n"
            "                if d > k:\n"
            "                    continue\n"
            "                depths.append(d)\n"
            "                for v in adj[u]:\n"
            "                    if not removed[v] and v != p:\n"
            "                        bfs.append((v, u, d + 1))\n"
            "            for d in depths:\n"
            "                ans += cnt.get(k - d, 0)\n"
            "            for d in depths:\n"
            "                cnt[d] += 1\n"
            "            comp_stk.append(nb)\n"
            "    return ans\n"
        ),
    ),
    _mk_ag(
        "adv_miller_rabin_pollard_rho",
        "number_theory",
        "hard",
        "Deterministic 64-Bit Miller-Rabin Primality + Pollard's Rho Factorization",
        "Factorize integer `n >= 1` (`1 <= n <= 2^62`) into sorted prime factors (with multiplicity!) using deterministic 7-base Miller-Rabin `[2, 325, 9375, 28178, 450775, 9780504, 1795265022]` + Brent's cycle Pollard's Rho (`[]` for `n <= 1`).",
        "factorize_pollard_rho",
        "O(N^(1/4)) expected factorization time",
        ["number-theory", "miller-rabin", "pollard-rho", "factorization"],
        [
            "assert factorize_pollard_rho(1) == [] and factorize_pollard_rho(2) == [2]",
            "assert factorize_pollard_rho(360) == [2, 2, 2, 3, 3, 5]",
            "assert factorize_pollard_rho(1000000007 * 1000000009) == [1000000007, 1000000009]",
            "assert factorize_pollard_rho(998244353) == [998244353]",
            "assert factorize_pollard_rho((1 << 31) - 1) == [2147483647]",
        ],
        (
            "1. Strip powers of 2 via bit shifts, then test primality with exact 64-bit Miller-Rabin witness bases `[2, 325, 9375, 28178, 450775, 9780504, 1795265022]` (proven deterministic for all `< 2^64`!).\n"
            "2. Pollard's Rho invariant: iterate deterministic step `f(x) = (x*x + c) mod n` trying small constants `c = 1, 2, 3...` and batching `gcd` via Brent's cycle detection until finding a non-trivial factor `1 < d < n`!\n"
            "3. Recursively factorize `(d, n // d)` and sort ascending.\n"
            "4. Complexity: O(N^(1/4)) expected time and O(log N) stack."
        ),
        (
            "import math\nfrom typing import List\n\n\n"
            "def factorize_pollard_rho(n: int) -> List[int]:\n"
            '    """Factorize 64-bit integer cleanly via deterministic Miller-Rabin + Pollard Rho."""\n'
            "    if n <= 1:\n"
            "        return []\n"
            "    def is_prime(m: int) -> bool:\n"
            "        if m < 2:\n"
            "            return False\n"
            "        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):\n"
            "            if m == p:\n"
            "                return True\n"
            "            if m % p == 0:\n"
            "                return False\n"
            "        d, s = m - 1, 0\n"
            "        while (d & 1) == 0:\n"
            "            d >>= 1\n"
            "            s += 1\n"
            "        for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):\n"
            "            if a % m == 0:\n"
            "                continue\n"
            "            x = pow(a, d, m)\n"
            "            if x == 1 or x == m - 1:\n"
            "                continue\n"
            "            for _ in range(s - 1):\n"
            "                x = (x * x) % m\n"
            "                if x == m - 1:\n"
            "                    break\n"
            "            else:\n"
            "                return False\n"
            "        return True\n\n"
            "    def rho(m: int) -> int:\n"
            "        if m % 2 == 0:\n"
            "            return 2\n"
            "        for c in range(1, 200):\n"
            "            x, y, d = 2, 2, 1\n"
            "            while d == 1:\n"
            "                x = (x * x + c) % m\n"
            "                y = (y * y + c) % m\n"
            "                y = (y * y + c) % m\n"
            "                d = math.gcd(abs(x - y), m)\n"
            "            if d != m:\n"
            "                return d\n"
            "        return m\n\n"
            "    out: List[int] = []\n"
            "    stk = [n]\n"
            "    while stk:\n"
            "        cur = stk.pop()\n"
            "        if cur == 1:\n"
            "            continue\n"
            "        if is_prime(cur):\n"
            "            out.append(cur)\n"
            "        else:\n"
            "            d = rho(cur)\n"
            "            stk.append(d)\n"
            "            stk.append(cur // d)\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_ag(
        "adv_noncoprime_crt",
        "number_theory",
        "hard",
        "General Non-Coprime Chinese Remainder Theorem (`x = a_i (mod m_i)`)",
        "Given congruences `[(rem, mod)]`, solve `x === rem (mod mod)` iteratively using Extended Euclidean Algorithm (`gcd(m1, m2)`), returning `(x_min, lcm_mod)` (`0 <= x_min < lcm_mod`) or `None` when inconsistent.",
        "solve_general_crt",
        "O(K log M) time and O(1) space",
        ["number-theory", "crt", "extgcd"],
        [
            "assert solve_general_crt([(2, 3), (3, 5), (2, 7)]) == (23, 105)",
            "assert solve_general_crt([(1, 4), (3, 6)]) == (9, 12)",
            "assert solve_general_crt([(1, 4), (2, 6)]) is None",
            "assert solve_general_crt([]) == (0, 1)",
            "assert solve_general_crt([(5, 10), (15, 20)]) == (15, 20)",
        ],
        (
            "1. Start with `(r0, m0) = (0, 1)` and fold each congruence `(r1, m1)` sequentially.\n"
            "2. Compatibility invariant: `x = r0 + k * m0 === r1 (mod m1)` has solutions iff `(r1 - r0) % g == 0` where `g, x0, _ = extgcd(m0, m1)`!\n"
            "3. Scale `k = ((r1 - r0) // g * x0) % (m1 // g)` and update `lcm = (m0 // g) * m1`, `r0 = (r0 + k * m0) % lcm`!\n"
            "4. Complexity: O(K log(LCM)) time and O(1) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def solve_general_crt(congruences: List[Tuple[int, int]]) -> Optional[Tuple[int, int]]:\n"
            '    """Solve general possibly non-coprime Chinese Remainder Theorem congruences."""\n'
            "    def extgcd(a: int, b: int) -> Tuple[int, int, int]:\n"
            "        if b == 0:\n"
            "            return a, 1, 0\n"
            "        g, x1, y1 = extgcd(b, a % b)\n"
            "        return g, y1, x1 - (a // b) * y1\n"
            "    r0, m0 = 0, 1\n"
            "    for r1, m1 in congruences:\n"
            "        r1 %= m1\n"
            "        g, p, _ = extgcd(m0, m1)\n"
            "        if (r1 - r0) % g != 0:\n"
            "            return None\n"
            "        m1_g = m1 // g\n"
            "        k = (((r1 - r0) // g) * p) % m1_g\n"
            "        lcm = (m0 // g) * m1\n"
            "        r0 = (r0 + k * m0) % lcm\n"
            "        m0 = lcm\n"
            "    return r0, m0\n"
        ),
    ),
    _mk_ag(
        "adv_tonelli_shanks_mod_sqrt",
        "number_theory",
        "hard",
        "Tonelli-Shanks Modular Square Root (`x^2 === n (mod p)` for Prime `p`)",
        "Given integer `n` and prime `p`, return the smaller non-negative root `x in [0, p - 1]` satisfying `(x * x) % p == n % p`, or `None` if `n` is a quadratic non-residue.",
        "mod_sqrt_tonelli_shanks",
        "O(log^2 p) worst-case time and O(1) space",
        ["number-theory", "tonelli-shanks", "modular-sqrt"],
        [
            "assert mod_sqrt_tonelli_shanks(10, 13) == 6 and (6*6) % 13 == 10",
            "assert mod_sqrt_tonelli_shanks(2, 5) is None",
            "assert mod_sqrt_tonelli_shanks(0, 7) == 0 and mod_sqrt_tonelli_shanks(1, 2) == 1",
            "r = mod_sqrt_tonelli_shanks(5, 998244353); assert r is None or (r * r) % 998244353 == 5",
            "r = mod_sqrt_tonelli_shanks(2, 1000000007); assert r is not None and (r * r) % 1000000007 == 2",
        ],
        (
            "1. Handle `p == 2` and `n % p == 0` immediately; reject quadratic non-residues via Euler's criterion `pow(n, (p - 1) // 2, p) != 1`.\n"
            "2. Factor `p - 1 = q * 2^s` with odd `q`, locate smallest non-residue `z` via Euler criterion, and iteratively reduce error factor `t = pow(n, q, p)` order down to `1` by squaring `c`!\n"
            "3. Return `min(r, p - r)` so the canonical smaller root is always returned.\n"
            "4. Complexity: O(log^2 p) time and O(1) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "def mod_sqrt_tonelli_shanks(n: int, p: int) -> Optional[int]:\n"
            '    """Compute smaller modular square root mod prime p via Tonelli-Shanks."""\n'
            "    n %= p\n"
            "    if n == 0 or p == 2:\n"
            "        return n\n"
            "    if pow(n, (p - 1) // 2, p) != 1:\n"
            "        return None\n"
            "    if p % 4 == 3:\n"
            "        r = pow(n, (p + 1) // 4, p)\n"
            "        return min(r, p - r)\n"
            "    q, s = p - 1, 0\n"
            "    while (q & 1) == 0:\n"
            "        q >>= 1\n"
            "        s += 1\n"
            "    z = 2\n"
            "    while pow(z, (p - 1) // 2, p) != p - 1:\n"
            "        z += 1\n"
            "    m, c, t, r = s, pow(z, q, p), pow(n, q, p), pow(n, (q + 1) // 2, p)\n"
            "    while t != 1:\n"
            "        i, tt = 1, (t * t) % p\n"
            "        while tt != 1:\n"
            "            tt = (tt * tt) % p\n"
            "            i += 1\n"
            "        b = pow(c, 1 << (m - i - 1), p)\n"
            "        m = i\n"
            "        c = (b * b) % p\n"
            "        t = (t * c) % p\n"
            "        r = (r * b) % p\n"
            "    return min(r, p - r)\n"
        ),
    ),
    _mk_ag(
        "adv_sos_dp_subset_sums",
        "dynamic_programming",
        "hard",
        "Sum over Subsets (SOS) Bitmask DP Computing All `F[mask] = sum_{sub <= mask} A[sub]`",
        "Given array `a` of length `2^k`, compute for every `mask` the exact sum of `a[sub]` over ALL submasks `sub & mask == sub` in `O(k * 2^k)` (NOT `O(3^k)`!) via dimension-by-dimension SOS DP.",
        "sos_subset_sums",
        "O(K * 2^K) time and O(2^K) space",
        ["dp", "sos-dp", "bitmask"],
        [
            "assert sos_subset_sums([1, 2, 4, 8]) == [1, 3, 5, 15]",
            "assert sos_subset_sums([5, 0, 0, 0]) == [5, 5, 5, 5]",
            "assert sos_subset_sums([10]) == [10]",
            "assert sos_subset_sums([]) == []",
            "arr = [1]*16; assert sos_subset_sums(arr)[15] == 16 and sos_subset_sums(arr)[7] == 8",
        ],
        (
            "1. Initialize `dp = list(a)` (`n = len(a)`, power of two).\n"
            "2. SOS separable-dimension invariant: iterate bit `bit = 0..k-1` sequentially, adding `dp[mask ^ (1 << bit)]` into `dp[mask]` whenever `(mask >> bit) & 1` is set — after `k` sweeps, every subset bit is included exactly once in `O(K * 2^K)`!\n"
            "3. Handle `n <= 1` and empty lists cleanly.\n"
            "4. Complexity: O(K * 2^K) time and O(2^K) space."
        ),
        (
            "from typing import List\n\n\n"
            "def sos_subset_sums(a: List[int]) -> List[int]:\n"
            '    """Compute Sum over Subsets F[mask] = sum(A[sub] for sub <= mask) in O(K * 2^K)."""\n'
            "    n = len(a)\n"
            "    if n <= 1:\n"
            "        return list(a)\n"
            "    dp = list(a)\n"
            "    k = (n - 1).bit_length()\n"
            "    for bit in range(k):\n"
            "        step = 1 << bit\n"
            "        for mask in range(n):\n"
            "            if mask & step:\n"
            "                dp[mask] += dp[mask ^ step]\n"
            "    return dp\n"
        ),
    ),
    _mk_ag(
        "adv_knuth_dp_optimal_merge",
        "dynamic_programming",
        "hard",
        "Knuth's Optimization DP (`O(N^2)`) for Optimal File Merge / Binary Search Tree",
        "Given contiguous file sizes `sizes: list[int]`, find the minimum total merge cost to combine ALL files into one by repeatedly merging adjacent piles (cost = sum of merged sizes), returning `0` for `len <= 1` (`O(N^2)` via `opt[i][j-1] <= opt[i][j] <= opt[i+1][j]`).",
        "knuth_optimal_merge_cost",
        "O(N^2) time and O(N^2) space",
        ["dp", "knuth-optimization", "interval-dp"],
        [
            "assert knuth_optimal_merge_cost([10, 20, 30, 40]) == 190",
            "assert knuth_optimal_merge_cost([1, 2, 3]) == 9",
            "assert knuth_optimal_merge_cost([5]) == 0 and knuth_optimal_merge_cost([]) == 0",
            "assert knuth_optimal_merge_cost([4, 3, 2, 6]) == 29",
            "assert knuth_optimal_merge_cost([100, 1, 100]) == 302",
        ],
        (
            "1. Precompute prefix sums `pref` so interval weight `w(i, j) = pref[j+1] - pref[i]` is O(1).\n"
            "2. Knuth Quadrangle Inequality invariant: since `w(i, j)` is monotone and satisfies QI, optimal split `opt[i][j]` is bracketed by `[opt[i][j-1], opt[i+1][j]]`, telescoping total inner loop iterations across all diagonals to `O(N^2)`!\n"
            "3. Base singletons `dp[i][i] = 0`, `opt[i][i] = i`.\n"
            "4. Complexity: O(N^2) time and O(N^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def knuth_optimal_merge_cost(sizes: List[int]) -> int:\n"
            '    """Compute minimum contiguous merge cost in O(N^2) via Knuth DP optimization."""\n'
            "    n = len(sizes)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    pref = [0] * (n + 1)\n"
            "    for i, x in enumerate(sizes):\n"
            "        pref[i + 1] = pref[i] + x\n"
            "    dp = [[0] * n for _ in range(n)]\n"
            "    opt = [[0] * n for _ in range(n)]\n"
            "    for i in range(n):\n"
            "        opt[i][i] = i\n"
            "    for length in range(2, n + 1):\n"
            "        for i in range(n - length + 1):\n"
            "            j = i + length - 1\n"
            "            lo = opt[i][j - 1]\n"
            "            hi = min(j - 1, opt[i + 1][j])\n"
            "            w = pref[j + 1] - pref[i]\n"
            "            best_c = 10**18\n"
            "            best_k = lo\n"
            "            for k in range(lo, hi + 1):\n"
            "                cand = dp[i][k] + dp[k + 1][j] + w\n"
            "                if cand < best_c:\n"
            "                    best_c = cand\n"
            "                    best_k = k\n"
            "            dp[i][j] = best_c\n"
            "            opt[i][j] = best_k\n"
            "    return dp[0][n - 1]\n"
        ),
    ),
    _mk_ag(
        "adv_dnc_dp_k_partitions",
        "dynamic_programming",
        "hard",
        "Divide & Conquer DP Optimization (`O(K N log N)`) Minimizing Subarray Cost Sum",
        "Partition `nums: list[int]` into `k` contiguous non-empty subarrays (`1 <= k <= len(nums)`) minimizing the sum over groups of `(sum(group) ** 2)` using Divide & Conquer DP optimization (`opt[t][i]` monotonic in `i`).",
        "min_k_partition_sq_sum",
        "O(K * N log N) time and O(N) space",
        ["dp", "divide-and-conquer-dp", "partition"],
        [
            "assert min_k_partition_sq_sum([1, 2, 3, 4], 2) == 52",
            "assert min_k_partition_sq_sum([5, 5, 5], 3) == 75",
            "assert min_k_partition_sq_sum([2, 3], 1) == 25",
            "assert min_k_partition_sq_sum([1, 1, 1, 10], 2) == 109",
            "assert min_k_partition_sq_sum([7], 1) == 49",
        ],
        (
            "1. Precompute `pref[0..n]`; cost `(pref[i] - pref[j])^2` is convex and satisfies the quadrangle inequality (`dp_cur[i] = min_{opt_l <= j <= opt_r} (dp_prev[j] + cost(j, i))`)!\n"
            "2. Monotonicity invariant: in each DP layer `t = 2..k`, `solve(l, r, opt_l, opt_r)` computes `mid`, finds its exact best split `best_j`, then narrows left & right subproblems to `[opt_l, best_j]` and `[best_j, opt_r]`!\n"
            "3. Base layer `t = 1` sets `dp[i] = pref[i]^2`.\n"
            "4. Complexity: O(K * N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def min_k_partition_sq_sum(nums: List[int], k: int) -> int:\n"
            '    """Minimize sum of squared subarray sums across k parts via D&C DP optimization."""\n'
            "    n = len(nums)\n"
            "    if n == 0 or k <= 0:\n"
            "        return 0\n"
            "    pref = [0] * (n + 1)\n"
            "    for i, x in enumerate(nums):\n"
            "        pref[i + 1] = pref[i] + x\n"
            "    dp = [pref[i] * pref[i] for i in range(n + 1)]\n"
            "    inf = 10**30\n"
            "    for t in range(2, k + 1):\n"
            "        nxt = [inf] * (n + 1)\n"
            "        def solve(l: int, r: int, opt_l: int, opt_r: int) -> None:\n"
            "            if l > r:\n"
            "                return\n"
            "            mid = (l + r) // 2\n"
            "            best_val, best_j = inf, opt_l\n"
            "            for j in range(opt_l, min(mid - 1, opt_r) + 1):\n"
            "                s = pref[mid] - pref[j]\n"
            "                cand = dp[j] + s * s\n"
            "                if cand < best_val:\n"
            "                    best_val = cand\n"
            "                    best_j = j\n"
            "            nxt[mid] = best_val\n"
            "            solve(l, mid - 1, opt_l, best_j)\n"
            "            solve(mid + 1, r, best_j, opt_r)\n"
            "        solve(t, n, t - 1, n - 1)\n"
            "        dp = nxt\n"
            "    return dp[n]\n"
        ),
    ),
    _mk_ag(
        "adv_mo_offline_distinct_count",
        "data_structures",
        "hard",
        "Mo's Algorithm Offline Range Distinct-Value Queries (`O((N + Q) sqrt(N))`)",
        "Given `nums: list[int]` and 0-indexed inclusive queries `[(l, r)]`, sort queries by Mo's snake block order `(l // B, r if (l // B) % 2 == 0 else -r)` and maintain live frequency array/map + `distinct` counter across sliding `[cur_l, cur_r]` pointers returning answers in original query order.",
        "mo_distinct_queries",
        "O((N + Q) sqrt(N)) time and O(N + Q) space",
        ["data-structures", "mo-algorithm", "offline-queries"],
        [
            "assert mo_distinct_queries([1, 2, 1, 3, 2, 4], [(0, 2), (1, 4), (0, 5), (2, 2)]) == [2, 3, 4, 1]",
            "assert mo_distinct_queries([5, 5, 5], [(0, 2), (1, 2)]) == [1, 1]",
            "assert mo_distinct_queries([], []) == []",
            "assert mo_distinct_queries([9, 8, 9], []) == []",
            "assert mo_distinct_queries([1, 2, 3, 4], [(0, 3), (1, 2)]) == [4, 2]",
        ],
        (
            "1. Choose block size `B = max(1, int(len(nums) ** 0.5))` and sort queries `(l, r, orig_idx)` with Hilbert-like even/odd zigzag on `r` to halve pointer travel!\n"
            "2. Incremental counter invariant: `add` increments `distinct` when `freq[val]` transitions `0 -> 1`, and `remove` decrements when `freq[val]` transitions `1 -> 0` (always expanding before shrinking or guarding `cur_l > cur_r`)!\n"
            "3. Scatter answers back to `out[orig_idx]`.\n"
            "4. Complexity: O((N + Q) sqrt(N)) time and O(N + Q) space."
        ),
        (
            "from collections import defaultdict\nimport math\nfrom typing import DefaultDict, List, Tuple\n\n\n"
            "def mo_distinct_queries(nums: List[int], queries: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Answer offline range distinct-count queries via Mo snake-sorted block sweep."""\n'
            "    if not nums or not queries:\n"
            "        return []\n"
            "    b = max(1, int(math.isqrt(len(nums))))\n"
            "    indexed = [(l, r, i) for i, (l, r) in enumerate(queries)]\n"
            "    indexed.sort(key=lambda q: (q[0] // b, q[1] if (q[0] // b) % 2 == 0 else -q[1]))\n"
            "    freq: DefaultDict[int, int] = defaultdict(int)\n"
            "    distinct = 0\n"
            "    cur_l, cur_r = 0, -1\n"
            "    ans = [0] * len(queries)\n"
            "    def add(idx: int) -> None:\n"
            "        nonlocal distinct\n"
            "        v = nums[idx]\n"
            "        if freq[v] == 0:\n"
            "            distinct += 1\n"
            "        freq[v] += 1\n"
            "    def rem(idx: int) -> None:\n"
            "        nonlocal distinct\n"
            "        v = nums[idx]\n"
            "        freq[v] -= 1\n"
            "        if freq[v] == 0:\n"
            "            distinct -= 1\n"
            "    for l, r, qi in indexed:\n"
            "        while cur_l > l:\n"
            "            cur_l -= 1\n"
            "            add(cur_l)\n"
            "        while cur_r < r:\n"
            "            cur_r += 1\n"
            "            add(cur_r)\n"
            "        while cur_l < l:\n"
            "            rem(cur_l)\n"
            "            cur_l += 1\n"
            "        while cur_r > r:\n"
            "            rem(cur_r)\n"
            "            cur_r -= 1\n"
            "        ans[qi] = distinct\n"
            "    return ans\n"
        ),
    ),
    _mk_ag(
        "adv_tarjan_scc_condensation_longest",
        "graphs",
        "hard",
        "Tarjan SCC Condensation DAG + Longest Weighted Component Path",
        "Given `n` vertices (`0..n-1`) with node weights `w[i]` and directed edges `(u, v)`, collapse strongly connected components using iterative/Tarjan SCC (each SCC gets sum of member weights), then run DAG DP on the condensation DAG to return the maximum total weight along any directed walk!",
        "max_weighted_walk_scc",
        "O(V + E) time and O(V + E) space",
        ["graphs", "tarjan-scc", "condensation-dag", "dp"],
        [
            "assert max_weighted_walk_scc(4, [3, 4, 5, 2], [(0,1),(1,0),(1,2),(2,3)]) == 14",
            "assert max_weighted_walk_scc(3, [10, 20, 5], [(0,2),(1,2)]) == 25",
            "assert max_weighted_walk_scc(2, [7, 9], []) == 9",
            "assert max_weighted_walk_scc(0, [], []) == 0",
            "assert max_weighted_walk_scc(3, [1, 2, 3], [(0,1),(1,2),(2,0)]) == 6",
        ],
        (
            "1. Run Tarjan SCC so every strongly connected cycle collapses into a single supernode whose weight equals the sum of its member vertex weights (since any walk can visit every node inside an SCC!).\n"
            "2. DAG invariant: Tarjan naturally discovers SCC IDs in REVERSE topological order (`scc_id[u] > scc_id[v]` for cross-SCC edges `u -> v`)!\n"
            "3. Sweep SCCs in topological order (`num_scc - 1` down to `0`) computing `dp[c] = comp_weight[c] + max(dp[next_c])`.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def max_weighted_walk_scc(\n"
            "    n: int, weights: List[int], edges: List[Tuple[int, int]]\n"
            ") -> int:\n"
            '    """Collapse directed cycles via Tarjan SCC and compute max-weight DAG walk."""\n'
            "    if n == 0:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "    idx_counter = [0]\n"
            "    dfn = [-1] * n\n"
            "    low = [0] * n\n"
            "    on_stk = [False] * n\n"
            "    stk: List[int] = []\n"
            "    comp = [-1] * n\n"
            "    comp_w: List[int] = []\n"
            "    def dfs(u: int) -> None:\n"
            "        dfn[u] = low[u] = idx_counter[0]\n"
            "        idx_counter[0] += 1\n"
            "        stk.append(u)\n"
            "        on_stk[u] = True\n"
            "        for v in adj[u]:\n"
            "            if dfn[v] == -1:\n"
            "                dfs(v)\n"
            "                low[u] = min(low[u], low[v])\n"
            "            elif on_stk[v]:\n"
            "                low[u] = min(low[u], dfn[v])\n"
            "        if low[u] == dfn[u]:\n"
            "            cid = len(comp_w)\n"
            "            wsum = 0\n"
            "            while True:\n"
            "                w = stk.pop()\n"
            "                on_stk[w] = False\n"
            "                comp[w] = cid\n"
            "                wsum += weights[w]\n"
            "                if w == u:\n"
            "                    break\n"
            "            comp_w.append(wsum)\n"
            "    for i in range(n):\n"
            "        if dfn[i] == -1:\n"
            "            dfs(i)\n"
            "    k = len(comp_w)\n"
            "    dag: List[Set[int]] = [set() for _ in range(k)]\n"
            "    for u, v in edges:\n"
            "        if comp[u] != comp[v]:\n"
            "            dag[comp[u]].add(comp[v])\n"
            "    dp = list(comp_w)\n"
            "    for c in range(k):\n"
            "        if dag[c]:\n"
            "            dp[c] = comp_w[c] + max(dp[nc] for nc in dag[c])\n"
            "    return max(dp)\n"
        ),
    ),
    _mk_ag(
        "adv_mcmf_spfa_potentials",
        "graphs",
        "hard",
        "Min-Cost Max-Flow (MCMF) via SPFA Successive Shortest Augmenting Paths",
        "Given `n` vertices, directed weighted edges `(u, v, cap, unit_cost)`, `source`, and `sink`, compute `(max_flow, min_cost)` by repeatedly finding the minimum-cost residual path from `source` to `sink` with SPFA and pushing bottleneck flow along parent pointers.",
        "min_cost_max_flow_spfa",
        "O(F * V * E) time and O(V + E) space",
        ["graphs", "mcmf", "spfa", "flow"],
        [
            "assert min_cost_max_flow_spfa(4, [(0,1,2,1),(0,2,1,5),(1,2,1,1),(1,3,1,3),(2,3,2,1)], 0, 3) == (3, 13)",
            "assert min_cost_max_flow_spfa(3, [(0,1,5,2)], 0, 2) == (0, 0)",
            "assert min_cost_max_flow_spfa(2, [(0,1,4,10),(0,1,2,1)], 0, 1) == (6, 42)",
            "assert min_cost_max_flow_spfa(1, [], 0, 0) == (0, 0)",
            "assert min_cost_max_flow_spfa(3, [(0,1,2,3),(1,2,2,-1)], 0, 2) == (2, 4)",
        ],
        (
            "1. Pair each forward edge `[v, rev, cap, cost]` with reverse residual edge `[u, fwd, 0, -cost]`.\n"
            "2. Successive shortest-path invariant: SPFA finds the minimum total unit cost residual `s -> t` path using `in_q` flag to avoid redundant queue pushes; walk parent pointers to compute bottleneck `push` and augment forward/reverse edges!\n"
            "3. Handle negative edge costs (in acyclic residual initialization), disconnected sinks, and `source == sink` cleanly.\n"
            "4. Complexity: O(max_flow * V * E) time and O(V + E) space."
        ),
        (
            "from collections import deque\nfrom typing import Deque, List, Tuple\n\n\n"
            "def min_cost_max_flow_spfa(\n"
            "    n: int, edges: List[Tuple[int, int, int, int]], source: int, sink: int\n"
            ") -> Tuple[int, int]:\n"
            '    """Compute exact (max_flow, min_cost) via SPFA successive shortest augmenting paths."""\n'
            "    if n <= 1 or source == sink:\n"
            "        return 0, 0\n"
            "    adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "    for u, v, cap, cost in edges:\n"
            "        if cap <= 0:\n"
            "            continue\n"
            "        adj[u].append([v, len(adj[v]), cap, cost])\n"
            "        adj[v].append([u, len(adj[u]) - 1, 0, -cost])\n"
            "    inf = 10**18\n"
            "    flow = 0\n"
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
            "            for ei, (v, _rev, cap, cost) in enumerate(adj[u]):\n"
            "                if cap > 0 and dist[u] + cost < dist[v]:\n"
            "                    dist[v] = dist[u] + cost\n"
            "                    pv[v] = u\n"
            "                    pe[v] = ei\n"
            "                    if not in_q[v]:\n"
            "                        q.append(v)\n"
            "                        in_q[v] = True\n"
            "        if dist[sink] == inf:\n"
            "            break\n"
            "        push = inf\n"
            "        cur = sink\n"
            "        while cur != source:\n"
            "            push = min(push, adj[pv[cur]][pe[cur]][2])\n"
            "            cur = pv[cur]\n"
            "        cur = sink\n"
            "        while cur != source:\n"
            "            e = adj[pv[cur]][pe[cur]]\n"
            "            e[2] -= push\n"
            "            adj[cur][e[1]][2] += push\n"
            "            cur = pv[cur]\n"
            "        flow += push\n"
            "        total_cost += push * dist[sink]\n"
            "    return flow, total_cost\n"
        ),
    ),
    _mk_ag(
        "adv_gf2_gaussian_rank_nullity",
        "number_theory",
        "medium",
        "GF(2) Gaussian Elimination Over Binary Bitmasks (Rank & Linear Independence)",
        "Given non-negative integers `rows: list[int]` viewed as bit-vectors over GF(2), compute `(rank, minimal_xor_basis)` by inserting each row into an XOR linear basis (`basis: dict[int, int]` keyed by pivot bit position).",
        "gf2_rank_and_basis",
        "O(N * B) time and O(B) space",
        ["number-theory", "gf2", "linear-basis"],
        [
            "rk, b = gf2_rank_and_basis([1, 2, 3, 4]); assert rk == 3 and len(b) == 3",
            "rk, _ = gf2_rank_and_basis([0, 0, 0]); assert rk == 0",
            "rk, _ = gf2_rank_and_basis([5, 5, 10, 15]); assert rk == 2",
            "assert gf2_rank_and_basis([]) == (0, [])",
            "rk, b = gf2_rank_and_basis([8, 4, 2, 1]); assert rk == 4 and b == [8, 4, 2, 1]",
        ],
        (
            "1. Process each integer `x` from MSB down to `0` (`b = x.bit_length() - 1` while `x > 0`) avoiding fixed 30-bit limits for arbitrary Python ints!\n"
            "2. Pivot reduction invariant: if `b` already exists in `pivots`, reduce `x ^= pivots[b]`; otherwise store `pivots[b] = x` as a new independent basis vector!\n"
            "3. Return `(len(pivots), sorted(pivots.values(), reverse=True))`.\n"
            "4. Complexity: O(N * B) bit operations and O(B) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def gf2_rank_and_basis(rows: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Compute GF(2) matrix rank and XOR basis vectors for arbitrary-width bitmasks."""\n'
            "    pivots: Dict[int, int] = {}\n"
            "    for x in rows:\n"
            "        while x:\n"
            "            msb = x.bit_length() - 1\n"
            "            if msb in pivots:\n"
            "                x ^= pivots[msb]\n"
            "            else:\n"
            "                pivots[msb] = x\n"
            "                break\n"
            "    basis = [pivots[b] for b in sorted(pivots, reverse=True)]\n"
            "    return len(basis), basis\n"
        ),
    ),
    _mk_ag(
        "adv_lucas_theorem_ncr_mod_prime",
        "number_theory",
        "medium",
        "Lucas Theorem Exact Binomial `nCr mod p` for Huge `n, r` & Small Prime `p`",
        "Compute `nCr(n, r) % p` for huge integers `0 <= n, r <= 10**18` and small prime `p >= 2` (`p <= 2000`) using Lucas's theorem decomposing `n` and `r` in base `p` with precomputed factorials modulo `p`.",
        "lucas_ncr_mod",
        "O(p + log_p(n)) time and O(p) space",
        ["number-theory", "lucas-theorem", "combinatorics"],
        [
            "assert lucas_ncr_mod(10, 3, 7) == 120 % 7",
            "assert lucas_ncr_mod(10**12, 5, 13) == (10**12 * (10**12-1)*(10**12-2)*(10**12-3)*(10**12-4) // 120) % 13",
            "assert lucas_ncr_mod(5, 6, 7) == 0",
            "assert lucas_ncr_mod(0, 0, 2) == 1",
            "assert lucas_ncr_mod(100, 50, 2) == 0",
        ],
        (
            "1. Precompute `fact[0..p-1]` and inverse factorials modulo `p` via Fermat's Little Theorem `pow(fact[p - 1], p - 2, p)`.\n"
            "2. Base-`p` digit invariant (Lucas): `C(n, r) === prod C(n % p, r % p) (mod p)`; if ANY digit satisfies `r_i > n_i`, the product immediately becomes `0`!\n"
            "3. Guard `r < 0 or r > n -> 0` and `r == 0 -> 1`.\n"
            "4. Complexity: O(p + log_p(n)) time and O(p) space."
        ),
        (
            "from typing import List\n\n\n"
            "def lucas_ncr_mod(n: int, r: int, p: int) -> int:\n"
            '    """Compute huge nCr mod small prime p using Lucas theorem."""\n'
            "    if r < 0 or r > n:\n"
            "        return 0\n"
            "    if r == 0:\n"
            "        return 1\n"
            "    fact: List[int] = [1] * p\n"
            "    for i in range(1, p):\n"
            "        fact[i] = (fact[i - 1] * i) % p\n"
            "    inv_fact: List[int] = [1] * p\n"
            "    inv_fact[p - 1] = pow(fact[p - 1], p - 2, p)\n"
            "    for i in range(p - 2, -1, -1):\n"
            "        inv_fact[i] = (inv_fact[i + 1] * (i + 1)) % p\n"
            "    ans = 1\n"
            "    while n > 0 or r > 0:\n"
            "        ni, ri = n % p, r % p\n"
            "        if ri > ni:\n"
            "            return 0\n"
            "        c = (fact[ni] * inv_fact[ri] % p) * inv_fact[ni - ri] % p\n"
            "        ans = (ans * c) % p\n"
            "        n //= p\n"
            "        r //= p\n"
            "    return ans\n"
        ),
    ),
    _mk_ag(
        "adv_mobius_totient_sieve",
        "number_theory",
        "medium",
        "Linear Euler Sieve Computing Both Mobius `mu[1..N]` and Totient `phi[1..N]`",
        "Compute exact Mobius function `mu[1..n]` (`0` if squareful, `(-1)^k` for `k` distinct primes) and Euler totient `phi[1..n]` simultaneously in strict `O(N)` time using a linear sieve, returning `(mu[1:], phi[1:])`.",
        "linear_sieve_mu_phi",
        "O(N) linear time and O(N) space",
        ["number-theory", "linear-sieve", "mobius", "totient"],
        [
            "mu, phi = linear_sieve_mu_phi(6); assert mu == [1, -1, -1, 0, -1, 1] and phi == [1, 1, 2, 2, 4, 2]",
            "mu, phi = linear_sieve_mu_phi(1); assert mu == [1] and phi == [1]",
            "assert linear_sieve_mu_phi(0) == ([], [])",
            "mu, phi = linear_sieve_mu_phi(12); assert mu[11] == 0 and phi[10] == 10",
            "mu, phi = linear_sieve_mu_phi(10); assert sum(phi[d-1] for d in [1,2,5,10]) == 10",
        ],
        (
            "1. Maintain `is_comp[1..n]`, `primes`, `mu[1] = 1`, `phi[1] = 1`.\n"
            "2. Smallest-prime-factor invariant: for each composite `i * p`, if `i % p == 0` (`p` already divides `i`), then `mu[i * p] = 0` and `phi[i * p] = phi[i] * p`, AND break immediately so every composite is visited ONCE by its smallest prime factor!\n"
            "3. Otherwise `gcd(i, p) == 1`, so multiplicative laws give `mu[i * p] = -mu[i]` and `phi[i * p] = phi[i] * (p - 1)`.\n"
            "4. Complexity: O(N) strict linear time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def linear_sieve_mu_phi(n: int) -> Tuple[List[int], List[int]]:\n"
            '    """Compute Mobius mu[1..n] and Euler totient phi[1..n] simultaneously in O(N)."""\n'
            "    if n <= 0:\n"
            "        return [], []\n"
            "    is_comp = [False] * (n + 1)\n"
            "    mu = [0] * (n + 1)\n"
            "    phi = [0] * (n + 1)\n"
            "    mu[1] = phi[1] = 1\n"
            "    primes: List[int] = []\n"
            "    for i in range(2, n + 1):\n"
            "        if not is_comp[i]:\n"
            "            primes.append(i)\n"
            "            mu[i] = -1\n"
            "            phi[i] = i - 1\n"
            "        for p in primes:\n"
            "            ip = i * p\n"
            "            if ip > n:\n"
            "                break\n"
            "            is_comp[ip] = True\n"
            "            if i % p == 0:\n"
            "                mu[ip] = 0\n"
            "                phi[ip] = phi[i] * p\n"
            "                break\n"
            "            mu[ip] = -mu[i]\n"
            "            phi[ip] = phi[i] * (p - 1)\n"
            "    return mu[1:], phi[1:]\n"
        ),
    ),
    _mk_ag(
        "adv_meet_in_middle_subset_closest",
        "dynamic_programming",
        "medium",
        "Meet-in-the-Middle Subset Sum Closest to Target (`N <= 40`)",
        "Given `nums: list[int]` and `target: int`, partition `nums` into two halves, enumerate all subset sums in `O(2^(N/2))`, sort right-half sums, and binary search (`bisect_left`) for the subset sum minimizing `|subset_sum - target|`, returning that minimum absolute difference.",
        "closest_subset_sum_diff",
        "O(N * 2^(N/2)) time and O(2^(N/2)) space",
        ["dp", "meet-in-the-middle", "binary-search"],
        [
            "assert closest_subset_sum_diff([5, -7, 3, 5], 6) == 0",
            "assert closest_subset_sum_diff([7, -9, 15, -2], -5) == 1",
            "assert closest_subset_sum_diff([1, 2, 3], 100) == 94",
            "assert closest_subset_sum_diff([], 10) == 10",
            "assert closest_subset_sum_diff([10], 7) == 3",
        ],
        (
            "1. Split `nums` into `left = nums[:n // 2]` and `right = nums[n // 2:]`, generating sorted subset sums `s_l`, `s_r` iteratively by `[s + x for s in sums]`.\n"
            "2. Binary-search pairing invariant: for every `a in s_l`, probe `bisect_left(s_r, target - a)` and inspect both neighbors `idx` and `idx - 1` so exact/closest positive or negative differences are captured!\n"
            "3. Handle empty array (empty subset sum `0 -> |target|`) cleanly.\n"
            "4. Complexity: O(2^(N/2) * N) time and O(2^(N/2)) space."
        ),
        (
            "import bisect\nfrom typing import List\n\n\n"
            "def closest_subset_sum_diff(nums: List[int], target: int) -> int:\n"
            '    """Find minimum |subset_sum - target| via Meet-in-the-Middle + binary search."""\n'
            "    def all_sums(arr: List[int]) -> List[int]:\n"
            "        res = [0]\n"
            "        for x in arr:\n"
            "            res.extend(s + x for s in list(res))\n"
            "        return res\n"
            "    mid = len(nums) // 2\n"
            "    left = all_sums(nums[:mid])\n"
            "    right = sorted(all_sums(nums[mid:]))\n"
            "    best = abs(target)\n"
            "    for a in left:\n"
            "        want = target - a\n"
            "        i = bisect.bisect_left(right, want)\n"
            "        if i < len(right):\n"
            "            best = min(best, abs(a + right[i] - target))\n"
            "        if i > 0:\n"
            "            best = min(best, abs(a + right[i - 1] - target))\n"
            "    return best\n"
        ),
    ),
    _mk_ag(
        "adv_digit_dp_no_adjacent_same",
        "dynamic_programming",
        "hard",
        "Digit DP Counting Integers in `[1, N]` with Adjacent-Digit Diff `>= 2`",
        "Count positive integers `1 <= x <= n` (`1 <= n <= 10^15`) whose decimal representation has NO two adjacent digits differing by `< 2` (i.e. `|d_i - d_{i+1}| >= 2`, e.g. `13` valid, `12` invalid, single-digit `1..9` all valid).",
        "count_windy_numbers",
        "O(digits * 10 * 10) memoized time",
        ["dp", "digit-dp", "combinatorics"],
        [
            "assert count_windy_numbers(10) == 9",
            "assert count_windy_numbers(15) == 12",
            "assert count_windy_numbers(100) == 73",
            "assert count_windy_numbers(0) == 0",
            "assert count_windy_numbers(9) == 9",
        ],
        (
            "1. Convert `n` to decimal digit list `digits` and memoize `dp(pos, prev_digit, tight, started)`.\n"
            "2. Leading-zero invariant: while `started == False`, placing `0` keeps `started=False` (`prev=-1`) so leading zeros like `007` are treated as single-digit `7` rather than failing `|0 - 7| >= 2` or `|0 - 0| >= 2`!\n"
            "3. Once `started == True`, enforce `abs(d - prev_digit) >= 2` across all next digits `0..upper`.\n"
            "4. Complexity: O(log10(N) * 100) time and space."
        ),
        (
            "from functools import lru_cache\n\n\n"
            "def count_windy_numbers(n: int) -> int:\n"
            '    """Count positive integers <= n whose adjacent decimal digits differ by >= 2."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    digits = [int(c) for c in str(n)]\n"
            "    @lru_cache(maxsize=None)\n"
            "    def dp(pos: int, prev: int, tight: bool, started: bool) -> int:\n"
            "        if pos == len(digits):\n"
            "            return 1 if started else 0\n"
            "        up = digits[pos] if tight else 9\n"
            "        ans = 0\n"
            "        for d in range(up + 1):\n"
            "            ntight = tight and (d == up)\n"
            "            if not started:\n"
            "                if d == 0:\n"
            "                    ans += dp(pos + 1, -1, ntight, False)\n"
            "                else:\n"
            "                    ans += dp(pos + 1, d, ntight, True)\n"
            "            elif abs(d - prev) >= 2:\n"
            "                ans += dp(pos + 1, d, ntight, True)\n"
            "        return ans\n"
            "    return dp(0, -1, True, False)\n"
        ),
    ),
    _mk_ag(
        "adv_li_chao_segment_tree",
        "data_structures",
        "hard",
        "Li Chao Segment Tree Supporting Dynamic Line Additions & Min Queries on `[0, Xmax]`",
        "Implement `LiChaoTree(x_min: int, x_max: int)` supporting `add_line(m: int, b: int)` (`y = m*x + b`) and `query_min(x: int) -> int` in `O(log X)` without sorting slopes.",
        "LiChaoTree",
        "O(log(Xmax - Xmin)) per add/query and O(nodes) space",
        ["data-structures", "li-chao-tree", "convex-hull-trick"],
        [
            "lc = LiChaoTree(0, 100); lc.add_line(2, 10); lc.add_line(-1, 25); assert lc.query_min(0) == 10 and lc.query_min(10) == 15 and lc.query_min(5) == 20",
            "lc = LiChaoTree(-50, 50); lc.add_line(0, 5); lc.add_line(3, 5); assert lc.query_min(-10) == -25 and lc.query_min(10) == 5",
            "lc = LiChaoTree(0, 10); assert lc.query_min(5) > 10**15",
            "lc = LiChaoTree(0, 10); lc.add_line(1, 0); lc.add_line(1, -3); assert lc.query_min(4) == 1",
            "lc = LiChaoTree(0, 1000); lc.add_line(5, 0); lc.add_line(1, 100); assert lc.query_min(20) == 100 and lc.query_min(30) == 130",
        ],
        (
            "1. Store dynamically allocated tree nodes `_LCNode(m, b)` lazily on demand over `[x_min, x_max]` so large coordinate ranges cost `O(Q log X)` memory.\n"
            "2. Dominant-line invariant: at node midpoint `mid`, keep whichever line evaluates LOWER at `mid` as the node's line, and push the loser ONLY into the half (`left` or `right`) where it evaluates strictly lower at the endpoint (`lo` or `hi`)!\n"
            "3. Point query takes minimum along the root-to-leaf path containing `x`.\n"
            "4. Complexity: O(log X) per add/query and O(Q log X) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "class _LCNode:\n"
            "    def __init__(self, m: int, b: int) -> None:\n"
            "        self.m = m\n"
            "        self.b = b\n"
            "        self.l: Optional['_LCNode'] = None\n"
            "        self.r: Optional['_LCNode'] = None\n\n"
            "    def eval(self, x: int) -> int:\n"
            "        return self.m * x + self.b\n\n\n"
            "class LiChaoTree:\n"
            '    """Dynamic sparse Li Chao segment tree for arbitrary-order lower envelope queries."""\n\n'
            "    def __init__(self, x_min: int, x_max: int) -> None:\n"
            "        self.lo = x_min\n"
            "        self.hi = x_max\n"
            "        self.root: Optional[_LCNode] = None\n\n"
            "    def add_line(self, m: int, b: int) -> None:\n"
            "        def ins(node: Optional[_LCNode], l: int, r: int, nm: int, nb: int) -> _LCNode:\n"
            "            if node is None:\n"
            "                return _LCNode(nm, nb)\n"
            "            mid = (l + r) // 2\n"
            "            left_better = (nm * l + nb) < node.eval(l)\n"
            "            mid_better = (nm * mid + nb) < node.eval(mid)\n"
            "            if mid_better:\n"
            "                node.m, nm = nm, node.m\n"
            "                node.b, nb = nb, node.b\n"
            "            if l == r:\n"
            "                return node\n"
            "            if left_better != mid_better:\n"
            "                node.l = ins(node.l, l, mid, nm, nb)\n"
            "            else:\n"
            "                node.r = ins(node.r, mid + 1, r, nm, nb)\n"
            "            return node\n"
            "        self.root = ins(self.root, self.lo, self.hi, m, b)\n\n"
            "    def query_min(self, x: int) -> int:\n"
            "        ans = 10**18\n"
            "        cur, l, r = self.root, self.lo, self.hi\n"
            "        while cur is not None:\n"
            "            ans = min(ans, cur.eval(x))\n"
            "            if l == r:\n"
            "                break\n"
            "            mid = (l + r) // 2\n"
            "            if x <= mid:\n"
            "                cur, r = cur.l, mid\n"
            "            else:\n"
            "                cur, l = cur.r, mid + 1\n"
            "        return ans\n"
        ),
    ),
    _mk_ag(
        "adv_disjoint_sparse_table_rmq",
        "data_structures",
        "hard",
        "Disjoint Sparse Table Supporting `O(1)` Associative Monoid Range Product Queries",
        "Given `nums: list[int]`, modulus `mod`, and inclusive range queries `[(l, r)]`, build a Disjoint Sparse Table (`O(N log N)` build) answering arbitrary non-idempotent range products `prod(nums[l..r]) % mod` in strict `O(1)` per query!",
        "disjoint_sparse_range_product",
        "O(N log N) build, O(1) query",
        ["data-structures", "disjoint-sparse-table", "rmq"],
        [
            "assert disjoint_sparse_range_product([2, 3, 5, 7, 11], 1000, [(0, 4), (1, 3), (2, 2)]) == [310, 105, 5]",
            "assert disjoint_sparse_range_product([10, 20, 30], 97, [(0, 0), (1, 2), (0, 2)]) == [10, 18, 83]",
            "assert disjoint_sparse_range_product([], 100, []) == []",
            "assert disjoint_sparse_range_product([7], 5, [(0, 0)]) == [2]",
            "assert disjoint_sparse_range_product([2]*16, 100000, [(3, 12)]) == [1024]",
        ],
        (
            "1. Pad `nums` with multiplicative identity `1` up to power of two `N = 2^k` (`k >= 1`).\n"
            "2. Disjoint-prefix/suffix invariant: at level `lvl` (block half-size `mid`), compute suffix products leftward from `mid - 1` and prefix products rightward from `mid` — so ANY query `[l, r]` (`l < r`) finds its unique splitting level `lvl = (l ^ r).bit_length() - 1` in O(1) and multiplies `(tbl[lvl][l] * tbl[lvl][r]) % mod`!\n"
            "3. Handle `l == r` directly as `nums[l] % mod`.\n"
            "4. Complexity: O(N log N) build and O(1) per query!"
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def disjoint_sparse_range_product(\n"
            "    nums: List[int], mod: int, queries: List[Tuple[int, int]]\n"
            ") -> List[int]:\n"
            '    """Answer O(1) range product mod M queries using a Disjoint Sparse Table."""\n'
            "    if not nums or not queries:\n"
            "        return []\n"
            "    n = 1\n"
            "    k = 0\n"
            "    while n < len(nums) or n < 2:\n"
            "        n <<= 1\n"
            "        k += 1\n"
            "    arr = [x % mod for x in nums] + [1] * (n - len(nums))\n"
            "    tbl = [[1] * n for _ in range(k)]\n"
            "    for lvl in range(k):\n"
            "        half = 1 << lvl\n"
            "        step = half << 1\n"
            "        for block in range(0, n, step):\n"
            "            mid = block + half\n"
            "            tbl[lvl][mid - 1] = arr[mid - 1]\n"
            "            for i in range(mid - 2, block - 1, -1):\n"
            "                tbl[lvl][i] = (arr[i] * tbl[lvl][i + 1]) % mod\n"
            "            tbl[lvl][mid] = arr[mid]\n"
            "            for i in range(mid + 1, block + step):\n"
            "                tbl[lvl][i] = (tbl[lvl][i - 1] * arr[i]) % mod\n"
            "    out: List[int] = []\n"
            "    for l, r in queries:\n"
            "        if l == r:\n"
            "            out.append(arr[l])\n"
            "        else:\n"
            "            lvl = (l ^ r).bit_length() - 1\n"
            "            out.append((tbl[lvl][l] * tbl[lvl][r]) % mod)\n"
            "    return out\n"
        ),
    ),
    _mk_ag(
        "adv_tarjan_bridges_online_2ecc",
        "graphs",
        "medium",
        "Tarjan Bridge Finding & 2-Edge-Connected Components (2-ECC) Condensation",
        "Given undirected multigraph `n` vertices and `edges: list[tuple[int, int]]` (note parallel edges between `(u, v)` do NOT form bridges!), find all bridge indices (in `edges`), collapse 2-edge-connected components, and return `(sorted_bridge_indices, num_2ecc_components)`.",
        "find_bridges_and_2ecc",
        "O(V + E) time and O(V + E) space",
        ["graphs", "tarjan", "bridges", "2ecc"],
        [
            "assert find_bridges_and_2ecc(4, [(0,1),(1,2),(2,0),(1,3)]) == ([3], 2)",
            "assert find_bridges_and_2ecc(2, [(0,1),(0,1)]) == ([], 1)",
            "assert find_bridges_and_2ecc(4, [(0,1),(2,3)]) == ([0, 1], 4)",
            "assert find_bridges_and_2ecc(1, []) == ([], 1)",
            "assert find_bridges_and_2ecc(5, [(0,1),(1,2),(2,0),(2,3),(3,4),(4,3)]) == ([3], 2)",
        ],
        (
            "1. Track edge indices `(v, eid)` in adjacency list so parent tracking ignores ONLY the single incoming `parent_eid` — thus parallel edges `(u, v)` safely update `low[u] = min(low[u], dfn[v])` without falsely flagging a bridge!\n"
            "2. Bridge invariant: edge `(u -> v, eid)` is a bridge iff `low[v] > dfn[u]` when returning from DFS tree child `v`.\n"
            "3. Count 2-ECC supernodes by popping vertex stack whenever `low[u] == dfn[u]`.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_bridges_and_2ecc(n: int, edges: List[Tuple[int, int]]) -> Tuple[List[int], int]:\n"
            '    """Find bridge edge IDs (parallel-edge safe) and count 2-edge-connected components."""\n'
            "    if n <= 0:\n"
            "        return [], 0\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        adj[u].append((v, eid))\n"
            "        adj[v].append((u, eid))\n"
            "    dfn = [-1] * n\n"
            "    low = [0] * n\n"
            "    timer = [0]\n"
            "    stk: List[int] = []\n"
            "    bridges: List[int] = []\n"
            "    comp_cnt = [0]\n"
            "    def dfs(u: int, peid: int) -> None:\n"
            "        dfn[u] = low[u] = timer[0]\n"
            "        timer[0] += 1\n"
            "        stk.append(u)\n"
            "        for v, eid in adj[u]:\n"
            "            if eid == peid:\n"
            "                continue\n"
            "            if dfn[v] == -1:\n"
            "                dfs(v, eid)\n"
            "                low[u] = min(low[u], low[v])\n"
            "                if low[v] > dfn[u]:\n"
            "                    bridges.append(eid)\n"
            "            else:\n"
            "                low[u] = min(low[u], dfn[v])\n"
            "        if low[u] == dfn[u]:\n"
            "            comp_cnt[0] += 1\n"
            "            while stk.pop() != u:\n"
            "                pass\n"
            "    for i in range(n):\n"
            "        if dfn[i] == -1:\n"
            "            dfs(i, -1)\n"
            "    return sorted(bridges), comp_cnt[0]\n"
        ),
    ),
    _mk_ag(
        "adv_gomory_hu_tree_all_pairs_min_cut",
        "graphs",
        "hard",
        "Gomory-Hu Cut Tree Answering All-Pairs Min-Cut Queries via `N - 1` Max-Flows",
        "Given undirected weighted graph `n` vertices and edges `(u, v, cap)`, build the Gomory-Hu tree using `n - 1` Dinic s-t min-cuts, then answer all-pairs queries `[(a, b)]` by finding the minimum edge capacity on the unique tree path `a..b`.",
        "gomory_hu_min_cuts",
        "O(N * Dinic + Q * N) time and O(V + E) space",
        ["graphs", "gomory-hu", "min-cut", "max-flow"],
        [
            "assert gomory_hu_min_cuts(4, [(0,1,3),(1,2,2),(2,3,4),(0,3,1)], [(0,1),(1,2),(2,3),(0,2)]) == [4, 3, 5, 3]",
            "assert gomory_hu_min_cuts(3, [(0,1,5)], [(0,1),(0,2)]) == [5, 0]",
            "assert gomory_hu_min_cuts(2, [(0,1,7)], [(0,1)]) == [7]",
            "assert gomory_hu_min_cuts(1, [], []) == []",
            "assert gomory_hu_min_cuts(4, [(0,1,10),(1,2,10),(2,3,10),(3,0,10)], [(0,2),(1,3)]) == [20, 20]",
        ],
        (
            "1. Initialize Gusfield parent array `par = [0] * n` so vertices `1..n-1` are paired against `par[i]` in exactly `n - 1` Dinic runs!\n"
            "2. Gusfield invariant: after computing s-t min-cut between `i` and `par[i]` on the original undirected graph, every `j > i` with `par[j] == par[i]` lying on `i`'s reachable side updates `par[j] = i`, recording tree edge `(i, par[i], cut_val)`!\n"
            "3. Answer each `(a, b)` query (`a != b`) via BFS/DFS path minimum on the resulting `n - 1` tree.\n"
            "4. Complexity: O(N * Dinic + Q * N) time and O(V + E) space."
        ),
        (
            "from collections import deque\nfrom typing import Deque, List, Tuple\n\n\n"
            "def gomory_hu_min_cuts(\n"
            "    n: int, edges: List[Tuple[int, int, int]], queries: List[Tuple[int, int]]\n"
            ") -> List[int]:\n"
            '    """Construct Gusfield Gomory-Hu cut tree and answer all-pairs s-t min-cut queries."""\n'
            "    if n <= 1 or not queries:\n"
            "        return [0] * len(queries)\n"
            "    def dinic_cut(s: int, t: int) -> Tuple[int, List[bool]]:\n"
            "        adj: List[List[List[int]]] = [[] for _ in range(n)]\n"
            "        for u, v, c in edges:\n"
            "            if c > 0:\n"
            "                adj[u].append([v, len(adj[v]), c])\n"
            "                adj[v].append([u, len(adj[u]) - 1, c])\n"
            "        lvl = [-1] * n\n"
            "        def bfs() -> bool:\n"
            "            for i in range(n):\n"
            "                lvl[i] = -1\n"
            "            lvl[s] = 0\n"
            "            q: Deque[int] = deque([s])\n"
            "            while q:\n"
            "                u = q.popleft()\n"
            "                for v, _r, cap in adj[u]:\n"
            "                    if cap > 0 and lvl[v] == -1:\n"
            "                        lvl[v] = lvl[u] + 1\n"
            "                        q.append(v)\n"
            "            return lvl[t] != -1\n"
            "        def dfs(u: int, pushed: int, ptr: List[int]) -> int:\n"
            "            if u == t or pushed == 0:\n"
            "                return pushed\n"
            "            while ptr[u] < len(adj[u]):\n"
            "                e = adj[u][ptr[u]]\n"
            "                if e[2] > 0 and lvl[e[0]] == lvl[u] + 1:\n"
            "                    tr = dfs(e[0], min(pushed, e[2]), ptr)\n"
            "                    if tr > 0:\n"
            "                        e[2] -= tr\n"
            "                        adj[e[0]][e[1]][2] += tr\n"
            "                        return tr\n"
            "                ptr[u] += 1\n"
            "            return 0\n"
            "        flow = 0\n"
            "        while bfs():\n"
            "            ptr = [0] * n\n"
            "            while (p := dfs(s, 10**18, ptr)) > 0:\n"
            "                flow += p\n"
            "        return flow, [lvl[i] != -1 for i in range(n)]\n"
            "    par = [0] * n\n"
            "    tree: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for i in range(1, n):\n"
            "        val, side_s = dinic_cut(i, par[i])\n"
            "        for j in range(i + 1, n):\n"
            "            if par[j] == par[i] and side_s[j]:\n"
            "                par[j] = i\n"
            "        tree[i].append((par[i], val))\n"
            "        tree[par[i]].append((i, val))\n"
            "    out: List[int] = []\n"
            "    for a, b in queries:\n"
            "        if a == b:\n"
            "            out.append(0)\n"
            "            continue\n"
            "        q: Deque[Tuple[int, int, int]] = deque([(a, -1, 10**18)])\n"
            "        while q:\n"
            "            u, p, mn = q.popleft()\n"
            "            if u == b:\n"
            "                out.append(mn)\n"
            "                break\n"
            "            for v, w in tree[u]:\n"
            "                if v != p:\n"
            "                    q.append((v, u, min(mn, w)))\n"
            "    return out\n"
        ),
    ),
    _mk_ag(
        "adv_z_algorithm_period_and_match",
        "strings",
        "medium",
        "Gusfield Z-Algorithm: Linear Pattern Occurrences & Shortest String Period",
        "Compute the Z-array of `pattern + '#' + text` (`'#'` absent from both) to find ALL 0-based start indices of `pattern` in `text`, AND compute the smallest string period `k` of `s` (where `s` is a prefix of `k`-repeat, returning `(matches, smallest_period_of_text)`).",
        "z_match_and_period",
        "O(|P| + |T|) time and O(|P| + |T|) space",
        ["strings", "z-algorithm", "period"],
        [
            "assert z_match_and_period('aba', 'ababa') == ([0, 2], 2)",
            "assert z_match_and_period('aa', 'aaaa') == ([0, 1, 2], 1)",
            "assert z_match_and_period('x', '') == ([], 0)",
            "assert z_match_and_period('', 'abc') == ([], 3)",
            "assert z_match_and_period('abc', 'abcdef') == ([0], 6)",
        ],
        (
            "1. Compute standard Z-box `[l, r]` where `z[i]` is the longest common prefix of `s[i:]` and `s`, initializing `z[i] = min(r - i + 1, z[i - l])` inside the active Z-box!\n"
            "2. Run Z-algorithm on `pattern + '\\x00' + text` collecting every index past the sentinel with `z[idx] == len(pattern)`.\n"
            "3. Shortest period invariant: on `text`, the smallest `p >= 1` satisfying `p + z_t[p] == len(text)` (not necessarily dividing `len(text)`, or `len(text)` if none) is the exact minimum period!\n"
            "4. Complexity: O(|P| + |T|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def z_match_and_period(pattern: str, text: str) -> Tuple[List[int], int]:\n"
            '    """Find pattern occurrences in text and smallest period of text via Z-algorithm."""\n'
            "    def z_arr(s: str) -> List[int]:\n"
            "        n = len(s)\n"
            "        z = [0] * n\n"
            "        l = r = 0\n"
            "        for i in range(1, n):\n"
            "            if i <= r:\n"
            "                z[i] = min(r - i + 1, z[i - l])\n"
            "            while i + z[i] < n and s[z[i]] == s[i + z[i]]:\n"
            "                z[i] += 1\n"
            "            if i + z[i] - 1 > r:\n"
            "                l, r = i, i + z[i] - 1\n"
            "        return z\n"
            "    matches: List[int] = []\n"
            "    if pattern and text:\n"
            "        comb = pattern + '\\x00' + text\n"
            "        zc = z_arr(comb)\n"
            "        off = len(pattern) + 1\n"
            "        matches = [i - off for i in range(off, len(comb)) if zc[i] == len(pattern)]\n"
            "    period = len(text)\n"
            "    if text:\n"
            "        zt = z_arr(text)\n"
            "        for p in range(1, len(text)):\n"
            "            if p + zt[p] == len(text):\n"
            "                period = p\n"
            "                break\n"
            "    return matches, period\n"
        ),
    ),
    _mk_ag(
        "adv_lazy_segtree_assign_add_sum",
        "data_structures",
        "hard",
        "Segment Tree with Dual Lazy Propagation (`Range Assign` + `Range Add` -> `Range Sum`)",
        "Implement a Segment Tree supporting `0..n-1` operations `('ASSIGN', l, r, v)`, `('ADD', l, r, v)`, and `('SUM', l, r)` in `O(log N)` per operation, carefully composing `ASSIGN` overriding pending `ADD` tags!",
        "lazy_segtree_assign_add_sum",
        "O((N + Q) log N) time and O(N) space",
        ["data-structures", "segment-tree", "lazy-propagation"],
        [
            "assert lazy_segtree_assign_add_sum([1, 2, 3, 4], [('SUM',0,3), ('ASSIGN',1,2,10), ('ADD',0,3,2), ('SUM',0,3)]) == [10, 33]",
            "assert lazy_segtree_assign_add_sum([5, 5], [('ADD',0,1,3), ('ASSIGN',0,0,1), ('SUM',0,1)]) == [9]",
            "assert lazy_segtree_assign_add_sum([], []) == []",
            "assert lazy_segtree_assign_add_sum([10], [('ASSIGN',0,0,0), ('ADD',0,0,5), ('SUM',0,0)]) == [5]",
            "assert lazy_segtree_assign_add_sum([1, 1, 1, 1], [('ADD',0,2,4), ('ADD',1,3,2), ('SUM',0,3)]) == [22]",
        ],
        (
            "1. Store `tree_sum`, `lazy_set: int | None`, and `lazy_add: int` per node.\n"
            "2. Tag-composition invariant: `ASSIGN(v)` clears `lazy_add = 0` and sets `lazy_set = v`, resetting `tree_sum = v * span`; `ADD(v)` increments `lazy_add += v` (or `lazy_set += v` directly? keeping both in `push_down` order `apply_set` BEFORE `apply_add` guarantees `ADD` after `ASSIGN` works cleanly!).\n"
            "3. Push down `lazy_set` BEFORE `lazy_add` to child nodes whenever descending.\n"
            "4. Complexity: O((N + Q) log N) time and O(N) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def lazy_segtree_assign_add_sum(\n"
            "    nums: List[int], ops: List[Tuple[Any, ...]]\n"
            ") -> List[int]:\n"
            '    """Handle range ASSIGN, ADD, and SUM queries in O(log N) via dual lazy tags."""\n'
            "    n = len(nums)\n"
            "    if n == 0 or not ops:\n"
            "        return []\n"
            "    sz = 4 * n + 4\n"
            "    tsum = [0] * sz\n"
            "    lset: List[Optional[int]] = [None] * sz\n"
            "    ladd = [0] * sz\n"
            "    def build(node: int, l: int, r: int) -> None:\n"
            "        if l == r:\n"
            "            tsum[node] = nums[l]\n"
            "            return\n"
            "        mid = (l + r) // 2\n"
            "        build(node * 2, l, mid)\n"
            "        build(node * 2 + 1, mid + 1, r)\n"
            "        tsum[node] = tsum[node * 2] + tsum[node * 2 + 1]\n"
            "    def apply_set(node: int, l: int, r: int, v: int) -> None:\n"
            "        tsum[node] = v * (r - l + 1)\n"
            "        lset[node] = v\n"
            "        ladd[node] = 0\n"
            "    def apply_add(node: int, l: int, r: int, v: int) -> None:\n"
            "        tsum[node] += v * (r - l + 1)\n"
            "        ladd[node] += v\n"
            "    def push(node: int, l: int, r: int) -> None:\n"
            "        mid = (l + r) // 2\n"
            "        sv = lset[node]\n"
            "        if sv is not None:\n"
            "            apply_set(node * 2, l, mid, sv)\n"
            "            apply_set(node * 2 + 1, mid + 1, r, sv)\n"
            "            lset[node] = None\n"
            "        av = ladd[node]\n"
            "        if av != 0:\n"
            "            apply_add(node * 2, l, mid, av)\n"
            "            apply_add(node * 2 + 1, mid + 1, r, av)\n"
            "            ladd[node] = 0\n"
            "    def upd_set(node: int, l: int, r: int, ql: int, qr: int, v: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            apply_set(node, l, r, v)\n"
            "            return\n"
            "        push(node, l, r)\n"
            "        mid = (l + r) // 2\n"
            "        if ql <= mid:\n"
            "            upd_set(node * 2, l, mid, ql, qr, v)\n"
            "        if qr > mid:\n"
            "            upd_set(node * 2 + 1, mid + 1, r, ql, qr, v)\n"
            "        tsum[node] = tsum[node * 2] + tsum[node * 2 + 1]\n"
            "    def upd_add(node: int, l: int, r: int, ql: int, qr: int, v: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            apply_add(node, l, r, v)\n"
            "            return\n"
            "        push(node, l, r)\n"
            "        mid = (l + r) // 2\n"
            "        if ql <= mid:\n"
            "            upd_add(node * 2, l, mid, ql, qr, v)\n"
            "        if qr > mid:\n"
            "            upd_add(node * 2 + 1, mid + 1, r, ql, qr, v)\n"
            "        tsum[node] = tsum[node * 2] + tsum[node * 2 + 1]\n"
            "    def qsum(node: int, l: int, r: int, ql: int, qr: int) -> int:\n"
            "        if ql <= l and r <= qr:\n"
            "            return tsum[node]\n"
            "        push(node, l, r)\n"
            "        mid = (l + r) // 2\n"
            "        res = 0\n"
            "        if ql <= mid:\n"
            "            res += qsum(node * 2, l, mid, ql, qr)\n"
            "        if qr > mid:\n"
            "            res += qsum(node * 2 + 1, mid + 1, r, ql, qr)\n"
            "        return res\n"
            "    build(1, 0, n - 1)\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'ASSIGN':\n"
            "            upd_set(1, 0, n - 1, op[1], op[2], op[3])\n"
            "        elif op[0] == 'ADD':\n"
            "            upd_add(1, 0, n - 1, op[1], op[2], op[3])\n"
            "        else:\n"
            "            out.append(qsum(1, 0, n - 1, op[1], op[2]))\n"
            "    return out\n"
        ),
    ),
    _mk_ag(
        "adv_bitmask_hamiltonian_tsp",
        "dynamic_programming",
        "hard",
        "Held-Karp Bitmask TSP: Minimum-Cost Round-Trip Tour Starting at Node `0`",
        "Given symmetric/asymmetric `n x n` cost matrix (`None` means no directed edge, `n <= 14`), compute the minimum cost of a Hamiltonian cycle visiting every node `0..n-1` once and returning to `0`, or `None` if impossible (`0` if `n <= 1`).",
        "held_karp_tsp",
        "O(N^2 * 2^N) time and O(N * 2^N) space",
        ["dp", "tsp", "held-karp", "bitmask"],
        [
            "m = [[0,10,15,20],[10,0,35,25],[15,35,0,30],[20,25,30,0]]; assert held_karp_tsp(m) == 80",
            "m = [[0,1,None],[None,0,1],[1,None,0]]; assert held_karp_tsp(m) == 3",
            "m = [[0,1],[None,0]]; assert held_karp_tsp(m) is None",
            "assert held_karp_tsp([[0]]) == 0 and held_karp_tsp([]) == 0",
            "m = [[0,2,9,10],[1,0,6,4],[15,7,0,8],[6,3,12,0]]; assert held_karp_tsp(m) == 21",
        ],
        (
            "1. Anchor start at node `0`: `dp[mask][u]` stores minimum cost visiting subset `mask` (always containing bit `0`) ending at `u`.\n"
            "2. Transition invariant: expand only reachable states `dp[mask][u] < INF` across unvisited neighbors `v` where `cost[u][v] is not None`, updating `dp[mask | (1 << v)][v]`!\n"
            "3. Close the cycle at full mask `(1 << n) - 1` by adding return edge `cost[u][0]` for every `u != 0` with `cost[u][0] is not None`.\n"
            "4. Complexity: O(N^2 * 2^N) time and O(N * 2^N) space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def held_karp_tsp(cost: List[List[Optional[int]]]) -> Optional[int]:\n"
            '    """Compute exact minimum Hamiltonian cycle cost via Held-Karp bitmask DP."""\n'
            "    n = len(cost)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    inf = 10**18\n"
            "    full = 1 << n\n"
            "    dp = [[inf] * n for _ in range(full)]\n"
            "    dp[1][0] = 0\n"
            "    for mask in range(1, full):\n"
            "        if not (mask & 1):\n"
            "            continue\n"
            "        for u in range(n):\n"
            "            cur = dp[mask][u]\n"
            "            if cur >= inf:\n"
            "                continue\n"
            "            for v in range(1, n):\n"
            "                if not (mask & (1 << v)) and cost[u][v] is not None:\n"
            "                    nm = mask | (1 << v)\n"
            "                    cand = cur + int(cost[u][v])\n"
            "                    if cand < dp[nm][v]:\n"
            "                        dp[nm][v] = cand\n"
            "    ans = inf\n"
            "    for u in range(1, n):\n"
            "        if dp[full - 1][u] < inf and cost[u][0] is not None:\n"
            "            ans = min(ans, dp[full - 1][u] + int(cost[u][0]))\n"
            "    return None if ans >= inf else ans\n"
        ),
    ),
    _mk_ag(
        "adv_treap_implicit_reverse_sum",
        "data_structures",
        "hard",
        "Implicit Treap Supporting `O(log N)` Subarray Reversal (`[l, r]`) & Range Sum",
        "Implement an array sequence via deterministic-priority Implicit Treap supporting `('REV', l, r)` (lazy XOR flip flag reversing `arr[l..r]`!) and `('SUM', l, r)` in `O(log N)` amortized expected time per operation.",
        "implicit_treap_reverse_sum",
        "O((N + Q) log N) expected time and O(N) space",
        ["data-structures", "implicit-treap", "range-reverse"],
        [
            "assert implicit_treap_reverse_sum([1, 2, 3, 4, 5], [('REV', 1, 3), ('SUM', 0, 2), ('SUM', 2, 4)]) == [8, 10]",
            "assert implicit_treap_reverse_sum([10, 20, 30], [('REV', 0, 2), ('SUM', 0, 0), ('SUM', 2, 2)]) == [30, 10]",
            "assert implicit_treap_reverse_sum([], []) == []",
            "assert implicit_treap_reverse_sum([7], [('REV', 0, 0), ('SUM', 0, 0)]) == [7]",
            "assert implicit_treap_reverse_sum([1, 2, 3, 4], [('REV', 0, 3), ('REV', 1, 2), ('SUM', 0, 1)]) == [6]",
        ],
        (
            "1. Assign deterministic splitmix64 priorities to nodes so tree balance holds without relying on global `random` state.\n"
            "2. Implicit-index & lazy-flip invariant: `size[node]` acts as the implicit array coordinate for `split(node, k)` (left `k` elements vs right `n - k`); toggling `rev[node]` swaps `left, right` lazily inside `push(node)` before any split/merge!\n"
            "3. `split(root, r + 1)` then `split(left, l)` isolates `[l, r]` into a single subtree in `O(log N)`.\n"
            "4. Complexity: O((N + Q) log N) expected time and O(N) space."
        ),
        (
            "from typing import Any, List, Optional, Tuple\n\n\n"
            "def implicit_treap_reverse_sum(\n"
            "    nums: List[int], ops: List[Tuple[Any, ...]]\n"
            ") -> List[int]:\n"
            '    """Support O(log N) subarray reversal and range sum via Implicit Treap."""\n'
            "    if not nums or not ops:\n"
            "        return []\n"
            "    class Node:\n"
            "        __slots__ = ('val', 'prio', 'sz', 'sum', 'rev', 'l', 'r')\n"
            "        def __init__(self, val: int, prio: int) -> None:\n"
            "            self.val = val\n"
            "            self.prio = prio\n"
            "            self.sz = 1\n"
            "            self.sum = val\n"
            "            self.rev = False\n"
            "            self.l: Optional['Node'] = None\n"
            "            self.r: Optional['Node'] = None\n"
            "    def push(t: Optional[Node]) -> None:\n"
            "        if t is not None and t.rev:\n"
            "            t.l, t.r = t.r, t.l\n"
            "            if t.l is not None:\n"
            "                t.l.rev = not t.l.rev\n"
            "            if t.r is not None:\n"
            "                t.r.rev = not t.r.rev\n"
            "            t.rev = False\n"
            "    def pull(t: Optional[Node]) -> None:\n"
            "        if t is not None:\n"
            "            t.sz = 1 + (t.l.sz if t.l else 0) + (t.r.sz if t.r else 0)\n"
            "            t.sum = t.val + (t.l.sum if t.l else 0) + (t.r.sum if t.r else 0)\n"
            "    def split(t: Optional[Node], k: int) -> Tuple[Optional[Node], Optional[Node]]:\n"
            "        if t is None:\n"
            "            return None, None\n"
            "        push(t)\n"
            "        lsz = t.l.sz if t.l else 0\n"
            "        if k <= lsz:\n"
            "            a, b = split(t.l, k)\n"
            "            t.l = b\n"
            "            pull(t)\n"
            "            return a, t\n"
            "        a, b = split(t.r, k - lsz - 1)\n"
            "        t.r = a\n"
            "        pull(t)\n"
            "        return t, b\n"
            "    def merge(a: Optional[Node], b: Optional[Node]) -> Optional[Node]:\n"
            "        if a is None:\n"
            "            return b\n"
            "        if b is None:\n"
            "            return a\n"
            "        push(a)\n"
            "        push(b)\n"
            "        if a.prio > b.prio:\n"
            "            a.r = merge(a.r, b)\n"
            "            pull(a)\n"
            "            return a\n"
            "        b.l = merge(a, b.l)\n"
            "        pull(b)\n"
            "        return b\n"
            "    root: Optional[Node] = None\n"
            "    seed = 0x9E3779B97F4A7C15\n"
            "    for x in nums:\n"
            "        seed = ((seed + 0x9E3779B97F4A7C15) * 0xBF58476D1CE4E5B9) & ((1 << 64) - 1)\n"
            "        root = merge(root, Node(x, seed))\n"
            "    out: List[int] = []\n"
            "    for op, l, r in ops:\n"
            "        a, c = split(root, r + 1)\n"
            "        a1, mid = split(a, l)\n"
            "        if op == 'REV':\n"
            "            if mid is not None:\n"
            "                mid.rev = not mid.rev\n"
            "        else:\n"
            "            out.append(mid.sum if mid is not None else 0)\n"
            "        root = merge(merge(a1, mid), c)\n"
            "    return out\n"
        ),
    ),
    _mk_ag(
        "adv_cdq_3d_partial_order",
        "data_structures",
        "hard",
        "CDQ Divide-and-Conquer Counting Dominated 3D Points (`a_i <= a_j, b_i <= b_j, c_i <= c_j`)",
        "Given 3D points `[(a, b, c)]`, count for each point how many OTHER points dominate or precede it (strictly `i != j` with `a_j <= a_i and b_j <= b_i and c_j <= c_i`, handling duplicate coordinates cleanly!) returning `[count_0, ..., count_{n-1}]` in `O(N log^2 N)`.",
        "count_3d_dominated",
        "O(N log^2 N) time and O(N + max_c) space",
        ["data-structures", "cdq-dnc", "fenwick"],
        [
            "assert count_3d_dominated([(1,1,1),(2,2,2),(3,1,2)]) == [0, 1, 1]",
            "assert count_3d_dominated([(2,2,2),(2,2,2)]) == [1, 1]",
            "assert count_3d_dominated([]) == []",
            "assert count_3d_dominated([(5,5,5)]) == [0]",
            "assert count_3d_dominated([(1,2,3),(2,1,3),(3,3,3)]) == [0, 0, 2]",
        ],
        (
            "1. Group identical `(a, b, c)` triples into weighted unique points `(a, b, c, mult)` so duplicate points never break `a <= a'` asymmetry (every point in a duplicate group gains `mult - 1` intra-group predecessors!).\n"
            "2. CDQ invariant: sort unique points by `(a, b, c)` to satisfy dimension `a`, then divide-and-conquer: recursively solve halves `[l, mid]` and `[mid+1, r]`, merge-sort both halves by `b`, and use a Fenwick Tree over compressed `c` to inject left-half points (`b_L <= b_R`) for every right-half point before rolling back ONLY modified Fenwick entries!\n"
            "3. Scatter counts back to original point indices.\n"
            "4. Complexity: O(N log^2 N) time and O(N) space."
        ),
        (
            "import bisect\nfrom collections import defaultdict\nfrom typing import DefaultDict, List, Tuple\n\n\n"
            "def count_3d_dominated(pts: List[Tuple[int, int, int]]) -> List[int]:\n"
            '    """Count 3D dominated predecessors for each point in O(N log^2 N) via CDQ D&C."""\n'
            "    n = len(pts)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    groups: DefaultDict[Tuple[int, int, int], List[int]] = defaultdict(list)\n"
            "    for idx, pt in enumerate(pts):\n"
            "        groups[pt].append(idx)\n"
            "    cs = sorted({c for _, _, c in groups})\n"
            "    mc = len(cs)\n"
            "    bit = [0] * (mc + 1)\n"
            "    def bit_add(i: int, d: int) -> None:\n"
            "        while i <= mc:\n"
            "            bit[i] += d\n"
            "            i += i & -i\n"
            "    def bit_sum(i: int) -> int:\n"
            "        s = 0\n"
            "        while i > 0:\n"
            "            s += bit[i]\n"
            "            i -= i & -i\n"
            "        return s\n"
            "    uniq = sorted(groups.keys())\n"
            "    m = len(uniq)\n"
            "    items = [[a, b, bisect.bisect_left(cs, c) + 1, len(groups[(a, b, c)]), i] for i, (a, b, c) in enumerate(uniq)]\n"
            "    u_ans = [items[i][3] - 1 for i in range(m)]\n"
            "    def cdq(l: int, r: int) -> None:\n"
            "        if l >= r:\n"
            "            return\n"
            "        mid = (l + r) // 2\n"
            "        cdq(l, mid)\n"
            "        cdq(mid + 1, r)\n"
            "        left = sorted(items[l:mid + 1], key=lambda x: x[1])\n"
            "        right = sorted(items[mid + 1:r + 1], key=lambda x: x[1])\n"
            "        i = 0\n"
            "        added: List[Tuple[int, int]] = []\n"
            "        for _a, b, c, _mult, uid in right:\n"
            "            while i < len(left) and left[i][1] <= b:\n"
            "                bit_add(left[i][2], left[i][3])\n"
            "                added.append((left[i][2], left[i][3]))\n"
            "                i += 1\n"
            "            u_ans[uid] += bit_sum(c)\n"
            "        for c_idx, d in added:\n"
            "            bit_add(c_idx, -d)\n"
            "    cdq(0, m - 1)\n"
            "    out = [0] * n\n"
            "    for i, pt in enumerate(uniq):\n"
            "        for orig in groups[pt]:\n"
            "            out[orig] = u_ans[i]\n"
            "    return out\n"
        ),
    ),
    _mk_ag(
        "adv_tree_rerooting_max_distance",
        "trees",
        "hard",
        "Tree Rerooting DP: Maximum Distance From Every Node `0..N-1`",
        "Given an unweighted tree `n` vertices and `edges`, compute in linear `O(N)` time `[eccentricity(0), ..., eccentricity(n-1)]` (longest simple path starting at each vertex `u`, `[0]` when `n == 1`) via two-pass iterative up/down tree rerooting DP.",
        "all_node_eccentricities",
        "O(N) time and O(N) space",
        ["trees", "rerooting-dp", "eccentricity"],
        [
            "assert all_node_eccentricities(4, [(0,1),(1,2),(2,3)]) == [3, 2, 2, 3]",
            "assert all_node_eccentricities(5, [(0,1),(0,2),(0,3),(0,4)]) == [1, 2, 2, 2, 2]",
            "assert all_node_eccentricities(1, []) == [0]",
            "assert all_node_eccentricities(2, [(0,1)]) == [1, 1]",
            "assert all_node_eccentricities(6, [(0,1),(1,2),(1,3),(3,4),(4,5)]) == [4, 3, 4, 2, 3, 4]",
        ],
        (
            "1. Pass 1 (bottom-up): compute top-2 child downward depths `(d1[u], d2[u])` and argmax child `best_c[u]` iteratively along reverse BFS order.\n"
            "2. Rerooting invariant: Pass 2 (top-down) propagates `up[v] = 1 + max(up[u], d2[u] if v == best_c[u] else d1[u])` so every node sees BOTH its best descendant path AND best ancestor/sibling path!\n"
            "3. Eccentricity of `u` is `max(d1[u], up[u])`.\n"
            "4. Complexity: O(N) iterative time (zero recursion limit risk) and O(N) space."
        ),
        (
            "from collections import deque\nfrom typing import Deque, List, Tuple\n\n\n"
            "def all_node_eccentricities(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Compute maximum distance from every tree vertex in O(N) via iterative rerooting DP."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    if n == 1:\n"
            "        return [0]\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
            "    par = [-1] * n\n"
            "    order: List[int] = []\n"
            "    q: Deque[int] = deque([0])\n"
            "    par[0] = -2\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            if par[v] == -1:\n"
            "                par[v] = u\n"
            "                q.append(v)\n"
            "    d1 = [0] * n\n"
            "    d2 = [0] * n\n"
            "    best_c = [-1] * n\n"
            "    for u in reversed(order):\n"
            "        p = par[u]\n"
            "        if p >= 0:\n"
            "            cand = d1[u] + 1\n"
            "            if cand > d1[p]:\n"
            "                d2[p] = d1[p]\n"
            "                d1[p] = cand\n"
            "                best_c[p] = u\n"
            "            elif cand > d2[p]:\n"
            "                d2[p] = cand\n"
            "    up = [0] * n\n"
            "    for u in order:\n"
            "        for v in adj[u]:\n"
            "            if v != par[u]:\n"
            "                use_down = d2[u] if v == best_c[u] else d1[u]\n"
            "                up[v] = 1 + max(up[u], use_down)\n"
            "    return [max(d1[i], up[i]) for i in range(n)]\n"
        ),
    ),
    _mk_ag(
        "adv_half_plane_intersection_area",
        "geometry",
        "hard",
        "Half-Plane Intersection Bounded Convex Region Area (`O(N log N)`)",
        "Given directed lines `[(x1, y1, x2, y2)]` keeping the LEFT half-plane of `(x1, y1) -> (x2, y2)` (include bounding box `[-1e5, 1e5]^2` or test bounded sets directly), compute the area of the feasible intersection polygon (`0.0` if empty or degenerate) using polar-angle sort + double-ended deque.",
        "half_plane_intersection_area",
        "O(N log N) time and O(N) space",
        ["geometry", "half-plane-intersection", "convex-polygon"],
        [
            "box = [(0,0,4,0),(4,0,4,4),(4,4,0,4),(0,4,0,0)]; assert abs(half_plane_intersection_area(box) - 16.0) < 1e-6",
            "cuts = [(0,0,4,0),(4,0,4,4),(4,4,0,4),(0,4,0,0),(0,0,4,4)]; assert abs(half_plane_intersection_area(cuts) - 8.0) < 1e-6",
            "infeasible = [(0,0,4,0),(4,0,4,4),(4,4,0,4),(0,4,0,0),(0,5,1,5),(1,4,0,4)]; assert half_plane_intersection_area(infeasible) == 0.0",
            "assert half_plane_intersection_area([]) == 0.0",
            "cuts2 = [(0,0,10,0),(10,0,10,10),(10,10,0,10),(0,10,0,0),(2,0,2,10)]; assert abs(half_plane_intersection_area(cuts2) - 20.0) < 1e-6",
        ],
        (
            "1. Represent each half-plane by base point `P`, unit/raw direction `V = (x2-x1, y2-y1)`, and polar angle `atan2(V.y, V.x)`.\n"
            "2. Parallel-line deduplication invariant: sort by `(angle, ...)` and among parallel lines with equal angle keep ONLY the innermost/leftmost constraint (`cross(V_new, P_old - P_new) > 0` keeps `new`)!\n"
            "3. Maintain deque of active boundary lines popping back/front whenever the intersection of the last two lines lies strictly RIGHT of the incoming half-plane (`on_right(inter(dq[-2], dq[-1]), L)`), then wrap front/back similarly before Shoelace area!\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from collections import deque\nimport math\nfrom typing import Deque, List, Tuple\n\n\n"
            "def half_plane_intersection_area(\n"
            "    lines: List[Tuple[float, float, float, float]]\n"
            ") -> float:\n"
            '    """Compute area of left half-plane intersection polygon via O(N log N) deque sweep."""\n'
            "    if len(lines) < 3:\n"
            "        return 0.0\n"
            "    eps = 1e-10\n"
            "    def cross(ax: float, ay: float, bx: float, by: float) -> float:\n"
            "        return ax * by - ay * bx\n"
            "    hps = []\n"
            "    for x1, y1, x2, y2 in lines:\n"
            "        vx, vy = float(x2 - x1), float(y2 - y1)\n"
            "        if abs(vx) < eps and abs(vy) < eps:\n"
            "            continue\n"
            "        hps.append((math.atan2(vy, vx), float(x1), float(y1), vx, vy))\n"
            "    hps.sort(key=lambda h: h[0])\n"
            "    dedup: List[Tuple[float, float, float, float, float]] = []\n"
            "    for h in hps:\n"
            "        if dedup and abs(h[0] - dedup[-1][0]) < eps:\n"
            "            # Keep tighter left half-plane\n"
            "            if cross(dedup[-1][3], dedup[-1][4], h[1] - dedup[-1][1], h[2] - dedup[-1][2]) > 0:\n"
            "                dedup[-1] = h\n"
            "        else:\n"
            "            dedup.append(h)\n"
            "    def inter(a: Tuple[float, ...], b: Tuple[float, ...]) -> Tuple[float, float]:\n"
            "        den = cross(a[3], a[4], b[3], b[4])\n"
            "        t = cross(b[1] - a[1], b[2] - a[2], b[3], b[4]) / den\n"
            "        return a[1] + a[3] * t, a[2] + a[4] * t\n"
            "    def on_right(pt: Tuple[float, float], h: Tuple[float, ...]) -> bool:\n"
            "        return cross(h[3], h[4], pt[0] - h[1], pt[1] - h[2]) < -eps\n"
            "    dq: Deque[Tuple[float, ...]] = deque()\n"
            "    for h in dedup:\n"
            "        while len(dq) >= 2 and on_right(inter(dq[-2], dq[-1]), h):\n"
            "            dq.pop()\n"
            "        while len(dq) >= 2 and on_right(inter(dq[0], dq[1]), h):\n"
            "            dq.popleft()\n"
            "        if dq and abs(cross(dq[-1][3], dq[-1][4], h[3], h[4])) < eps:\n"
            "            return 0.0\n"
            "        dq.append(h)\n"
            "    while len(dq) >= 3 and on_right(inter(dq[-2], dq[-1]), dq[0]):\n"
            "        dq.pop()\n"
            "    if len(dq) < 3:\n"
            "        return 0.0\n"
            "    poly = [inter(dq[i], dq[(i + 1) % len(dq)]) for i in range(len(dq))]\n"
            "    area2 = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))\n"
            "    return round(abs(area2) * 0.5, 8)\n"
        ),
    ),
    _mk_ag(
        "adv_rabin_karp_2d_pattern",
        "strings",
        "medium",
        "2D Matrix Pattern Search via Row-then-Column Double Rolling Hash",
        "Given character grid `grid: list[str]` (`R x C`) and pattern `pat: list[str]` (`r x c`), find all top-left coordinates `(row, col)` where `pat` matches `grid[row:row+r][col:col+c]` using horizontal + vertical polynomial rolling hashes with exact slice verification.",
        "find_2d_pattern",
        "O(R * C) expected time and O(R * C) space",
        ["strings", "rabin-karp", "2d-hashing"],
        [
            "g = ['abcd', 'efgh', 'abgh']; assert find_2d_pattern(g, ['bc', 'fg']) == [(0, 1)]",
            "g = ['aaaa', 'aaaa', 'aaaa']; assert find_2d_pattern(g, ['aa', 'aa']) == [(0,0),(0,1),(0,2),(1,0),(1,1),(1,2)]",
            "assert find_2d_pattern(['ab'], ['abc']) == []",
            "assert find_2d_pattern([], ['a']) == []",
            "assert find_2d_pattern(['xyz', '123'], ['xy']) == [(0, 0)]",
        ],
        (
            "1. Compute 1D rolling hash along each row of `grid` over window width `c` using base `B1 = 131` mod `M = 10^9 + 7`.\n"
            "2. 2D rolling invariant: roll those horizontal hashes vertically over window height `r` using base `B2 = 137` — comparing candidate subgrids in `O(1)` and verifying exact character match ONLY on hash hits!\n"
            "3. Guard empty grids, empty patterns, or `r > R` / `c > C`.\n"
            "4. Complexity: O(R * C) expected time and O(R * C) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_2d_pattern(grid: List[str], pat: List[str]) -> List[Tuple[int, int]]:\n"
            '    """Find all top-left (row, col) matches of 2D pattern via separable rolling hash."""\n'
            "    if not grid or not pat or not pat[0] or len(pat) > len(grid) or len(pat[0]) > len(grid[0]):\n"
            "        return []\n"
            "    R, C = len(grid), len(grid[0])\n"
            "    r, c = len(pat), len(pat[0])\n"
            "    mod = 10**9 + 7\n"
            "    b1, b2 = 131, 137\n"
            "    p1 = pow(b1, c - 1, mod)\n"
            "    p2 = pow(b2, r - 1, mod)\n"
            "    def row_hash(s: str) -> int:\n"
            "        h = 0\n"
            "        for ch in s:\n"
            "            h = (h * b1 + ord(ch)) % mod\n"
            "        return h\n"
            "    pat_h = 0\n"
            "    for prow in pat:\n"
            "        pat_h = (pat_h * b2 + row_hash(prow)) % mod\n"
            "    w_cols = C - c + 1\n"
            "    hgrid = [[0] * w_cols for _ in range(R)]\n"
            "    for i in range(R):\n"
            "        h = row_hash(grid[i][:c])\n"
            "        hgrid[i][0] = h\n"
            "        for j in range(1, w_cols):\n"
            "            h = ((h - ord(grid[i][j - 1]) * p1) * b1 + ord(grid[i][j + c - 1])) % mod\n"
            "            hgrid[i][j] = h\n"
            "    hits: List[Tuple[int, int]] = []\n"
            "    for j in range(w_cols):\n"
            "        vh = 0\n"
            "        for i in range(r):\n"
            "            vh = (vh * b2 + hgrid[i][j]) % mod\n"
            "        for i in range(R - r + 1):\n"
            "            if vh == pat_h and all(grid[i + k][j:j + c] == pat[k] for k in range(r)):\n"
            "                hits.append((i, j))\n"
            "            if i + r < R:\n"
            "                vh = ((vh - hgrid[i][j] * p2) * b2 + hgrid[i + r][j]) % mod\n"
            "    hits.sort()\n"
            "    return hits\n"
        ),
    ),
]
