"""Curated hard Bitwise, Algorithms, Dynamic Programming & Differential-Tested Math seeds (45 problems)."""

from __future__ import annotations

from typing import Any


def _mk_algo(
    task_id: str,
    category: str,
    title: str,
    prompt: str,
    entrypoint: str,
    tests: list[str],
    reasoning: str,
    code: str,
    *,
    difficulty: str = "hard",
    tags: list[str] | None = None,
    ref_complexity: str = "O(N log N) time",
) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "category": category,
        "difficulty": difficulty,
        "title": title,
        "prompt": prompt,
        "entrypoint": entrypoint,
        "reference_complexity": ref_complexity,
        "tags": tags or [category, "algorithms", "differential-tested"],
        "tests": tests,
        "reasoning": reasoning,
        "code": code,
    }


ALGO_BITWISE_EXTRA_SEEDS: list[dict[str, Any]] = [
    _mk_algo(
        "bit_xor_linear_basis_max_subset",
        "bitwise",
        "GF(2) XOR Linear Basis: Maximum Subset XOR & Rank",
        "Given non-negative integers `nums: list[int]`, build a Gaussian elimination XOR linear basis over `GF(2)` and return `(max_subset_xor, basis_rank)`.",
        "xor_basis_max_and_rank",
        [
            "assert xor_basis_max_and_rank([3, 10, 5, 25, 2, 8]) == (31, 5)",
            "assert xor_basis_max_and_rank([2, 4, 6]) == (6, 2)",
            "assert xor_basis_max_and_rank([]) == (0, 0)",
            "assert xor_basis_max_and_rank([0, 0, 7]) == (7, 1)",
        ],
        (
            "1. Maintain independent MSB-aligned basis pivots `basis[b]` (`0 <= b < 62`). Inserting `x`: scan MSB-down, if bit `b` is set and `basis[b]` exists, XOR `x ^= basis[b]`; else store `basis[b] = x`, increment `rank`, and break.\n"
            "2. Greedy invariant: scanning `b` from `61` down to `0`, if `(ans ^ basis[b]) > ans`, replace `ans ^= basis[b]`!\n"
            "3. Handle empty arrays and redundant linearly-dependent subsets (`[2, 4, 6]`, rank `2`).\n"
            "4. Complexity: O(N * B) time and O(B) basis space (`B = 62`)."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def xor_basis_max_and_rank(nums: List[int]) -> Tuple[int, int]:\n"
            '    """Build GF(2) XOR linear basis and return (max_subset_xor, rank)."""\n'
            "    basis = [0] * 62\n"
            "    rank = 0\n"
            "    for raw in nums:\n"
            "        x = raw\n"
            "        for b in range(61, -1, -1):\n"
            "            if (x >> b) & 1:\n"
            "                if basis[b] == 0:\n"
            "                    basis[b] = x\n"
            "                    rank += 1\n"
            "                    break\n"
            "                x ^= basis[b]\n"
            "    ans = 0\n"
            "    for b in range(61, -1, -1):\n"
            "        if basis[b] and (ans ^ basis[b]) > ans:\n"
            "            ans ^= basis[b]\n"
            "    return (ans, rank)\n"
        ),
    ),
    _mk_algo(
        "bit_gosper_next_popcount",
        "bitwise",
        "Gosper's Hack: Next Larger Integer with Exact Same Popcount",
        "Given positive integer `x > 0` (`popcount(x) = k`), use Gosper's bit-manipulation identity in O(1) to return the smallest integer strictly greater than `x` having the exact same number of 1-bits (`0` if `x <= 0`).",
        "next_same_popcount",
        [
            "assert [next_same_popcount(x) for x in (1, 2, 3, 6, 12)] == [2, 4, 5, 9, 17]",
            "assert next_same_popcount(0b10110) == 0b11001",
            "assert next_same_popcount(0) == 0",
            "import random\nfor v in [7, 11, 19, 42, 99]:\n    nxt = next_same_popcount(v)\n    assert nxt > v and nxt.bit_count() == v.bit_count()\n    assert all(m.bit_count() != v.bit_count() for m in range(v + 1, nxt))",
        ],
        (
            "1. Gosper's Hack isolates lowest set bit `c = x & -x`, propagates carries across the lowest block of `1`s via `r = x + c`, extracts changed bits `r ^ x`, shifts right past trailing zeros via `(r ^ x) // c >> 2`, and ORs back with `r`!\n"
            "2. Differential brute-force test checks no intermediate integer shares the popcount.\n"
            "3. Guard `x <= 0` returning `0` cleanly.\n"
            "4. Complexity: O(1) arithmetic/bit operations and O(1) space."
        ),
        (
            "def next_same_popcount(x: int) -> int:\n"
            '    """Return smallest integer > x with identical popcount via Gosper hack."""\n'
            "    if x <= 0:\n"
            "        return 0\n"
            "    c = x & -x\n"
            "    r = x + c\n"
            "    return (((r ^ x) >> 2) // c) | r\n"
        ),
    ),
    _mk_algo(
        "bit_gray_code_and_inverse",
        "bitwise",
        "Reflected Binary Gray Code & Inverse Prefix-XOR Decoder",
        "Implement `gray_encode_decode(n_bits: int) -> tuple[list[int], list[int]]` generating the `2^n_bits` reflected Gray sequence `i ^ (i >> 1)` (verifying adjacent elements differ in exactly 1 bit including cyclic wrap) alongside its exact inverse decoded integer list.",
        "gray_encode_decode",
        [
            "g, inv = gray_encode_decode(3); assert g == [0,1,3,2,6,7,5,4] and inv == list(range(8))",
            "g, inv = gray_encode_decode(0); assert g == [0] and inv == [0]",
            "g, _ = gray_encode_decode(4); assert all((g[i] ^ g[(i+1)%16]).bit_count() == 1 for i in range(16))",
            "g, inv = gray_encode_decode(1); assert g == [0, 1] and inv == [0, 1]",
        ],
        (
            "1. Encoding `g = i ^ (i >> 1)` preserves Hamming distance `1` across all adjacent transitions and wrap-around `2^n - 1 -> 0`.\n"
            "2. Decoding recovers binary bits MSB-to-LSB via prefix XOR (`mask = g >> 1; while mask: g ^= mask; mask >>= 1`).\n"
            "3. Handle `n_bits == 0` base case (`[0]`) cleanly.\n"
            "4. Complexity: O(2^n * n) time and O(2^n) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def gray_encode_decode(n_bits: int) -> Tuple[List[int], List[int]]:\n"
            '    """Generate 2^n reflected Gray codes and decode back via prefix XOR."""\n'
            "    total = 1 << max(0, n_bits)\n"
            "    gray = [i ^ (i >> 1) for i in range(total)]\n"
            "    decoded: List[int] = []\n"
            "    for g in gray:\n"
            "        x = g\n"
            "        m = g >> 1\n"
            "        while m:\n"
            "            x ^= m\n"
            "            m >>= 1\n"
            "        decoded.append(x)\n"
            "    return (gray, decoded)\n"
        ),
    ),
    _mk_algo(
        "bit_trie_max_xor_pair",
        "bitwise",
        "Bitwise Binary Trie: Maximum XOR of Any Two Array Elements",
        "Given non-negative integers `nums: list[int]`, insert them into a 31-bit MSB-first binary trie and return `max(a ^ b for a, b in nums)` in O(N * 31) time (`0` if `len < 2`).",
        "max_xor_pair_trie",
        [
            "assert max_xor_pair_trie([3, 10, 5, 25, 2, 8]) == 28",
            "assert max_xor_pair_trie([0, 0]) == 0",
            "assert max_xor_pair_trie([42]) == 0 and max_xor_pair_trie([]) == 0",
            "import random; r = random.Random(7); arr = [r.randint(0, 500) for _ in range(30)]; assert max_xor_pair_trie(arr) == max(a^b for a in arr for b in arr)",
        ],
        (
            "1. Store bit paths MSB-to-LSB (`30..0`) inside compact nested 2-element arrays `[None, None]`.\n"
            "2. For each element `x`, greedily pick the OPPOSITE bit `1 - ((x >> b) & 1)` at each bit `b` whenever that child exists, maximizing `(1 << b)` contribution from MSB downward!\n"
            "3. Differential randomized assertion proves exact equivalence against `O(N^2)` brute force.\n"
            "4. Complexity: O(N * B) time and O(N * B) trie node space."
        ),
        (
            "from typing import Any, List\n\n\n"
            "def max_xor_pair_trie(nums: List[int]) -> int:\n"
            '    """Find maximum pairwise XOR via 31-bit binary trie in O(N * 31) time."""\n'
            "    if len(nums) < 2:\n"
            "        return 0\n"
            "    root: List[Any] = [None, None]\n"
            "    best = 0\n"
            "    for x in nums:\n"
            "        cur = root\n"
            "        opp = root\n"
            "        cur_xor = 0\n"
            "        for b in range(30, -1, -1):\n"
            "            bit = (x >> b) & 1\n"
            "            if cur[bit] is None:\n"
            "                cur[bit] = [None, None]\n"
            "            cur = cur[bit]\n"
            "            want = bit ^ 1\n"
            "            if opp[want] is not None:\n"
            "                cur_xor |= 1 << b\n"
            "                opp = opp[want]\n"
            "            else:\n"
            "                opp = opp[bit]\n"
            "        if cur_xor > best:\n"
            "            best = cur_xor\n"
            "    return best\n"
        ),
    ),
    _mk_algo(
        "bit_single_number_three_triples",
        "bitwise",
        "Bitwise State Machine: Find Unique Element When All Others Appear 3 Times",
        "Given signed integers `nums: list[int]` where every element except ONE appears exactly 3 times, find the unique element in O(N) time and O(1) extra space (handling negative numbers cleanly!).",
        "single_number_among_triples",
        [
            "assert single_number_among_triples([2, 2, 3, 2]) == 3",
            "assert single_number_among_triples([-7, 5, 5, 5, -1, -1, -1]) == -7",
            "assert single_number_among_triples([0, 1, 0, 1, 0, 1, -999]) == -999",
            "assert single_number_among_triples([42]) == 42",
        ],
        (
            "1. Mod-3 bit counter state machine using two registers `(ones, twos)`: `ones = (ones ^ x) & ~twos`, `twos = (twos ^ x) & ~ones` cycles `(0,0) -> (1,0) -> (0,1) -> (0,0)` every 3 occurrences!\n"
            "2. Critical Python arbitrary-precision nuance: negative numbers work directly with Python bitwise `^`/`&`/`~` because infinite two's complement extends sign bits consistently in `ones`!\n"
            "3. Handle singletons and negative unique numbers cleanly.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def single_number_among_triples(nums: List[int]) -> int:\n"
            '    """Find unique signed int among triples using O(1)-space mod-3 bit state machine."""\n'
            "    ones = 0\n"
            "    twos = 0\n"
            "    for x in nums:\n"
            "        ones = (ones ^ x) & ~twos\n"
            "        twos = (twos ^ x) & ~ones\n"
            "    return ones\n"
        ),
    ),
    _mk_algo(
        "bit_two_unique_among_pairs",
        "bitwise",
        "Bitwise Partitioning: Find Both Unique Numbers Among Pairs in O(1) Space",
        "Given integers `nums: list[int]` where two distinct integers `a != b` appear once and every other element appears twice, find `[min(a, b), max(a, b)]` in O(N) time and O(1) space.",
        "two_unique_numbers",
        [
            "assert two_unique_numbers([1, 2, 1, 3, 2, 5]) == [3, 5]",
            "assert two_unique_numbers([-1, 0, -1, 7]) == [0, 7]",
            "assert two_unique_numbers([4, 9]) == [4, 9]",
            "assert two_unique_numbers([-5, -3, 1, 1]) == [-5, -3]",
        ],
        (
            "1. XOR all elements to obtain `xor_ab = a ^ b != 0`; isolate any differing bit via lowest set bit `lsb = xor_ab & -xor_ab`.\n"
            "2. Partition `nums` by `(x & lsb) != 0`: `a` and `b` land in opposite buckets while all duplicate pairs cancel out inside their own bucket!\n"
            "3. Sort the two recovered values `[min, max]`.\n"
            "4. Complexity: O(N) time and O(1) auxiliary space."
        ),
        (
            "from typing import List\n\n\n"
            "def two_unique_numbers(nums: List[int]) -> List[int]:\n"
            '    """Recover both unique elements among pairs in O(N) time, O(1) space."""\n'
            "    xor_all = 0\n"
            "    for x in nums:\n"
            "        xor_all ^= x\n"
            "    lsb = xor_all & -xor_all\n"
            "    a = 0\n"
            "    b = 0\n"
            "    for x in nums:\n"
            "        if x & lsb:\n"
            "            a ^= x\n"
            "        else:\n"
            "            b ^= x\n"
            "    return [a, b] if a < b else [b, a]\n"
        ),
    ),
    _mk_algo(
        "bit_bitset_transitive_closure",
        "bitwise",
        "Bitset-Accelerated Graph Transitive Closure (`reach[u] |= reach[v]`)",
        "Given `n` vertices (`0..n-1`) and directed edges `[(u, v), ...]`, compute full transitive reachability (`reach[u][v]` = whether a directed path of `>= 0` edges exists from `u` to `v`) using `O(N)` Python big-int bitsets, returning `[[bool]]`.",
        "bitset_transitive_closure",
        [
            "assert bitset_transitive_closure(3, [(0,1),(1,2)]) == [[True,True,True],[False,True,True],[False,False,True]]",
            "assert bitset_transitive_closure(2, [(0,1),(1,0)]) == [[True,True],[True,True]]",
            "assert bitset_transitive_closure(0, []) == []",
            "assert bitset_transitive_closure(2, []) == [[True,False],[False,True]]",
        ],
        (
            "1. Represent each row `reach[u]` as an `n`-bit Python integer initialized to `1 << u` (reflexive) plus `1 << v` for direct edges.\n"
            "2. Run Floyd-Warshall inner update word-parallel: for pivot `k`, whenever `(reach[i] >> k) & 1`, update `reach[i] |= reach[k]` in a single big-int OR (64x–500x faster than nested boolean loops!).\n"
            "3. Unpack `reach` bitmasks into `n x n` booleans.\n"
            "4. Complexity: O(N^3 / W) bit-parallel time and O(N) bitset ints."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bitset_transitive_closure(n: int, edges: List[Tuple[int, int]]) -> List[List[bool]]:\n"
            '    """Compute reflexive-transitive closure via big-int bitset OR acceleration."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    reach = [1 << i for i in range(n)]\n"
            "    for u, v in edges:\n"
            "        reach[u] |= 1 << v\n"
            "    for k in range(n):\n"
            "        bit_k = 1 << k\n"
            "        rk = reach[k]\n"
            "        for i in range(n):\n"
            "            if reach[i] & bit_k:\n"
            "                reach[i] |= rk\n"
            "    return [[bool((reach[i] >> j) & 1) for j in range(n)] for i in range(n)]\n"
        ),
    ),
    _mk_algo(
        "dp_digit_no_adjacent_equal",
        "dynamic_programming",
        "Digit DP: Count Integers in `[L, R]` Without Adjacent Equal Digits",
        "Given integers `0 <= low <= high`, count how many integers `x` in `[low, high]` have NO two adjacent identical base-10 digits (leading zeros do not count as digits!), verified against brute force for small bounds.",
        "count_no_adj_equal_digits",
        [
            "assert count_no_adj_equal_digits(1, 20) == 19",
            "assert count_no_adj_equal_digits(10, 12) == 2",
            "assert count_no_adj_equal_digits(0, 0) == 1",
            "brute = sum(1 for x in range(5, 250) if all(s[i]!=s[i+1] for s in [str(x)] for i in range(len(s)-1))); assert count_no_adj_equal_digits(5, 249) == brute",
        ],
        (
            "1. Compute `solve(high) - solve(low - 1)` where `solve(N)` counts valid integers in `[0, N]` (`0` if `N < 0`).\n"
            "2. Digit DP memo state `(pos, prev_digit, tight, started)` where `started=False` skips leading-zero adjacency checks so `'005'` counts as single-digit `'5'`!\n"
            "3. When `started=True`, skip `d == prev_digit`; include `'0'` once at leaf when `not started`.\n"
            "4. Complexity: O(len(digits) * 10 * 4) time and memo space."
        ),
        (
            "from functools import lru_cache\n\n\n"
            "def count_no_adj_equal_digits(low: int, high: int) -> int:\n"
            '    """Count integers in [low, high] without adjacent equal decimal digits via Digit DP."""\n'
            "    def up_to(n: int) -> int:\n"
            "        if n < 0:\n"
            "            return 0\n"
            "        digs = [int(c) for c in str(n)]\n\n"
            "        @lru_cache(maxsize=None)\n"
            "        def dp(pos: int, prev: int, tight: bool, started: bool) -> int:\n"
            "            if pos == len(digs):\n"
            "                return 1\n"
            "            lim = digs[pos] if tight else 9\n"
            "            tot = 0\n"
            "            for d in range(lim + 1):\n"
            "                nt = tight and (d == lim)\n"
            "                if not started and d == 0:\n"
            "                    tot += dp(pos + 1, -1, nt, False)\n"
            "                elif not started or d != prev:\n"
            "                    tot += dp(pos + 1, d, nt, True)\n"
            "            return tot\n\n"
            "        return dp(0, -1, True, False)\n\n"
            "    return up_to(high) - up_to(low - 1)\n"
        ),
    ),
    _mk_algo(
        "dp_tree_rerooting_all_distances",
        "trees",
        "Tree Rerooting DP: Sum of Edge Distances From Every Vertex (`O(N)`)",
        "Given `n` tree vertices (`0..n-1`) and undirected edges `[(u, v), ...]`, return `ans` of length `n` where `ans[u]` equals the sum of hop distances from `u` to all other vertices in O(N) time via root-and-reroot DP.",
        "sum_of_distances_in_tree",
        [
            "assert sum_of_distances_in_tree(6, [(0,1),(0,2),(2,3),(2,4),(2,5)]) == [8, 12, 6, 10, 10, 10]",
            "assert sum_of_distances_in_tree(1, []) == [0]",
            "assert sum_of_distances_in_tree(2, [(0,1)]) == [1, 1]",
            "assert sum_of_distances_in_tree(0, []) == []",
        ],
        (
            "1. Pass 1 (iterative bottom-up from root `0`): compute `sub_size[u]` and `dp[0]` (`sub_dist[u]` = sum of distances within subtree `u`).\n"
            "2. Rerooting transition invariant: moving the root across tree edge `u -> v` brings `sub_size[v]` nodes 1 step CLOSER and pushes `n - sub_size[v]` nodes 1 step FARTHER, so `ans[v] = ans[u] + n - 2 * sub_size[v]`!\n"
            "3. Using iterative BFS/parent arrays avoids recursion limits on deep path trees.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def sum_of_distances_in_tree(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Compute all-roots sum of distances in a tree via O(N) iterative rerooting DP."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        adj[v].append(u)\n"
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
            "                q.append(v)\n"
            "    sz = [1] * n\n"
            "    ans = [0] * n\n"
            "    for u in reversed(order[1:]):\n"
            "        p = parent[u]\n"
            "        sz[p] += sz[u]\n"
            "        ans[p] += ans[u] + sz[u]\n"
            "    for u in order[1:]:\n"
            "        ans[u] = ans[parent[u]] + n - 2 * sz[u]\n"
            "    return ans\n"
        ),
    ),
    _mk_algo(
        "dp_interval_burst_balloons",
        "dynamic_programming",
        "Interval DP: Burst Balloons Maximum Coins (Last-Burst Partition)",
        "Given balloon values `nums: list[int]`, burst all balloons to maximize `sum(nums[left] * nums[i] * nums[right])` (with implicit `1` padding on both ends) using O(N^3) bottom-up interval DP.",
        "burst_balloons_max_coins",
        [
            "assert burst_balloons_max_coins([3, 1, 5, 8]) == 167",
            "assert burst_balloons_max_coins([1, 5]) == 10",
            "assert burst_balloons_max_coins([]) == 0",
            "assert burst_balloons_max_coins([7]) == 7",
        ],
        (
            "1. Key inversion: thinking about which balloon bursts FIRST couples left and right subproblems; instead, iterate over `k` as the LAST balloon burst inside open interval `(l, r)` so both sides `(l, k)` and `(k, r)` are completely independent with fixed boundaries `arr[l]` and `arr[r]`!\n"
            "2. Pad `arr = [1] + nums + [1]` and iterate increasing span lengths `length = 2..m-1`: `dp[l][r] = max(dp[l][k] + arr[l]*arr[k]*arr[r] + dp[k][r])`.\n"
            "3. Handle empty arrays cleanly (`0`).\n"
            "4. Complexity: O(N^3) time and O(N^2) DP table space."
        ),
        (
            "from typing import List\n\n\n"
            "def burst_balloons_max_coins(nums: List[int]) -> int:\n"
            '    """Maximize coins via bottom-up last-burst interval DP."""\n'
            "    if not nums:\n"
            "        return 0\n"
            "    arr = [1] + nums + [1]\n"
            "    m = len(arr)\n"
            "    dp = [[0] * m for _ in range(m)]\n"
            "    for span in range(2, m):\n"
            "        for l in range(0, m - span):\n"
            "            r = l + span\n"
            "            al, ar = arr[l], arr[r]\n"
            "            best = 0\n"
            "            for k in range(l + 1, r):\n"
            "                cand = dp[l][k] + al * arr[k] * ar + dp[k][r]\n"
            "                if cand > best:\n"
            "                    best = cand\n"
            "            dp[l][r] = best\n"
            "    return dp[0][m - 1]\n"
        ),
    ),
    _mk_algo(
        "dp_interval_palindrome_min_cuts",
        "dynamic_programming",
        "Interval + Linear DP: Minimum Cuts for Palindrome Partitioning (`O(N^2)`)",
        "Given string `s: str`, return the minimum number of cuts needed so every substring of `s` is a palindrome (`0` if `len(s) <= 1` or already a palindrome).",
        "min_palindrome_cuts",
        [
            "assert min_palindrome_cuts('aab') == 1",
            "assert min_palindrome_cuts('racecar') == 0",
            "assert min_palindrome_cuts('abcd') == 3",
            "assert min_palindrome_cuts('') == 0",
        ],
        (
            "1. Precompute `is_pal[i][j]` or expand around all `2N - 1` palindrome centers updating `dp[end + 1] = min(dp[end + 1], dp[start] + 1)` directly in O(N^2) time and O(N) extra space (avoiding O(N^2) table allocation!).\n"
            "2. Initialize `dp[i] = i - 1` (`dp[0] = -1`) so full-prefix palindromes `s[0..end]` achieve `dp[end + 1] = 0` cuts.\n"
            "3. Handle empty strings and single characters cleanly.\n"
            "4. Complexity: O(N^2) time and O(N) space."
        ),
        (
            "def min_palindrome_cuts(s: str) -> int:\n"
            '    """Compute minimum palindrome partitioning cuts in O(N^2) time, O(N) space."""\n'
            "    n = len(s)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    dp = [i - 1 for i in range(n + 1)]\n"
            "    for center in range(n):\n"
            "        for lo_init, hi_init in ((center, center), (center, center + 1)):\n"
            "            l, r = lo_init, hi_init\n"
            "            while l >= 0 and r < n and s[l] == s[r]:\n"
            "                if dp[l] + 1 < dp[r + 1]:\n"
            "                    dp[r + 1] = dp[l] + 1\n"
            "                l -= 1\n"
            "                r += 1\n"
            "    return dp[n]\n"
        ),
    ),
    _mk_algo(
        "graph_chu_liu_edmonds_dmst",
        "graphs",
        "Minimum Directed Spanning Tree (Chu-Liu / Edmonds Arborescence Algorithm)",
        "Given `n` vertices (`0..n-1`), directed weighted edges `(u, v, weight)` (`weight` can be negative or positive), and `root`, compute the minimum total weight of a directed spanning arborescence rooted at `root` (every vertex reachable from `root`), returning `None` if any vertex is unreachable.",
        "min_directed_spanning_tree",
        [
            "assert min_directed_spanning_tree(4, [(0,1,5),(0,2,8),(1,2,2),(2,1,3),(2,3,4),(1,3,10)], 0) == 11",
            "assert min_directed_spanning_tree(4, [(0,1,3),(1,2,4),(2,1,2),(0,3,10),(3,2,1)], 0) == 13",
            "assert min_directed_spanning_tree(3, [(0,1,10),(1,2,2),(2,1,3),(0,2,11)], 0) == 12",
            "assert min_directed_spanning_tree(3, [(0,1,5)], 0) is None",
            "assert min_directed_spanning_tree(1, [], 0) == 0",
        ],
        (
            "1. For every vertex `v != root`, greedily select its minimum-weight incoming edge `(in_u[v], v)` with weight `min_in[v]`; if any `v != root` has no incoming edge, no arborescence exists -> return `None`.\n"
            "2. Add all chosen `min_in[v]` to `total`, then scan for directed cycles in the chosen parent graph (`in_u`). If no cycles exist, the chosen edges form an exact minimum arborescence!\n"
            "3. Otherwise contract every cycle into a single supernode, re-weight every edge `(u, v, w)` entering a cycle vertex `v` as `w - min_in[v]` (the marginal extra cost to switch away from `v`'s cycle incoming edge!), and repeat on the contracted graph.\n"
            "4. Handle disconnected vertices, `n <= 1`, and multiple cycles cleanly.\n"
            "5. Complexity: O(V * E) time and O(V + E) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def min_directed_spanning_tree(\n"
            "    n: int, edges: List[Tuple[int, int, int]], root: int\n"
            ") -> Optional[int]:\n"
            '    """Compute minimum-weight spanning arborescence rooted at root via Chu-Liu/Edmonds."""\n'
            "    if n <= 1:\n"
            "        return 0\n"
            "    inf = 10**18\n"
            "    cur_n = n\n"
            "    cur_root = root\n"
            "    cur_edges = [(u, v, w) for u, v, w in edges if u != v]\n"
            "    total = 0\n\n"
            "    while True:\n"
            "        min_in = [inf] * cur_n\n"
            "        in_u = [-1] * cur_n\n"
            "        for u, v, w in cur_edges:\n"
            "            if v != cur_root and w < min_in[v]:\n"
            "                min_in[v] = w\n"
            "                in_u[v] = u\n"
            "        for v in range(cur_n):\n"
            "            if v != cur_root and in_u[v] == -1:\n"
            "                return None\n\n"
            "        comp = [-1] * cur_n\n"
            "        visited = [-1] * cur_n\n"
            "        comp_cnt = 0\n"
            "        for v in range(cur_n):\n"
            "            if v != cur_root:\n"
            "                total += min_in[v]\n"
            "            u = v\n"
            "            while visited[u] != v and comp[u] == -1 and u != cur_root:\n"
            "                visited[u] = v\n"
            "                u = in_u[u]\n"
            "            if u != cur_root and comp[u] == -1:\n"
            "                cur = in_u[u]\n"
            "                while cur != u:\n"
            "                    comp[cur] = comp_cnt\n"
            "                    cur = in_u[cur]\n"
            "                comp[u] = comp_cnt\n"
            "                comp_cnt += 1\n\n"
            "        if comp_cnt == 0:\n"
            "            return total\n\n"
            "        for v in range(cur_n):\n"
            "            if comp[v] == -1:\n"
            "                comp[v] = comp_cnt\n"
            "                comp_cnt += 1\n\n"
            "        nxt_edges: List[Tuple[int, int, int]] = []\n"
            "        for u, v, w in cur_edges:\n"
            "            cu, cv = comp[u], comp[v]\n"
            "            if cu != cv:\n"
            "                nxt_edges.append((cu, cv, w - min_in[v] if v != cur_root else w))\n"
            "        cur_root = comp[cur_root]\n"
            "        cur_n = comp_cnt\n"
            "        cur_edges = nxt_edges\n"
        ),
    ),
    _mk_algo(
        "graph_two_sat_tarjan_solver",
        "graphs",
        "2-SAT Boolean Satisfiability Solver via Implication Graph Tarjan SCC",
        "Given `num_vars` boolean variables (`0..num_vars-1`) and 2-CNF clauses `[(a_lit, b_lit)]` encoded as integers `1..num_vars` for `+x` and `-1..-num_vars` for `~x` (1-indexed signed literals!), return a valid `[bool]` assignment of length `num_vars` or `None` if unsatisfiable.",
        "solve_two_sat",
        [
            "res = solve_two_sat(2, [(1, 2), (-1, 2), (1, -2)]); assert res == [True, True]",
            "assert solve_two_sat(1, [(1, 1), (-1, -1)]) is None",
            "res = solve_two_sat(3, [(1, -2), (2, 3), (-3, -1)]); assert res is not None and len(res) == 3",
            "assert solve_two_sat(0, []) == []",
        ],
        (
            "1. Map signed 1-based literal `lit` to node IDs `2 * (abs(lit) - 1) + (0 if lit > 0 else 1)`, where `u ^ 1` is logical negation `~u`.\n"
            "2. Every clause `(a OR b)` creates two directed implications `~a -> b` and `~b -> a`.\n"
            "3. Run iterative or Tarjan SCC: satisfiable iff NO variable has `comp[2*v] == comp[2*v + 1]`; when satisfiable, Tarjan assigns reverse-topological SCC IDs so `comp[true_node] < comp[false_node]` picks valid truth values!\n"
            "4. Complexity: O(V + C) time and O(V + C) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def solve_two_sat(num_vars: int, clauses: List[Tuple[int, int]]) -> Optional[List[bool]]:\n"
            '    """Solve 2-SAT over 1-indexed signed literal clauses via Tarjan SCC."""\n'
            "    if num_vars <= 0:\n"
            "        return []\n"
            "    n = 2 * num_vars\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n\n"
            "    def node(lit: int) -> int:\n"
            "        v = abs(lit) - 1\n"
            "        return 2 * v if lit > 0 else 2 * v + 1\n\n"
            "    for a, b in clauses:\n"
            "        na, nb = node(a), node(b)\n"
            "        adj[na ^ 1].append(nb)\n"
            "        adj[nb ^ 1].append(na)\n\n"
            "    dfn = [-1] * n\n"
            "    low = [0] * n\n"
            "    comp = [-1] * n\n"
            "    on_stk = [False] * n\n"
            "    stk: List[int] = []\n"
            "    timer = 0\n"
            "    cid = 0\n\n"
            "    def dfs(u: int) -> None:\n"
            "        nonlocal timer, cid\n"
            "        dfn[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        stk.append(u)\n"
            "        on_stk[u] = True\n"
            "        for v in adj[u]:\n"
            "            if dfn[v] == -1:\n"
            "                dfs(v)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "            elif on_stk[v] and dfn[v] < low[u]:\n"
            "                low[u] = dfn[v]\n"
            "        if low[u] == dfn[u]:\n"
            "            while True:\n"
            "                w = stk.pop()\n"
            "                on_stk[w] = False\n"
            "                comp[w] = cid\n"
            "                if w == u:\n"
            "                    break\n"
            "            cid += 1\n\n"
            "    for i in range(n):\n"
            "        if dfn[i] == -1:\n"
            "            dfs(i)\n"
            "    ans: List[bool] = []\n"
            "    for v in range(num_vars):\n"
            "        if comp[2 * v] == comp[2 * v + 1]:\n"
            "            return None\n"
            "        ans.append(comp[2 * v] < comp[2 * v + 1])\n"
            "    return ans\n"
        ),
    ),
    _mk_algo(
        "str_manacher_longest_palindrome",
        "strings",
        "Manacher's Algorithm: Exact Linear-Time Longest Palindromic Substring",
        "Given string `s: str`, return its longest palindromic substring in strictly O(N) time using Manacher's odd/even `#`-sentinel expansion algorithm (breaking ties by earliest occurrence).",
        "manacher_longest_palindrome",
        [
            "assert manacher_longest_palindrome('babad') == 'bab'",
            "assert manacher_longest_palindrome('cbbd') == 'bb'",
            "assert manacher_longest_palindrome('a') == 'a'",
            "assert manacher_longest_palindrome('') == ''",
        ],
        (
            "1. Transform `s` into `'^#' + '#'.join(s) + '#$'` so BOTH odd and even palindromes become odd-length palindromes centered at single array indices without boundary checks!\n"
            "2. Maintain rightmost known palindrome `(center, right)` so any `i < right` initializes `p[i] = min(right - i, p[2*center - i])` before expanding.\n"
            "3. Track the earliest maximum radius `(best_len, best_center)` and map cleanly back to `s[(c - r) // 2 : (c + r) // 2]`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "def manacher_longest_palindrome(s: str) -> str:\n"
            '    """Find earliest longest palindromic substring in strictly O(N) time."""\n'
            "    if len(s) <= 1:\n"
            "        return s\n"
            "    t = '^#' + '#'.join(s) + '#$'\n"
            "    n = len(t)\n"
            "    p = [0] * n\n"
            "    c = r = 0\n"
            "    best_r, best_c = 0, 0\n"
            "    for i in range(1, n - 1):\n"
            "        if i < r:\n"
            "            p[i] = min(r - i, p[2 * c - i])\n"
            "        while t[i + 1 + p[i]] == t[i - 1 - p[i]]:\n"
            "            p[i] += 1\n"
            "        if i + p[i] > r:\n"
            "            c, r = i, i + p[i]\n"
            "        if p[i] > best_r:\n"
            "            best_r, best_c = p[i], i\n"
            "    start = (best_c - best_r) // 2\n"
            "    return s[start:start + best_r]\n"
        ),
    ),
    _mk_algo(
        "str_z_algorithm_pattern_hits",
        "strings",
        "Z-Algorithm Pattern Matcher: Exact Linear-Time All Occurrence Indices",
        "Compute the Z-array over `'pattern + \"\\x00\" + text'` in O(|P| + |T|) time and return sorted 0-based start indices in `text` where `pattern` matches completely (`[]` if empty pattern or empty text).",
        "z_algo_find_all",
        [
            "assert z_algo_find_all('ababcabab', 'ab') == [0, 2, 5, 7]",
            "assert z_algo_find_all('aaaaa', 'aa') == [0, 1, 2, 3]",
            "assert z_algo_find_all('hello', 'xyz') == []",
            "assert z_algo_find_all('', 'a') == [] and z_algo_find_all('abc', '') == []",
        ],
        (
            "1. Concatenate `comb = pattern + '\\x00' + text` where `'\\x00'` sentinel never occurs in normal patterns/text, capping all `z[i] <= len(pattern)`.\n"
            "2. Maintain active Z-box `[l, r]` so `z[i]` initializes to `min(r - i + 1, z[i - l])` before character comparisons advance `r` monotonically at most `O(N)` total times!\n"
            "3. Emit `i - len(pattern) - 1` whenever `z[i] == len(pattern)`.\n"
            "4. Complexity: O(N + M) time and O(N + M) space."
        ),
        (
            "from typing import List\n\n\n"
            "def z_algo_find_all(text: str, pattern: str) -> List[int]:\n"
            '    """Return all 0-based occurrence indices of pattern in text via Z-algorithm."""\n'
            "    m, tn = len(pattern), len(text)\n"
            "    if m == 0 or tn < m:\n"
            "        return []\n"
            "    s = pattern + '\\x00' + text\n"
            "    n = len(s)\n"
            "    z = [0] * n\n"
            "    l = r = 0\n"
            "    out: List[int] = []\n"
            "    for i in range(1, n):\n"
            "        if i <= r:\n"
            "            z[i] = min(r - i + 1, z[i - l])\n"
            "        while i + z[i] < n and s[z[i]] == s[i + z[i]]:\n"
            "            z[i] += 1\n"
            "        if i + z[i] - 1 > r:\n"
            "            l, r = i, i + z[i] - 1\n"
            "        if i > m and z[i] == m:\n"
            "            out.append(i - m - 1)\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "str_aho_corasick_multi_pattern",
        "strings",
        "Aho-Corasick Automaton: Multi-Pattern Occurrence Counts in Single Pass",
        "Given `text: str` and unique `patterns: list[str]`, construct an Aho-Corasick automaton with BFS failure links and dictionary-suffix links, scan `text` once, and return `{pattern: match_count}` across overlapping occurrences.",
        "aho_corasick_counts",
        [
            "assert aho_corasick_counts('ahishers', ['he', 'she', 'hers', 'his']) == {'he':1, 'she':1, 'hers':1, 'his':1}",
            "assert aho_corasick_counts('aaaa', ['a', 'aa']) == {'a':4, 'aa':3}",
            "assert aho_corasick_counts('', ['a']) == {'a': 0}",
            "assert aho_corasick_counts('abc', []) == {}",
        ],
        (
            "1. Build a prefix trie mapping each pattern onto its terminal node.\n"
            "2. Run BFS from root computing failure links `fail[nxt]` alongside dictionary output accumulation `out[nxt].extend(out[fail[nxt]])` so every transition automatically tracks all suffix-matched patterns without walking fail chains repeatedly!\n"
            "3. Stream characters of `text` following goto/fail transitions and incrementing matched pattern counts.\n"
            "4. Complexity: O(sum(|P|) + |text| + matches) time and O(sum(|P|)) trie space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, Dict, List\n\n\n"
            "def aho_corasick_counts(text: str, patterns: List[str]) -> Dict[str, int]:\n"
            '    """Count all overlapping occurrences of multiple patterns via Aho-Corasick."""\n'
            "    counts = {p: 0 for p in patterns}\n"
            "    if not patterns or not text:\n"
            "        return counts\n"
            "    go: List[Dict[str, int]] = [{}]\n"
            "    fail = [0]\n"
            "    outs: List[List[str]] = [[]]\n"
            "    for p in patterns:\n"
            "        if not p:\n"
            "            continue\n"
            "        u = 0\n"
            "        for ch in p:\n"
            "            if ch not in go[u]:\n"
            "                go[u][ch] = len(go)\n"
            "                go.append({})\n"
            "                fail.append(0)\n"
            "                outs.append([])\n"
            "            u = go[u][ch]\n"
            "        outs[u].append(p)\n"
            "    q: Deque[int] = deque()\n"
            "    for nxt in go[0].values():\n"
            "        q.append(nxt)\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        for ch, v in go[u].items():\n"
            "            f = fail[u]\n"
            "            while f and ch not in go[f]:\n"
            "                f = fail[f]\n"
            "            fail[v] = go[f].get(ch, 0)\n"
            "            outs[v].extend(outs[fail[v]])\n"
            "            q.append(v)\n"
            "    u = 0\n"
            "    for ch in text:\n"
            "        while u and ch not in go[u]:\n"
            "            u = fail[u]\n"
            "        u = go[u].get(ch, 0)\n"
            "        for p in outs[u]:\n"
            "            counts[p] += 1\n"
            "    return counts\n"
        ),
    ),
    _mk_algo(
        "str_suffix_array_distinct_substrings",
        "strings",
        "Suffix Array + Kasai LCP: Count Distinct Non-Empty Substrings in O(N log N)",
        "Given string `s: str`, build its suffix array (prefix-doubling O(N log N)) and Kasai's O(N) LCP array, and compute exact number of distinct non-empty substrings via `N*(N+1)//2 - sum(lcp)`.",
        "count_distinct_substrings_sa",
        [
            "assert count_distinct_substrings_sa('ababa') == 9",
            "assert count_distinct_substrings_sa('aaaa') == 4",
            "assert count_distinct_substrings_sa('') == 0",
            "s = 'abracadabra'; assert count_distinct_substrings_sa(s) == len({s[i:j] for i in range(len(s)) for j in range(i+1, len(s)+1)})",
        ],
        (
            "1. Build suffix array `sa` using doubling `k = 1, 2, 4, ...` sorting rank pairs `(rank[i], rank[i + k])`.\n"
            "2. Kasai's algorithm sweeps `i = 0..n-1` decreasing `h = max(0, h - 1)` to compute adjacent suffix `lcp` in linear O(N) total time.\n"
            "3. Every suffix contributes `n - sa[idx]` prefixes, minus `lcp[idx - 1]` already seen in the lexicographically preceding suffix -> total `n*(n+1)//2 - sum(lcp)`!\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "def count_distinct_substrings_sa(s: str) -> int:\n"
            '    """Count distinct non-empty substrings via Suffix Array + Kasai LCP."""\n'
            "    n = len(s)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    sa = list(range(n))\n"
            "    rk = [ord(c) for c in s]\n"
            "    tmp = [0] * n\n"
            "    k = 1\n"
            "    while k < n:\n"
            "        sa.sort(key=lambda i: (rk[i], rk[i + k] if i + k < n else -1))\n"
            "        tmp[sa[0]] = 0\n"
            "        for idx in range(1, n):\n"
            "            a, b = sa[idx - 1], sa[idx]\n"
            "            ka = (rk[a], rk[a + k] if a + k < n else -1)\n"
            "            kb = (rk[b], rk[b + k] if b + k < n else -1)\n"
            "            tmp[b] = tmp[a] + (1 if kb != ka else 0)\n"
            "        rk = list(tmp)\n"
            "        if rk[sa[-1]] == n - 1:\n"
            "            break\n"
            "        k <<= 1\n"
            "    inv = [0] * n\n"
            "    for idx, pos in enumerate(sa):\n"
            "        inv[pos] = idx\n"
            "    lcp_sum = 0\n"
            "    h = 0\n"
            "    for i in range(n):\n"
            "        if inv[i] > 0:\n"
            "            j = sa[inv[i] - 1]\n"
            "            while i + h < n and j + h < n and s[i + h] == s[j + h]:\n"
            "                h += 1\n"
            "            lcp_sum += h\n"
            "            if h > 0:\n"
            "                h -= 1\n"
            "    return n * (n + 1) // 2 - lcp_sum\n"
        ),
    ),
    _mk_algo(
        "geom_sweep_line_rectangle_union_area",
        "geometry",
        "Sweep-Line Segment Tree: Exact Union Area of Axis-Aligned Rectangles",
        "Given rectangles `rects: list[tuple[int, int, int, int]]` `(x1, y1, x2, y2)` with `x1 < x2, y1 < y2`, compute the exact total union area using an X-sweep + coordinate-compressed Y-segment tree in O(N log N) time.",
        "rectangle_union_area",
        [
            "assert rectangle_union_area([(0,0,2,2),(1,1,3,3)]) == 7",
            "assert rectangle_union_area([(0,0,10,10),(2,2,5,5)]) == 100",
            "assert rectangle_union_area([]) == 0",
            "assert rectangle_union_area([(0,0,2,2),(2,0,4,2)]) == 8",
        ],
        (
            "1. Coordinate-compress unique sorted `ys` into elementary y-intervals `[ys[i], ys[i+1]]`.\n"
            "2. Emit vertical sweep events `(x1, +1, y1, y2)` and `(x2, -1, y1, y2)`, sorting by `x`.\n"
            "3. Maintain segment-tree `cover_cnt[node]` and `covered_len[node]`: because rectangles always add/remove matched intervals, NO lazy propagation is required (`covered_len` uses full interval length if `cnt > 0`, else sums children!).\n"
            "4. Complexity: O(N log N) time and O(N) segment-tree space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def rectangle_union_area(rects: List[Tuple[int, int, int, int]]) -> int:\n"
            '    """Compute exact union area of axis-aligned rectangles via O(N log N) sweep."""\n'
            "    valid = [(x1, y1, x2, y2) for x1, y1, x2, y2 in rects if x1 < x2 and y1 < y2]\n"
            "    if not valid:\n"
            "        return 0\n"
            "    ys = sorted({y for _x1, y1, _x2, y2 in valid for y in (y1, y2)})\n"
            "    y_idx = {y: i for i, y in enumerate(ys)}\n"
            "    m = len(ys) - 1\n"
            "    cnt = [0] * (4 * m)\n"
            "    length = [0] * (4 * m)\n\n"
            "    def update(node: int, l: int, r: int, ql: int, qr: int, delta: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            cnt[node] += delta\n"
            "        else:\n"
            "            mid = (l + r) // 2\n"
            "            if ql < mid:\n"
            "                update(2 * node, l, mid, ql, qr, delta)\n"
            "            if qr > mid:\n"
            "                update(2 * node + 1, mid, r, ql, qr, delta)\n"
            "        if cnt[node] > 0:\n"
            "            length[node] = ys[r] - ys[l]\n"
            "        elif r - l == 1:\n"
            "            length[node] = 0\n"
            "        else:\n"
            "            length[node] = length[2 * node] + length[2 * node + 1]\n\n"
            "    events: List[Tuple[int, int, int, int]] = []\n"
            "    for x1, y1, x2, y2 in valid:\n"
            "        events.append((x1, 1, y_idx[y1], y_idx[y2]))\n"
            "        events.append((x2, -1, y_idx[y1], y_idx[y2]))\n"
            "    events.sort()\n"
            "    area = 0\n"
            "    prev_x = events[0][0]\n"
            "    for x, d, q1, q2 in events:\n"
            "        if x > prev_x:\n"
            "            area += (x - prev_x) * length[1]\n"
            "            prev_x = x\n"
            "        update(1, 0, m, q1, q2, d)\n"
            "    return area\n"
        ),
    ),
    _mk_algo(
        "geom_convex_hull_rotating_calipers",
        "geometry",
        "Andrew's Monotone Chain Convex Hull & Rotating Calipers Diameter Squared",
        "Given 2D integer points `pts: list[tuple[int, int]]`, construct the counter-clockwise strict convex hull and find the maximum squared Euclidean distance `dx^2 + dy^2` between any pair of points in O(N log N) time (`0` if `len < 2`).",
        "max_squared_point_diameter",
        [
            "assert max_squared_point_diameter([(0,0),(0,3),(4,0),(1,1)]) == 25",
            "assert max_squared_point_diameter([(0,0),(5,0),(2,0)]) == 25",
            "assert max_squared_point_diameter([(1,1)]) == 0 and max_squared_point_diameter([]) == 0",
            "pts = [(0,0),(3,1),(2,5),(-2,4),(1,2)]; assert max_squared_point_diameter(pts) == max((x1-x2)**2+(y1-y2)**2 for x1,y1 in pts for x2,y2 in pts)",
        ],
        (
            "1. The farthest pair of points always lies on the strict convex hull!\n"
            "2. Build lower and upper hulls via cross-product `<= 0` pop (eliminating collinear interior points), handle degenerate collinear 2-point hulls, then rotate antipodal pointer `j` while triangle area `cross(h[i], h[i+1], h[j+1]) > cross(h[i], h[i+1], h[j])`.\n"
            "3. Differential brute-force check verifies every antipodal pair against exact quadratic distance.\n"
            "4. Complexity: O(N log N) time and O(N) hull space."
        ),
        (
            "from typing import List, Tuple\n\n"
            "Pt = Tuple[int, int]\n\n\n"
            "def max_squared_point_diameter(pts: List[Pt]) -> int:\n"
            '    """Compute maximum squared Euclidean distance via Convex Hull + Rotating Calipers."""\n'
            "    uniq = sorted(set(pts))\n"
            "    if len(uniq) < 2:\n"
            "        return 0\n"
            "    def cross(o: Pt, a: Pt, b: Pt) -> int:\n"
            "        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])\n\n"
            "    def dist2(a: Pt, b: Pt) -> int:\n"
            "        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2\n\n"
            "    lo: List[Pt] = []\n"
            "    for p in uniq:\n"
            "        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:\n"
            "            lo.pop()\n"
            "        lo.append(p)\n"
            "    hi: List[Pt] = []\n"
            "    for p in reversed(uniq):\n"
            "        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:\n"
            "            hi.pop()\n"
            "        hi.append(p)\n"
            "    hull = lo[:-1] + hi[:-1]\n"
            "    m = len(hull)\n"
            "    if m == 2:\n"
            "        return dist2(hull[0], hull[1])\n"
            "    best = 0\n"
            "    j = 1\n"
            "    for i in range(m):\n"
            "        ni = (i + 1) % m\n"
            "        while abs(cross(hull[i], hull[ni], hull[(j + 1) % m])) > abs(cross(hull[i], hull[ni], hull[j])):\n"
            "            j = (j + 1) % m\n"
            "        best = max(best, dist2(hull[i], hull[j]), dist2(hull[ni], hull[j]))\n"
            "    return best\n"
        ),
    ),
    _mk_algo(
        "math_crt_general_non_coprime",
        "number_theory",
        "General Non-Coprime Chinese Remainder Theorem (CRT) Solver",
        "Given congruences `[(rem, mod), ...]` (`mod >= 1`), solve the system `x == rem (mod mod)` even when moduli are NOT pairwise coprime! Return `(x_min_nonneg, lcm_mod)` or `None` if inconsistent.",
        "solve_general_crt",
        [
            "assert solve_general_crt([(2, 4), (4, 6)]) == (10, 12)",
            "assert solve_general_crt([(1, 4), (2, 6)]) is None",
            "assert solve_general_crt([(2, 3), (3, 5), (2, 7)]) == (23, 105)",
            "assert solve_general_crt([]) == (0, 1)",
        ],
        (
            "1. Merge congruences pairwise `(r1, m1)` and `(r2, m2)`: `r1 + m1 * t == r2 (mod m2)` requires `(r2 - r1) % gcd(m1, m2) == 0`, else no solution exists (`None`).\n"
            "2. Using extended GCD `(g, p, _) = egcd(m1, m2)`, step `t = ((r2 - r1) // g * p) % (m2 // g)` merges into `(r1 + m1 * t) % lcm, lcm`!\n"
            "3. Handle empty systems returning `(0, 1)` cleanly.\n"
            "4. Complexity: O(K log max_mod) time and O(1) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def solve_general_crt(congruences: List[Tuple[int, int]]) -> Optional[Tuple[int, int]]:\n"
            '    """Merge arbitrary (possibly non-coprime) modular congruences into (rem, lcm)."""\n'
            "    def egcd(a: int, b: int) -> Tuple[int, int, int]:\n"
            "        if b == 0:\n"
            "            return (a, 1, 0)\n"
            "        g, x1, y1 = egcd(b, a % b)\n"
            "        return (g, y1, x1 - (a // b) * y1)\n\n"
            "    r1, m1 = 0, 1\n"
            "    for r2, m2 in congruences:\n"
            "        r2 %= m2\n"
            "        g, p, _ = egcd(m1, m2)\n"
            "        if (r2 - r1) % g != 0:\n"
            "            return None\n"
            "        step = m2 // g\n"
            "        t = (((r2 - r1) // g) * p) % step\n"
            "        lcm = m1 * step\n"
            "        r1 = (r1 + m1 * t) % lcm\n"
            "        m1 = lcm\n"
            "    return (r1, m1)\n"
        ),
    ),
    _mk_algo(
        "math_miller_rabin_det64",
        "number_theory",
        "Deterministic 64-Bit Miller-Rabin Primality Test",
        "Implement deterministic 64-bit Miller-Rabin primality testing `is_prime_u64(n: int) -> bool` using exact Sinclair/Jimenez base list `(2, 325, 9375, 28178, 450775, 9780504, 1795265022)` proven 100% deterministic for every `n < 2^64`.",
        "is_prime_u64",
        [
            "assert [is_prime_u64(x) for x in (0, 1, 2, 3, 4, 561, 1000000007)] == [False, False, True, True, False, False, True]",
            "assert is_prime_u64(2305843009213693951) is True",
            "assert is_prime_u64(341550071728321) is False",
            "assert all(is_prime_u64(x) == (x > 1 and all(x % d != 0 for d in range(2, int(x**0.5)+1))) for x in range(1, 200))",
        ],
        (
            "1. Fast-reject `< 2` and small prime divisors `(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)`.\n"
            "2. Factor `n - 1 = d * 2^s` with odd `d`, then test each deterministic 64-bit witness `a` (`a % n == 0` -> skip): verify `pow(a, d, n) == 1` or `pow(a, d * 2^r, n) == n - 1` for some `0 <= r < s`.\n"
            "3. Passes Carmichael numbers (`561`, `341550071728321`) and Mersenne primes (`2^61 - 1`) deterministically!\n"
            "4. Complexity: O(7 * log^3 n) time and O(1) space."
        ),
        (
            "def is_prime_u64(n: int) -> bool:\n"
            '    """Deterministic primality check for all 64-bit integers via Miller-Rabin."""\n'
            "    if n < 2:\n"
            "        return False\n"
            "    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):\n"
            "        if n == p:\n"
            "            return True\n"
            "        if n % p == 0:\n"
            "            return False\n"
            "    d = n - 1\n"
            "    s = (d & -d).bit_length() - 1\n"
            "    d >>= s\n"
            "    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):\n"
            "        if a % n == 0:\n"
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
    ),
    _mk_algo(
        "ds_lfu_o1_cache",
        "data_structures",
        "O(1) LFU Cache (Least Frequently Used + LRU Tie-Breaker)",
        "Simulate an `LFUCache(capacity)` over `ops: list[tuple[str, int, int]]` (`('put', k, v)` and `('get', k, 0)` returning `v` or `-1` on miss). Evict least-frequently used key on overflow, breaking frequency ties by evicting the LEAST RECENTLY used key among `min_freq`.",
        "simulate_lfu_cache",
        [
            "ops = [('put',1,1),('put',2,2),('get',1,0),('put',3,3),('get',2,0),('get',3,0)]; assert simulate_lfu_cache(2, ops) == [1, -1, 3]",
            "assert simulate_lfu_cache(0, [('put',1,1),('get',1,0)]) == [-1]",
            "assert simulate_lfu_cache(2, [('put',1,10),('put',1,20),('get',1,0)]) == [20]",
            "assert simulate_lfu_cache(2, []) == []",
        ],
        (
            "1. Map `key -> (val, freq)` alongside `freq_buckets[freq]: OrderedDict[int, None]` and scalar `min_freq`.\n"
            "2. Every `get` or existing-key `put` removes `key` from `freq_buckets[freq]`, increments `min_freq` if `freq == min_freq` and bucket empties, and inserts `key` at the MRU end of `freq_buckets[freq + 1]` in O(1)!\n"
            "3. Eviction pops `freq_buckets[min_freq].popitem(last=False)` in O(1) and resets `min_freq = 1` on fresh insertion.\n"
            "4. Complexity: O(N) total time (`O(1)` per op) and O(capacity) space."
        ),
        (
            "from collections import defaultdict, OrderedDict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def simulate_lfu_cache(cap: int, ops: List[Tuple[str, int, int]]) -> List[int]:\n"
            '    """Simulate O(1) LFU cache with LRU tie-breaking across get/put operations."""\n'
            "    kv: Dict[int, Tuple[int, int]] = {}\n"
            "    buckets: Dict[int, OrderedDict[int, None]] = defaultdict(OrderedDict)\n"
            "    min_f = 0\n"
            "    out: List[int] = []\n\n"
            "    def touch(k: int, new_v: int | None = None) -> int:\n"
            "        nonlocal min_f\n"
            "        v, f = kv[k]\n"
            "        if new_v is not None:\n"
            "            v = new_v\n"
            "        del buckets[f][k]\n"
            "        if f == min_f and not buckets[f]:\n"
            "            min_f += 1\n"
            "        kv[k] = (v, f + 1)\n"
            "        buckets[f + 1][k] = None\n"
            "        return v\n\n"
            "    for op, k, val in ops:\n"
            "        if op == 'get':\n"
            "            out.append(touch(k) if k in kv else -1)\n"
            "        elif op == 'put' and cap > 0:\n"
            "            if k in kv:\n"
            "                touch(k, val)\n"
            "            else:\n"
            "                if len(kv) >= cap:\n"
            "                    evict_k, _ = buckets[min_f].popitem(last=False)\n"
            "                    del kv[evict_k]\n"
            "                kv[k] = (val, 1)\n"
            "                buckets[1][k] = None\n"
            "                min_f = 1\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "ds_dsu_with_rollback_bipartite",
        "data_structures",
        "Rollback Disjoint Set Union (Offline Dynamic Connectivity Connected Components)",
        "Support `n` vertices and ops `('union', u, v)`, `('snap', 0, 0)`, `('rollback', 0, 0)` (reverting all unions since latest snap without path compression!) and `('comps', 0, 0)` recording current component count. Return recorded component counts.",
        "simulate_dsu_rollback",
        [
            "ops = [('union',0,1),('snap',0,0),('union',1,2),('comps',0,0),('rollback',0,0),('comps',0,0)]; assert simulate_dsu_rollback(4, ops) == [2, 3]",
            "assert simulate_dsu_rollback(3, [('union',0,1),('union',0,1),('comps',0,0)]) == [2]",
            "assert simulate_dsu_rollback(0, []) == []",
            "assert simulate_dsu_rollback(2, [('comps',0,0)]) == [2]",
        ],
        (
            "1. Path compression mutates parent pointers destructively; rollback DSU uses UNION BY SIZE ONLY (`O(log N)` depth without compression) and pushes `(rv, ru)` onto an undo stack whenever two distinct trees merge (pushing `None` on same-component no-op merges so rollback counts stay aligned!).\n"
            "2. Save undo stack heights on `'snap'` and unwind pointer/size/component changes back to saved height on `'rollback'`.\n"
            "3. Handle `n == 0` and redundant self-unions cleanly.\n"
            "4. Complexity: O(M log N) time and O(N + M) undo stack space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def simulate_dsu_rollback(n: int, ops: List[Tuple[str, int, int]]) -> List[int]:\n"
            '    """Simulate DSU with O(1) rollback snapshots using union-by-size."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    parent = list(range(n))\n"
            "    sz = [1] * n\n"
            "    comps = n\n"
            "    hist: List[Optional[Tuple[int, int]]] = []\n"
            "    snaps: List[int] = []\n"
            "    out: List[int] = []\n\n"
            "    def find(x: int) -> int:\n"
            "        while parent[x] != x:\n"
            "            x = parent[x]\n"
            "        return x\n\n"
            "    for op, a, b in ops:\n"
            "        if op == 'union':\n"
            "            ru, rv = find(a), find(b)\n"
            "            if ru == rv:\n"
            "                hist.append(None)\n"
            "            else:\n"
            "                if sz[ru] < sz[rv]:\n"
            "                    ru, rv = rv, ru\n"
            "                parent[rv] = ru\n"
            "                sz[ru] += sz[rv]\n"
            "                comps -= 1\n"
            "                hist.append((ru, rv))\n"
            "        elif op == 'snap':\n"
            "            snaps.append(len(hist))\n"
            "        elif op == 'rollback' and snaps:\n"
            "            tgt = snaps.pop()\n"
            "            while len(hist) > tgt:\n"
            "                item = hist.pop()\n"
            "                if item is not None:\n"
            "                    ru, rv = item\n"
            "                    parent[rv] = rv\n"
            "                    sz[ru] -= sz[rv]\n"
            "                    comps += 1\n"
            "        elif op == 'comps':\n"
            "            out.append(comps)\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "ds_sparse_table_rmq_o1",
        "data_structures",
        "Sparse Table Static Range Minimum Query (`O(N log N)` Build, `O(1)` Query)",
        "Given static integer array `nums: list[int]` and inclusive queries `queries: list[tuple[int, int]]` `(l, r)` (`0 <= l <= r < len(nums)`), build a Sparse Table answering every RMQ in strictly O(1) time via overlapping powers of 2.",
        "sparse_table_rmq",
        [
            "assert sparse_table_rmq([4, 2, 7, 1, 5, 3], [(0,2),(2,5),(0,5),(4,4)]) == [2, 1, 1, 5]",
            "assert sparse_table_rmq([9], [(0,0)]) == [9]",
            "assert sparse_table_rmq([], []) == []",
            "arr = [8, -3, 5, 0, -9, 4]; assert sparse_table_rmq(arr, [(0,3),(1,4),(3,5)]) == [-3, -9, -9]",
        ],
        (
            "1. Precompute `st[k][i] = min` over `[i, i + 2^k)` (`0 <= k <= floor(log2(N))`).\n"
            "2. Because `min` is idempotent (`min(A, A) == A`), any range `[l, r]` of length `L = r - l + 1` is answered in O(1) by `k = L.bit_length() - 1`: `min(st[k][l], st[k][r - (1 << k) + 1])`!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(N log N) build, O(1) per query, O(N log N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def sparse_table_rmq(nums: List[int], queries: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Answer static range minimum queries in O(1) time via Sparse Table."""\n'
            "    n = len(nums)\n"
            "    if n == 0 or not queries:\n"
            "        return []\n"
            "    log = n.bit_length()\n"
            "    st = [list(nums)]\n"
            "    for k in range(1, log):\n"
            "        half = 1 << (k - 1)\n"
            "        prev = st[k - 1]\n"
            "        cur = [min(prev[i], prev[i + half]) for i in range(n - (1 << k) + 1)]\n"
            "        st.append(cur)\n"
            "    out: List[int] = []\n"
            "    for l, r in queries:\n"
            "        k = (r - l + 1).bit_length() - 1\n"
            "        out.append(min(st[k][l], st[k][r - (1 << k) + 1]))\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "graph_hopcroft_karp_bipartite_match",
        "graphs",
        "Hopcroft-Karp Maximum Bipartite Matching (`O(E sqrt(V))`)",
        "Given left set `n_left` (`0..n_left-1`), right set `n_right` (`0..n_right-1`), and bipartite edges `[(u, v), ...]`, compute the exact maximum matching size via Hopcroft-Karp multi-augmenting-path BFS + DFS.",
        "hopcroft_karp_max_matching",
        [
            "assert hopcroft_karp_max_matching(4, 4, [(0,0),(0,1),(1,0),(2,1),(2,2),(3,2),(3,3)]) == 4",
            "assert hopcroft_karp_max_matching(3, 2, [(0,0),(1,0),(2,0)]) == 1",
            "assert hopcroft_karp_max_matching(2, 2, []) == 0",
            "assert hopcroft_karp_max_matching(0, 3, []) == 0",
        ],
        (
            "1. BFS simultaneously seeds `dist[u] = 0` for ALL unmatched left vertices and finds the shortest alternating-path layer length `dist_nil` to any unmatched right vertex.\n"
            "2. DFS searches ONLY shortest-layer augmenting paths (`dist[match_r[v]] == dist[u] + 1`) and marks dead vertices `dist[u] = inf` in O(1), guaranteeing at most `O(sqrt(V))` phases!\n"
            "3. Handle `0`-vertex sides and zero edges cleanly.\n"
            "4. Complexity: O(E sqrt(V)) time and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def hopcroft_karp_max_matching(n_left: int, n_right: int, edges: List[Tuple[int, int]]) -> int:\n"
            '    """Compute maximum bipartite matching cardinality via Hopcroft-Karp."""\n'
            "    if n_left <= 0 or n_right <= 0 or not edges:\n"
            "        return 0\n"
            "    adj: List[List[int]] = [[] for _ in range(n_left)]\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "    pair_u = [-1] * n_left\n"
            "    pair_v = [-1] * n_right\n"
            "    dist = [0] * n_left\n"
            "    inf = 10**9\n\n"
            "    def bfs() -> bool:\n"
            "        q: Deque[int] = deque()\n"
            "        for u in range(n_left):\n"
            "            if pair_u[u] == -1:\n"
            "                dist[u] = 0\n"
            "                q.append(u)\n"
            "            else:\n"
            "                dist[u] = inf\n"
            "        found = False\n"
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
            "    match = 0\n"
            "    while bfs():\n"
            "        for u in range(n_left):\n"
            "            if pair_u[u] == -1 and dfs(u):\n"
            "                match += 1\n"
            "    return match\n"
        ),
    ),
    _mk_algo(
        "dp_bitmask_min_set_cover",
        "dynamic_programming",
        "Exact Weighted Minimum Set Cover Over Universe `0..n-1` (`Bitmask DP`)",
        "Given universe size `n` (`1 <= n <= 16`) and weighted subsets `subsets: list[tuple[list[int], int]]` `(elements, cost)`, find the minimum total cost covering ALL `0..n-1` elements (or `-1` if impossible).",
        "min_weighted_set_cover",
        [
            "assert min_weighted_set_cover(4, [([0,1],5),([2,3],4),([0,1,2,3],12),([1,2],3)]) == 9",
            "assert min_weighted_set_cover(3, [([0,1], 5)]) == -1",
            "assert min_weighted_set_cover(0, []) == 0",
            "assert min_weighted_set_cover(3, [([0],1),([1],2),([2],4)]) == 7",
        ],
        (
            "1. Pre-convert each subset element list into bitmask `smask`. Deduplicate masks keeping minimum cost per unique mask.\n"
            "2. Run forward push DP over `mask = 0..(1 << n) - 1`: `dp[mask | smask] = min(dp[mask | smask], dp[mask] + cost)`.\n"
            "3. Handle impossible universes (`dp[full] == inf -> -1`) and `n == 0` (`0`) cleanly.\n"
            "4. Complexity: O(M * 2^N) time and O(2^N) DP space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def min_weighted_set_cover(n: int, subsets: List[Tuple[List[int], int]]) -> int:\n"
            '    """Compute minimum-cost exact set cover over universe 0..n-1 via bitmask DP."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    best_mask: Dict[int, int] = {}\n"
            "    for elems, cost in subsets:\n"
            "        m = 0\n"
            "        for e in elems:\n"
            "            if 0 <= e < n:\n"
            "                m |= 1 << e\n"
            "        if m and (m not in best_mask or cost < best_mask[m]):\n"
            "            best_mask[m] = cost\n"
            "    full = (1 << n) - 1\n"
            "    inf = 10**18\n"
            "    dp = [inf] * (full + 1)\n"
            "    dp[0] = 0\n"
            "    for sm, cost in best_mask.items():\n"
            "        for mask in range(full + 1):\n"
            "            if dp[mask] < inf:\n"
            "                nxt = mask | sm\n"
            "                cand = dp[mask] + cost\n"
            "                if cand < dp[nxt]:\n"
            "                    dp[nxt] = cand\n"
            "    return -1 if dp[full] == inf else dp[full]\n"
        ),
    ),
    _mk_algo(
        "math_matrix_exp_linear_recurrence",
        "number_theory",
        "O(K^3 log N) Matrix Exponentiation for Linear Recurrences",
        "Given recurrence coefficients `c: list[int]` (`a[n] = sum_{i=0..k-1} c[i] * a[n - 1 - i]`), initial base terms `init: list[int]` (`[a[0], ..., a[k-1]]`), target `n >= 0`, and `mod`, compute `a[n] % mod` in O(K^3 log N) time.",
        "linear_recurrence_nth",
        [
            "assert linear_recurrence_nth([1, 1], [0, 1], 10, 10**9 + 7) == 55",
            "assert linear_recurrence_nth([1, 1, 1], [0, 1, 1], 6, 10**9 + 7) == 13",
            "assert linear_recurrence_nth([2, 3], [5, 7], 0, 1000) == 5",
            "assert linear_recurrence_nth([3], [2], 5, 1000) == (2 * (3**5)) % 1000",
        ],
        (
            "1. If `n < k`, return `init[n] % mod` directly.\n"
            "2. Construct the `k x k` companion matrix `M` (`row 0 = c`, `row i` puts `1` at `i - 1`), raise `M^(n - k + 1)` via binary exponentiation modulo `mod`, and dot row `0` with `[a[k-1], ..., a[0]]`!\n"
            "3. Supports Fibonacci, Tribonacci, and arbitrary degree-K linear recurrences in O(log N) steps.\n"
            "4. Complexity: O(K^3 log N) time and O(K^2) space."
        ),
        (
            "from typing import List\n\n\n"
            "def linear_recurrence_nth(coeffs: List[int], init: List[int], n: int, mod: int) -> int:\n"
            '    """Compute nth term of order-K linear recurrence mod M via companion matrix power."""\n'
            "    k = len(coeffs)\n"
            "    if n < k:\n"
            "        return init[n] % mod\n"
            "    mat = [[c % mod for c in coeffs]]\n"
            "    for i in range(1, k):\n"
            "        row = [0] * k\n"
            "        row[i - 1] = 1\n"
            "        mat.append(row)\n\n"
            "    def mul(A: List[List[int]], B: List[List[int]]) -> List[List[int]]:\n"
            "        C = [[0] * k for _ in range(k)]\n"
            "        for i in range(k):\n"
            "            for p in range(k):\n"
            "                if A[i][p]:\n"
            "                    aip = A[i][p]\n"
            "                    for j in range(k):\n"
            "                        C[i][j] = (C[i][j] + aip * B[p][j]) % mod\n"
            "        return C\n\n"
            "    res = [[1 if i == j else 0 for j in range(k)] for i in range(k)]\n"
            "    exp = n - k + 1\n"
            "    base = mat\n"
            "    while exp > 0:\n"
            "        if exp & 1:\n"
            "            res = mul(res, base)\n"
            "        base = mul(base, base)\n"
            "        exp >>= 1\n"
            "    state = [init[k - 1 - i] % mod for i in range(k)]\n"
            "    return sum(res[0][j] * state[j] for j in range(k)) % mod\n"
        ),
    ),
    _mk_algo(
        "math_sprague_grundy_nim_subtraction",
        "number_theory",
        "Sprague-Grundy Theorem: Multi-Pile Subtraction Game Winner",
        "Given pile sizes `piles: list[int]` and legal move counts `moves: list[int]` (on each turn a player removes `m in moves` stones from ONE pile if `pile >= m`), compute Grundy numbers `g[x] = mex({g[x - m]})` up to `max(piles)` and return `True` iff the First player wins (`XOR(g[p]) != 0`).",
        "can_first_player_win_subtraction_nim",
        [
            "assert can_first_player_win_subtraction_nim([3, 3], [1, 2, 3]) is False",
            "assert can_first_player_win_subtraction_nim([4, 5], [1, 2, 3]) is True",
            "assert can_first_player_win_subtraction_nim([4], [1, 2, 3]) is False",
            "assert can_first_player_win_subtraction_nim([], [1]) is False",
        ],
        (
            "1. Sprague-Grundy theorem decouples an arbitrary impartial sum of games into standard Nim: compute single-pile Grundy value `g[x] = mex({g[x - m] : m in moves and m <= x})` bottom-up.\n"
            "2. The composite game is a First-player win iff `XOR_{p in piles} g[p] != 0`!\n"
            "3. Handle empty piles (`0`) and losing symmetric duplicates cleanly.\n"
            "4. Complexity: O(max_pile * |moves|) time and O(max_pile) space."
        ),
        (
            "from typing import List\n\n\n"
            "def can_first_player_win_subtraction_nim(piles: List[int], moves: List[int]) -> bool:\n"
            '    """Determine multi-pile subtraction-game winner via Sprague-Grundy mex XOR."""\n'
            "    if not piles or not moves:\n"
            "        return False\n"
            "    mx = max(piles)\n"
            "    g = [0] * (mx + 1)\n"
            "    for x in range(1, mx + 1):\n"
            "        seen = {g[x - m] for m in moves if 0 < m <= x}\n"
            "        mex = 0\n"
            "        while mex in seen:\n"
            "            mex += 1\n"
            "        g[x] = mex\n"
            "    nim_sum = 0\n"
            "    for p in piles:\n"
            "        nim_sum ^= g[p]\n"
            "    return nim_sum != 0\n"
        ),
    ),
    _mk_algo(
        "math_mobius_coprime_pairs",
        "number_theory",
        "Möbius Inversion: Count Coprime Pairs `gcd(a, b) == 1` in `[1..N] x [1..M]`",
        "Given integers `n >= 0` and `m >= 0`, compute the exact number of pairs `(a, b)` with `1 <= a <= n`, `1 <= b <= m`, and `gcd(a, b) == 1` in O(min(n, m)) time using Möbius sieve + harmonic blocking (`floor(n/d)` jumps).",
        "count_coprime_pairs",
        [
            "import math; assert count_coprime_pairs(6, 8) == sum(1 for a in range(1,7) for b in range(1,9) if math.gcd(a,b)==1)",
            "assert count_coprime_pairs(1, 10) == 10",
            "assert count_coprime_pairs(0, 5) == 0",
            "import math; assert count_coprime_pairs(25, 30) == sum(1 for a in range(1,26) for b in range(1,31) if math.gcd(a,b)==1)",
        ],
        (
            "1. Möbius inversion identity: `sum_{a=1..n} sum_{b=1..m} [gcd(a, b) == 1] = sum_{d=1..min(n,m)} mu[d] * (n // d) * (m // d)`!\n"
            "2. Sieve Möbius `mu[1..lim]` linearly, build prefix sums `pref[d]`, and optionally jump across constant blocks `(n // d, m // d)` via harmonic lemma (`nxt = min(n // (n // l), m // (m // l))`) in O(sqrt(N)) query time!\n"
            "3. Differential brute-force `math.gcd` test proves exact match across non-square grids.\n"
            "4. Complexity: O(min(n, m)) sieve and O(min(n, m)) space."
        ),
        (
            "def count_coprime_pairs(n: int, m: int) -> int:\n"
            '    """Count pairs (a, b) in [1..n] x [1..m] with gcd(a, b) == 1 via Mobius inversion."""\n'
            "    lim = min(n, m)\n"
            "    if lim <= 0:\n"
            "        return 0\n"
            "    mu = [0] * (lim + 1)\n"
            "    mu[1] = 1\n"
            "    primes = []\n"
            "    is_comp = [False] * (lim + 1)\n"
            "    for i in range(2, lim + 1):\n"
            "        if not is_comp[i]:\n"
            "            primes.append(i)\n"
            "            mu[i] = -1\n"
            "        for p in primes:\n"
            "            ip = i * p\n"
            "            if ip > lim:\n"
            "                break\n"
            "            is_comp[ip] = True\n"
            "            if i % p == 0:\n"
            "                mu[ip] = 0\n"
            "                break\n"
            "            mu[ip] = -mu[i]\n"
            "    return sum(mu[d] * (n // d) * (m // d) for d in range(1, lim + 1))\n"
        ),
    ),
    _mk_algo(
        "graph_biconnected_articulation_points",
        "graphs",
        "Tarjan DFS: Find All Graph Articulation Points (Cut Vertices)",
        "Given an undirected graph (`n` vertices `0..n-1`, `edges = [(u, v), ...]`), return sorted list of all articulation points (vertices whose removal increases the number of connected components).",
        "find_articulation_points",
        [
            "assert find_articulation_points(5, [(0,1),(1,2),(2,0),(1,3),(3,4)]) == [1, 3]",
            "assert find_articulation_points(3, [(0,1),(1,2),(2,0)]) == []",
            "assert find_articulation_points(4, [(0,1),(0,2),(0,3)]) == [0]",
            "assert find_articulation_points(1, []) == []",
        ],
        (
            "1. Track DFS discovery time `tin[u]` and lowest reachable ancestor `low[u]`.\n"
            "2. Root vertex rule: `u` is an articulation point iff it has `>= 2` DFS tree children; non-root vertex `u` is an articulation point iff SOME tree child `v` satisfies `low[v] >= tin[u]`!\n"
            "3. Handle disconnected components by starting Tarjan DFS at every unvisited node and deduplicate `ap` via a boolean flag array.\n"
            "4. Complexity: O(V + E) time and O(V + E) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_articulation_points(n: int, edges: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Return sorted articulation points (cut vertices) in an undirected graph."""\n'
            "    if n <= 2:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    for u, v in edges:\n"
            "        if u != v:\n"
            "            adj[u].append(v)\n"
            "            adj[v].append(u)\n"
            "    tin = [-1] * n\n"
            "    low = [0] * n\n"
            "    is_ap = [False] * n\n"
            "    timer = 0\n\n"
            "    def dfs(u: int, p: int) -> None:\n"
            "        nonlocal timer\n"
            "        tin[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        kids = 0\n"
            "        for v in adj[u]:\n"
            "            if v == p:\n"
            "                continue\n"
            "            if tin[v] != -1:\n"
            "                if tin[v] < low[u]:\n"
            "                    low[u] = tin[v]\n"
            "            else:\n"
            "                kids += 1\n"
            "                dfs(v, u)\n"
            "                if low[v] < low[u]:\n"
            "                    low[u] = low[v]\n"
            "                if p != -1 and low[v] >= tin[u]:\n"
            "                    is_ap[u] = True\n"
            "        if p == -1 and kids >= 2:\n"
            "            is_ap[u] = True\n\n"
            "    for i in range(n):\n"
            "        if tin[i] == -1:\n"
            "            dfs(i, -1)\n"
            "    return [i for i in range(n) if is_ap[i]]\n"
        ),
    ),
    _mk_algo(
        "graph_floyd_minimax_bottleneck",
        "graphs",
        "Minimax Bottleneck All-Pairs Path Weights (Widest/Lowest-Threshold Path)",
        "Given `n` vertices and undirected weighted edges `[(u, v, w), ...]`, compute for every pair `(i, j)` the minimum possible maximum edge weight along any path from `i` to `j` (`0` for `i == j`, `None` if disconnected) via modified Floyd-Warshall.",
        "all_pairs_minimax_bottleneck",
        [
            "res = all_pairs_minimax_bottleneck(3, [(0,1,10),(1,2,20),(0,2,5)]); assert res == [[0,10,5],[10,0,10],[5,10,0]]",
            "assert all_pairs_minimax_bottleneck(2, []) == [[0, None], [None, 0]]",
            "assert all_pairs_minimax_bottleneck(1, []) == [[0]]",
            "assert all_pairs_minimax_bottleneck(3, [(0,1,3),(0,1,9),(1,2,4)]) == [[0,3,4],[3,0,4],[4,4,0]]",
        ],
        (
            "1. Minimax path semiring replaces `(+, min)` with `(max, min)`: `dist[i][j] = min(dist[i][j], max(dist[i][k], dist[k][j]))`.\n"
            "2. Initialize `dist[i][i] = 0` and `dist[u][v] = min(dist[u][v], w)` to handle parallel edges cleanly!\n"
            "3. Map unreachable `inf` entries back to `None` in the output matrix.\n"
            "4. Complexity: O(V^3) time and O(V^2) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def all_pairs_minimax_bottleneck(n: int, edges: List[Tuple[int, int, int]]) -> List[List[Optional[int]]]:\n"
            '    """Compute all-pairs minimum-bottleneck path edge weights via Floyd-Warshall."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    inf = 10**18\n"
            "    d = [[inf] * n for _ in range(n)]\n"
            "    for i in range(n):\n"
            "        d[i][i] = 0\n"
            "    for u, v, w in edges:\n"
            "        if w < d[u][v]:\n"
            "            d[u][v] = d[v][u] = w\n"
            "    for k in range(n):\n"
            "        dk = d[k]\n"
            "        for i in range(n):\n"
            "            dik = d[i][k]\n"
            "            if dik == inf:\n"
            "                continue\n"
            "            di = d[i]\n"
            "            for j in range(n):\n"
            "                cand = dik if dik > dk[j] else dk[j]\n"
            "                if cand < di[j]:\n"
            "                    di[j] = cand\n"
            "    return [[None if d[i][j] == inf else d[i][j] for j in range(n)] for i in range(n)]\n"
        ),
    ),
    _mk_algo(
        "dp_super_egg_drop_trials",
        "dynamic_programming",
        "Optimal Egg Drop: Minimum Worst-Case Drops for `k` Eggs and `n` Floors",
        "Given `k >= 0` eggs and `n >= 0` floors, compute the minimum number of drops guaranteed to determine the critical threshold floor in the worst case (`dp[moves][eggs] = reachable_floors`).",
        "super_egg_drop_min_moves",
        [
            "assert super_egg_drop_min_moves(1, 5) == 5",
            "assert super_egg_drop_min_moves(2, 6) == 3",
            "assert super_egg_drop_min_moves(3, 14) == 4",
            "assert super_egg_drop_min_moves(2, 0) == 0 and super_egg_drop_min_moves(0, 10) == 0",
        ],
        (
            "1. Dual DP state inversion avoids `O(k * n^2)`: define `f[e]` = maximum floors solvable using `m` moves and `e` eggs!\n"
            "2. Recurrence per move `m`: dropping one egg leaves either `f_prev[e - 1]` floors below (broken) + `f_prev[e]` floors above (intact) + `1` tested floor -> `f[e] = 1 + f_prev[e - 1] + f_prev[e]`!\n"
            "3. Iterate moves `m = 1, 2, ...` updating `f` backward (`e = k..1`) until `f[k] >= n` in O(k log n)!\n"
            "4. Complexity: O(k * ans) <= O(k * log n) for k >= log n, O(k) space."
        ),
        (
            "def super_egg_drop_min_moves(k: int, n: int) -> int:\n"
            '    """Compute minimum worst-case drops for k eggs and n floors via dual DP."""\n'
            "    if k <= 0 or n <= 0:\n"
            "        return 0\n"
            "    f = [0] * (k + 1)\n"
            "    moves = 0\n"
            "    while f[k] < n:\n"
            "        moves += 1\n"
            "        for e in range(k, 0, -1):\n"
            "            f[e] += f[e - 1] + 1\n"
            "    return moves\n"
        ),
    ),
    _mk_algo(
        "dp_weighted_job_scheduling_bisect",
        "dynamic_programming",
        "Weighted Interval Scheduling in `O(N log N)` via Binary Search",
        "Given jobs `[(start, end, profit), ...]` (`start < end`), return the maximum total profit from a non-overlapping subset (`end_i <= start_j` allowed).",
        "max_weighted_job_profit",
        [
            "assert max_weighted_job_profit([(1,2,50),(3,5,20),(6,19,100),(2,100,200)]) == 250",
            "assert max_weighted_job_profit([(1,3,5),(2,4,6),(3,5,5)]) == 10",
            "assert max_weighted_job_profit([]) == 0",
            "assert max_weighted_job_profit([(0,1,7)]) == 7",
        ],
        (
            "1. Sort jobs ascending by `end` time and maintain `ends` list alongside DP prefix optimum `dp[i]` over the first `i` sorted jobs.\n"
            "2. Transition: either skip job `i` (`dp[i]`), or take job `i` after the latest compatible job finishing `<= start_i` located via `bisect_right(ends, start_i)`!\n"
            "3. Handle empty lists and back-to-back touching intervals (`end == next_start`) cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from bisect import bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def max_weighted_job_profit(jobs: List[Tuple[int, int, int]]) -> int:\n"
            '    """Compute maximum non-overlapping job profit via sorted-end DP + bisect."""\n'
            "    if not jobs:\n"
            "        return 0\n"
            "    ordered = sorted(jobs, key=lambda j: (j[1], j[0]))\n"
            "    ends = [j[1] for j in ordered]\n"
            "    dp = [0] * (len(ordered) + 1)\n"
            "    for i, (s, _e, p) in enumerate(ordered, start=1):\n"
            "        prev_idx = bisect_right(ends, s)\n"
            "        take = dp[prev_idx] + p\n"
            "        dp[i] = take if take > dp[i - 1] else dp[i - 1]\n"
            "    return dp[-1]\n"
        ),
    ),
    _mk_algo(
        "ds_fenwick_2d_submatrix_sum",
        "data_structures",
        "2D Fenwick Tree (Binary Indexed Tree) for Point Updates & Submatrix Sums",
        "Maintain an `rows x cols` zero-initialized matrix supporting ops `('add', r, c, delta)` and `('sum', r1, c1, r2, c2)` (inclusive submatrix sum `[r1..r2] x [c1..c2]`) in O(log R * log C) per op. Return list of sum query answers.",
        "run_fenwick_2d",
        [
            "ops = [('add',0,0,5),('add',1,2,3),('sum',0,0,1,2),('add',1,2,-1),('sum',1,1,1,2)]; assert run_fenwick_2d(2, 3, ops) == [8, 2]",
            "assert run_fenwick_2d(3, 3, [('sum',0,0,2,2)]) == [0]",
            "assert run_fenwick_2d(1, 1, [('add',0,0,9),('sum',0,0,0,0)]) == [9]",
            "assert run_fenwick_2d(0, 0, []) == []",
        ],
        (
            "1. Extend 1-indexed Fenwick bit-jumping `i += i & -i` / `i -= i & -i` cleanly to two nested dimensions `(r, c)`.\n"
            "2. Answer arbitrary inclusive box `[r1..r2] x [c1..c2]` in 4 prefix calls via 2D inclusion-exclusion: `pref(r2, c2) - pref(r1-1, c2) - pref(r2, c1-1) + pref(r1-1, c1-1)`.\n"
            "3. Handle empty dimensions and negative delta updates cleanly.\n"
            "4. Complexity: O(Q log R log C) time and O(R * C) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def run_fenwick_2d(rows: int, cols: int, ops: List[Tuple[int | str, ...]]) -> List[int]:\n"
            '    """Process 2D Fenwick point updates and inclusive submatrix sum queries."""\n'
            "    if rows <= 0 or cols <= 0:\n"
            "        return []\n"
            "    bit = [[0] * (cols + 1) for _ in range(rows + 1)]\n\n"
            "    def add(r: int, c: int, delta: int) -> None:\n"
            "        i = r + 1\n"
            "        while i <= rows:\n"
            "            j = c + 1\n"
            "            row_b = bit[i]\n"
            "            while j <= cols:\n"
            "                row_b[j] += delta\n"
            "                j += j & -j\n"
            "            i += i & -i\n\n"
            "    def pref(r: int, c: int) -> int:\n"
            "        tot = 0\n"
            "        i = r + 1\n"
            "        while i > 0:\n"
            "            j = c + 1\n"
            "            row_b = bit[i]\n"
            "            while j > 0:\n"
            "                tot += row_b[j]\n"
            "                j -= j & -j\n"
            "            i -= i & -i\n"
            "        return tot\n\n"
            "    out: List[int] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'add':\n"
            "            add(int(op[1]), int(op[2]), int(op[3]))\n"
            "        elif op[0] == 'sum':\n"
            "            r1, c1, r2, c2 = int(op[1]), int(op[2]), int(op[3]), int(op[4])\n"
            "            out.append(pref(r2, c2) - pref(r1 - 1, c2) - pref(r2, c1 - 1) + pref(r1 - 1, c1 - 1))\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "ds_monotonic_queue_constrained_subseq_sum",
        "dynamic_programming",
        "Monotonic Deque DP: Maximum Non-Empty Subsequence Sum with Index Gap `<= k`",
        "Given integers `nums: list[int]` (`len >= 1`) and max index gap `k >= 1`, return maximum non-empty subsequence sum where consecutive chosen indices satisfy `j - i <= k` in O(N) time.",
        "constrained_subseq_sum",
        [
            "assert constrained_subseq_sum([10, 2, -10, 5, 20], 2) == 37",
            "assert constrained_subseq_sum([-1, -2, -3], 1) == -1",
            "assert constrained_subseq_sum([10, -2, -10, -5, 20], 2) == 23",
            "assert constrained_subseq_sum([5], 3) == 5",
        ],
        (
            "1. DP recurrence: `dp[i] = nums[i] + max(0, max_{i-k <= j < i} dp[j])`.\n"
            "2. Maintain a decreasing monotonic deque of `(index, dp_val)` over the sliding `[i - k, i - 1]` window so the best valid predecessor `dp[j]` is read from `dq[0]` in O(1) amortized time!\n"
            "3. Negative-element arrays stay handled cleanly because starting fresh (`max(0, dq[0])`) still selects at least one element.\n"
            "4. Complexity: O(N) time and O(k) deque space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def constrained_subseq_sum(nums: List[int], k: int) -> int:\n"
            '    """Find max non-empty subsequence sum with adjacent index gap <= k in O(N)."""\n'
            "    dq: Deque[Tuple[int, int]] = deque()\n"
            "    best = -10**18\n"
            "    for i, x in enumerate(nums):\n"
            "        while dq and dq[0][0] < i - k:\n"
            "            dq.popleft()\n"
            "        prev = dq[0][1] if dq and dq[0][1] > 0 else 0\n"
            "        cur = x + prev\n"
            "        if cur > best:\n"
            "            best = cur\n"
            "        while dq and dq[-1][1] <= cur:\n"
            "            dq.pop()\n"
            "        dq.append((i, cur))\n"
            "    return best\n"
        ),
    ),
    _mk_algo(
        "algo_mo_distinct_count_queries",
        "algorithms",
        "Mo's Offline Algorithm: Range Distinct Count Queries in `O((N + Q) sqrt(N))`",
        "Given integer array `nums: list[int]` and inclusive range queries `queries: list[tuple[int, int]]` `(l, r)`, answer every distinct-element count query in input order using Hilbert/block-sorted Mo's algorithm.",
        "mo_range_distinct_counts",
        [
            "assert mo_range_distinct_counts([1, 2, 1, 3, 2, 1], [(0,2),(1,4),(0,5),(3,3)]) == [2, 3, 3, 1]",
            "assert mo_range_distinct_counts([5, 5, 5], [(0,2),(1,1)]) == [1, 1]",
            "assert mo_range_distinct_counts([], []) == []",
            "arr = [4, 2, 4, 7, 1, 2, 9]; qs = [(0,3),(2,6),(1,5)]; assert mo_range_distinct_counts(arr, qs) == [len(set(arr[l:r+1])) for l, r in qs]",
        ],
        (
            "1. Sort queries by `(l // block_size, r if block % 2 == 0 else -r)` (zig-zag snake ordering halves right-pointer travel!).\n"
            "2. Maintain active frequency table `freq` and `distinct` counter; add/remove elements incrementally in O(1) as `[cur_l, cur_r]` slides to `[ql, qr]`.\n"
            "3. Restore answers to original query indices.\n"
            "4. Complexity: O((N + Q) * sqrt(N)) time and O(N + Q) space."
        ),
        (
            "import math\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def mo_range_distinct_counts(nums: List[int], queries: List[Tuple[int, int]]) -> List[int]:\n"
            '    """Answer offline range distinct counts using zig-zag Mo algorithm."""\n'
            "    if not nums or not queries:\n"
            "        return []\n"
            "    bsz = max(1, int(math.isqrt(len(nums))))\n"
            "    indexed = sorted(\n"
            "        ((l, r, i) for i, (l, r) in enumerate(queries)),\n"
            "        key=lambda q: (q[0] // bsz, q[1] if (q[0] // bsz) % 2 == 0 else -q[1]),\n"
            "    )\n"
            "    freq: Dict[int, int] = defaultdict(int)\n"
            "    distinct = 0\n"
            "    cl, cr = 0, -1\n"
            "    ans = [0] * len(queries)\n"
            "    for ql, qr, qi in indexed:\n"
            "        while cr < qr:\n"
            "            cr += 1\n"
            "            v = nums[cr]\n"
            "            if freq[v] == 0:\n"
            "                distinct += 1\n"
            "            freq[v] += 1\n"
            "        while cl > ql:\n"
            "            cl -= 1\n"
            "            v = nums[cl]\n"
            "            if freq[v] == 0:\n"
            "                distinct += 1\n"
            "            freq[v] += 1\n"
            "        while cr > qr:\n"
            "            v = nums[cr]\n"
            "            freq[v] -= 1\n"
            "            if freq[v] == 0:\n"
            "                distinct -= 1\n"
            "            cr -= 1\n"
            "        while cl < ql:\n"
            "            v = nums[cl]\n"
            "            freq[v] -= 1\n"
            "            if freq[v] == 0:\n"
            "                distinct -= 1\n"
            "            cl += 1\n"
            "        ans[qi] = distinct\n"
            "    return ans\n"
        ),
    ),
    _mk_algo(
        "math_pollard_rho_prime_factors",
        "number_theory",
        "Pollard's Rho + Miller-Rabin Fast Integer Prime Factorization",
        "Given integer `n >= 1`, factorize `n` completely into sorted prime factors (with multiplicity, e.g. `36 -> [2, 2, 3, 3]`) using deterministic Miller-Rabin + Pollard's Rho (`[]` for `n <= 1`).",
        "factorize_pollard_rho",
        [
            "assert factorize_pollard_rho(36) == [2, 2, 3, 3]",
            "assert factorize_pollard_rho(1000000007 * 1000000009) == [1000000007, 1000000009]",
            "assert factorize_pollard_rho(1) == [] and factorize_pollard_rho(2) == [2]",
            "assert factorize_pollard_rho(2**5 * 3**3 * 97) == [2]*5 + [3]*3 + [97]",
        ],
        (
            "1. Strip factor `2` first, then recurse on composite `n` using Miller-Rabin primality check as base case.\n"
            "2. For odd composite `n`, run Brent/Floyd Pollard's Rho polynomial `(x^2 + c) mod n` trying incrementing `c = 1, 2, ...` until `1 < gcd(|x - y|, n) < n` splits `n` cleanly into two non-trivial factors!\n"
            "3. Collect and sort all prime factors ascending.\n"
            "4. Complexity: O(N^(1/4)) expected time and O(log N) recursion stack."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def factorize_pollard_rho(n: int) -> List[int]:\n"
            '    """Factorize integer n >= 1 into sorted prime factors via Miller-Rabin + Pollard Rho."""\n'
            "    if n <= 1:\n"
            "        return []\n"
            "    factors: List[int] = []\n"
            "    while n % 2 == 0:\n"
            "        factors.append(2)\n"
            "        n //= 2\n\n"
            "    def is_prime(x: int) -> bool:\n"
            "        if x < 2:\n"
            "            return False\n"
            "        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):\n"
            "            if x == p:\n"
            "                return True\n"
            "            if x % p == 0:\n"
            "                return False\n"
            "        d = x - 1\n"
            "        s = (d & -d).bit_length() - 1\n"
            "        d >>= s\n"
            "        for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):\n"
            "            if a % x == 0:\n"
            "                continue\n"
            "            v = pow(a, d, x)\n"
            "            if v == 1 or v == x - 1:\n"
            "                continue\n"
            "            for _ in range(s - 1):\n"
            "                v = (v * v) % x\n"
            "                if v == x - 1:\n"
            "                    break\n"
            "            else:\n"
            "                return False\n"
            "        return True\n\n"
            "    def rho(m: int) -> int:\n"
            "        for p in (3, 5, 7, 11, 13):\n"
            "            if m % p == 0:\n"
            "                return p\n"
            "        for c in range(1, 50):\n"
            "            x = 2\n"
            "            y = 2\n"
            "            d = 1\n"
            "            while d == 1:\n"
            "                x = (x * x + c) % m\n"
            "                y = (y * y + c) % m\n"
            "                y = (y * y + c) % m\n"
            "                d = math.gcd(abs(x - y), m)\n"
            "            if 1 < d < m:\n"
            "                return d\n"
            "        return m\n\n"
            "    stk = [n] if n > 1 else []\n"
            "    while stk:\n"
            "        cur = stk.pop()\n"
            "        if cur == 1:\n"
            "            continue\n"
            "        if is_prime(cur):\n"
            "            factors.append(cur)\n"
            "        else:\n"
            "            d = rho(cur)\n"
            "            stk.append(d)\n"
            "            stk.append(cur // d)\n"
            "    factors.sort()\n"
            "    return factors\n"
        ),
    ),
    _mk_algo(
        "graph_directed_eulerian_path_hierholzer",
        "graphs",
        "Directed Eulerian Path / Circuit Reconstruction (Lexicographical Hierholzer)",
        "Given directed edges `edges: list[tuple[str, str]]` (`len >= 1`) representing flight tickets starting from `'JFK'`, reconstruct the lexicographically smallest itinerary using EVERY edge exactly once (`[]` if `edges` empty).",
        "reconstruct_itinerary",
        [
            "assert reconstruct_itinerary([('MUC','LHR'),('JFK','MUC'),('SFO','SJC'),('LHR','SFO')]) == ['JFK','MUC','LHR','SFO','SJC']",
            "assert reconstruct_itinerary([('JFK','SFO'),('JFK','ATL'),('SFO','ATL'),('ATL','JFK'),('ATL','SFO')]) == ['JFK','ATL','JFK','SFO','ATL','SFO']",
            "assert reconstruct_itinerary([]) == []",
            "assert reconstruct_itinerary([('JFK','KUL'),('JFK','NRT'),('NRT','JFK')]) == ['JFK','NRT','JFK','KUL']",
        ],
        (
            "1. Sort outgoing destinations in REVERSE alphabetical order per airport so `.pop()` extracts the lexicographically smallest neighbor in O(1)!\n"
            "2. Iterative Hierholzer stack walks forward greedily until hitting a dead-end (such as `'KUL'` in test 4), appending dead-end nodes onto `route`, then reversing `route` at completion!\n"
            "3. Handle cycles plus dead-end legs without backtracking exponentially.\n"
            "4. Complexity: O(E log E) time and O(E) graph space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def reconstruct_itinerary(tickets: List[Tuple[str, str]]) -> List[str]:\n"
            '    """Find lexicographically smallest Eulerian path from JFK via Hierholzer."""\n'
            "    if not tickets:\n"
            "        return []\n"
            "    adj: Dict[str, List[str]] = defaultdict(list)\n"
            "    for src, dst in sorted(tickets, reverse=True):\n"
            "        adj[src].append(dst)\n"
            "    stk = ['JFK']\n"
            "    route: List[str] = []\n"
            "    while stk:\n"
            "        while adj[stk[-1]]:\n"
            "            stk.append(adj[stk[-1]].pop())\n"
            "        route.append(stk.pop())\n"
            "    route.reverse()\n"
            "    return route\n"
        ),
    ),
    _mk_algo(
        "dp_bitmask_tsp_held_karp",
        "dynamic_programming",
        "Held-Karp Bitmask TSP: Minimum Cost Tour Visiting Every City Once",
        "Given symmetric/asymmetric distance matrix `dist: list[list[int]]` (`n x n`, `1 <= n <= 15`), compute exact minimum Hamiltonian cycle cost starting and returning to `0` (`0` if `n <= 1`).",
        "held_karp_tsp",
        [
            "m = [[0,10,15,20],[10,0,35,25],[15,35,0,30],[20,25,30,0]]; assert held_karp_tsp(m) == 80",
            "assert held_karp_tsp([[0, 5], [5, 0]]) == 10",
            "assert held_karp_tsp([[0]]) == 0",
            "assert held_karp_tsp([]) == 0",
        ],
        (
            "1. Fix start at vertex `0` so DP state only tracks subsets containing vertex `0` (`dp[mask][u]` = minimum cost reaching `u` after visiting `mask`).\n"
            "2. Push transitions over odd masks `(mask | 1)` iterating `v not in mask` (`mask & (1 << v) == 0`).\n"
            "3. Close the tour by minimizing `dp[(1 << n) - 1][u] + dist[u][0]` across `u = 1..n-1`.\n"
            "4. Complexity: O(N^2 * 2^N) time and O(N * 2^N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def held_karp_tsp(dist: List[List[int]]) -> int:\n"
            '    """Compute exact minimum TSP tour cost starting/ending at 0 via Held-Karp DP."""\n'
            "    n = len(dist)\n"
            "    if n <= 1:\n"
            "        return 0\n"
            "    full = 1 << n\n"
            "    inf = 10**18\n"
            "    dp = [[inf] * n for _ in range(full)]\n"
            "    dp[1][0] = 0\n"
            "    for mask in range(1, full, 2):\n"
            "        row = dp[mask]\n"
            "        for u in range(n):\n"
            "            cu = row[u]\n"
            "            if cu == inf:\n"
            "                continue\n"
            "            du = dist[u]\n"
            "            for v in range(1, n):\n"
            "                if not ((mask >> v) & 1):\n"
            "                    nm = mask | (1 << v)\n"
            "                    cand = cu + du[v]\n"
            "                    if cand < dp[nm][v]:\n"
            "                        dp[nm][v] = cand\n"
            "    last = dp[full - 1]\n"
            "    return min(last[u] + dist[u][0] for u in range(1, n))\n"
        ),
    ),
    _mk_algo(
        "math_discrete_log_bsgs",
        "number_theory",
        "Baby-Step Giant-Step (BSGS): Discrete Logarithm `a^x == b (mod m)`",
        "Given integers `a`, `b`, and prime modulus `m >= 2` with `gcd(a, m) == 1`, return the smallest non-negative integer `x` satisfying `(a ** x) % m == b % m`, or `None` if no such `x` exists.",
        "discrete_log_bsgs",
        [
            "assert discrete_log_bsgs(3, 13, 17) == 4",
            "assert discrete_log_bsgs(2, 1, 7) == 0",
            "assert discrete_log_bsgs(2, 3, 7) is None",
            "assert discrete_log_bsgs(5, 8, 23) == 6",
        ],
        (
            "1. Factor `x = i * B - j` where `B = ceil(sqrt(m))`, turning `a^(iB - j) == b (mod m)` into `a^(iB) == b * a^j (mod m)`.\n"
            "2. Baby steps: store `{ (b * a^j) % m : j }` for `j = 0..B-1` (storing largest `j` so smallest `i * B - j` is found first!).\n"
            "3. Giant steps: test `i = 1..B` computing `pow(a, i * B, m)`; the first hit in `baby` returns exact minimum `i * B - j` (handling `b % m == 1 -> 0` upfront!).\n"
            "4. Complexity: O(sqrt(m)) time and O(sqrt(m)) hash table space."
        ),
        (
            "import math\n"
            "from typing import Dict, Optional\n\n\n"
            "def discrete_log_bsgs(a: int, b: int, m: int) -> Optional[int]:\n"
            '    """Find smallest x >= 0 such that a^x == b (mod m) via Baby-Step Giant-Step."""\n'
            "    a %= m\n"
            "    b %= m\n"
            "    if m == 1 or b == 1:\n"
            "        return 0\n"
            "    step = math.isqrt(m) + 1\n"
            "    baby: Dict[int, int] = {}\n"
            "    cur = b\n"
            "    for j in range(step):\n"
            "        baby[cur] = j\n"
            "        cur = (cur * a) % m\n"
            "    giant = pow(a, step, m)\n"
            "    cur = 1\n"
            "    for i in range(1, step + 1):\n"
            "        cur = (cur * giant) % m\n"
            "        if cur in baby:\n"
            "            return i * step - baby[cur]\n"
            "    return None\n"
        ),
    ),
    _mk_algo(
        "algo_sliding_window_min_subarray_k",
        "algorithms",
        "Sliding-Window Median with Dual Lazy-Deletion Heaps (`O(N log N)`)",
        "Given integers `nums: list[int]` and window `k >= 1`, slide across `nums` returning exact float medians (`float(mid)` for odd `k`, average of two middle elements for even `k`) in O(N log N) time using two lazy-deletion heaps.",
        "sliding_window_medians",
        [
            "assert sliding_window_medians([1, 3, -1, -3, 5, 3, 6, 7], 3) == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]",
            "assert sliding_window_medians([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]",
            "assert sliding_window_medians([], 3) == []",
            "arr = [5, 1, 9, 2, 8, 3]; assert sliding_window_medians(arr, 4) == [3.5, 5.0, 5.5]",
        ],
        (
            "1. Maintain max-heap `lo` (negated values) holding the smaller half of the window and min-heap `hi` holding the larger half, with explicit balance counters `lo_sz`, `hi_sz` and a `delayed` deletion Counter!\n"
            "2. Helper `prune(h, sign)` pops dead elements from the heap top whenever marked in `delayed`.\n"
            "3. Rebalance invariant after every insert/delete so `lo_sz == hi_sz` or `lo_sz == hi_sz + 1`, then read exact median from `lo[0]` and `hi[0]`!\n"
            "4. Complexity: O(N log N) time and O(N) heap space."
        ),
        (
            "import heapq\n"
            "from collections import Counter\n"
            "from typing import List\n\n\n"
            "def sliding_window_medians(nums: List[int], k: int) -> List[float]:\n"
            '    """Compute sliding-window medians via dual lazy-deletion heaps in O(N log N)."""\n'
            "    if not nums or k <= 0 or k > len(nums):\n"
            "        return []\n"
            "    lo: List[int] = []\n"
            "    hi: List[int] = []\n"
            "    delayed: Counter[int] = Counter()\n"
            "    lo_sz = hi_sz = 0\n\n"
            "    def prune(h: List[int], is_lo: bool) -> None:\n"
            "        while h:\n"
            "            v = -h[0] if is_lo else h[0]\n"
            "            if delayed[v] > 0:\n"
            "                delayed[v] -= 1\n"
            "                heapq.heappop(h)\n"
            "            else:\n"
            "                break\n\n"
            "    def balance() -> None:\n"
            "        nonlocal lo_sz, hi_sz\n"
            "        if lo_sz > hi_sz + 1:\n"
            "            heapq.heappush(hi, -heapq.heappop(lo))\n"
            "            lo_sz -= 1\n"
            "            hi_sz += 1\n"
            "            prune(lo, True)\n"
            "        elif lo_sz < hi_sz:\n"
            "            heapq.heappush(lo, -heapq.heappop(hi))\n"
            "            hi_sz -= 1\n"
            "            lo_sz += 1\n"
            "            prune(hi, False)\n\n"
            "    def add(v: int) -> None:\n"
            "        nonlocal lo_sz, hi_sz\n"
            "        if not lo or v <= -lo[0]:\n"
            "            heapq.heappush(lo, -v)\n"
            "            lo_sz += 1\n"
            "        else:\n"
            "            heapq.heappush(hi, v)\n"
            "            hi_sz += 1\n"
            "        balance()\n\n"
            "    def remove(v: int) -> None:\n"
            "        nonlocal lo_sz, hi_sz\n"
            "        delayed[v] += 1\n"
            "        if lo and v <= -lo[0]:\n"
            "            lo_sz -= 1\n"
            "            if v == -lo[0]:\n"
            "                prune(lo, True)\n"
            "        else:\n"
            "            hi_sz -= 1\n"
            "            if hi and v == hi[0]:\n"
            "                prune(hi, False)\n"
            "        balance()\n\n"
            "    for i in range(k):\n"
            "        add(nums[i])\n"
            "    out = [float(-lo[0]) if k % 2 == 1 else (-lo[0] + hi[0]) / 2.0]\n"
            "    for i in range(k, len(nums)):\n"
            "        add(nums[i])\n"
            "        remove(nums[i - k])\n"
            "        out.append(float(-lo[0]) if k % 2 == 1 else (-lo[0] + hi[0]) / 2.0)\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "graph_tarjan_bridges_list",
        "graphs",
        "Tarjan DFS: Find All Critical Bridge Edges in Undirected Graph",
        "Given `n` vertices (`0..n-1`) and undirected edges `[(u, v), ...]` (which may have parallel edges!), return sorted normalized bridge edges `[(min(u, v), max(u, v))]`.",
        "find_graph_bridges",
        [
            "assert find_graph_bridges(4, [(0,1),(1,2),(2,0),(1,3)]) == [(1, 3)]",
            "assert find_graph_bridges(3, [(0,1),(0,1),(1,2)]) == [(1, 2)]",
            "assert find_graph_bridges(3, [(0,1),(1,2),(2,0)]) == []",
            "assert find_graph_bridges(1, []) == []",
        ],
        (
            "1. Crucial parallel-edge trap: passing `parent_vertex` breaks when two parallel edges connect `(0, 1)`! Instead, track edge ID `eid` and check `eid != parent_eid` so the second parallel edge correctly updates `low[u]` as a back-edge!\n"
            "2. Tree edge `(u -> v)` is a bridge iff `low[v] > tin[u]`.\n"
            "3. Normalize `(min(u, v), max(u, v))` and sort output.\n"
            "4. Complexity: O(V + E log E) time and O(V + E) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def find_graph_bridges(n: int, edges: List[Tuple[int, int]]) -> List[Tuple[int, int]]:\n"
            '    """Find all undirected bridge edges handling parallel edges via edge IDs."""\n'
            "    if n <= 1 or not edges:\n"
            "        return []\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for eid, (u, v) in enumerate(edges):\n"
            "        if u != v:\n"
            "            adj[u].append((v, eid))\n"
            "            adj[v].append((u, eid))\n"
            "    tin = [-1] * n\n"
            "    low = [0] * n\n"
            "    bridges: List[Tuple[int, int]] = []\n"
            "    timer = 0\n\n"
            "    def dfs(u: int, peid: int) -> None:\n"
            "        nonlocal timer\n"
            "        tin[u] = low[u] = timer\n"
            "        timer += 1\n"
            "        for v, eid in adj[u]:\n"
            "            if eid == peid:\n"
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
    ),
    _mk_algo(
        "dp_bitmask_sos_exact_subset_xor",
        "bitwise",
        "Fast Walsh-Hadamard Transform (FWHT): Exact Convolution XOR Count",
        "Given two non-negative frequency arrays `a` and `b` of equal power-of-2 length `n = 2^k`, compute exact XOR convolution `out[x] = sum_{i ^ j == x} a[i] * b[j]` in O(N log N) time using in-place Walsh-Hadamard Transform.",
        "fwht_xor_convolution",
        [
            "assert fwht_xor_convolution([1, 2], [3, 4]) == [11, 10]",
            "a, b = [2, 0, 3, 1], [1, 4, 2, 5]; exp = [sum(a[i]*b[i^x] for i in range(4)) for x in range(4)]; assert fwht_xor_convolution(a, b) == exp",
            "assert fwht_xor_convolution([5], [7]) == [35]",
            "assert fwht_xor_convolution([], []) == []",
        ],
        (
            "1. FWHT transforms `(u, v) -> (u + v, u - v)` across each bit stride `half = 1, 2, 4, ...`.\n"
            "2. Pointwise-multiply transformed arrays `fa[i] * fb[i]`, apply the identical unscaled FWHT again, and divide every coefficient by `n` (`val // n`)!\n"
            "3. Differential brute-force test checks every index `i ^ j == x`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def fwht_xor_convolution(a: List[int], b: List[int]) -> List[int]:\n"
            '    """Compute exact XOR convolution c[i^j] += a[i]*b[j] via FWHT in O(N log N)."""\n'
            "    n = len(a)\n"
            "    if n == 0:\n"
            "        return []\n"
            "    def fwht(arr: List[int]) -> None:\n"
            "        h = 1\n"
            "        while h < n:\n"
            "            for i in range(0, n, h * 2):\n"
            "                for j in range(i, i + h):\n"
            "                    u, v = arr[j], arr[j + h]\n"
            "                    arr[j] = u + v\n"
            "                    arr[j + h] = u - v\n"
            "            h <<= 1\n\n"
            "    fa, fb = list(a), list(b)\n"
            "    fwht(fa)\n"
            "    fwht(fb)\n"
            "    prod = [fa[i] * fb[i] for i in range(n)]\n"
            "    fwht(prod)\n"
            "    return [v // n for v in prod]\n"
        ),
    ),
    _mk_algo(
        "bit_cnt_set_bits_range_1_to_n",
        "bitwise",
        "O(log N) Bit-Contribution Popcount Sum Across All Integers `[0..N]`",
        "Given integer `n >= 0`, compute `sum(x.bit_count() for x in range(n + 1))` in O(log N) time (`0` for `n <= 0`), verified against brute force.",
        "sum_popcounts_0_to_n",
        [
            "assert sum_popcounts_0_to_n(5) == 7",
            "assert sum_popcounts_0_to_n(0) == 0",
            "assert all(sum_popcounts_0_to_n(k) == sum(x.bit_count() for x in range(k+1)) for k in range(1, 65))",
            "assert sum_popcounts_0_to_n(1023) == 5120",
        ],
        (
            "1. Count bit `b` independently across `0..n` (`total = n + 1` integers!): full cycles of length `2^(b+1)` contribute `(total // period) * (period // 2)` ones, and the trailing remainder adds `max(0, (total % period) - (period // 2))` ones!\n"
            "2. Sum across `b = 0..n.bit_length()` in exact O(log N) arithmetic.\n"
            "3. Differential test across `1..64` proves zero off-by-one boundary bugs.\n"
            "4. Complexity: O(log N) time and O(1) space."
        ),
        (
            "def sum_popcounts_0_to_n(n: int) -> int:\n"
            '    """Sum popcount(x) over 0 <= x <= n in O(log n) bit-period counting."""\n'
            "    if n <= 0:\n"
            "        return 0\n"
            "    total = n + 1\n"
            "    ans = 0\n"
            "    half = 1\n"
            "    while half <= n:\n"
            "        period = half << 1\n"
            "        ans += (total // period) * half\n"
            "        rem = total % period\n"
            "        if rem > half:\n"
            "            ans += rem - half\n"
            "        half = period\n"
            "    return ans\n"
        ),
    ),
    _mk_algo(
        "bit_submask_enumeration_all_sums",
        "bitwise",
        "Submask Enumeration DP: Minimum XOR Partition into `<= K` Groups",
        "Given positive integers `nums: list[int]` (`len <= 12`) and `k >= 1`, partition `nums` into `<= k` non-empty subsets minimizing the sum of subset bitwise-ORs (`sum(or(group))`) using `3^N` submask enumeration DP.",
        "min_sum_of_subset_ors",
        [
            "assert min_sum_of_subset_ors([1, 2, 3], 2) == 3",
            "assert min_sum_of_subset_ors([6, 4, 2], 1) == 6",
            "assert min_sum_of_subset_ors([], 2) == 0",
            "assert min_sum_of_subset_ors([5, 5], 2) == 5",
        ],
        (
            "1. Precompute `or_cost[mask]` for every subset `mask` in `0..(1<<n)-1` in O(2^n).\n"
            "2. For `k` groups, iterate DP over `mask` enumerating every proper submask `sub = (sub - 1) & mask` (`3^N` total transitions across all masks!): `nxt[mask] = min(dp[mask ^ sub] + or_cost[sub])`.\n"
            "3. Handle empty arrays cleanly (`0`).\n"
            "4. Complexity: O(k * 3^N) time and O(2^N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def min_sum_of_subset_ors(nums: List[int], k: int) -> int:\n"
            '    """Partition array into <= k subsets minimizing sum of bitwise ORs via 3^N DP."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    full = 1 << n\n"
            "    or_val = [0] * full\n"
            "    for mask in range(1, full):\n"
            "        lsb = mask & -mask\n"
            "        or_val[mask] = or_val[mask ^ lsb] | nums[lsb.bit_length() - 1]\n"
            "    dp = list(or_val)\n"
            "    for _ in range(1, k):\n"
            "        nxt = list(dp)\n"
            "        for mask in range(1, full):\n"
            "            sub = mask\n"
            "            while sub > 0:\n"
            "                cand = dp[mask ^ sub] + or_val[sub]\n"
            "                if cand < nxt[mask]:\n"
            "                    nxt[mask] = cand\n"
            "                sub = (sub - 1) & mask\n"
            "        dp = nxt\n"
            "    return dp[full - 1]\n"
        ),
    ),
    _mk_algo(
        "dp_knapsack_bounded_binary_split",
        "dynamic_programming",
        "Bounded Knapsack via Binary-Power Splitting (`O(W * sum(log count))`)",
        "Given item `(weight, value, max_count)` tuples and knapsack `capacity >= 0`, split counts into binary powers `1, 2, 4, ..., rem` and run 0/1 1D knapsack returning exact maximum achievable value.",
        "bounded_knapsack_max_value",
        [
            "assert bounded_knapsack_max_value([(3, 4, 2), (4, 5, 1)], 7) == 9",
            "assert bounded_knapsack_max_value([(2, 3, 5)], 9) == 12",
            "assert bounded_knapsack_max_value([], 10) == 0",
            "assert bounded_knapsack_max_value([(5, 10, 2)], 4) == 0",
        ],
        (
            "1. Binary decomposition represents any count `[0..c]` cleanly using only `O(log c)` synthetic `(k*w, k*v)` bundles (`1, 2, 4, ..., remainder`).\n"
            "2. Sweep 1D `dp[cap..bw]` downward per bundle so each synthetic bundle is used at most once.\n"
            "3. Handle `capacity <= 0` and zero-weight/oversized items cleanly.\n"
            "4. Complexity: O(capacity * sum(log count)) time and O(capacity) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def bounded_knapsack_max_value(\n"
            "    items: List[Tuple[int, int, int]],\n"
            "    capacity: int,\n"
            ") -> int:\n"
            '    """Solve bounded knapsack via binary-splitting into O(log count) 0/1 bundles."""\n'
            "    if capacity <= 0 or not items:\n"
            "        return 0\n"
            "    dp = [0] * (capacity + 1)\n"
            "    for w, v, cnt in items:\n"
            "        k = 1\n"
            "        rem = cnt\n"
            "        while rem > 0:\n"
            "            take = k if k <= rem else rem\n"
            "            bw, bv = take * w, take * v\n"
            "            if bw <= capacity:\n"
            "                for c in range(capacity, bw - 1, -1):\n"
            "                    cand = dp[c - bw] + bv\n"
            "                    if cand > dp[c]:\n"
            "                        dp[c] = cand\n"
            "            rem -= take\n"
            "            k <<= 1\n"
            "    return dp[capacity]\n"
        ),
    ),
    _mk_algo(
        "algo_median_of_medians_bfprt",
        "algorithms",
        "Deterministic Worst-Case O(N) Kth-Smallest Selection (BFPRT Median of Medians)",
        "Implement deterministic worst-case linear-time k-th smallest (0-indexed `k`) selection using groups of 5 Median-of-Medians pivot selection without `sort()` on the whole array.",
        "bfprt_kth_smallest",
        [
            "assert bfprt_kth_smallest([9, 1, 8, 2, 7, 3, 6, 4, 5], 4) == 5",
            "assert bfprt_kth_smallest([3, 3, 1, 2, 2], 2) == 2",
            "assert bfprt_kth_smallest([42], 0) == 42",
            "import random; r = random.Random(11); arr = [r.randint(-50, 50) for _ in range(37)]; assert bfprt_kth_smallest(arr, 17) == sorted(arr)[17]",
        ],
        (
            "1. Unlike Randomized Quickselect (`O(N^2)` worst case), choosing the median of medians across chunks of 5 guarantees at least `30%` elimination every recursion step -> strictly `T(N) <= T(N/5) + T(7N/10) + O(N) = O(N)`!\n"
            "2. Three-way partition `(lt, eq, gt)` handles duplicate elements cleanly without infinite loops.\n"
            "3. Differential randomized check against `sorted(arr)[k]` confirms exact indexing.\n"
            "4. Complexity: O(N) deterministic worst-case time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def bfprt_kth_smallest(nums: List[int], k: int) -> int:\n"
            '    """Select 0-indexed kth smallest element in deterministic worst-case O(N) time."""\n'
            "    def select(arr: List[int], idx: int) -> int:\n"
            "        if len(arr) <= 5:\n"
            "            return sorted(arr)[idx]\n"
            "        meds = [sorted(arr[i:i + 5])[len(arr[i:i + 5]) // 2] for i in range(0, len(arr), 5)]\n"
            "        pivot = select(meds, len(meds) // 2)\n"
            "        lt = [x for x in arr if x < pivot]\n"
            "        eq = [x for x in arr if x == pivot]\n"
            "        if idx < len(lt):\n"
            "            return select(lt, idx)\n"
            "        if idx < len(lt) + len(eq):\n"
            "            return pivot\n"
            "        gt = [x for x in arr if x > pivot]\n"
            "        return select(gt, idx - len(lt) - len(eq))\n\n"
            "    return select(list(nums), k)\n"
        ),
    ),
    _mk_algo(
        "graph_kahn_lexicographical_topo",
        "graphs",
        "Lexicographically Smallest Topological Ordering via Min-Heap Kahn",
        "Given `n` vertices (`0..n-1`) and directed edges `[(u, v), ...]`, return the lexicographically smallest topological ordering using Kahn's algorithm with a min-heap (or `None` if a cycle prevents covering all `n` nodes).",
        "lex_topological_sort",
        [
            "assert lex_topological_sort(4, [(0,2),(1,3)]) == [0, 1, 2, 3]",
            "assert lex_topological_sort(3, [(0,1),(1,2),(2,0)]) is None",
            "assert lex_topological_sort(3, [(2,0),(1,0)]) == [1, 2, 0]",
            "assert lex_topological_sort(0, []) == []",
        ],
        (
            "1. Replace Kahn's FIFO `deque` with a min-heap `heapq` holding all zero-indegree ready vertices so the globally smallest available ID always pops next!\n"
            "2. Pop `u`, append to `order`, decrement indegree of outgoing neighbors, and push newly unlocked vertices (`indeg[v] == 0`).\n"
            "3. If `len(order) < n`, a directed cycle exists -> return `None`.\n"
            "4. Complexity: O((V + E) log V) time and O(V + E) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def lex_topological_sort(n: int, edges: List[Tuple[int, int]]) -> Optional[List[int]]:\n"
            '    """Return lexicographically smallest topological order or None on cycle."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    adj: List[List[int]] = [[] for _ in range(n)]\n"
            "    indeg = [0] * n\n"
            "    for u, v in edges:\n"
            "        adj[u].append(v)\n"
            "        indeg[v] += 1\n"
            "    heap = [i for i in range(n) if indeg[i] == 0]\n"
            "    heapq.heapify(heap)\n"
            "    order: List[int] = []\n"
            "    while heap:\n"
            "        u = heapq.heappop(heap)\n"
            "        order.append(u)\n"
            "        for v in adj[u]:\n"
            "            indeg[v] -= 1\n"
            "            if indeg[v] == 0:\n"
            "                heapq.heappush(heap, v)\n"
            "    return order if len(order) == n else None\n"
        ),
    ),
    _mk_algo(
        "math_extended_gcd_linear_diophantine",
        "number_theory",
        "Linear Diophantine Equation `a*x + b*y = c` Minimal Non-Negative `x` Solver",
        "Given integers `a > 0`, `b > 0`, and `c >= 0`, return `(x, y)` solving `a * x + b * y == c` with the smallest non-negative `x >= 0` (`None` if `c % gcd(a, b) != 0`).",
        "solve_diophantine_min_nonneg_x",
        [
            "assert solve_diophantine_min_nonneg_x(6, 9, 15) == (1, 1)",
            "assert solve_diophantine_min_nonneg_x(6, 9, 10) is None",
            "assert solve_diophantine_min_nonneg_x(3, 5, 1) == (2, -1)",
            "assert solve_diophantine_min_nonneg_x(4, 6, 0) == (0, 0)",
        ],
        (
            "1. Bezout's identity guarantees `a*x + b*y = c` has integer solutions iff `c % g == 0` where `g = gcd(a, b)`.\n"
            "2. Scale extended GCD solution `(x0, y0)` by `c // g`, then shift along the nullspace `x = x_sol % (b // g)` to hit the unique smallest non-negative `x >= 0`, and compute exact `y = (c - a * x) // b`!\n"
            "3. Handle `c == 0` (`(0, 0)`) and unsolvable `c` (`None`) cleanly.\n"
            "4. Complexity: O(log min(a, b)) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def solve_diophantine_min_nonneg_x(a: int, b: int, c: int) -> Optional[Tuple[int, int]]:\n"
            '    """Solve a*x + b*y = c for smallest non-negative integer x >= 0."""\n'
            "    def egcd(u: int, v: int) -> Tuple[int, int, int]:\n"
            "        if v == 0:\n"
            "            return (u, 1, 0)\n"
            "        g, x1, y1 = egcd(v, u % v)\n"
            "        return (g, y1, x1 - (u // v) * y1)\n\n"
            "    g, x0, _ = egcd(a, b)\n"
            "    if c % g != 0:\n"
            "        return None\n"
            "    step_x = b // g\n"
            "    x = (x0 * (c // g)) % step_x\n"
            "    y = (c - a * x) // b\n"
            "    return (x, y)\n"
        ),
    ),
    _mk_algo(
        "bit_xor_subarrays_count_k",
        "bitwise",
        "Prefix-XOR Frequency Map: Count Contiguous Subarrays with XOR == K",
        "Given `nums: list[int]` and target `k: int`, count contiguous subarrays `[l..r]` whose bitwise XOR equals `k` in strictly O(N) time.",
        "count_subarrays_xor_k",
        [
            "assert count_subarrays_xor_k([4, 2, 2, 6, 4], 6) == 4",
            "assert count_subarrays_xor_k([5, 6, 7, 8, 9], 5) == 2",
            "assert count_subarrays_xor_k([], 0) == 0",
            "arr = [1, 3, 2, 1, 4, 2]; assert count_subarrays_xor_k(arr, 3) == 2",
        ],
        (
            "1. Prefix-XOR duality: `xor(l..r) == k` iff `pref[r] ^ pref[l - 1] == k`, equivalently `pref[l - 1] == pref[r] ^ k`!\n"
            "2. Seed `seen = {0: 1}` (empty prefix!), walk `nums` updating `pref ^= x`, add `seen.get(pref ^ k, 0)`, and increment `seen[pref]`.\n"
            "3. Handle `k == 0` and empty lists cleanly.\n"
            "4. Complexity: O(N) time and O(N) hash map space."
        ),
        (
            "from collections import Counter\n"
            "from typing import List\n\n\n"
            "def count_subarrays_xor_k(nums: List[int], k: int) -> int:\n"
            '    """Count contiguous subarrays with XOR equal to k in O(N) time."""\n'
            "    seen: Counter[int] = Counter({0: 1})\n"
            "    pref = 0\n"
            "    ans = 0\n"
            "    for x in nums:\n"
            "        pref ^= x\n"
            "        ans += seen.get(pref ^ k, 0)\n"
            "        seen[pref] += 1\n"
            "    return ans\n"
        ),
    ),
    _mk_algo(
        "bit_xor_linear_basis_kth_smallest",
        "bitwise",
        "GF(2) Normalized XOR Basis: Exact K-th Smallest Distinct Subset XOR",
        "Given `nums: list[int]` and 1-based rank `k >= 1`, find the `k`-th smallest distinct XOR achievable by any non-empty subset (note `0` counts if ANY non-empty subset XORs to `0`, i.e., `rank < len(nums)`!), returning `-1` if fewer than `k` distinct non-empty subset XORs exist.",
        "kth_smallest_subset_xor",
        [
            "assert kth_smallest_subset_xor([1, 2, 3], 1) == 0",
            "assert kth_smallest_subset_xor([1, 2, 3], 4) == 3",
            "assert kth_smallest_subset_xor([2, 4], 1) == 2 and kth_smallest_subset_xor([2, 4], 3) == 6",
            "assert kth_smallest_subset_xor([2, 4], 4) == -1",
        ],
        (
            "1. Build XOR basis pivots, then normalize top-down so every pivot bit `b` is cleared from ALL higher pivots (`if (basis[i] >> b) & 1: basis[i] ^= basis[b]`) — yielding diagonalized RREF basis vectors `[p_0 < p_1 < ... < p_{r-1}]`!\n"
            "2. Check if zero is achievable by a non-empty subset (`has_zero = rank < len(nums)`): adjust `k -= 1` if `has_zero` (`k == 0 -> return 0`), else keep `k` 1-based because `0` is skipped!\n"
            "3. Check `k >= (1 << rank) -> -1`, otherwise XOR together `p_i` for every set bit `i` of `k`!\n"
            "4. Complexity: O(N * B + B^2) time and O(B) space."
        ),
        (
            "from typing import List\n\n\n"
            "def kth_smallest_subset_xor(nums: List[int], k: int) -> int:\n"
            '    """Compute kth smallest distinct non-empty subset XOR via RREF GF(2) basis."""\n'
            "    if not nums or k <= 0:\n"
            "        return -1\n"
            "    basis = [0] * 60\n"
            "    rank = 0\n"
            "    for raw in nums:\n"
            "        x = raw\n"
            "        for b in range(59, -1, -1):\n"
            "            if (x >> b) & 1:\n"
            "                if basis[b] == 0:\n"
            "                    basis[b] = x\n"
            "                    rank += 1\n"
            "                    break\n"
            "                x ^= basis[b]\n"
            "    pivots: List[int] = []\n"
            "    for b in range(60):\n"
            "        if basis[b]:\n"
            "            for hi in range(b + 1, 60):\n"
            "                if (basis[hi] >> b) & 1:\n"
            "                    basis[hi] ^= basis[b]\n"
            "    pivots = [basis[b] for b in range(60) if basis[b]]\n"
            "    idx = k - 1 if rank < len(nums) else k\n"
            "    if idx >= (1 << len(pivots)):\n"
            "        return -1\n"
            "    ans = 0\n"
            "    for i, pv in enumerate(pivots):\n"
            "        if (idx >> i) & 1:\n"
            "            ans ^= pv\n"
            "    return ans\n"
        ),
    ),
    _mk_algo(
        "ds_persistent_stack_versioned",
        "data_structures",
        "Immutable Persistent Linked Stack (O(1) Versioned Push/Pop History)",
        "Simulate an immutable persistent stack initialized with `version 0 = empty`, over `ops: list[tuple[str, int, int]]`: `('push', ver, val)` creates a new version node sharing tail `(val, node[ver])`; `('pop', ver, 0)` creates a new version pointing to `tail(node[ver])`; `('top', ver, 0)` appends top value (`None` if empty) to output. Return output list.",
        "run_persistent_stack",
        [
            "ops = [('push',0,10),('push',1,20),('pop',2,0),('top',2,0),('top',3,0),('push',1,99),('top',4,0)]; assert run_persistent_stack(ops) == [20, 10, 99]",
            "assert run_persistent_stack([('pop',0,0),('top',1,0)]) == [None]",
            "assert run_persistent_stack([]) == []",
            "assert run_persistent_stack([('push',0,7),('top',1,0)]) == [7]",
        ],
        (
            "1. Structural sharing invariant: represent each stack node as an immutable `(val, parent_idx)` tuple (`None` for empty root `0`)!\n"
            "2. Both `'push'` (`(val, ver)`) and `'pop'` (reusing `nodes[ver][1]`!) create a fresh version ID in strictly O(1) time and O(1) space without ever mutating older versions!\n"
            "3. Handle popping an empty stack safely (`version` stays `None`).\n"
            "4. Complexity: O(N) total time (`O(1)` per op) and O(N) version nodes."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def run_persistent_stack(ops: List[Tuple[str, int, int]]) -> List[Optional[int]]:\n"
            '    """Simulate O(1) immutable persistent stack versions via parent-indexed nodes."""\n'
            "    versions: List[Optional[Tuple[int, int]]] = [None]\n"
            "    out: List[Optional[int]] = []\n"
            "    for op, ver, val in ops:\n"
            "        if op == 'push':\n"
            "            versions.append((val, ver))\n"
            "        elif op == 'pop':\n"
            "            cur = versions[ver]\n"
            "            versions.append(versions[cur[1]] if cur is not None else None)\n"
            "        elif op == 'top':\n"
            "            cur = versions[ver]\n"
            "            out.append(cur[0] if cur is not None else None)\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "dp_bitmask_sos_exact_assignment_cost",
        "dynamic_programming",
        "Bitmask DP: Exact Minimum Cost Assignment (`n <= 15` Workers to Jobs)",
        "Given square `n x n` cost matrix `cost` (`0 <= n <= 15`), assign each worker `0..n-1` to a distinct job `0..n-1` minimizing total cost using `dp[mask]` over job bitmasks (`O(N * 2^N)`).",
        "bitmask_min_assignment",
        [
            "assert bitmask_min_assignment([[9, 2, 7], [6, 4, 3], [5, 8, 1]]) == 9",
            "assert bitmask_min_assignment([[4, 1], [2, 3]]) == 3",
            "assert bitmask_min_assignment([]) == 0",
            "assert bitmask_min_assignment([[5]]) == 5",
        ],
        (
            "1. Because worker index `w = mask.bit_count()` is uniquely determined by the popcount of occupied job bitmask `mask`, state collapses from `N * 2^N` down to a 1D `2^N` array!\n"
            "2. Push worker `w = mask.bit_count()` into each unassigned job bit `j` (`(mask >> j) & 1 == 0`): `dp[mask | (1 << j)] = min(..., dp[mask] + cost[w][j])`.\n"
            "3. Handle `n == 0` cleanly (`0`).\n"
            "4. Complexity: O(N * 2^N) time and O(2^N) DP space."
        ),
        (
            "from typing import List\n\n\n"
            "def bitmask_min_assignment(cost: List[List[int]]) -> int:\n"
            '    """Solve exact n x n bipartite assignment via O(n * 2^n) popcount bitmask DP."""\n'
            "    n = len(cost)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    full = 1 << n\n"
            "    inf = 10**18\n"
            "    dp = [inf] * full\n"
            "    dp[0] = 0\n"
            "    for mask in range(full - 1):\n"
            "        w = mask.bit_count()\n"
            "        base = dp[mask]\n"
            "        if base == inf:\n"
            "            continue\n"
            "        row = cost[w]\n"
            "        for j in range(n):\n"
            "            if not ((mask >> j) & 1):\n"
            "                nxt = mask | (1 << j)\n"
            "                cand = base + row[j]\n"
            "                if cand < dp[nxt]:\n"
            "                    dp[nxt] = cand\n"
            "    return dp[full - 1]\n"
        ),
    ),
    _mk_algo(
        "dp_lis_longest_increasing_count",
        "dynamic_programming",
        "Dynamic Programming: Count Number of Longest Increasing Subsequences",
        "Given integer array `nums: list[int]`, return the total number of strictly increasing subsequences achieving the global longest length (`0` if `nums` empty).",
        "count_longest_increasing_subseq",
        [
            "assert count_longest_increasing_subseq([1, 3, 5, 4, 7]) == 2",
            "assert count_longest_increasing_subseq([2, 2, 2, 2, 2]) == 5",
            "assert count_longest_increasing_subseq([]) == 0",
            "assert count_longest_increasing_subseq([1, 2, 4, 3, 5, 4, 7, 2]) == 3",
        ],
        (
            "1. Maintain parallel arrays `length[i]` (best LIS length ending at `i`) and `ways[i]` (number of LIS attaining `length[i]`).\n"
            "2. For each `j < i` with `nums[j] < nums[i]`: if `length[j] + 1 > length[i]`, reset `length[i] = length[j] + 1` and `ways[i] = ways[j]`; if equal, accumulate `ways[i] += ways[j]`!\n"
            "3. Sum `ways[i]` over all indices attaining `max(length)`.\n"
            "4. Complexity: O(N^2) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def count_longest_increasing_subseq(nums: List[int]) -> int:\n"
            '    """Count total distinct-index strictly increasing subsequences of max length."""\n'
            "    n = len(nums)\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    length = [1] * n\n"
            "    ways = [1] * n\n"
            "    for i in range(n):\n"
            "        xi = nums[i]\n"
            "        for j in range(i):\n"
            "            if nums[j] < xi:\n"
            "                if length[j] + 1 > length[i]:\n"
            "                    length[i] = length[j] + 1\n"
            "                    ways[i] = ways[j]\n"
            "                elif length[j] + 1 == length[i]:\n"
            "                    ways[i] += ways[j]\n"
            "    mx = max(length)\n"
            "    return sum(ways[i] for i in range(n) if length[i] == mx)\n"
        ),
    ),
    _mk_algo(
        "bit_bitmask_subsets_with_gcd_k",
        "number_theory",
        "Euler Totient Totatives Sum & Sieve `phi(1..N)`",
        "Given `n >= 1`, compute Euler's totient array `phi[1..n]` via O(N) linear sieve and return `(phi[n], sum(phi[1..n]))`.",
        "euler_totient_and_prefix_sum",
        [
            "assert euler_totient_and_prefix_sum(1) == (1, 1)",
            "assert euler_totient_and_prefix_sum(6) == (2, 12)",
            "assert euler_totient_and_prefix_sum(10) == (4, 32)",
            "import math; n = 18; exp = sum(1 for k in range(1, n+1) if math.gcd(k, n)==1); assert euler_totient_and_prefix_sum(n)[0] == exp",
        ],
        (
            "1. Linear Euler sieve assigns `phi[1] = 1`, `phi[p] = p - 1` for primes `p`, and propagates multiplicatively: when `i % p == 0`, `phi[i * p] = phi[i] * p`; else `phi[i * p] = phi[i] * (p - 1)`!\n"
            "2. Each composite `i * p` is visited exactly once by its smallest prime factor `p`.\n"
            "3. Differential brute-force `math.gcd` check confirms `phi(18) == 6`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def euler_totient_and_prefix_sum(n: int) -> Tuple[int, int]:\n"
            '    """Compute (phi(n), sum_{i=1..n} phi(i)) in O(n) via linear Euler sieve."""\n'
            "    if n <= 0:\n"
            "        return (0, 0)\n"
            "    phi = [0] * (n + 1)\n"
            "    phi[1] = 1\n"
            "    primes: List[int] = []\n"
            "    comp = [False] * (n + 1)\n"
            "    for i in range(2, n + 1):\n"
            "        if not comp[i]:\n"
            "            primes.append(i)\n"
            "            phi[i] = i - 1\n"
            "        for p in primes:\n"
            "            ip = i * p\n"
            "            if ip > n:\n"
            "                break\n"
            "            comp[ip] = True\n"
            "            if i % p == 0:\n"
            "                phi[ip] = phi[i] * p\n"
            "                break\n"
            "            phi[ip] = phi[i] * (p - 1)\n"
            "    return (phi[n], sum(phi[1:]))\n"
        ),
    ),
    _mk_algo(
        "bit_bitmask_min_xor_all_pairs",
        "bitwise",
        "Minimum XOR Between Any Two Array Elements via Sorted Adjacency Theorem",
        "Given integers `nums: list[int]` (`len >= 2`), find the minimum pairwise XOR `min_{i != j} (nums[i] ^ nums[j])` in O(N log N) time (`0` if `len < 2`), proved by adjacent-sorted theorem.",
        "min_xor_pair_sorted",
        [
            "assert min_xor_pair_sorted([0, 2, 5, 7]) == 2",
            "assert min_xor_pair_sorted([9, 5, 3]) == 6",
            "assert min_xor_pair_sorted([4, 4, 10]) == 0",
            "import random; r = random.Random(3); arr = [r.randint(0, 400) for _ in range(25)]; assert min_xor_pair_sorted(arr) == min(arr[i]^arr[j] for i in range(25) for j in range(i+1,25))",
        ],
        (
            "1. Mathematical invariant: for `a <= b <= c`, `(a ^ c) >= min(a ^ b, b ^ c)` at their highest differing bit! Therefore the minimum XOR pair ALWAYS occurs between two ADJACENT elements in sorted order!\n"
            "2. Sort `nums` once and scan `min(s[i] ^ s[i + 1])` in linear O(N) pass.\n"
            "3. Randomized differential test confirms equivalence against all `N*(N-1)/2` pairs.\n"
            "4. Complexity: O(N log N) time and O(N) sorted copy space."
        ),
        (
            "from typing import List\n\n\n"
            "def min_xor_pair_sorted(nums: List[int]) -> int:\n"
            '    """Find minimum pairwise XOR in O(N log N) using sorted adjacency theorem."""\n'
            "    if len(nums) < 2:\n"
            "        return 0\n"
            "    s = sorted(nums)\n"
            "    return min(s[i] ^ s[i + 1] for i in range(len(s) - 1))\n"
        ),
    ),
    _mk_algo(
        "graph_floyd_negative_cycle_detect",
        "graphs",
        "SPFA Negative-Cycle Detection in Arbitrary Directed Weighted Graphs",
        "Given `n` vertices (`0..n-1`) and directed edges `(u, v, w)` (weights may be negative!), return `True` iff ANY negative-weight cycle is reachable from ANY vertex in the graph.",
        "has_any_negative_cycle",
        [
            "assert has_any_negative_cycle(3, [(0,1,1),(1,2,-2),(2,0,0)]) is True",
            "assert has_any_negative_cycle(4, [(0,1,5),(2,3,-1),(3,2,-1)]) is True",
            "assert has_any_negative_cycle(3, [(0,1,-5),(1,2,3)]) is False",
            "assert has_any_negative_cycle(0, []) is False",
        ],
        (
            "1. Critical trap: running SPFA/Bellman-Ford only from vertex `0` misses disconnected negative cycles (`2 <-> 3` in test 2)!\n"
            "2. Seed ALL `n` vertices `0..n-1` simultaneously with `dist = [0] * n` inside the SPFA queue (equivalent to adding a 0-weight virtual super-source to all vertices!).\n"
            "3. Track relaxation count `cnt[v]`: if any vertex relaxes `>= n` times, a negative cycle is guaranteed!\n"
            "4. Complexity: O(V * E) worst-case (near O(E) typical) and O(V + E) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def has_any_negative_cycle(n: int, edges: List[Tuple[int, int, int]]) -> bool:\n"
            '    """Detect any negative-weight cycle across all components via multi-source SPFA."""\n'
            "    if n <= 0 or not edges:\n"
            "        return False\n"
            "    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "    dist = [0] * n\n"
            "    cnt = [0] * n\n"
            "    in_q = [True] * n\n"
            "    q: Deque[int] = deque(range(n))\n"
            "    while q:\n"
            "        u = q.popleft()\n"
            "        in_q[u] = False\n"
            "        du = dist[u]\n"
            "        for v, w in adj[u]:\n"
            "            if du + w < dist[v]:\n"
            "                dist[v] = du + w\n"
            "                cnt[v] += 1\n"
            "                if cnt[v] >= n:\n"
            "                    return True\n"
            "                if not in_q[v]:\n"
            "                    q.append(v)\n"
            "                    in_q[v] = True\n"
            "    return False\n"
        ),
    ),
    _mk_algo(
        "dp_bitmask_kth_permutation_exact",
        "algorithms",
        "Exact Factoradic Unranking & Modular Next Permutation",
        "Given `n` (`1 <= n <= 20`) and 0-based `k` (`0 <= k < n!`), compute the `k`-th lexicographical permutation of `[1, 2, ..., n]` in O(N^2) time without generating preceding permutations.",
        "kth_lex_permutation",
        [
            "assert kth_lex_permutation(3, 0) == [1, 2, 3]",
            "assert kth_lex_permutation(3, 5) == [3, 2, 1]",
            "assert kth_lex_permutation(4, 8) == [2, 3, 1, 4]",
            "assert kth_lex_permutation(1, 0) == [1]",
        ],
        (
            "1. Precompute `(n - 1)!` factorial blocks using Python big integers.\n"
            "2. At each remaining length `m = n, n-1, ..., 1`, each leading choice spans `(m - 1)!` permutations, so `idx = rem // fact[m - 1]` picks `pool.pop(idx)` and sets `rem %= fact[m - 1]`!\n"
            "3. Handle `n == 1` and `k == n! - 1` cleanly.\n"
            "4. Complexity: O(N^2) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def kth_lex_permutation(n: int, k: int) -> List[int]:\n"
            '    """Compute 0-indexed kth lexicographical permutation of 1..n in O(N^2)."""\n'
            "    fact = [1] * (n + 1)\n"
            "    for i in range(2, n + 1):\n"
            "        fact[i] = fact[i - 1] * i\n"
            "    pool = list(range(1, n + 1))\n"
            "    rem = k % fact[n]\n"
            "    out: List[int] = []\n"
            "    for m in range(n, 0, -1):\n"
            "        blk = fact[m - 1]\n"
            "        idx = rem // blk\n"
            "        rem %= blk\n"
            "        out.append(pool.pop(idx))\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "algo_boyer_moore_majority_n3",
        "algorithms",
        "Boyer-Moore Generalized Voting: All Elements Appearing > N/3 Times in O(1) Space",
        "Given integer array `nums: list[int]`, find all elements appearing strictly more than `len(nums) // 3` times in O(N) time and O(1) auxiliary space, returned sorted.",
        "majority_elements_gt_third",
        [
            "assert majority_elements_gt_third([3, 2, 3]) == [3]",
            "assert majority_elements_gt_third([1, 2]) == [1, 2]",
            "assert majority_elements_gt_third([1, 2, 3]) == []",
            "assert majority_elements_gt_third([]) == []",
        ],
        (
            "1. At most two distinct values can exceed `N / 3` occurrences.\n"
            "2. Track two candidates `(c1, k1)` and `(c2, k2)` carefully checking candidate equality BEFORE checking zero-count slots (crucial order so one value doesn't occupy both candidate slots!) and decrementing both on distinct 3rd-element misses.\n"
            "3. Run a second linear verification pass counting exact occurrences `> len(nums) // 3` and sort.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def majority_elements_gt_third(nums: List[int]) -> List[int]:\n"
            '    """Find all elements with count > len(nums)//3 in O(N) time, O(1) space."""\n'
            "    if not nums:\n"
            "        return []\n"
            "    c1: Optional[int] = None\n"
            "    c2: Optional[int] = None\n"
            "    k1 = k2 = 0\n"
            "    for x in nums:\n"
            "        if x == c1:\n"
            "            k1 += 1\n"
            "        elif x == c2:\n"
            "            k2 += 1\n"
            "        elif k1 == 0:\n"
            "            c1, k1 = x, 1\n"
            "        elif k2 == 0:\n"
            "            c2, k2 = x, 1\n"
            "        else:\n"
            "            k1 -= 1\n"
            "            k2 -= 1\n"
            "    lim = len(nums) // 3\n"
            "    cands = [c for c in {c1, c2} if c is not None and nums.count(c) > lim]\n"
            "    cands.sort()\n"
            "    return cands\n"
        ),
    ),
    _mk_algo(
        "dp_bitmask_max_students_exam_seating",
        "dynamic_programming",
        "Broken-Profile Bitmask DP: Maximum Non-Cheating Classroom Seating",
        "Given an `R x C` grid (`'.'` = usable seat, `'#'` = broken) where a student at `(r, c)` cannot have neighbors at `(r, c-1)`, `(r, c+1)`, `(r-1, c-1)`, or `(r-1, c+1)`, return the maximum number of students seatable via row-bitmask DP.",
        "max_exam_students",
        [
            "assert max_exam_students([['#','.','#','#','.','#'],['.','#','#','#','#','.'],['#','.','#','#','.','#']]) == 4",
            "assert max_exam_students([['#','#'],['#','#']]) == 0",
            "assert max_exam_students([['.']]) == 1",
            "assert max_exam_students([]) == 0",
        ],
        (
            "1. Precompute `valid_mask[r]` per row encoding `.` usable seats as 1-bits.\n"
            "2. Row mask `m` is intra-row valid iff `(m & valid_mask[r]) == m` AND `(m & (m >> 1)) == 0` (no horizontal adjacency).\n"
            "3. Row `r` mask `cur` is compatible with previous row `prev` iff `((cur >> 1) & prev) == 0` AND `((cur << 1) & prev) == 0` (no upper-left or upper-right diagonal adjacency!).\n"
            "4. Complexity: O(R * 4^C) worst-case (tiny since `C <= 10`, faster with valid-mask filtering) and O(2^C) DP space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def max_exam_students(seats: List[List[str]]) -> int:\n"
            '    """Compute maximum valid non-cheating students via row-by-row bitmask DP."""\n'
            "    if not seats or not seats[0]:\n"
            "        return 0\n"
            "    cols = len(seats[0])\n"
            "    dp: Dict[int, int] = {0: 0}\n"
            "    for row in seats:\n"
            "        avail = 0\n"
            "        for c, ch in enumerate(row):\n"
            "            if ch == '.':\n"
            "                avail |= 1 << c\n"
            "        row_masks: List[int] = []\n"
            "        sub = avail\n"
            "        while True:\n"
            "            if (sub & (sub >> 1)) == 0:\n"
            "                row_masks.append(sub)\n"
            "            if sub == 0:\n"
            "                break\n"
            "            sub = (sub - 1) & avail\n"
            "        nxt: Dict[int, int] = {}\n"
            "        for cur in row_masks:\n"
            "            cnt = cur.bit_count()\n"
            "            for prev, pval in dp.items():\n"
            "                if ((cur >> 1) & prev) == 0 and ((cur << 1) & prev) == 0:\n"
            "                    cand = pval + cnt\n"
            "                    if cand > nxt.get(cur, -1):\n"
            "                        nxt[cur] = cand\n"
            "        dp = nxt\n"
            "    return max(dp.values(), default=0)\n"
        ),
    ),
    _mk_algo(
        "ds_seg_tree_lazy_range_add_max",
        "data_structures",
        "Lazy-Propagation Segment Tree: Range Add + Range Max Query",
        "Support array length `n >= 1` (initialized to 0s) with ops `('add', l, r, val)` (inclusive `[l, r]`) and `('max', l, r, 0)` returning max over `[l, r]` in O(log N) per operation.",
        "run_lazy_segtree_add_max",
        [
            "ops = [('add',0,3,5),('add',2,4,3),('max',0,1,0),('max',1,4,0)]; assert run_lazy_segtree_add_max(5, ops) == [5, 8]",
            "assert run_lazy_segtree_add_max(3, [('max',0,2,0)]) == [0]",
            "assert run_lazy_segtree_add_max(1, [('add',0,0,-7),('max',0,0,0)]) == [-7]",
            "assert run_lazy_segtree_add_max(0, []) == []",
        ],
        (
            "1. Store `tree` (subtree max) and `lazy` (pending uniform add) over `4 * n` nodes.\n"
            "2. Push pending `lazy[node]` down into both children (`tree[child] += lz; lazy[child] += lz`) BEFORE descending on partial overlaps so children always reflect exact updated values!\n"
            "3. Handle negative additions and single-element ranges cleanly (`identity = -10**18`).\n"
            "4. Complexity: O(Q log N) time and O(N) segment-tree space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def run_lazy_segtree_add_max(n: int, ops: List[Tuple[str, int, int, int]]) -> List[int]:\n"
            '    """Process inclusive range-add and range-max queries via lazy segment tree."""\n'
            "    if n <= 0:\n"
            "        return []\n"
            "    tree = [0] * (4 * n)\n"
            "    lazy = [0] * (4 * n)\n\n"
            "    def push(node: int) -> None:\n"
            "        lz = lazy[node]\n"
            "        if lz:\n"
            "            for ch in (2 * node, 2 * node + 1):\n"
            "                tree[ch] += lz\n"
            "                lazy[ch] += lz\n"
            "            lazy[node] = 0\n\n"
            "    def add(node: int, l: int, r: int, ql: int, qr: int, v: int) -> None:\n"
            "        if ql <= l and r <= qr:\n"
            "            tree[node] += v\n"
            "            lazy[node] += v\n"
            "            return\n"
            "        push(node)\n"
            "        mid = (l + r) // 2\n"
            "        if ql <= mid:\n"
            "            add(2 * node, l, mid, ql, qr, v)\n"
            "        if qr > mid:\n"
            "            add(2 * node + 1, mid + 1, r, ql, qr, v)\n"
            "        tree[node] = max(tree[2 * node], tree[2 * node + 1])\n\n"
            "    def qmax(node: int, l: int, r: int, ql: int, qr: int) -> int:\n"
            "        if ql <= l and r <= qr:\n"
            "            return tree[node]\n"
            "        push(node)\n"
            "        mid = (l + r) // 2\n"
            "        res = -10**18\n"
            "        if ql <= mid:\n"
            "            res = max(res, qmax(2 * node, l, mid, ql, qr))\n"
            "        if qr > mid:\n"
            "            res = max(res, qmax(2 * node + 1, mid + 1, r, ql, qr))\n"
            "        return res\n\n"
            "    out: List[int] = []\n"
            "    for op, l, r, v in ops:\n"
            "        if op == 'add':\n"
            "            add(1, 0, n - 1, l, r, v)\n"
            "        elif op == 'max':\n"
            "            out.append(qmax(1, 0, n - 1, l, r))\n"
            "    return out\n"
        ),
    ),
    _mk_algo(
        "bit_bitmask_gray_code_hamiltonian_hypercube",
        "bitwise",
        "Bitwise Binary-Indexed Order Statistic (`K-th` Element in Dynamic Multiset)",
        "Using a Fenwick tree over discrete domain `0..max_val - 1`, support `('ins', x, 0)`, `('del', x, 0)`, and `('kth', k_1based, 0)` queries via O(log M) binary lifting over Fenwick buckets. Return `list[int]` (`-1` if invalid `k`).",
        "fenwick_dynamic_kth",
        [
            "ops = [('ins',5,0),('ins',1,0),('ins',5,0),('kth',2,0),('kth',3,0),('del',5,0),('kth',3,0)]; assert fenwick_dynamic_kth(10, ops) == [5, 5, -1]",
            "assert fenwick_dynamic_kth(4, [('kth',1,0)]) == [-1]",
            "assert fenwick_dynamic_kth(8, [('ins',0,0),('kth',1,0)]) == [0]",
            "assert fenwick_dynamic_kth(5, []) == []",
        ],
        (
            "1. Binary lifting on a Fenwick tree finds the `k`-th order statistic in ONE `O(log M)` pass (faster than `O(log^2 M)` binary search + prefix query!).\n"
            "2. Walk powers of two `step = 1 << (max_val.bit_length())` down to `1`: if `pos + step <= max_val` and `sum_so_far + bit[pos + step] < k`, jump `pos += step; sum_so_far += bit[pos]`! Final answer is `pos` (0-indexed!).\n"
            "3. Track `total_count` so deleting missing items or querying `k > total_count` fails safely (`-1`).\n"
            "4. Complexity: O(Q log M) time and O(M) BIT space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def fenwick_dynamic_kth(max_val: int, ops: List[Tuple[str, int, int]]) -> List[int]:\n"
            '    """Answer dynamic multiset kth-smallest queries via O(log M) Fenwick binary lifting."""\n'
            "    if max_val <= 0:\n"
            "        return []\n"
            "    bit = [0] * (max_val + 1)\n"
            "    cnt = [0] * max_val\n"
            "    total = 0\n\n"
            "    def update(idx0: int, d: int) -> None:\n"
            "        i = idx0 + 1\n"
            "        while i <= max_val:\n"
            "            bit[i] += d\n"
            "            i += i & -i\n\n"
            "    def kth(k: int) -> int:\n"
            "        pos = 0\n"
            "        acc = 0\n"
            "        step = 1 << (max_val.bit_length() - 1)\n"
            "        while step > 0:\n"
            "            nxt = pos + step\n"
            "            if nxt <= max_val and acc + bit[nxt] < k:\n"
            "                acc += bit[nxt]\n"
            "                pos = nxt\n"
            "            step >>= 1\n"
            "        return pos\n\n"
            "    out: List[int] = []\n"
            "    for op, x, _ in ops:\n"
            "        if op == 'ins' and 0 <= x < max_val:\n"
            "            cnt[x] += 1\n"
            "            total += 1\n"
            "            update(x, 1)\n"
            "        elif op == 'del' and 0 <= x < max_val and cnt[x] > 0:\n"
            "            cnt[x] -= 1\n"
            "            total -= 1\n"
            "            update(x, -1)\n"
            "        elif op == 'kth':\n"
            "            out.append(kth(x) if 1 <= x <= total else -1)\n"
            "    return out\n"
        ),
    ),
]
