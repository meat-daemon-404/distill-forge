"""Curated hard Dynamic Programming, Number Theory, Combinatorics & Bitmask seeds (17 problems)."""

from __future__ import annotations

from typing import Any

DP_MATH_SEEDS: list[dict[str, Any]] = [
    {
        "task_id": "dp_knapsack_01_reconstruction",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "0/1 Knapsack Optimal Value and Selected Item Indices",
        "prompt": (
            "Given non-negative integer `capacity`, lists `weights` and `values` of equal length `n`, "
            "return `(max_value, chosen_indices)` where `chosen_indices` is a sorted list of 0-based "
            "item indices whose weights sum to `<= capacity` and whose values sum to `max_value`."
        ),
        "entrypoint": "knapsack_01_reconstruct",
        "reference_complexity": "O(n * capacity) time and space",
        "tags": ["dp", "knapsack", "reconstruction"],
        "tests": [
            "assert knapsack_01_reconstruct(0, [1, 2], [10, 20]) == (0, [])",
            "assert knapsack_01_reconstruct(10, [], []) == (0, [])",
            "v, idx = knapsack_01_reconstruct(7, [1, 3, 4, 5], [1, 4, 5, 7]); assert v == 9 and idx == [1, 2]",
            "v, idx = knapsack_01_reconstruct(5, [6, 7], [10, 20]); assert v == 0 and idx == []",
            "v, idx = knapsack_01_reconstruct(10, [2, 3, 5, 7], [6, 8, 13, 18]); assert v == 27 and sum([2,3,5,7][i] for i in idx) <= 10 and sum([6,8,13,18][i] for i in idx) == 27",
        ],
        "reasoning": (
            "1. While 1D DP computes the scalar optimum in O(W) space, reconstructing the exact chosen subset "
            "cleanly requires storing the 2D table `dp[i][w]` = best value using the first `i` items with capacity `w`.\n"
            "2. Transition: for item `i-1` with `(wt, val)`, `dp[i][w] = dp[i-1][w]`; if `wt <= w`, take "
            "`max(dp[i][w], dp[i-1][w - wt] + val)`.\n"
            "3. Backtracking invariant: starting at `(i = n, w = capacity)`, if `dp[i][w] != dp[i-1][w]`, item `i-1` "
            "was taken -> append `i-1` and reduce `w -= weights[i-1]`; decrement `i`. Reverse at the end for sorted indices.\n"
            "4. Edge cases: zero capacity, empty item list, all items heavier than capacity.\n"
            "5. Complexity: O(n * capacity) time and O(n * capacity) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def knapsack_01_reconstruct(\n"
            "    capacity: int,\n"
            "    weights: List[int],\n"
            "    values: List[int],\n"
            ") -> Tuple[int, List[int]]:\n"
            '    """Solve 0/1 knapsack and reconstruct sorted chosen item indices."""\n'
            "    n = len(weights)\n"
            "    if n == 0 or capacity <= 0:\n"
            "        return (0, [])\n"
            "    dp = [[0] * (capacity + 1) for _ in range(n + 1)]\n"
            "    for i in range(1, n + 1):\n"
            "        wt = weights[i - 1]\n"
            "        val = values[i - 1]\n"
            "        prev_row = dp[i - 1]\n"
            "        cur_row = dp[i]\n"
            "        for w in range(capacity + 1):\n"
            "            best = prev_row[w]\n"
            "            if wt <= w:\n"
            "                cand = prev_row[w - wt] + val\n"
            "                if cand > best:\n"
            "                    best = cand\n"
            "            cur_row[w] = best\n\n"
            "    chosen: List[int] = []\n"
            "    w = capacity\n"
            "    for i in range(n, 0, -1):\n"
            "        if dp[i][w] != dp[i - 1][w]:\n"
            "            chosen.append(i - 1)\n"
            "            w -= weights[i - 1]\n"
            "    chosen.reverse()\n"
            "    return (dp[n][capacity], chosen)\n"
        ),
    },
    {
        "task_id": "dp_tsp_held_karp",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Exact Traveling Salesperson Tour Cost via Held-Karp Bitmask DP",
        "prompt": (
            "Given an `n x n` non-negative integer distance matrix `dist` (`n >= 1`), return the minimum "
            "cost of a Hamiltonian cycle starting and ending at city `0` that visits every city exactly once. "
            "For `n == 1`, return `0`."
        ),
        "entrypoint": "tsp_held_karp",
        "reference_complexity": "O(n^2 * 2^n) time, O(n * 2^n) space",
        "tags": ["dp", "bitmask", "tsp", "held-karp"],
        "tests": [
            "assert tsp_held_karp([[0]]) == 0",
            "assert tsp_held_karp([[0, 5], [7, 0]]) == 12",
            "assert tsp_held_karp([[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]]) == 80",
            "assert tsp_held_karp([[0, 2, 9, 10], [1, 0, 6, 4], [15, 7, 0, 8], [6, 3, 12, 0]]) == 21",
            "assert tsp_held_karp([[0, 1, 100], [100, 0, 1], [1, 100, 0]]) == 3",
        ],
        "reasoning": (
            "1. Brute force checks `(n-1)!` tours. Held-Karp bitmask DP collapses all permutations covering "
            "the same visited subset `mask` and ending at the same city `u` into one state `dp[mask][u]`.\n"
            "2. Fix city `0` as start (bit 0 always set) so there are `2^(n-1)` reachable masks containing bit 0. "
            "Base case: `dp[1][0] = 0`.\n"
            "3. Transition: for each `mask` with bit 0 set and each `u` in `mask`, extend to every unvisited "
            "`v` not in `mask`: `dp[mask | (1 << v)][v] = min(..., dp[mask][u] + dist[u][v])`.\n"
            "4. Close the cycle over `full = (1 << n) - 1`: answer is `min(dp[full][u] + dist[u][0] for u in 1..n-1)`.\n"
            "5. Edge cases: `n == 1` returns 0; asymmetric distance matrices are handled naturally. "
            "Complexity: O(n^2 * 2^n) time and O(n * 2^n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def tsp_held_karp(dist: List[List[int]]) -> int:\n"
            '    """Compute exact minimum TSP tour cost starting/ending at 0 via Held-Karp DP."""\n'
            "    n = len(dist)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    inf = 10**30\n"
            "    full = (1 << n) - 1\n"
            "    dp = [[inf] * n for _ in range(1 << n)]\n"
            "    dp[1][0] = 0\n\n"
            "    for mask in range(1, full + 1, 2):\n"
            "        row = dp[mask]\n"
            "        for u in range(n):\n"
            "            cur = row[u]\n"
            "            if cur == inf:\n"
            "                continue\n"
            "            rem = full ^ mask\n"
            "            while rem:\n"
            "                bit = rem & -rem\n"
            "                rem ^= bit\n"
            "                v = bit.bit_length() - 1\n"
            "                nxt_cost = cur + dist[u][v]\n"
            "                nxt_mask = mask | bit\n"
            "                if nxt_cost < dp[nxt_mask][v]:\n"
            "                    dp[nxt_mask][v] = nxt_cost\n\n"
            "    return min(dp[full][u] + dist[u][0] for u in range(1, n))\n"
        ),
    },
    {
        "task_id": "dp_burst_balloons",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Burst Balloons Maximum Coins (Reverse Interval DP)",
        "prompt": (
            "Given non-negative integers `nums` representing balloons, bursting balloon `i` yields "
            "`nums[left] * nums[i] * nums[right]` coins where `left`/`right` are the nearest remaining "
            "adjacent balloons (or `1` at the boundaries). Return the maximum coins obtainable."
        ),
        "entrypoint": "max_burst_balloon_coins",
        "reference_complexity": "O(n^3) time, O(n^2) space",
        "tags": ["interval-dp", "reverse-thinking"],
        "tests": [
            "assert max_burst_balloon_coins([]) == 0",
            "assert max_burst_balloon_coins([5]) == 5",
            "assert max_burst_balloon_coins([3, 1, 5, 8]) == 167",
            "assert max_burst_balloon_coins([1, 5]) == 10",
            "assert max_burst_balloon_coins([9, 76, 64, 21]) == 116718",
        ],
        "reasoning": (
            "1. Choosing which balloon to burst FIRST couples the left and right subproblems because their "
            "boundaries become adjacent. The key insight is reverse thinking: choose which balloon `k` is "
            "burst LAST inside an open interval `(left, right)`.\n"
            "2. Pad `vals = [1] + nums + [1]`. Let `dp[l][r]` be max coins from bursting all balloons strictly "
            "between `l` and `r`. When `k` (`l < k < r`) is burst last, `l` and `r` are still intact, so the "
            "two subproblems `(l, k)` and `(k, r)` are completely independent and `k` pays `vals[l] * vals[k] * vals[r]`.\n"
            "3. Recurrence: `dp[l][r] = max(dp[l][k] + vals[l]*vals[k]*vals[r] + dp[k][r] for l < k < r)`.\n"
            "4. Edge cases: empty list -> 0; single balloon -> `nums[0]`.\n"
            "5. Complexity: O(n^3) time and O(n^2) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def max_burst_balloon_coins(nums: List[int]) -> int:\n"
            '    """Return max coins from bursting all balloons via open-interval DP."""\n'
            "    if not nums:\n"
            "        return 0\n"
            "    vals = [1] + nums + [1]\n"
            "    m = len(vals)\n"
            "    dp = [[0] * m for _ in range(m)]\n"
            "    for span in range(2, m):\n"
            "        for l in range(0, m - span):\n"
            "            r = l + span\n"
            "            vl_vr = vals[l] * vals[r]\n"
            "            best = 0\n"
            "            for k in range(l + 1, r):\n"
            "                cand = dp[l][k] + vl_vr * vals[k] + dp[k][r]\n"
            "                if cand > best:\n"
            "                    best = cand\n"
            "            dp[l][r] = best\n"
            "    return dp[0][m - 1]\n"
        ),
    },
    {
        "task_id": "dp_regex_matching",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Regular Expression Matching with `.` and `*`",
        "prompt": (
            "Implement full-string regex matching `regex_match(text: str, pattern: str) -> bool` "
            "supporting `.` (matches any single character) and `*` (matches zero or more of the "
            "preceding element) without using Python's `re` module."
        ),
        "entrypoint": "regex_match",
        "reference_complexity": "O(m * n) time, O(n) space",
        "tags": ["dp", "regex", "automata"],
        "tests": [
            "assert regex_match('', '') is True",
            "assert regex_match('', 'a*b*.*') is True",
            "assert regex_match('aa', 'a') is False",
            "assert regex_match('aa', 'a*') is True",
            "assert regex_match('ab', '.*') is True",
            "assert regex_match('mississippi', 'mis*is*p*.') is False",
            "assert regex_match('aab', 'c*a*b') is True",
        ],
        "reasoning": (
            "1. Backtracking recursion explodes exponentially on patterns like `a*a*a*b`. Bottom-up DP "
            "solves `dp[i][j]` = whether `text[:i]` matches `pattern[:j]` in polynomial O(m * n) time.\n"
            "2. Base row (`i = 0`): `dp[0][0] = True`, and `dp[0][j] = dp[0][j - 2]` whenever `pattern[j - 1] == '*'` "
            "(matching zero occurrences of `pattern[j - 2]`).\n"
            "3. Transitions for `i >= 1, j >= 1`:\n"
            "   - If `pattern[j - 1] == '*'`: either match 0 of `pattern[j - 2]` (`dp[i][j - 2]`), OR if "
            "`pattern[j - 2]` matches `text[i - 1]`, consume one text char (`dp[i - 1][j]`).\n"
            "   - Else: `dp[i][j] = dp[i - 1][j - 1]` iff `pattern[j - 1] in ('.', text[i - 1])`.\n"
            "4. Space optimization: row `i` only reads row `i - 1` and earlier cells of row `i` -> O(n) space.\n"
            "5. Edge cases: empty text matched by `a*b*`, `.*`, repeated stars. Complexity: O(m * n) time, O(n) space."
        ),
        "code": (
            "def regex_match(text: str, pattern: str) -> bool:\n"
            '    """Match entire text against pattern supporting . and * in O(m * n) time."""\n'
            "    m, n = len(text), len(pattern)\n"
            "    prev = [False] * (n + 1)\n"
            "    prev[0] = True\n"
            "    for j in range(2, n + 1):\n"
            "        if pattern[j - 1] == '*':\n"
            "            prev[j] = prev[j - 2]\n\n"
            "    for i in range(1, m + 1):\n"
            "        curr = [False] * (n + 1)\n"
            "        tc = text[i - 1]\n"
            "        for j in range(1, n + 1):\n"
            "            pc = pattern[j - 1]\n"
            "            if pc == '*':\n"
            "                curr[j] = curr[j - 2]\n"
            "                if not curr[j] and j >= 2 and pattern[j - 2] in ('.', tc):\n"
            "                    curr[j] = prev[j]\n"
            "            elif pc == '.' or pc == tc:\n"
            "                curr[j] = prev[j - 1]\n"
            "        prev = curr\n"
            "    return prev[n]\n"
        ),
    },
    {
        "task_id": "dp_egg_drop_super",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Super Egg Drop Minimum Worst-Case Moves",
        "prompt": (
            "Given `eggs >= 1` identical eggs and `floors >= 0` floors, return the minimum number of drops "
            "required in the worst case to determine with certainty the highest floor from which an egg "
            "does not break."
        ),
        "entrypoint": "super_egg_drop",
        "reference_complexity": "O(eggs * log(floors)) time, O(eggs) space",
        "tags": ["dp", "state-inversion", "math"],
        "tests": [
            "assert super_egg_drop(1, 0) == 0",
            "assert super_egg_drop(1, 7) == 7",
            "assert super_egg_drop(2, 6) == 3",
            "assert super_egg_drop(3, 14) == 4",
            "assert super_egg_drop(2, 100) == 14",
            "assert super_egg_drop(4, 5000) == 19",
        ],
        "reasoning": (
            "1. Standard DP `f(k, n)` over floors takes O(k * n^2) or O(k * n log n). Inverting the DP "
            "state transforms it dramatically: define `dp[m][k]` = maximum number of floors testable with "
            "`m` moves and `k` eggs.\n"
            "2. Recurrence: drop an egg on floor `dp[m-1][k-1] + 1`. If it breaks, we have `m-1` moves and "
            "`k-1` eggs to check the lower `dp[m-1][k-1]` floors; if it survives, we have `m-1` moves and `k` "
            "eggs to check `dp[m-1][k]` floors above. Hence `dp[m][k] = dp[m-1][k-1] + dp[m-1][k] + 1`.\n"
            "3. Update `dp[k]` backward from `eggs` down to `1` in-place until `dp[eggs] >= floors`. Because "
            "`dp[m][k]` grows at least as fast as `C(m, 1) + ... + C(m, k)`, for `k >= log2(n)` it finishes "
            "in O(log n) moves!\n"
            "4. Edge cases: `floors == 0` -> 0; `eggs == 1` -> `floors`.\n"
            "5. Complexity: O(eggs * moves) time, O(eggs) space."
        ),
        "code": (
            "def super_egg_drop(eggs: int, floors: int) -> int:\n"
            '    """Return minimum worst-case egg drops using inverted moves-vs-floors DP."""\n'
            "    if floors <= 0:\n"
            "        return 0\n"
            "    if eggs <= 1:\n"
            "        return floors\n"
            "    dp = [0] * (eggs + 1)\n"
            "    moves = 0\n"
            "    while dp[eggs] < floors:\n"
            "        moves += 1\n"
            "        for k in range(eggs, 0, -1):\n"
            "            dp[k] = dp[k] + dp[k - 1] + 1\n"
            "    return moves\n"
        ),
    },
    {
        "task_id": "dp_digit_count_no_consecutive_ones",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Count Integers in [0, n] Without Consecutive 1-Bits",
        "prompt": (
            "Given a non-negative integer `n` (up to `10**18`), return how many integers `x` in `[0, n]` "
            "have binary representations containing no two consecutive `1` bits."
        ),
        "entrypoint": "count_no_consecutive_ones",
        "reference_complexity": "O(log n) time, O(log n) space",
        "tags": ["digit-dp", "fibonacci", "bitwise"],
        "tests": [
            "assert count_no_consecutive_ones(0) == 1",
            "assert count_no_consecutive_ones(1) == 2",
            "assert count_no_consecutive_ones(5) == 5",
            "assert count_no_consecutive_ones(7) == 5",
            "assert count_no_consecutive_ones(10) == 8",
            "assert count_no_consecutive_ones(100) == 34",
        ],
        "reasoning": (
            "1. Precompute `fib[k]` = count of valid k-bit binary strings without consecutive `1`s: "
            "`fib[0] = 1, fib[1] = 2, fib[k] = fib[k-1] + fib[k-2]`.\n"
            "2. Scan the binary bits of `n` from MSB to LSB while tracking `prev_bit`:\n"
            "   - Whenever bit `i` of `n` is `1`, placing `0` at bit `i` makes the remaining `i` lower bits "
            "strictly less than `n` and completely unconstrained -> add `fib[i]` to the count!\n"
            "   - Then commit bit `i = 1` to match `n`'s prefix. If `prev_bit == 1`, `n`'s own prefix has "
            "consecutive `1`s (`11`), so no further prefix-matching numbers are valid -> return immediately.\n"
            "3. If the loop finishes without encountering `11`, `n` itself is valid -> add 1.\n"
            "4. Edge cases: `n == 0` -> 1; very large `n = 10**18` runs in ~60 steps.\n"
            "5. Complexity: O(log n) time and O(log n) space."
        ),
        "code": (
            "def count_no_consecutive_ones(n: int) -> int:\n"
            '    """Count integers in [0, n] whose binary form has no adjacent 1-bits."""\n'
            "    if n < 0:\n"
            "        return 0\n"
            "    bits = n.bit_length()\n"
            "    fib = [1, 2]\n"
            "    while len(fib) <= bits:\n"
            "        fib.append(fib[-1] + fib[-2])\n\n"
            "    total = 0\n"
            "    prev_one = False\n"
            "    for i in range(bits - 1, -1, -1):\n"
            "        if (n >> i) & 1:\n"
            "            total += fib[i]\n"
            "            if prev_one:\n"
            "                return total\n"
            "            prev_one = True\n"
            "        else:\n"
            "            prev_one = False\n"
            "    return total + 1\n"
        ),
    },
    {
        "task_id": "dp_stock_k_transactions",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Best Time to Buy and Sell Stock with at Most K Transactions",
        "prompt": (
            "Given non-negative integer `k` and a list of daily stock prices `prices`, return the maximum "
            "profit achievable with at most `k` buy-sell transactions (you may hold at most one share at a time)."
        ),
        "entrypoint": "max_stock_profit_k",
        "reference_complexity": "O(n * min(k, n/2)) time, O(min(k, n/2)) space",
        "tags": ["dp", "state-machine", "finance"],
        "tests": [
            "assert max_stock_profit_k(2, []) == 0",
            "assert max_stock_profit_k(0, [1, 5, 9]) == 0",
            "assert max_stock_profit_k(2, [2, 4, 1]) == 2",
            "assert max_stock_profit_k(2, [3, 2, 6, 5, 0, 3]) == 7",
            "assert max_stock_profit_k(100, [1, 2, 3, 4, 5]) == 4",
            "assert max_stock_profit_k(2, [7, 6, 4, 3, 1]) == 0",
        ],
        "reasoning": (
            "1. Shortcut when `k >= len(prices) // 2`: you can capture every positive daily increase "
            "`sum(max(0, prices[i] - prices[i-1]))` in O(n) time and O(1) space.\n"
            "2. Otherwise, run a compact state-machine DP with two arrays of size `k + 1`:\n"
            "   - `buy[t]`: max balance after buying the `t`-th stock (`-inf` initially)\n"
            "   - `sell[t]`: max profit after completing `t` transactions (`0` initially)\n"
            "3. For each price `p` and `t = 1..k`: `buy[t] = max(buy[t], sell[t - 1] - p)` and "
            "`sell[t] = max(sell[t], buy[t] + p)`. Same-day buy+sell yields net 0 so order within day is safe.\n"
            "4. Edge cases: `k == 0`, `< 2` days, monotonically decreasing prices -> 0.\n"
            "5. Complexity: O(n * min(k, n/2)) time and O(min(k, n/2)) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def max_stock_profit_k(k: int, prices: List[int]) -> int:\n"
            '    """Compute maximum stock trading profit with at most k transactions."""\n'
            "    n = len(prices)\n"
            "    if k <= 0 or n < 2:\n"
            "        return 0\n"
            "    if k >= n // 2:\n"
            "        return sum(prices[i] - prices[i - 1] for i in range(1, n) if prices[i] > prices[i - 1])\n\n"
            "    neg_inf = -(10**18)\n"
            "    buy = [neg_inf] * (k + 1)\n"
            "    sell = [0] * (k + 1)\n"
            "    for p in prices:\n"
            "        for t in range(1, k + 1):\n"
            "            if sell[t - 1] - p > buy[t]:\n"
            "                buy[t] = sell[t - 1] - p\n"
            "            if buy[t] + p > sell[t]:\n"
            "                sell[t] = buy[t] + p\n"
            "    return sell[k]\n"
        ),
    },
    {
        "task_id": "dp_longest_common_subsequence_str",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Longest Common Subsequence String Reconstruction",
        "prompt": (
            "Given two strings `a` and `b`, return one actual longest common subsequence string "
            "(not just its length). Return `''` if they share no characters."
        ),
        "entrypoint": "lcs_string",
        "reference_complexity": "O(m * n) time and space",
        "tags": ["dp", "lcs", "strings", "reconstruction"],
        "tests": [
            "assert lcs_string('', 'abc') == ''",
            "assert lcs_string('abcde', 'ace') == 'ace'",
            "assert lcs_string('abc', 'def') == ''",
            "res = lcs_string('AGGTAB', 'GXTXAYB'); assert res == 'GTAB'",
            "assert lcs_string('aaaa', 'aa') == 'aa'",
        ],
        "reasoning": (
            "1. Compute the suffix/prefix DP table `dp[i][j]` = LCS length of `a[i:]` and `b[j:]` (building "
            "bottom-up from `(m-1, n-1)` to `(0, 0)` makes forward reconstruction trivial without reversing).\n"
            "2. Recurrence: if `a[i] == b[j]`, `dp[i][j] = 1 + dp[i+1][j+1]`; else `max(dp[i+1][j], dp[i][j+1])`.\n"
            "3. Reconstruct from `(i=0, j=0)`: if `a[i] == b[j]`, emit `a[i]` and advance both; else step "
            "to whichever of `(i+1, j)` or `(i, j+1)` holds the larger `dp` value.\n"
            "4. Edge cases: either string empty, disjoint alphabets, repeated identical characters.\n"
            "5. Complexity: O(m * n) time and O(m * n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def lcs_string(a: str, b: str) -> str:\n"
            '    """Return one longest common subsequence string of a and b."""\n'
            "    m, n = len(a), len(b)\n"
            "    if m == 0 or n == 0:\n"
            "        return ''\n"
            "    dp = [[0] * (n + 1) for _ in range(m + 1)]\n"
            "    for i in range(m - 1, -1, -1):\n"
            "        ai = a[i]\n"
            "        row = dp[i]\n"
            "        nxt = dp[i + 1]\n"
            "        for j in range(n - 1, -1, -1):\n"
            "            if ai == b[j]:\n"
            "                row[j] = 1 + nxt[j + 1]\n"
            "            else:\n"
            "                row[j] = nxt[j] if nxt[j] >= row[j + 1] else row[j + 1]\n\n"
            "    chars: List[str] = []\n"
            "    i = j = 0\n"
            "    while i < m and j < n:\n"
            "        if a[i] == b[j]:\n"
            "            chars.append(a[i])\n"
            "            i += 1\n"
            "            j += 1\n"
            "        elif dp[i + 1][j] >= dp[i][j + 1]:\n"
            "            i += 1\n"
            "        else:\n"
            "            j += 1\n"
            "    return ''.join(chars)\n"
        ),
    },
    {
        "task_id": "math_chinese_remainder_general",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Generalized Chinese Remainder Theorem (Non-Coprime Moduli)",
        "prompt": (
            "Given a list of congruences `[(r_i, m_i), ...]` representing `x == r_i (mod m_i)` with `m_i >= 1`, "
            "return `(x, lcm_mod)` where `0 <= x < lcm_mod` is the unique solution modulo `lcm(m_i)`, or "
            "`None` if the system is inconsistent. For an empty list, return `(0, 1)`."
        ),
        "entrypoint": "general_crt",
        "reference_complexity": "O(k log(max m_i)) time, O(1) space",
        "tags": ["number-theory", "crt", "extended-gcd", "modular-arithmetic"],
        "tests": [
            "assert general_crt([]) == (0, 1)",
            "assert general_crt([(2, 3), (3, 5), (2, 7)]) == (23, 105)",
            "assert general_crt([(1, 4), (3, 6)]) == (9, 12)",
            "assert general_crt([(1, 4), (2, 6)]) is None",
            "assert general_crt([(5, 12), (17, 18)]) == (17, 36)",
        ],
        "reasoning": (
            "1. Standard CRT assumes pairwise coprime moduli. The generalized CRT merges congruences one by one "
            "using Extended Euclidean Algorithm (`egcd(a, b) -> (g, x, y)` where `a*x + b*y = g`).\n"
            "2. Merging `x == r1 (mod m1)` and `x == r2 (mod m2)`: write `x = r1 + m1 * t`, requiring "
            "`m1 * t == r2 - r1 (mod m2)`. Let `g = gcd(m1, m2)`. A solution exists iff `(r2 - r1) % g == 0`.\n"
            "3. Dividing through by `g`: `(m1 // g) * t == (r2 - r1) // g (mod m2 // g)`. Multiply by `x0` "
            "(the Bezout inverse of `m1 // g` mod `m2 // g`) to obtain `t`, then `lcm = (m1 // g) * m2` "
            "and `r_new = (r1 + m1 * t) % lcm`.\n"
            "4. Edge cases: empty list -> `(0, 1)`, negative remainders normalized via `% m`, contradictory moduli -> `None`.\n"
            "5. Complexity: O(k log(M)) arithmetic operations and O(1) space."
        ),
        "code": (
            "from typing import List, Optional, Tuple\n\n\n"
            "def _egcd(a: int, b: int) -> Tuple[int, int, int]:\n"
            "    old_r, r = a, b\n"
            "    old_s, s = 1, 0\n"
            "    old_t, t = 0, 1\n"
            "    while r:\n"
            "        q = old_r // r\n"
            "        old_r, r = r, old_r - q * r\n"
            "        old_s, s = s, old_s - q * s\n"
            "        old_t, t = t, old_t - q * t\n"
            "    return (old_r, old_s, old_t)\n\n\n"
            "def general_crt(congruences: List[Tuple[int, int]]) -> Optional[Tuple[int, int]]:\n"
            '    """Solve general system of congruences (even with non-coprime moduli)."""\n'
            "    r, m = 0, 1\n"
            "    for r2, m2 in congruences:\n"
            "        if m2 <= 0:\n"
            "            raise ValueError('Modulus must be positive')\n"
            "        r2 %= m2\n"
            "        g, s, _t = _egcd(m, m2)\n"
            "        diff = r2 - r\n"
            "        if diff % g != 0:\n"
            "            return None\n"
            "        m2_g = m2 // g\n"
            "        k = ((diff // g) * s) % m2_g\n"
            "        lcm = m * m2_g\n"
            "        r = (r + m * k) % lcm\n"
            "        m = lcm\n"
            "    return (r, m)\n"
        ),
    },
    {
        "task_id": "math_miller_rabin_64bit",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Deterministic 64-Bit Miller-Rabin Primality Test",
        "prompt": (
            "Implement `is_prime_64(n: int) -> bool` using deterministic Miller-Rabin primality testing "
            "accurate for all integers `0 <= n < 2**64`."
        ),
        "entrypoint": "is_prime_64",
        "reference_complexity": "O(k log^3 n) time with k <= 12 fixed bases, O(1) space",
        "tags": ["number-theory", "primality", "miller-rabin"],
        "tests": [
            "assert is_prime_64(0) is False and is_prime_64(1) is False",
            "assert is_prime_64(2) is True and is_prime_64(3) is True and is_prime_64(4) is False",
            "assert is_prime_64(561) is False",  # Carmichael number
            "assert is_prime_64(341550071728321) is False",  # strong pseudoprime to first 7 primes
            "assert is_prime_64(10**9 + 7) is True and is_prime_64(2305843009213693951) is True",
            "assert is_prime_64(999999999999999989) is True",
        ],
        "reasoning": (
            "1. Trial division fails above ~10^14. Miller-Rabin decomposes `n - 1 = d * 2^s` with `d` odd and "
            "checks whether for witness base `a`, either `a^d == 1 (mod n)` or `a^(d * 2^r) == n - 1 (mod n)` "
            "for some `0 <= r < s`.\n"
            "2. Determinism theorem (Sorenson & Webster): testing the 12 prime bases "
            "`(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)` has ZERO composite false positives for all `n < 2^64` "
            "(including strong pseudoprimes like 341550071728321 and Carmichael numbers like 561!).\n"
            "3. Fast-reject small divisors and handle bases `a >= n` (skip) or `a % n == 0`.\n"
            "4. Edge cases: `n < 2`, `n == 2`, even numbers, Carmichael numbers, 61-bit Mersenne prime `2^61 - 1`.\n"
            "5. Complexity: At most 12 modular exponentiations -> O(log^3 n) time and O(1) space."
        ),
        "code": (
            "def is_prime_64(n: int) -> bool:\n"
            '    """Deterministic Miller-Rabin primality test exact for all 0 <= n < 2^64."""\n'
            "    if n < 2:\n"
            "        return False\n"
            "    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)\n"
            "    for p in small_primes:\n"
            "        if n == p:\n"
            "            return True\n"
            "        if n % p == 0:\n"
            "            return False\n\n"
            "    d = n - 1\n"
            "    s = 0\n"
            "    while (d & 1) == 0:\n"
            "        d >>= 1\n"
            "        s += 1\n\n"
            "    for a in small_primes:\n"
            "        if a >= n:\n"
            "            continue\n"
            "        x = pow(a, d, n)\n"
            "        if x == 1 or x == n - 1:\n"
            "            continue\n"
            "        for _ in range(s - 1):\n"
            "            x = (x * x) % n\n"
            "            if x == n - 1:\n"
            "                break\n"
            "        else:\n"
            "            return False\n"
            "    return True\n"
        ),
    },
    {
        "task_id": "math_ncr_mod_prime",
        "category": "number_theory",
        "difficulty": "medium",
        "title": "Batch Binomial Coefficients Modulo Prime via Precomputed Factorials",
        "prompt": (
            "Given a list of queries `(n, r)` (`0 <= n <= 10^5`) and a prime modulus `mod` (default `10**9 + 7`), "
            "return `[C(n, r) % mod]` for every query (returning `0` when `r < 0` or `r > n`)."
        ),
        "entrypoint": "batch_ncr_mod",
        "reference_complexity": "O(max_n + Q) time, O(max_n) space",
        "tags": ["combinatorics", "modular-inverse", "fermat"],
        "tests": [
            "assert batch_ncr_mod([]) == []",
            "assert batch_ncr_mod([(5, 2), (5, 0), (5, 6), (5, -1)]) == [10, 1, 0, 0]",
            "assert batch_ncr_mod([(10, 5), (20, 10)]) == [252, 184756]",
            "assert batch_ncr_mod([(100, 50)], 10**9 + 7) == [538992043]",
            "assert batch_ncr_mod([(0, 0)]) == [1]",
        ],
        "reasoning": (
            "1. Computing `C(n, r) % p` per query via O(n) multiplication is O(Q * n). By precomputing "
            "`fact[0..M]` and `inv_fact[0..M]` once where `M = max(n)`, each query answers in O(1).\n"
            "2. O(M) inverse factorial trick: compute `inv_fact[M] = pow(fact[M], mod - 2, mod)` via Fermat's "
            "Little Theorem (just ONE modular exponentiation!), then derive `inv_fact[i - 1] = inv_fact[i] * i % mod` "
            "backward from `M` to `1`.\n"
            "3. Query formula: `fact[n] * inv_fact[r] % mod * inv_fact[n - r] % mod`.\n"
            "4. Edge cases: empty queries, `r < 0` or `r > n` -> 0, `(0, 0)` -> 1.\n"
            "5. Complexity: O(max_n + log(mod) + Q) time and O(max_n) space."
        ),
        "code": (
            "from typing import List, Tuple\n\n\n"
            "def batch_ncr_mod(queries: List[Tuple[int, int]], mod: int = 10**9 + 7) -> List[int]:\n"
            '    """Answer batch C(n, r) % mod queries in O(1) each using inverse factorials."""\n'
            "    if not queries:\n"
            "        return []\n"
            "    max_n = max((n for n, _r in queries if n >= 0), default=0)\n"
            "    fact = [1] * (max_n + 1)\n"
            "    for i in range(1, max_n + 1):\n"
            "        fact[i] = (fact[i - 1] * i) % mod\n\n"
            "    inv_fact = [1] * (max_n + 1)\n"
            "    inv_fact[max_n] = pow(fact[max_n], mod - 2, mod)\n"
            "    for i in range(max_n, 0, -1):\n"
            "        inv_fact[i - 1] = (inv_fact[i] * i) % mod\n\n"
            "    out: List[int] = []\n"
            "    for n, r in queries:\n"
            "        if r < 0 or n < 0 or r > n:\n"
            "            out.append(0)\n"
            "        else:\n"
            "            out.append((fact[n] * inv_fact[r] % mod) * inv_fact[n - r] % mod)\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "math_gaussian_elimination_exact",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Exact Rational Gaussian Elimination Linear Solver",
        "prompt": (
            "Given an `n x n` integer matrix `A` and length-`n` integer vector `b`, solve `A x = b` "
            "exactly over the rationals using `fractions.Fraction`. Return a list of `Fraction` values "
            "if a unique solution exists, or `None` if `A` is singular."
        ),
        "entrypoint": "solve_linear_exact",
        "reference_complexity": "O(n^3) arithmetic ops, O(n^2) space",
        "tags": ["linear-algebra", "gaussian-elimination", "exact-arithmetic"],
        "tests": [
            "from fractions import Fraction; assert solve_linear_exact([], []) == []",
            "from fractions import Fraction; assert solve_linear_exact([[2, 1], [1, 3]], [5, 5]) == [Fraction(2), Fraction(1)]",
            "assert solve_linear_exact([[1, 2], [2, 4]], [3, 6]) is None",
            "from fractions import Fraction; assert solve_linear_exact([[0, 1, 1], [1, 0, 1], [1, 1, 0]], [3, 4, 5]) == [Fraction(3), Fraction(2), Fraction(1)]",
            "from fractions import Fraction; assert solve_linear_exact([[3]], [1]) == [Fraction(1, 3)]",
        ],
        "reasoning": (
            "1. Floating-point Gaussian elimination suffers from rounding drift and ill-conditioned pivots. "
            "Using `fractions.Fraction` gives exact algebraic solutions with zero rounding error.\n"
            "2. Build the augmented matrix `[A | b]` of `Fraction`s. For each column `col = 0..n-1`:\n"
            "   - Find a row `pivot >= col` with non-zero entry `M[pivot][col]`. If none exists, `A` is singular -> return `None`.\n"
            "   - Swap `M[col]` and `M[pivot]`, normalize the pivot row by dividing by `M[col][col]`, and "
            "eliminate column `col` from ALL other rows (Gauss-Jordan form) so the RHS becomes the solution directly.\n"
            "3. Edge cases: `n == 0` -> `[]`, zero diagonal requiring row swap, singular/dependent rows -> `None`.\n"
            "4. Complexity: O(n^3) exact rational operations and O(n^2) space."
        ),
        "code": (
            "from fractions import Fraction\n"
            "from typing import List, Optional\n\n\n"
            "def solve_linear_exact(a: List[List[int]], b: List[int]) -> Optional[List[Fraction]]:\n"
            '    """Solve A x = b exactly over Q via Gauss-Jordan elimination."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    mat = [[Fraction(val) for val in row] + [Fraction(b[i])] for i, row in enumerate(a)]\n"
            "    for col in range(n):\n"
            "        pivot = -1\n"
            "        for r in range(col, n):\n"
            "            if mat[r][col] != 0:\n"
            "                pivot = r\n"
            "                break\n"
            "        if pivot == -1:\n"
            "            return None\n"
            "        if pivot != col:\n"
            "            mat[col], mat[pivot] = mat[pivot], mat[col]\n"
            "        pv = mat[col][col]\n"
            "        for c in range(col, n + 1):\n"
            "            mat[col][c] /= pv\n"
            "        for r in range(n):\n"
            "            if r != col and mat[r][col] != 0:\n"
            "                factor = mat[r][col]\n"
            "                for c in range(col, n + 1):\n"
            "                    mat[r][c] -= factor * mat[col][c]\n"
            "    return [mat[i][n] for i in range(n)]\n"
        ),
    },
    {
        "task_id": "math_xor_basis_max_subset",
        "category": "number_theory",
        "difficulty": "hard",
        "title": "Maximum Subset XOR via Linear Basis (GF(2) Gaussian Elimination)",
        "prompt": (
            "Given a list of non-negative integers `nums`, return the maximum possible bitwise XOR "
            "of any subset of `nums` (including the empty subset with XOR `0`)."
        ),
        "entrypoint": "max_subset_xor",
        "reference_complexity": "O(n * B) time, O(B) space where B = bit width",
        "tags": ["linear-basis", "xor", "gf2", "bitwise"],
        "tests": [
            "assert max_subset_xor([]) == 0",
            "assert max_subset_xor([0, 0, 0]) == 0",
            "assert max_subset_xor([3, 10, 5, 25, 2, 8]) == 31",
            "assert max_subset_xor([8, 1, 2, 12, 7, 6]) == 15",
            "assert max_subset_xor([1, 2, 4, 8, 16]) == 31",
            "assert max_subset_xor([9, 8, 5]) == 13",
        ],
        "reasoning": (
            "1. Subset XOR forms a vector space over GF(2). Any subset XOR is a linear combination of a "
            "minimal linearly independent basis `basis` indexed by highest set bit (at most B <= 64 vectors).\n"
            "2. Insertion: for each `x in nums`, repeatedly XOR `x` with `basis[msb]` if present; if `x` "
            "remains non-zero at a free MSB, store `basis[msb] = x`.\n"
            "3. Greedy maximization: iterate basis vectors from highest bit down to 0; if `(ans ^ vec) > ans`, "
            "update `ans ^= vec`. Because each basis vector's MSB is unique, setting a higher bit always beats "
            "any combination of lower bits!\n"
            "4. Edge cases: empty list -> 0, all zeros -> 0, linearly dependent duplicates.\n"
            "5. Complexity: O(n * B) time and O(B) space."
        ),
        "code": (
            "from typing import Dict, List\n\n\n"
            "def max_subset_xor(nums: List[int]) -> int:\n"
            '    """Compute maximum subset XOR using a GF(2) linear basis."""\n'
            "    basis: Dict[int, int] = {}\n"
            "    for x in nums:\n"
            "        cur = x\n"
            "        while cur:\n"
            "            msb = cur.bit_length() - 1\n"
            "            if msb in basis:\n"
            "                cur ^= basis[msb]\n"
            "            else:\n"
            "                basis[msb] = cur\n"
            "                break\n"
            "    ans = 0\n"
            "    for bit in sorted(basis.keys(), reverse=True):\n"
            "        cand = ans ^ basis[bit]\n"
            "        if cand > ans:\n"
            "            ans = cand\n"
            "    return ans\n"
        ),
    },
    {
        "task_id": "dp_stone_game_optimal_score",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Optimal Minimax Score Difference on Row of Coins",
        "prompt": (
            "Two players alternate taking either the leftmost or rightmost integer from `piles`. Both play "
            "optimally to maximize their own score minus the opponent's score. Return the first player's "
            "guaranteed score advantage (`first_score - second_score`). Return `0` for an empty list."
        ),
        "entrypoint": "optimal_end_pick_diff",
        "reference_complexity": "O(n^2) time, O(n) space",
        "tags": ["game-theory", "minimax", "interval-dp"],
        "tests": [
            "assert optimal_end_pick_diff([]) == 0",
            "assert optimal_end_pick_diff([7]) == 7",
            "assert optimal_end_pick_diff([1, 5, 2]) == -2",
            "assert optimal_end_pick_diff([1, 5, 233, 7]) == 222",
            "assert optimal_end_pick_diff([3, 9, 1, 2]) == 7",
        ],
        "reasoning": (
            "1. Zero-sum minimax interval DP: let `dp[i][j]` be the maximum net score advantage the current "
            "player can secure over the opponent on subarray `piles[i..j]`.\n"
            "2. Base case: `dp[i][i] = piles[i]`. Recurrence: taking `piles[i]` leaves the opponent an advantage "
            "of `dp[i+1][j]`, so net gain is `piles[i] - dp[i+1][j]`; symmetrically taking `piles[j]` yields "
            "`piles[j] - dp[i][j-1]`. Take the max.\n"
            "3. Space optimization: iterating `i` downward from `n - 1` to `0` and `j` upward from `i + 1` to `n - 1` "
            "lets a single 1D array `dp[j]` hold `dp[i+1][j]` (before overwrite) and `dp[i][j-1]` (already updated).\n"
            "4. Edge cases: empty list -> 0, single pile -> `piles[0]`, negative outcomes (first player loses).\n"
            "5. Complexity: O(n^2) time and O(n) space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def optimal_end_pick_diff(piles: List[int]) -> int:\n"
            '    """Return first player optimal score minus second player score in O(n) space."""\n'
            "    n = len(piles)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    dp = list(piles)\n"
            "    for i in range(n - 2, -1, -1):\n"
            "        pi = piles[i]\n"
            "        for j in range(i + 1, n):\n"
            "            take_left = pi - dp[j]\n"
            "            take_right = piles[j] - dp[j - 1]\n"
            "            dp[j] = take_left if take_left >= take_right else take_right\n"
            "    return dp[n - 1]\n"
        ),
    },
    {
        "task_id": "dp_palindrome_min_cuts",
        "category": "dynamic_programming",
        "difficulty": "hard",
        "title": "Minimum Cuts for Palindrome Partitioning",
        "prompt": (
            "Given a string `s`, return the minimum number of cuts needed to partition `s` into substrings "
            "that are all palindromes. For an empty string or single character, return `0`."
        ),
        "entrypoint": "min_palindrome_cuts",
        "reference_complexity": "O(n^2) time, O(n) space",
        "tags": ["dp", "palindrome", "expand-around-center"],
        "tests": [
            "assert min_palindrome_cuts('') == 0",
            "assert min_palindrome_cuts('a') == 0",
            "assert min_palindrome_cuts('aab') == 1",
            "assert min_palindrome_cuts('racecar') == 0",
            "assert min_palindrome_cuts('abacdcaba') == 0",
            "assert min_palindrome_cuts('abcbm') == 2",
        ],
        "reasoning": (
            "1. Naive DP stores an O(n^2) palindrome table `is_pal[i][j]`. Expanding around each palindrome "
            "center cuts space to O(n) while keeping O(n^2) time!\n"
            "2. Let `cuts[k]` = minimum cuts to partition prefix `s[:k]`, with `cuts[0] = -1` (sentinel so a "
            "palindrome starting at index 0 produces `cuts[0] + 1 = 0` cuts) and initial worst case `cuts[k] = k - 1`.\n"
            "3. For every center `c` in `0..n-1`, expand both odd `(c, c)` and even `(c, c + 1)` palindromes "
            "`s[l..r]`: whenever `s[l] == s[r]`, relax `cuts[r + 1] = min(cuts[r + 1], cuts[l] + 1)`.\n"
            "4. Because every palindrome ending at `r` has center `<= r`, all `cuts[l]` for `l <= c` are already "
            "finalized before center `c` expands past `c`.\n"
            "5. Edge cases: empty string, whole-string palindrome, all distinct chars. Complexity: O(n^2) time, O(n) space."
        ),
        "code": (
            "def min_palindrome_cuts(s: str) -> int:\n"
            '    """Return minimum cuts to partition s into palindromes in O(n^2) time, O(n) space."""\n'
            "    n = len(s)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    cuts = [i - 1 for i in range(n + 1)]\n"
            "    for center in range(n):\n"
            "        for l_init, r_init in ((center, center), (center, center + 1)):\n"
            "            l, r = l_init, r_init\n"
            "            while l >= 0 and r < n and s[l] == s[r]:\n"
            "                cand = cuts[l] + 1\n"
            "                if cand < cuts[r + 1]:\n"
            "                    cuts[r + 1] = cand\n"
            "                l -= 1\n"
            "                r += 1\n"
            "    return cuts[n]\n"
        ),
    },
    {
        "task_id": "math_catalan_parentheses_gen",
        "category": "backtracking_bitmask",
        "difficulty": "medium",
        "title": "Generate All Balanced Parentheses Strings in Lexicographical Order",
        "prompt": (
            "Given non-negative integer `n`, return a sorted list of all well-formed strings consisting "
            "of `n` pairs of parentheses `(` and `)`. For `n == 0`, return `['']`."
        ),
        "entrypoint": "generate_balanced_parens",
        "reference_complexity": "O(C_n * n) time and space where C_n is the n-th Catalan number",
        "tags": ["backtracking", "catalan", "pruning"],
        "tests": [
            "assert generate_balanced_parens(0) == ['']",
            "assert generate_balanced_parens(1) == ['()']",
            "assert generate_balanced_parens(2) == ['(())', '()()']",
            "assert generate_balanced_parens(3) == ['((()))', '(()())', '(())()', '()(())', '()()()']",
            "assert len(generate_balanced_parens(5)) == 42",
        ],
        "reasoning": (
            "1. A prefix of `(` and `)` can be extended to a valid balanced string iff `open_used <= n` and "
            "`close_used <= open_used` at every step (Dyck path invariant).\n"
            "2. Exploring `'('` before `')'` in DFS automatically emits strings in strict ASCII lexicographical "
            "order (`'(' < ')'`) without needing a final sort!\n"
            "3. Reuse a single mutable character buffer `buf` with push/pop so we only allocate strings at leaves.\n"
            "4. Edge cases: `n == 0` returns `['']`; total count matches the Catalan number `C_n = C(2n,n)/(n+1)`.\n"
            "5. Complexity: Optimal O(C_n * n) output-sensitive time, O(n) auxiliary stack space."
        ),
        "code": (
            "from typing import List\n\n\n"
            "def generate_balanced_parens(n: int) -> List[str]:\n"
            '    """Generate all n-pair balanced parentheses in lexicographical order."""\n'
            "    if n < 0:\n"
            "        return []\n"
            "    out: List[str] = []\n"
            "    buf: List[str] = []\n\n"
            "    def dfs(opened: int, closed: int) -> None:\n"
            "        if len(buf) == 2 * n:\n"
            "            out.append(''.join(buf))\n"
            "            return\n"
            "        if opened < n:\n"
            "            buf.append('(')\n"
            "            dfs(opened + 1, closed)\n"
            "            buf.pop()\n"
            "        if closed < opened:\n"
            "            buf.append(')')\n"
            "            dfs(opened, closed + 1)\n"
            "            buf.pop()\n\n"
            "    dfs(0, 0)\n"
            "    return out\n"
        ),
    },
    {
        "task_id": "dp_word_break_all_sentences",
        "category": "dynamic_programming",
        "difficulty": "medium",
        "title": "Word Break II: All Valid Dictionary Segmentations",
        "prompt": (
            "Given a string `s` and a list of dictionary words `word_dict`, return a sorted list of all "
            "possible space-separated sentences formed by segmenting `s` completely into dictionary words "
            "(words may be reused). Return `[]` if no valid segmentation exists."
        ),
        "entrypoint": "word_break_all",
        "reference_complexity": "O(n * L + output size) with memoization",
        "tags": ["dp", "memoization", "strings", "backtracking"],
        "tests": [
            "assert word_break_all('catsanddog', ['cat', 'cats', 'and', 'sand', 'dog']) == ['cat sand dog', 'cats and dog']",
            "assert word_break_all('pineapplepenapple', ['apple', 'pen', 'applepen', 'pine', 'pineapple']) == ['pine apple pen apple', 'pine applepen apple', 'pineapple pen apple']",
            "assert word_break_all('catsandog', ['cats', 'dog', 'sand', 'and', 'cat']) == []",
            "assert word_break_all('', ['a']) == ['']",
            "assert word_break_all('aaa', ['a', 'aa']) == ['a a a', 'a aa', 'aa a']",
        ],
        "reasoning": (
            "1. Unmemoized DFS re-explores dead suffixes exponentially (e.g. `'aaaa...b'` with `['a', 'aa']`). "
            "Top-down memoization over start index `i` caches the exact list of valid suffix segmentations for `s[i:]`.\n"
            "2. Bounding slice length to `max_len = max(len(w) for w in words)` avoids scanning substrings longer "
            "than any dictionary entry.\n"
            "3. Base case: `dfs(len(s))` returns `['']`. For each valid prefix `w = s[i:j]` in `word_set`, combine "
            "`w` with every non-empty tail `t` in `dfs(j)`.\n"
            "4. Sort the final result for deterministic lexicographical order; edge cases include empty `s` or empty `word_dict`.\n"
            "5. Complexity: O(n * max_len + total output characters) time."
        ),
        "code": (
            "from typing import Dict, List\n\n\n"
            "def word_break_all(s: str, word_dict: List[str]) -> List[str]:\n"
            '    """Return all sorted space-separated valid segmentations of s."""\n'
            "    if s == '':\n"
            "        return ['']\n"
            "    word_set = {w for w in word_dict if w}\n"
            "    if not word_set:\n"
            "        return []\n"
            "    max_len = max(len(w) for w in word_set)\n"
            "    n = len(s)\n"
            "    memo: Dict[int, List[str]] = {n: ['']}\n\n"
            "    def dfs(start: int) -> List[str]:\n"
            "        if start in memo:\n"
            "            return memo[start]\n"
            "        res: List[str] = []\n"
            "        end_limit = min(n, start + max_len)\n"
            "        for end in range(start + 1, end_limit + 1):\n"
            "            word = s[start:end]\n"
            "            if word in word_set:\n"
            "                for tail in dfs(end):\n"
            "                    res.append(f'{word} {tail}' if tail else word)\n"
            "        memo[start] = res\n"
            "        return res\n\n"
            "    return sorted(dfs(0))\n"
        ),
    },
]
