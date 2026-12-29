"""Curated hard Strings, Geometry, Range-Query Data Structures & Sweep-Line seeds (18 problems)."""

from __future__ import annotations

from typing import Any

STRINGS_DS_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "string_z_algorithm",
        "category": "strings",
        "difficulty": "medium",
        "title": "Z-Algorithm Array Computation & Linear Substring Matching",
        "prompt": (
            "Given a string `s`, return its Z-array of length `len(s)` where `z[0] = len(s)` (if non-empty) "
            "and for `i >= 1`, `z[i]` is the length of the longest common prefix between `s` and `s[i:]`."
        ),
        "entrypoint": "compute_z_array",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["string", "z-algorithm", "prefix"],
        "tests": [
            "assert compute_z_array('') == []",
            "assert compute_z_array('a') == [1]",
            "assert compute_z_array('aaaaa') == [5, 4, 3, 2, 1]",
            "assert compute_z_array('abacaba') == [7, 0, 1, 0, 3, 0, 1]",
            "assert compute_z_array('aabxaabxcaabxaabxay') == [19,1,0,0,4,1,0,0,0,8,1,0,0,5,1,0,0,1,0]",
        ],
        "reasoning": (
            "1. Maintain the rightmost Z-box `[l, r]` where `s[l..r] == s[0..r-l]`. Initially `l = r = 0`.\n"
            "2. At index `i`, if `i <= r`, the suffix `s[i..r]` matches `s[i-l..r-l]`, giving an immediate "
            "lower bound `z[i] = min(r - i + 1, z[i - l])`. Then explicitly compare beyond `r` and update "
            "`[l, r]` whenever `i + z[i] - 1 > r`.\n"
            "3. Amortized proof: every successful character match advances `r` strictly right, so the inner "
            "`while` loop increments `r` at most `n` times across the entire run.\n"
            "4. Edge cases: empty string -> `[]`, single char -> `[1]`, all identical characters.\n"
            "5. Complexity: Strictly O(n) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def compute_z_array(s: str) -> List[int]:\n"
            '    """Compute the Z-array of string s in linear O(n) time."""\n'
            "    n = len(s)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    z = [0] * n\n"
            "    z[0] = n\n"
            "    l = r = 0\n"
            "    for i in range(1, n):\n"
            "        if i <= r:\n"
            "            k = r - i + 1\n"
            "            z[i] = z[i - l] if z[i - l] < k else k\n"
            "        while i + z[i] < n and s[z[i]] == s[i + z[i]]:\n"
            "            z[i] += 1\n"
            "        if i + z[i] - 1 > r:\n"
            "            l = i\n"
            "            r = i + z[i] - 1\n"
            "    return z\n"
        ),
    },
    {
        "task_id": "string_aho_corasick_multi",
        "category": "strings",
        "difficulty": "hard",
        "title": "Aho-Corasick Multi-Pattern Automaton Search",
        "prompt": (
            "Given a `text` string and a list of non-empty `patterns`, return a dict `{pattern: [start_indices]}` "
            "mapping each pattern that occurs at least once in `text` to its sorted list of 0-based starting "
            "indices (including overlapping matches)."
        ),
        "entrypoint": "aho_corasick_search",
        "reference_complexity": "O(|text| + sum(|patterns|) + matches) time",
        "tags": ["string", "aho-corasick", "automaton", "trie"],
        "tests": [
            "assert aho_corasick_search('ushers', ['he', 'she', 'his', 'hers']) == {'she': [1], 'he': [2], 'hers': [2]}",
            "assert aho_corasick_search('ababa', ['aba', 'ba', 'a']) == {'a': [0, 2, 4], 'aba': [0, 2], 'ba': [1, 3]}",
            "assert aho_corasick_search('xyz', ['a', 'b']) == {}",
            "assert aho_corasick_search('', ['a']) == {}",
            "assert aho_corasick_search('abc', []) == {}",
        ],
        "reasoning": (
            "1. Running KMP separately per pattern costs O(K * |text|). Aho-Corasick compiles all patterns into "
            "a single trie augmented with BFS failure links (`fail[u]`: longest proper suffix of `u` present in "
            "the trie) and dictionary output links (`out[u]` inheriting `out[fail[u]]`).\n"
            "2. Construction: insert unique patterns into trie, then BFS from root depth-by-depth setting "
            "`fail[child]` by walking `fail` pointers until a matching edge exists or hitting root, and "
            "appending `out[fail[child]]` onto `out[child]`.\n"
            "3. Scan `text` in a single pass: follow transitions (falling back along `fail` on mismatch) and emit "
            "`(idx - len(pat) + 1)` for every `pat in out[state]`.\n"
            "4. Edge cases: overlapping patterns, nested patterns (`'he'` inside `'she'`), duplicate input patterns, empty text.\n"
            "5. Complexity: O(|text| + sum(|patterns|) + total matches) time."
        ),
        "code": (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List\n\n\n"
            "def aho_corasick_search(text: str, patterns: List[str]) -> Dict[str, List[int]]:\n"
            '    """Find all occurrences of multiple patterns in text via Aho-Corasick."""\n'
            "    unique_pats = [p for p in dict.fromkeys(patterns) if p]\n"
            "    if not text or not unique_pats:\n"
            "        return {}\n\n"
            "    children: List[Dict[str, int]] = [{}]\n"
            "    fail: List[int] = [0]\n"
            "    outputs: List[List[str]] = [[]]\n\n"
            "    for pat in unique_pats:\n"
            "        u = 0\n"
            "        for ch in pat:\n"
            "            nxt = children[u].get(ch)\n"
            "            if nxt is None:\n"
            "                nxt = len(children)\n"
            "                children[u][ch] = nxt\n"
            "                children.append({})\n"
            "                fail.append(0)\n"
            "                outputs.append([])\n"
            "            u = nxt\n"
            "        outputs[u].append(pat)\n\n"
            "    q: Deque[int] = deque()\n"
            "    for ch, nxt in children[0].items():\n"
            "        fail[nxt] = 0\n"
            "        q.append(nxt)\n\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for ch, v in children[u].items():\n"
            "            f = fail[u]\n"
            "            while f and ch not in children[f]:\n"
            "                f = fail[f]\n"
            "            fail[v] = children[f].get(ch, 0)\n"
            "            if outputs[fail[v]]:\n"
            "                outputs[v].extend(outputs[fail[v]])\n"
            "            q.append(v)\n\n"
            "    hits: Dict[str, List[int]] = defaultdict(list)\n"
            "    state = 0\n"
            "    for idx, ch in enumerate(text):\n"
            "        while state and ch not in children[state]:\n"
            "            state = fail[state]\n"
            "        state = children[state].get(ch, 0)\n"
            "        for pat in outputs[state]:\n"
            "            hits[pat].append(idx - len(pat) + 1)\n"
            "    return dict(hits)\n"
        ),
    },
    {
        "task_id": "string_suffix_array_lcp",
        "category": "strings",
        "difficulty": "hard",
        "title": "Suffix Array & Kasai LCP Array (Count Distinct Substrings)",
        "prompt": (
            "Given a string `s`, build its Suffix Array and Kasai LCP array in O(n log n) time, and return "
            "`(suffix_array, distinct_substring_count)` where `distinct_substring_count` is the total number "
            "of distinct non-empty substrings of `s`."
        ),
        "entrypoint": "suffix_array_distinct_substrings",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["string", "suffix-array", "kasai-lcp", "prefix-doubling"],
        "tests": [
            "assert suffix_array_distinct_substrings('') == ([], 0)",
            "assert suffix_array_distinct_substrings('a') == ([0], 1)",
            "assert suffix_array_distinct_substrings('banana') == ([5, 3, 1, 0, 4, 2], 15)",
            "assert suffix_array_distinct_substrings('abab') == ([2, 0, 3, 1], 7)",
            "assert suffix_array_distinct_substrings('aaaa') == ([3, 2, 1, 0], 4)",
        ],
        "reasoning": (
            "1. Build the Suffix Array via prefix doubling: rank every suffix by its first `k = 1, 2, 4, ...` "
            "characters using tuple `(rank[i], rank[i+k])` with `-1` past end of string. Terminate early as soon "
            "as all `n` ranks are distinct!\n"
            "2. Kasai's O(n) LCP algorithm walks suffixes in text order `i = 0..n-1` keeping a running match "
            "length `h` (decremented by at most 1 per step), yielding `lcp[pos] = LCP(sa[pos], sa[pos-1])`.\n"
            "3. Every suffix `sa[p]` contributes `n - sa[p]` prefixes, of which `lcp[p]` duplicate prefixes of "
            "`sa[p-1]`. Thus total distinct non-empty substrings = `n*(n+1)//2 - sum(lcp)`.\n"
            "4. Edge cases: empty string -> `([], 0)`, all equal chars -> `n` distinct substrings.\n"
            "5. Complexity: O(n log^2 n) with Timsort (or O(n log n) radix), Kasai LCP in O(n), O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def suffix_array_distinct_substrings(s: str) -> Tuple[List[int], int]:\n"
            '    """Build suffix array + Kasai LCP and count distinct non-empty substrings."""\n'
            "    n = len(s)\n"
            "    if n == 0:\n"
            "        return ([], 0)\n"
            "    sa = list(range(n))\n"
            "    rank = [ord(c) for c in s]\n"
            "    tmp = [0] * n\n"
            "    k = 1\n"
            "    while k < n:\n"
            "        sa.sort(key=lambda i: (rank[i], rank[i + k] if i + k < n else -1))\n"
            "        tmp[sa[0]] = 0\n"
            "        for idx in range(1, n):\n"
            "            a, b = sa[idx - 1], sa[idx]\n"
            "            ka = (rank[a], rank[a + k] if a + k < n else -1)\n"
            "            kb = (rank[b], rank[b + k] if b + k < n else -1)\n"
            "            tmp[b] = tmp[a] + (1 if kb != ka else 0)\n"
            "        rank, tmp = tmp, rank\n"
            "        if rank[sa[-1]] == n - 1:\n"
            "            break\n"
            "        k <<= 1\n\n"
            "    inv = [0] * n\n"
            "    for pos, idx in enumerate(sa):\n"
            "        inv[idx] = pos\n\n"
            "    lcp_sum = 0\n"
            "    h = 0\n"
            "    for i in range(n):\n"
            "        pos = inv[i]\n"
            "        if pos > 0:\n"
            "            j = sa[pos - 1]\n"
            "            while i + h < n and j + h < n and s[i + h] == s[j + h]:\n"
            "                h += 1\n"
            "            lcp_sum += h\n"
            "            if h > 0:\n"
            "                h -= 1\n"
            "    distinct = n * (n + 1) // 2 - lcp_sum\n"
            "    return (sa, distinct)\n"
        ),
    },
    {
        "task_id": "string_longest_dup_substring",
        "category": "strings",
        "difficulty": "hard",
        "title": "Longest Repeated Substring via Binary Search + Double Rolling Hash",
        "prompt": (
            "Given a string `s`, return a longest substring that appears at least twice in `s` "
            "(occurrences may overlap). Return `''` if all characters are unique."
        ),
        "entrypoint": "longest_duplicate_substring",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["string", "rolling-hash", "binary-search", "rabin-karp"],
        "tests": [
            "assert longest_duplicate_substring('banana') == 'ana'",
            "assert longest_duplicate_substring('abcd') == ''",
            "assert longest_duplicate_substring('aaaaa') == 'aaaa'",
            "assert longest_duplicate_substring('') == ''",
            "assert longest_duplicate_substring('abcpqrabpqpq') in ('ab', 'pq')",
        ],
        "reasoning": (
            "1. Monotonicity: if a duplicate substring of length `L` exists, then a duplicate of length `L - 1` "
            "also exists. Binary search `L` in `[1, n - 1]`.\n"
            "2. For fixed length `L`, compute a double polynomial rolling hash modulo two large primes "
            "`(10^9 + 7, 10^9 + 9)` to eliminate birthday collisions. Slide the window in O(1) per step and "
            "record seen hash pairs in a dict mapping `(h1, h2) -> first_start`.\n"
            "3. Verify candidate collisions directly (`s[prev:prev+L] == s[cur:cur+L]`) for 100% zero-collision certainty.\n"
            "4. Edge cases: empty string, single char, all distinct chars, overlapping repeats like `'aaaaa' -> 'aaaa'`.\n"
            "5. Complexity: O(log n) binary search steps * O(n) rolling scan = O(n log n) time, O(n) space."
        ),
        "code": (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "def longest_duplicate_substring(s: str) -> str:\n"
            '    """Find a longest repeated substring via binary search + double rolling hash."""\n'
            "    n = len(s)\n"
            "    if n <= 1:\n"
            "        return ''\n"
            "    codes = [ord(c) for c in s]\n"
            "    mod1, mod2 = 1_000_000_007, 1_000_000_009\n"
            "    base1, base2 = 911382323, 972663749\n\n"
            "    def find_dup(length: int) -> Optional[int]:\n"
            "        h1 = h2 = 0\n"
            "        p1 = pow(base1, length - 1, mod1)\n"
            "        p2 = pow(base2, length - 1, mod2)\n"
            "        for i in range(length):\n"
            "            h1 = (h1 * base1 + codes[i]) % mod1\n"
            "            h2 = (h2 * base2 + codes[i]) % mod2\n"
            "        seen: Dict[Tuple[int, int], int] = {(h1, h2): 0}\n"
            "        for i in range(length, n):\n"
            "            out_c = codes[i - length]\n"
            "            in_c = codes[i]\n"
            "            h1 = ((h1 - out_c * p1) * base1 + in_c) % mod1\n"
            "            h2 = ((h2 - out_c * p2) * base2 + in_c) % mod2\n"
            "            start = i - length + 1\n"
            "            key = (h1, h2)\n"
            "            prev = seen.get(key)\n"
            "            if prev is not None and s[prev : prev + length] == s[start : start + length]:\n"
            "                return start\n"
            "            seen[key] = start\n"
            "        return None\n\n"
            "    lo, hi = 1, n - 1\n"
            "    best_start, best_len = 0, 0\n"
            "    while lo <= hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        idx = find_dup(mid)\n"
            "        if idx is not None:\n"
            "            best_start, best_len = idx, mid\n"
            "            lo = mid + 1\n"
            "        else:\n"
            "            hi = mid - 1\n"
            "    return s[best_start : best_start + best_len]\n"
        ),
    },
    {
        "task_id": "geom_convex_hull_monotone",
        "category": "geometry",
        "difficulty": "medium",
        "title": "2D Convex Hull via Andrew's Monotone Chain",
        "prompt": (
            "Given a list of 2D integer points `[(x, y), ...]`, return the vertices of their convex hull "
            "in counter-clockwise order starting from the lexicographically smallest point, excluding strictly "
            "collinear interior boundary points (and deduplicating input points)."
        ),
        "entrypoint": "convex_hull",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["geometry", "convex-hull", "monotone-chain", "cross-product"],
        "tests": [
            "assert convex_hull([]) == []",
            "assert convex_hull([(1, 1), (1, 1)]) == [(1, 1)]",
            "assert convex_hull([(0,0),(2,0),(2,2),(0,2),(1,1),(1,0)]) == [(0,0),(2,0),(2,2),(0,2)]",
            "assert convex_hull([(0,0),(1,1),(2,2)]) == [(0,0),(2,2)]",
            "assert convex_hull([(0,3),(2,2),(1,1),(2,1),(3,0),(0,0),(3,3)]) == [(0,0),(3,0),(3,3),(0,3)]",
        ],
        "reasoning": (
            "1. Andrew's Monotone Chain sorts deduplicated points by `(x, y)` and builds the lower hull "
            "(left-to-right) and upper hull (right-to-left) using pure integer 2D cross products (zero floating-point error!).\n"
            "2. Cross product `cross(o, a, b) = (a.x - o.x)*(b.y - o.y) - (a.y - o.y)*(b.x - o.x)`. "
            "Pop the last point while `cross(hull[-2], hull[-1], p) <= 0` (right turn or collinear), ensuring "
            "strictly convex counter-clockwise vertices.\n"
            "3. Concatenate `lower[:-1] + upper[:-1]` so the shared endpoints aren't duplicated.\n"
            "4. Edge cases: empty list, duplicate points, all collinear points (returns just the 2 extreme endpoints).\n"
            "5. Complexity: Sorting dominates at O(n log n) time; hull construction is O(n); O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def convex_hull(points: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Compute strict CCW convex hull vertices using Andrew monotone chain."""\n'
            "    pts = sorted(set(points))\n"
            "    if len(pts) <= 1:\n"
            "        return pts\n\n"
            "    def cross(o: Tuple[int, int], a: Tuple[int, int], b: Tuple[int, int]) -> int:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n\n"
            "    lower: List[Tuple[int, int]] = []\n"
            "    for p in pts:\n"
            "        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:\n"
            "            lower.pop()\n"
            "        lower.append(p)\n\n"
            "    upper: List[Tuple[int, int]] = []\n"
            "    for p in reversed(pts):\n"
            "        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:\n"
            "            upper.pop()\n"
            "        upper.append(p)\n\n"
            "    return lower[:-1] + upper[:-1]\n"
        ),
    },
    {
        "task_id": "geom_closest_pair_points",
        "category": "geometry",
        "difficulty": "hard",
        "title": "Closest Pair of 2D Points (Divide & Conquer)",
        "prompt": (
            "Given a list of at least 2 integer 2D points `[(x, y), ...]`, return the minimum squared "
            "Euclidean distance between any two distinct indices `(i != j)` in O(n log n) time."
        ),
        "entrypoint": "closest_pair_dist_sq",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["geometry", "divide-and-conquer", "closest-pair"],
        "tests": [
            "assert closest_pair_dist_sq([(0, 0), (3, 4)]) == 25",
            "assert closest_pair_dist_sq([(0, 0), (1, 1), (0, 0)]) == 0",
            "assert closest_pair_dist_sq([(2, 3), (12, 30), (40, 50), (5, 1), (12, 10), (3, 4)]) == 2",
            "assert closest_pair_dist_sq([(0, 0), (0, 10), (0, 3), (0, 100)]) == 9",
            "assert closest_pair_dist_sq([(-5, -5), (5, 5), (-4, -5), (10, 10)]) == 1",
        ],
        "reasoning": (
            "1. Pre-sort points by `x` (`px`) and recursively divide at `mid` while returning each subproblem's "
            "points sorted by `y` (merge-sort style in O(n) per level -> strictly O(n log n) total without re-sorting!).\n"
            "2. Let `best` be the minimum squared distance found in the left and right halves. Only points within "
            "horizontal strip `(p.x - mid_x)^2 < best` can form a closer cross-boundary pair.\n"
            "3. Geometric packing bound: in the `y`-sorted strip, any point `strip[i]` only needs to check subsequent "
            "points `strip[j]` while `(strip[j].y - strip[i].y)^2 < best` — at most 7 points by a 2d x d box argument!\n"
            "4. Working purely in squared integers avoids floating-point square roots and precision loss.\n"
            "5. Edge cases: duplicate points -> 0, collinear vertical points, negative coordinates. Complexity: O(n log n) time, O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def closest_pair_dist_sq(points: List[Tuple[int, int]]) -> int:\n"
            '    """Return minimum squared Euclidean distance between two distinct points in O(n log n)."""\n'
            "    if len(points) < 2:\n"
            "        raise ValueError('At least 2 points required')\n"
            "    px = sorted(points)\n\n"
            "    def solve(arr: List[Tuple[int, int]]) -> Tuple[int, List[Tuple[int, int]]]:\n"
            "        n = len(arr)\n"
            "        if n <= 3:\n"
            "            best = 10**36\n"
            "            for i in range(n):\n"
            "                x1, y1 = arr[i]\n"
            "                for j in range(i + 1, n):\n"
            "                    dx = x1 - arr[j][0]\n"
            "                    dy = y1 - arr[j][1]\n"
            "                    d = dx * dx + dy * dy\n"
            "                    if d < best:\n"
            "                        best = d\n"
            "            return (best, sorted(arr, key=lambda p: (p[1], p[0])))\n\n"
            "        mid = n // 2\n"
            "        mid_x = arr[mid][0]\n"
            "        dl, yl = solve(arr[:mid])\n"
            "        dr, yr = solve(arr[mid:])\n"
            "        best = dl if dl < dr else dr\n\n"
            "        merged: List[Tuple[int, int]] = []\n"
            "        i = j = 0\n"
            "        while i < len(yl) and j < len(yr):\n"
            "            if yl[i][1] <= yr[j][1]:\n"
            "                merged.append(yl[i])\n"
            "                i += 1\n"
            "            else:\n"
            "                merged.append(yr[j])\n"
            "                j += 1\n"
            "        merged.extend(yl[i:])\n"
            "        merged.extend(yr[j:])\n\n"
            "        strip = [p for p in merged if (p[0] - mid_x) ** 2 < best]\n"
            "        m = len(strip)\n"
            "        for a in range(m):\n"
            "            xa, ya = strip[a]\n"
            "            for b in range(a + 1, m):\n"
            "                dy = strip[b][1] - ya\n"
            "                if dy * dy >= best:\n"
            "                    break\n"
            "                dx = strip[b][0] - xa\n"
            "                d = dx * dx + dy * dy\n"
            "                if d < best:\n"
            "                    best = d\n"
            "        return (best, merged)\n\n"
            "    return solve(px)[0]\n"
        ),
    },
    {
        "task_id": "ds_lazy_segment_tree_range_add",
        "category": "data_structures",
        "difficulty": "hard",
        "title": "Lazy-Propagation Segment Tree (Range Add & Range Sum)",
        "prompt": (
            "Implement `LazySumSegmentTree(nums: list[int])` supporting 0-indexed inclusive ranges:\n"
            "- `range_add(left: int, right: int, delta: int) -> None`: add `delta` to every element in `nums[left..right]`\n"
            "- `range_sum(left: int, right: int) -> int`: return sum of `nums[left..right]`."
        ),
        "entrypoint": "LazySumSegmentTree",
        "reference_complexity": "O(n) build, O(log n) range_add and range_sum, O(n) space",
        "tags": ["segment-tree", "lazy-propagation", "range-update"],
        "tests": [
            "st = LazySumSegmentTree([1, 2, 3, 4, 5]); assert st.range_sum(0, 4) == 15",
            "st = LazySumSegmentTree([1, 2, 3, 4, 5]); st.range_add(1, 3, 10); assert st.range_sum(0, 4) == 45 and st.range_sum(1, 2) == 25",
            "st = LazySumSegmentTree([0, 0, 0, 0]); st.range_add(0, 2, 5); st.range_add(1, 3, -2); assert st.range_sum(0, 3) == 9 and st.range_sum(2, 2) == 3",
            "st = LazySumSegmentTree([7]); st.range_add(0, 0, 3); assert st.range_sum(0, 0) == 10",
        ],
        "reasoning": (
            "1. Without lazy propagation, a range add over `[l, r]` would touch O(r - l) leaves. A lazy segment "
            "tree defers child updates in a parallel `lazy[node]` array representing pending additive deltas.\n"
            "2. Helper `_apply(node, seg_len, delta)` updates `tree[node] += delta * seg_len` and `lazy[node] += delta`. "
            "Before descending into children, `_push(node, l, r)` flushes `lazy[node]` into both children and clears `lazy[node] = 0`.\n"
            "3. Invariant: `tree[node]` ALWAYS holds the exact true sum of its interval, including all ancestor-pushed "
            "updates and its own `lazy[node]`.\n"
            "4. Edge cases: single-element array, negative deltas, overlapping partial updates.\n"
            "5. Complexity: O(n) build, O(log n) per range add or range sum, O(4n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "class LazySumSegmentTree:\n"
            '    """Segment tree with lazy propagation for inclusive range-add and range-sum."""\n\n'
            "    def __init__(self, nums: List[int]) -> None:\n"
            "        self._n = len(nums)\n"
            "        self._tree = [0] * (4 * max(1, self._n))\n"
            "        self._lazy = [0] * (4 * max(1, self._n))\n"
            "        if self._n > 0:\n"
            "            self._build(1, 0, self._n - 1, nums)\n\n"
            "    def _build(self, node: int, l: int, r: int, nums: List[int]) -> None:\n"
            "        if l == r:\n"
            "            self._tree[node] = nums[l]\n"
            "            return\n"
            "        mid = (l + r) // 2\n"
            "        self._build(node * 2, l, mid, nums)\n"
            "        self._build(node * 2 + 1, mid + 1, r, nums)\n"
            "        self._tree[node] = self._tree[node * 2] + self._tree[node * 2 + 1]\n\n"
            "    def _push(self, node: int, l: int, r: int) -> None:\n"
            "        val = self._lazy[node]\n"
            "        if val == 0:\n"
            "            return\n"
            "        mid = (l + r) // 2\n"
            "        left_n, right_n = node * 2, node * 2 + 1\n"
            "        self._tree[left_n] += val * (mid - l + 1)\n"
            "        self._lazy[left_n] += val\n"
            "        self._tree[right_n] += val * (r - mid)\n"
            "        self._lazy[right_n] += val\n"
            "        self._lazy[node] = 0\n\n"
            "    def range_add(self, left: int, right: int, delta: int) -> None:\n"
            "        if self._n == 0 or left > right:\n"
            "            return\n"
            "        self._update(1, 0, self._n - 1, left, right, delta)\n\n"
            "    def _update(self, node: int, l: int, r: int, ql: int, qr: int, delta: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            self._tree[node] += delta * (r - l + 1)\n"
            "            self._lazy[node] += delta\n"
            "            return\n"
            "        self._push(node, l, r)\n"
            "        mid = (l + r) // 2\n"
            "        if ql <= mid:\n"
            "            self._update(node * 2, l, mid, ql, qr, delta)\n"
            "        if qr > mid:\n"
            "            self._update(node * 2 + 1, mid + 1, r, ql, qr, delta)\n"
            "        self._tree[node] = self._tree[node * 2] + self._tree[node * 2 + 1]\n\n"
            "    def range_sum(self, left: int, right: int) -> int:\n"
            "        if self._n == 0 or left > right:\n"
            "            return 0\n"
            "        return self._query(1, 0, self._n - 1, left, right)\n\n"
            "    def _query(self, node: int, l: int, r: int, ql: int, qr: int) -> int:\n"
            "        if ql <= l and r <= qr:\n"
            "            return self._tree[node]\n"
            "        self._push(node, l, r)\n"
            "        mid = (l + r) // 2\n"
            "        total = 0\n"
            "        if ql <= mid:\n"
            "            total += self._query(node * 2, l, mid, ql, qr)\n"
            "        if qr > mid:\n"
            "            total += self._query(node * 2 + 1, mid + 1, r, ql, qr)\n"
            "        return total\n"
        ),
    },
    {
        "task_id": "ds_sparse_table_rmq",
        "category": "data_structures",
        "difficulty": "medium",
        "title": "O(1) Static Range Minimum Query via Sparse Table",
        "prompt": (
            "Implement `SparseTableRMQ(nums: list[int])` providing O(1) `query_min(left: int, right: int) -> int` "
            "returning the minimum value over inclusive slice `nums[left..right]`."
        ),
        "entrypoint": "SparseTableRMQ",
        "reference_complexity": "O(n log n) preprocess, O(1) query, O(n log n) space",
        "tags": ["sparse-table", "rmq", "idempotent"],
        "tests": [
            "st = SparseTableRMQ([4, 2, 3, 7, 1, 5, 3, 3, 9, 6]); assert st.query_min(0, 9) == 1",
            "st = SparseTableRMQ([4, 2, 3, 7, 1, 5, 3, 3, 9, 6]); assert st.query_min(0, 3) == 2 and st.query_min(5, 8) == 3",
            "st = SparseTableRMQ([42]); assert st.query_min(0, 0) == 42",
            "st = SparseTableRMQ([-5, -1, -9, 0]); assert st.query_min(0, 1) == -5 and st.query_min(1, 3) == -9",
        ],
        "reasoning": (
            "1. Because `min` is idempotent (`min(A, B) = min(A, B)` even when intervals `A` and `B` overlap), "
            "any inclusive interval `[l, r]` of length `L = r - l + 1` can be covered by TWO overlapping "
            "power-of-two blocks of length `2^k` where `k = floor(log2(L))`: `[l, l + 2^k - 1]` and `[r - 2^k + 1, r]`.\n"
            "2. Precompute `table[k][i] = min(table[k-1][i], table[k-1][i + 2^(k-1)])` for `k = 1..floor(log2(n))`.\n"
            "3. Query runs in strict O(1) with `k = (right - left + 1).bit_length() - 1`.\n"
            "4. Edge cases: single-element array, `left == right`, negative values.\n"
            "5. Complexity: O(n log n) build and space, O(1) query time."
        ),
        "code": (
            "from typing import List\n\n\n"
            "class SparseTableRMQ:\n"
            '    """Static O(1) Range Minimum Query using a power-of-two Sparse Table."""\n\n'
            "    def __init__(self, nums: List[int]) -> None:\n"
            "        if not nums:\n"
            "            raise ValueError('nums must be non-empty')\n"
            "        n = len(nums)\n"
            "        max_k = n.bit_length()\n"
            "        self._table: List[List[int]] = [list(nums)]\n"
            "        for k in range(1, max_k):\n"
            "            prev = self._table[k - 1]\n"
            "            half = 1 << (k - 1)\n"
            "            limit = n - (1 << k) + 1\n"
            "            row = [prev[i] if prev[i] < prev[i + half] else prev[i + half] for i in range(limit)]\n"
            "            self._table.append(row)\n\n"
            "    def query_min(self, left: int, right: int) -> int:\n"
            "        if left > right:\n"
            "            raise ValueError('Expected left <= right')\n"
            "        k = (right - left + 1).bit_length() - 1\n"
            "        row = self._table[k]\n"
            "        a = row[left]\n"
            "        b = row[right - (1 << k) + 1]\n"
            "        return a if a < b else b\n"
        ),
    },
    {
        "task_id": "ds_running_median_two_heaps",
        "category": "heap_scheduling",
        "difficulty": "medium",
        "title": "Streaming Running Median via Balanced Dual Heaps",
        "prompt": (
            "Implement `MedianStream` with `add(num: int) -> None` and `median() -> float` returning the "
            "exact running median of all numbers inserted so far in O(log n) insert and O(1) median query."
        ),
        "entrypoint": "MedianStream",
        "reference_complexity": "O(log n) add, O(1) median, O(n) space",
        "tags": ["heap", "streaming", "median"],
        "tests": [
            "ms = MedianStream(); ms.add(1); assert ms.median() == 1.0; ms.add(2); assert ms.median() == 1.5; ms.add(3); assert ms.median() == 2.0",
            "ms = MedianStream(); [ms.add(x) for x in [5, 15, 1, 3]]; assert ms.median() == 4.0",
            "ms = MedianStream(); [ms.add(x) for x in [-5, -1, -3]]; assert ms.median() == -3.0",
            "ms = MedianStream(); [ms.add(x) for x in [10, 10, 10, 10]]; assert ms.median() == 10.0",
        ],
        "reasoning": (
            "1. Partition the stream into two balanced halves:\n"
            "   - `lo`: max-heap (stored negated in Python's `heapq`) holding the smaller half\n"
            "   - `hi`: min-heap holding the larger half\n"
            "2. Invariant: every element in `lo` <= every element in `hi`, and `len(lo)` is either equal to "
            "`len(hi)` or `len(hi) + 1`.\n"
            "3. Push rule: always route new `num` through `lo` -> pop largest from `lo` into `hi` (`heappushpop`), "
            "then if `len(hi) > len(lo)` pop smallest from `hi` back into `lo`. That 3-line sequence maintains BOTH "
            "order and size invariants automatically!\n"
            "4. Median query: if `len(lo) > len(hi)` return `float(-lo[0])`; else `(-lo[0] + hi[0]) / 2.0`.\n"
            "5. Edge cases: negative numbers, duplicates, single element. Complexity: O(log n) add, O(1) median, O(n) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import List\n\n\n"
            "class MedianStream:\n"
            '    """Streaming median structure backed by a max-heap (lower) and min-heap (upper)."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._lo: List[int] = []  # max-heap via negated ints\n"
            "        self._hi: List[int] = []  # min-heap\n\n"
            "    def add(self, num: int) -> None:\n"
            "        moved = -heapq.heappushpop(self._lo, -num)\n"
            "        heapq.heappush(self._hi, moved)\n"
            "        if len(self._hi) > len(self._lo):\n"
            "            heapq.heappush(self._lo, -heapq.heappop(self._hi))\n\n"
            "    def median(self) -> float:\n"
            "        if not self._lo:\n"
            "            raise ValueError('Stream is empty')\n"
            "        if len(self._lo) > len(self._hi):\n"
            "            return float(-self._lo[0])\n"
            "        return (-self._lo[0] + self._hi[0]) / 2.0\n"
        ),
    },
    {
        "task_id": "ds_skyline_sweep_line",
        "category": "intervals_greedy",
        "difficulty": "hard",
        "title": "City Skyline Contour via Sweep-Line & Lazy Max-Heap",
        "prompt": (
            "Given buildings as `(left, right, height)` tuples (`left < right, height > 0`), return the "
            "skyline contour as a sorted list of key points `(x, height)` where horizontal segments change height "
            "(no two consecutive key points share the same height)."
        ),
        "entrypoint": "get_skyline",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["sweep-line", "heap", "skyline", "geometry"],
        "tests": [
            "assert get_skyline([]) == []",
            "assert get_skyline([(2,9,10),(3,7,15),(5,12,12),(15,20,10),(19,24,8)]) == [(2,10),(3,15),(7,12),(12,0),(15,10),(20,8),(24,0)]",
            "assert get_skyline([(0,2,3),(2,5,3)]) == [(0,3),(5,0)]",
            "assert get_skyline([(1,5,10),(1,5,10)]) == [(1,10),(5,0)]",
            "assert get_skyline([(1,5,6),(1,5,10)]) == [(1,10),(5,0)]",
        ],
        "reasoning": (
            "1. Create two sweep events per building `(l, r, h)`: start event `(l, -h, r)` and end event `(r, 0, 0)`. "
            "Sorting events by `(x, neg_h)` naturally processes: (a) starts BEFORE ends at equal `x` (`-h < 0`), "
            "and (b) TALLER starts before shorter starts at equal `x` (`-10 < -6`), preventing spurious intermediate steps!\n"
            "2. Maintain a lazy max-heap of `(-height, right_x)` seeded with ground level `(0, INF)`.\n"
            "3. At each event `(x, neg_h, r)`: push `(neg_h, r)` if `neg_h < 0`; lazily pop any heap tops whose "
            "`right_x <= x`; read current max height `cur_h = -heap[0][0]`, and emit `(x, cur_h)` iff it differs "
            "from the last emitted height.\n"
            "4. Edge cases: touching equal-height buildings merge cleanly; identical overlapping buildings; empty list.\n"
            "5. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def get_skyline(buildings: List[Tuple[int, int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Compute skyline contour key points via sweep-line and lazy max-heap."""\n'
            "    if not buildings:\n"
            "        return []\n"
            "    events: List[Tuple[int, int, int]] = []\n"
            "    for l, r, h in buildings:\n"
            "        events.append((l, -h, r))\n"
            "        events.append((r, 0, 0))\n"
            "    events.sort()\n\n"
            "    inf = 10**30\n"
            "    heap: List[Tuple[int, int]] = [(0, inf)]\n"
            "    skyline: List[Tuple[int, int]] = []\n\n"
            "    for x, neg_h, r in events:\n"
            "        if neg_h < 0:\n"
            "            heapq.heappush(heap, (neg_h, r))\n"
            "        while heap[0][1] <= x:\n"
            "            heapq.heappop(heap)\n"
            "        cur_h = -heap[0][0]\n"
            "        if not skyline or skyline[-1][1] != cur_h:\n"
            "            skyline.append((x, cur_h))\n"
            "    return skyline\n"
        ),
    },
    {
        "task_id": "ds_count_inversions_mergesort",
        "category": "arrays",
        "difficulty": "medium",
        "title": "Exact Inversion Count via Merge Sort",
        "prompt": (
            "Given a list of integers `nums`, return the number of pairs `(i, j)` with `i < j` and "
            "`nums[i] > nums[j]` without mutating the input list."
        ),
        "entrypoint": "count_inversions",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["divide-and-conquer", "merge-sort", "inversions"],
        "tests": [
            "assert count_inversions([]) == 0",
            "assert count_inversions([1, 2, 3, 4]) == 0",
            "assert count_inversions([4, 3, 2, 1]) == 6",
            "assert count_inversions([2, 4, 1, 3, 5]) == 3",
            "a = [3, 1, 2]; assert count_inversions(a) == 2 and a == [3, 1, 2]",
            "assert count_inversions([2, 2, 2]) == 0",
        ],
        "reasoning": (
            "1. Brute force counts pairs in O(n^2). Merge sort counts inversions in O(n log n) by partitioning "
            "them into left-half inversions, right-half inversions, and cross-half inversions during merge.\n"
            "2. During merge of sorted slices `arr[lo:mid]` and `arr[mid:hi]`: if `arr[i] <= arr[j]`, no inversion "
            "(strict `>` required so duplicates don't count); if `arr[i] > arr[j]`, then `arr[j]` is strictly smaller "
            "than ALL remaining elements `arr[i..mid-1]` -> add `mid - i` to inversion count!\n"
            "3. Copy `nums` into a working array + single reusable scratch buffer `buf` so input isn't mutated.\n"
            "4. Edge cases: empty list, already sorted, reverse sorted (`n*(n-1)//2`), all duplicates (`0`).\n"
            "5. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def count_inversions(nums: List[int]) -> int:\n"
            '    """Count pairs (i < j) with nums[i] > nums[j] in O(n log n) via merge sort."""\n'
            "    n = len(nums)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    arr = list(nums)\n"
            "    buf = [0] * n\n\n"
            "    def sort_count(lo: int, hi: int) -> int:\n"
            "        if hi - lo <= 1:\n"
            "            return 0\n"
            "        mid = (lo + hi) // 2\n"
            "        inv = sort_count(lo, mid) + sort_count(mid, hi)\n"
            "        i, j, k = lo, mid, lo\n"
            "        while i < mid and j < hi:\n"
            "            if arr[i] <= arr[j]:\n"
            "                buf[k] = arr[i]\n"
            "                i += 1\n"
            "            else:\n"
            "                buf[k] = arr[j]\n"
            "                inv += mid - i\n"
            "                j += 1\n"
            "            k += 1\n"
            "        while i < mid:\n"
            "            buf[k] = arr[i]\n"
            "            i += 1\n"
            "            k += 1\n"
            "        while j < hi:\n"
            "            buf[k] = arr[j]\n"
            "            j += 1\n"
            "            k += 1\n"
            "        arr[lo:hi] = buf[lo:hi]\n"
            "        return inv\n\n"
            "    return sort_count(0, n)\n"
        ),
    },
    {
        "task_id": "algo_trapping_rain_water_2d",
        "category": "heap_scheduling",
        "difficulty": "hard",
        "title": "Trapping Rain Water II (3D Elevation Map Priority Flood)",
        "prompt": (
            "Given an `m x n` 2D grid of non-negative integer heights `height_map`, return the total "
            "volume of water it can trap after raining (water flows across 4-directional cell borders)."
        ),
        "entrypoint": "trap_rain_water_2d",
        "reference_complexity": "O(m * n log(m * n)) time, O(m * n) space",
        "tags": ["heap", "bfs", "dijkstra-boundary", "grid"],
        "tests": [
            "assert trap_rain_water_2d([]) == 0",
            "assert trap_rain_water_2d([[1,4,3,1,3,2],[3,2,1,3,2,4],[2,3,3,2,3,1]]) == 4",
            "assert trap_rain_water_2d([[3,3,3,3,3],[3,2,2,2,3],[3,2,1,2,3],[3,2,2,2,3],[3,3,3,3,3]]) == 10",
            "assert trap_rain_water_2d([[5, 5], [5, 5]]) == 0",
            "assert trap_rain_water_2d([[1, 2, 3]]) == 0",
        ],
        "reasoning": (
            "1. In 2D, water over cell `(r, c)` is limited by the MINIMUM over all paths to the grid border "
            "of the maximum height along that path (a minimax bottleneck path problem).\n"
            "2. Seed a min-heap with all outer boundary cells `(height, r, c)` and mark them visited. "
            "Repeatedly pop the lowest boundary dam `(h, r, c)` and inspect unvisited 4-neighbors `(nr, nc)`:\n"
            "   - If `height_map[nr][nc] < h`, it traps `h - height_map[nr][nc]` water and its effective water "
            "surface becomes `h`; otherwise its effective dam height is `height_map[nr][nc]`.\n"
            "   - Push `(max(h, height_map[nr][nc]), nr, nc)` into the heap.\n"
            "3. Invariant: because we always expand from the globally lowest active dam `h`, no cheaper leak "
            "path to the exterior can exist for any newly discovered neighbor.\n"
            "4. Edge cases: `< 3` rows or `< 3` cols trap 0 water immediately.\n"
            "5. Complexity: O(m * n log(m * n)) time and O(m * n) space."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def trap_rain_water_2d(height_map: List[List[int]]) -> int:\n"
            '    """Compute trapped rain water volume in a 2D height map via min-heap flood."""\n'
            "    if not height_map or len(height_map) < 3 or len(height_map[0]) < 3:\n"
            "        return 0\n"
            "    rows, cols = len(height_map), len(height_map[0])\n"
            "    visited = [[False] * cols for _ in range(rows)]\n"
            "    heap: List[Tuple[int, int, int]] = []\n\n"
            "    for r in range(rows):\n"
            "        for c in (0, cols - 1):\n"
            "            visited[r][c] = True\n"
            "            heapq.heappush(heap, (height_map[r][c], r, c))\n"
            "    for c in range(1, cols - 1):\n"
            "        for r in (0, rows - 1):\n"
            "            visited[r][c] = True\n"
            "            heapq.heappush(heap, (height_map[r][c], r, c))\n\n"
            "    water = 0\n"
            "    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))\n"
            "    while heap:\n"
            "        h, r, c = heapq.heappop(heap)\n"
            "        for dr, dc in dirs:\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc]:\n"
            "                visited[nr][nc] = True\n"
            "                nh = height_map[nr][nc]\n"
            "                if nh < h:\n"
            "                    water += h - nh\n"
            "                    heapq.heappush(heap, (h, nr, nc))\n"
            "                else:\n"
            "                    heapq.heappush(heap, (nh, nr, nc))\n"
            "    return water\n"
        ),
    },
    {
        "task_id": "algo_next_greater_circular",
        "category": "monotonic_stack",
        "difficulty": "medium",
        "title": "Next Greater Element in Circular Array",
        "prompt": (
            "Given a circular integer list `nums`, return a list `ans` of the same length where `ans[i]` "
            "is the first element strictly greater than `nums[i]` encountered while moving forward (wrapping "
            "around once), or `-1` if no strictly greater element exists."
        ),
        "entrypoint": "next_greater_circular",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["monotonic-stack", "circular-array"],
        "tests": [
            "assert next_greater_circular([]) == []",
            "assert next_greater_circular([5]) == [-1]",
            "assert next_greater_circular([1, 2, 1]) == [2, -1, 2]",
            "assert next_greater_circular([1, 2, 3, 4, 3]) == [2, 3, 4, -1, 4]",
            "assert next_greater_circular([5, 4, 3, 2, 1]) == [-1, 5, 5, 5, 5]",
            "assert next_greater_circular([-2, -1, -3]) == [-1, -1, -2]",
        ],
        "reasoning": (
            "1. Unroll the circular array virtually by looping `i` over `0 .. 2*n - 1` and indexing `idx = i % n` "
            "(without allocating a 2x copy).\n"
            "2. Maintain a decreasing monotonic stack of unresolved indices. Whenever `nums[idx] > nums[stack[-1]]`, "
            "pop `j` and set `ans[j] = nums[idx]`.\n"
            "3. Only push `idx` onto the stack during the FIRST pass (`i < n`); the second pass solely resolves "
            "remaining waiting indices by wrapping around.\n"
            "4. Edge cases: empty list, single element, negative numbers (initialize `ans` to `-1`), all equal elements.\n"
            "5. Complexity: Each index is pushed once and popped at most once -> O(n) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def next_greater_circular(nums: List[int]) -> List[int]:\n"
            '    """Return next strictly greater element for each index in a circular array."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    ans = [-1] * n\n"
            "    stack: List[int] = []\n"
            "    for i in range(2 * n):\n"
            "        idx = i % n\n"
            "        val = nums[idx]\n"
            "        while stack and nums[stack[-1]] < val:\n"
            "            ans[stack.pop()] = val\n"
            "        if i < n:\n"
            "            stack.append(idx)\n"
            "    return ans\n"
        ),
    },
    {
        "task_id": "algo_max_subarray_circular",
        "category": "arrays",
        "difficulty": "medium",
        "title": "Maximum Sum Circular Subarray (Kadane Dual)",
        "prompt": (
            "Given a non-empty circular integer list `nums` (may contain all negative numbers), return "
            "the maximum possible sum of a non-empty contiguous subarray (which may wrap around from end to start)."
        ),
        "entrypoint": "max_circular_subarray_sum",
        "reference_complexity": "O(n) time, O(1) space",
        "tags": ["kadane", "circular-array", "dp"],
        "tests": [
            "assert max_circular_subarray_sum([1, -2, 3, -2]) == 3",
            "assert max_circular_subarray_sum([5, -3, 5]) == 10",
            "assert max_circular_subarray_sum([-3, -2, -3]) == -2",
            "assert max_circular_subarray_sum([8, -1, -3, 8, -6, -9, 2, 4]) == 18",
            "assert max_circular_subarray_sum([7]) == 7",
        ],
        "reasoning": (
            "1. A maximum circular subarray falls into exactly one of two cases:\n"
            "   - Non-wrapping: standard Kadane's maximum subarray sum `max_sum`.\n"
            "   - Wrapping: equals `total_sum - min_sum` where `min_sum` is the minimum contiguous subarray sum!\n"
            "2. Crucial all-negative edge case: if every number is negative, `total_sum == min_sum`, so "
            "`total_sum - min_sum = 0` would correspond to an INVALID empty subarray! Guard this via "
            "`if max_sum < 0: return max_sum`.\n"
            "3. Compute `total_sum`, `max_sum`, and `min_sum` in a single O(n) pass with O(1) variables.\n"
            "4. Edge cases: single element, all negative, all positive, optimal wrap spanning both ends.\n"
            "5. Complexity: O(n) time and O(1) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def max_circular_subarray_sum(nums: List[int]) -> int:\n"
            '    """Return max non-empty subarray sum on a circular array in O(n) time, O(1) space."""\n'
            "    if not nums:\n"
            "        raise ValueError('nums must be non-empty')\n"
            "    total = 0\n"
            "    cur_max = max_sum = nums[0]\n"
            "    cur_min = min_sum = nums[0]\n"
            "    total = nums[0]\n"
            "    for x in nums[1:]:\n"
            "        total += x\n"
            "        cur_max = x if x > cur_max + x else cur_max + x\n"
            "        if cur_max > max_sum:\n"
            "            max_sum = cur_max\n"
            "        cur_min = x if x < cur_min + x else cur_min + x\n"
            "        if cur_min < min_sum:\n"
            "            min_sum = cur_min\n"
            "    if max_sum < 0:\n"
            "        return max_sum\n"
            "    wrap = total - min_sum\n"
            "    return max_sum if max_sum >= wrap else wrap\n"
        ),
    },
    {
        "task_id": "algo_interval_union_and_gaps",
        "category": "intervals_greedy",
        "difficulty": "medium",
        "title": "Merge Closed Intervals & Compute Uncovered Gaps",
        "prompt": (
            "Given a list of closed intervals `[(start, end), ...]` (`start <= end`), return "
            "`(merged, gaps)` where `merged` is the minimal sorted list of disjoint merged intervals "
            "and `gaps` is the list of strictly open gaps `(prev_end, next_start)` between consecutive merged intervals."
        ),
        "entrypoint": "merge_intervals_and_gaps",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["intervals", "sorting", "merging"],
        "tests": [
            "assert merge_intervals_and_gaps([]) == ([], [])",
            "assert merge_intervals_and_gaps([(1, 3), (2, 6), (8, 10), (15, 18)]) == ([(1, 6), (8, 10), (15, 18)], [(6, 8), (10, 15)])",
            "assert merge_intervals_and_gaps([(1, 4), (4, 5)]) == ([(1, 5)], [])",
            "assert merge_intervals_and_gaps([(5, 10), (1, 2), (2, 5)]) == ([(1, 10)], [])",
            "assert merge_intervals_and_gaps([(3, 3), (1, 1)]) == ([(1, 1), (3, 3)], [(1, 3)])",
        ],
        "reasoning": (
            "1. Sort intervals lexicographically by `(start, end)`.\n"
            "2. Sweep once maintaining `merged`: if the incoming `(s, e)` satisfies `s <= merged[-1][1]`, extend "
            "the current interval's right endpoint to `max(merged[-1][1], e)`; otherwise emit the uncovered gap "
            "`(merged[-1][1], s)` and start a new merged interval `(s, e)`.\n"
            "3. Invariant: `merged` stays strictly disjoint and sorted, so every gap `(a_end, b_start)` satisfies `a_end < b_start`.\n"
            "4. Edge cases: empty list, single point intervals `(x, x)`, touching closed intervals `(1, 4)` + `(4, 5)` merge with no gap.\n"
            "5. Complexity: O(n log n) time for sorting, O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def merge_intervals_and_gaps(\n"
            "    intervals: List[Tuple[int, int]],\n"
            ") -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:\n"
            '    """Merge overlapping/touching closed intervals and return disjoint intervals + gaps."""\n'
            "    if not intervals:\n"
            "        return ([], [])\n"
            "    ordered = sorted(intervals)\n"
            "    merged: List[Tuple[int, int]] = [ordered[0]]\n"
            "    gaps: List[Tuple[int, int]] = []\n"
            "    for s, e in ordered[1:]:\n"
            "        prev_s, prev_e = merged[-1]\n"
            "        if s <= prev_e:\n"
            "            if e > prev_e:\n"
            "                merged[-1] = (prev_s, e)\n"
            "        else:\n"
            "            gaps.append((prev_e, s))\n"
            "            merged.append((s, e))\n"
            "    return (merged, gaps)\n"
        ),
    },
    {
        "task_id": "ds_trie_max_xor_pair",
        "category": "data_structures",
        "difficulty": "hard",
        "title": "Maximum XOR of Any Two Numbers via Bitwise Trie",
        "prompt": (
            "Given a non-empty list of non-negative integers `nums` (`0 <= x < 2**31`), return the maximum "
            "value of `nums[i] ^ nums[j]` over all `0 <= i, j < len(nums)` in O(n * 31) time."
        ),
        "entrypoint": "max_xor_pair",
        "reference_complexity": "O(n * B) time, O(n * B) space where B = max bit width",
        "tags": ["bitwise-trie", "xor", "greedy"],
        "tests": [
            "assert max_xor_pair([0]) == 0",
            "assert max_xor_pair([3, 10, 5, 25, 2, 8]) == 28",
            "assert max_xor_pair([14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70]) == 127",
            "assert max_xor_pair([8, 8, 8]) == 0",
            "assert max_xor_pair([1, 2**30]) == (2**30) | 1",
        ],
        "reasoning": (
            "1. Rather than checking all O(n^2) pairs, we maximize the result bit-by-bit from the most "
            "significant bit `B - 1` down to `0` using either a bitwise Trie or greedy prefix hash sets.\n"
            "2. Bitwise Trie approach (explicit tree structure): store binary paths `[left_0, right_1]` in flat "
            "integer arrays for speed. To query the best partner for `x`, at each bit `b` greedily take the "
            "opposite branch `1 - bit` whenever present (adding `1 << b` to the XOR), else take `bit`.\n"
            "3. Determine `max_bit = max(nums).bit_length()` dynamically so small inputs run in even fewer steps.\n"
            "4. Edge cases: single element (`x ^ x = 0`), all zeros, large 30-bit values.\n"
            "5. Complexity: O(n * max_bit) time and O(n * max_bit) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def max_xor_pair(nums: List[int]) -> int:\n"
            '    """Return maximum pairwise XOR in nums using a flat-array bitwise trie."""\n'
            "    if len(nums) <= 1:\n"
            "        return 0\n"
            "    max_val = max(nums)\n"
            "    if max_val == 0:\n"
            "        return 0\n"
            "    bits = max_val.bit_length()\n"
            "    left = [-1]\n"
            "    right = [-1]\n\n"
            "    def insert(x: int) -> None:\n"
            "        node = 0\n"
            "        for b in range(bits - 1, -1, -1):\n"
            "            if (x >> b) & 1:\n"
            "                nxt = right[node]\n"
            "                if nxt == -1:\n"
            "                    nxt = len(left)\n"
            "                    right[node] = nxt\n"
            "                    left.append(-1)\n"
            "                    right.append(-1)\n"
            "                node = nxt\n"
            "            else:\n"
            "                nxt = left[node]\n"
            "                if nxt == -1:\n"
            "                    nxt = len(left)\n"
            "                    left[node] = nxt\n"
            "                    left.append(-1)\n"
            "                    right.append(-1)\n"
            "                node = nxt\n\n"
            "    def best_xor(x: int) -> int:\n"
            "        node = 0\n"
            "        acc = 0\n"
            "        for b in range(bits - 1, -1, -1):\n"
            "            bit = (x >> b) & 1\n"
            "            want = left[node] if bit == 1 else right[node]\n"
            "            if want != -1:\n"
            "                acc |= 1 << b\n"
            "                node = want\n"
            "            else:\n"
            "                node = right[node] if bit == 1 else left[node]\n"
            "        return acc\n\n"
            "    best = 0\n"
            "    insert(nums[0])\n"
            "    for x in nums[1:]:\n"
            "        cand = best_xor(x)\n"
            "        if cand > best:\n"
            "            best = cand\n"
            "        insert(x)\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "algo_shortest_subarray_sum_at_least_k",
        "category": "monotonic_queue",
        "difficulty": "hard",
        "title": "Shortest Subarray with Sum at Least K (Negative Numbers Allowed)",
        "prompt": (
            "Given an integer list `nums` (which MAY contain negative numbers) and a positive integer `k`, "
            "return the length of the shortest non-empty contiguous subarray with sum `>= k`, or `-1` if none exists."
        ),
        "entrypoint": "shortest_subarray_at_least_k",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["monotonic-queue", "prefix-sum", "deque"],
        "tests": [
            "assert shortest_subarray_at_least_k([1], 1) == 1",
            "assert shortest_subarray_at_least_k([1, 2], 4) == -1",
            "assert shortest_subarray_at_least_k([2, -1, 2], 3) == 3",
            "assert shortest_subarray_at_least_k([84, -37, 32, 40, 95], 167) == 3",
            "assert shortest_subarray_at_least_k([-5, 10, -2, 4], 12) == 3",
            "assert shortest_subarray_at_least_k([], 1) == -1",
        ],
        "reasoning": (
            "1. Ordinary two-pointer sliding window fails with negative numbers because shrinking the window "
            "can increase the sum! Transform into prefix sums `P[0..n]`; we want minimum `j - i` (`i < j`) "
            "such that `P[j] - P[i] >= k`.\n"
            "2. Maintain an INCREASING monotonic deque of candidate start indices `i`:\n"
            "   - Back pop: if `P[j] <= P[dq[-1]]`, then `dq[-1]` is strictly dominated by `j` (larger/equal "
            "prefix AND earlier index), so `dq[-1]` can never beat `j` as a future left endpoint -> pop it!\n"
            "   - Front pop: while `P[j] - P[dq[0]] >= k`, update `best = min(best, j - dq[0])` and pop `dq[0]` "
            "(any later `j' > j` paired with `dq[0]` would only yield a longer subarray!).\n"
            "3. Edge cases: empty list, single element `>= k`, all negative numbers -> `-1`.\n"
            "4. Complexity: Every prefix index enters and leaves the deque at most once -> O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List\n\n\n"
            "def shortest_subarray_at_least_k(nums: List[int], k: int) -> int:\n"
            '    """Return shortest non-empty subarray length with sum >= k (handles negatives)."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return -1\n"
            "    prefix = [0] * (n + 1)\n"
            "    for i, x in enumerate(nums):\n"
            "        prefix[i + 1] = prefix[i] + x\n\n"
            "    dq: Deque[int] = deque()\n"
            "    best = n + 1\n"
            "    for j, pj in enumerate(prefix):\n"
            "        while dq and pj - prefix[dq[0]] >= k:\n"
            "            cand = j - dq.popleft()\n"
            "            if cand < best:\n"
            "                best = cand\n"
            "        while dq and prefix[dq[-1]] >= pj:\n"
            "            dq.pop()\n"
            "        dq.append(j)\n"
            "    return -1 if best > n else best\n"
        ),
    },
    {
        "task_id": "algo_kth_largest_quickselect",
        "category": "arrays",
        "difficulty": "medium",
        "title": "Linear-Expected Kth Largest Element via 3-Way Quickselect",
        "prompt": (
            "Given a non-empty list of integers `nums` and `1 <= k <= len(nums)`, return the `k`-th largest "
            "element (1-indexed, e.g., `k=1` is the maximum) without sorting the full array and without "
            "mutating `nums`, handling heavy duplicate inputs in O(n) expected time."
        ),
        "entrypoint": "kth_largest",
        "reference_complexity": "O(n) expected time (Dutch National Flag 3-way partition), O(n) copy space",
        "tags": ["quickselect", "3-way-partition", "selection"],
        "tests": [
            "assert kth_largest([3, 2, 1, 5, 6, 4], 2) == 5",
            "assert kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4) == 4",
            "assert kth_largest([7] * 500, 250) == 7",
            "a = [9, -1, 4, 0]; assert kth_largest(a, 1) == 9 and kth_largest(a, 4) == -1 and a == [9, -1, 4, 0]",
        ],
        "reasoning": (
            "1. Standard 2-way Quickselect degrades to O(n^2) when all elements are equal! Using Dutch National "
            "Flag 3-way partitioning (`< pivot`, `== pivot`, `> pivot`) collapses all duplicate pivot elements "
            "in a single O(n) scan.\n"
            "2. Convert 1-indexed `k`-th largest to 0-indexed `target = len(nums) - k`-th smallest.\n"
            "3. Choose a deterministic pseudo-random pivot from `[lo, hi]` using `random.Random(1337)` to avoid "
            "adversarial sorted-input worst cases.\n"
            "4. If `target` lands inside `[lt, gt]` (the equal-to-pivot band), return `pivot` immediately!\n"
            "5. Edge cases: all identical elements (`[7]*500` finishes in 1 pass!), negative numbers, `k=1` or `k=n`.\n"
            "6. Complexity: O(n) expected time, O(n) copy space (input untouched)."
        ),
        "code": (
            "import random\n"
            "from typing import List\n\n\n"
            "def kth_largest(nums: List[int], k: int) -> int:\n"
            '    """Return 1-indexed kth largest element via 3-way Quickselect."""\n'
            "    if not nums or k < 1 or k > len(nums):\n"
            "        raise ValueError('Invalid k for input list')\n"
            "    arr = list(nums)\n"
            "    target = len(arr) - k\n"
            "    rng = random.Random(1337)\n"
            "    lo, hi = 0, len(arr) - 1\n\n"
            "    while lo <= hi:\n"
            "        pivot = arr[rng.randint(lo, hi)]\n"
            "        lt, i, gt = lo, lo, hi\n"
            "        while i <= gt:\n"
            "            if arr[i] < pivot:\n"
            "                arr[lt], arr[i] = arr[i], arr[lt]\n"
            "                lt += 1\n"
            "                i += 1\n"
            "            elif arr[i] > pivot:\n"
            "                arr[i], arr[gt] = arr[gt], arr[i]\n"
            "                gt -= 1\n"
            "            else:\n"
            "                i += 1\n"
            "        if target < lt:\n"
            "            hi = lt - 1\n"
            "        elif target > gt:\n"
            "            lo = gt + 1\n"
            "        else:\n"
            "            return pivot\n"
            "    return arr[target]\n"
        ),
    },
    {
        "task_id": "string_min_rotation_booth",
        "category": "strings",
        "difficulty": "hard",
        "title": "Lexicographically Minimal String Rotation (Duval / Booth O(n))",
        "prompt": (
            "Given a string `s`, return the 0-based starting index of its lexicographically smallest "
            "cyclic rotation in linear O(n) time (returning the smallest index on ties, or `0` if empty)."
        ),
        "entrypoint": "min_cyclic_rotation_index",
        "reference_complexity": "O(n) time, O(1) extra space (two-pointer minimal representation)",
        "tags": ["string", "minimal-representation", "two-pointers"],
        "tests": [
            "assert min_cyclic_rotation_index('') == 0",
            "assert min_cyclic_rotation_index('a') == 0",
            "assert min_cyclic_rotation_index('bbaaccaadd') == 2",
            "assert min_cyclic_rotation_index('cab') == 1",
            "assert min_cyclic_rotation_index('abab') == 0",
            "assert min_cyclic_rotation_index('zzzzza') == 5",
        ],
        "reasoning": (
            "1. Comparing all `n` rotations naively takes O(n^2). The two-pointer minimal representation "
            "algorithm compares two candidate starts `i = 0, j = 1` with match offset `k = 0`.\n"
            "2. Key skipping invariant: if `s[(i+k)%n] == s[(j+k)%n]`, increment `k`. When they differ:\n"
            "   - If `s[(i+k)%n] > s[(j+k)%n]`, then EVERY rotation starting in `[i .. i+k]` is strictly "
            "worse than its corresponding shift in `[j .. j+k]`, so jump `i += k + 1`!\n"
            "   - Symmetrically if `<`, jump `j += k + 1`.\n"
            "   - If `i == j`, bump `j += 1`; reset `k = 0`.\n"
            "3. Termination: once `i >= n` or `j >= n` or `k >= n`, `min(i, j)` is the exact smallest index of "
            "the lexicographically minimal rotation!\n"
            "4. Edge cases: empty string, periodic strings like `'abab'`, single character.\n"
            "5. Complexity: `i + j + k` advances at most `3n` steps -> O(n) time and O(1) space."
        ),
        "code": (
            "def min_cyclic_rotation_index(s: str) -> int:\n"
            '    """Return smallest starting index of the lexicographically minimal rotation in O(n)."""\n'
            "    n = len(s)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    i, j, k = 0, 1, 0\n"
            "    while i < n and j < n and k < n:\n"
            "        a = s[(i + k) % n]\n"
            "        b = s[(j + k) % n]\n"
            "        if a == b:\n"
            "            k += 1\n"
            "        else:\n"
            "            if a > b:\n"
            "                i += k + 1\n"
            "            else:\n"
            "                j += k + 1\n"
            "            if i == j:\n"
            "                j += 1\n"
            "            k = 0\n"
            "    return i if i < j else j\n"
        ),
    },
    {
        "task_id": "geom_rect_union_area",
        "category": "geometry",
        "difficulty": "hard",
        "title": "Total Union Area of Axis-Aligned Rectangles (Coordinate Compression Sweep)",
        "prompt": (
            "Given a list of axis-aligned rectangles `(x1, y1, x2, y2)` with `x1 < x2` and `y1 < y2`, "
            "return the exact total area covered by their union (without double-counting overlaps)."
        ),
        "entrypoint": "rectangle_union_area",
        "reference_complexity": "O(n^2) sweep or O(n log n) with segment tree, exact integer arithmetic",
        "tags": ["geometry", "sweep-line", "coordinate-compression"],
        "tests": [
            "assert rectangle_union_area([]) == 0",
            "assert rectangle_union_area([(0, 0, 2, 2), (1, 0, 2, 3), (1, 0, 3, 1)]) == 6",
            "assert rectangle_union_area([(0, 0, 10, 10), (0, 0, 10, 10)]) == 100",
            "assert rectangle_union_area([(-2, -2, 2, 2), (0, 0, 4, 4)]) == 28",
            "assert rectangle_union_area([(0, 0, 1, 1), (2, 2, 3, 3)]) == 2",
        ],
        "reasoning": (
            "1. Sweep a vertical line across sorted x-events: `(x1, +1, y1, y2)` and `(x2, -1, y1, y2)`.\n"
            "2. Compress all unique y-coordinates into elementary segments `[ys[i], ys[i+1]]` and maintain "
            "a segment tree tracking `cover_count[node]` and `covered_len[node]`:\n"
            "   - If `cover_count[node] > 0`, `covered_len[node] = ys[r + 1] - ys[l]`.\n"
            "   - Else if leaf (`l == r`), `covered_len[node] = 0`; else `covered_len[left] + covered_len[right]`.\n"
            "   Notice no lazy push-down is ever needed because add/remove events are strictly matched!\n"
            "3. Between consecutive event x-positions `prev_x` and `x`, add `covered_y * (x - prev_x)` to total area.\n"
            "4. Edge cases: empty list, identical duplicates, negative coordinates, disjoint rectangles.\n"
            "5. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "from typing import Dict, List, Tuple\n\n\n"
            "def rectangle_union_area(rects: List[Tuple[int, int, int, int]]) -> int:\n"
            '    """Compute exact union area of axis-aligned rectangles in O(n log n) time."""\n'
            "    if not rects:\n"
            "        return 0\n"
            "    ys = sorted({y for _x1, y1, _x2, y2 in rects for y in (y1, y2)})\n"
            "    if len(ys) < 2:\n"
            "        return 0\n"
            "    y_idx: Dict[int, int] = {y: i for i, y in enumerate(ys)}\n"
            "    m = len(ys) - 1\n"
            "    count = [0] * (4 * m)\n"
            "    length = [0] * (4 * m)\n\n"
            "    def update(node: int, l: int, r: int, ql: int, qr: int, delta: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            count[node] += delta\n"
            "        else:\n"
            "            mid = (l + r) // 2\n"
            "            if ql <= mid:\n"
            "                update(node * 2, l, mid, ql, qr, delta)\n"
            "            if qr > mid:\n"
            "                update(node * 2 + 1, mid + 1, r, ql, qr, delta)\n"
            "        if count[node] > 0:\n"
            "            length[node] = ys[r + 1] - ys[l]\n"
            "        elif l == r:\n"
            "            length[node] = 0\n"
            "        else:\n"
            "            length[node] = length[node * 2] + length[node * 2 + 1]\n\n"
            "    events: List[Tuple[int, int, int, int]] = []\n"
            "    for x1, y1, x2, y2 in rects:\n"
            "        if x1 < x2 and y1 < y2:\n"
            "            events.append((x1, 1, y_idx[y1], y_idx[y2] - 1))\n"
            "            events.append((x2, -1, y_idx[y1], y_idx[y2] - 1))\n"
            "    events.sort()\n\n"
            "    area = 0\n"
            "    prev_x = events[0][0]\n"
            "    for x, delta, yl, yr in events:\n"
            "        if x > prev_x:\n"
            "            area += length[1] * (x - prev_x)\n"
            "            prev_x = x\n"
            "        update(1, 0, m - 1, yl, yr, delta)\n"
            "    return area\n"
        ),
    },
    {
        "task_id": "algo_longest_subarray_abs_diff",
        "category": "monotonic_queue",
        "difficulty": "medium",
        "title": "Longest Subarray with Max-Min Difference <= Limit",
        "prompt": (
            "Given an integer list `nums` and a non-negative integer `limit`, return the length of the "
            "longest contiguous subarray where `max(subarray) - min(subarray) <= limit`."
        ),
        "entrypoint": "longest_bounded_diff_subarray",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["monotonic-queue", "sliding-window", "deque"],
        "tests": [
            "assert longest_bounded_diff_subarray([], 5) == 0",
            "assert longest_bounded_diff_subarray([8, 2, 4, 7], 4) == 2",
            "assert longest_bounded_diff_subarray([10, 1, 2, 4, 7, 2], 5) == 4",
            "assert longest_bounded_diff_subarray([4, 2, 2, 2, 4, 4, 2, 2], 0) == 3",
            "assert longest_bounded_diff_subarray([5], 0) == 1",
        ],
        "reasoning": (
            "1. Maintain two monotonic deques over the current sliding window `[left, right]`:\n"
            "   - `max_dq`: decreasing deque whose front holds the window maximum.\n"
            "   - `min_dq`: increasing deque whose front holds the window minimum.\n"
            "2. As `right` advances, push `right` onto both deques (evicting dominated elements from the back). "
            "While `nums[max_dq[0]] - nums[min_dq[0]] > limit`, increment `left` and pop expired indices `< left` "
            "from the front of either deque.\n"
            "3. Track `best = max(best, right - left + 1)`.\n"
            "4. Edge cases: empty list -> 0, `limit == 0` (longest run of equal values), single element.\n"
            "5. Complexity: Every index enters and exits each deque at most once -> O(n) time and O(n) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List\n\n\n"
            "def longest_bounded_diff_subarray(nums: List[int], limit: int) -> int:\n"
            '    """Return max subarray length with max - min <= limit in O(n) via dual deques."""\n'
            "    if not nums:\n"
            "        return 0\n"
            "    max_dq: Deque[int] = deque()\n"
            "    min_dq: Deque[int] = deque()\n"
            "    left = 0\n"
            "    best = 0\n"
            "    for right, val in enumerate(nums):\n"
            "        while max_dq and nums[max_dq[-1]] <= val:\n"
            "            max_dq.pop()\n"
            "        max_dq.append(right)\n"
            "        while min_dq and nums[min_dq[-1]] >= val:\n"
            "            min_dq.pop()\n"
            "        min_dq.append(right)\n\n"
            "        while nums[max_dq[0]] - nums[min_dq[0]] > limit:\n"
            "            left += 1\n"
            "            if max_dq[0] < left:\n"
            "                max_dq.popleft()\n"
            "            if min_dq[0] < left:\n"
            "                min_dq.popleft()\n"
            "        cur = right - left + 1\n"
            "        if cur > best:\n"
            "            best = cur\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "algo_binary_search_kth_pair_diff",
        "category": "binary_search",
        "difficulty": "hard",
        "title": "K-th Smallest Pair Distance (Binary Search + Two Pointers)",
        "prompt": (
            "Given a list of integers `nums` (`len >= 2`) and `1 <= k <= n*(n-1)//2`, return the `k`-th "
            "smallest absolute difference `|nums[i] - nums[j]|` across all pairs `i < j`."
        ),
        "entrypoint": "kth_smallest_pair_distance",
        "reference_complexity": "O(n log n + n log(max - min)) time, O(n) space",
        "tags": ["binary-search-on-answer", "two-pointers", "sorting"],
        "tests": [
            "assert kth_smallest_pair_distance([1, 3, 1], 1) == 0",
            "assert kth_smallest_pair_distance([1, 3, 1], 2) == 2",
            "assert kth_smallest_pair_distance([1, 6, 1], 3) == 5",
            "assert kth_smallest_pair_distance([1, 2, 3, 4], 4) == 2",
            "assert kth_smallest_pair_distance([10, 10, 10], 3) == 0",
        ],
        "reasoning": (
            "1. Generating all `n*(n-1)//2` pairs is O(n^2). Sort `nums` first so pair distances only depend on "
            "index gaps in the sorted array.\n"
            "2. Define `count_pairs_le(dist)`: count pairs `(i < j)` with `arr[j] - arr[i] <= dist`. Because "
            "`arr` is sorted, a monotone two-pointer scan advances `left` while `arr[right] - arr[left] > dist` "
            "and adds `right - left` in strict O(n) time!\n"
            "3. Binary search `dist` in `[0, arr[-1] - arr[0]]` for the smallest `d` with `count_pairs_le(d) >= k`.\n"
            "4. Edge cases: duplicate values yielding distance 0, `k = 1`, `k = n*(n-1)//2`.\n"
            "5. Complexity: O(n log n + n log(range)) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def kth_smallest_pair_distance(nums: List[int], k: int) -> int:\n"
            '    """Return the 1-indexed kth smallest pairwise absolute difference."""\n'
            "    arr = sorted(nums)\n"
            "    n = len(arr)\n"
            "    lo, hi = 0, arr[-1] - arr[0]\n\n"
            "    def count_le(dist: int) -> int:\n"
            "        total = 0\n"
            "        left = 0\n"
            "        for right in range(n):\n"
            "            while arr[right] - arr[left] > dist:\n"
            "                left += 1\n"
            "            total += right - left\n"
            "        return total\n\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if count_le(mid) >= k:\n"
            "            hi = mid\n"
            "        else:\n"
            "            lo = mid + 1\n"
            "    return lo\n"
        ),
    },
]
