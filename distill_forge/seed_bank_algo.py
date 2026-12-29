"""Curated high-craft algorithm seed tasks & reference CoT solutions (Part 1: 15 problems).

Covers: Dynamic Programming, Binary Search on Answer, Monotonic Stack/Queue,
Sliding Window, Greedy Scheduling, Intervals, Trees, and Number Theory.
"""

from __future__ import annotations

from typing import Any

ALGO_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "algo_lis_reconstruction",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Longest Strictly Increasing Subsequence Reconstruction",
        "prompt": (
            "Given a list of integers `nums`, return one actual longest strictly increasing "
            "subsequence (not just its length). If multiple exist of maximum length, return any "
            "valid strictly increasing subsequence of maximum length. For an empty list, return `[]`."
        ),
        "entrypoint": "longest_increasing_subsequence",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["dp", "patience-sorting", "binary-search", "reconstruction"],
        "tests": [
            "assert longest_increasing_subsequence([]) == []",
            "assert longest_increasing_subsequence([7]) == [7]",
            "assert longest_increasing_subsequence([5, 4, 3, 2, 1]) in ([5], [4], [3], [2], [1])",
            "res = longest_increasing_subsequence([10, 9, 2, 5, 3, 7, 101, 18]); assert len(res) == 4 and all(a < b for a, b in zip(res, res[1:]))",
            "res = longest_increasing_subsequence([0, 1, 0, 3, 2, 3]); assert len(res) == 4 and all(a < b for a, b in zip(res, res[1:]))",
            "res = longest_increasing_subsequence([3, 3, 3, 3]); assert res == [3]",
        ],
        "reasoning": (
            "1. Naive DP takes O(n^2) time by checking all j < i for each element. To hit O(n log n), "
            "we use patience sorting with binary search (bisect_left) on `tails`, where `tails[k]` stores "
            "the smallest possible tail value of any strictly increasing subsequence of length k + 1.\n"
            "2. Key invariant: `tails` is always strictly increasing, so `bisect_left(tails, x)` finds the "
            "first pile whose tail >= x. Using `bisect_left` (not `bisect_right`) enforces strict inequality "
            "when duplicates appear.\n"
            "3. Reconstruction subtlety: `tails` itself is NOT guaranteed to be a valid subsequence because "
            "later smaller elements overwrite earlier piles. Therefore we track two parallel arrays: "
            "`tail_idx[k]` (the index in `nums` of the element currently at `tails[k]`) and `prev[i]` "
            "(the predecessor index of `nums[i]` in the optimal subsequence ending at i). When placing `nums[i]` "
            "at position `pos`, its predecessor is `tail_idx[pos - 1]` if `pos > 0` else `-1`.\n"
            "4. Edge cases: empty input returns `[]`; all-equal or strictly decreasing arrays produce length 1.\n"
            "5. Complexity: Each element executes one O(log n) binary search and O(1) parent link write -> "
            "O(n log n) time and O(n) space."
        ),
        "code": (
            "from bisect import bisect_left\n"
            "from typing import List\n\n\n"
            "def longest_increasing_subsequence(nums: List[int]) -> List[int]:\n"
            '    """Return one longest strictly increasing subsequence in O(n log n) time."""\n'
            "    if not nums:\n"
            "        return []\n\n"
            "    tails: List[int] = []\n"
            "    tail_idx: List[int] = []\n"
            "    prev: List[int] = [-1] * len(nums)\n\n"
            "    for i, x in enumerate(nums):\n"
            "        pos = bisect_left(tails, x)\n"
            "        if pos == len(tails):\n"
            "            tails.append(x)\n"
            "            tail_idx.append(i)\n"
            "        else:\n"
            "            tails[pos] = x\n"
            "            tail_idx[pos] = i\n"
            "        if pos > 0:\n"
            "            prev[i] = tail_idx[pos - 1]\n\n"
            "    seq: List[int] = []\n"
            "    cur = tail_idx[-1]\n"
            "    while cur != -1:\n"
            "        seq.append(nums[cur])\n"
            "        cur = prev[cur]\n"
            "    seq.reverse()\n"
            "    return seq\n"
        ),
    },
    {
        "task_id": "algo_edit_distance_weighted",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Weighted Levenshtein Edit Distance (Space-Optimized)",
        "prompt": (
            "Compute the minimum cost to transform string `src` into string `dst` given non-negative "
            "operation costs `insert_cost`, `delete_cost`, and `replace_cost`. Matching characters cost 0."
        ),
        "entrypoint": "weighted_edit_distance",
        "reference_complexity": "O(m * n) time, O(min(m, n)) space",
        "tags": ["dp", "strings", "space-optimization"],
        "tests": [
            "assert weighted_edit_distance('', '', 1, 1, 1) == 0",
            "assert weighted_edit_distance('abc', '', 2, 3, 5) == 9",
            "assert weighted_edit_distance('', 'xyz', 2, 3, 5) == 6",
            "assert weighted_edit_distance('kitten', 'sitting', 1, 1, 1) == 3",
            "assert weighted_edit_distance('abc', 'adc', 1, 1, 10) == 2",
            "assert weighted_edit_distance('intention', 'execution', 1, 1, 1) == 5",
        ],
        "reasoning": (
            "1. State definition: let `dp[i][j]` be the minimum cost to convert `src[:i]` into `dst[:j]`.\n"
            "2. Recurrence: if `src[i-1] == dst[j-1]`, cost is `dp[i-1][j-1]`. Otherwise we take the minimum of:\n"
            "   - delete `src[i-1]`: `dp[i-1][j] + delete_cost`\n"
            "   - insert `dst[j-1]`: `dp[i][j-1] + insert_cost`\n"
            "   - replace `src[i-1] -> dst[j-1]`: `dp[i-1][j-1] + replace_cost`\n"
            "   Notice that if `replace_cost > insert_cost + delete_cost`, the min automatically prefers delete+insert.\n"
            "3. Space optimization: row `i` depends only on row `i-1` and the current row's left cell. "
            "If `len(dst) > len(src)`, we can transpose the problem by swapping `src`/`dst` AND swapping "
            "`insert_cost`/`delete_cost` so the DP vector always has length `min(m, n) + 1`.\n"
            "4. Edge cases: empty `src`, empty `dst`, both empty, expensive replacement.\n"
            "5. Complexity: O(m * n) time, O(min(m, n)) space."
        ),
        "code": (
            "def weighted_edit_distance(\n"
            "    src: str,\n"
            "    dst: str,\n"
            "    insert_cost: int = 1,\n"
            "    delete_cost: int = 1,\n"
            "    replace_cost: int = 1,\n"
            ") -> int:\n"
            '    """Compute minimum weighted edit distance using O(min(m, n)) space."""\n'
            "    if len(dst) > len(src):\n"
            "        src, dst = dst, src\n"
            "        insert_cost, delete_cost = delete_cost, insert_cost\n\n"
            "    m, n = len(src), len(dst)\n"
            "    prev = [j * insert_cost for j in range(n + 1)]\n\n"
            "    for i in range(1, m + 1):\n"
            "        curr = [i * delete_cost] + [0] * n\n"
            "        sc = src[i - 1]\n"
            "        for j in range(1, n + 1):\n"
            "            if sc == dst[j - 1]:\n"
            "                curr[j] = prev[j - 1]\n"
            "            else:\n"
            "                curr[j] = min(\n"
            "                    prev[j] + delete_cost,\n"
            "                    curr[j - 1] + insert_cost,\n"
            "                    prev[j - 1] + replace_cost,\n"
            "                )\n"
            "        prev = curr\n"
            "    return prev[n]\n"
        ),
    },
    {
        "task_id": "algo_largest_rectangle_histogram",
        "category": "monotonic_stack",
        "difficulty": "hard",
        "title": "Largest Rectangle Area in Histogram",
        "prompt": (
            "Given a list of non-negative integers `heights` representing bar heights of width 1 "
            "in a histogram, return the area of the largest axis-aligned rectangle contained within it."
        ),
        "entrypoint": "largest_rectangle_area",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["monotonic-stack", "array", "histogram"],
        "tests": [
            "assert largest_rectangle_area([]) == 0",
            "assert largest_rectangle_area([0, 0, 0]) == 0",
            "assert largest_rectangle_area([5]) == 5",
            "assert largest_rectangle_area([2, 1, 5, 6, 2, 3]) == 10",
            "assert largest_rectangle_area([2, 4]) == 4",
            "assert largest_rectangle_area([4, 2, 0, 3, 2, 5]) == 6",
        ],
        "reasoning": (
            "1. Every maximal rectangle has its height equal to some bar `heights[k]` and extends left "
            "to the first bar strictly shorter than `heights[k]` and right to the first bar strictly shorter.\n"
            "2. Maintain a strictly increasing monotonic stack of `(start_index, height)` or indices. Using "
            "indices with a sentinel `0` appended at the end flushes every remaining bar cleanly without "
            "duplicate post-loop cleanup code.\n"
            "3. Loop invariant: the stack holds indices with non-decreasing heights. When the incoming bar `h` "
            "at index `i` is strictly less than `heights[stack[-1]]`, the popped bar `mid` has right boundary "
            "`i` and left boundary `stack[-1]` (or `-1` if stack is now empty), giving width `i - left - 1`.\n"
            "4. Edge cases: empty list, single bar, all zeros, strictly increasing or decreasing arrays.\n"
            "5. Complexity: Each bar is pushed once and popped at most once -> O(n) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def largest_rectangle_area(heights: List[int]) -> int:\n"
            '    """Compute maximum rectangular area in a histogram via monotonic stack."""\n'
            "    if not heights:\n"
            "        return 0\n"
            "    stack: List[int] = []\n"
            "    best = 0\n"
            "    n = len(heights)\n"
            "    for i in range(n + 1):\n"
            "        cur_h = heights[i] if i < n else 0\n"
            "        while stack and heights[stack[-1]] > cur_h:\n"
            "            h = heights[stack.pop()]\n"
            "            left = stack[-1] if stack else -1\n"
            "            width = i - left - 1\n"
            "            area = h * width\n"
            "            if area > best:\n"
            "                best = area\n"
            "        stack.append(i)\n"
            "    return best\n"
        ),
    },
    {
        "task_id": "algo_sliding_window_maximum",
        "category": "monotonic_queue",
        "difficulty": "hard",
        "title": "Sliding Window Maximum via Monotonic Deque",
        "prompt": (
            "Given an integer array `nums` and a window size `k` (`k >= 1`), return a list of the "
            "maximum value in each contiguous subarray of length `k`. If `nums` is empty or `k > len(nums)`, "
            "return `[]`."
        ),
        "entrypoint": "sliding_window_max",
        "reference_complexity": "O(n) time, O(k) space",
        "tags": ["deque", "monotonic-queue", "sliding-window"],
        "tests": [
            "assert sliding_window_max([], 3) == []",
            "assert sliding_window_max([1, 2], 5) == []",
            "assert sliding_window_max([4, 2, 7], 1) == [4, 2, 7]",
            "assert sliding_window_max([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]",
            "assert sliding_window_max([9, 8, 7, 6, 5], 2) == [9, 8, 7, 6]",
            "assert sliding_window_max([2, 2, 2, 2], 3) == [2, 2]",
        ],
        "reasoning": (
            "1. A heap-based sliding window takes O(n log k) time. To reach optimal O(n), observe that "
            "if index `j < i` and `nums[j] <= nums[i]`, then `nums[j]` can NEVER be the maximum of any "
            "window containing `i`, because `i` is both larger-or-equal and expires later.\n"
            "2. Maintain a `collections.deque` of candidate indices whose values are strictly decreasing "
            "from front to back.\n"
            "3. At each index `i`:\n"
            "   - Pop indices from the back while `nums[dq[-1]] <= nums[i]`.\n"
            "   - Append `i` to the back.\n"
            "   - Pop from the front if `dq[0] <= i - k` (expired out of window).\n"
            "   - Once `i >= k - 1`, `nums[dq[0]]` is the exact window maximum.\n"
            "4. Edge cases: empty list, `k <= 0` or `k > len(nums)`, `k == 1`, negative values, duplicates.\n"
            "5. Complexity: Every index enters and leaves the deque at most once -> O(n) time, O(k) space."
        ),
        "code": (
            "from collections import deque\n"
            "from typing import Deque, List\n\n\n"
            "def sliding_window_max(nums: List[int], k: int) -> List[int]:\n"
            '    """Return max of every length-k window using a decreasing monotonic deque."""\n'
            "    if not nums or k <= 0 or k > len(nums):\n"
            "        return []\n"
            "    dq: Deque[int] = deque()\n"
            "    out: List[int] = []\n"
            "    for i, val in enumerate(nums):\n"
            "        while dq and nums[dq[-1]] <= val:\n"
            "            dq.pop()\n"
            "        dq.append(i)\n"
            "        if dq[0] <= i - k:\n"
            "            dq.popleft()\n"
            "        if i >= k - 1:\n"
            "            out.append(nums[dq[0]])\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "algo_binary_search_split_array",
        "category": "binary_search",
        "difficulty": "hard",
        "title": "Split Array Largest Sum (Binary Search on Answer)",
        "prompt": (
            "Given a non-empty list of non-negative integers `nums` and an integer `k` (`1 <= k <= len(nums)`), "
            "partition `nums` into `k` non-empty contiguous subarrays so that the largest subarray sum is minimized. "
            "Return that minimized largest sum."
        ),
        "entrypoint": "split_array_min_largest_sum",
        "reference_complexity": "O(n log(sum(nums))) time, O(1) space",
        "tags": ["binary-search-on-answer", "greedy", "partition"],
        "tests": [
            "assert split_array_min_largest_sum([7, 2, 5, 10, 8], 2) == 18",
            "assert split_array_min_largest_sum([1, 2, 3, 4, 5], 2) == 9",
            "assert split_array_min_largest_sum([1, 4, 4], 3) == 4",
            "assert split_array_min_largest_sum([0, 0, 0], 2) == 0",
            "assert split_array_min_largest_sum([10], 1) == 10",
            "assert split_array_min_largest_sum([2, 3, 1, 2, 4, 3], 5) == 4",
        ],
        "reasoning": (
            "1. Notice monotonicity: if `nums` can be partitioned into <= k contiguous subarrays each "
            "with sum <= M, then it is also feasible for any M' > M. This monotonicity lets us binary "
            "search over the answer space `[max(nums), sum(nums)]`.\n"
            "2. Feasibility predicate `can_split(limit)`: greedily accumulate elements into the current "
            "subarray until adding the next element would exceed `limit`, at which point start a new "
            "subarray. Because all numbers are non-negative, greedy packing minimizes the number of pieces.\n"
            "3. Invariant: `lo` is always <= true optimum and `hi` is always feasible. When `lo == hi`, "
            "we have converged on the exact minimum feasible limit.\n"
            "4. Edge cases: all zeros (`lo == hi == 0`), `k == 1` (`sum(nums)`), `k == len(nums)` (`max(nums)`).\n"
            "5. Complexity: O(log(sum - max + 1)) binary search steps * O(n) greedy check = O(n log(sum(nums))) time, O(1) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def split_array_min_largest_sum(nums: List[int], k: int) -> int:\n"
            '    """Minimize the maximum subarray sum across k contiguous partitions."""\n'
            "    lo = max(nums)\n"
            "    hi = sum(nums)\n\n"
            "    def feasible(limit: int) -> bool:\n"
            "        pieces = 1\n"
            "        running = 0\n"
            "        for x in nums:\n"
            "            if running + x > limit:\n"
            "                pieces += 1\n"
            "                running = x\n"
            "                if pieces > k:\n"
            "                    return False\n"
            "            else:\n"
            "                running += x\n"
            "        return True\n\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if feasible(mid):\n"
            "            hi = mid\n"
            "        else:\n"
            "            lo = mid + 1\n"
            "    return lo\n"
        ),
    },
    {
        "task_id": "algo_weighted_interval_scheduling",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Weighted Interval Scheduling Maximum Profit",
        "prompt": (
            "Given a list of jobs as `(start, end, profit)` tuples where `start < end` and `profit >= 0`, "
            "return the maximum total profit obtainable from a non-overlapping subset of jobs. "
            "A job ending at time `t` may be followed by a job starting at time `t`."
        ),
        "entrypoint": "max_weighted_interval_profit",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["dp", "binary-search", "intervals", "scheduling"],
        "tests": [
            "assert max_weighted_interval_profit([]) == 0",
            "assert max_weighted_interval_profit([(1, 3, 50)]) == 50",
            "assert max_weighted_interval_profit([(1, 3, 50), (2, 4, 10), (3, 5, 40), (3, 6, 70)]) == 120",
            "assert max_weighted_interval_profit([(1, 2, 20), (2, 3, 20), (3, 4, 20)]) == 60",
            "assert max_weighted_interval_profit([(1, 10, 100), (2, 3, 30), (4, 5, 30), (6, 7, 30)]) == 100",
            "assert max_weighted_interval_profit([(1, 4, 5), (2, 5, 6), (4, 6, 5)]) == 10",
        ],
        "reasoning": (
            "1. Sort jobs by ascending `end` time. Let `dp[i]` be the maximum profit achievable using "
            "only the first `i` sorted jobs (`dp[0] = 0`).\n"
            "2. For job `i` (0-indexed `i - 1`) with `(s, e, p)`, we either skip it (`dp[i-1]`) or take it "
            "together with the best profit among all jobs whose `end <= s`.\n"
            "3. Because `ends` is sorted, `bisect_right(ends, s)` gives the count `prev_idx` of jobs ending "
            "at or before `s`. Thus `dp[i] = max(dp[i-1], dp[prev_idx] + p)`.\n"
            "4. Edge cases: empty input returns 0; touching intervals (`end == next_start`) are allowed and "
            "handled cleanly by `bisect_right`.\n"
            "5. Complexity: Sorting takes O(n log n), and each of n transitions performs one O(log n) binary "
            "search -> O(n log n) time and O(n) space."
        ),
        "code": (
            "from bisect import bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def max_weighted_interval_profit(jobs: List[Tuple[int, int, int]]) -> int:\n"
            '    """Compute max profit from non-overlapping weighted intervals."""\n'
            "    if not jobs:\n"
            "        return 0\n"
            "    sorted_jobs = sorted(jobs, key=lambda j: (j[1], j[0]))\n"
            "    ends = [j[1] for j in sorted_jobs]\n"
            "    dp = [0] * (len(sorted_jobs) + 1)\n"
            "    for i, (start, _end, profit) in enumerate(sorted_jobs, start=1):\n"
            "        prev = bisect_right(ends, start, 0, i - 1)\n"
            "        take = dp[prev] + profit\n"
            "        dp[i] = take if take > dp[i - 1] else dp[i - 1]\n"
            "    return dp[-1]\n"
        ),
    },
    {
        "task_id": "algo_min_window_substring",
        "category": "sliding_window",
        "difficulty": "hard",
        "title": "Minimum Window Substring",
        "prompt": (
            "Given strings `s` and `t`, return the shortest contiguous substring of `s` that contains "
            "every character in `t` with at least its multiplicity in `t`. Return `''` if no such window exists."
        ),
        "entrypoint": "min_window_substring",
        "reference_complexity": "O(|s| + |t|) time, O(|alphabet|) space",
        "tags": ["sliding-window", "hash-map", "two-pointers"],
        "tests": [
            "assert min_window_substring('ADOBECODEBANC', 'ABC') == 'BANC'",
            "assert min_window_substring('a', 'a') == 'a'",
            "assert min_window_substring('a', 'aa') == ''",
            "assert min_window_substring('', 'a') == ''",
            "assert min_window_substring('ab', '') == ''",
            "assert min_window_substring('aaflslflsldkalskaaa', 'aaa') == 'aaa'",
        ],
        "reasoning": (
            "1. Track character requirements using `need = Counter(t)` and an integer `missing = len(t)` "
            "counting how many total required character slots are still unmet in the current window `[left, right]`.\n"
            "2. Expand `right` across `s`: whenever `need[ch] > 0`, decrement `missing`; always decrement `need[ch]` "
            "(extra occurrences go negative, recording surplus).\n"
            "3. Once `missing == 0`, the window covers `t`. Contract `left` greedily while `need[s[left]] < 0` "
            "(meaning `s[left]` is either irrelevant or present in surplus). Update the best slice `(best_l, best_r)`, "
            "then pop `s[left]` (`need[s[left]] += 1; missing += 1; left += 1`) to search for a shorter window.\n"
            "4. Edge cases: empty `s` or `t`, `len(t) > len(s)`, repeated characters in `t`.\n"
            "5. Complexity: Both `left` and `right` advance monotonically at most |s| times -> O(|s| + |t|) time, "
            "O(distinct chars) space."
        ),
        "code": (
            "from collections import Counter\n\n\n"
            "def min_window_substring(s: str, t: str) -> str:\n"
            '    """Find the minimum substring of s covering all characters of t with multiplicity."""\n'
            "    if not s or not t or len(t) > len(s):\n"
            "        return ''\n"
            "    need = Counter(t)\n"
            "    missing = len(t)\n"
            "    left = 0\n"
            "    best_start = 0\n"
            "    best_len = len(s) + 1\n\n"
            "    for right, ch in enumerate(s):\n"
            "        if need[ch] > 0:\n"
            "            missing -= 1\n"
            "        need[ch] -= 1\n\n"
            "        if missing == 0:\n"
            "            while left <= right and need[s[left]] < 0:\n"
            "                need[s[left]] += 1\n"
            "                left += 1\n"
            "            win_len = right - left + 1\n"
            "            if win_len < best_len:\n"
            "                best_len = win_len\n"
            "                best_start = left\n"
            "            need[s[left]] += 1\n"
            "            missing += 1\n"
            "            left += 1\n\n"
            "    return '' if best_len > len(s) else s[best_start : best_start + best_len]\n"
        ),
    },
    {
        "task_id": "algo_merge_k_sorted",
        "category": "heap_scheduling",
        "difficulty": "medium",
        "title": "Merge K Sorted Sequences with Min-Heap",
        "prompt": (
            "Given a list of `k` sorted integer lists `lists`, merge them into a single sorted list "
            "without flattening and sorting the whole array."
        ),
        "entrypoint": "merge_k_sorted_lists",
        "reference_complexity": "O(N log k) time, O(k) auxiliary space",
        "tags": ["heap", "merge", "k-way"],
        "tests": [
            "assert merge_k_sorted_lists([]) == []",
            "assert merge_k_sorted_lists([[], []]) == []",
            "assert merge_k_sorted_lists([[1, 4, 5], [1, 3, 4], [2, 6]]) == [1, 1, 2, 3, 4, 4, 5, 6]",
            "assert merge_k_sorted_lists([[-5, 0, 5], [-10, 10]]) == [-10, -5, 0, 5, 10]",
            "assert merge_k_sorted_lists([[42]]) == [42]",
        ],
        "reasoning": (
            "1. Flattening all N elements and sorting costs O(N log N). When k << N, a k-way min-heap "
            "exploits the pre-sorted order of each input list to run in O(N log k) time.\n"
            "2. Seed the heap with `(seq[0], list_idx, 0)` for every non-empty sequence. Including `list_idx` "
            "breaks ties deterministically and avoids comparing non-comparable objects if extended later.\n"
            "3. Repeatedly pop the global minimum `(val, li, ei)`, append `val` to output, and if `ei + 1 < len(lists[li])` "
            "push `(lists[li][ei + 1], li, ei + 1)`.\n"
            "4. Edge cases: empty outer list, empty inner lists, negative values, duplicates.\n"
            "5. Complexity: Heap size is at most k -> each of N pops/pushes costs O(log k), total O(N log k) time "
            "and O(k) heap space (excluding output)."
        ),
        "code": (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def merge_k_sorted_lists(lists: List[List[int]]) -> List[int]:\n"
            '    """Merge k sorted lists into one sorted list in O(N log k) time."""\n'
            "    heap: List[Tuple[int, int, int]] = []\n"
            "    for li, seq in enumerate(lists):\n"
            "        if seq:\n"
            "            heapq.heappush(heap, (seq[0], li, 0))\n"
            "    merged: List[int] = []\n"
            "    while heap:\n"
            "        val, li, ei = heapq.heappop(heap)\n"
            "        merged.append(val)\n"
            "        nxt = ei + 1\n"
            "        if nxt < len(lists[li]):\n"
            "            heapq.heappush(heap, (lists[li][nxt], li, nxt))\n"
            "    return merged\n"
        ),
    },
    {
        "task_id": "algo_meeting_rooms_min",
        "category": "intervals_greedy",
        "difficulty": "medium",
        "title": "Minimum Concurrent Resources for Intervals",
        "prompt": (
            "Given a list of half-open intervals `[start, end)` (`start < end`), return the minimum "
            "number of concurrent rooms/workers needed so no two overlapping intervals share a room. "
            "Intervals touching at an endpoint (`[1, 3)` and `[3, 5)`) do not overlap."
        ),
        "entrypoint": "min_meeting_rooms",
        "reference_complexity": "O(n log n) time, O(n) space",
        "tags": ["sweep-line", "intervals", "greedy"],
        "tests": [
            "assert min_meeting_rooms([]) == 0",
            "assert min_meeting_rooms([(1, 5)]) == 1",
            "assert min_meeting_rooms([(0, 30), (5, 10), (15, 20)]) == 2",
            "assert min_meeting_rooms([(1, 3), (3, 5), (5, 7)]) == 1",
            "assert min_meeting_rooms([(1, 4), (2, 5), (3, 6)]) == 3",
            "assert min_meeting_rooms([(5, 10), (0, 5), (5, 8)]) == 2",
        ],
        "reasoning": (
            "1. Model each interval `[s, e)` as two sweep-line events: `+1` active meeting at time `s` "
            "and `-1` active meeting at time `e`.\n"
            "2. Tie-breaking rule: because intervals are half-open, an ending event at time `t` releases "
            "its room BEFORE a starting event at the same time `t`. Sorting events by `(time, delta)` places "
            "`-1` before `+1` at equal timestamps automatically!\n"
            "3. Sweep through sorted events maintaining `active` and `peak = max(peak, active)`.\n"
            "4. Edge cases: empty list -> 0; single interval -> 1; back-to-back touching intervals -> 1.\n"
            "5. Complexity: Sorting 2n events takes O(n log n) time; sweep is O(n); total O(n log n) time, O(n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def min_meeting_rooms(intervals: List[Tuple[int, int]]) -> int:\n"
            '    """Compute peak concurrency over half-open [start, end) intervals."""\n'
            "    if not intervals:\n"
            "        return 0\n"
            "    events: List[Tuple[int, int]] = []\n"
            "    for start, end in intervals:\n"
            "        events.append((start, 1))\n"
            "        events.append((end, -1))\n"
            "    events.sort()\n"
            "    active = 0\n"
            "    peak = 0\n"
            "    for _t, delta in events:\n"
            "        active += delta\n"
            "        if active > peak:\n"
            "            peak = active\n"
            "    return peak\n"
        ),
    },
    {
        "task_id": "algo_coin_change_min_coins",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Minimum Coins to Make Exact Amount",
        "prompt": (
            "Given positive integer coin denominations `coins` (unlimited supply of each) and a "
            "non-negative integer `amount`, return the fewest number of coins needed to sum to `amount`, "
            "or `-1` if it is impossible."
        ),
        "entrypoint": "min_coins",
        "reference_complexity": "O(amount * len(coins)) time, O(amount) space",
        "tags": ["dp", "unbounded-knapsack"],
        "tests": [
            "assert min_coins([1, 2, 5], 11) == 3",
            "assert min_coins([2], 3) == -1",
            "assert min_coins([1], 0) == 0",
            "assert min_coins([], 0) == 0",
            "assert min_coins([], 5) == -1",
            "assert min_coins([1, 3, 4], 6) == 2",
        ],
        "reasoning": (
            "1. Greedy largest-coin selection fails on non-canonical systems (e.g., coins `[1, 3, 4]`, "
            "amount 6 -> greedy picks `4+1+1=3` coins whereas optimal is `3+3=2`).\n"
            "2. Bottom-up unbounded knapsack DP: `dp[a]` = minimum coins to form sum `a`, initialized to "
            "`amount + 1` (infinity sentinel) with base case `dp[0] = 0`.\n"
            "3. Iterate over each coin `c`, updating `dp[a] = min(dp[a], dp[a - c] + 1)` for `a` from `c` "
            "to `amount`. Deduplicating and filtering `coins` to `0 < c <= amount` avoids wasted work.\n"
            "4. Edge cases: `amount == 0` returns 0 even if `coins` is empty; unreachable target returns -1.\n"
            "5. Complexity: O(amount * len(coins)) time and O(amount) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def min_coins(coins: List[int], amount: int) -> int:\n"
            '    """Return minimum coin count summing to amount, or -1 if unreachable."""\n'
            "    if amount == 0:\n"
            "        return 0\n"
            "    valid_coins = sorted({c for c in coins if 0 < c <= amount})\n"
            "    if not valid_coins:\n"
            "        return -1\n"
            "    inf = amount + 1\n"
            "    dp = [inf] * (amount + 1)\n"
            "    dp[0] = 0\n"
            "    for c in valid_coins:\n"
            "        for a in range(c, amount + 1):\n"
            "            cand = dp[a - c] + 1\n"
            "            if cand < dp[a]:\n"
            "                dp[a] = cand\n"
            "    return -1 if dp[amount] == inf else dp[amount]\n"
        ),
    },
    {
        "task_id": "algo_median_two_sorted_arrays",
        "category": "binary_search",
        "difficulty": "hard",
        "title": "Median of Two Sorted Arrays in Logarithmic Time",
        "prompt": (
            "Given two sorted integer lists `a` and `b` (not both empty), return the median of their "
            "combined elements as a `float` in O(log(min(m, n))) time."
        ),
        "entrypoint": "median_two_sorted",
        "reference_complexity": "O(log(min(m, n))) time, O(1) space",
        "tags": ["binary-search", "partition", "divide-and-conquer"],
        "tests": [
            "assert median_two_sorted([1, 3], [2]) == 2.0",
            "assert median_two_sorted([1, 2], [3, 4]) == 2.5",
            "assert median_two_sorted([], [5]) == 5.0",
            "assert median_two_sorted([1, 2, 3, 4], []) == 2.5",
            "assert median_two_sorted([0, 0], [0, 0]) == 0.0",
            "assert median_two_sorted([-5, 3, 6, 12, 15], [-12, -10, -6, -3, 4, 10]) == 3.0",
        ],
        "reasoning": (
            "1. Ensure `a` is the shorter array (`len(a) <= len(b)`) so binary search runs over `[0, len(a)]` "
            "and `j = half - i` is always in `[0, len(b)]`.\n"
            "2. Partition invariant: split `a` into `a[:i]` | `a[i:]` and `b` into `b[:j]` | `b[j:]` such that "
            "`i + j == (m + n + 1) // 2` (the left half has either equal size or 1 extra element). "
            "A valid median partition satisfies `max(a_left, b_left) <= min(a_right, b_right)`, using `-inf`/`+inf` "
            "sentinels when a cut sits at index 0 or length.\n"
            "3. Search adjustment: if `a_left > b_right`, `i` is too large -> `hi = i - 1`; if `b_left > a_right`, "
            "`i` is too small -> `lo = i + 1`.\n"
            "4. Once valid: if `m + n` is odd, median is `float(max(a_left, b_left))`; if even, "
            "`(max(a_left, b_left) + min(a_right, b_right)) / 2.0`.\n"
            "5. Edge cases: one array empty, equal elements, negative numbers. Complexity: O(log(min(m, n))) time, O(1) space."
        ),
        "code": (
            "from math import inf\n"
            "from typing import List\n\n\n"
            "def median_two_sorted(a: List[int], b: List[int]) -> float:\n"
            '    """Compute the median of two sorted lists in O(log(min(m, n))) time."""\n'
            "    if len(a) > len(b):\n"
            "        a, b = b, a\n"
            "    m, n = len(a), len(b)\n"
            "    half = (m + n + 1) // 2\n"
            "    lo, hi = 0, m\n"
            "    while lo <= hi:\n"
            "        i = (lo + hi) // 2\n"
            "        j = half - i\n"
            "        a_left = -inf if i == 0 else a[i - 1]\n"
            "        a_right = inf if i == m else a[i]\n"
            "        b_left = -inf if j == 0 else b[j - 1]\n"
            "        b_right = inf if j == n else b[j]\n"
            "        if a_left <= b_right and b_left <= a_right:\n"
            "            left_max = max(a_left, b_left)\n"
            "            if (m + n) % 2 == 1:\n"
            "                return float(left_max)\n"
            "            return (left_max + min(a_right, b_right)) / 2.0\n"
            "        if a_left > b_right:\n"
            "            hi = i - 1\n"
            "        else:\n"
            "            lo = i + 1\n"
            "    raise ValueError('Input arrays must be sorted and non-empty')\n"
        ),
    },
    {
        "task_id": "algo_matrix_chain_order",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Matrix Chain Multiplication Minimum Scalar Cost",
        "prompt": (
            "Given a list of matrix dimensions `dims` of length `n + 1` where matrix `i` (`0 <= i < n`) "
            "has shape `dims[i] x dims[i+1]`, return the minimum number of scalar multiplications needed "
            "to compute the product of all `n` matrices. If `n <= 1`, return `0`."
        ),
        "entrypoint": "matrix_chain_min_cost",
        "reference_complexity": "O(n^3) time, O(n^2) space",
        "tags": ["interval-dp", "matrix-chain"],
        "tests": [
            "assert matrix_chain_min_cost([]) == 0",
            "assert matrix_chain_min_cost([10, 20]) == 0",
            "assert matrix_chain_min_cost([10, 30, 5, 60]) == 4500",
            "assert matrix_chain_min_cost([40, 20, 30, 10, 30]) == 26000",
            "assert matrix_chain_min_cost([10, 20, 30]) == 6000",
        ],
        "reasoning": (
            "1. Classic interval DP: let `dp[i][j]` be the minimum scalar multiplications to multiply "
            "matrices `i..j` inclusive (`0 <= i <= j < n`). Base case: `dp[i][i] = 0`.\n"
            "2. Recurrence: for interval length `L` from `2` to `n` and start `i`, let `j = i + L - 1`. "
            "Every parenthesization splits at some `k` (`i <= k < j`) into `(M_i..M_k) * (M_{k+1}..M_j)`, "
            "whose cost is `dp[i][k] + dp[k+1][j] + dims[i] * dims[k+1] * dims[j+1]`.\n"
            "3. Iteration order by increasing chain length `L` guarantees all shorter subproblems `dp[i][k]` "
            "and `dp[k+1][j]` are already computed before evaluating `dp[i][j]`.\n"
            "4. Edge cases: fewer than 2 matrices (`len(dims) <= 2`) require 0 multiplications.\n"
            "5. Complexity: O(n^3) time across `(L, i, k)` and O(n^2) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def matrix_chain_min_cost(dims: List[int]) -> int:\n"
            '    """Return minimum scalar multiplications for matrix chain dimensions."""\n'
            "    n = len(dims) - 1\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    dp = [[0] * n for _ in range(n)]\n"
            "    for length in range(2, n + 1):\n"
            "        for i in range(n - length + 1):\n"
            "            j = i + length - 1\n"
            "            best = 10**30\n"
            "            di = dims[i]\n"
            "            dj1 = dims[j + 1]\n"
            "            for k in range(i, j):\n"
            "                cost = dp[i][k] + dp[k + 1][j] + di * dims[k + 1] * dj1\n"
            "                if cost < best:\n"
            "                    best = cost\n"
            "            dp[i][j] = best\n"
            "    return dp[0][n - 1]\n"
        ),
    },
    {
        "task_id": "algo_subarray_sum_k",
        "category": "prefix_sum",
        "difficulty": "medium",
        "title": "Count Subarrays with Exact Sum K",
        "prompt": (
            "Given an integer list `nums` (which may contain negative numbers and zeros) and an integer `k`, "
            "return the total number of contiguous non-empty subarrays whose elements sum to `k`."
        ),
        "entrypoint": "count_subarrays_with_sum",
        "reference_complexity": "O(n) time, O(n) space",
        "tags": ["prefix-sum", "hash-map"],
        "tests": [
            "assert count_subarrays_with_sum([], 0) == 0",
            "assert count_subarrays_with_sum([1, 1, 1], 2) == 2",
            "assert count_subarrays_with_sum([1, 2, 3], 3) == 2",
            "assert count_subarrays_with_sum([1, -1, 0], 0) == 3",
            "assert count_subarrays_with_sum([0, 0, 0], 0) == 6",
            "assert count_subarrays_with_sum([-2, 2, -2, 2], 0) == 4",
        ],
        "reasoning": (
            "1. Sliding window fails here because negative numbers destroy prefix monotonicity. Instead, "
            "use prefix sums: a subarray `nums[l..r]` sums to `k` iff `prefix[r+1] - prefix[l] == k`, "
            "equivalently `prefix[l] == prefix[r+1] - k`.\n"
            "2. Maintain a frequency map `counts` of all prefix sums seen so far, seeded with `{0: 1}` to "
            "represent the empty prefix before index 0.\n"
            "3. At each element `x`, update `running += x`, add `counts.get(running - k, 0)` to `total`, "
            "and THEN increment `counts[running]`. The order matters when `k == 0` so a prefix doesn't "
            "pair with itself to form an empty subarray!\n"
            "4. Edge cases: empty list -> 0; all zeros with `k == 0` -> `n*(n+1)//2`; negative numbers.\n"
            "5. Complexity: Single pass with O(1) average hash lookups -> O(n) time and O(n) space."
        ),
        "code": (
            "from collections import defaultdict\n"
            "from typing import Dict, List\n\n\n"
            "def count_subarrays_with_sum(nums: List[int], k: int) -> int:\n"
            '    """Count non-empty contiguous subarrays summing to k in O(n) time."""\n'
            "    counts: Dict[int, int] = defaultdict(int)\n"
            "    counts[0] = 1\n"
            "    running = 0\n"
            "    total = 0\n"
            "    for x in nums:\n"
            "        running += x\n"
            "        total += counts.get(running - k, 0)\n"
            "        counts[running] += 1\n"
            "    return total\n"
        ),
    },
    {
        "task_id": "algo_sieve_prime_factorization",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Smallest Prime Factor Sieve & Fast Batch Factorization",
        "prompt": (
            "Given a list of positive integers `queries` (`q >= 1`), return a list of prime factorizations, "
            "where each factorization is a sorted list of `(prime, exponent)` tuples. For `1`, return `[]`."
        ),
        "entrypoint": "batch_prime_factorize",
        "reference_complexity": "O(M log log M + Q log M) time, O(M) space where M = max(queries)",
        "tags": ["number-theory", "sieve", "spf", "factorization"],
        "tests": [
            "assert batch_prime_factorize([]) == []",
            "assert batch_prime_factorize([1, 2, 12, 360]) == [[], [(2, 1)], [(2, 2), (3, 1)], [(2, 3), (3, 2), (5, 1)]]",
            "assert batch_prime_factorize([97, 100]) == [[(97, 1)], [(2, 2), (5, 2)]]",
            "assert batch_prime_factorize([1024]) == [[(2, 10)]]",
            "assert batch_prime_factorize([49, 121, 169]) == [[(7, 2)], [(11, 2)], [(13, 2)]]",
        ],
        "reasoning": (
            "1. Trial division per query costs O(Q * sqrt(M)). When answering many queries up to `M = max(queries)`, "
            "precomputing the Smallest Prime Factor (`spf[x]`) via a modified Sieve of Eratosthenes lets each "
            "query factorize in O(log x) divisions.\n"
            "2. Build `spf = list(range(M + 1))`. For each `p` from `2` up to `isqrt(M)`: if `spf[p] == p` "
            "(meaning `p` is prime), mark `spf[m] = p` for multiples `m = p*p, p*p+p, ...` whenever `spf[m] == m`.\n"
            "3. To factorize `n > 1`, repeatedly read `p = spf[n]`, divide out all powers of `p`, and append `(p, exp)`. "
            "Because we always extract the smallest prime factor first, the output tuples are naturally sorted!\n"
            "4. Edge cases: empty query list, `n == 1` (empty factorization), primes, prime powers.\n"
            "5. Complexity: O(M log log M) sieve + O(sum(log q)) queries, O(M) space."
        ),
        "code": (
            "from math import isqrt\n"
            "from typing import List, Tuple\n\n\n"
            "def batch_prime_factorize(queries: List[int]) -> List[List[Tuple[int, int]]]:\n"
            '    """Factorize a batch of positive integers using an SPF sieve."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    max_val = max(queries)\n"
            "    spf = list(range(max_val + 1))\n"
            "    limit = isqrt(max_val)\n"
            "    for p in range(2, limit + 1):\n"
            "        if spf[p] == p:\n"
            "            for multiple in range(p * p, max_val + 1, p):\n"
            "                if spf[multiple] == multiple:\n"
            "                    spf[multiple] = p\n\n"
            "    results: List[List[Tuple[int, int]]] = []\n"
            "    for n in queries:\n"
            "        factors: List[Tuple[int, int]] = []\n"
            "        cur = n\n"
            "        while cur > 1:\n"
            "            p = spf[cur]\n"
            "            exp = 0\n"
            "            while cur % p == 0:\n"
            "                cur //= p\n"
            "                exp += 1\n"
            "            factors.append((p, exp))\n"
            "        results.append(factors)\n"
            "    return results\n"
        ),
    },
    {
        "task_id": "algo_n_queens_bitmask",
        "category": "backtracking_bitmask",
        "difficulty": "hard",
        "title": "Count N-Queens Solutions Using Bitmask Pruning",
        "prompt": (
            "Given a positive integer `n`, return the total number of distinct valid placements of `n` "
            "non-attacking queens on an `n x n` chessboard."
        ),
        "entrypoint": "count_n_queens",
        "reference_complexity": "O(n!) worst-case with O(1) bitmask conflict checks, O(n) stack space",
        "tags": ["backtracking", "bitmask", "pruning"],
        "tests": [
            "assert count_n_queens(1) == 1",
            "assert count_n_queens(2) == 0",
            "assert count_n_queens(3) == 0",
            "assert count_n_queens(4) == 2",
            "assert count_n_queens(8) == 92",
            "assert count_n_queens(10) == 724",
        ],
        "reasoning": (
            "1. Placing one queen per row reduces the problem to choosing a column per row that avoids "
            "previously occupied columns, main diagonals (`row - col`), and anti-diagonals (`row + col`).\n"
            "2. Bitmask representation eliminates hash-set overhead: track three n-bit integers (`cols`, "
            "`diag1`, `diag2`). At each row, the available safe columns are `avail = full_mask & ~(cols | diag1 | diag2)`.\n"
            "3. Iterate only over set bits via `bit = avail & -avail` and clear with `avail ^= bit`. When "
            "recursing to the next row, shift diagonals: `diag1` left by 1 (`(diag1 | bit) << 1`), `diag2` "
            "right by 1 (`(diag2 | bit) >> 1`).\n"
            "4. Termination: when `cols == full_mask`, all `n` queens are placed -> return 1.\n"
            "5. Edge cases: `n <= 0` returns 0; `n = 1` returns 1; `n = 2, 3` return 0. Space is O(n) call depth."
        ),
        "code": (
            "def count_n_queens(n: int) -> int:\n"
            '    """Count distinct N-Queens solutions using O(1) bitmask conflict tracking."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    full_mask = (1 << n) - 1\n\n"
            "    def dfs(cols: int, diag1: int, diag2: int) -> int:\n"
            "        if cols == full_mask:\n"
            "            return 1\n"
            "        count = 0\n"
            "        avail = full_mask & ~(cols | diag1 | diag2)\n"
            "        while avail:\n"
            "            bit = avail & -avail\n"
            "            avail ^= bit\n"
            "            count += dfs(cols | bit, (diag1 | bit) << 1, (diag2 | bit) >> 1)\n"
            "        return count\n\n"
            "    return dfs(0, 0, 0)\n"
        ),
    },
]
