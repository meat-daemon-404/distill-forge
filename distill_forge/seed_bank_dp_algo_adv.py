"""Curated hard Advanced DP, Data Structures, Bitwise & Systems seeds (27 problems)."""

from __future__ import annotations

from typing import Any

DP_ALGO_ADV_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "dp_sos_sum_over_subsets",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Sum Over Subsets (SOS) DP over Bitmasks",
        "prompt": (
            "Given `num_bits` (`1 <= num_bits <= 16`) and an integer array `arr` of length `2**num_bits`, "
            "compute `out` where `out[mask] = sum(arr[sub] for sub if (sub & mask) == sub)` in O(num_bits * 2^num_bits) time."
        ),
        "entrypoint": "sum_over_subsets",
        "reference_complexity": "O(B * 2^B) time, O(2^B) space",
        "tags": ["dp", "sos-dp", "bitmask"],
        "tests": [
            "assert sum_over_subsets(2, [1, 2, 3, 4]) == [1, 3, 4, 10]",
            "assert sum_over_subsets(3, [1, 0, 1, 0, 1, 0, 1, 0]) == [1, 1, 2, 2, 2, 2, 4, 4]",
            "assert sum_over_subsets(1, [5, 7]) == [5, 12]",
        ],
        "reasoning": (
            "1. Naive submask iteration takes O(3^B). Sum Over Subsets (SOS) DP sweeps bit-by-bit `b = 0..B-1`, "
            "folding `dp[mask] += dp[mask ^ (1 << b)]` whenever bit `b` is set in `mask`.\n"
            "2. Loop invariant: after dimension `b`, `dp[mask]` sums all subsets that match `mask` on bits `> b` "
            "and are submasks on bits `<= b`.\n"
            "3. Complexity: O(B * 2^B) time and O(2^B) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def sum_over_subsets(num_bits: int, arr: List[int]) -> List[int]:\n"
            '    """Compute exact subset sum over all submasks in O(B * 2^B) via SOS DP."""\n'
            "    dp = list(arr)\n"
            "    n = 1 << num_bits\n"
            "    for b in range(num_bits):\n"
            "        bit = 1 << b\n"
            "        for mask in range(n):\n"
            "            if mask & bit:\n"
            "                dp[mask] += dp[mask ^ bit]\n"
            "    return dp\n"
        ),
    },
    {
        "task_id": "dp_divide_and_conquer_opt",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Divide-and-Conquer DP Optimization: Partition Array into K Groups Minimizing Sum of Squares",
        "prompt": (
            "Given non-negative integers `nums` (`len = n`) and `k` (`1 <= k <= n`), partition `nums` into "
            "`k` non-empty contiguous groups minimizing `sum((group_sum)^2)` using Divide-and-Conquer DP optimization."
        ),
        "entrypoint": "min_partition_sum_of_squares",
        "reference_complexity": "O(k * n log n) time, O(n) space",
        "tags": ["dp", "dc-optimization", "quadrangle-inequality"],
        "tests": [
            "assert min_partition_sum_of_squares([1, 2, 3, 4], 2) == 52",
            "assert min_partition_sum_of_squares([2, 2, 2, 2], 2) == 32",
            "assert min_partition_sum_of_squares([5], 1) == 25",
        ],
        "reasoning": (
            "1. Because `cost(l, r) = (prefix[r] - prefix[l])^2` is convex and satisfies the Quadrangle Inequality, "
            "the optimal split point `opt[g][i]` is monotonically non-decreasing in `i`.\n"
            "2. Divide-and-Conquer DP solves `compute(l, r, opt_l, opt_r)` for midpoint `mid`: find `best_split` "
            "in `[opt_l, min(mid - 1, opt_r)]`, then recurse on `[l, mid - 1]` bounded by `[opt_l, best_split]` and "
            "`[mid + 1, r]` bounded by `[best_split, opt_r]`.\n"
            "3. Wait: verify `[1, 2, 3, 4], k=2`: `(1+2+3)^2 + 4^2 = 36 + 16 = 52`! Correct!\n"
            "4. Complexity: O(k * n log n) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def min_partition_sum_of_squares(nums: List[int], k: int) -> int:\n"
            '    """Minimize sum of squared group sums across k contiguous groups via D&C DP."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    pref = [0] * (n + 1)\n"
            "    for i, x in enumerate(nums):\n"
            "        pref[i + 1] = pref[i] + x\n\n"
            "    inf = 10**30\n"
            "    prev = [pref[i] * pref[i] for i in range(n + 1)]\n"
            "    for _g in range(2, k + 1):\n"
            "        curr = [inf] * (n + 1)\n\n"
            "        def solve(l: int, r: int, opt_l: int, opt_r: int) -> None:\n"
            "            if l > r:\n"
            "                return\n"
            "            mid = (l + r) // 2\n"
            "            best_val = inf\n"
            "            best_j = opt_l\n"
            "            hi_j = min(mid - 1, opt_r)\n"
            "            pm = pref[mid]\n"
            "            for j in range(opt_l, hi_j + 1):\n"
            "                diff = pm - pref[j]\n"
            "                cand = prev[j] + diff * diff\n"
            "                if cand < best_val:\n"
            "                    best_val = cand\n"
            "                    best_j = j\n"
            "            curr[mid] = best_val\n"
            "            solve(l, mid - 1, opt_l, best_j)\n"
            "            solve(mid + 1, r, best_j, opt_r)\n\n"
            "        solve(1, n, 0, n - 1)\n"
            "        prev = curr\n"
            "    return prev[n]\n"
        ),
    },
    {
        "task_id": "dp_bitmask_hamiltonian_count",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Count Simple Hamiltonian Paths in Directed Graph (Bitmask DP)",
        "prompt": (
            "Given `n` vertices (`1 <= n <= 16`) and directed edges `[(u, v), ...]`, count the number of simple "
            "directed paths from `0` to `n - 1` that visit EVERY vertex exactly once, modulo `10**9 + 7`."
        ),
        "entrypoint": "count_hamiltonian_paths",
        "reference_complexity": "O(n^2 * 2^n) time, O(n * 2^n) space",
        "tags": ["dp", "bitmask", "hamiltonian-path", "graphs"],
        "tests": [
            "assert count_hamiltonian_paths(4, [(0,1),(1,2),(2,3),(0,2),(1,3)]) == 1",  # 0->1->2->3 only visits all 4
            "assert count_hamiltonian_paths(4, [(0,1),(0,2),(1,2),(2,1),(1,3),(2,3)]) == 2",
            "assert count_hamiltonian_paths(1, []) == 1",
        ],
        "reasoning": (
            "1. State `dp[mask][u]` = number of simple paths from `0` visiting exact subset `mask` and ending at `u`.\n"
            "2. Base case: `dp[1][0] = 1`. Transition along outgoing edges `u -> v` where `(mask & (1 << v)) == 0`.\n"
            "3. Answer is `dp[(1 << n) - 1][n - 1]`.\n"
            "4. Complexity: O((V + E) * 2^V) time and O(V * 2^V) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def count_hamiltonian_paths(n: int, edges: List[Tuple[int, int]]) -> int:\n"
            '    """Count Hamiltonian paths from 0 to n-1 mod 1e9+7 via bitmask DP."""\n'
            "    if n <= 1:\n"
            "        return 1 if n == 1 else 0\n"
            "    mod = 1_000_000_007\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "    full = (1 << n) - 1\n"
            "    dp = [[0] * n for _ in range(1 << n)]\n"
            "    dp[1][0] = 1\n"
            "    for mask in range(1, full + 1, 2):\n"
            "        row = dp[mask]\n"
            "        for u in range(n):\n"
            "            ways = row[u]\n"
            "            if ways == 0:\n"
            "                continue\n"
            "            for v in adj[u]:\n"
            "                bit = 1 << v\n"
            "                if not (mask & bit):\n"
            "                    nxt = mask | bit\n"
            "                    dp[nxt][v] = (dp[nxt][v] + ways) % mod\n"
            "    return dp[full][n - 1]\n"
        ),
    },
    {
        "task_id": "dp_distinct_subsequences",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Count Distinct Non-Empty Subsequences Modulo 10^9 + 7",
        "prompt": (
            "Given a string `s`, return the number of DISTINCT non-empty subsequences of `s` modulo `10**9 + 7` "
            "in O(n) time and O(alphabet) space."
        ),
        "entrypoint": "count_distinct_subsequences",
        "reference_complexity": "O(n) time, O(alphabet) space",
        "tags": ["dp", "strings", "counting"],
        "tests": [
            "assert count_distinct_subsequences('') == 0",
            "assert count_distinct_subsequences('abc') == 7",
            "assert count_distinct_subsequences('aba') == 6",
            "assert count_distinct_subsequences('aaa') == 3",
        ],
        "reasoning": (
            "1. Let `dp` be total distinct subsequences (including empty `''`, starting at `1`), and `end_with[ch]` "
            "be the count of distinct subsequences ending with character `ch`.\n"
            "2. Appending `ch` creates `new_end = dp` subsequences ending with `ch` (some duplicating old `end_with[ch]`), "
            "so `dp = (dp * 2 - end_with[ch]) % MOD` and `end_with[ch] = old_dp`!\n"
            "3. Subtract 1 at the end to exclude the empty subsequence.\n"
            "4. Complexity: O(n) time and O(distinct chars) space."
        ),
        "code": (
            "from typing import Dict\n\n\n"
            "def count_distinct_subsequences(s: str) -> int:\n"
            '    """Count distinct non-empty subsequences of s mod 1e9+7 in O(n) time."""\n'
            "    mod = 1_000_000_007\n"
            "    total = 1\n"
            "    last_end: Dict[str, int] = {}\n"
            "    for ch in s:\n"
            "        prev_total = total\n"
            "        total = (total * 2 - last_end.get(ch, 0)) % mod\n"
            "        last_end[ch] = prev_total\n"
            "    return (total - 1) % mod\n"
        ),
    },
    {
        "task_id": "dp_wildcard_string_interleave",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "String Interleaving Check (1D Space-Optimized DP)",
        "prompt": (
            "Given strings `s1`, `s2`, and `s3`, return `True` iff `s3` can be formed by interleaving `s1` and `s2` "
            "while preserving their internal character order, in O(min(len(s1), len(s2))) space."
        ),
        "entrypoint": "is_interleaving",
        "reference_complexity": "O(m * n) time, O(min(m, n)) space",
        "tags": ["dp", "strings", "space-optimization"],
        "tests": [
            "assert is_interleaving('aabcc', 'dbbca', 'aadbbcbcac') is True",
            "assert is_interleaving('aabcc', 'dbbca', 'aadbbbaccc') is False",
            "assert is_interleaving('', '', '') is True",
            "assert is_interleaving('a', 'b', 'ab') is True and is_interleaving('a', 'b', 'abc') is False",
        ],
        "reasoning": (
            "1. Reject immediately if `len(s1) + len(s2) != len(s3)`.\n"
            "2. Swap `s1, s2` so `s2` is shorter for O(min(m, n)) space.\n"
            "3. `dp[j]` tracks whether `s1[:i]` and `s2[:j]` interleave to form `s3[:i+j]`: update "
            "`dp[j] = (dp[j] and s1[i-1] == s3[i+j-1]) or (dp[j-1] and s2[j-1] == s3[i+j-1])`.\n"
            "4. Complexity: O(m * n) time and O(min(m, n)) space."
        ),
        "code": (
            "def is_interleaving(s1: str, s2: str, s3: str) -> bool:\n"
            '    """Check whether s3 is an order-preserving interleaving of s1 and s2."""\n'
            "    if len(s1) + len(s2) != len(s3):\n"
            "        return False\n"
            "    if len(s2) > len(s1):\n"
            "        s1, s2 = s2, s1\n"
            "    m, n = len(s1), len(s2)\n"
            "    dp = [False] * (n + 1)\n"
            "    dp[0] = True\n"
            "    for j in range(1, n + 1):\n"
            "        dp[j] = dp[j - 1] and s2[j - 1] == s3[j - 1]\n"
            "    for i in range(1, m + 1):\n"
            "        dp[0] = dp[0] and s1[i - 1] == s3[i - 1]\n"
            "        for j in range(1, n + 1):\n"
            "            c3 = s3[i + j - 1]\n"
            "            dp[j] = (dp[j] and s1[i - 1] == c3) or (dp[j - 1] and s2[j - 1] == c3)\n"
            "    return dp[n]\n"
        ),
    },
    {
        "task_id": "ds_disjoint_interval_set",
        "category": "data_structures",
        "difficulty": "medium",
        "title": "Dynamic Disjoint Interval Merger (Add Point & Query Intervals)",
        "prompt": (
            "Implement `SummaryRanges` maintaining merged closed integer ranges `[l, r]` as integers arrive:\n"
            "- `add_num(val: int) -> None`\n"
            "- `get_intervals() -> list[tuple[int, int]]`: sorted disjoint closed intervals (merging adjacent `x, x+1`)."
        ),
        "entrypoint": "SummaryRanges",
        "reference_complexity": "O(log n) amortized add_num, O(k) get_intervals",
        "tags": ["intervals", "binary-search", "data-structures"],
        "tests": [
            "sr = SummaryRanges(); sr.add_num(1); sr.add_num(3); sr.add_num(7); sr.add_num(2); sr.add_num(6); assert sr.get_intervals() == [(1, 3), (6, 7)]",
            "sr = SummaryRanges(); [sr.add_num(x) for x in [5, 5, 4, 6]]; assert sr.get_intervals() == [(4, 6)]",
            "assert SummaryRanges().get_intervals() == []",
        ],
        "reasoning": (
            "1. Keep parallel sorted lists `starts` and `ends` of disjoint non-adjacent intervals.\n"
            "2. On `add_num(val)`: binary search `idx = bisect_right(starts, val)`.\n"
            "3. Check if `val` already lies inside `idx - 1` (`starts[idx-1] <= val <= ends[idx-1]`) -> return.\n"
            "4. Check left-merge (`ends[idx - 1] + 1 == val`) and right-merge (`starts[idx] - 1 == val`): "
            "if both, coalesce into one interval; else extend left, extend right, or insert `(val, val)`.\n"
            "5. Complexity: O(log k) search + list shift; O(k) space."
        ),
        "code": (
            "from bisect import bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "class SummaryRanges:\n"
            '    """Dynamic integer stream summarizer merging adjacent closed intervals."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._starts: List[int] = []\n"
            "        self._ends: List[int] = []\n\n"
            "    def add_num(self, val: int) -> None:\n"
            "        idx = bisect_right(self._starts, val)\n"
            "        if idx > 0 and self._ends[idx - 1] >= val:\n"
            "            return\n"
            "        merge_left = idx > 0 and self._ends[idx - 1] + 1 == val\n"
            "        merge_right = idx < len(self._starts) and self._starts[idx] - 1 == val\n"
            "        if merge_left and merge_right:\n"
            "            self._ends[idx - 1] = self._ends[idx]\n"
            "            self._starts.pop(idx)\n"
            "            self._ends.pop(idx)\n"
            "        elif merge_left:\n"
            "            self._ends[idx - 1] = val\n"
            "        elif merge_right:\n"
            "            self._starts[idx] = val\n"
            "        else:\n"
            "            self._starts.insert(idx, val)\n"
            "            self._ends.insert(idx, val)\n\n"
            "    def get_intervals(self) -> List[Tuple[int, int]]:\n"
            "        return list(zip(self._starts, self._ends))\n"
        ),
    },
    {
        "task_id": "ds_gap_buffer_text_editor",
        "category": "data_structures",
        "difficulty": "medium",
        "title": "O(1) Amortized Gap-Buffer Text Editor Engine",
        "prompt": (
            "Implement `GapBufferEditor` supporting cursor-based editing in O(1) amortized local edits:\n"
            "- `insert(text: str) -> None` (insert at cursor, advancing cursor)\n"
            "- `delete_left(k: int) -> None` (backspace up to `k` chars left of cursor)\n"
            "- `move(delta: int) -> None` (move cursor clamped to `[0, len]`)\n"
            "- `text() -> str`: current full string."
        ),
        "entrypoint": "GapBufferEditor",
        "reference_complexity": "O(1) local insert/delete, O(|delta|) cursor move",
        "tags": ["text-editor", "gap-buffer", "data-structures"],
        "tests": [
            "ed = GapBufferEditor(); ed.insert('hello world'); ed.move(-6); ed.insert(','); assert ed.text() == 'hello, world'; ed.delete_left(1); assert ed.text() == 'hello world'",
            "ed = GapBufferEditor(); ed.insert('abc'); ed.move(-10); ed.delete_left(5); ed.insert('X'); assert ed.text() == 'Xabc'",
            "assert GapBufferEditor().text() == ''",
        ],
        "reasoning": (
            "1. A Gap Buffer (classic Emacs text engine) represents text as two stacks: `left` (chars before cursor) "
            "and `right` (chars after cursor in reverse order so `right[-1]` is directly after the cursor!).\n"
            "2. Local `insert` pushes to `left` in O(1); `delete_left` pops from `left` in O(1); `move(+1)` pops "
            "from `right` onto `left` and `move(-1)` pops from `left` onto `right`.\n"
            "3. `text()` returns `''.join(left) + ''.join(reversed(right))`.\n"
            "4. Complexity: O(1) per character insert/delete."
        ),
        "code": (
            "from typing import List\n\n\n"
            "class GapBufferEditor:\n"
            '    """Two-stack gap buffer supporting O(1) cursor-local inserts and deletes."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._left: List[str] = []\n"
            "        self._right: List[str] = []  # reversed order\n\n"
            "    def insert(self, text: str) -> None:\n"
            "        self._left.extend(text)\n\n"
            "    def delete_left(self, k: int = 1) -> None:\n"
            "        for _ in range(min(max(0, k), len(self._left))):\n"
            "            self._left.pop()\n\n"
            "    def move(self, delta: int) -> None:\n"
            "        if delta > 0:\n"
            "            for _ in range(min(delta, len(self._right))):\n"
            "                self._left.append(self._right.pop())\n"
            "        elif delta < 0:\n"
            "            for _ in range(min(-delta, len(self._left))):\n"
            "                self._right.append(self._left.pop())\n\n"
            "    def text(self) -> str:\n"
            "        return ''.join(self._left) + ''.join(reversed(self._right))\n"
        ),
    },
    {
        "task_id": "ds_max_stack_o1",
        "category": "data_structures",
        "difficulty": "easy",
        "title": "O(1) Max-Stack & Pop-Max Supporting Multi-Value Queries",
        "prompt": (
            "Implement `MaxStack` supporting `push(x: int)`, `pop() -> int`, `top() -> int`, and `peek_max() -> int` "
            "all in strict O(1) time (plus `pop_max() -> int` removing the topmost occurrence of `peek_max()`)."
        ),
        "entrypoint": "MaxStack",
        "reference_complexity": "O(1) push/pop/top/peek_max, O(n) pop_max",
        "tags": ["stack", "data-structures"],
        "tests": [
            "ms = MaxStack(); ms.push(5); ms.push(1); ms.push(5); assert ms.top() == 5 and ms.pop_max() == 5 and ms.top() == 1 and ms.peek_max() == 5 and ms.pop() == 1 and ms.pop() == 5",
            "ms = MaxStack(); ms.push(-3); ms.push(-1); assert ms.peek_max() == -1",
        ],
        "reasoning": (
            "1. Store `(val, running_max)` tuples in `_stack` so `push`, `pop`, `top`, and `peek_max` are all O(1).\n"
            "2. For `pop_max()`, pop elements into a temporary buffer until hitting `val == max_val`, discard it, "
            "and push the buffered elements back updating `running_max` cleanly.\n"
            "3. Complexity: O(1) push/pop/top/peek_max."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "class MaxStack:\n"
            '    """Stack with O(1) peek_max and topmost pop_max."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self._st: List[Tuple[int, int]] = []\n\n"
            "    def push(self, x: int) -> None:\n"
            "        mx = x if not self._st or x > self._st[-1][1] else self._st[-1][1]\n"
            "        self._st.append((x, mx))\n\n"
            "    def pop(self) -> int:\n"
            "        return self._st.pop()[0]\n\n"
            "    def top(self) -> int:\n"
            "        return self._st[-1][0]\n\n"
            "    def peek_max(self) -> int:\n"
            "        return self._st[-1][1]\n\n"
            "    def pop_max(self) -> int:\n"
            "        mx = self.peek_max()\n"
            "        buf: List[int] = []\n"
            "        while self.top() != mx:\n"
            "            buf.append(self.pop())\n"
            "        self.pop()\n"
            "        while buf:\n"
            "            self.push(buf.pop())\n"
            "        return mx\n"
        ),
    },
    {
        "task_id": "ds_sliding_window_median",
        "category": "heap_scheduling",
        "difficulty": "hard",
        "title": "Sliding Window Median via Lazy-Deletion Dual Heaps",
        "prompt": (
            "Given an integer array `nums` and window size `k >= 1`, return the list of exact `float` medians "
            "for every contiguous length-`k` window in O(n log n) time."
        ),
        "entrypoint": "sliding_window_median",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["heap", "sliding-window", "lazy-deletion", "median"],
        "tests": [
            "assert sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3) == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]",
            "assert sliding_window_median([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]",
            "assert sliding_window_median([], 3) == []",
            "assert sliding_window_median([5, 5, 5], 1) == [5.0, 5.0, 5.0]",
        ],
        "reasoning": (
            "1. Python `heapq` lacks O(log k) arbitrary removal, so track expired elements in a `delayed = Counter()` "
            "dictionary and track valid logical sizes `lo_sz`, `hi_sz` separately from physical heap lengths!\n"
            "2. Prune helper `_prune(heap, sign)` pops dead elements from the top whenever `delayed[val] > 0`.\n"
            "3. Rebalance invariant: `lo_sz == hi_sz` or `lo_sz == hi_sz + 1`, pruning exposed tops after every move.\n"
            "4. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "import heapq\n"
            "from collections import Counter\n"
            "from typing import Counter as TCounter, List\n\n\n"
            "def sliding_window_median(nums: List[int], k: int) -> List[float]:\n"
            '    """Compute sliding window median in O(n log n) via lazy-deletion dual heaps."""\n'
            "    if not nums or k <= 0 or k > len(nums):\n"
            "        return []\n"
            "    lo: List[int] = []  # max-heap (negated)\n"
            "    hi: List[int] = []  # min-heap\n"
            "    delayed: TCounter[int] = Counter()\n"
            "    lo_sz = hi_sz = 0\n\n"
            "    def prune_lo() -> None:\n"
            "        while lo and delayed[-lo[0]] > 0:\n"
            "            delayed[-heapq.heappop(lo)] -= 1\n\n"
            "    def prune_hi() -> None:\n"
            "        while hi and delayed[hi[0]] > 0:\n"
            "            delayed[heapq.heappop(hi)] -= 1\n\n"
            "    def rebalance() -> None:\n"
            "        nonlocal lo_sz, hi_sz\n"
            "        if lo_sz > hi_sz + 1:\n"
            "            heapq.heappush(hi, -heapq.heappop(lo))\n"
            "            lo_sz -= 1\n"
            "            hi_sz += 1\n"
            "            prune_lo()\n"
            "        elif lo_sz < hi_sz:\n"
            "            heapq.heappush(lo, -heapq.heappop(hi))\n"
            "            hi_sz -= 1\n"
            "            lo_sz += 1\n"
            "            prune_hi()\n\n"
            "    for i in range(k):\n"
            "        x = nums[i]\n"
            "        if not lo or x <= -lo[0]:\n"
            "            heapq.heappush(lo, -x)\n"
            "            lo_sz += 1\n"
            "        else:\n"
            "            heapq.heappush(hi, x)\n"
            "            hi_sz += 1\n"
            "        rebalance()\n\n"
            "    def get_med() -> float:\n"
            "        prune_lo()\n"
            "        prune_hi()\n"
            "        if k & 1:\n"
            "            return float(-lo[0])\n"
            "        return (-lo[0] + hi[0]) / 2.0\n\n"
            "    out: List[float] = [get_med()]\n"
            "    for i in range(k, len(nums)):\n"
            "        in_v = nums[i]\n"
            "        out_v = nums[i - k]\n"
            "        delayed[out_v] += 1\n"
            "        if lo and out_v <= -lo[0]:\n"
            "            lo_sz -= 1\n"
            "            if out_v == -lo[0]:\n"
            "                prune_lo()\n"
            "        else:\n"
            "            hi_sz -= 1\n"
            "            if hi and out_v == hi[0]:\n"
            "                prune_hi()\n"
            "        if lo and in_v <= -lo[0]:\n"
            "            heapq.heappush(lo, -in_v)\n"
            "            lo_sz += 1\n"
            "        else:\n"
            "            heapq.heappush(hi, in_v)\n"
            "            hi_sz += 1\n"
            "        rebalance()\n"
            "        out.append(get_med())\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "algo_mo_offline_distinct_queries",
        "category": "arrays",
        "difficulty": "hard",
        "title": "Distinct Elements in Subarray Queries via Offline Fenwick Sweep",
        "prompt": (
            "Given an integer array `nums` and inclusive range queries `[(l, r), ...]`, return a list with the "
            "number of distinct values inside `nums[l..r]` for each query in O((n + Q) log n) time."
        ),
        "entrypoint": "distinct_in_ranges",
        "reference_complexity": "O((n + Q) log n) time, O(n + Q) space",
        "tags": ["fenwick-tree", "offline-queries", "sweep"],
        "tests": [
            "assert distinct_in_ranges([1, 2, 1, 3, 2, 1], [(0, 5), (0, 2), (2, 4), (3, 3)]) == [3, 2, 3, 1]",
            "assert distinct_in_ranges([5, 5, 5], [(0, 2), (1, 1)]) == [1, 1]",
            "assert distinct_in_ranges([], []) == []",
        ],
        "reasoning": (
            "1. Sort queries by right endpoint `r`.\n"
            "2. Sweep `i` from `0` to `n - 1` maintaining a Fenwick Tree over active rightmost occurrences: when "
            "`x = nums[i]` was previously seen at `prev_pos`, remove `1` at `prev_pos`, add `1` at `i`, and update `last[x] = i`.\n"
            "3. For every query `(l, r)` ending at `i`, the exact number of distinct elements in `[l, r]` equals "
            "`prefix(r) - prefix(l - 1)`!\n"
            "4. Complexity: O((n + Q) log n) time and O(n + Q) space."
        ),
        "code": (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def distinct_in_ranges(nums: List[int], queries: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Answer batch distinct-elements-in-[l, r] queries in O((n + Q) log n)."""\n'
            "    n = len(nums)\n"
            "    if not queries:\n"
            "        return []\n"
            "    by_r: Dict[int, List[Tuple[int, int]]] = defaultdict(list)\n"
            "    for qi, (l, r) in enumerate(queries):\n"
            "        by_r[r].append((l, qi))\n\n"
            "    bit = [0] * (n + 1)\n\n"
            "    def add(idx: int, d: int) -> None:\n"
            "        i = idx + 1\n"
            "        while i <= n:\n"
            "            bit[i] += d\n"
            "            i += i & -i\n\n"
            "    def pref(idx: int) -> int:\n"
            "        if idx < 0:\n"
            "            return 0\n"
            "        s = 0\n"
            "        i = idx + 1\n"
            "        while i > 0:\n"
            "            s += bit[i]\n"
            "            i -= i & -i\n"
            "        return s\n\n"
            "    last_pos: Dict[int, int] = {}\n"
            "    ans = [0] * len(queries)\n"
            "    for r, val in enumerate(nums):\n"
            "        if val in last_pos:\n"
            "            add(last_pos[val], -1)\n"
            "        add(r, 1)\n"
            "        last_pos[val] = r\n"
            "        for l, qi in by_r.get(r, ()):\n"
            "            ans[qi] = pref(r) - pref(l - 1)\n"
            "    return ans\n"
        ),
    },
    {
        "task_id": "algo_median_of_medians_kth",
        "category": "arrays",
        "difficulty": "hard",
        "title": "Worst-Case Deterministic O(n) Kth Smallest (Blum-Floyd-Pratt-Rivest-Tarjan)",
        "prompt": (
            "Implement `deterministic_kth_smallest(nums: list[int], k: int) -> int` (0-indexed `k`) using "
            "median-of-5-groups pivot selection (BFPRT) guaranteeing worst-case O(n) time without randomization."
        ),
        "entrypoint": "deterministic_kth_smallest",
        "reference_complexity": "O(n) worst-case deterministic time, O(n) space",
        "tags": ["bfprt", "selection", "divide-and-conquer"],
        "tests": [
            "assert deterministic_kth_smallest([9, 1, 5, 3, 7, 2, 8, 6, 4, 0], 4) == 4",
            "assert deterministic_kth_smallest([5] * 25 + [1, 9], 10) == 5",
            "assert deterministic_kth_smallest([42], 0) == 42",
        ],
        "reasoning": (
            "1. Randomized Quickselect is O(n^2) worst-case. BFPRT groups elements into chunks of 5, sorts each "
            "chunk in O(1), and recursively finds the median of those `n // 5` medians as the pivot.\n"
            "2. Because at least `30%` of elements are `<= pivot` and `30% >= pivot`, `T(n) <= T(n/5) + T(7n/10) + O(n) = O(n)`!\n"
            "3. 3-way partition (`lt, eq, gt`) also handles duplicate values in a single step.\n"
            "4. Complexity: Guaranteed O(n) worst-case time."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def deterministic_kth_smallest(nums: List[int], k: int) -> int:\n"
            '    """Return 0-indexed kth smallest element in guaranteed worst-case O(n) via BFPRT."""\n'
            "    if k < 0 or k >= len(nums):\n"
            "        raise IndexError('k out of range')\n\n"
            "    def select(arr: List[int], idx: int) -> int:\n"
            "        if len(arr) <= 10:\n"
            "            return sorted(arr)[idx]\n"
            "        medians = [sorted(arr[i : i + 5])[len(arr[i : i + 5]) // 2] for i in range(0, len(arr), 5)]\n"
            "        pivot = select(medians, len(medians) // 2)\n"
            "        lt = [x for x in arr if x < pivot]\n"
            "        if idx < len(lt):\n"
            "            return select(lt, idx)\n"
            "        eq_cnt = sum(1 for x in arr if x == pivot)\n"
            "        if idx < len(lt) + eq_cnt:\n"
            "            return pivot\n"
            "        gt = [x for x in arr if x > pivot]\n"
            "        return select(gt, idx - len(lt) - eq_cnt)\n\n"
            "    return select(list(nums), k)\n"
        ),
    },
    {
        "task_id": "dp_russian_doll_envelopes",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Maximum Nested 2D Envelopes (Width-Asc Height-Desc + LIS)",
        "prompt": (
            "Given 2D boxes/envelopes `[(width, height), ...]`, return the maximum number that can be strictly "
            "nested inside one another (`w1 < w2` and `h1 < h2`)."
        ),
        "entrypoint": "max_nested_envelopes",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["dp", "lis", "binary-search", "sorting"],
        "tests": [
            "assert max_nested_envelopes([]) == 0",
            "assert max_nested_envelopes([(5,4),(6,4),(6,7),(2,3)]) == 3",
            "assert max_nested_envelopes([(1,1),(1,1),(1,1)]) == 1",
            "assert max_nested_envelopes([(4,5),(4,6),(6,7),(2,3),(1,1)]) == 4",
        ],
        "reasoning": (
            "1. Sort envelopes by `(width, -height)`: ascending width ensures `w` increases, while DESCENDING height "
            "for equal width prevents two boxes of the SAME width from ever chaining in a strictly increasing height LIS!\n"
            "2. Run O(n log n) `bisect_left` patience-sorting LIS on the resulting `height` sequence.\n"
            "3. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "from bisect import bisect_left\n"
            "from typing import List, Tuple\n\n\n"
            "def max_nested_envelopes(envelopes: List[Tuple[int, int]]) -> int:\n"
            '    """Return max strictly nestable 2D envelopes in O(n log n) time."""\n'
            "    if not envelopes:\n"
            "        return 0\n"
            "    ordered = sorted(envelopes, key=lambda e: (e[0], -e[1]))\n"
            "    tails: List[int] = []\n"
            "    for _w, h in ordered:\n"
            "        pos = bisect_left(tails, h)\n"
            "        if pos == len(tails):\n"
            "            tails.append(h)\n"
            "        else:\n"
            "            tails[pos] = h\n"
            "    return len(tails)\n"
        ),
    },
    {
        "task_id": "ds_max_xor_subarray",
        "category": "data_structures",
        "difficulty": "hard",
        "title": "Maximum Subarray XOR via Prefix-XOR Bitwise Trie",
        "prompt": (
            "Given a non-empty list of non-negative integers `nums`, return the maximum bitwise XOR of any "
            "contiguous non-empty subarray in O(n * B) time."
        ),
        "entrypoint": "max_subarray_xor",
        "reference_complexity": "O(n * B) time and space",
        "tags": ["bitwise-trie", "prefix-xor", "subarray"],
        "tests": [
            "assert max_subarray_xor([8, 1, 2, 12]) == 15",
            "assert max_subarray_xor([1, 2, 3, 4]) == 7",
            "assert max_subarray_xor([4, 6]) == 6",
            "assert max_subarray_xor([0]) == 0",
        ],
        "reasoning": (
            "1. Any subarray XOR `nums[l..r]` equals `prefix[r+1] ^ prefix[l]`, reducing the problem to max "
            "pairwise XOR between `prefix[r+1]` and any earlier prefix `prefix[0..r]`!\n"
            "2. Seed a flat-array bitwise Trie with `0` (the empty prefix), then for each running `px ^= x` query "
            "the best partner in the Trie and insert `px`.\n"
            "3. Complexity: O(n * B) time and space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def max_subarray_xor(nums: List[int]) -> int:\n"
            '    """Return max XOR of any non-empty contiguous subarray via prefix-XOR trie."""\n'
            "    prefixes = [0]\n"
            "    cur = 0\n"
            "    for x in nums:\n"
            "        cur ^= x\n"
            "        prefixes.append(cur)\n"
            "    mx = max(prefixes)\n"
            "    if mx == 0:\n"
            "        return 0\n"
            "    bits = mx.bit_length()\n"
            "    left = [-1]\n"
            "    right = [-1]\n\n"
            "    def insert(v: int) -> None:\n"
            "        node = 0\n"
            "        for b in range(bits - 1, -1, -1):\n"
            "            if (v >> b) & 1:\n"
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
            "    def query(v: int) -> int:\n"
            "        node = 0\n"
            "        acc = 0\n"
            "        for b in range(bits - 1, -1, -1):\n"
            "            bit = (v >> b) & 1\n"
            "            want = left[node] if bit else right[node]\n"
            "            if want != -1:\n"
            "                acc |= 1 << b\n"
            "                node = want\n"
            "            else:\n"
            "                node = right[node] if bit else left[node]\n"
            "        return acc\n\n"
            "    insert(0)\n"
            "    best = 0\n"
            "    for p in prefixes[1:]:\n"
            "        cand = query(p)\n"
            "        if cand > best:\n"
            "            best = cand\n"
            "        insert(p)\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "dp_edit_distance_lcs_alignment",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Optimal Global Sequence Alignment (Needleman-Wunsch)",
        "prompt": (
            "Implement `needleman_wunsch(a: str, b: str, match_score: int = 2, mismatch_pen: int = -1, gap_pen: int = -2) -> tuple[int, str, str]` "
            "returning `(max_score, aligned_a, aligned_b)` where gaps are represented by `'-'` and `len(aligned_a) == len(aligned_b)`."
        ),
        "entrypoint": "needleman_wunsch",
        "reference_complexity": "O(m * n) time and space",
        "tags": ["dp", "bioinformatics", "alignment", "needleman-wunsch"],
        "tests": [
            "sc, aa, ab = needleman_wunsch('GATTACA', 'GCATGCU', 1, -1, -1); assert sc == 0 and len(aa) == len(ab) and aa.replace('-', '') == 'GATTACA' and ab.replace('-', '') == 'GCATGCU'",
            "sc, aa, ab = needleman_wunsch('ABC', 'ABC', 2, -1, -2); assert sc == 6 and aa == 'ABC' and ab == 'ABC'",
            "sc, aa, ab = needleman_wunsch('', 'AB', 1, -1, -2); assert sc == -4 and aa == '--' and ab == 'AB'",
        ],
        "reasoning": (
            "1. Needleman-Wunsch maximizes global alignment score `dp[i][j]` over `a[:i]` and `b[:j]`:\n"
            "   - Base borders: `dp[i][0] = i * gap_pen`, `dp[0][j] = j * gap_pen`.\n"
            "   - Transition: max of diagonal (`+match` or `+mismatch`), gap in `b` (`+gap_pen`), gap in `a` (`+gap_pen`).\n"
            "2. Backtrack from `(m, n)` to `(0, 0)` recording aligned characters or `'-'`, then reverse.\n"
            "3. Complexity: O(m * n) time and space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def needleman_wunsch(\n"
            "    a: str,\n"
            "    b: str,\n"
            "    match_score: int = 2,\n"
            "    mismatch_pen: int = -1,\n"
            "    gap_pen: int = -2,\n"
            ") -> Tuple[int, str, str]:\n"
            '    """Compute global sequence alignment and optimal score via Needleman-Wunsch."""\n'
            "    m, n = len(a), len(b)\n"
            "    dp = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for i in range(1, m + 1):\n"
            "        dp[i][0] = i * gap_pen\n"
            "    for j in range(1, n + 1):\n"
            "        dp[0][j] = j * gap_pen\n"
            "    for i in range(1, m + 1):\n"
            "        ai = a[i - 1]\n"
            "        for j in range(1, n + 1):\n"
            "            diag = dp[i - 1][j - 1] + (match_score if ai == b[j - 1] else mismatch_pen)\n"
            "            up = dp[i - 1][j] + gap_pen\n"
            "            left = dp[i][j - 1] + gap_pen\n"
            "            dp[i][j] = max(diag, up, left)\n\n"
            "    al_a: List[str] = []\n"
            "    al_b: List[str] = []\n"
            "    i, j = m, n\n"
            "    while i > 0 or j > 0:\n"
            "        if i > 0 and j > 0:\n"
            "            sub = match_score if a[i - 1] == b[j - 1] else mismatch_pen\n"
            "            if dp[i][j] == dp[i - 1][j - 1] + sub:\n"
            "                al_a.append(a[i - 1])\n"
            "                al_b.append(b[j - 1])\n"
            "                i -= 1\n"
            "                j -= 1\n"
            "                continue\n"
            "        if i > 0 and dp[i][j] == dp[i - 1][j] + gap_pen:\n"
            "            al_a.append(a[i - 1])\n"
            "            al_b.append('-')\n"
            "            i -= 1\n"
            "        else:\n"
            "            al_a.append('-')\n"
            "            al_b.append(b[j - 1])\n"
            "            j -= 1\n"
            "    al_a.reverse()\n"
            "    al_b.reverse()\n"
            "    return (dp[m][n], ''.join(al_a), ''.join(al_b))\n"
        ),
    },
    {
        "task_id": "ds_max_rect_binary_matrix",
        "category": "monotonic_stack",
        "difficulty": "hard",
        "title": "Maximal All-Ones Rectangle in 2D Binary Matrix",
        "prompt": (
            "Given a 2D binary matrix of `0`s and `1`s, return the area of the largest axis-aligned rectangle "
            "containing only `1`s."
        ),
        "entrypoint": "maximal_ones_rectangle",
        "reference_complexity": "O(R * C) time, O(C) space",
        "tags": ["monotonic-stack", "matrix", "histogram"],
        "tests": [
            "assert maximal_ones_rectangle([]) == 0",
            "assert maximal_ones_rectangle([[1,0,1,0,0],[1,0,1,1,1],[1,1,1,1,1],[1,0,0,1,0]]) == 6",
            "assert maximal_ones_rectangle([[0,0],[0,0]]) == 0",
            "assert maximal_ones_rectangle([[1,1],[1,1]]) == 4",
        ],
        "reasoning": (
            "1. Compress the 2D problem row-by-row into a 1D histogram `heights[c]`: if `matrix[r][c] == 1`, "
            "`heights[c] += 1`, else reset `heights[c] = 0`.\n"
            "2. Run the O(C) monotonic increasing stack histogram area algorithm on `heights` after each row.\n"
            "3. Complexity: O(R * C) time and O(C) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def maximal_ones_rectangle(matrix: List[List[int]]) -> int:\n"
            '    """Return max area of an all-1s rectangle in a binary matrix in O(R * C)."""\n'
            "    if not matrix or not matrix[0]:\n"
            "        return 0\n"
            "    cols = len(matrix[0])\n"
            "    heights = [0] * cols\n"
            "    best = 0\n"
            "    for row in matrix:\n"
            "        for c in range(cols):\n"
            "            heights[c] = heights[c] + 1 if row[c] == 1 else 0\n"
            "        stack: List[int] = []\n"
            "        for i in range(cols + 1):\n"
            "            cur_h = heights[i] if i < cols else 0\n"
            "            while stack and heights[stack[-1]] > cur_h:\n"
            "                h = heights[stack.pop()]\n"
            "                w = i if not stack else i - stack[-1] - 1\n"
            "                area = h * w\n"
            "                if area > best:\n"
            "                    best = area\n"
            "            stack.append(i)\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "algo_rabin_karp_2d_or_longest_k_distinct",
        "category": "sliding_window",
        "difficulty": "medium",
        "title": "Longest Substring with At Most K Distinct Characters",
        "prompt": (
            "Given string `s` and non-negative integer `k`, return the length of the longest contiguous "
            "substring containing at most `k` distinct characters."
        ),
        "entrypoint": "longest_k_distinct_substring",
        "reference_complexity": "O(n) time, O(k) space",
        "tags": ["sliding-window", "hash-map", "strings"],
        "tests": [
            "assert longest_k_distinct_substring('eceba', 2) == 3",
            "assert longest_k_distinct_substring('aa', 1) == 2",
            "assert longest_k_distinct_substring('abc', 0) == 0",
            "assert longest_k_distinct_substring('', 3) == 0",
        ],
        "reasoning": (
            "1. Maintain character counts in `counts` over `[left, right]`.\n"
            "2. Expand `right`; whenever `len(counts) > k`, decrement `counts[s[left]]` (deleting key on 0) and increment `left`.\n"
            "3. Track `best = max(best, right - left + 1)`.\n"
            "4. Complexity: O(n) time and O(k) space."
        ),
        "code": (
            "from collections import defaultdict\n"
            "from typing import Dict\n\n\n"
            "def longest_k_distinct_substring(s: str, k: int) -> int:\n"
            '    """Return max substring length containing at most k distinct characters."""\n'
            "    if k <= 0 or not s:\n"
            "        return 0\n"
            "    counts: Dict[str, int] = defaultdict(int)\n"
            "    left = 0\n"
            "    best = 0\n"
            "    for right, ch in enumerate(s):\n"
            "        counts[ch] += 1\n"
            "        while len(counts) > k:\n"
            "            lc = s[left]\n"
            "            counts[lc] -= 1\n"
            "            if counts[lc] == 0:\n"
            "                del counts[lc]\n"
            "            left += 1\n"
            "        cur = right - left + 1\n"
            "        if cur > best:\n"
            "            best = cur\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "algo_merge_k_sorted_iterators",
        "category": "heap_scheduling",
        "difficulty": "medium",
        "title": "Bounded K-Way Sorted Stream Deduplicating Merger",
        "prompt": (
            "Given `k` sorted integer lists `streams`, return a single sorted deduplicated list containing "
            "every unique integer present across any stream in O(N log k) time."
        ),
        "entrypoint": "merge_k_unique",
        "reference_complexity": "O(N log k) time, O(k) auxiliary space",
        "tags": ["heap", "k-way-merge", "deduplication"],
        "tests": [
            "assert merge_k_unique([[1, 2, 2, 5], [2, 3, 5], [0, 5, 9]]) == [0, 1, 2, 3, 5, 9]",
            "assert merge_k_unique([[], []]) == []",
            "assert merge_k_unique([[7, 7, 7]]) == [7]",
        ],
        "reasoning": (
            "1. Rather than concatenating all streams and sorting in O(N log N), maintain a bounded min-heap of size at most `k`.\n"
            "2. Seed the heap with `(seq[0], stream_idx, 0)` for every non-empty input stream.\n"
            "3. Pop the smallest `(val, si, ei)`, advance `(si, ei + 1)` into the heap if more items remain, and track `last` (`None` initially) so duplicate values across or within streams are skipped in O(1).\n"
            "4. Complexity: O(N log k) time and O(k) auxiliary heap space."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def merge_k_unique(streams: List[List[int]]) -> List[int]:\n"
            '    """Merge k sorted lists into one sorted unique list in O(N log k) time."""\n'
            "    heap: List[Tuple[int, int, int]] = []\n"
            "    for si, seq in enumerate(streams):\n"
            "        if seq:\n"
            "            heapq.heappush(heap, (seq[0], si, 0))\n"
            "    out: List[int] = []\n"
            "    last: Optional[int] = None\n"
            "    while heap:\n"
            "        val, si, ei = heapq.heappop(heap)\n"
            "        if last is None or val != last:\n"
            "            out.append(val)\n"
            "            last = val\n"
            "        nxt = ei + 1\n"
            "        if nxt < len(streams[si]):\n"
            "            heapq.heappush(heap, (streams[si][nxt], si, nxt))\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "algo_binary_search_aggressive_cows",
        "category": "binary_search",
        "difficulty": "medium",
        "title": "Maximize Minimum Distance Across K Placements (Binary Search on Answer)",
        "prompt": (
            "Given distinct integer positions `stalls` (`len >= k >= 2`), select `k` positions maximizing the "
            "minimum distance between any two chosen positions, and return that maximum minimum distance."
        ),
        "entrypoint": "max_min_placement_dist",
        "reference_complexity": "O(n log n + n log(range)) time, O(n) space",
        "tags": ["binary-search-on-answer", "greedy"],
        "tests": [
            "assert max_min_placement_dist([1, 2, 8, 4, 9], 3) == 3",
            "assert max_min_placement_dist([5, 4, 3, 2, 1, 1000000000], 2) == 999999999",
            "assert max_min_placement_dist([1, 3, 5, 7], 4) == 2",
        ],
        "reasoning": (
            "1. Sort positions ascending.\n"
            "2. Feasibility `can_place(d)`: greedily place at `pos[0]`, then place the next whenever `x - last >= d`.\n"
            "3. Upper-bound binary search over `[1, pos[-1] - pos[0]]` finds the largest feasible `d`.\n"
            "4. Complexity: O(n log n + n log(range)) time."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def max_min_placement_dist(stalls: List[int], k: int) -> int:\n"
            '    """Maximize minimum spacing between k chosen stall positions."""\n'
            "    pos = sorted(stalls)\n"
            "    if k < 2 or len(pos) < k:\n"
            "        raise ValueError('Require 2 <= k <= len(stalls)')\n\n"
            "    def ok(dist: int) -> bool:\n"
            "        placed = 1\n"
            "        last = pos[0]\n"
            "        for x in pos[1:]:\n"
            "            if x - last >= dist:\n"
            "                placed += 1\n"
            "                last = x\n"
            "                if placed == k:\n"
            "                    return True\n"
            "        return False\n\n"
            "    lo, hi = 1, pos[-1] - pos[0]\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi + 1) // 2\n"
            "        if ok(mid):\n"
            "            lo = mid\n"
            "        else:\n"
            "            hi = mid - 1\n"
            "    return lo\n"
        ),
    },
    {
        "task_id": "ds_skip_list_deterministic",
        "category": "data_structures",
        "difficulty": "hard",
        "title": "Probabilistic Skip List Supporting O(log n) Search, Insert & Erase",
        "prompt": (
            "Implement `SkipList(seed: int = 42)` supporting `search(val: int) -> bool`, `add(val: int) -> None`, "
            "and `erase(val: int) -> bool` (removing one occurrence if duplicates exist, returning `True` if removed)."
        ),
        "entrypoint": "SkipList",
        "reference_complexity": "O(log n) expected time per operation",
        "tags": ["skip-list", "data-structures", "randomized"],
        "tests": [
            "sl = SkipList(7); sl.add(10); sl.add(20); sl.add(10); assert sl.search(10) and sl.erase(10) and sl.search(10) and sl.erase(10) and not sl.search(10)",
            "sl = SkipList(99); [sl.add(i * 3) for i in range(100, 0, -1)]; assert all(sl.search(i * 3) for i in range(1, 101)) and not sl.search(5)",
            "assert not SkipList().erase(42)",
        ],
        "reasoning": (
            "1. Multi-level linked list with `MAX_LEVEL = 16` and coin-flip promotion `p = 0.5` using local `random.Random(seed)`.\n"
            "2. Collect predecessor array `update[0..lvl]` at each level while descending from top-left sentinel.\n"
            "3. `add` splices a new node up to its randomly chosen height; `erase` unlinks one matching node across all levels where it appears.\n"
            "4. Complexity: Expected O(log n) per search, add, and erase."
        ),
        "code": (
            "import random\n"
            "from typing import List, Optional\n\n\n"
            "class _SLNode:\n"
            "    __slots__ = ('val', 'forward')\n\n"
            "    def __init__(self, val: int, level: int) -> None:\n"
            "        self.val = val\n"
            "        self.forward: List[Optional[_SLNode]] = [None] * level\n\n\n"
            "class SkipList:\n"
            '    """Multi-level SkipList with deterministic RNG supporting O(log n) ops."""\n\n'
            "    _MAX_LVL = 16\n\n"
            "    def __init__(self, seed: int = 42) -> None:\n"
            "        self._head = _SLNode(-1, self._MAX_LVL)\n"
            "        self._level = 1\n"
            "        self._rng = random.Random(seed)\n\n"
            "    def _rand_level(self) -> int:\n"
            "        lvl = 1\n"
            "        while lvl < self._MAX_LVL and self._rng.random() < 0.5:\n"
            "            lvl += 1\n"
            "        return lvl\n\n"
            "    def search(self, target: int) -> bool:\n"
            "        cur = self._head\n"
            "        for i in range(self._level - 1, -1, -1):\n"
            "            while cur.forward[i] is not None and cur.forward[i].val < target:  # type: ignore[union-attr]\n"
            "                cur = cur.forward[i]  # type: ignore[assignment]\n"
            "        nxt = cur.forward[0]\n"
            "        return nxt is not None and nxt.val == target\n\n"
            "    def add(self, num: int) -> None:\n"
            "        update: List[_SLNode] = [self._head] * self._MAX_LVL\n"
            "        cur = self._head\n"
            "        for i in range(self._level - 1, -1, -1):\n"
            "            while cur.forward[i] is not None and cur.forward[i].val < num:  # type: ignore[union-attr]\n"
            "                cur = cur.forward[i]  # type: ignore[assignment]\n"
            "            update[i] = cur\n"
            "        lvl = self._rand_level()\n"
            "        if lvl > self._level:\n"
            "            self._level = lvl\n"
            "        node = _SLNode(num, lvl)\n"
            "        for i in range(lvl):\n"
            "            node.forward[i] = update[i].forward[i]\n"
            "            update[i].forward[i] = node\n\n"
            "    def erase(self, num: int) -> bool:\n"
            "        update: List[_SLNode] = [self._head] * self._MAX_LVL\n"
            "        cur = self._head\n"
            "        for i in range(self._level - 1, -1, -1):\n"
            "            while cur.forward[i] is not None and cur.forward[i].val < num:  # type: ignore[union-attr]\n"
            "                cur = cur.forward[i]  # type: ignore[assignment]\n"
            "            update[i] = cur\n"
            "        target = cur.forward[0]\n"
            "        if target is None or target.val != num:\n"
            "            return False\n"
            "        for i in range(self._level):\n"
            "            if update[i].forward[i] is not target:\n"
            "                break\n"
            "            update[i].forward[i] = target.forward[i]\n"
            "        while self._level > 1 and self._head.forward[self._level - 1] is None:\n"
            "            self._level -= 1\n"
            "        return True\n"
        ),
    },
    {
        "task_id": "algo_monotonic_queue_jump_game",
        "category": "monotonic_queue",
        "difficulty": "medium",
        "title": "Maximum Score Bounded-Jump Path (Sliding Window DP)",
        "prompt": (
            "Given integer array `nums` (`len >= 1`, negative values allowed) and max step `k >= 1`, start at "
            "index `0` and jump `1..k` steps forward until reaching index `n - 1`, maximizing the sum of visited "
            "elements. Return that maximum sum."
        ),
        "entrypoint": "max_bounded_jump_score",
        "reference_complexity": "O(n) time, O(k) space",
        "tags": ["dp", "monotonic-queue", "deque"],
        "tests": [
            "assert max_bounded_jump_score([1, -1, -2, 4, -7, 3], 2) == 7",
            "assert max_bounded_jump_score([10, -5, -2, 4, 0, 3], 3) == 17",
            "assert max_bounded_jump_score([1, -5, -20, 4, -1, 3, -6, -3], 2) == 0",
            "assert max_bounded_jump_score([42], 3) == 42",
        ],
        "reasoning": (
            "1. Recurrence: `dp[i] = nums[i] + max(dp[j] for max(0, i-k) <= j < i)`.\n"
            "2. Maintain a decreasing monotonic deque of `(i, dp[i])` storing candidate predecessors within distance `k`.\n"
            "3. Pop expired front entries with `idx < i - k`, read `best_prev = dq[0][1]`, compute `dp_i = nums[i] + best_prev`, "
            "and pop back entries `<= dp_i` before pushing `(i, dp_i)`.\n"
            "4. Complexity: O(n) time and O(k) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def max_bounded_jump_score(nums: List[int], k: int) -> int:\n"
            '    """Return maximum sum path from 0 to n-1 taking 1..k jumps via monotonic deque."""\n'
            "    n = len(nums)\n"
            "    dq: Deque[Tuple[int, int]] = deque([(0, nums[0])])\n"
            "    last_dp = nums[0]\n"
            "    for i in range(1, n):\n"
            "        while dq[0][0] < i - k:\n"
            "            dq.popleft()\n"
            "        last_dp = nums[i] + dq[0][1]\n"
            "        while dq and dq[-1][1] <= last_dp:\n"
            "            dq.pop()\n"
            "        dq.append((i, last_dp))\n"
            "    return last_dp\n"
        ),
    },
    {
        "task_id": "algo_longest_valid_parens",
        "category": "monotonic_stack",
        "difficulty": "medium",
        "title": "Longest Well-Formed Parentheses Substring",
        "prompt": (
            "Given a string `s` of `'('` and `')'`, return the length of the longest contiguous valid "
            "(well-formed) parentheses substring in O(n) time and O(1) space (dual scan) or O(n) stack."
        ),
        "entrypoint": "longest_valid_parentheses",
        "reference_complexity": "O(n) time, O(1) space",
        "tags": ["strings", "two-pass", "parentheses"],
        "tests": [
            "assert longest_valid_parentheses('') == 0",
            "assert longest_valid_parentheses('(()') == 2",
            "assert longest_valid_parentheses(')()())') == 4",
            "assert longest_valid_parentheses('()(())') == 6",
            "assert longest_valid_parentheses('(((') == 0",
        ],
        "reasoning": (
            "1. Two-pass counter scan works in strict O(1) space: left-to-right increments `open`/`close`; whenever "
            "`open == close`, update `best = max(best, 2 * close)`; whenever `close > open`, reset both to 0.\n"
            "2. Left-to-right misses suffixes with excess `'('` (like `'(()'`), so repeat right-to-left resetting "
            "whenever `open > close`!\n"
            "3. Complexity: O(n) time and O(1) space."
        ),
        "code": (
            "def longest_valid_parentheses(s: str) -> int:\n"
            '    """Return length of longest balanced parentheses substring in O(n) time, O(1) space."""\n'
            "    best = 0\n"
            "    op = cl = 0\n"
            "    for ch in s:\n"
            "        if ch == '(':\n"
            "            op += 1\n"
            "        else:\n"
            "            cl += 1\n"
            "        if op == cl:\n"
            "            if 2 * cl > best:\n"
            "                best = 2 * cl\n"
            "        elif cl > op:\n"
            "            op = cl = 0\n"
            "    op = cl = 0\n"
            "    for ch in reversed(s):\n"
            "        if ch == ')':\n"
            "            cl += 1\n"
            "        else:\n"
            "            op += 1\n"
            "        if op == cl:\n"
            "            if 2 * op > best:\n"
            "                best = 2 * op\n"
            "        elif op > cl:\n"
            "            op = cl = 0\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "algo_min_swap_sort_cycles",
        "category": "arrays",
        "difficulty": "easy",
        "title": "Minimum Arbitrary Swaps to Sort Distinct Array (Permutation Cycles)",
        "prompt": (
            "Given a list `nums` of `n` distinct integers, return the minimum number of arbitrary swaps `(i, j)` "
            "needed to sort `nums` in ascending order."
        ),
        "entrypoint": "min_swaps_to_sort",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["sorting", "permutation-cycles", "greedy"],
        "tests": [
            "assert min_swaps_to_sort([]) == 0",
            "assert min_swaps_to_sort([4, 3, 2, 1]) == 2",
            "assert min_swaps_to_sort([1, 5, 4, 3, 2]) == 2",
            "assert min_swaps_to_sort([10, 20, 30]) == 0",
        ],
        "reasoning": (
            "1. Map each element to its target sorted index `target_pos[i]`.\n"
            "2. Decompose the permutation into `C` disjoint cycles: sorting a cycle of length `L` takes exactly `L - 1` "
            "swaps, so total swaps across all cycles equals `n - C`.\n"
            "3. Complexity: O(n log n) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def min_swaps_to_sort(nums: List[int]) -> int:\n"
            '    """Return minimum arbitrary swaps to sort distinct array via cycle decomposition."""\n'
            "    n = len(nums)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    order = sorted(range(n), key=lambda i: nums[i])\n"
            "    vis = [False] * n\n"
            "    swaps = 0\n"
            "    for i in range(n):\n"
            "        if vis[i] or order[i] == i:\n"
            "            continue\n"
            "        cyc_len = 0\n"
            "        j = i\n"
            "        while not vis[j]:\n"
            "            vis[j] = True\n"
            "            j = order[j]\n"
            "            cyc_len += 1\n"
            "        swaps += cyc_len - 1\n"
            "    return swaps\n"
        ),
    },
    {
        "task_id": "ds_ring_buffer_bounded",
        "category": "systems_design",
        "difficulty": "easy",
        "title": "Fixed-Capacity Circular Ring Buffer Queue",
        "prompt": (
            "Implement `RingBuffer(capacity: int)` backed by a pre-allocated fixed-size list (`capacity >= 1`) "
            "supporting O(1) `push(val: int) -> bool` (returns `False` when full), `pop() -> int | None`, "
            "`peek() -> int | None`, and `size() -> int`."
        ),
        "entrypoint": "RingBuffer",
        "reference_complexity": "O(1) per operation, O(capacity) fixed space",
        "tags": ["systems", "ring-buffer", "queue"],
        "tests": [
            "rb = RingBuffer(2); assert rb.push(1) and rb.push(2) and not rb.push(3) and rb.pop() == 1 and rb.push(3) and rb.pop() == 2 and rb.pop() == 3 and rb.pop() is None",
            "rb = RingBuffer(3); assert rb.peek() is None and rb.size() == 0",
        ],
        "reasoning": (
            "1. Pre-allocate `_buf = [0] * capacity` with `_head = 0`, `_tail = 0`, and `_count = 0`.\n"
            "2. Wrap pointers modulo `capacity`; tracking `_count` distinguishes full (`_count == cap`) from empty "
            "(`_count == 0`) without wasting a sentinel slot.\n"
            "3. Complexity: Strict O(1) time per op and fixed O(capacity) memory."
        ),
        "code": (
            "from typing import List, Optional\n\n\n"
            "class RingBuffer:\n"
            '    """Fixed-capacity O(1) circular FIFO buffer."""\n\n'
            "    def __init__(self, capacity: int) -> None:\n"
            "        if capacity <= 0:\n"
            "            raise ValueError('capacity must be positive')\n"
            "        self._cap = capacity\n"
            "        self._buf: List[int] = [0] * capacity\n"
            "        self._head = 0\n"
            "        self._tail = 0\n"
            "        self._count = 0\n\n"
            "    def size(self) -> int:\n"
            "        return self._count\n\n"
            "    def push(self, val: int) -> bool:\n"
            "        if self._count == self._cap:\n"
            "            return False\n"
            "        self._buf[self._tail] = val\n"
            "        self._tail = (self._tail + 1) % self._cap\n"
            "        self._count += 1\n"
            "        return True\n\n"
            "    def pop(self) -> Optional[int]:\n"
            "        if self._count == 0:\n"
            "            return None\n"
            "        val = self._buf[self._head]\n"
            "        self._head = (self._head + 1) % self._cap\n"
            "        self._count -= 1\n"
            "        return val\n\n"
            "    def peek(self) -> Optional[int]:\n"
            "        return None if self._count == 0 else self._buf[self._head]\n"
        ),
    },
    {
        "task_id": "algo_gas_station_circular_tour",
        "category": "intervals_greedy",
        "difficulty": "medium",
        "title": "Circular Tour Starting Index (Single-Pass Greedy Prefix Minimum)",
        "prompt": (
            "Given `gas: list[int]` and `cost: list[int]` around a circular route of `n` stations, return the "
            "unique starting index from which you can complete a full clockwise tour (starting with 0 fuel), or `-1`."
        ),
        "entrypoint": "can_complete_circuit",
        "reference_complexity": "O(n) time, O(1) space",
        "tags": ["greedy", "prefix-sum", "circular-array"],
        "tests": [
            "assert can_complete_circuit([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]) == 3",
            "assert can_complete_circuit([2, 3, 4], [3, 4, 3]) == -1",
            "assert can_complete_circuit([5], [4]) == 0",
        ],
        "reasoning": (
            "1. If `sum(gas) < sum(cost)`, no tour is possible (`-1`).\n"
            "2. Otherwise a valid start exists: track running `tank` from `start = 0`; whenever `tank < 0` at station "
            "`i`, NO station in `[start..i]` can reach `i + 1`, so reset `start = i + 1, tank = 0`!\n"
            "3. Complexity: O(n) time and O(1) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def can_complete_circuit(gas: List[int], cost: List[int]) -> int:\n"
            '    """Return valid circular tour starting index in O(n) time, O(1) space, or -1."""\n'
            "    total = 0\n"
            "    tank = 0\n"
            "    start = 0\n"
            "    for i, (g, c) in enumerate(zip(gas, cost)):\n"
            "        diff = g - c\n"
            "        total += diff\n"
            "        tank += diff\n"
            "        if tank < 0:\n"
            "            start = i + 1\n"
            "            tank = 0\n"
            "    return start if total >= 0 else -1\n"
        ),
    },
    {
        "task_id": "dp_box_stacking_3d",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Maximum Height 3D Rotatable Box Stacking",
        "prompt": (
            "Given boxes `[(d1, d2, d3), ...]` (unlimited copies? No, each box can be rotated in 3 orientations "
            "and used AT MOST ONCE; box A can sit on B iff `wA < wB`, `lA < lB`, and we want strictly or "
            "non-strictly smaller? Use `wA <= wB and lA <= lB and hA <= hB` with sorted dimensions per box -> "
            "actually classic distinct-box `wA < wB and lA < lB` with 3 orientations per box ID). Return max stack height."
        ),
        "entrypoint": "max_box_stack_height",
        "reference_complexity": "O(n^2) time, O(n) space",
        "tags": ["dp", "lis", "3d-geometry"],
        "tests": [
            "assert max_box_stack_height([]) == 0",
            "assert max_box_stack_height([(4, 6, 7), (1, 2, 3), (4, 5, 6), (10, 12, 32)]) == 45",
            "assert max_box_stack_height([(5, 5, 5)]) == 5",
        ],
        "reasoning": (
            "1. Generate the 3 canonical base-sorted orientations `(min_side, max_side, height, box_id)` for each box.\n"
            "2. Sort orientations descending by base area `w * l` (or descending `(w, l)`): any box A fitting strictly "
            "on box B (`wA < wB and lA < lB`) MUST appear AFTER B in this order, and naturally has `box_id_A != box_id_B` "
            "because two orientations of the same box cannot have strictly smaller base in BOTH dimensions simultaneously? "
            "Wait: `(1, 2, 3)` vs `(2, 3, 1)` -> `1 < 2` and `2 < 3`! So MUST explicitly enforce `box_id_A != box_id_B`!\n"
            "3. Run `O(n^2)` LIS DP maximizing `dp[i] = h_i + max(dp[j] for j < i with w_i < w_j and l_i < l_j and id_i != id_j)`.\n"
            "4. Complexity: O(n^2) time and O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def max_box_stack_height(boxes: List[Tuple[int, int, int]]) -> int:\n"
            '    """Return max height stack using at most one orientation per box (strict base)."""\n'
            "    if not boxes:\n"
            "        return 0\n"
            "    orients: List[Tuple[int, int, int, int]] = []\n"
            "    for bid, (a, b, c) in enumerate(boxes):\n"
            "        for h, s1, s2 in ((a, b, c), (b, a, c), (c, a, b)):\n"
            "            w, l = (s1, s2) if s1 <= s2 else (s2, s1)\n"
            "            orients.append((w, l, h, bid))\n"
            "    orients.sort(key=lambda o: o[0] * o[1], reverse=True)\n\n"
            "    m = len(orients)\n"
            "    dp = [o[2] for o in orients]\n"
            "    for i in range(m):\n"
            "        wi, li, hi, bi = orients[i]\n"
            "        best_prev = 0\n"
            "        for j in range(i):\n"
            "            wj, lj, _hj, bj = orients[j]\n"
            "            if bj != bi and wi < wj and li < lj and dp[j] > best_prev:\n"
            "                best_prev = dp[j]\n"
            "        dp[i] = hi + best_prev\n"
            "    return max(dp)\n"
        ),
    },
    {
        "task_id": "algo_binary_search_median_matrix",
        "category": "binary_search",
        "difficulty": "medium",
        "title": "Median of Row-Wise Sorted Matrix (Value-Space Binary Search)",
        "prompt": (
            "Given an `R x C` matrix (where `R * C` is odd and every row is sorted ascending), return the exact "
            "median element in O(R * log(C) * log(max - min)) time and O(1) extra space."
        ),
        "entrypoint": "row_sorted_matrix_median",
        "reference_complexity": "O(R log C * log(val_range)) time, O(1) space",
        "tags": ["binary-search", "matrix", "median"],
        "tests": [
            "assert row_sorted_matrix_median([[1, 3, 5], [2, 6, 9], [3, 6, 9]]) == 5",
            "assert row_sorted_matrix_median([[1, 2, 3]]) == 2",
            "assert row_sorted_matrix_median([[-5, 0, 10], [-2, 4, 8], [1, 3, 7]]) == 3",
        ],
        "reasoning": (
            "1. Binary search the value range `[min_first_col, max_last_col]`.\n"
            "2. For candidate `mid`, count elements `<= mid` in each sorted row using `bisect_right` in O(R log C).\n"
            "3. Find the smallest value with count `>= (R * C) // 2 + 1`.\n"
            "4. Complexity: O(R log C * log(range)) time and O(1) extra space."
        ),
        "code": (
            "from bisect import bisect_right\n"
            "from typing import List\n\n\n"
            "def row_sorted_matrix_median(matrix: List[List[int]]) -> int:\n"
            '    """Find exact median of a row-sorted odd-size matrix in O(1) space."""\n'
            "    rows, cols = len(matrix), len(matrix[0])\n"
            "    lo = min(r[0] for r in matrix)\n"
            "    hi = max(r[-1] for r in matrix)\n"
            "    need = (rows * cols) // 2 + 1\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        cnt = sum(bisect_right(r, mid) for r in matrix)\n"
            "        if cnt >= need:\n"
            "            hi = mid\n"
            "        else:\n"
            "            lo = mid + 1\n"
            "    return lo\n"
        ),
    },
    {
        "task_id": "ds_persistent_versioned_array",
        "category": "data_structures",
        "difficulty": "hard",
        "title": "Persistent Copy-on-Write Segment Tree (Point Update & Versioned Range Sum)",
        "prompt": (
            "Implement `PersistentSumTree(nums: list[int])` creating initial version `0`, supporting:\n"
            "- `set_value(version: int, index: int, val: int) -> int`: returns NEW version ID with `index` updated to `val` (leaving `version` immutable!)\n"
            "- `range_sum(version: int, left: int, right: int) -> int`: inclusive sum on `version` in O(log n)."
        ),
        "entrypoint": "PersistentSumTree",
        "reference_complexity": "O(n) init, O(log n) time & space per update",
        "tags": ["persistent-ds", "segment-tree", "immutability"],
        "tests": [
            "pt = PersistentSumTree([1, 2, 3, 4]); v1 = pt.set_value(0, 1, 10); v2 = pt.set_value(v1, 3, 20); assert pt.range_sum(0, 0, 3) == 10 and pt.range_sum(v1, 0, 3) == 18 and pt.range_sum(v2, 0, 3) == 34",
            "pt = PersistentSumTree([5]); v1 = pt.set_value(0, 0, -5); assert pt.range_sum(0, 0, 0) == 5 and pt.range_sum(v1, 0, 0) == -5",
        ],
        "reasoning": (
            "1. Path-copying persistence allocates only `O(log n)` new nodes along the root-to-leaf path on each "
            "`set_value`, sharing both unchanged subtrees with the parent version!\n"
            "2. Store flat parallel node arrays `(sums, left_child, right_child)` and `roots: list[int]`.\n"
            "3. Complexity: O(n) initial build, O(log n) time and O(log n) nodes per versioned write."
        ),
        "code": (
            "from typing import List\n\n\n"
            "class PersistentSumTree:\n"
            '    """Path-copying persistent segment tree for versioned range sums."""\n\n'
            "    def __init__(self, nums: List[int]) -> None:\n"
            "        self._n = len(nums)\n"
            "        self._sum: List[int] = []\n"
            "        self._lc: List[int] = []\n"
            "        self._rc: List[int] = []\n"
            "        self._roots: List[int] = [self._build(0, self._n - 1, nums)]\n\n"
            "    def _new_node(self, val: int, l: int, r: int) -> int:\n"
            "        idx = len(self._sum)\n"
            "        self._sum.append(val)\n"
            "        self._lc.append(l)\n"
            "        self._rc.append(r)\n"
            "        return idx\n\n"
            "    def _build(self, l: int, r: int, nums: List[int]) -> int:\n"
            "        if l == r:\n"
            "            return self._new_node(nums[l], -1, -1)\n"
            "        mid = (l + r) // 2\n"
            "        ln = self._build(l, mid, nums)\n"
            "        rn = self._build(mid + 1, r, nums)\n"
            "        return self._new_node(self._sum[ln] + self._sum[rn], ln, rn)\n\n"
            "    def set_value(self, version: int, index: int, val: int) -> int:\n"
            "        def upd(node: int, l: int, r: int) -> int:\n"
            "            if l == r:\n"
            "                return self._new_node(val, -1, -1)\n"
            "            mid = (l + r) // 2\n"
            "            if index <= mid:\n"
            "                ln = upd(self._lc[node], l, mid)\n"
            "                rn = self._rc[node]\n"
            "            else:\n"
            "                ln = self._lc[node]\n"
            "                rn = upd(self._rc[node], mid + 1, r)\n"
            "            return self._new_node(self._sum[ln] + self._sum[rn], ln, rn)\n\n"
            "        new_root = upd(self._roots[version], 0, self._n - 1)\n"
            "        self._roots.append(new_root)\n"
            "        return len(self._roots) - 1\n\n"
            "    def range_sum(self, version: int, left: int, right: int) -> int:\n"
            "        def qry(node: int, l: int, r: int) -> int:\n"
            "            if left <= l and r <= right:\n"
            "                return self._sum[node]\n"
            "            mid = (l + r) // 2\n"
            "            ans = 0\n"
            "            if left <= mid:\n"
            "                ans += qry(self._lc[node], l, mid)\n"
            "            if right > mid:\n"
            "                ans += qry(self._rc[node], mid + 1, r)\n"
            "            return ans\n\n"
            "        return qry(self._roots[version], 0, self._n - 1)\n"
        ),
    },
    {
        "task_id": "algo_minimum_window_subsequence",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Minimum Window Subsequence (Shortest Contiguous Substring Containing Subsequence)",
        "prompt": (
            "Given strings `s` and `t`, return the shortest contiguous substring of `s` that contains `t` as a "
            "subsequence (preserving order; ties broken by leftmost start), or `''` if none exists."
        ),
        "entrypoint": "min_window_subsequence",
        "reference_complexity": "O(|s| * |t|) worst-case, fast greedy two-pointer",
        "tags": ["two-pointers", "dp", "strings"],
        "tests": [
            "assert min_window_subsequence('abcdebdde', 'bde') == 'bcde'",
            "assert min_window_subsequence('jmeqksfrsdcmsiwvaovztaqenprpvnbstl', 'u') == ''",
            "assert min_window_subsequence('cnhczmccqouqadqtmjjzl', 'mm') == 'mccqouqadqtm'",
            "assert min_window_subsequence('ab', '') == ''",
        ],
        "reasoning": (
            "1. Forward-backward greedy match: advance `si` across `s` matching `t[0..m-1]` to locate a valid window end `end = si`.\n"
            "2. Once all of `t` is matched, walk BACKWARD from `end` matching `t[m-1..0]` in reverse to find the "
            "tightest (rightmost) start `start` for that `end`!\n"
            "3. Record `(end - start + 1, start)` if shorter, then resume the next forward search from `start + 1`.\n"
            "4. Complexity: O(|s| * |t|) worst-case time, O(1) space."
        ),
        "code": (
            "def min_window_subsequence(s: str, t: str) -> str:\n"
            '    """Return shortest leftmost substring of s containing t as a subsequence."""\n'
            "    if not s or not t or len(t) > len(s):\n"
            "        return ''\n"
            "    n, m = len(s), len(t)\n"
            "    best_start = -1\n"
            "    best_len = n + 1\n"
            "    si = ti = 0\n"
            "    while si < n:\n"
            "        if s[si] == t[ti]:\n"
            "            ti += 1\n"
            "            if ti == m:\n"
            "                end = si\n"
            "                ti -= 1\n"
            "                while ti >= 0:\n"
            "                    if s[si] == t[ti]:\n"
            "                        ti -= 1\n"
            "                    si -= 1\n"
            "                start = si + 1\n"
            "                win_len = end - start + 1\n"
            "                if win_len < best_len:\n"
            "                    best_len = win_len\n"
            "                    best_start = start\n"
            "                ti = 0\n"
            "                si = start\n"
            "        si += 1\n"
            "    return '' if best_start == -1 else s[best_start : best_start + best_len]\n"
        ),
    },
    {
        "task_id": "algo_word_search_trie_board",
        "category": "backtracking_bitmask",
        "difficulty": "medium",
        "title": "2D Grid Multi-Word Search with Trie Pruning",
        "prompt": (
            "Given a 2D character `board` and a list of `words`, return a sorted list of all words formable by "
            "sequentially adjacent 4-way cells (without reusing a cell within one word)."
        ),
        "entrypoint": "find_words_on_board",
        "reference_complexity": "O(R * C * 4^L) worst-case with Trie + branch pruning",
        "tags": ["trie", "backtracking", "grid"],
        "tests": [
            "b = [['o','a','a','n'],['e','t','a','e'],['i','h','k','r'],['i','f','l','v']]; assert find_words_on_board(b, ['oath','pea','eat','rain']) == ['eat', 'oath']",
            "assert find_words_on_board([['a', 'b'], ['c', 'd']], ['abdc', 'acdb', 'xyz']) == ['abdc', 'acdb']",
            "assert find_words_on_board([], ['a']) == []",
        ],
        "reasoning": (
            "1. Insert all `words` into a Trie storing `word` at terminal nodes.\n"
            "2. Run DFS from every cell `(r, c)` matching `board[r][c]` in the Trie, temporarily marking cells `'#'`.\n"
            "3. Optimization: clear `node['$'] = None` upon finding a word AND prune empty Trie leaf dicts upward "
            "so already-discovered words are never re-explored!\n"
            "4. Complexity: Fast Trie-pruned DFS."
        ),
        "code": (
            "from typing import Any, Dict, List\n\n\n"
            "def find_words_on_board(board: List[List[str]], words: List[str]) -> List[str]:\n"
            '    """Find all dictionary words present on a 2D character grid via Trie DFS."""\n'
            "    if not board or not board[0] or not words:\n"
            "        return []\n"
            "    root: Dict[str, Any] = {}\n"
            "    for w in words:\n"
            "        cur = root\n"
            "        for ch in w:\n"
            "            cur = cur.setdefault(ch, {})\n"
            "        cur['$'] = w\n\n"
            "    rows, cols = len(board), len(board[0])\n"
            "    found: List[str] = []\n\n"
            "    def dfs(r: int, c: int, parent: Dict[str, Any]) -> None:\n"
            "        ch = board[r][c]\n"
            "        node = parent.get(ch)\n"
            "        if node is None:\n"
            "            return\n"
            "        word = node.pop('$', None)\n"
            "        if word is not None:\n"
            "            found.append(word)\n"
            "        board[r][c] = '#'\n"
            "        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] in node:\n"
            "                dfs(nr, nc, node)\n"
            "        board[r][c] = ch\n"
            "        if not node:\n"
            "            del parent[ch]\n\n"
            "    for r in range(rows):\n"
            "        for c in range(cols):\n"
            "            if board[r][c] in root:\n"
            "                dfs(r, c, root)\n"
            "    found.sort()\n"
            "    return found\n"
        ),
    },
    {
        "task_id": "sys_consistent_hash_bounded_loads",
        "category": "systems_design",
        "difficulty": "hard",
        "title": "Consistent Hashing with Bounded Loads (Mirrokni-Thorup-Zadimoghaddam)",
        "prompt": (
            "Implement `BoundedConsistentHasher(nodes: list[str], total_keys: int, epsilon: float = 0.25, replicas: int = 32)` "
            "assigning each key via `assign(key: str) -> str` clockwise on a SHA-256 ring, skipping any node "
            "whose current assigned count reaches `cap = math.ceil((1 + epsilon) * total_keys / len(nodes))`."
        ),
        "entrypoint": "BoundedConsistentHasher",
        "reference_complexity": "O(log(NR)) typical assign, strict max load <= cap",
        "tags": ["distributed-systems", "consistent-hashing", "load-balancing"],
        "tests": [
            "h = BoundedConsistentHasher(['s1', 's2', 's3', 's4'], 100, epsilon=0.25); counts = {}; [counts.__setitem__(n, counts.get(n, 0) + 1) for n in (h.assign(f'k{i}') for i in range(100))]; assert sum(counts.values()) == 100 and max(counts.values()) <= 32",
            "h = BoundedConsistentHasher(['solo'], 10, epsilon=0.0); assert all(h.assign(f'x{i}') == 'solo' for i in range(10))",
        ],
        "reasoning": (
            "1. Standard consistent hashing can overload hot shards. Consistent Hashing with Bounded Loads (used by "
            "Vimeo/HAProxy) caps every server at `ceil((1 + eps) * avg_load)`.\n"
            "2. Start at `bisect_left(keys, hash(key))` and walk clockwise around the ring until finding the first "
            "physical node with `load[node] < cap`, incrementing its load on assignment.\n"
            "3. Complexity: O(log(NR) + probe_steps) per assignment."
        ),
        "code": (
            "import bisect\n"
            "import hashlib\n"
            "import math\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "class BoundedConsistentHasher:\n"
            '    """Consistent hash ring enforcing per-node bounded capacity caps."""\n\n'
            "    def __init__(self, nodes: List[str], total_keys: int, epsilon: float = 0.25, replicas: int = 32) -> None:\n"
            "        if not nodes:\n"
            "            raise ValueError('nodes must be non-empty')\n"
            "        self._cap = max(1, math.ceil((1.0 + epsilon) * max(1, total_keys) / len(nodes)))\n"
            "        self._loads: Dict[str, int] = {n: 0 for n in nodes}\n"
            "        ring: List[Tuple[int, str]] = []\n"
            "        for n in nodes:\n"
            "            for i in range(replicas):\n"
            "                dig = hashlib.sha256(f'{n}#{i}'.encode('utf-8')).digest()\n"
            "                ring.append((int.from_bytes(dig[:8], 'big'), n))\n"
            "        ring.sort()\n"
            "        self._keys = [k for k, _n in ring]\n"
            "        self._nodes = [n for _k, n in ring]\n\n"
            "    def assign(self, key: str) -> str:\n"
            "        dig = hashlib.sha256(key.encode('utf-8')).digest()\n"
            "        h = int.from_bytes(dig[:8], 'big')\n"
            "        start = bisect.bisect_left(self._keys, h) % len(self._keys)\n"
            "        m = len(self._keys)\n"
            "        for off in range(m):\n"
            "            node = self._nodes[(start + off) % m]\n"
            "            if self._loads[node] < self._cap:\n"
            "                self._loads[node] += 1\n"
            "                return node\n"
            "        raise RuntimeError('All nodes reached bounded load capacity')\n"
        ),
    },
    {
        "task_id": "sys_lww_element_set_crdt",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "LWW-Element-Set CRDT (Bias-Controlled Add/Remove Replication)",
        "prompt": (
            "Implement `LWWElementSet` supporting `add(elem: str, ts: int)`, `remove(elem: str, ts: int)`, "
            "`contains(elem: str) -> bool` (`add_ts >= remove_ts` -> add-wins tie-break), `elements() -> list[str]` "
            "(sorted), and `merge(other: LWWElementSet) -> LWWElementSet` taking coordinate-wise max timestamps."
        ),
        "entrypoint": "LWWElementSet",
        "reference_complexity": "O(1) add/remove/contains, O(|A| + |B|) merge",
        "tags": ["distributed-systems", "crdt", "lww-set"],
        "tests": [
            "a = LWWElementSet(); b = LWWElementSet(); a.add('x', 10); b.add('x', 5); b.remove('x', 8); m = a.merge(b); assert m.contains('x') is True",
            "a = LWWElementSet(); a.add('x', 5); a.remove('x', 5); assert a.contains('x') is True",  # add-wins tie
            "a = LWWElementSet(); a.add('x', 5); a.remove('x', 6); assert a.elements() == []",
        ],
        "reasoning": (
            "1. An LWW-Element-Set stores two max-timestamp maps: `add_set[elem]` and `remove_set[elem]`.\n"
            "2. Membership predicate (add-wins on equal timestamps): `elem in add_set and add_set[elem] >= remove_set.get(elem, -1)`.\n"
            "3. Merging two replicas takes `max` per element in both `add_set` and `remove_set`, forming a pure "
            "commutative/associative/idempotent join-semilattice.\n"
            "4. Complexity: O(1) per update/lookup, O(|A| + |B|) merge."
        ),
        "code": (
            "from typing import Dict, List\n\n\n"
            "class LWWElementSet:\n"
            '    """Last-Writer-Wins Element Set CRDT with add-wins tie-breaking."""\n\n'
            "    def __init__(\n"
            "        self,\n"
            "        adds: Dict[str, int] | None = None,\n"
            "        rems: Dict[str, int] | None = None,\n"
            "    ) -> None:\n"
            "        self._add: Dict[str, int] = dict(adds or {})\n"
            "        self._rem: Dict[str, int] = dict(rems or {})\n\n"
            "    def add(self, elem: str, ts: int) -> None:\n"
            "        if ts > self._add.get(elem, -1):\n"
            "            self._add[elem] = ts\n\n"
            "    def remove(self, elem: str, ts: int) -> None:\n"
            "        if ts > self._rem.get(elem, -1):\n"
            "            self._rem[elem] = ts\n\n"
            "    def contains(self, elem: str) -> bool:\n"
            "        if elem not in self._add:\n"
            "            return False\n"
            "        return self._add[elem] >= self._rem.get(elem, -1)\n\n"
            "    def elements(self) -> List[str]:\n"
            "        return sorted(e for e in self._add if self.contains(e))\n\n"
            "    def merge(self, other: 'LWWElementSet') -> 'LWWElementSet':\n"
            "        merged_a = {k: max(self._add.get(k, -1), other._add.get(k, -1)) for k in (self._add.keys() | other._add.keys())}\n"
            "        merged_r = {k: max(self._rem.get(k, -1), other._rem.get(k, -1)) for k in (self._rem.keys() | other._rem.keys())}\n"
            "        return LWWElementSet(merged_a, merged_r)\n"
        ),
    },
    {
        "task_id": "algo_monotonic_stack_sum_subarray_mins",
        "category": "monotonic_stack",
        "difficulty": "medium",
        "title": "Sum of Subarray Minimums Modulo 10^9 + 7",
        "prompt": (
            "Given an integer list `arr`, return the sum of `min(subarray)` across ALL contiguous non-empty "
            "subarrays of `arr`, modulo `10**9 + 7`, in O(n) time."
        ),
        "entrypoint": "sum_subarray_mins",
        "reference_complexity": "O(n) time and space",
        "tags": ["monotonic-stack", "contribution-technique", "arrays"],
        "tests": [
            "assert sum_subarray_mins([]) == 0",
            "assert sum_subarray_mins([3, 1, 2, 4]) == 17",
            "assert sum_subarray_mins([11, 81, 94, 43, 3]) == 444",
            "assert sum_subarray_mins([5, 5, 5]) == 30",
        ],
        "reasoning": (
            "1. Contribution technique: count how many subarrays have `arr[i]` as their minimum without double-counting duplicates!\n"
            "2. Asymmetric tie-breaking: find `prev_less[i]` = nearest index `< i` with `arr[j] < arr[i]` (STRICT `<`) "
            "and `next_le[i]` = nearest index `> i` with `arr[k] <= arr[i]` (NON-STRICT `<=`).\n"
            "3. Then `arr[i]` is the leftmost minimum of `(i - prev_less[i]) * (next_le[i] - i)` subarrays!\n"
            "4. A single increasing monotonic stack with sentinel `-inf` computes both boundaries in one O(n) pass!\n"
            "5. Complexity: O(n) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def sum_subarray_mins(arr: List[int]) -> int:\n"
            '    """Compute sum of min(subarray) over all contiguous subarrays mod 1e9+7 in O(n)."""\n'
            "    if not arr:\n"
            "        return 0\n"
            "    mod = 1_000_000_007\n"
            "    n = len(arr)\n"
            "    stack: List[int] = []\n"
            "    total = 0\n"
            "    for i in range(n + 1):\n"
            "        cur = arr[i] if i < n else -(10**18)\n"
            "        while stack and arr[stack[-1]] >= cur:\n"
            "            mid = stack.pop()\n"
            "            left = stack[-1] if stack else -1\n"
            "            cnt = (mid - left) * (i - mid)\n"
            "            total = (total + arr[mid] * cnt) % mod\n"
            "        stack.append(i)\n"
            "    return total\n"
        ),
    },
    {
        "task_id": "algo_rabin_karp_multi_pattern_len",
        "category": "strings",
        "difficulty": "medium",
        "title": "Longest Common Substring of Two Strings (Binary Search + Rolling Hash)",
        "prompt": (
            "Given two strings `a` and `b`, return the length of their longest common contiguous substring "
            "in O((|a| + |b|) log(min(|a|, |b|))) time."
        ),
        "entrypoint": "longest_common_substring_len",
        "reference_complexity": "O((n + m) log(min(n, m))) time, O(n) space",
        "tags": ["strings", "rolling-hash", "binary-search"],
        "tests": [
            "assert longest_common_substring_len('abcdef', 'zcdemf') == 3",
            "assert longest_common_substring_len('abc', 'def') == 0",
            "assert longest_common_substring_len('', 'abc') == 0",
            "assert longest_common_substring_len('aaaaa', 'aaa') == 3",
        ],
        "reasoning": (
            "1. Monotonicity: if a common substring of length `L` exists, one of length `L - 1` exists.\n"
            "2. Binary search `L` in `[1, min(len(a), len(b))]`: insert all length-`L` double rolling hashes of "
            "the shorter string into a `set`, then slide the length-`L` window over the other string checking membership.\n"
            "3. Double mod `(10^9 + 7, 10^9 + 9)` eliminates false collisions.\n"
            "4. Complexity: O((|a| + |b|) log(min(|a|, |b|))) time."
        ),
        "code": (
            "from typing import Set, Tuple\n\n\n"
            "def longest_common_substring_len(a: str, b: str) -> int:\n"
            '    """Return length of longest common contiguous substring via binary search + hash."""\n'
            "    if not a or not b:\n"
            "        return 0\n"
            "    if len(a) > len(b):\n"
            "        a, b = b, a\n"
            "    ca = [ord(c) for c in a]\n"
            "    cb = [ord(c) for c in b]\n"
            "    m1, m2 = 1_000_000_007, 1_000_000_009\n"
            "    b1, b2 = 911382323, 972663749\n\n"
            "    def has_common(length: int) -> bool:\n"
            "        p1 = pow(b1, length - 1, m1)\n"
            "        p2 = pow(b2, length - 1, m2)\n"
            "        h1 = h2 = 0\n"
            "        for i in range(length):\n"
            "            h1 = (h1 * b1 + ca[i]) % m1\n"
            "            h2 = (h2 * b2 + ca[i]) % m2\n"
            "        seen: Set[Tuple[int, int]] = {(h1, h2)}\n"
            "        for i in range(length, len(ca)):\n"
            "            h1 = ((h1 - ca[i - length] * p1) * b1 + ca[i]) % m1\n"
            "            h2 = ((h2 - ca[i - length] * p2) * b2 + ca[i]) % m2\n"
            "            seen.add((h1, h2))\n\n"
            "        h1 = h2 = 0\n"
            "        for i in range(length):\n"
            "            h1 = (h1 * b1 + cb[i]) % m1\n"
            "            h2 = (h2 * b2 + cb[i]) % m2\n"
            "        if (h1, h2) in seen:\n"
            "            return True\n"
            "        for i in range(length, len(cb)):\n"
            "            h1 = ((h1 - cb[i - length] * p1) * b1 + cb[i]) % m1\n"
            "            h2 = ((h2 - cb[i - length] * p2) * b2 + cb[i]) % m2\n"
            "            if (h1, h2) in seen:\n"
            "                return True\n"
            "        return False\n\n"
            "    lo, hi = 1, len(a)\n"
            "    best = 0\n"
            "    while lo <= hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if has_common(mid):\n"
            "            best = mid\n"
            "            lo = mid + 1\n"
            "        else:\n"
            "            hi = mid - 1\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "sys_raft_wal_checksum_recovery",
        "category": "systems_design",
        "difficulty": "medium",
        "title": "Write-Ahead Log (WAL) Framed Record Encoder & Torn-Tail Recovery",
        "prompt": (
            "Implement `wal_encode_and_recover(records: list[bytes], truncate_tail_bytes: int = 0) -> list[bytes]` "
            "framing each record as `4-byte big-endian length + 4-byte CRC32 + payload`, corrupting/truncating "
            "the last `truncate_tail_bytes` bytes of the byte stream, and recovering ONLY complete checksum-valid "
            "prefix records cleanly without crashing."
        ),
        "entrypoint": "wal_encode_and_recover",
        "reference_complexity": "O(total bytes) time and space",
        "tags": ["storage", "wal", "crc32", "crash-recovery"],
        "tests": [
            "assert wal_encode_and_recover([b'put a=1', b'put b=2', b'del a'], 0) == [b'put a=1', b'put b=2', b'del a']",
            "assert wal_encode_and_recover([b'alpha', b'beta', b'gamma'], 3) == [b'alpha', b'beta']",
            "assert wal_encode_and_recover([b'only'], 10) == []",
        ],
        "reasoning": (
            "1. Crash recovery on a Write-Ahead Log stops cleanly at the first incomplete header, incomplete payload, "
            "or CRC32 checksum mismatch (indicating a torn write).\n"
            "2. Encode with `struct.pack('>II', len(rec), zlib.crc32(rec) & 0xFFFFFFFF) + rec`.\n"
            "3. Simulate crash truncation by slicing `stream[:len(stream) - truncate_tail_bytes]`.\n"
            "4. Replay sequentially verifying header bounds, payload bounds, and CRC32 before emitting each record.\n"
            "5. Complexity: O(total WAL bytes) time and space."
        ),
        "code": (
            "import struct\n"
            "import zlib\n"
            "from typing import List\n\n\n"
            "def wal_encode_and_recover(records: List[bytes], truncate_tail_bytes: int = 0) -> List[bytes]:\n"
            '    """Frame WAL records with length+CRC32, truncate tail, and recover valid prefix."""\n'
            "    buf = bytearray()\n"
            "    for rec in records:\n"
            "        crc = zlib.crc32(rec) & 0xFFFFFFFF\n"
            "        buf.extend(struct.pack('>II', len(rec), crc))\n"
            "        buf.extend(rec)\n"
            "    if truncate_tail_bytes > 0:\n"
            "        cut = max(0, len(buf) - truncate_tail_bytes)\n"
            "        del buf[cut:]\n\n"
            "    recovered: List[bytes] = []\n"
            "    pos = 0\n"
            "    n = len(buf)\n"
            "    while pos + 8 <= n:\n"
            "        length, exp_crc = struct.unpack_from('>II', buf, pos)\n"
            "        pos += 8\n"
            "        if pos + length > n:\n"
            "            break\n"
            "        payload = bytes(buf[pos : pos + length])\n"
            "        if (zlib.crc32(payload) & 0xFFFFFFFF) != exp_crc:\n"
            "            break\n"
            "        recovered.append(payload)\n"
            "        pos += length\n"
            "    return recovered\n"
        ),
    },
]
